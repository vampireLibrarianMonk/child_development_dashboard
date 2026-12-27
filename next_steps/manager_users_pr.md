## TITLE

feat(users): Manager's screen. Add, edit, disable, re-invite and delete accounts from the app

## DESCRIPTION

An admin-only screen at `/users` and API at `/api/users`, so accounts no longer need Swagger or
`provision_user.py`. **Needs a deploy** (new column). Not deployed yet.

## What it does

- **List** every account with its role, email, status (Active, Waiting for password, Link expired, Disabled)
  and, for a child login, the profile it owns. Search by name, username or email.
- **Add:** name, username, email, role. **Nobody ever types or sees a password.** The account gets a random
  throwaway one, and the person gets a one-time link (72 h by default) to choose their own. With email off,
  or if sending fails, the admin gets the link once to pass on. The account is kept either way.
- **Edit** name, email and role. A role change signs the person out.
- **Disable / Enable:** the login stops working and sessions end at once; nothing the person owns is touched.
- **Resend invite** (emails a new link; the old one stops working) and **Get link** (shows it instead).
- **Link / unlink a child** to their profile, using the existing route.
- **Delete** uses the existing typed-username route from #54.

## Guards (each has a test, and each was mutation-checked)

You can't change your own role or disable yourself. The last active admin can't be demoted or disabled. A
login that owns a child's profile can't change role until it is unlinked. Every route needs `require_admin`,
and a test fails if a sixth route is added without review. A disabled account gets the same generic 401 as a
wrong password. `get_current_user` checks the `disabled` flag itself, because a standby can't bump
`token_version`.

**One real gap found by mutating:** my first tests did not fail when I removed the `disabled` check from
`get_current_user`, because disabling also bumps `token_version`, which ends the session anyway. I added a test
that sets the flag alone.

## Also changed

- `users.disabled` column, added by the idempotent boot migration.
- `APP_URL` setting for the link's address. It is configuration, never the request's Host header.
- **A doc claim corrected.** `SECURITY_REVIEW.md` and `DEPLOYMENT_STEPS.md` said the web app never sends email.
  That stopped being true with the Email Center. They now say who sends what. Invitations use the SES permission
  the app role already has, so **no IAM change**.
- README, `CONFIG.md`, the auth diagram (new account-management section, disabled accounts) and the backlog.

## Tested

- 318 backend tests pass (29 are new), and the pre-commit hooks pass.
- 8 Playwright tests ran through the real UI on a throwaway local server: open from the dashboard, add with the
  link shown, duplicate refused, resend makes the old link fail, the person sets a password and signs in and can't
  reach `/users` (the API gives 403), edit, disable and enable, no self-disable or self-delete, delete needs the
  typed name. An axe scan finds no WCAG A or AA violations. At 320, 375 and 768 px there is no sideways overflow
  and every control is at least 44 px tall.

## Not proven

- **Not run on the live site or a real phone.** The throwaway server used the console email sender, so the SES
  send of an invitation wasn't exercised. The template is the one the CLI has used since Oct 21.
- **The deploy order is reasoned, not observed.** East migrates the new column and west receives it by
  replication, as with earlier columns. Check west's health right after the deploy.
