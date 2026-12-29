# Backlog items finished on 2026-12-28

Word for word as they stood in `next_steps/02_backlog.md` when closed.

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

**Closed 2026-12-28 (PR #2):** both causes fixed in code, so the WAF query-string redaction wasn't needed. See `deploy/SECURITY_REVIEW.md` §17.
