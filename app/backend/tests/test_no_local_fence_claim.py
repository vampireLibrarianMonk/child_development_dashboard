"""A19: a local import with production settings loaded must never touch production's S3.

On 2026-12-27 importing the app on a laptop with `.arn-env` loaded (so DB_REPLICA_BUCKET and
WRITER_RECORD_BUCKET were set) claimed a write-fence generation in production's DB bucket. The write fence
and the writer owner record now act only when DEPLOY_MODE=aws.
"""

import importlib
import sys

import pytest

PROD_LIKE = {
    "DB_REPLICA_BUCKET": "prod-db-bucket",
    "LITESTREAM_REPLICA_PATH": "life_plan.db-reconciled-x",
    "WRITER_RECORD_BUCKET": "prod-west-bucket",
    "AWS_REGION": "us-east-1",
}


def _fresh(monkeypatch, mode):
    for k, v in PROD_LIKE.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("DB_ROLE", raising=False)
    monkeypatch.delenv("WRITE_FENCE", raising=False)
    monkeypatch.delenv("WRITER_OWNER", raising=False)
    if mode is None:
        monkeypatch.delenv("DEPLOY_MODE", raising=False)
    else:
        monkeypatch.setenv("DEPLOY_MODE", mode)
    for m in ("dbrole", "writefence", "writerowner"):
        sys.modules.pop(m, None)
    return importlib.import_module("writefence"), importlib.import_module("writerowner")


@pytest.mark.parametrize("mode", [None, "local", "LOCAL", "dev", ""])
def test_not_aws_never_targets_production(monkeypatch, mode):
    wf, wo = _fresh(monkeypatch, mode)
    assert wf._target() is None
    assert wo.configured() is False


def test_not_aws_startup_and_entrypoint_claim_do_nothing(monkeypatch):
    wf, wo = _fresh(monkeypatch, "local")

    def boom(*a, **k):
        raise AssertionError("tried to contact S3 from a local process")

    monkeypatch.setattr(wf.FENCE, "claim", boom)
    assert wf.claim_early() is None
    wf.start_if_writer()  # must return without claiming
    wo.start_if_writer()  # must return without reading the owner record


@pytest.mark.parametrize("mode", ["aws", "AWS", " aws "])
def test_aws_still_claims(monkeypatch, mode):
    wf, wo = _fresh(monkeypatch, mode)
    assert wf._target() == ("prod-db-bucket", "life_plan.db-reconciled-x", "us-east-1")
    assert wo.configured() is True
