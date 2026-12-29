## TITLE

docs: A15 proven on production. No token in any log, and a control confirms the search works

## DESCRIPTION

Docs only. Records the live test of A15 in `deploy/SECURITY_REVIEW.md` §17.

- **The test:** I made a real share link and a real invitation on production, using the faux profile and a throwaway
  user, and used each one through the normal flow. Both work.
- **What the WAF log shows:** all four requests, each with an empty query string.
- **The search:** I downloaded every event from the window (476 WAF, 23 app) and searched them for the two exact
  tokens. There were **zero matches.**
- **The control:** two old-style requests carrying a made-up value in the URL were found by the same method, 2 of 2,
  so the zero result means something.
- **Cleanup:** the link is revoked, the test user and faux profile are deleted, and the family's data is unchanged.
