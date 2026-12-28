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

## A17 (as it stood before the rewrite)

Word for word, with the placeholders the rewrite put in:

### A17. Personal details in the public repository (needs your decision)

Found in the 2026-12-27 audit (`deploy/SECURITY_REVIEW.md` §16). The repository is public and contains your
email (8 files, 13 commits), your phone number (one archived file, 3 commits), the AWS account id, and the child's
full name once (an archived PR description). No secret. Options:
1. **Make the repository private.** One GitHub setting; nothing else changes. GitGuardian and Actions keep working.
2. **Scrub the current files** (replace with placeholders). Easy, but history still has them.
3. **Rewrite history** to remove them. Force-pushes `master` and breaks every clone and PR link. Only worth it if
   the repo must stay public.

**Closed 2026-12-27:** history rewritten and force-pushed. The new A17 is the GitHub Support request.

## A17 (the delete-and-recreate plan, as it stood)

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

**Done 2026-12-28:** new private repository `child_development_dashboard`.
