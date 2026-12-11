# User guide: the compliance calendar demo

Owner: `@devops.eng` (`*document-user-guide`). Written for **someone trying the live demo** (for example a reviewer of this
project) first, and for someone running it on their own machine second. The words in quotation marks below are copied from
the pages as built on 2026-12-11, so you can find them on screen.

> **Live demo: <https://compliance-calendar-demo.onrender.com>**
> Mock data, a fictional fund, no AI model is called, nothing costs money. The first visit can take up to a minute while
> the free host wakes up.

---

## 1. Product overview

### What it does

Investment funds receive their filing duties as legal text. Today a compliance specialist reads that text and turns it into
deadlines by hand. This demo tests a safer split of the work: **AI drafts, people approve, code calculates.**

For one fictional Luxembourg fund (Bramblegate Credit Opportunities SICAV, `FND-DEMO-01`):

1. **AI drafts the rules.** One agent reads mock regulatory paragraphs and writes each filing rule, quoting the exact words
   it relied on. A second, separate agent checks every draft against all the sources and flags where they disagree. It never
   changes a rule.
2. **The specialist checks the rules (gate G1).** They approve or reject each rule against its quote.
3. **The specialist confirms what applies (gate G2).** A third agent says whether each approved rule applies to this fund,
   citing the fund's facts. The specialist confirms, overrules, or decides where the AI "can't tell".
4. **Code calculates the dates.** No AI works out a date.
5. **The specialist publishes (gate G3).** Only then does the General Partner see the calendar.

### Who it is for

| Role | What they do in the demo |
|---|---|
| **Compliance specialist** | Runs a review, decides at the three gates, publishes the calendar |
| **General Partner / Fund Manager** | Reads the published calendar. Cannot change anything |

### What it is not (limits you will meet)

- **Stand-in agents only on the live site.** The three "AI" steps return fixed test answers, so every review drafts the same
  7 rules. Every page says "Stand-in agents". Real models were run only on the project owner's machine; those results are
  in [`qa.md`](../2.build/qa.md).
- **Mock data and mock sign-in.** No password. Anyone with the link can choose either role.
- **One shared site, reset often.** All visitors share one copy, and its data is wiped whenever the host restarts (after
  15 idle minutes, or on any update). You may see someone else's review, or find your own gone.
- **One review at a time.** A new review cannot start while another is in progress (see Troubleshooting).
- **Dates not legally checked.** The pages say so: "the way deadlines are counted ... has not yet been checked against the
  legal texts". Nothing here is legal advice.
- **No audit log page.** Every decision and refused attempt is written to an add-only audit log in the database, but no
  page shows it.
- **Not built:** filing status, notifications, more than one fund or framework, real accounts, Retry after a failed review.
- **Known quality misses with real models** (not visible on the live site): three of the measured criteria missed their
  target in the baseline evaluation (EC-001, EC-002, EC-004). See [`qa.md`](../2.build/qa.md).

---

## 2. Prerequisites

**For the live demo:** a current desktop browser (Chrome, Edge, Firefox or Safari). Nothing to install, no account. The pages
use no JavaScript at all. They load one font from Google Fonts.

**To run it on your own machine:** see section 3.

---

## 3. Installation (your own machine)

Skip this section if you are using the live demo. The full version, with every setting, is
[README "Getting started"](../../README.md#getting-started).

**You need:** Git, [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you; the app needs Python 3.12 or 3.13),
and `make` (already on macOS and Linux). No API key.

```bash
git clone <this repository's URL>
cd capstone
make install            # creates the .venv folder with Python 3.12 and installs the app
cp .env.example .env    # your local settings; git never saves this file
```

Open `.env` and set `SESSION_SECRET` to any long random value, for example the output of
`python3 -c "import secrets; print(secrets.token_hex(32))"`. **Leave `AGENTS_MODE=stand_in`.**

```bash
make run                # then open http://localhost:8000 ; stop with Ctrl+C
```

**Check it is up:** <http://localhost:8000/health> answers `{"status":"ok"}`.

**Settings by name** (in `.env`; values only where they are not secret): `AGENTS_MODE` (`stand_in`), `SESSION_SECRET`,
`SESSION_COOKIE_SECURE` (`false` on your machine), `STAND_IN_UNIT_PAUSE_S` (seconds each stand-in step waits, default 1),
`DATABASE_PATH` (default `data/app.db`). The model settings (`OPENAI_API_KEY`, `LLM_MODEL_*`, `SPEND_ACTIVITY`) are for the
project owner's measured runs only. Leave them alone.

**Start again from nothing:** stop the app and delete `data/app.db`.

---

## 4. Getting started: one full review in about 10 minutes

This is the path the project's main automated test follows. The choices below are suggestions; any valid choice works.

### Step 0. Sign in

On the first page, choose **"Sign in as the compliance specialist"**. (The other button, **"Sign in as the General Partner /
Fund Manager"**, comes at the end.)

You land on **Filing rules**. If a review is already listed as in progress, someone else may be using the site; see
Troubleshooting.

### Step 1. Start a review ("AI drafts the rules")

Under **Start a new review**:

- Tick **"Add the demo rule (rule 7)"**. It adds one rule that looks plausible but must not be approved, so you can see the
  safety check work.
- Leave **"Make step 1 fail (demo)"** unticked for now.
- Press **Start a new review**.

The review page fills in item by item, about 15 seconds in all. When it says **"The rules are ready for you to check"**,
press **Check the rules**.

### Step 2. Check the rules (gate G1)

The page lists 7 rules. Each one shows **"The source says"** (the quote), the full source paragraph, **"Checker flags"**, and
**"The AI's reading"** (what, how often, when, sent to whom, who files).

For each rule choose **Approve** or **Reject**:

- **To approve**, also choose what happens **"If the deadline falls on a weekend or holiday"**, for example **"Move to the
  following working day"**. Where the page asks **"Who files this? The source doesn't say."**, pick a party, for example
  **Fund administrator**.
- **Rule 3 (Audited annual report)** carries a flag: **"two sources disagree"** (the law says six months, a practitioner
  guide says four). You can still approve it, but you must write why, for example "The law sets the deadline; the guide is
  not binding."
- **Rule 7 (the demo rule)**: try **Approve** first. The page refuses: *"This rule can't be approved. The quote is genuine,
  but it doesn't say what this rule claims, so there's no legal basis for it."* Now choose **Reject**, give a reason such as
  "Quote doesn't support the rule", and press **Reject rule**.

Read **"Check nothing was missed: paragraphs that no rule uses"** at the bottom, then press **Finish checking**. Rule
decisions cannot be changed after this.

### Step 3. Confirm what applies (gate G2)

After a few seconds, press **Confirm what applies**. Each approved rule shows the AI's answer (**applies**, **doesn't
apply** or **can't tell**), **"Why AI says this"**, and the fund facts it cites.

- For a clear answer, choose **"Confirm"** and press the button (**Add to the calendar** or **Leave it off**).
- **Statistical report A01** says **"AI: can't tell"**, because the fund's registration in Spain is not confirmed. Choose
  **"Yes, add it until someone confirms"** and write a short reason. Its dates will be marked **"May not be required"**.

When the page says **"All 6 answers decided"**, press **Finish and calculate dates**.

### Step 4. Check the calendar and publish (gate G3)

The page shows **22 dates**, calculated by code. Some marks are for you only, such as **"Moved off a weekend"** and
**"Depends on open question OQ-7"**.

Read **"What's not in this calendar"**: the rule you rejected and the paragraphs no rule uses. Then:

1. Choose **"Yes, publish it"**.
2. Tick the box **"I've read the ... rejected rules and the ... unused paragraphs above"**. (Publishing without the tick is
   refused.)
3. Press **Publish calendar**.

The review now says **"Published"**.

### Step 5. See it as the General Partner

Press **Sign out**, then **"Sign in as the General Partner / Fund Manager"**. The **Compliance calendar** shows:

- **Due next** and **Entries in 2027: 22**.
- **Month**, **Year** and **List** views. 4 entries carry **"May not be required"**, with a note that this "does not mean
  that any registration or marketing is permitted".
- For each entry: what, who files, a short rule line (for example "Monthly rule: due 10 calendar days after month end.")
  and the source paragraph with its quote.

The General Partner sees no drafts, flags, specialist-only marks or review status, and is refused if they try a specialist
page.

---

## 5. Everyday use

| You want to | Do this | What you see |
|---|---|---|
| See a failed review | Tick **"Make step 1 fail (demo)"** when starting | Step 1 stops, the review ends as failed, and the page offers a new review |
| Stop a review part-way | On the review page, **Abandon review**, with a reason | The review ends. Nothing is published, nothing is undone |
| Close without publishing | At step 4, choose **"No, don't publish"** and say what needs to change | The General Partner keeps seeing what they saw before |
| Publish a newer calendar | Run a new review and publish it | It replaces the previous one for the General Partner |
| Check the cost | The review page shows **"Model cost so far"** | Always US$0.00 here (stand-in agents) |

### Reading the pages

- **"Your turn"** in the four-step bar means the review is waiting for you. **"Not started"** and **"Done"** mean what they say.
- **"Quote check: passed"** means the quote appears word for word in the source paragraph. It does not mean the rule is right;
  that is your check.
- **A checker flag** is the second agent pointing out a disagreement. It never settles it. Approving over a flag needs a
  reason.
- **"AI: can't tell"** names what is missing (under **"What is missing"**). The AI is designed to say this rather than guess.
- **"Only you see this"** marks a note that the General Partner will not see.

### When something is refused

A refused action changes nothing. The top of the page says **"Not done."** and points to the reason, which is shown beside
the item, with a **Go to ...** link. Fix what it says and try again. Every refused attempt is recorded in the audit log.

---

## 6. Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The page takes up to a minute to load | The free host sleeps after 15 idle minutes | Wait; later pages are quick |
| Your review has gone, or the calendar says it is being prepared | The host restarted and its data was wiped | Start a new review |
| "Review N is still in progress, so a new review can't start" | Only one review runs at a time, and the site is shared | Open that review from **Filing rules** and finish it, or **Abandon** it while it waits at a step |
| "We can't find that page" | Wrong address, or the review no longer exists after a reset | **Go to Filing rules** |
| A General Partner sees "You don't have access to this" | Specialist pages are for the specialist role only | Sign out and sign in as the specialist |
| "The lists of rejected rules or unused paragraphs are not the ones shown when you ticked the box" | Something changed since the page loaded | Reload step 4, read the lists again, tick again |
| (Own machine) "Address already in use" | Another program uses port 8000 | Stop it, or run on another port (README, Troubleshooting) |
| (Own machine) A review stuck on "working" after a restart | The app marks an interrupted review as failed on start | Start a new review |

**Logs:** on your own machine, the terminal running `make run` shows one line per request; decisions are in the audit log
inside `data/app.db`. On the live site, only the project owner can see the host's logs.

---

## 7. Deployment notes (for the project owner)

- **Runbook:** [`deploy.md`](deploy.md). Host: Render, free plan, from `render.yaml`. The host runs stand-in mode only,
  holds no model key and does not install the agent library. A start-up check refuses to start if a key or real mode ever
  appears.
- **Updates:** each push to `main` deploys automatically, but only after every automated check passes.
- **Check the live site:** `scripts/smoke_host.sh https://compliance-calendar-demo.onrender.com` (16 checks).
- **Rollback, in short:** to take the site offline at once, use **Suspend** in the Render dashboard. To go back to an
  earlier version, use **Rollback** on one of the two most recent deploys. There is no data to restore: the database starts
  empty every time. Details in [`deploy.md`](deploy.md), section 7.

---

## Sources

- The live pages, walked through end to end on 2026-12-11 on a local stand-in copy of `main` (`f9c2aa4`) with a throwaway
  database: sign-in, Filing rules, review status, G1 (including the demo-rule refusal), G2, G3 (including the
  acknowledgement refusal), publish, the General Partner calendar, and the General Partner refused on a specialist page.
- [`README.md`](../../README.md) (Getting started, Settings, Troubleshooting), [`deploy.md`](deploy.md),
  [`ux.md`](../2.build/ux.md) (pages 1 to 7, section 5), [`qa.md`](../2.build/qa.md) (evaluation results),
  [`prd.md`](../1.define/prd.md) (scope), `.env.example` (setting names only).

## Assumptions

- The live site runs the same code as `main`. Not checked page by page on the live site today; only its sign-in redirect was.
- "About 15 seconds" for step 1 assumes the host's default pause of 1 second per item.
- The suggested choices in section 4 give 22 dates, 4 marked "May not be required", as in the project's main test. Other
  choices give other counts.

## Open Questions

1. **The General Partner's "Why" (for `@ux.designer` and `@frontend.eng`).** At G2 the page tells the specialist "the
   General Partner will read AI's reasoning above as the explanation", and asks for a reason "written for a non-lawyer". The
   spec ([`ux.md`](../2.build/ux.md), page 7, item 7) also says the reason is shown as the "Why". The built calendar shows
   only a rule summary and the source (`backend/services/calendar.py`, the `why` field); neither the AI's reasoning nor the
   specialist's reason appears. Either the page or the promise should change. This guide describes what is built.
2. **Wording slips (for `@ux.designer`):** "1 of them need your decision" (review page); "Nobody has confirmed Whether the
   fund is registered ... in Spain.." (capital W, two full stops, G2); "I've read the 1 rejected rules" (G3).
3. **README is stale on one line:** it says evaluation reports go to a folder that "is not git-ignored". It has been ignored
   since the deploy (SEC-002, `deploy.md`).
4. **No audit log page.** Should a reviewer be able to see the audit log? Today it is only in the database.

## Audit

- 2026-12-11 · persona `devops-eng` · action `document-user-guide` (operator request) · `AAMAD_TARGET_RUNTIME=crewai` (from
  `aamad.config.yml`); the live host runs `AGENTS_MODE=stand_in` · branch `devops-eng/user-guide` in its own worktree, from
  `origin/main` `f9c2aa4`. Ran the app locally in stand-in mode on a scratch database (not `data/app.db`); no model call, no
  key, `.env` not read. Docs only; no code or config changed.
