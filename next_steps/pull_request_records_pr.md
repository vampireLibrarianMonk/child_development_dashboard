## TITLE

docs: a clean record of every pull request (#1 to #74) in pull_request/

## DESCRIPTION

Docs only. Adds `pull_request/`, one file per PR and an index. GitHub can't delete PR pages, and they still show
personal details from before the history rewrite, so these records are the clean, readable copy.

## How the records were made

- **Source:** each PR's commits, commit messages and changed files on the **rewritten** history, plus its saved
  description where one existed (53 of 74).
- **Rewritten for clarity:** a title, then a summary, changes, why, verification and commits. People are named by
  role only.
- **Checked against git:** every merge date and sha, and every listed commit. Three records were missing commits
  and one had the wrong merge date, and all are fixed. No record contains an email, phone number, name, username,
  account id, ARN or IP address.
- **Gaps:** 8 PRs had no saved description, so their records say only what the commits show, and are marked.
- **Closed PRs:** #20, #21 and #22 were closed unmerged, and their changes merged in #23.

## Not covered

PR comments live only on GitHub, and its API rate limit stopped me reading them. The PR descriptions themselves
were all read: only #10's contains a personal detail (the child's full name). Edit it on GitHub, or delete and
re-create the repository to remove every PR page.
