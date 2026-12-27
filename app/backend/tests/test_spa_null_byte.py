"""A null byte in a URL must not crash the SPA route (it returned HTTP 500 on the live site, 2026-12-27)."""

import importlib
import sys

import pytest


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("DEPLOY_MODE", "local")
    monkeypatch.setenv("SECRET_KEY", "z" * 40)
    monkeypatch.setenv("WRITE_FENCE", "0")
    monkeypatch.delenv("DB_REPLICA_BUCKET", raising=False)
    for mod in ("config", "database", "models", "auth", "main"):
        sys.modules.pop(mod, None)
    main = importlib.import_module("main")
    if not any(getattr(r, "path", "") == "/{full_path:path}" for r in main.app.routes):
        pytest.skip("frontend not built: no SPA route")
    from fastapi.testclient import TestClient

    return TestClient(main.app, raise_server_exceptions=False)


@pytest.mark.parametrize("path", ["/%00", "/a%00b", "/assets/%00", "/users%00"])
def test_null_byte_is_404_not_500(client, path):
    assert client.get(path).status_code == 404


def test_normal_spa_paths_still_serve_the_app(client):
    for path in ("/", "/users", "/setup", "/profile/1"):
        r = client.get(path)
        assert r.status_code == 200 and "<html" in r.text.lower()
