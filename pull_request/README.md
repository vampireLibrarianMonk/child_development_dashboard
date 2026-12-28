# Pull requests

A record of every pull request, #1 to #74, kept in the repository because GitHub's own PR pages still show
personal details from before the 2026-12-27 history rewrite (`deploy/SECURITY_REVIEW.md` §16).

Each record was rewritten from the PR's commits and changed files on the rewritten history, plus its saved
description where one existed. Personal details are left out; people are named by role ("the owner", "the
child"). Facts were checked against git: every merge date and sha, and every commit listed. Records marked
"Reconstructed from the commits" had no saved description, so they say only what the commits show.

PRs #20, #21 and #22 were closed without merging; their changes merged together in #23.

| PR | Merged | Type | Change |
|---|---|---|---|
| [#1](0001.md) | 2026-10-31 | Security | Fix Trivy HIGH/CRITICAL findings and reconcile stale docs and diagrams |
| [#2](0002.md) | 2026-11-04 | Feature | Mobile detection, responsive bounty cards, and a role-read bug fix |
| [#3](0003.md) | 2026-11-08 | Feature | Canonical per-child Gallery with objective media that survives deletion |
| [#4](0004.md) | 2026-11-08 | Fix | Fix three live-tested Gallery upload bugs |
| [#5](0005.md) | 2026-11-08 | Feature | Direct-to-storage upload for large Gallery videos |
| [#6](0006.md) | 2026-11-09 | Feature | Contacts recipient directory with method verification and share grants |
| [#7](0007.md) | 2026-11-10 | Feature | Email Center with disclosure policy, exact preview, and SES event ingestion |
| [#8](0008.md) | 2026-11-10 | Fix | Include the optional Subject field in the SNS string-to-sign |
| [#9](0009.md) | 2026-11-13 | Feature | First Solo Transit progression, accompanied then unaccompanied |
| [#10](0010.md) | 2026-11-19 | Feature | Child Development terminology, legend, print output, domain CRUD, and CDC crosswalk |
| [#11](0011.md) | 2026-11-19 | Docs | Render the Child Development legend as bullets and add per-age CDC accounting |
| [#12](0012.md) | 2026-11-21 | Feature | Alternating-legs motor milestones and a Child Development walkthrough capture |
| [#13](0013.md) | 2026-11-21 | Feature | Verbal-command and danger-awareness milestones (7 additions) |
| [#14](0014.md) | 2026-11-22 | Fix | 30-day sessions and a clear session-expired toast to fix upload 403s |
| [#15](0015.md) | 2026-11-22 | Fix | Raise presigned URL TTL to 1 hour so large uploads stop 403ing mid-transfer |
| [#16](0016.md) | 2026-11-22 | Security | Resilient S3 multipart video uploads and upload security hardening |
| [#17](0017.md) | 2026-11-23 | Release | Record the 0.7.1 release and cross-region backup status |
| [#18](0018.md) | 2026-11-23 | Fix | Allow S3 multipart PUTs through the Content-Security-Policy |
| [#19](0019.md) | 2026-11-23 | Feature | Printable development evidence and resilient uploads |
| [#20](0020.md) | closed (see #23) | Fix | Check Litestream L0 retention hourly instead of every 15 seconds |
| [#21](0021.md) | closed (see #23) | Security | Bump react-router-dom to 7.18.7 to clear two high advisories |
| [#22](0022.md) | closed (see #23) | Security | Bump Litestream to v0.5.20 to clear zstd and x/net CVEs |
| [#23](0023.md) | 2026-12-11 | Security | Consolidate two security fixes, the log-noise fix, and a docs audit |
| [#24](0024.md) | 2026-12-12 | Docs | Record the 2026-12-11 deploy, diagnose the standby, and plan Option C |
| [#25](0025.md) | 2026-12-12 | Feature | Make west a read-only follower of east (Option C), with safe promote and fail-back |
| [#26](0026.md) | 2026-12-14 | Fix | Enforce fail-back order and full profile/contact delete; add a drill harness |
| [#27](0027.md) | 2026-12-14 | Fix | New prefix per promotion, freeze-west, and no writer-to-writer restarts |
| [#28](0028.md) | 2026-12-15 | Docs | Record the 2026-12-15 fail-back to east with the new tooling |
| [#29](0029.md) | 2026-12-15 | Feature | Add a write fence so only the newest writer container can commit |
| [#30](0030.md) | 2026-12-16 | Fix | Unique photo per drill upload, and record the thorough drill (0 lost) |
| [#31](0031.md) | 2026-12-16 | Security | Bump Litestream to 0.5.21 to clear two x/net HIGH findings |
| [#32](0032.md) | 2026-12-16 | Docs | Plan the next failure drills, record CloudTrail findings, and clean up branches |
| [#33](0033.md) | 2026-12-16 | Docs | Record the new Life Plan audit trail (live 2026-12-16) |
| [#34](0034.md) | 2026-12-16 | Feature | Drill A results (split brain confirmed), promote from the west copy, verify fix |
| [#35](0035.md) | 2026-12-17 | Docs | Design a writer owner record with an exhaustive model |
| [#36](0036.md) | 2026-12-17 | Feature | Writer owner record so a returning east cannot take the site back |
| [#37](0037.md) | 2026-12-17 | Fix | Let reconcile-to-east accept owner record N in place of a held east |
| [#38](0038.md) | 2026-12-18 | Docs | Record the owner record going live and S16 passing in production |
| [#39](0039.md) | 2026-12-18 | Fix | Surface refused saves during failover and stop duplicate emails |
| [#40](0040.md) | 2026-12-18 | Feature | Standby logout revocation and SES events from both regions |
| [#41](0041.md) | 2026-12-18 | Security | Reject foreign SNS topics before fetching the certificate |
| [#42](0042.md) | 2026-12-18 | Fix | Read SES eventType so email status updates work |
| [#43](0043.md) | 2026-12-19 | Fix | Reconcile-to-east ignores late compaction files |
| [#44](0044.md) | 2026-12-19 | Docs | Carry-over log for 2026-12-19 |
| [#45](0045.md) | 2026-12-19 | Docs | Failover docs review and release-east undo fix |
| [#46](0046.md) | 2026-12-19 | Tests | Fix the three causes of the failing UI suite |
| [#47](0047.md) | 2026-12-19 | Docs | NEXT.md for open failover items and a guarded cleanup script |
| [#48](0048.md) | 2026-12-19 | Docs | Close S17 as not testable and plan the upload tests |
| [#49](0049.md) | 2026-12-19 | Docs | Prune the backlog, archive history, add the session handoff |
| [#50](0050.md) | 2026-12-19 | Fix | Abandoned video upload no longer blocks retrying the same file |
| [#51](0051.md) | 2026-12-19 | Docs | Record upload tests U1 and U9 passing in production |
| [#52](0052.md) | 2026-12-19 | Docs | Record the child's media baseline after deleting abandoned upload rows |
| [#53](0053.md) | 2026-12-19 | Feature | Add upload_drill.py and record upload tests on both regions |
| [#54](0054.md) | 2026-12-19 | Feature | Admin-only route to delete an unused user account |
| [#55](0055.md) | 2026-12-19 | Docs | Record the delete-user route deploy and removal of the test account |
| [#56](0056.md) | 2026-12-19 | Docs | Record upload tests U13 to U17 across one planned failover |
| [#57](0057.md) | 2026-12-19 | Feature | Tool to make deletes final in west, one week behind east |
| [#58](0058.md) | 2026-12-19 | Operations | Record applying west delete-sync to production and the delete-on-west gap |
| [#59](0059.md) | 2026-12-19 | Tests | Delete drill confirms the A9 fail-back gap; upload drill gains delete and where |
| [#60](0060.md) | 2026-12-19 | Fix | reconcile-to-east applies west's deletes to east, fixing A9 |
| [#61](0061.md) | 2026-12-19 | Tests | Second delete drill proves the A9 fix; 2,013 confirmed writes, 0 lost |
| [#62](0062.md) | 2026-12-20 | Security | Stop WAF logs storing login tokens; enable west logging; 90-day retention |
| [#63](0063.md) | 2026-12-20 | Security | End every session by rotating the JWT secret; refresh security docs and diagrams |
| [#64](0064.md) | 2026-12-20 | Tests | Real phone video upload test passes (U24) |
| [#65](0065.md) | 2026-12-20 | Security | Block XSS and RFI request bodies everywhere except upload routes (A2) |
| [#66](0066.md) | 2026-12-20 | Operations | Drill the aborted-failover undo in production (S23); rotate the admin password |
| [#67](0067.md) | 2026-12-20 | Docs | Close out the backlog and check every living doc against the live system |
| [#68](0068.md) | 2026-12-21 | Docs | Note that the go-live 2-hour session length was later lengthened to 30 days |
| [#69](0069.md) | 2026-12-26 | Chore | Pre-push gate that runs the CI checks before a push; TOOLS.md lists every tool |
| [#70](0070.md) | 2026-12-26 | Docs | Backlog and handoff ready for the next session |
| [#71](0071.md) | 2026-12-27 | Operations | Test-data cleanup done (1,032 objects); cleanup script rewritten to run in 9 s |
| [#72](0072.md) | 2026-12-27 | Feature | Manager's screen to add, edit, disable, re-invite and delete accounts |
| [#73](0073.md) | 2026-12-27 | Operations | Manager's screen deployed and tested live; WAF logs found to store setup tokens (A15) |
| [#74](0074.md) | 2026-12-27 | Release | Release 0.8.0 with an exposure audit and a null-byte 500 fix |
