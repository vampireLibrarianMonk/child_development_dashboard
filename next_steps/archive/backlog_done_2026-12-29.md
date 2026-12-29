# Backlog items finished on 2026-12-29

Word for word as they stood in `next_steps/02_backlog.md` when closed.

### A16. Send one real invitation through the Manager's screen (needs your go-ahead)

Every live test used "no email". The screen's send path has run only against the console sender. To prove it,
add a throwaway account with an address you own and email on, confirm the message arrives, open the link, then
delete the account. It sends real email, so it needs your go-ahead and an address.

**Closed 2026-12-29:** a real invitation was sent and used. See `deploy/SECURITY_REVIEW.md` §15.

### A19. Stop local imports from claiming the production write fence

`writefence` and `writerowner` contact S3 whenever `DB_REPLICA_BUCKET` / `WRITER_RECORD_BUCKET` are set, even with
`DEPLOY_MODE=local`. With `.arn-env` loaded, importing the app wrote a fence claim to production's DB bucket
(2026-12-27, harmless, `SECURITY_REVIEW.md` §16). Guard both with `IS_AWS`, add a test, and check the entrypoint
still claims in AWS.

**Closed 2026-12-29:** both guards now require `DEPLOY_MODE=aws`. See `deploy/SECURITY_REVIEW.md` §16.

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

**Closed 2026-12-29:** A12 applied in both regions and A13 proven. See `deploy/SECURITY_REVIEW.md` §18.
