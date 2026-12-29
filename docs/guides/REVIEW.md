# How the guides are reviewed

The guides are checked the same way each time, by running them, not by reading them. Do this after any change
that touches a screen a guide describes.

## The workflow

1. **Walk the app in the abstract.** List what a user can do, by role (parent, child, view-only). Each guide
   covers one task. Each step is one thing a person does and one thing they should then see.
2. **Write the guide from the screen, not from memory.** Every claim a reader could act on must be visible in a
   screenshot, or checked against the code (a lifetime, a limit, who can see what).
3. **Test locally first:** `scripts/guides/run_guides.sh local`. This builds the app, starts a throwaway server
   with no AWS settings and a temporary database, creates the faux profile **Avery Sample**, follows every step
   in a real browser (`app/frontend/tests/guides.spec.js`), records a screenshot and a pass or fail per step, and
   removes the faux profile.
4. **Deploy only from merged `master`,** then run the same walkthrough against production:
   `scripts/guides/run_guides.sh prod`. It creates and deletes only "Avery Sample", refuses to start if that name
   exists, never sends email, and holds the admin password in memory only.
5. **Evaluate the results for correctness,** not just pass or fail. Open every screenshot and check it shows what
   its step claims. A step can pass while showing the wrong thing; check the picture.
6. **Record the result** below, with what failed and what was changed.

**Adversarial rule:** when a step fails, assume the guide is wrong until the screen proves the app is wrong. Fix
the guide to match the app, unless the app is broken, in which case fix the app and say so here.

## Results

### 2026-12-28, local (throwaway server)

**21 of 21 steps passed** across the 8 guides, after these corrections found by running them:

| Found | What was wrong | Fixed in |
|---|---|---|
| Pillars | The old README described **+ Event**, **+ Note** and a "Notes & Observations" list. Those were removed in June 2026. Notes and events now live under a milestone. | The guide, and the retired README text notes it |
| Child development | The state words appear twice (the legend and the buttons); a loose match passed on the legend alone. | The test checks the buttons |
| Gallery | A photo is shown by its image, not its file name in text. | The test |
| Economy | "Family Economy" is a pillar; the chores are on the **Bounty Board** card. The guide now says so. | The guide and the test |
| Faux data | A $0.50 chore looked wrong next to the real $20 to $25 ones. | Now $5.00 |

Every screenshot was opened and checked against its step. The faux profile was removed after each run, and a
separate profile on the same server was left untouched.

### Production

Not run yet. The guides change the app (A15), so they're deployed only after this PR is merged.
