# UX review: the stubbed UI (B5 pages, light visual pass)

Rendered review of the seven pages, 403 and 404 against the approved contract. Method:
`.cursor/skills/product-design/SKILL.md` (Review mode). An agent's own reading is not the
acceptance decision; the operator's Human judgment pass is (§4).

## Input Requirements

**UX specification**: `project-context/2.build/ux.md` (approved 2026-11-16; the operator keeps it
in `2.build/`, ux.md Open Question 2).
**PRD / stories**: `project-context/1.define/prd.md` (through `ux.md` and `sad.md`; nothing taken
beyond them).
**frontend.md**: `project-context/2.build/frontend.md` (approved 2026-11-17).
**Renderer**: the real app (`uvicorn`, stand-in agents, `STAND_IN_UNIT_PAUSE_S=1`, temporary
database) driven over HTTP; pages saved as the server rendered them and screenshotted with headless
Chrome 157. The 360 px view is a 360 px `<iframe>`, because desktop Chrome will not open a window
that narrow.
**Viewports inspected**: 1280 px and 1024 px (specialist pages), 360 px (General Partner calendar).
**Compared with**: the mock-ups in `docs/prototype/` side by side at 1280 px (`run-status`,
`review-rules`, `frameworks`), added after the operator found H-008. The first pass compared the
pages with ux.md's wording only.

## 1. Scope

- **Exercised, rendered:** sign-in; Filing rules (empty, active, populated); review status
  (running with units filling in, refresh off, your turn, published, failed); Check the rules
  (at G1, after two decisions, unstyled); Confirm what applies (at G2); Check the calendar and
  publish (at G3); calendar (General Partner empty, General Partner published, specialist); 403.
- **Exercised through the test client only (HTML, not screenshotted):** every step page before,
  at and after its step; abandoned review; G1 "ended before this step"; 404; server error page
  (template only). 12 page tests in `tests/tier2/test_pages.py`.
- **Not tested:** any refusal on the page other than `FORBIDDEN` (the stub services refuse
  nothing until B2, H-036 V-12); keyboard pass by hand; screen reader; automated accessibility
  scan; visual regression; Firefox and Safari; the `:has()` fallback in a browser without
  `:has()` (checked only as markup).
- **Evidence:** `project-context/2.build/evidence/` (13 screenshots, listed in its README). The
  first-pass images named below were in the session scratchpad and are replaced by that set:
  `01-sign-in-1280`, `04b-running-still-1280`, `07-review-status-your-turn-1280`,
  `08-check-rules-1280`, `08u-unstyled-1280`, `10-confirm-applies-1280`, `11-publish-1024`,
  `13-gp-calendar-360`, `frame360-600` (the real 360 px view), `16-review-status-failed-1280`,
  `17-filing-rules-populated-1024`/`-1280`, `grey-1280` (greyscale).

## 2. Functional gate

| ID | Route | State | Viewport | Result | Evidence | Notes |
|----|-------|-------|----------|--------|----------|-------|
| F-001 | `/sign-in` → `/specialist/runs` | sign in as specialist | 1280 | passed | `01-sign-in` | Two equal buttons, nothing preselected |
| F-002 | `POST /specialist/runs` → status | start with the demo rule | 1280 | passed | `04b-running-still` | Lands on step 1 "In progress", brass pill "AI is drafting the rules", "Last updated at 08:14:51." |
| F-003 | `/specialist/runs/{id}` | running, units one by one | 1280 | passed | `04b-running-still` | Two Done, one Running, two Waiting with the 1 s pause; refresh links shown |
| F-004 | `/specialist/runs/{id}?refresh=off` | refresh off | — | passed | page test `test_refresh_only_while_working` | No reload; "Automatic refresh is off." |
| F-005 | status → `/g1` | your turn | 1280 | passed | `07-…`, `08-check-rules` | One primary link "Check the rules"; sidebar "Your turn" |
| F-006 | `/g1` | answer-first form | 1280 | passed | `08-check-rules` | Only the question shows until an answer is chosen (`:has()` in Chrome) |
| F-007 | `/g1` → `/g2` → `/g3` → publish | happy path | 1280, 1024 | passed | `10-…`, `11-publish-1024` | Each "Finish" lands on review status, then the next step |
| F-008 | `/calendar` (General Partner) | nothing published | — | passed | page test `test_empty_calendar_shows_only_the_message` | The fixed message only |
| F-009 | `/calendar` (General Partner) | published | 360 | passed | `frame360-600` | Rows stack with labels; no sideways scroll; no moved or OQ-7 mark |
| F-010 | `/specialist/runs` as General Partner | 403 | — | passed | `15-403` (HTML), Tier 1 tests | "No access" title, "Go to the calendar" |
| F-011 | start with "Make step 1 fail (demo)" | failed | 1280 | passed | `16-review-status-failed` | Without-Retry page; step 1 "Failed"; only "Start a new review from Filing rules" |
| F-012 | `POST …/abandon` | abandoned | — | passed | smoke run (HTML) | "Abandoned at step 2 (You check the rules)." Reason and time wait for H-036 V-6 |
| F-013 | demo rule "Approve rule" | refused on the page | — | **not tested** | — | Needs B2 + B7 (`DEMO_ROW_NOT_APPROVABLE`); the stub records the approval |
| F-014 | any other refusal (`RUN_ACTIVE`, `REASON_REQUIRED`, …) | refused | — | **not tested** | — | Needs B2; templates have the slots (H-036 V-12) |

## 3. Mechanical gate

| ID | Check | Tool | Result | Evidence | Notes |
|----|-------|------|--------|----------|-------|
| M-001 | Keyboard, primary task | real key events (DevTools protocol, headless Chrome 157) | passed, with findings K-1 and K-2 | focus-order log (session scratchpad) | Sign in → start with the demo rule → approve rule 1 (weekend option, who files) → reject the demo rule with a typed reason → finish → "can't tell" with a reason → finish → publish with the box ticked: all with Tab, Shift+Tab, arrows, Space, Enter and typing. Repeated in the operator's own Chrome (Claude in Chrome, 17 Nov 2026): sign-in, skip link, start with the demo rule, "Stop automatic refresh" as the first Tab stop, approve rule 1, switch rule 2 to Reject with the right arrow, typed reason, "Reject rule": all passed, focus ring visible throughout |
| M-002 | Visible focus | real key events + screenshots | passed | `01-skip-link-focused`, `05-answer-chosen` (scratchpad) | Every Tab stop on 9 pages matched `:focus-visible` with the 2px orange outline, was visible and on screen; the skip link appears on the first Tab and leads into the main content |
| M-003 | Contrast spot check | — | **not tested** | — | Only style-note token pairs are used (measured in `style-note.md`); no tool run on the pages |
| M-004 | Target size | screenshots | passed (visual) | `08-check-rules`, `10-…` | Answer options and buttons 40 px tall; checkboxes 18 px inside a full-width label |
| M-005 | Automated a11y scan | — | **not tested** | — | No scanner installed |
| M-006 | Visual regression | Playwright Test 1.64.1, Chromium | passed | `tests/visual/visual.spec.js`, `tests/visual/visual.spec.js-snapshots/` | Baseline v1 committed 17 Nov 2026 (24 snapshots); calendar v3 and the view snapshots added 17 Nov 2026 (26 in all), after the operator accepted H-006 for it. Stable on a second run; a deliberate 2px change fails it. H-036 refresh of 18 snapshots approved 17 Nov 2026; all 26 pass |
| M-007 | Status not by colour alone | greyscale screenshot | passed | `grey-1280` | Every pill and step state reads as a word |
| M-008 | Works unstyled | stylesheet removed | passed after fix | `08u-unstyled-1280` | Reading order intact; see H-003 |
| M-009 | Nothing preselected; no `required`/`disabled`/`pattern` | page tests | passed | `test_nothing_is_preselected_on_any_page`, `test_no_browser_checks_on_forms` | UX-004, UX-011, ux.md §1.2 |
| M-010 | No internal words on screen | page test | passed | `test_no_internal_words_on_screen` | UX-019 |
| M-011 | No horizontal scroll at 360 px | screenshot | passed | `frame360-600` | UX-012 |

### 3b. Visual regression

- **Command:** `cd tests/visual && npm run test:visual` (Playwright starts the app on port 8777, fresh
  database, stand-in agents, pause 0).
- **Browser and widths:** Playwright Chromium (headless shell 156), light scheme, `en-GB`; specialist
  pages 1280 and 1024 px, sign-in and the General Partner's calendar 1280 and 360 px.
- **Snapshots:** `tests/visual/visual.spec.js-snapshots/` (24, named page-state-width; the file name
  carries the platform, `-darwin`). Dynamic text (run IDs, today's date, times) is replaced with fixed
  placeholders before each picture; animations disabled; `maxDiffPixels` 150, `threshold` 0.2.
- **Check of the check:** a second run matched all 24; making every H1 2 px larger failed with
  12,343 pixels different; the stylesheet was restored from the commit.
- **Baseline status:** **v1 committed**, 17 Nov 2026. The operator accepted the open high-severity
  H-006 for this baseline (see H-006). When H-036 and B2 fill the empty columns and lists, the
  step 4 and calendar snapshots change: propose that refresh with `*update-visual-baselines` and
  wait for approval.
- **Last baseline Audit:** v1 · 2026-11-17 · `@frontend.eng` · operator accepted H-006 for it.
- **Calendar baseline v2** · 2026-11-17 · `@frontend.eng` · operator approved all 4 refreshes:
  `07-calendar-gp-published-1280`, `07-calendar-specialist-published-1280`,
  `07-calendar-gp-published-360` (week grid and month grouping) and `07-calendar-gp-empty-360`
  (v1 had captured the sidebar empty-gap bug at phone width; fixed in `58760c1`). The other 20
  snapshots stay v1. The H-006 refresh of the step 4 and calendar snapshots is still to come.
- **Wordmark refresh** · 2026-11-17 · `@frontend.eng` · operator approved: the 24 snapshots with the
  sidebar, after the wordmark lost its default underline (`ab85e33`). The change fitted inside the
  150-pixel tolerance, so the check stayed green; the baselines were refreshed anyway so the full
  tolerance is available again. A difference image confirmed the underline was the only change; the
  two sign-in pictures were identical and not touched.
- **Calendar baseline v3** · 2026-11-17 · `@frontend.eng` · operator approved all 5: page 7 like the
  mock-up (summary row, one calendar with the Month / Year / List switch, Month by default).
  Refreshed `07-calendar-gp-published-1280`, `07-calendar-specialist-published-1280`,
  `07-calendar-gp-published-360`; new `07-calendar-gp-list-view-1280` and
  `07-calendar-gp-year-view-1280`. 26 snapshots in all; fonts pinned for the tests (M-012).
- **H-036 refresh: approved** · 2026-11-17 · `@frontend.eng` · operator approved all 18. With
  H-036 (V-1 to V-11) and B2 on main and the interim lookups deleted (H-045), 18 snapshots differ:
  exactly the 18 in H-036's Outcome. Each was compared with its baseline side by side and every
  change traced to a server field (review number, counts, published time, ended-because sentence,
  G1 evidence and unused paragraphs, G2 cited facts and approved rule, G3 entry columns and lists,
  calendar Who files and Why) or to stand-in data the backend changed on purpose (entry 2 now
  moves from Sun 18 to Mon 19 Apr 2027). The other 8 are pixel-identical. Nothing re-recorded.
  Candidates made again after the H-014 and H-015 fix (`c84d181`): the same 18, the two fixes
  visible, every page at its screen width. Made once more from the committed code, then exactly
  those 18 copied over their baselines; the visual check passes on all 26.
- **Review status (published) v2** · 2026-11-17 · `@frontend.eng` · operator approved
  `03-review-status-published-1280`: the unit cards in one row with their tops aligned (`93745d3`).
  An earlier refresh of the same snapshot was rejected (cards still not aligned; frontend.md Open
  Question 11).

## 4. Human judgment gate

Found and fixed by `@frontend.eng` during this review. **The operator's own pass is still owed**:
this table is the agent's reading, not the acceptance decision.

| ID | Finding | Route | State | Viewport | User impact | Severity | Resolution | Evidence |
|----|---------|-------|-------|----------|-------------|----------|------------|----------|
| H-001 | Units table heading ran into its intro line ("Drafting the rulesThe first AI…") | review status | any | 1280 | Reads as one garbled line | medium | fixed (`2a46163`) | `07-…` before, `04b-…` after |
| H-002 | Row headers kept a divider on the last row; looked heavier than cells | all tables | — | 1280 | Visual noise | low | fixed (`2a46163`) | `08-…` before, `04b-…` after |
| H-003 | Unstyled, the two nav icons filled the page as black shapes | every page | unstyled | 1280 | Sidebar unusable if B6 is dropped | **high** | fixed (`2a46163`): size and outline on the SVG itself | `08u-unstyled-1280` |
| H-004 | Mark pills stretched across the Marks column | `/g3` | at G3 | 1024 | Labels read as bars | low | fixed (`2a46163`) | `11-publish-1024` |
| H-005 | "Review RUN-20261117-1" instead of "Review 4" | pages 2 to 6 | any | — | Machine ID on screen | medium | **closed 17 Nov 2026**: H-036 V-1 sends `review_number`; the candidates show "Review 1", "Review 2" | `02-…`, `03-…` candidates |
| H-006 | Empty "Who files", "Sent to", "Why" columns; empty "what's not in this calendar" lists even after a rejection | `/g3`, `/calendar` | at G3, published | 1024, 360 | The specialist cannot check what the General Partner will read | **high for the demo** | accepted for baseline v1, 17 Nov 2026 (operator). **Closed 17 Nov 2026: the gaps are filled.** In the candidates, step 4 shows Who files, Sent to, Why with its source, the moved dates, the rejected rule with its reason and the unused paragraphs; the calendar shows Who files, Why, source and quote. The snapshot refresh is proposed in §3b | `06-publish-at-step-*`, `07-calendar-*` candidates |
| H-007 | At 1024 px the sidebar stacks above the content (the mock-up breakpoint is 1100 px) | all | — | 1024 | Longer scroll; nothing breaks | low | fixed (`40be357`): breakpoint 960 px (operator, 2026-11-17) | `11-publish-1024` |
| H-008 | **Found by the operator.** Component sizes did not match the mock-ups: stepper boxes in place of the thin line, a 19 px status sentence in place of the 26 px panel heading, 13 px unit-group captions in place of 22 px headings, no avatar, one-column cards | review status, step pages | all | 1280, 1024 | The pages looked unlike the approved design | medium | fixed (`40be357`) with the mock-ups' own component styles (`.steps`, `.cta`, `.evidence`, `.avatar`) | `mock-run-status` beside `04b-running-still` |
| K-1 | **Keyboard.** While AI works the page reloads every 3 s and focus returns to the top; "Stop automatic refresh" is the 8th Tab stop, so it must be reached within 3 s | review status | AI working | 1280 | The control that makes the refresh acceptable (WCAG 2.2.1) is hard to reach by keyboard | **high** | fixed: "Stop automatic refresh" is the first Tab stop while refreshing; confirmed with real key presses and a page test | focus-order log |
| K-2 | **Screen reader (inferred, not tested with one).** Every decision group has the same legend, "What's your decision on this rule?", so moving between forms does not say which rule | `/g1`, `/g2` | at the step | — | Context lost when jumping between forms | medium | fixed: the rule's name is in each legend for screen readers only (page test); still to be heard with a real screen reader | page source |
| H-009 | **Week grid added (display-only).** Rendered at 1280 px (two months, "Due next" underlined, entries as chips) and 360 px (grid hidden, list grouped by month). Found and fixed while rendering: at phone width a short page stretched the stacked sidebar (empty gap); the month header row sat inset when the table stacked. **Baseline v1 had captured the sidebar empty-gap bug** (`07-calendar-gp-empty-360`); it is fixed now and the calendar baseline is v2 | `/calendar` | published | 1280, 360 | Layout gaps on phones | low | fixed (`58760c1`) | session screenshots |
| H-010 | **Found by the operator.** Unit cards on review status did not line up at the top: the stacked-card margin pushed every card after the first down, and at 1280 px the third card wrapped onto a second row | review status | any with several unit groups | 1280 | Cards look misplaced | low | fixed (`5a1ad3e`, `93745d3`): no margin inside the grid; always one row, stacked below 760 px | `03-review-status-published-1280` v2 |
| H-011 | **Page 7 did not behave like the mock-up (found by the operator).** The first B12 build stacked the chart, the views and the list, and its link-based switch reloaded the page. Rebuilt like `gp-calendar.html`: summary row, one calendar, a tab-styled radio switch that shows only the chosen view in place. Checked with real key presses (Tab to the switch, arrows change the view, focus outline visible, no reload) and a mouse click | `/calendar` | published | 1280, 360 | The calendar was hard to read | medium | fixed (`a3e71dc`) | session screenshots |
| H-012 | **Found by the operator.** After a decision on steps 2 and 3 the page reloaded at the top, so the specialist had to scroll back to find the next card | `/g1`, `/g2` | at the step | 1280 | Jarring; slows the review (ux.md §7 target) | medium | fixed (`0eed7b4`): lands on the next card to decide; measured 24px from the top, first Tab inside it | real-browser check |
| H-013 | **Found by the operator.** Switching calendar views made the page jump: a shorter view shrank the page under the scroll position (tabs moved from 85px to 451px on screen) | `/calendar` | published | 1280 | Jarring | medium | fixed (`e827a3e`): the section is at least one screen tall on wide screens; tabs stay at 80px through every switch | real-browser measurement |
| H-014 | **Found in the H-036 candidates.** The long "Ended because" sentence squeezes the other columns of the Reviews table, so "Review 2" and the start date wrap onto two lines | Filing rules | a failed review listed | 1280, 1024 | Reads as cramped | low | fixed (`c84d181`): the Review and Started cells stay on one line from 760 px up | `02-filing-rules-populated-*` candidates |
| H-015 | **Found in the H-036 candidates.** In the narrow cited facts table the fact ID breaks at its hyphen ("FACT-" / "STUB-1") | `/g2` | at the step | 1280, 1024 | IDs are harder to read and copy | low | fixed (`c84d181`): an ID heading a table row never breaks (limited to row headers: on every ID it made step 4 at 1024 px wider than the screen) | `05-confirm-applies-at-step-*` candidates |
| M-012 | **Visual check flake: fixed.** Some runs reported every page of one browser session as changed (body text only). Cause found: Google Fonts sometimes answers with an on-the-fly build of Inter (`/l/font?kit=…`) instead of the versioned file (`/s/inter/v20/…`), which renders slightly differently (1 answer in 5 when asked directly). Fix: the visual tests serve a pinned copy of the usual stylesheet (`tests/visual/fonts.css`) to every session, plus a stronger font wait; the app is unchanged | all pages | — | all | False alarms | medium | fixed: 8 runs in a row clean; baselines unchanged | `tests/visual/fonts.css` |

## 5. Findings

1. **H-006 (closed 17 Nov 2026).** H-036 and B2 filled "Who files", "Sent to", "Why" and the
   rejected and unused lists on step 4 and the calendar (seen in the visual candidates).
2. **H-005 (closed 17 Nov 2026).** Review numbers come from the server (H-036 V-1).
3. **F-013, F-014 (not tested).** No refusal can be shown on the page yet; the slots exist and
   are covered by markup only.
4. **M-001, M-002 (not tested).** A keyboard pass by hand is still needed before acceptance.
5. **H-014, H-015 (fixed, low).** Two wrapping issues the filled-in data exposed (`c84d181`).

## 6. Remaining limitations

- Open: none from this review. H-005 and H-006 closed 17 Nov 2026 when H-036 and B2 landed; H-014
  and H-015 fixed.
- Not tested: keyboard, focus, contrast tool, automated scan, visual regression, other
  browsers, refusals, the `:has()` fallback in a real browser without `:has()`.
- Screenshots are taken from saved pages with the stylesheet beside them, so fonts load from the
  public font service; the pages render the same in the running app.

## 7. CR-019 copy review: the General Partner's calendar (H-123, 2026-12-11)

**Question.** Does any wording on the General Partner's calendar (Month, Year and List views) imply
a permission or give advice (CR-019)? Checked after #318, so each entry's "Why" now carries the
final G2 reason (W-17). The test is EC-018's: plain British English, readable by a non-lawyer, no
advice, no reassurance or alarm, nothing that states or implies a registration or marketing is
permitted.

**Method.** Rendered, not read from source alone. The app (`main` at `e21aa87`, stand-in mode) was
started twice on scratch databases and signed in as the General Partner:

- **A. Stand-in, fresh database** (what the public site shows): the visual tests' G1 choices, all
  five "applies" confirmed, "does not apply" confirmed, and rule 4 decided with the demo reason
  proposed below. 22 entries, 4 "May not be required".
- **B. A copy of the local database**, live calendar `RUN-20261206-1` (real models, mock sources):
  22 entries, 21 "May not be required". The original database was not opened for writing.

Every view's text was extracted from the served HTML, and screenshots were taken with Playwright
Chromium at 1280 px (Month, Year, List) and 360 px (List). The G2 reasons of every published real
run (`RUN-20261124-1` to `RUN-20261206-5`) were read from the database copy too.

### 7a. What passed

| Text | Where | Source | Result |
|---|---|---|---|
| "These dates are the specialist's approved reading of the rules. Not legal advice. Date counting hasn't yet been checked against the legal texts." | all views | template, fixed | **Pass.** Neutral, no reassurance |
| "May not be required" label and its note ("… It does not mean that any registration or marketing is permitted.") | List; label in Month and Year | code, fixed (W-12) | **Pass.** States the doubt and denies permission in one place |
| Rule line, for example "Event-triggered rule: due 1 month after becoming aware of the event." | List | code (`calendar.py`) | **Pass** |
| Stand-in judge reasoning, for example "The fund is subject to Part II, so the requirement applies." | List | `stand_in/judge.yaml` | **Pass.** States a condition and a fact; no advice |
| Real judge reasoning, every confirmed verdict in runs B (for example "The requirement applies to an undertaking subject to Part II of the law. The fund is subject to Part II.") | List | model, confirmed at G2 | **Pass** (but see C-4) |
| Summary cards, "Due next", Year legend, sidebar ("view only · demo with mock data"), the "being prepared" message | all | template | **Pass** |
| A confirmed "does not apply" verdict | — | — | **Pass.** No entry, so its reasoning never reaches the General Partner (checked in A and B) |
| Month and Year views | — | — | Show no "Why" text, only name, who files and the label, so the reason risk is in List only |

Only List shows a reason, and below 960 px it is the only view, so a General Partner on a phone
always reads it (screenshot A at 360 px: the label, reason, note and source stack in that order and
read clearly).

### 7b. Findings

| ID | Finding | Seen in | Severity | CR-019? | Owner |
|---|---|---|---|---|---|
| C-1 | **"Who files" can show who the rule covers instead of who files it.** In B, three rules show the covered party as the filer, for example "Foreign undertakings for collective investment registered with the cnmv for marketing in spain" on a "May not be required" entry. A General Partner can read that as "the fund is registered with the CNMV", which states a registration status the specialist has not confirmed, right beside the note that denies it. Since H-115 the copy check flags such a role at G1, but the specialist can only approve it with a reason (and the wrong text still reaches the calendar) or reject the whole rule; "Who files" is asked only when the source names nobody. | B, Year and List; "Due next" card would say "filed by Foreign undertakings …" | **medium** | **Yes, open** | `@system.arch` (H-124): behaviour change, SAD first |
| C-2 | Who-files text is lower-cased after the first letter (`str.capitalize()`), so "CNMV", "Part II" and "Spain" print as "cnmv", "part ii", "spain" | B | low | No (readability) | `@backend.eng` (H-125) |
| C-3 | When the specialist picks "Not known" at G1, the General Partner sees the stored value "not known" (lower case; "filed by not known" in the Due next card). ux.md page 7 and W-16 say "Not confirmed". Read from source; **not rendered** | source only | low | No (contract wording) | `@backend.eng` (H-125) |
| C-4 | The real judge sometimes writes a fact ID into its reasoning ("FACT-01 states that the fund is subject to Part II." in `RUN-20261206-5`). The General Partner never sees the fund profile, so the ID means nothing to them | database, evaluation run (never shown to a GP) | low | No (readability) | `@system.arch` (judge card), noted in H-124 |
| C-5 | Real obligation names arrive as lower-case verb phrases ("file any change to the information on their beneficial owners") | B | low | No (readability) | already the extractor's (H-115 area); no new handoff |
| C-6 | The local live calendar (`RUN-20261206-1`) shows the G2 reason **"test."** on 21 of 22 entries. Free text is not checked, by design. Not on the public site (it starts empty) | B | low (local data) | No | operator: do not demo from this database |

**Result.** Fixed wording and the stand-in path: **0 open findings.** Real mode: **1 open CR-019
finding (C-1)**, so EC-018's "0 open findings" is **not yet met** for a real-mode demo. It is met
once C-1 is fixed or the operator accepts it with the demo row avoided.

### 7c. The G2 reason to type in the demo (SAD demo script step 7)

The demo types rule 4's "unsure" reason live, and the General Partner reads it word for word, with
the code's note after it. Proposed, as rendered in A:

> **"The report is required only from funds registered with the CNMV for marketing in Spain. The
> fund is marketed in Spain, but that registration is not confirmed."**

It states the condition and the fact, like the judge's own reasoning, and leaves the doubt to the
label and note. Avoid "Treated as applicable until confirmed (precautionary, P-1)" (the evaluation
script's reason): "precautionary" and "P-1" are internal words (UX-019), and "treated as
applicable" repeats the label in specialist language.

The G2 hint ("Write it for a non-lawyer: state the condition and the fact. No advice.") is right
and stays.

## Sources

- `project-context/2.build/ux.md`, `frontend.md`, `style-note.md`; `docs/prototype/` mock-ups.
- `tests/tier2/test_pages.py`; Tier 1 tests in `tests/tier1/`.
- Screenshots in `project-context/2.build/evidence/` (see its README).

## Assumptions

- The 1100 px stacking breakpoint from `app.css` is kept (H-007), so 1024 px shows the sidebar
  stacked rather than side by side.
- Fonts from the public font service are available during the demo.

## Open Questions

1. Closed 2026-11-17: evidence committed to `project-context/2.build/evidence/` (operator, option b).
2. Closed 2026-11-17: H-007, breakpoint lowered to 960 px.

## Audit

- 2026-11-17 · persona `frontend-eng` · action `review-ui` · renderer: the running app (stand-in,
  pause 1 s) and headless Chrome 157 · viewports 1280, 1024, 360 · `project.mode` greenfield ·
  four findings fixed in `2a46163`; three open. Keyboard, focus, scan and visual regression
  recorded as not tested. No model call.
- 2026-11-17 · persona `frontend-eng` · action `review-ui` (second pass) · the operator found
  H-008; compared the pages with the mock-ups side by side and fixed it with their component
  styles; H-007 fixed (breakpoint 960 px). Open: H-005, H-006. Keyboard pass still owed (the
  operator and `@frontend.eng` together).
- 2026-11-17 · persona `frontend-eng` · evidence: 13 screenshots committed to
  `project-context/2.build/evidence/` with a README, after a real-name scan of the folder.
- 2026-11-17 · persona `frontend-eng` · keyboard pass with real key events (headless Chrome over
  the DevTools protocol, the real app with the 1 s pause): primary task completed by keyboard;
  focus visible everywhere; findings K-1 (high) and K-2 (medium) proposed to the operator.
- 2026-11-17 · persona `frontend-eng` · K-1 and K-2 fixed (operator approval); keyboard pass
  re-run with real key presses: first Tab on the refreshing page is "Stop automatic refresh".
- 2026-11-17 · persona `frontend-eng` · keyboard pass repeated in the operator's Chrome through
  Claude in Chrome (41-frame recording kept, not exported). Passed. One tool quirk, not an app
  fault: the browser tool's arrow key is named "Right", not "ArrowRight".
- 2026-11-17 · persona `frontend-eng` · visual regression scaffolded (Playwright Test 1.64.1 in
  `tests/visual/`); 24 snapshots generated and stable; first baseline waiting for the operator to
  accept H-006.
- 2026-11-17 · persona `frontend-eng` · first visual baseline (v1, 24 snapshots) committed after the
  operator accepted H-006 for it; scanned with `/usr/bin/grep` first.
- 2026-11-17 · persona `frontend-eng` · week grid and month grouping rendered and checked at 1280 and
  360 px; keyboard pass with real key presses: the calendar has the same 5 Tab stops as before.
- 2026-11-17 · persona `frontend-eng` · calendar baseline v2: the 4 approved snapshots copied from the
  run's candidates (no other file changed); suite passes.
- 2026-11-17 · persona `frontend-eng` · H-010 fixed; `03-review-status-published-1280` refreshed (v2)
  after operator approval; the other 23 snapshots unchanged; suite passes.
- 2026-11-17 · persona `frontend-eng` · B12 views rendered and keyboard-checked; one visual-check flake
  (text anti-aliasing) recorded as M-012; refresh of 3 snapshots and 2 new ones proposed.
- 2026-11-17 · persona `frontend-eng` · page 7 rebuilt like the mock-up (H-011); switch checked by keyboard
  and click; visual-check flake M-012 recurred; refresh proposed (3 changed, 2 new).
- 2026-11-17 · persona `frontend-eng` · H-012 and H-013 fixed and measured in a real browser.
- 2026-11-17 · persona `frontend-eng` · M-012 fixed (pinned font stylesheet in the visual tests);
  8 consecutive clean runs.
- 2026-11-17 · persona `frontend-eng` · calendar baseline v3 (5 snapshots, operator approved); suite
  passes on all 26.
- 2026-11-17 · persona `frontend-eng` · wordmark underline on hover only; 24 sidebar snapshots refreshed
  (operator approved); suite passes.
- 2026-11-17 · persona `frontend-eng` · after H-036, B2 and H-045: candidates for all 26 snapshots
  generated (none written to the baselines); 18 changed, each compared side by side with its
  baseline and traced to a server field or the backend's deliberate stand-in change. H-005 and
  H-006 closed; H-014 and H-015 (low) found. Refresh proposed to the operator.
- 2026-11-17 · persona `frontend-eng` · H-014 and H-015 fixed (operator chose to fix before the
  refresh); first attempt widened step 4 at 1024 px and was narrowed to row headers; candidates
  made again.
- 2026-11-17 · persona `frontend-eng` · H-036 refresh: the operator approved all 18; candidates
  made again from the committed code, the same 18 copied over their baselines (no other snapshot
  touched); suite passes on all 26.
- 2026-11-25 · persona `frontend-eng` · H-106 (evaluation review, pages 4 to 6): rendered page 6 after G3 at 1280 px only (the one existing evaluation snapshot): the line sits under the H1, above the stepper, in the note box; calendar and lists intact. Pages 3 at a step, 4, 5 and the narrow widths were checked by page tests (source), not by eye: **not visually tested**, new snapshots proposed to the operator. No high-severity finding.
- 2026-11-26 · persona `frontend-eng` · H-104 (A2) rendered at 1280 and 360 px: pages 2, 4, 5, 6 with an evaluation review at a step, plus the page 3 at both widths. No orange "Your turn", no sidebar or phone-bar tag; the stepper says "In progress" in the brass tone; page 4 at 360 px viewed as a top crop (the full page is 11,000 px, judged by test, not by eye). **Finding (medium):** the server string "Your turn: check the rules" still shows in page 2's notice and Reviews pill, page 3's box heading and each `<title>`, which contradicts the new words beside it; handed to `@ux.designer` as H-108. Page 3 snapshots held until then.
- 2026-12-11 · persona `ux-designer` · action `review-ui` (CR-019 copy review, H-123) · renderer:
  the app on `main` at `e21aa87`, stand-in mode, two scratch databases (A: fresh stand-in review
  published; B: a copy of the local database, live calendar `RUN-20261206-1`), signed in as the
  General Partner; text taken from the served HTML; screenshots with Playwright Chromium at 1280 px
  (Month, Year, List) and 360 px (List), kept in the session scratchpad, not committed. Section 7:
  fixed wording and stand-in path pass; C-1 (medium, CR-019) open, handed to `@system.arch` as
  H-124; C-2 and C-3 (low) to `@backend.eng` as H-125. No application code changed; no model call;
  the local database was copied, never written.
