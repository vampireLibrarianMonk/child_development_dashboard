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
