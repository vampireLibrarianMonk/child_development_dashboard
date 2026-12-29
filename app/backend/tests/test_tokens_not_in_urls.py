"""A15: a secret token must never be in a part of a URL that a server sees (path or query).

Setup links and share links put the token after "#", which browsers never send. The share token is
resolved through a POST body. Old share links (/share/<token>) and old setup links (?token=) still work.
"""

import hashlib
import importlib
import sys
from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException


@pytest.fixture
def ctx(monkeypatch, tmp_path):
    monkeypatch.setenv("DEPLOY_MODE", "local")
    monkeypatch.setenv("SECRET_KEY", "z" * 40)
    monkeypatch.setenv("WRITE_FENCE", "0")
    monkeypatch.delenv("DB_REPLICA_BUCKET", raising=False)
    for mod in (
        "config",
        "database",
        "models",
        "auth",
        "main",
        "routes.contacts",
        "routes.archive",
    ):
        sys.modules.pop(mod, None)
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    database = importlib.import_module("database")
    models = importlib.import_module("models")
    main = importlib.import_module("main")
    contacts = importlib.import_module("routes.contacts")
    archive = importlib.import_module("routes.archive")
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    database.Base.metadata.create_all(bind=engine)
    db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
    prof = models.Profile(name="Test Child")
    db.add(prof)
    db.flush()
    media = models.ProfileMedia(
        profile_id=prof.id,
        storage_key="k/x.jpg",
        original_name="x.jpg",
        mime_type="image/jpeg",
        media_type="photo",
    )
    db.add(media)
    db.commit()
    return dict(
        main=main, contacts=contacts, archive=archive, models=models, db=db, prof=prof, media=media
    )


def _grant(c, raw, hours=1, revoked=False):
    g = c["models"].MediaShareGrant(
        profile_id=c["prof"].id,
        media_id=c["media"].id,
        token_hash=hashlib.sha256(raw.encode()).hexdigest(),
        expires_at=datetime.utcnow() + timedelta(hours=hours),
        revoked_at=datetime.utcnow() if revoked else None,
    )
    c["db"].add(g)
    c["db"].commit()
    return g


def test_new_share_links_put_the_token_in_the_fragment(ctx):
    schemas = importlib.import_module("schemas")
    admin = ctx["models"].User(
        username="a", hashed_password="x", display_name="a", role=ctx["models"].Role.admin
    )
    ctx["db"].add(admin)
    ctx["db"].commit()
    res = ctx["contacts"].create_share(
        ctx["prof"].id,
        schemas.ShareGrantCreate(media_id=ctx["media"].id),
        db=ctx["db"],
        current_user=admin,
    )
    assert res.share_url.startswith("/s#") and "/share/" not in res.share_url


def test_post_resolver_returns_the_media_url(ctx):
    _grant(ctx, "good-token")
    out = ctx["contacts"].resolve_share_post(
        ctx["contacts"]._ShareResolve(token="good-token"), db=ctx["db"]
    )
    assert out["url"]


def test_post_resolver_skips_the_lookup_for_an_oversized_token(ctx, monkeypatch):
    """An oversized token is refused before any database work (so a huge body costs nothing)."""
    called = []
    monkeypatch.setattr(ctx["contacts"], "_share_target", lambda *a, **k: called.append(1))
    with pytest.raises(HTTPException):
        ctx["contacts"].resolve_share_post(
            ctx["contacts"]._ShareResolve(token="x" * 5000), db=ctx["db"]
        )
    assert called == []


@pytest.mark.parametrize("bad", ["", "nope", "x" * 201])
def test_post_resolver_refuses_unknown_tokens(ctx, bad):
    _grant(ctx, "good-token")
    with pytest.raises(HTTPException) as e:
        ctx["contacts"].resolve_share_post(ctx["contacts"]._ShareResolve(token=bad), db=ctx["db"])
    assert e.value.status_code == 404


def test_post_resolver_refuses_expired_and_revoked(ctx):
    _grant(ctx, "old", hours=-1)
    _grant(ctx, "gone", revoked=True)
    for t in ("old", "gone"):
        with pytest.raises(HTTPException) as e:
            ctx["contacts"].resolve_share_post(ctx["contacts"]._ShareResolve(token=t), db=ctx["db"])
        assert e.value.status_code == 404


def test_old_share_path_still_works_for_links_already_sent(ctx):
    _grant(ctx, "sent-before")
    r = ctx["contacts"].resolve_share("sent-before", db=ctx["db"])
    assert r.status_code == 307


def test_share_resolve_is_public_and_allowed_on_a_standby(ctx):
    dbrole = importlib.import_module("dbrole")
    assert "/api/share/resolve" in dbrole.STANDBY_ALLOWED_WRITE_PATHS
    route = next(
        r for r in ctx["main"].app.routes if getattr(r, "path", "") == "/api/share/resolve"
    )
    names = {getattr(d.call, "__name__", "") for d in route.dependant.dependencies}
    assert not names & {"get_current_user", "require_admin", "require_profile_access"}


def test_archive_delete_accepts_only_the_header(ctx):
    import inspect

    params = inspect.signature(ctx["archive"].delete_profile).parameters
    assert "archive_token" not in params and "x_archive_token" in params


def test_app_does_not_log_request_lines():
    from pathlib import Path

    ep = (Path(__file__).resolve().parents[1] / "entrypoint.sh").read_text()
    lines = [
        ln for ln in ep.splitlines() if "uvicorn main:app" in ln and not ln.strip().startswith("#")
    ]
    assert lines and all("--no-access-log" in ln for ln in lines)


@pytest.mark.parametrize("path", ["/api/share/resolve", "/share/{token}", "/api/auth/setup"])
def test_public_token_endpoints_are_rate_limited(ctx, path):
    route = next(r for r in ctx["main"].app.routes if getattr(r, "path", "") == path)
    stack, names = [route.dependant], set()
    while stack:
        d = stack.pop()
        names.add(getattr(getattr(d, "call", None), "__qualname__", ""))
        stack.extend(d.dependencies)
    assert any("rate_limit" in n for n in names), names
