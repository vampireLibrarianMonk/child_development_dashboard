"""Manager's screen API: list, create, edit, disable and re-invite user accounts. Admin only.

Delete and "link a child to their profile" already exist and are reused, not repeated here:
  DELETE /api/auth/users/{id}?confirm_username=   (routes/users.py)
  PATCH  /api/profiles/{profile_id}/user          (routes/profiles.py)

Rules that hold on every route:
  - An admin never sets or sees a password. A new login gets a random throwaway password and a
    one-time setup link; the person chooses their own.
  - Nothing here returns a password hash or a stored token hash.
  - The raw setup link is returned to the admin only when the email was not sent (the admin
    asked for no email, or sending failed). It is never logged.
  - You can't disable or demote yourself, or the last active admin.
  - A login linked to a child's profile can't change role until it is unlinked.
  - Disabling ends the person's sessions at once; their data is untouched.
"""

import logging
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import notify
from auth import hash_password, require_admin
from config import APP_URL
from database import get_db
from email_service import build_invitation
from models import Profile, Role, User
from ratelimit import rate_limit
from routes.users import _hash_token
from schemas import (
    InviteResult,
    ManagedUserCreate,
    ManagedUserResponse,
    ManagedUserUpdate,
    ResendInviteRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/users", tags=["manage-users"], dependencies=[Depends(require_admin)]
)

_INVITES = Depends(rate_limit("manage_users_invite", 20, 300))


def _aware(dt: datetime | None) -> datetime | None:
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def _status(user: User) -> str:
    if user.disabled:
        return "disabled"
    if user.must_change_password:
        expires = _aware(user.setup_token_expires)
        if expires is None or datetime.now(UTC) > expires:
            return "setup_expired"
        return "awaiting_setup"
    return "active"


def _view(user: User, db: Session) -> ManagedUserResponse:
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    return ManagedUserResponse(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        email=user.email,
        role=user.role,
        status=_status(user),
        created_at=user.created_at,
        setup_expires_at=user.setup_token_expires if user.must_change_password else None,
        profile_id=profile.id if profile else None,
        profile_name=profile.name if profile else None,
    )


def _active_admins(db: Session, excluding: int | None = None) -> int:
    q = db.query(User).filter(User.role == Role.admin, User.disabled == 0)
    if excluding is not None:
        q = q.filter(User.id != excluding)
    return q.count()


def _get(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def _issue_and_send(user: User, hours: int, send_email: bool, db: Session) -> InviteResult:
    """Issue a fresh one-time token for `user`, commit it, then try to email the link.

    The commit comes first: if sending fails the account and token still exist, and the
    admin gets the link to pass on by hand.
    """
    raw = secrets.token_urlsafe(32)
    expires = datetime.now(UTC) + timedelta(hours=hours)
    user.setup_token_hash = _hash_token(raw)
    user.setup_token_expires = expires
    user.must_change_password = 1
    db.commit()
    db.refresh(user)

    # The token goes after "#": a browser never sends the fragment to a server, so it can't reach
    # the WAF log, the app's access log or any proxy (backlog A15).
    link = f"{APP_URL}/setup#token={raw}"
    sent = False
    detail = None
    if send_email and user.email:
        subject, text_body, _html = build_invitation(
            display_name=user.display_name,
            username=user.username,
            role=user.role.value,
            app_url=APP_URL,
            setup_url=link,
            expires_hours=hours,
        )
        try:
            notify.get_email_sender().send(user.email, subject, text_body)
            sent = True
        except Exception as exc:  # any sender failure: fall back to showing the link
            logger.warning(
                "invitation email failed for user id=%s: %s", user.id, type(exc).__name__
            )
            detail = "The email could not be sent. Give the person the link below instead."
    elif send_email:
        detail = "This account has no email address. Give the person the link below instead."
    return InviteResult(
        user=_view(user, db),
        invite_sent=sent,
        setup_link=None if sent else link,
        expires_at=expires,
        detail=detail,
    )


@router.get("", response_model=list[ManagedUserResponse])
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at, User.id).all()
    return [_view(u, db) for u in users]


@router.get("/{user_id}", response_model=ManagedUserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return _view(_get(db, user_id), db)


@router.post("", response_model=InviteResult, status_code=201, dependencies=[_INVITES])
def create_user(
    req: ManagedUserCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)
):
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=409, detail="That username is already taken")
    user = User(
        username=req.username,
        # Random throwaway password: never shown or sent. The person sets their own.
        hashed_password=hash_password(secrets.token_urlsafe(32)),
        display_name=req.display_name.strip(),
        email=req.email.strip(),
        role=req.role,
        must_change_password=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.warning("user created: id=%s role=%s by admin id=%s", user.id, user.role.value, admin.id)
    return _issue_and_send(user, req.expires_hours, req.send_email, db)


@router.patch("/{user_id}", response_model=ManagedUserResponse)
def update_user(
    user_id: int,
    req: ManagedUserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = _get(db, user_id)
    changes = req.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Nothing to change")
    for field in ("display_name", "role", "disabled"):
        if field in changes and changes[field] is None:
            raise HTTPException(status_code=400, detail=f"{field} can't be empty")

    new_role = changes.get("role", user.role)
    new_disabled = int(changes["disabled"]) if "disabled" in changes else user.disabled
    role_changes = "role" in changes and new_role != user.role
    disabling = new_disabled == 1 and not user.disabled

    if role_changes and user.id == admin.id:
        raise HTTPException(status_code=409, detail="You can't change your own role")
    if disabling and user.id == admin.id:
        raise HTTPException(status_code=409, detail="You can't disable your own account")
    if (role_changes or disabling) and user.role == Role.admin and not user.disabled:
        leaves_admin = (new_role != Role.admin) or new_disabled == 1
        if leaves_admin and _active_admins(db, excluding=user.id) == 0:
            raise HTTPException(status_code=409, detail="That would leave no active admin")
    if role_changes:
        linked = db.query(Profile).filter(Profile.user_id == user.id).first()
        if linked:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"This login owns {linked.name}'s profile. Unlink it from the profile "
                    "first, then change the role."
                ),
            )

    if "display_name" in changes:
        user.display_name = changes["display_name"].strip()
    if "email" in changes:
        user.email = (changes["email"] or "").strip() or None
    if role_changes:
        user.role = new_role
    if "disabled" in changes:
        user.disabled = new_disabled
    if role_changes or disabling:
        # End every session now; the person signs in again under the new rules.
        user.token_version = (user.token_version or 0) + 1
    db.commit()
    db.refresh(user)
    logger.warning(
        "user updated: id=%s fields=%s by admin id=%s", user.id, sorted(changes), admin.id
    )
    return _view(user, db)


@router.post("/{user_id}/resend-invite", response_model=InviteResult, dependencies=[_INVITES])
def resend_invite(
    user_id: int,
    req: ResendInviteRequest | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """A fresh one-time link for someone who hasn't set a password yet (the old link expired or was lost)."""
    req = req or ResendInviteRequest()
    user = _get(db, user_id)
    if user.disabled:
        raise HTTPException(status_code=409, detail="This account is disabled. Enable it first.")
    if not user.must_change_password:
        raise HTTPException(
            status_code=409,
            detail="This person has already set a password, so there is nothing to resend.",
        )
    logger.warning("invitation reissued: id=%s by admin id=%s", user.id, admin.id)
    return _issue_and_send(user, req.expires_hours, req.send_email, db)
