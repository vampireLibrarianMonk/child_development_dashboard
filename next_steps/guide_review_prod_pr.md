## TITLE

fix(guides): never photograph real people on a real site; wait for each screen to load

## DESCRIPTION

Test and docs only. Nothing needs deploying.

The production guide run after #2 passed **21 of 21**, but opening the pictures showed two problems the
pass/fail result hid:
- **Real people in the pictures.** The Profiles screen showed the real child's card, and Manage users showed every
  account's name and email. Those pictures were deleted, and none had entered the repo. Now, against a real site,
  those three screens are checked but never photographed (`LP_GUIDE_PRIVATE=1`, which `run_guides.sh prod`
  sets).
- **Half-loaded screens.** The pillar list, the gallery image and the Bounty Board were caught before they had
  loaded. Each step now waits for the content it describes.

**The second production run passed 21 of 21**, keeping 18 pictures, none blank, and they were deleted after the
check. The local run also still passes 21 of 21. The family's data was the same before and after. The results are
recorded in `docs/guides/REVIEW.md`, along with the A15 production checks.
