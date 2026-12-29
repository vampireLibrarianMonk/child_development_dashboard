## TITLE

fix(failover): write fence and owner record act only when DEPLOY_MODE=aws (A19)

## DESCRIPTION

**Needs a deploy** (app code).

On Dec 27, importing the app on a laptop with `.arn-env` loaded claimed a write-fence generation in production's
DB bucket. Both modules decided from environment variables alone. Now:
- `writefence._target()` returns nothing unless `DEPLOY_MODE=aws`, so there is no claim at the entrypoint or at
  startup.
- `writerowner.configured()` is false unless `DEPLOY_MODE=aws`, so the owner record is not read or acted on.

**Safe for production:** both App Runner services set `DEPLOY_MODE=aws` (checked), and the Dockerfile sets it too.
After the deploy I'll confirm both regions came up with their fence and owner record working (east: fence claimed
and owner E; west: standby).

**Tests:** `tests/test_no_local_fence_claim.py` (9 tests). Local or missing modes never target production; the
entrypoint and startup claims do nothing locally (a fake S3 call raises if touched); AWS mode still claims. Two
existing startup tests now declare AWS mode. Both guards were mutation-checked: removing them makes 6 and 5 of the new
tests fail. 346 backend tests pass.

**Backlog:** A19 is closed. A14 still waits on a Pillow release. A12 and A13 change live WAF security settings, so they
wait for the owner's go-ahead.
