## TITLE

docs: Manager's screen deployed and tested live; WAF logs found to store setup tokens (A15)

## DESCRIPTION

Docs only. Records the deploy of #72 and what the live tests showed, closes B1, and adds two backlog items.

## Deployed

Image `20261227-131949` (`sha256:5c1d1b4f876f`) in both regions. Master's four checks were green first. East
rolled out in about 10 minutes and west about 6 minutes later. Both are healthy, east primary and west standby,
owner record unchanged at E v18, and both Route 53 health checks 6/6.

## Tested live

- **42 checks against east** with one throwaway account, deleted at the end. Create, duplicate and bad input,
  resend, one-time setup, sign-in, non-admin 403 on every route, edit, role change signs the person out, disable
  and enable, and every guard against the real accounts. Zero failures.
- **The 8 Playwright tests passed on the live site.** In iPhone 15 WebKit the page has no overflow and no control
  under 44 px.
- **West** lists the 9 users, so the new column replicated, and refuses all three write routes with 503. The
  deploy order is now observed rather than reasoned.
- **Robert's data is identical** before and after (1 profile, 590 entries, 4 ready media, contacts 2, 4, 5), and
  the 9 accounts are unchanged.
- **No token or password in the app logs** over the test window.

## A problem found

**The WAF logs store setup tokens.** They redact three headers, not the query string, and an invitation opens
`/setup?token=...`. East holds one such request, from my own test, and its token is dead. West holds none. It's
the same kind of problem as the cookies stored in the WAF log, found Dec 20, but smaller: the token works once
and expires in 72 hours. **I changed nothing**, because redacting the query string is a live security setting.
Backlog A15 has the options.

## Not proven

No real invitation email was sent. Every live check used "no email" mode, and real mail needs your go-ahead.
Backlog A16.

## Docs

`SECURITY_REVIEW.md` §15 has the results and the finding. B1 moves to the archive. The handoff has the new image,
the open decisions and the corrected PR count (52 since 0.7.1). `TOOLS.md` has the new test counts.
