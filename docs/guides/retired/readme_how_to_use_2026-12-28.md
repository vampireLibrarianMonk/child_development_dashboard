# Retired: the README's "How to Use It" user guide

Retired 2026-12-28 and replaced by [`docs/guides/`](../README.md), which is checked by a browser test.
Kept word for word below. Some of it was already out of date: it described **+ Event** and **+ Note** buttons
and a "Notes & Observations" list on each pillar, which the app removed in June 2026 (notes and events now
live under a milestone).

---

### First-Time Setup

1. Log in as admin
2. Click **+ New Profile** and enter the child's name and date of birth
3. The system automatically seeds 592 milestones and 211 bounties across all 14 pillars from the planning documents
4. Click the profile card to enter the Lifetime Development Dashboard

### Navigating the Dashboard

After selecting a profile, you see:

- **Profile header** with name, current age, and developmental phase (Foundation/Exploration/Formation/Launch/Consolidation/Stewardship)
- **Roadmap** showing per-phase progress across all pillars with the current phase highlighted (accordion — tap to expand any phase)
- **Core Metric** — the one question the whole system answers
- **14 pillar cards** with progress bars showing completion percentage (filterable)
- **Child Development** — an early-childhood section (ages ~2 months–5 years) just below Life Maps: activate age groups, mark objectives (not yet / emerging / practicing), attach accomplishment photos, keep a private parent/child "questions & worries" note, and print a stage sheet for a pediatrician visit. A gentle, non-diagnostic guide — not a test or screen.
- **Programs & Economy** — Bounty Board + Programs card (17 structured tracks)
- **Discernment & Reflections** — 10 category cards (Health, Math, Science, Civics, Relationships, Faith, Tradition, Law, Network, Calling)

### Working with Pillars

Click any pillar card to see:

- **Milestones grouped by age band** (0–2, 2–3, 3–5, 6–12, 13–18, 18–25, 25–35)
- **Status toggle** on each milestone (click to advance): ○ Not Started → ◔ Introduced → ◑ In Progress → ◕ Practicing → ● Complete → ★ Mastered
- **✎ Edit button** to modify title or add notes to any milestone
- **📎 Attachments button** to view images, videos, or documents attached to an entry
- **▸ Expand milestone** (click title) to see sub-entries and add notes, events, or evidence beneath it
- **× Delete button** to remove milestones that don't apply
- **+ Event** to record a moment with photos/videos/documents that marks a milestone complete
- **+ Milestone** to create new goals with an age band
- **+ Note** to add freeform observations/records

### Adding Events

The **+ Event** button opens a form for recording significant moments:

1. Describe what happened (title + optional details)
2. Select the age band
3. Optionally **link to a pending milestone** — the event marks it complete automatically
4. Attach multiple files (images, videos, PDFs, documents)
5. Save — the event appears in Notes & Observations with attachments accessible via 📎

This creates a living record: milestones aren't just checked off — they're documented with evidence of the moment they occurred.

### Gallery (photos & videos)

Each child has one private **Gallery** — a peer section under the profile,
alongside Early Growth Markers. It's the single canonical home for that child's
photos and videos.

- **Add media** — on a phone the **+ Add media** button opens the native
  chooser so you can either capture the moment live (camera) *or* pick an
  existing photo/video from the library; on desktop it's a file picker.
- **View** — photos show inline; videos play with native controls (seek,
  fullscreen). Filter by All / Photos / Videos / Docs.
- **Annotate / delete** — add an observation note to any item, or remove it.
- **Large videos** upload directly to S3 (bypassing the app's request-size cap),
  so full-length phone clips work; smaller files use the fast buffered path.

**Per-objective media.** On any Child Development objective, the **📷** panel
lets you attach a photo/video *to that goal*. It appears both on the objective
**and** in the child's Gallery, and it is **kept even if you later remove the
objective or deactivate the age group** — removing an objective only unlinks the
media, it never deletes it.

Media is private and profile-scoped: read-only (grandparent) accounts can view a
child's Gallery but cannot upload, edit, or delete.

### Contacts (recipient directory)

Each child has a **Contacts** section — the people you may share updates with
(pediatrician, therapists, teachers, family). It's the address book the Email
and SMS features draw on.

- **Add a contact** with a name, an email and/or a phone number, and a **role**
  (Pediatrician, Speech/Occupational Therapist, Educator, Caregiver, Family,
  Guardian, Emergency Contact, …). Roles that have sub-types show a dependent
  second dropdown — e.g. **Family → Mother / Father / Grandparent / Aunt / Uncle /
  Sibling / Cousin / Godparent / Step-parent**.
- **A role label is not a permission.** Classifying someone as "Pediatrician"
  or "Family" does not give them access to anything — it only helps you organize.
  You choose exactly what to send, every time.
- **Per child.** A contact is linked to a specific child; the same pediatrician
  can be linked to two children with different purposes. Groups are a selection
  aid, not a distribution authorization.
- **Verification.** An email or phone can be verified: the app sends a one-time
  code (email verification is live; SMS verification activates once texting is
  provisioned). Unverified methods are clearly labeled.

Read-only (grandparent) accounts can view contacts but cannot add, edit, verify,
or remove them.

> **Sharing media:** media is sent as **expiring, revocable share links**, not
> as public files — so a photo or video opens for the recipient but the original
> stays private and access can be withdrawn. The Email Center (below) sends
> these links today; SMS sending is planned (`next_steps/02_backlog.md`, item C1).

### Email Center (parent accounts only)

Open it from a child's **Gallery**. It sends a short update about that child to
people in the Contacts directory.

- **Compose from what you pick.** Choose recipients, the facts to include
  (milestones, development objectives), and any photos or videos. Nothing is
  added automatically. Private worries and notes are never included.
- **Role-based limits.** Each recipient's role has its own template and allowed
  content. For example, a Family contact can't be sent therapy or diagnosis
  details. Clinical and family recipients go in separate drafts.
- **Exact preview, then explicit send.** The preview shows each recipient,
  the subject, the body, and which photos are attached versus sent as links.
  Photos attach only while the whole message stays under 10 MiB. Videos and
  larger images go as share links that expire after 7 days.
- **One email per recipient.** Group sends go out individually, so nobody sees
  anyone else's address.
- **Honest status.** "Submitted" means SES accepted the message. Delivered,
  bounced, and complaint statuses come from SES events. Addresses that bounce
  or complain are suppressed. There is no inbox; this is outbound only.
- **Daily cap.** Sending stops at 200 emails a day by default
  (`EMAIL_DAILY_SEND_CAP`).
- **Optional AI draft.** When `BEDROCK_DRAFT_ENABLED=1`, an **Assemble Draft**
  action writes a draft from the facts you selected (Amazon Bedrock, default
  model Nova Lite, 25 drafts a day by default). You still review and send it
  yourself. This is off unless enabled.

### Printable development evidence

On **Child Development**, an age group's printed stage sheet can include an
evidence appendix after the checklist. Evidence is opt-in per objective: up to
two photos and one video, chosen from the child's Gallery. Videos print as a
cover card with a link back into the app (login required), never a public or
S3 link. Uploading a file that's already in the child's Gallery offers to reuse
it instead of storing a copy.

### Bounty Board (Family Economy)

The 💵 Bounty Board has four sections:

**Eligibility Banner** — Shows current tier (Bronze/Silver/Gold/Platinum) based on behavior incidents. Children start at Bronze and must earn positive incidents to climb tiers:
- ≥ 90% positive → Platinum (can propose projects, negotiate rates)
- ≥ 70% positive → Gold (larger projects requiring skill)
- ≥ 50% positive → Silver (property and organization tasks)
- < 50% positive → Bronze (household help at entry level)

**Earnings Summary** — Total earned, paid out, pending payout, bounties completed.

**Behavior Incidents** — Record positive demonstrations or violations for 6 traits (Integrity, Honesty, Responsibility, Respect, School Effort, Citizenship). The ratio of positive to total incidents over the last 30 days determines tier eligibility.

**Bounties** — Create tasks by tier with dollar amounts and age bands. Full CRUD: edit any field including status (can go backward). Status cycles: Available → Claimed → Complete → Paid.

- **Repeatable bounties** use diminishing returns ("Dark Souls" decay): each completion divides the reward by a configurable divisor (default ÷2). The child sees the decayed value and completion count. An optional reset period restores full value after N days.
- **One-time bounties** pay once and stay paid.

**🎁 Wishlist** — The child adds items they want to save toward. Each shows a progress bar based on total earnings vs. item cost. Status: 💭 Saving → 👍 Approved → ✓ Purchased.

**💰 Fund Tracker** — Earmarked money that draws down over time (e.g., the $10K insurance fund from Earn Your Car). Create a fund with a starting balance, then log disbursements as they happen. A progress bar shows remaining balance draining toward zero. Each transaction records amount, description, date, and running balance. Prevents the "invisible money" problem where a parent subsidizes something without the child seeing the drawdown.

**Seeded Civic Fact Sheet Bounties** — Pre-loaded bounties under the Civic & Institutional pillar that progress from observation through structural action:

- **Social Need Fact Sheet** (Bronze → Silver → Gold) — The child identifies a concrete social need in their observable world and documents what they actually did about it. Cites CCC §1928–§1942 (social justice, solidarity, subsidiarity, common good). Repeatable with decay (÷2–÷3) to prevent farming the same observation.
- **Social Justice Fact Sheet** (Platinum → Diamond) — The child identifies a structural injustice, distinguishes charity (symptom relief) from justice (changing the condition), and engages the responsible institution or decision-maker. Requires sustained action and measurable outcomes — not proposals.

Both enforce the same rule: **what you did, not what you could do.**

### Programs

17 structured bounty tracks, each with phased progression and a completion reward:

| Program | Phases | Completion Reward |
|---------|--------|-------------------|
| 🎖️ Military Preparation | 5 (Orientation → Decision) | $2,000 (Ironforged) |
| ⛪ Catholic Practices | Weekly/Seasonal/Service | $2,000 (Legendary: 4×4×14×48) |
| 🧠 Formation Study | Life Cards/Belonging/Books/Institutions | Per-bounty |
| 💒 Marriage Prep (Catholic) | 4 (Discernment → Sacrament) | $10,000 (Covenant) |
| 💍 Marriage Prep (Secular) | 4 (Self-Assessment → Commitment) | $10,000 (Covenant) |
| 🚗 Earn Your Car | 5 (Literacy → Licensure → 7-Year Streak or Early Match) | $15K transportation budget (Ooh Shiny) |
| 💪 Physical Fitness | Assessments + Milestones | $500 (Platinum) |
| 🏙️ 311 Civic Service | 4 (Awareness → Leadership) | $500 (Diamond) |
| ⚖️ Jury Duty & Case Review | 4 (Fairness → Teaching) | Per-bounty |
| 🗳️ Civic Chain of Command | 5 (Layers → Map → Elections → Capstones → Readiness) | $500 (Diamond) |
| 📜 Revolutionary Minds | 5 (Orientation → Immersion → Depth → Synthesis → Application) | $500/summer |
| ⛰️ Ten Commandments Formation | 4 (Learn → Deep Study → Applied Ethics → Teach) | $950 |
| 🌐 Foreign Influence & Democratic Discernment | 5 (Advertising → Media → Elections → Policy → Teaching) | $335+ |
| 🏆 Sportsmanship & Competitive Character | 5 (Rules → Lose Well → Win Well → Lead → Full Arc) | $265 |
| ✍️ Speculative Writing & Consequence Fiction | 3 tracks (Rome Sweet Rome, Black Mirror, Temple Clearing), Bronze → Platinum | $100 per track final project |
| ⚖️ Just War Ethics | 5 (Fair Fight → Judging Cases → Both Sides → Refusal & Restraint → Teach) | $150 (Diamond) |
| 🏰 City of God (Spiritual Warfare) | 5 (Two Loves → Ordo Amoris → Spot the Accuser → Defend the Rungs → Guard the House) | $150 (Diamond) |

Programs close out upon completion — all bounties retire when the capstone is paid. Bounties within programs support prerequisites (bounties that must be completed before others unlock).

### Discernment & Reflections

10 journal categories for the child's evolving understanding of fundamental domains:

| Category | Question |
|----------|----------|
| 🫀 Health | What is my body doing and what does it need? |
| 📐 Math | What mathematical patterns govern my decisions? |
| 🔬 Science | How do I know what I think I know? |
| 🏛️ Civics | What systems am I participating in? |
| 🤝 Relationships | Who am I becoming because of the people around me? |
| 🕯️ Faith | What do I believe about what I cannot see? |
| ⚓ Tradition | What was built before me and what breaks if I tear it down? |
| ⚖️ Law | What rules bind me and what is the difference between legal and just? |
| 🕸️ Network | What holds this group together and can I survive alone if I must? |
| 📣 Calling | What is pulling me toward this path and what does the full picture look like? |

Each category has a linked **Earn While You Learn** bounty. The child claims a category-specific prompt, writes and saves a thoughtful reflection, then advances the bounty from claimed to complete to paid. Reflections stack over time, so the child revisits the same questions with deeper understanding at each age.

### User Roles

| Role | Who | Can Do |
|------|-----|--------|
| `admin` | Parent | Full CRUD on all profiles, manage users, score behavior, manage bounties |
| `child` | The child | View own profile, add notes, claim bounties, manage wishlist |
| `readonly` | Grandparents, family | View assigned profiles only |

### Managing users (admin)

Admins manage accounts from **Manage users** in the dashboard header (`/users`):

- **Add a user** with a name, username, email and role. Nobody, including the admin, ever types or sees a
  password. The person gets a one-time link by email (valid 72 hours) and chooses their own. If you'd rather
  not email, uncheck the box and the screen shows you the link once to pass on yourself.
- **Status** on every row: Active, Waiting for password, Link expired, or Disabled.
- **Resend invite** (emails a fresh link; the old one stops working) or **Get link** (shows it instead).
- **Edit** the name, email and role. A role change signs that person out. A child login that owns a profile
  can't change role until you unlink it; the same panel links and unlinks a child to a profile.
- **Disable / Enable** turns a login off and ends its sessions at once. Nothing the person owns is touched.
- **Delete** needs the username typed back, and is refused while anything still points at the account.
- You can't disable, demote or delete yourself, and you can't leave the app with no active admin.

The older route is still there: `POST /api/auth/register` (Swagger at `/docs`) and `provision_user.py`.

### Data Persistence

All data lives in `app/backend/life_plan.db` (SQLite). This file persists across restarts. Do not delete it unless you want to reset everything.

### Mobile Access

The app is responsive. On a phone, navigate to `http://<your-machine-ip>:8000` and bookmark it to the home screen. It works as a pseudo-app with no install required.
