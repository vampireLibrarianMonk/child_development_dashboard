## TITLE

release: 0.8.0. Exposure audit, a null-byte 500 fixed, version records brought up to date

## DESCRIPTION

Cuts **0.8.0** for everything merged since 0.7.1 (PRs #17 to #73), after a security audit of what an outsider
can reach. **Needs a deploy** (one small code fix). After the merge I'll tag `v0.8.0`.

## The audit

Read-only, covering the public repository's full history, the live site with no login, and the AWS
resources. Full record in `deploy/SECURITY_REVIEW.md` §16.

**No exposure found:**
- **Secrets in history:** gitleaks over all 278 commits found none. No `.env`, key, database or backup file is
  tracked or ever was.
- **Every API route, anonymously:** all **133** routes were called on the live site with no session, and 127
  refused. The 6 that answer are meant to: health, alive, logout and the fake-data demo.
- **Paths like `/.git/config` and `/app/backend/life_plan.db`:** they return the app shell byte for byte
  (same hash as `/`). No file is served. Path traversal, plain or encoded, gets 403.
- **The raw App Runner URLs:** both answer, but the WAF is attached to the services themselves, so they get
  the same rules as the custom domain.
- **S3:** all buckets block public access and use KMS.
- **App Runner role:** no wildcard action or resource.
- **Other checks:** API docs are off in AWS, the security headers are present, and CloudTrail is logging.

**Fixed:** `GET /%00` returned **HTTP 500**, because the file lookup raised. It exposed nothing, but it's a
fault. A middleware now returns 404 for a null byte on any path. New test, mutation-checked: the 4 null-byte
cases fail without the check, and normal paths still serve the app.

**Found, not changed (your decision), added to the backlog:**
- **A17: personal details in the public repository.** Your email is in 8 files and 13 commits, your phone
  number in one archived file and 3 commits, plus the AWS account id and the child's full name once. No secret.
  Making the repo private is one setting; scrubbing history means force-pushing `master`.
- **A18: the operator user `house-user` has no MFA.** Its access key is almost a year old.
  `~/Downloads/aws-secrets-backup-20261202/` is still on disk.
- A15 (setup tokens in the WAF logs) and A16 (one real invitation email) are still open.

## Version records

- **`VERSION` → 0.8.0.** The basis is MINOR: new capability, every schema change additive (5 new
  defaulted columns), and no route removed or renamed, which I checked by diffing all routes since 0.7.1.
  It adds the 15 missing history rows.
- **`CHANGELOG.md`:** a 0.8.0 section (Added, Fixed, Security, Data model, Deployment, Known open items).
  The dated notes written as the work landed are kept below it.
- **`SBOM.md`:** it was stale in four places, now corrected. Version 0.7.1 → 0.8.0; Litestream 0.5.20 → 0.5.21
  (what the image has); API routes 128 → 133; token lifetime "2-hour" → 30-day (the code's value).
- **The API's own version:** it was hard-coded `0.1.0` and now reads `VERSION`. In the image `VERSION` isn't
  copied, so it reports `unknown`. Docs are off in AWS anyway.
- **Other docs:** `TOOLS.md` test count (323); the backlog closes its version item (archived) and adds A17 and
  A18; the handoff points to the four owner decisions.

## Tested

323 backend tests and the pre-commit hooks pass. Every link and path in the release docs resolves.
