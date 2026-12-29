"""Manager's screen API (routes/manage_users.py): list, create, edit, disable, re-invite.

Route-function level, like the other user tests. Covers: admin-only; no password is ever set or
returned; the setup link goes out by email, or is handed back when it can't; the lockout guards
(self, last admin, linked child); disabling ends sessions and blocks login.
"""

import importlib
import secrets
import sys
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException


@pytest.fixture
def ctx(monkeypatch):
    monkeypatch.setenv("DEPLOY_MODE", "local")
    monkeypatch.setenv("SECRET_KEY", "z" * 40)
    monkeypatch.setenv("NOTIFY_EMAIL_BACKEND", "console")
    for mod in (
        "config",
        "database",
        "models",
        "auth",
        "main",
        "routes.users",
        "routes.manage_users",
        "notify",
    ):
        sys.modules.pop(mod, None)

    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    database = importlib.import_module("database")
    models = importlib.import_module("models")
    auth = importlib.import_module("auth")
    importlib.import_module("main")
    users = importlib.import_module("routes.users")
    mu = importlib.import_module("routes.manage_users")
    notify = importlib.import_module("notify")
    schemas = importlib.import_module("schemas")

    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    database.Base.metadata.create_all(bind=engine)
    db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()

    passwords = {}  # random per run: no password literal appears in this file

    def mk(name, role, **kw):
        passwords[name] = secrets.token_urlsafe(16)
        u = models.User(
            username=name,
            hashed_password=auth.hash_password(passwords[name]),
            display_name=name,
            role=role,
            **kw,
        )
        db.add(u)
        db.flush()
        return u

    admin = mk("admin", models.Role.admin)
    other = mk("admin2", models.Role.admin)
    ro = mk("gran", models.Role.readonly, email="gran@example.com")
    kid = mk("kid", models.Role.child)
    db.commit()
    notify.reset_senders()
    return dict(
        pw=passwords,
        mu=mu,
        users=users,
        models=models,
        auth=auth,
        db=db,
        schemas=schemas,
        notify=notify,
        admin=admin,
        other=other,
        ro=ro,
        kid=kid,
        mk=mk,
    )


def _create(c, **kw):
    body = dict(
        username="aunt.jane",
        display_name="Aunt Jane",
        email="jane@example.com",
        role=c["models"].Role.readonly,
    )
    body.update(kw)
    return c["mu"].create_user(c["schemas"].ManagedUserCreate(**body), db=c["db"], admin=c["admin"])


def _update(c, user, **kw):
    return c["mu"].update_user(
        user.id, c["schemas"].ManagedUserUpdate(**kw), db=c["db"], admin=c["admin"]
    )


def _code(fn, *a, **k):
    with pytest.raises(HTTPException) as err:
        fn(*a, **k)
    return err.value.status_code


# ---- guards -------------------------------------------------------------------------------


def _guards(route):
    names, stack = set(), [route.dependant]
    while stack:
        d = stack.pop()
        names.add(getattr(getattr(d, "call", None), "__name__", ""))
        stack.extend(d.dependencies)
    return names


def test_every_route_requires_admin(ctx):
    routes = ctx["mu"].router.routes
    assert len(routes) == 5  # list, get, create, edit, resend: a new route must be reviewed here
    for route in routes:
        assert "require_admin" in _guards(route), route.path


@pytest.mark.parametrize("role", ["readonly", "child"])
def test_non_admin_is_refused(ctx, role):
    auth = ctx["auth"]
    who = ctx["ro"] if role == "readonly" else ctx["kid"]
    assert _code(auth.require_admin, who) == 403


# ---- list / get ---------------------------------------------------------------------------


def test_list_shows_everyone_and_never_a_secret(ctx):
    rows = ctx["mu"].list_users(db=ctx["db"])
    assert {r.username for r in rows} == {"admin", "admin2", "gran", "kid"}
    dumped = " ".join(str(r.model_dump()) for r in rows)
    assert "hashed" not in dumped and "setup_token" not in dumped
    assert all(r.status == "active" for r in rows)


def test_get_unknown_is_404(ctx):
    assert _code(ctx["mu"].get_user, 999, db=ctx["db"]) == 404


# ---- create -------------------------------------------------------------------------------


def test_create_emails_a_link_and_returns_no_secret(ctx):
    res = _create(ctx)
    assert res.invite_sent is True and res.setup_link is None
    assert res.user.status == "awaiting_setup" and res.user.role.value == "readonly"
    sent = ctx["notify"].get_email_sender().sent
    assert len(sent) == 1 and sent[0]["to"] == "jane@example.com"
    assert "/setup#token=" in sent[0]["body"] and "aunt.jane" in sent[0]["body"]
    assert "password:" not in sent[0]["body"].lower()


def test_created_login_cannot_sign_in_until_setup(ctx):
    _create(ctx)
    user = ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").one()
    assert user.must_change_password == 1
    # Throwaway password is random and unknown: no guess works, and the login route refuses anyway.
    assert not ctx["auth"].verify_password(secrets.token_urlsafe(16), user.hashed_password)


def test_the_emailed_link_sets_a_password(ctx):
    new_pw = secrets.token_urlsafe(16)
    _create(ctx)
    body = ctx["notify"].get_email_sender().sent[0]["body"]
    token = body.split("/setup#token=")[1].split()[0]
    out = ctx["users"].complete_setup(
        ctx["schemas"].SetPasswordRequest(token=token, new_password=new_pw), db=ctx["db"]
    )
    assert out["username"] == "aunt.jane"
    user = ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").one()
    assert user.must_change_password == 0 and ctx["auth"].verify_password(
        new_pw, user.hashed_password
    )
    assert ctx["mu"]._status(user) == "active"


def test_no_email_mode_hands_back_the_link(ctx):
    res = _create(ctx, send_email=False)
    assert (
        res.invite_sent is False
        and res.setup_link.startswith("http")
        and "/setup#token=" in res.setup_link
    )
    assert ctx["notify"].get_email_sender().sent == []


def test_failed_send_keeps_the_account_and_hands_back_the_link(ctx, monkeypatch):
    def boom(self, *a, **k):
        raise RuntimeError("ses down")

    monkeypatch.setattr(ctx["notify"].ConsoleSender, "send", boom)
    res = _create(ctx)
    assert res.invite_sent is False and res.setup_link and "could not be sent" in res.detail
    assert ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").count() == 1


def test_duplicate_username_is_409(ctx):
    assert _code(_create, ctx, username="gran") == 409


@pytest.mark.parametrize(
    "bad", [dict(username="a b"), dict(username="x"), dict(email="nope"), dict(display_name="")]
)
def test_bad_input_is_rejected(ctx, bad):
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        _create(ctx, **bad)


def test_link_uses_configured_url_not_a_request_header(ctx):
    assert ctx["mu"].APP_URL == "http://localhost:8000"


# ---- edit ---------------------------------------------------------------------------------


def test_edit_changes_only_what_is_sent(ctx):
    out = _update(ctx, ctx["ro"], display_name="Grandma Ann")
    assert (
        out.display_name == "Grandma Ann"
        and out.email == "gran@example.com"
        and out.role.value == "readonly"
    )


def test_empty_edit_is_400(ctx):
    assert _code(_update, ctx, ctx["ro"]) == 400


def test_role_change_ends_the_persons_sessions(ctx):
    before = ctx["ro"].token_version or 0
    _update(ctx, ctx["ro"], role=ctx["models"].Role.admin)
    assert ctx["ro"].token_version == before + 1 and ctx["ro"].role == ctx["models"].Role.admin


def test_cannot_change_own_role_or_disable_self(ctx):
    assert _code(_update, ctx, ctx["admin"], role=ctx["models"].Role.readonly) == 409
    assert _code(_update, ctx, ctx["admin"], disabled=True) == 409


def test_cannot_demote_or_disable_the_last_active_admin(ctx):
    models = ctx["models"]
    # admin2 is the only OTHER admin; disable it first (allowed, admin remains), then try the last.
    _update(ctx, ctx["other"], disabled=True)
    ctx["db"].refresh(ctx["other"])
    # Make "admin" act on the (now only) active admin through a third admin to dodge the self rule.
    third = ctx["mk"]("admin3", models.Role.admin)
    ctx["db"].commit()
    ctx[
        "admin"
    ].role = models.Role.readonly  # the acting admin is no longer an admin: only admin3 is active
    ctx["db"].commit()
    assert (
        _code(
            ctx["mu"].update_user,
            third.id,
            ctx["schemas"].ManagedUserUpdate(disabled=True),
            db=ctx["db"],
            admin=ctx["admin"],
        )
        == 409
    )
    assert (
        _code(
            ctx["mu"].update_user,
            third.id,
            ctx["schemas"].ManagedUserUpdate(role=models.Role.readonly),
            db=ctx["db"],
            admin=ctx["admin"],
        )
        == 409
    )


def test_cannot_change_role_while_linked_to_a_profile(ctx):
    models = ctx["models"]
    ctx["db"].add(models.Profile(name="Robert", user_id=ctx["kid"].id))
    ctx["db"].commit()
    assert _code(_update, ctx, ctx["kid"], role=models.Role.readonly) == 409
    assert ctx["kid"].role == models.Role.child


def test_list_shows_the_linked_profile(ctx):
    models = ctx["models"]
    ctx["db"].add(models.Profile(name="Robert", user_id=ctx["kid"].id))
    ctx["db"].commit()
    row = next(r for r in ctx["mu"].list_users(db=ctx["db"]) if r.username == "kid")
    assert row.profile_name == "Robert" and row.profile_id


# ---- disable ------------------------------------------------------------------------------


def test_disable_blocks_login_and_existing_sessions(ctx):
    from fastapi import Response

    from schemas import LoginRequest

    tok = ctx["auth"].create_access_token(
        {"sub": str(ctx["ro"].id), "role": "readonly", "tv": ctx["ro"].token_version or 0}
    )
    ctx["auth"].get_current_user(token=tok, db=ctx["db"])  # works before
    out = _update(ctx, ctx["ro"], disabled=True)
    assert out.status == "disabled"
    assert _code(ctx["auth"].get_current_user, token=tok, db=ctx["db"]) == 401
    from starlette.requests import Request

    req = Request(
        {"type": "http", "client": ("1.2.3.4", 1), "headers": [], "method": "POST", "path": "/"}
    )
    assert (
        _code(
            ctx["users"].login,
            LoginRequest(username="gran", password=ctx["pw"]["gran"]),
            req,
            Response(),
            ctx["db"],
        )
        == 401
    )


def test_disabled_flag_alone_rejects_a_valid_session(ctx):
    """The flag is checked on its own, not only through the token_version bump that disabling also does."""
    tok = ctx["auth"].create_access_token(
        {"sub": str(ctx["ro"].id), "role": "readonly", "tv": ctx["ro"].token_version or 0}
    )
    assert ctx["auth"].get_current_user(token=tok, db=ctx["db"]).id == ctx["ro"].id
    ctx["ro"].disabled = 1  # no token_version bump
    ctx["db"].commit()
    assert _code(ctx["auth"].get_current_user, token=tok, db=ctx["db"]) == 401


def test_enable_restores_access_and_data_is_untouched(ctx):
    models = ctx["models"]
    ctx["db"].add(models.Profile(name="Robert", user_id=ctx["kid"].id))
    ctx["db"].commit()
    _update(ctx, ctx["kid"], disabled=True)
    assert ctx["db"].query(models.Profile).filter_by(name="Robert").count() == 1
    out = _update(ctx, ctx["kid"], disabled=False)
    assert out.status == "active"


# ---- resend -------------------------------------------------------------------------------


def test_resend_replaces_the_old_link(ctx):
    new_pw = secrets.token_urlsafe(16)
    _create(ctx)
    old = ctx["notify"].get_email_sender().sent[0]["body"].split("/setup#token=")[1].split()[0]
    user = ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").one()
    ctx["mu"].resend_invite(user.id, None, db=ctx["db"], admin=ctx["admin"])
    new = ctx["notify"].get_email_sender().sent[1]["body"].split("/setup#token=")[1].split()[0]
    assert new != old
    bad = ctx["schemas"].SetPasswordRequest(token=old, new_password=new_pw)
    assert (
        _code(ctx["users"].complete_setup, bad, db=ctx["db"]) == 400
    )  # the old link no longer works


def test_resend_after_expiry_shows_expired_then_fixes_it(ctx):
    _create(ctx)
    user = ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").one()
    user.setup_token_expires = datetime.now(UTC) - timedelta(hours=1)
    ctx["db"].commit()
    assert ctx["mu"]._status(user) == "setup_expired"
    ctx["mu"].resend_invite(user.id, None, db=ctx["db"], admin=ctx["admin"])
    assert ctx["mu"]._status(user) == "awaiting_setup"


def test_resend_refused_when_already_set_up_or_disabled(ctx):
    assert (
        _code(ctx["mu"].resend_invite, ctx["ro"].id, None, db=ctx["db"], admin=ctx["admin"]) == 409
    )
    _create(ctx)
    user = ctx["db"].query(ctx["models"].User).filter_by(username="aunt.jane").one()
    _update(ctx, user, disabled=True)
    assert _code(ctx["mu"].resend_invite, user.id, None, db=ctx["db"], admin=ctx["admin"]) == 409
