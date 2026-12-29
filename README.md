# Life Plan Tracker

Lifetime development tracker (0–35) for children. Tracks 14 development pillars (Spiritual, Character, Life Navigation, Financial, Education & Career, Life Skills, Resilience, Heritage & Language, Inheritance & Stewardship, Family Economy, Civic & Institutional, Scientific Method, Catholic Formation, Secular Sacred), a behavior-gated family economy with bounties and wishlist, and 592 pre-loaded milestones. Accounts for prefrontal cortex maturation differences by sex. FastAPI + React. Self-hosted.

The dashboard answers one question: **"Is this child becoming a wise, capable, kind, and independent person?"**

Instead of a generic chore chart or a college fund spreadsheet, this is a full navigation system. You define milestones, track character development, manage an earned-income economy with programs worth up to $48K in total rewards, maintain discernment journals that deepen over time, and build a living record that the child inherits as a map — not just money.

## Overview

![All 14 Pillars](diagrams/pillars_all.png)

![Spiritual & Financial](diagrams/poster_spiritual_financial.png)

![Education & Character](diagrams/poster_education_character.png)

![Life Skills & Heritage](diagrams/poster_skills_heritage.png)

## Architecture

The app ships as a single Docker image (FastAPI serving the built React SPA
same-origin) on AWS App Runner, deployed dual-region (us-east-1 primary /
us-west-2 read-only standby) with Route 53 health-checked failover, AWS WAF in
both regions, and a KMS multi-region key for encryption at rest. Only one region
writes at a time. If east fails, the site moves to west and is read-only for about
5 minutes until west is promoted; when east returns it stays out of traffic until
an operator fails back (about 10 to 14 minutes read-only). No confirmed write has been
lost in a production drill on the current design. Design:
[`deploy/failover/STRATEGY.md`](deploy/failover/STRATEGY.md); every test and its
result: [`deploy/failover/TESTING.md`](deploy/failover/TESTING.md).

![Dual-region deployment](diagrams/architecture_deployment.png)

Authentication uses a JWT (30-day sessions) carried in an httpOnly,
`SameSite=strict`, `Secure` cookie (cookie-first, with a Bearer-header fallback for
API clients). Authorization is enforced by per-profile guards applied as router-level
dependencies. No credential is ever recorded: both regions' WAF logs redact the
cookie, `Authorization` and `X-Archive-Token` headers before writing and keep 90 days,
and rotating the JWT secret ends every session at once. Details:
[`deploy/SECURITY_REVIEW.md`](deploy/SECURITY_REVIEW.md) section 13.

![Auth & authorization flow](diagrams/architecture_auth.png)

![Regional failover](diagrams/architecture_failover.png)

## Neuroscience Basis (Why 0–35)

![Brain Maturation](diagrams/brain_maturation.png)

The framework extends to age 35 rather than stopping at 18 or 25 because:

- **Male prefrontal cortex** matures ~25–30 (Giedd, NIH longitudinal study; Lebel & Beaulieu, 2011)
- **Female prefrontal cortex** matures ~21–24 (Ingalhalikar et al., U. Penn, 2014)
- Extending to 35 provides 5–10 years of **mature-brain operation** to validate that the system produced sound judgment — not just early lucky outcomes

## Family Economy

![Family Economy](diagrams/family_economy.png)

![Bounty Tiers](diagrams/bounty_tiers.png)

![Bounty Mechanics: Decay & Streak](diagrams/bounty_decay_streak.png)

![Eligibility](diagrams/eligibility.png)

## Programs

![Programs Overview](diagrams/programs_overview.png)

## Financial Targets & Investment Education

![Financial Targets](diagrams/financial_targets.png)

## Heritage & Identity

![Heritage Identity](diagrams/heritage_identity.png)

---

## How to Use It

### Starting the App

**Prerequisites:**
- Python 3.12+
- Node.js 18+ (for building the frontend)
- Java 11+ (only if re-rendering diagrams)

**First-time setup:**

```bash
# Clone the repo
cd life_plan

# --- Runtime virtualenv (.venv): mirrors the Docker image, runtime deps only ---
python3.12 -m venv .venv
source .venv/bin/activate
cd app/backend
pip install -r requirements.txt      # runtime deps ONLY (what ships in Docker)

# Build the frontend
cd ../frontend
npm install
npm run build
cd ../backend
```

> **Two virtualenvs, by design.** `.venv` holds **only** the runtime
> dependencies (`requirements.txt`) and mirrors exactly what the Docker image
> installs — keeping the image lean and the runtime set honest. Test/dev tools
> (pytest, httpx, the seeder's `requests`, pre-commit) live in a **separate**
> `.venv-test` so they never leak into the shipped set:
>
> ```bash
> python3.12 -m venv .venv-test
> .venv-test/bin/pip install -r app/backend/requirements-test.txt
> # run the test suite with:
> .venv-test/bin/python -m pytest        # from app/backend
> ```
>
> Both venvs must use **Python 3.12** (the code uses `datetime.UTC`, which needs
> 3.11+, and the image is `python:3.12-slim`).
>
> **Checks before you push.** Run `pre-commit install` once. It sets up a commit
> hook (lint, types, secret and CVE scans) and a push hook
> (`scripts/pre_push_gate.sh`) that runs the same checks CI requires, so a push
> that would fail CI fails on your machine first. Every tool and when it runs:
> [`TOOLS.md`](TOOLS.md).

**Run the application:**

```bash
cd app/backend
source ../../.venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 &
```

Open **http://localhost:8000** in any browser (desktop or phone).

Default login: `admin` / `changeme`

**Subsequent starts** (after first-time setup):

```bash
cd app/backend
source ../../.venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 &
```

The database (`life_plan.db`) persists between restarts. Do not delete it unless you want to reset everything.

### Using the app

Step-by-step guides with screenshots are in [`docs/guides/`](docs/guides/README.md): getting started,
milestones, child development, the gallery, contacts, the family economy, managing users, and shared links.
They use a made-up child, **Avery Sample**, and a browser test keeps them accurate
([`docs/guides/REVIEW.md`](docs/guides/REVIEW.md)).

The older long-form guide that lived here is kept in
[`docs/guides/retired/`](docs/guides/retired/readme_how_to_use_2026-12-28.md).

## Project Structure

```
life_plan/
├── README.md
├── SBOM.md                          # Software Bill of Materials
├── pull_request/                   # A record of every pull request (#1 to #74)
├── docs/                            # Structured planning documents
│   ├── 00_lifetime_development_dashboard.md
│   ├── 00_integration_index.md
│   ├── 01_career_guidance_template.md
│   ├── 02_consequence_analysis.md
│   ├── 03_family_economy_system.md
│   ├── 04_bounty_framework.md
│   ├── 05_heritage_identity.md
│   ├── 06_environmental_resilience.md
│   ├── 07_spiritual_warfare_discernment.md
│   ├── 08_power_of_language.md
│   ├── 09_dimensional_navigation.md
│   ├── 10_civic_institutional_navigation.md
│   ├── 10a_civic_unresolved_deaths_institutional_trust.md
│   ├── 11_scientific_method_reality_testing.md
│   ├── 11a_lost_knowledge_corruption_institutional_blindness.md
│   ├── 12_inheritance_burden_stewardship.md
│   ├── 13_catholic_sacramental_formation_domestic_church.md
│   ├── 14_secular_sacred_formation_civilizational_literacy.md
│   ├── 14a_recidivism_forgiveness_forgetting_addendum.md
│   ├── 15_financial_development_investment_literacy.md
│   ├── 16_life_skills_practical_competence.md
│   ├── 17_discernment.md
│   ├── 18_formation_study_bounties.md
│   ├── 19_life_cards_life_maps.md
│   ├── 20_systems_collapse_maintenance_civilization.md
│   ├── 21_grievance_reform_institutional_recidivism.md
│   ├── 22_early_childhood_development_assessment.md
│   ├── 23_mythic_order_of_battle.md
│   ├── 24_return_restoration_breakaway.md
│   ├── 25_society_fabric_forgiveness_sacrifice_providence.md
│   ├── 26_revolutionary_minds_primary_source_immersion.md
│   ├── 27_power_coalitions_institutions.md
│   ├── 30_augustinian_just_war.md
│   ├── 31_augustinian_spiritual_warfare.md
│   ├── IMPLEMENTATION_NOTES.md
│   └── guides/                      # User guides with screenshots (Avery Sample)
├── diagrams/                        # PlantUML source + rendered PNGs
│   ├── poster_lifetime_map.puml     # Full 0–35 overview (.png, .svg)
│   ├── brain_maturation.puml        # PFC maturation by sex
│   ├── pillars_all.puml             # All 14 pillars overview
│   ├── pillars_detail.puml          # Seven pillars progression
│   ├── family_economy.puml          # Bounty/behavior system
│   ├── bounty_tiers.puml            # Tier progression (Bronze → Ironforged)
│   ├── bounty_decay_streak.puml     # Decay mechanics + streak bonuses
│   ├── eligibility.puml             # Behavior-gated tier calculation
│   ├── programs_overview.puml       # Structured program tracks
│   ├── heritage_identity.puml       # Heritage domains
│   ├── financial_targets.puml       # Investment education timeline
│   ├── poster_*.puml                # Pillar-pair posters shown in Overview
│   ├── architecture_deployment.puml # Dual-region AWS deployment
│   ├── architecture_auth.puml       # Login, session cookie, authorization
│   ├── architecture_failover.puml   # Regional failover + gated fail-back
│   ├── failover_states.puml         # Owner record states (who may write)
│   ├── failover_guards.puml         # Write fence vs. owner record
│   └── failover_user_timeline.puml  # What a user sees during failover and fail-back
└── app/
    ├── backend/
    │   ├── main.py                  # FastAPI entry point
    │   ├── models.py                # SQLAlchemy models
    │   ├── schemas.py               # Pydantic request/response schemas
    │   ├── auth.py                  # JWT + role-based access
    │   ├── database.py              # DB connection
    │   ├── seed_data.py             # 592 milestones + 211 seeded bounties
    │   ├── research_topics.py       # Topic banks for saint/paradox/effect
    │   ├── programs.py              # Program definitions (17 structured tracks)
    │   ├── program_phases.py        # Phase labels per program tier
    │   ├── requirements.txt
    │   ├── notify.py                # Email/SMS senders (console, SES, AWS SMS)
    │   ├── email_center.py          # Email templates + disclosure policy + MIME budget
    │   ├── sns_verify.py            # SNS signature verification for SES events
    │   ├── storage.py               # Local disk / S3 storage + presigned URLs
    │   ├── uploads/                 # User-uploaded event attachments (auto-created)
    │   └── routes/
    │       ├── users.py             # Auth, login, setup link, delete user
    │       ├── manage_users.py      # Manager's screen API: list, add, edit, disable, re-invite
    │       ├── profiles.py          # Profile CRUD + milestone seeding + backup
    │       ├── pillars.py           # Pillar entry CRUD
    │       ├── economy.py           # Behavior, bounties (repeatable + decay), wishlist, earnings
    │       ├── events.py            # Event attachments (upload, list, delete, serve)
    │       ├── funds.py             # Fund tracker (drawdown ledgers for earmarked money)
    │       ├── docs.py              # Pillar guide content (filtered markdown from docs/)
    │       ├── discernment.py       # Discernment journal CRUD (10 categories)
    │       ├── discernments.py      # Life-path discernments (career, vocation, education)
    │       ├── lessons.py           # Lesson plans (transcript-based study + responses)
    │       ├── child_development.py # Early-childhood age groups, objectives, print evidence
    │       ├── gallery.py           # Child media Gallery (buffered + multipart direct upload)
    │       ├── contacts.py          # Contacts, groups, verification, media share links
    │       ├── email_center.py      # Drafts, preview, send, sent history, AI draft
    │       ├── email_events.py      # SES delivery/bounce/complaint events via SNS
    │       ├── archive.py           # Profile export/archive
    │       └── demo.py              # Demo profile
    └── frontend/
        ├── index.html
        ├── package.json
        ├── vite.config.js
        └── src/
            ├── App.jsx
            ├── main.jsx
            ├── components/
            │   ├── AvatarCrop.jsx       # Circular avatar crop modal
            │   ├── ChildDevelopment.jsx # Early-childhood objectives + printable evidence
            │   ├── Contacts.jsx         # Contacts directory + verification
            │   ├── EmailCenter.jsx      # Compose, preview, send
            │   ├── Gallery.jsx          # Photos/videos per child
            │   ├── ForbiddenToast.jsx   # 403 / session-expired toast
            │   ├── ReadOnlyBanner.jsx   # Read-only account banner
            │   ├── RegionFailoverBanner.jsx # Shown during regional failover
            │   └── MiniMarkdown.jsx     # Lightweight markdown renderer
            ├── services/
            │   ├── auth.js
            │   └── api.js
            └── pages/
                ├── Login.jsx
                ├── Dashboard.jsx
                ├── Profile.jsx
                ├── Users.jsx            # Manager's screen (admin only)
                └── Economy.jsx
```

## Rendering Diagrams

The `diagrams/` folder contains PlantUML source files. To re-render after edits:

```bash
PLANTUML_LIMIT_SIZE=16384 JAVA_TOOL_OPTIONS="-Djava.awt.headless=true" \
  java -jar ~/.local/lib/plantuml.jar -tpng diagrams/*.puml
```

The poster SVG scales to any print size:
```bash
java -jar ~/.local/lib/plantuml.jar -tsvg diagrams/poster_lifetime_map.puml
```

## API Documentation

Once the server is running, interactive API docs are available at **http://localhost:8000/docs** (Swagger UI).
