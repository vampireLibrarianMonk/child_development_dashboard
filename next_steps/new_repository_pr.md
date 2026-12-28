## TITLE

docs: move to the new private repository child_development_dashboard

## DESCRIPTION

Docs only. This is the first PR in the new repository, so its CI run also proves the four required checks work here.

- **The old public repository `life_planning` is deleted.** This is `child_development_dashboard`, **private**, holding
  only the clean history (`master` and `v0.8.0`). A fresh clone finds no personal detail in any object, tag or
  author field.
- **Docs updated to the new name:** the handoff (PR link format, and the fact that a private repo hides CI results
  from the anonymous API), the v6 handoff links, backlog A17 (what's left to set up) and the security review.
- **Unchanged:** archived notes and `pull_request/` keep the old name, since they're history.

Once these checks have run, add the "Merge" ruleset (A17). The four checks can only be picked after one run.
