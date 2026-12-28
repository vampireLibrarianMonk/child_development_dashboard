# Backlog

Open work only. Closed out 2026-12-20; updated 2026-12-26. Finished items are archived word for word:
[`archive/backlog_done_2026-12-27.md`](archive/backlog_done_2026-12-27.md) (2026-12-27),
[`archive/backlog_done_2026-12-26.md`](archive/backlog_done_2026-12-26.md) (2026-12-26),
[`archive/backlog_done_2026-12-19_to_20.md`](archive/backlog_done_2026-12-19_to_20.md)
(2026-12-19 to 20) and [`archive/02_backlog_through_2026-12-19.md`](archive/02_backlog_through_2026-12-19.md)
(everything before). Failover has its own documents in `deploy/failover/`; security in
`deploy/SECURITY_REVIEW.md`. Each item says when its status was last checked.

## A. Ready, needs only the owner's go-ahead

### A12. Add AWS's SQL-injection rule set to both WAFs (optional)

No SQLi rule set is attached in either region (checked 2026-12-20). The app's queries are
parameterised through SQLAlchemy, which is the main guard. `AWSManagedRulesSQLiRuleSet` (200 of
5,000 capacity units) would add a second layer. Apply it the way A2 was: count first, scope the
same exemptions, then block. `SECURITY_REVIEW.md` section 14.

### A13. Show the WAF's RFI rule firing (optional)

The scoped body rule blocks both XSS and RFI matches outside the upload routes. XSS is proven
blocking in both regions; none of four RFI-style test bodies tripped `GenericRFI_BODY`
(2026-12-20), so the RFI half is in place but unproven. Find a body AWS's rule matches, then
confirm a 403. `SECURITY_REVIEW.md` section 14.

### A14. Remove the Pillow advisory exception once Pillow ships a fix

pip-audit's reviewed exceptions include **pillow GHSA-rr9w-vmjp-9cg9** (published 2026-12-22,
medium): `ImageMath` integer divide can crash on a crafted image. No fixed release existed on
2026-12-26, and the app never uses `ImageMath`. When a fixed Pillow is released, bump
`Pillow==` in `app/backend/requirements.txt`, delete the `--ignore-vuln=GHSA-rr9w-vmjp-9cg9` line in
`.pre-commit-config.yaml`, and confirm pip-audit passes. Check:
`curl -s https://api.github.com/advisories/GHSA-rr9w-vmjp-9cg9` (`first_patched_version`).

### A15. Stop setup tokens being stored in the WAF logs (needs your go-ahead)

Found 2026-12-27 (`deploy/SECURITY_REVIEW.md` §15). `GET /setup?token=...` stores the token in the WAF log for
90 days, because only three headers are redacted. Options, cheapest first:
1. **Redact the query string** in both regions' WAF logging configuration. One setting per region. Cost: the logs
   lose all query strings (the app's routes put little there), which makes some investigations harder. This is a
   live security-setting change, so it needs your go-ahead.
2. **Carry the token in the URL fragment** (`/setup#token=`). A fragment is never sent to the server, so it can't
   reach any log. Cost: a code change and a deploy, and invitations already sent with `?token=` must keep working
   (the page would read both).
3. Do both. The redaction protects old links and the fragment fixes the cause.
Until then: an unused invitation is in the log for as long as it is valid (72 h), and a used one is dead.

### A16. Send one real invitation through the Manager's screen (needs your go-ahead)

Every live test used "no email". The screen's send path has run only against the console sender. To prove it,
add a throwaway account with an address you own and email on, confirm the message arrives, open the link, then
delete the account. It sends real email, so it needs your go-ahead and an address.

### A17. Delete and re-create the GitHub repository (owner, in progress 2026-12-27)

GitHub keeps every PR's old commits and pages, and they show personal details from before the rewrite. A PR can't
be deleted, so the owner chose to **delete the repository and re-create it**, then push the clean history.
Prepared: a verified backup (`~/lp_repo_backup_20261227.bundle`), the clean history (re-checked: zero matches in
every object, tag and author field), and the settings to restore:
- **Ruleset "Merge"** on `refs/heads/master`, active, no bypass: block deletion and force pushes; require the
  status checks `gates`, `backend-tests`, `frontend` and `image-scan` (strict, from GitHub Actions); require a pull
  request with 0 approvals; merge, squash and rebase allowed.
- **Repo:** public, default branch `master`, MIT licence, issues, projects and wiki on. Reinstall the GitGuardian app.
- **Lost by design:** PR numbers restart at #1, and the old PR pages and 2 bot comments go. Every PR is kept as a
  clean record in `pull_request/`.
- **Description** was stale (it said 6 pillars, 146 milestones); use the README's first line instead.
Before the push, set the GitHub account to keep its email private, so web merges use the noreply address.

### A18. Protect the operator account (owner action)

`house-user` has **no MFA** and its one access key dates from 2026-01-13. Add MFA, rotate the key (create the new
one, switch `~/.aws/credentials`, check, delete the old), and delete `~/Downloads/aws-secrets-backup-20261202/`.

### A19. Stop local imports from claiming the production write fence

`writefence` and `writerowner` contact S3 whenever `DB_REPLICA_BUCKET` / `WRITER_RECORD_BUCKET` are set, even with
`DEPLOY_MODE=local`. With `.arn-env` loaded, importing the app wrote a fence claim to production's DB bucket
(2026-12-27, harmless, `SECURITY_REVIEW.md` §16). Guard both with `IS_AWS`, add a test, and check the entrypoint
still claims in AWS.

## B. Needs an owner decision first

| # | Item | Decision needed | Notes |
|---|---|---|---|
| B2 | **Lineage bounties** on the Heritage pillar (not a new pillar) | Approve the bounty set | Archive item 3. |
| B3 | **Lesson-plan visibility**: child plus LLM evaluation instead of family-visible | Answer Q1 to Q5 | Archive item 10; current behaviour is deliberate. |
| B4 | **Child Development open questions**: corpus sign-off, who edits objectives, print scope, worries on print | Patrick and Sara | Archive item 2. |
| B5 | **Shorter failover windows**: faster health check ($1/month per check), lower TTL, automatic promotion | Whether the 5 and 10 to 14 minute windows matter | `deploy/failover/NEXT.md` section 3. |
| B6 | **App Runner closed to new customers** | None now; revisit on an end-of-support notice | `deploy/failover/NEXT.md` section 4; owner chose App Runner 2026-10-29. |
| B7 | **Finishing a video cut by a failover** (accepted 2026-12-19) | Whether it is worth building | Test U16: the browser sends its remaining parts to east's bucket, then finalize reaches west and returns 409. It fails visibly, a retry works, nothing wrong is stored. A fix would have the app remember which bucket made the session, or show "upload failed, try again" instead of the raw 409. |

## C. Blocked on something outside the code

### C1. SMS Center (v6 Pass 6)

Design and build plan agreed 2026-11-11 (archive, "SMS Center"): a channel tab in the Email
Center, same disclosure rules, consent gating, per-recipient sends. **Blocked on A2P 10DLC
registration**, which the owner must do (brand, campaign, origination number); carrier approval
takes days. Checked 2026-12-20: no registration exists.

### C2. A true region-loss test (S17): closed, cannot be done

Can't be simulated for App Runner. Why, and what stands in for it: `deploy/failover/NEXT.md`
section 2. The nearest optional substitute is a drill with the operator's own IAM access to
us-east-1 denied (`NEXT.md` section 2, option 1).

## D. Small and known

- **Litestream retention errors**: the instance role has no `s3:DeleteObject` on the DB buckets
  (deliberate, for Object Lock), so Litestream logs `l0 retention enforcement failed` about once an
  hour (23 in the 24 hours to 2026-12-20 23:00 UTC). No data impact; noise only.
- **3 old email messages stay "submitted"** (ids 1 to 3, all sent 2026-11-10, before the
  `eventType` fix). Their delivery events weren't applied then. Nobody has asked to correct them.

- **Unexplained 2026-11-23 west crash** ("database disk image is malformed"). Likely a restore race
  that the follower design removed; every restore is now verified before serving.
- **Why three old avatars stayed** (A10, 2026-12-19): the avatar code deletes the old picture on
  replacement, so they should have gone. Removed; cause not established, may predate the current code.
