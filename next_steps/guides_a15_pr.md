## TITLE

feat: user guides checked by a browser test, and secret tokens kept out of URLs (A15)

## DESCRIPTION

**Needs a deploy** (app code). After the merge I deploy, then run the guide walkthrough against production.

## User guides (`docs/guides/`)

- **Eight guides, one task each:** getting started, milestones, child development, gallery, contacts,
  family economy, managing users, and shared links. Each has a subfolder and 21 screenshots in total, all of
  **Avery Sample**, a made-up child, so no real family appears.
- **Retired:** the README's 242-line "How to Use It" guide, kept word for word in `docs/guides/retired/`. Part of
  it was wrong: it described buttons removed in June. The Child Development walkthrough guide is retired too.
  `how_to_integrate/` stays, since it's for developers.
- **`scripts/guides/faux_profile.py`:** creates Avery with data in every feature through the real API, and
  removes only profiles with that exact name. Tested: an unrelated profile survives the teardown.
- **`scripts/guides/run_guides.sh local|prod`:** runs `tests/guides.spec.js`, which follows every step, takes a
  screenshot and records a pass or fail per step. The production mode creates and removes Avery only.
- **The review workflow** is in `docs/guides/REVIEW.md`: test locally, deploy from merged `master`, test production,
  then open every screenshot and check it matches its step. Locally, all **21 of 21** steps pass, after five
  corrections the runs found.

## A15: tokens out of URLs

Setup links and share links put their token in the URL, so server logs recorded them. East's app log held 10 of
them and the WAF log 4. All are dead now. **The cause is fixed in code**, so the WAF setting isn't needed:
- **Fragment links:** links use `#` (`/setup#token=`, `/s#<token>`), which browsers never send.
- **Share links:** they are resolved through a POST body.
- **Logging:** uvicorn's access log is off.
- **Archive token:** the old query parameter is removed.
- **Rate limits:** the public token endpoints are now rate-limited.
- **Old links:** they still work.

There are 15 new tests, each guard was mutation-checked, and 337 tests pass. Full record in
`deploy/SECURITY_REVIEW.md` §17. The review subagent declined the task, so I did the adversarial review myself
against a checklist, and it found two gaps, both fixed.
