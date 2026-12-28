## TITLE

docs: personal details removed from history; 0.8.0 deployed; a fence-claim slip recorded

## DESCRIPTION

Docs only. This is the first PR on the rewritten history, so its CI run also shows that the rewritten code passes.

## History rewrite (done 2026-12-27, force-pushed `f904700` → `5bf0fc2`)

Every personal detail the audit found is gone from every commit and commit message, and every author is now
"Owner" with the GitHub noreply address. The first poster image, which showed the child's name, was re-rendered
and swapped in. A fresh clone from GitHub finds zero matches in all 3,015 objects. The commits, merges and files
are the same as before.

**Still on GitHub:** the pull requests keep their old commits, and only GitHub Support can remove those (backlog A17).

## 0.8.0 deployed

Image `20261227-210744` in both regions. Both healthy, owner record E v18, both health checks 6/6, `/%00` now 404.

## A slip, recorded

During the audit I imported the app locally with `.arn-env` loaded, and the write fence wrote one claim under the
unused `life_plan.db/` prefix in east's DB bucket. Production is unaffected (it uses another prefix). Object Lock holds
the object until Jan 3. There's a new rule in the handoff, and a code guard is backlog A19.

## Docs

`SECURITY_REVIEW.md` §16, the backlog (A17 is now the Support request, plus a new A19), the handoff and `CHANGELOG.md`.
