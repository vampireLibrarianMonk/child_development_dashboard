# Owner actions: exact commands

The backlog items only the owner can do, because they need the owner's phone, browser, AWS console sign-in or
a decision. Each step says what to run and how to check it. Run them in order within an item. Facts were
checked on 2026-12-29.

Run from the repo folder: `cd ~/PycharmProjects/life_plan`.

---

## 1. GitHub: keep your email out of merges (A17)

Three merge commits (PRs #1, #2 and #4) carry your personal email because GitHub's web merge uses your
account's commit email. This setting stops it for future merges. There is no command for it.

1. Open <https://github.com/settings/emails>.
2. Tick **Keep my email addresses private**.
3. Tick **Block command line pushes that expose my email**.

**Check, after your next web merge** (run after `git pull`):

```bash
git log -1 --format='%ae'
# want: ...@users.noreply.github.com
```

Removing your email from the three existing merges needs another history rewrite and force push. Ask for it
if you want it; the commands are not included here.

---

## 2. Protect the AWS operator account (A18)

`house-user` has **AdministratorAccess** (through the `aws-testing` group), **no MFA**, no console password,
and one access key from 2026-01-13, last used today. A leaked key would control the whole account. The
account's root user already has MFA.

### 2a. Add an MFA device (phone authenticator app)

Use an authenticator app such as Google Authenticator, Authy or 1Password.

```bash
# 1. Create the device. This writes a QR code image you scan with the app.
umask 077
aws iam create-virtual-mfa-device \
  --virtual-mfa-device-name house-user-phone \
  --outfile ~/house-user-mfa-qr.png --bootstrap-method QRCodePNG \
  --query 'VirtualMFADevice.SerialNumber' --output text
# Prints the device ARN: arn:aws:iam::<account>:mfa/house-user-phone

# 2. Open the picture and scan it with the app.
xdg-open ~/house-user-mfa-qr.png

# 3. Enable it with two codes in a row from the app (wait for the code to change between them).
aws iam enable-mfa-device --user-name house-user \
  --serial-number "arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):mfa/house-user-phone" \
  --authentication-code1 123456 --authentication-code2 654321

# 4. Delete the QR picture. Anyone with it could copy the MFA.
shred -u ~/house-user-mfa-qr.png
```

Replace `123456` and `654321` with the two codes from the app.

**Check:**

```bash
aws iam list-mfa-devices --user-name house-user --query 'MFADevices[].SerialNumber' --output text
# want: one ARN ending in :mfa/house-user-phone
```

MFA on a user with only access keys protects the console, not the keys. To make the keys need MFA as well, add
the optional policy in 2c.

### 2b. Rotate the access key

The deploy and drill scripts use the `default` profile in `~/.aws/credentials`. Keep the old key until the new
one is proven.

```bash
# 1. Note the old key's id (not secret), then create the new key.
OLD=$(aws iam list-access-keys --user-name house-user --query 'AccessKeyMetadata[0].AccessKeyId' --output text); echo "old: $OLD"
umask 077
aws iam create-access-key --user-name house-user --output json > ~/house-user-newkey.json

# 2. Back up the credentials file, then switch it to the new key.
cp -p ~/.aws/credentials ~/.aws/credentials.bak-$(date +%Y%m%d)
aws configure set aws_access_key_id     "$(python3 -c "import json;print(json.load(open('$HOME/house-user-newkey.json'))['AccessKey']['AccessKeyId'])")"
aws configure set aws_secret_access_key "$(python3 -c "import json;print(json.load(open('$HOME/house-user-newkey.json'))['AccessKey']['SecretAccessKey'])")"

# 3. Prove the new key works (IAM keys can take a few seconds to become active).
sleep 15
aws sts get-caller-identity --query Arn --output text                     # want: ...:user/house-user
aws iam get-access-key-last-used --access-key-id "$(aws configure get aws_access_key_id)" \
  --query 'AccessKeyLastUsed.LastUsedDate' --output text                   # want: a time from just now

# 4. Deactivate the old key first (reversible), run something real, then delete it.
aws iam update-access-key --user-name house-user --access-key-id "$OLD" --status Inactive
set -a; . ./.arn-env; set +a; ./deploy/failover_control.sh status          # want: east primary, west standby
aws iam delete-access-key --user-name house-user --access-key-id "$OLD"

# 5. Remove the copies.
shred -u ~/house-user-newkey.json ~/.aws/credentials.bak-*
```

If step 3 or 4 fails, restore the old key with
`cp -p ~/.aws/credentials.bak-* ~/.aws/credentials` (and, if you deactivated it,
`aws iam update-access-key --user-name house-user --access-key-id "$OLD" --status Active`).

**Check:**

```bash
aws iam list-access-keys --user-name house-user --query 'AccessKeyMetadata[].[Status,CreateDate]' --output text
# want: one line, Active, with today's date
```

### 2c. Optional: require MFA for the keys too

This makes every AWS call from this machine need a fresh MFA code each session. It is stronger, but every
script then needs a session token first. Skip it unless you want that trade.

```bash
# Get a 12-hour session token (enter the current code from the app):
aws sts get-session-token --serial-number "arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):mfa/house-user-phone" \
  --token-code 123456 --duration-seconds 43200
```

Then add a policy that denies everything without MFA to the `aws-testing` group. Ask for the exact policy if you
choose this; it is not applied here because it would stop every script until a session token is set.

---

## 3. Delete local files that hold secrets or personal details (A18)

All on this machine, none in git.

```bash
# Plaintext secrets for other projects (11 files): move them into a password manager first if you need them.
ls ~/Downloads/aws-secrets-backup-20261202/
shred -u ~/Downloads/aws-secrets-backup-20261202/* && rmdir ~/Downloads/aws-secrets-backup-20261202

# The list of personal details the history rewrite removed.
shred -u ~/lp_pii_rewrite_rules_20261227.txt

# Old working copies from the December drills and fixes (logs, policy backups, drill state).
# Nothing in production depends on them. Keep ~/lp_repo_backup_20261227.bundle until you are sure the repo is fine.
ls -d ~/lp_*
rm -r ~/lp_a10_keys_20261219.json ~/lp_abort_drill_20261220 ~/lp_admin_rotation_20261220 ~/lp_deploy_logs \
      ~/lp_drill_20261214 ~/lp_drill_backup_20261219 ~/lp_jwt_rotation_20261220 ~/lp_pending_rows_20261219.json \
      ~/lp_role_policy_backup_202611091829 ~/lp_s3_20261219 ~/lp_waf_20261219 ~/lp_waf_a2_20261220 \
      ~/lp_waf_logging_20261220 ~/lp_waf_log_summary_20261220.json ~/lp_west_delete_sync_backup ~/lp_west_orphans_20261219.json
```

`~/lp_deleted_branches_20261216.txt` is the log of deleted branch tips; keep it.

**Check:**

```bash
ls ~/Downloads/aws-secrets-backup-20261202 ~/lp_pii_rewrite_rules_20261227.txt 2>&1 | grep -c 'No such file'
# want: 2
```

---

## 4. SMS (C1): register for A2P 10DLC

Texting US phone numbers from an app needs carrier registration. Only the owner can do it, because it needs
your identity details, and carriers take days to approve. The app's SMS code is built and waits for this
(`NOTIFY_SMS_BACKEND=aws`, `NOTIFY_SMS_ORIGINATION`).

This step has a monthly cost (a brand fee, a campaign fee and a phone number, a few dollars a month in total),
so it is a decision, not just a task. Do it in the console, because the brand form asks for legal details:

1. Open **AWS End User Messaging SMS** in us-east-1:
   <https://console.aws.amazon.com/sms-voice/home?region=us-east-1>.
2. **Registrations → Create registration → US 10DLC brand.** As a person, choose sole proprietor.
3. After the brand is approved: **Create registration → US 10DLC campaign.** Use case: account notifications.
   Sample message: "Life Plan Tracker: your code is 123456."
4. After the campaign is approved: **Phone numbers → Request originator**, a 10DLC number linked to the campaign.

**Check status any time:**

```bash
aws pinpoint-sms-voice-v2 describe-registrations --region us-east-1 \
  --query 'Registrations[].[RegistrationType,RegistrationStatus]' --output table
aws pinpoint-sms-voice-v2 describe-phone-numbers --region us-east-1 \
  --query 'PhoneNumbers[].[PhoneNumber,Status,NumberType]' --output table
```

When a number shows **ACTIVE**, give me the go-ahead and I'll wire it in and test it with a number you own.

---

## 5. Decisions only (B2 to B7)

No commands: these need an answer from you. The questions are in `next_steps/02_backlog.md` section B.

| Item | The question |
|---|---|
| B2 | Approve the lineage bounties for the Heritage pillar? |
| B3 | Should lesson plans become child-plus-AI evaluated instead of family-visible? (questions 1 to 5) |
| B4 | Child Development: sign off the item list, who edits objectives, and what prints |
| B5 | Pay about $1/month per check for faster failover, and allow automatic promotion? |
| B6 | Nothing now; revisit if App Runner announces end of support |
| B7 | Is finishing a video upload cut by a failover worth building? |

---

## Not here, because I can do them

A19 (the local write-fence guard) is done. A14 (the Pillow fix) waits on a Pillow release. A12 (SQL-injection WAF
rules) and A13 (prove the RFI rule) are mine to do, but they change a live security setting, so each needs your
go-ahead.
