## TITLE

docs: A16 done. A real invitation was delivered by SES, opened and used

## DESCRIPTION

Docs only. This closes the last unproven part of the Manager's screen: the real email path. Recorded in
`deploy/SECURITY_REVIEW.md` §15, and the backlog item is archived.

- **The send:** a throwaway view-only account was created with email on. The app reported the invitation sent and
  correctly showed no link to the admin.
- **The delivery:** SES confirmed 1 send and 1 delivery, with no bounce, complaint or reject.
- **The email:** the owner found it. It showed the username and role and had no password, and its link was in the
  new `/setup#token=` form. The owner set a password and signed in read-only, and the server showed the account
  active.
- **Cleanup:** the account is deleted. Users and the child's data match the baseline.
- **Privacy:** the test address appears in no file or commit.

## Also: `next_steps/OWNER_ACTIONS.md`

This adds exact commands for every backlog item only the owner can do:
- the GitHub email setting;
- MFA and key rotation for `house-user`, with checks and a way back;
- deleting the local secret and leftover files;
- the SMS (A2P 10DLC) registration;
- the decision-only items.

Every AWS option was checked against the CLI's help, the read-only commands were run, and every block passes a
bash syntax check. Nothing in it was executed against AWS.
