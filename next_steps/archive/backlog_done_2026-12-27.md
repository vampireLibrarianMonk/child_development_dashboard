# Backlog items finished on 2026-12-27

Word for word as they stood in `next_steps/02_backlog.md` when closed.

## B1

| B1 | **Manager's screen**: BUILT, in PR, not yet deployed | Merge, then deploy (east first) | `/users` and `/api/users`: list, add, edit, disable, resend, delete. See `deploy/SECURITY_REVIEW.md` §15. Still to do after deploy: try it once on the live site with a throwaway account, and check it in a real phone browser. |

**Closed 2026-12-27:** built (PR #72), deployed to both regions and tested live. See `deploy/SECURITY_REVIEW.md` §15.

## Small item: version

Word for word as it stood in section D:

- **Version**: `VERSION` says 0.7.1, from 2026-11-22; 52 PRs have merged since (#18 to #72, counted from the GitHub API on 2026-12-27), all
  unversioned. The ledger's history stops at PR #23. Cut 0.8.0, with a ledger entry, when convenient.

**Closed 2026-12-27:** released as 0.8.0 (`VERSION`, `CHANGELOG.md`, `SBOM.md`).
