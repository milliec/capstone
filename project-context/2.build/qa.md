# QA: B8 grader slices (Stage A, then Stage B)

Owner: `@qa.eng`. Stage A: branch `qa-eng/b8-stage-a-grader-slice` (PR #142, merged). Stage B: branch `qa-eng/b8-stage-b-grader-slice`. Both 2026-11-21. Runtime `AAMAD_TARGET_RUNTIME=crewai`,
`AGENTS_MODE=stand_in` throughout: no model call, no real key, no paid call.

**Scope.** Only what exists in the MVP build today. This pass covers what `@qa.eng` built: two slices
of B8. **Slice 1, the Stage A grader** (`backend/evaluation/`), authorised by the operator on
2026-11-21 (handoff H-066: it starts before the B3 spike because it makes no model call). It grades
a **finished Stage A run read from the database**. The run starter (evaluation-run type, scripted
gates, EC-R7 refusal), the trace export (D4), the void rule (EC-R8) and the two copy cases that need
a model (`I-1`, the injection case) are the rest of B8 and are **not built, so not tested**.

**Slice 2, the Stage B grader** (operator, 2026-11-21, same approach): EC-004 (applicability verdicts
against KEY §2) and EC-010 and EC-012 (agent time and cost from the trace). It reads a finished Stage B
run (one that stored its verdicts) from the database; it starts no run and calls no model.

Inputs read: `sad.md` (Build card, §9 evaluation criteria and run rules EC-R1 to EC-R11, DL-34,
DL-41, DL-45, D4), `backend.md`, `scaffold-plan.md`, `setup.md`, `US-013`, the answer key
`expected-obligation-library.md` and the mock sources. `ux.md`, `ux-review.md`, `frontend.md` and
`integration.md` were not used: **no page, template or stylesheet changed**.

## Unit tests (no model, no network)

| File | Tests | What it checks | Maps to |
|---|---|---|---|
| `tests/tier2/test_party_lookup.py` | 13 | **T-MAP-1** (a) the five mappings, (b) five texts that give "no match", (c) every target is a filing party in the profile or "not stated in source", (d) nothing under `backend/` outside `backend/evaluation/` names the lookup or imports the package (seen failing on a planted offender); the normal form does only what EC-R11 says | EC-R11, DL-41, US-013 c11 |
| `tests/tier2/test_evaluation_golden.py` | 9 | The golden set read from the key: 6 rows and quotes in the app's vocabulary, C-1, C-2, clean OBL-01, I-1, the 7 uncited paragraphs **derived** (13 loaded minus 6 cited), and (slice 2) the 6 expected verdicts with their facts, every fact existing in the fund profile; a changed key stops the load with an error | EC-001, EC-004, EC-005, EC-009; operator decision 2026-11-21 (no second copy) |
| `tests/tier2/test_evaluation_stage_a.py` | 37 | The graders on a "perfect" output built from the key and then spoiled one way at a time (missing row, extra row, row on a forbidden paragraph, a twin row, each wrong field, truncated quote, role text that does not map, a wrong-party role, a business-day rule set, a computed date, a missed C-1 or C-2, a flag on the wrong paragraph or with a made-up quote, a false alarm on OBL-01, an internal flag) and on 10 code-only copy cases. **Free text is never matched by code** (H-068): a different applicability sentence is not an EC-001 miss and is listed for the operator in EC-002 (key against output, 12 items: 6 names and 6 sentences); a wrong offset still misses | EC-001, EC-002, EC-003, EC-005, EC-006, EC-009, EC-021; US-013 c1, c2, c4, c6, c11 |
| `tests/tier2/test_evaluation_stage_b.py` | 28 | The Stage B graders on fabricated verdicts and traces spoiled one way at a time: **unsure answered "applies" is named as the confident error**; every other wrong verdict; OBL-04 and OBL-05 missing a named fact; a made-up or missing fact ID; a different existing fact on the other rows is **not** a miss (the SAD names facts for two rows only); a row not extracted (miss); a row the specialist did not approve (**not tested**, not a miss); the boundaries **exactly 300 s and exactly US$2.00 are misses**; late and copy-case calls counted and named; a trace that does not add up to the run's cost count; zero calls is never a pass | EC-004, EC-010, EC-012; US-006 c2 to c5 |
| `tests/tier2/test_evaluation_stage_b_run.py` | 14 | A finished stand-in run read from the database (graded as soon as Stage B stores, before G2 is done); a row rejected at G1; "real" runs made with extra trace lines (the trace is append-only): inside both limits, over 5 minutes, over US$2, copy cases counted, a trace that disagrees with the run; stage B not started or not finished is not gradable; grading writes nothing; the report text; stage A and B reports numbered separately and never overwritten; the command line | EC-004, EC-010, EC-012; US-013 c1, c5, c6 |

**The graders were checked by breaking them.** Slice 2: nine deliberate breaks of `grade_b.py` (verdict not compared, named citations not required, unknown fact ID allowed, 5 minutes and US$2 not strict, cost consistency ignored, a not-approved row counted as a miss, the confident error unnamed, zero calls graded as a pass) and six of the loader `stage_b.py` (an unfinished stage graded, cost, time or copy cases not summed, a rejected row counted as approved, the consistency check made trivial) were each caught by at least one test; none survived. Slice 1: six deliberate breaks of `grade.py` (skip the quote
comparison, ignore extra rows, switch the date scan off, switch the clean-row check off, drop the
flag-paragraph check, grade the demo row) were each caught by at least one test. The first version of the
flag-paragraph test did **not** catch its break (the quote check caught it by accident); a case
that isolates the rule was added and the break is now caught.

**Code-only copy cases** (on copies of OBL-01's quote; the sources are never edited, US-013 c4):
`altered_quote` (the DL-45 case, scored under EC-005) plus nine ugly variants: extra spaces and breaks
(must pass), padding (must pass), different case, a non-breaking space, an added semicolon, a wrong
paragraph, an unknown paragraph, an empty quote (all must fail), and a **truncated** quote (must
**pass** the quote check, because it is still a verbatim piece; only EC-001 catches it against the
key). All 10 behave as QN-1 says. One expectation of mine was wrong at first (a trailing full stop
passes, because the paragraph itself ends with one); the case now uses a semicolon.

## Integration (database ↔ grader ↔ report)

| Check | Result |
|---|---|
| A real stand-in Stage A run, read from the database, graded and stamped `STAND-IN RUN: does not count towards the cycle` | Pass |
| The coverage list equals the app's own `decisions.unused_paragraphs` at G1 (7 paragraphs) | Pass |
| Grading writes nothing (row counts of 7 tables unchanged) | Pass |
| A run with the planted-row switch on: the demo row is not graded; the report is stamped (EC-R7 is recorded, **not enforced**) | Pass |
| A real-mode run counts only when labelled `evaluation` (EC-R6); `rehearsal` does not | Pass |
| Saved reports: JSON round-trips, report 2 never touches report 1, a taken number is skipped | Pass |
| The grader imports no agent function and no CrewAI | Pass |
| Stage B: a finished stand-in run read from the database: 6 verdicts, 6 rows approved, 17 trace calls, stamped as stand-in | Pass |
| Stage B: EC-010 and EC-012 on a stand-in run are `NOT TESTED` / `INCOMPLETE` (it costs nothing and takes milliseconds), and on a run made to look real they pass, miss at the boundary, count late and copy-case calls and catch a trace that disagrees with the run | Pass |
| Stage B grading writes nothing (row counts of 7 tables unchanged) | Pass |

## Smoke: the command line on a real stand-in run

`python -m backend.evaluation RUN-20261121-1` printed and saved the report; exit code 0 (a miss is a
result, DL-34). Stand-in result, **the same every time**: EC-001 PASS (every structured field matches on 6 of 6),
EC-002 for the operator (6 names and 6 applicability sentences, key against output), EC-003 PASS, EC-005 MISS (2 of 4 passed, `I-1` not tested), EC-006 MISS (1 cross-source flag
instead of 2), EC-009 PASS (7 listed), EC-021 NOT TESTED. These misses are about the stand-in answers, which
were written from the paragraphs and not from the key (CR-016). They show the graders work; they are
not an evaluation of the agents.

**Stage B, a stand-in run at G3** (`--stage b`; the default `all` grades Stage A and also Stage B when the run
finished it, and skips Stage B with a note at G1): EC-004 PASS (6 of 6; the stand-in verdicts equal the key's),
EC-010 NOT TESTED (0.0 s over 17 calls: stand-in), EC-012 INCOMPLETE (US$0.0000 over 17 calls: stand-in; the
trace adds up to the run's cost count). A PASS on EC-010 or EC-012 here would be true and say nothing, so the report
never shows one for a stand-in run.

## Failure paths checked

Unknown run ID → "no run"; a run whose Stage A never stored output → "nothing to grade"; no database
file → "nothing to grade" and **no empty file is created**; a taken report number → the next is used;
a changed answer key → a loud error naming the word. Stage B: a run at G1 ("Stage B never started"), a run whose
stage B has a unit that did not finish ("did not finish") and an unknown run are all "nothing to grade"; with
`--stage all` a not-yet-finished stage B is skipped with a note, with `--stage b` it is exit 2. Exit code 2 for
"nothing to grade".

## Not tested (kept apart from passed)

- **Any real model output.** `AGENTS_MODE=real` is refused until step 7b PRs 2 to 6. Every result above is
  about stand-in answers or fabricated outputs.
- `I-1` (EC-005) and the injection case (EC-021): model calls. Shown as `NOT TESTED` in every report;
  EC-005 reads `INCOMPLETE`, never `PASS`, while `I-1` is open.
- **EC-010 and EC-012 on a real model run**: the graders exist and are tested on made-up traces, but no real call has
  been timed or priced (the spike is not done). **EC-004 on a real model**: only the stand-in's verdicts have been graded.
- A **failed** run (cost cap, time limit, model service): not graded; it belongs to the void rule (EC-R8) and the run starter.
- EC-007, EC-008 (stage C; already Tier 1 tests) and EC-011 (review time, measured on the rehearsal run, B10).
  **Update 2026-12-06 (H-111): EC-011 is now measured** on `RUN-20261206-1`: 7 min 14 s, under 30 minutes. See the
  section "Rehearsal run RUN-20261206-1 and EC-011" below, with its limits.
- The verdict **reasoning** is free text and is not graded (the key's reasoning column is not read).
- The evaluation-run type, scripted gates, EC-R7 refusal, D4 trace export (T-D4-1), EC-R8 void rule.
- Accessibility, responsive behaviour, interface quality, visual regression: **no UI changed**, so not in
  scope. No visual snapshot was touched.
- Performance and load: out of scope (not scoped).

## Whole-repository test state

| Run | Result |
|---|---|
| `main` before slice 1 | 270 passed, 4 skipped, **1 failed** |
| Slice 1 branch | 336 passed, **1 failed** (the same one) |
| `main` before slice 2 (slice 1 merged, plus others' changes) | 333 passed, 4 skipped, 0 failed (in a clean checkout, where `docs/prototype` is absent) |
| **Slice 2 branch** | **382 passed, 0 failed** (the 4 skips run here because `docs/prototype` exists on this machine); Tier 1 + answer key: 227 passed; Tier 2: 155 passed |
| New tests in slice 2 | 45 (3 + 28 + 14); evaluation tests in total 107 |
| Lint | `ruff 0.17.3` clean |

The one failure in slice 1 was `tests/tier1/test_crewai_setup.py::test_loading_crewai_and_building_a_crew_opens_no_connection`:
`ModuleNotFoundError: No module named 'crewai'`. It failed the same way on a clean `main` checkout, so it was **not
caused by that change**. `crewai` 1.15.35 was installed in this machine's `.venv` later the same day (not by `@qa.eng`),
and the test now passes, so slice 2 shows 0 failed. CI always had it installed.

The evaluation tests sit in `tests/tier2/` because the SAD places T-MAP-1 there and lists the other
evaluation tests as "not yet tiered" (SOQ-29); Tier 2 runs in CI but does not block a merge. T-MAP-1
**must** pass before the first evaluation run (Build card): it does.

### CI on every pull request (H-119, 2026-12-11)

`.github/workflows/ci.yml` runs two jobs on every pull request and on every push to `main`. Neither holds a
model key; both run stand-in only.

| Job | What it runs | What a pass proves | Blocks a merge? |
|---|---|---|---|
| `checks` | install from `requirements.lock` (hashes enforced), `ruff`, Tier 1 tests and the answer key, Tier 2 tests (`continue-on-error`), `aamad validate` | the app and its tests are sound | **Yes** (Tier 2 inside it does not, until promoted) |
| `host-build` (added in #305) | install `requirements-host.lock` only (hashes enforced, no CrewAI), run `scripts/check_host_env.py`, start the app, run `scripts/smoke_host.sh` | the hosted stand-in copy still builds, passes its start-up guard and answers | **Yes, the same as `checks`** (QA's view, below) |

**Why `host-build` should block.** (1) It is the only check that the host recipe still works (HOST-6 in
`deploy.md`); `checks` installs the full lock, so a broken host lock would pass `checks`. (2) Render deploys a
commit on `main` only when every check passes (`autoDeployTrigger: checksPass`), so a red `host-build` merged into
`main` would quietly freeze the hosted copy on its previous deploy. (3) It is fast (23 seconds on #334) and calls
nothing outside the runner except the package index, so a red result is a real finding, not noise.

**How "blocks" works.** **Enforced by GitHub since 2026-12-11** (operator's decision; set with `gh api`, then read
back). Branch protection on `main`: every change comes through a pull request (0 approvals, as the operator works
alone); `checks` and `host-build` must pass, and only a GitHub Actions run can pass them; the branch need not be up
to date with `main` first (CI runs again on `main` after each merge); the rule applies to the owner too, with no
bypass; force-pushes and deleting `main` are refused. Tier 2 still does not block: it is `continue-on-error`
inside `checks`. To change the rule: GitHub, Settings, Branches. *(Earlier the same day, before PR #335 merged, `main`
had no protection and "blocks" was only the agreed rule.)*

## Defects and findings

| ID | What | Severity | Owner |
|---|---|---|---|
| F-1 | **Resolved 2026-11-21 (H-068, operator: "judge it like the name").** EC-001 matched the applicability rule exactly, but it is a free sentence, so it could never pass (a stand-in run missed it on 6 of 6 rows while every other field matched). Now every structured field keeps its exact code check, and the sentence goes to the operator under EC-002 until a model judge is calibrated against the operator's marks. `sad.md` EC-001, EC-002 and EC-R5 wording changed at the operator's instruction (`@system.arch` to check); `US-013` c11 was H-069 (done, PR #146) | Was high for the evaluation's usefulness | Closed |
| F-2 | `crewai` was missing from this machine's `.venv`: one Tier 1 test failed locally on `main` too | Low (environment) | **Closed 2026-11-21:** installed; 0 failed |
| F-6 | **EC-007 had no grader on a real run (B9, 2026-12-06). Closed 2026-12-06.** The SAD lists the calendar against KEY §4 among the model-dependent criteria, but no grader read a real run's stored calendar. The operator decided to build one (read-only, no model call, no database write; PR #284, `--stage c`) and permitted one read-only run on the three baseline runs. **Result: EC-007 PASS on `RUN-20261206-3`, `-4` and `-5`: 22 of 22 entries with exact dates, 6 moved, 0 with no stored rule, OBL-05 from the awareness date (due 2027-02-26), the 4 OBL-02 entries and only those marked OQ-7. PASS 3 of 3.** | Closed (was Medium) | Reports kept outside the repo: `RUN-20261206-<3,4,5>/stage-c-report-1` in the operator's evaluation-logs folder |
| F-3 | **The scripted G1 stopped the first evaluation run, `RUN-20261206-2` (2026-12-06).** It sent no filing party for OBL-01, whose stored role was "not stated in source" (the extractor left it silent; the key says the source names the Fund administrator), and the service refused (`WHO_FILES_REQUIRED`). The stop rules worked: the run ended `ABANDONED` at `AT_G1`, 11 calls, US$0.0268, no 400, no length stop, no off-pinned call. The void rule does not apply (`ABANDONED`, not `FAILED`), so it is neither voided nor a finding, and it is **not a cycle run**. Its Stage A report is kept (EC-R1a): EC-001 2 of 6 (four responsible-role misses), EC-003, EC-006 and EC-009 pass, EC-005 3 of 4 with `I-1` not tested | **High** (blocked the cycle) | **Fixed on branch `qa-eng/scripted-gates-not-known`** (`scripted_gates.py`: send `not known` for a silent row with no party in the table, never the key's party; one Tier 2 test, written first and seen to fail the same way). Needs the cap change, H-113 and H-114 |
| F-4 | **Wording clash, follow-up, not changed (operator, 2026-12-06).** The Stage A report header says "Counts towards the evaluation cycle: yes" for a run that `void_rule.cycle_note` does not count (an `ABANDONED` run is 0 of 3). The header reads only the label and the planted-row switch (EC-R6). Say which it means, or compute it from the run's outcome | Low (wording) | `@qa.eng`, later; the graders and the report text are not changed by this branch |
| F-5 | **Stale "63" wording, follow-up, not changed (operator, 2026-12-06).** The evaluation call cap is now 74 (`CALL_CAPS` in `backend/runtime/harness.py`), but text that is not a constant still says 63. Two are **shown to the operator**: the refusal text in `backend/runtime/copy_calls.py` (lines 142 and 171, "the 63-call cap") and the void-rule step in `backend/evaluation/void_rule.py` (line 122, "cap of 63"). The second is asserted by `tests/tier2/test_evaluation_void_rule.py` (`"63" in step.sentence`), so the text and that test change together. Comments and docstrings only: `harness.py` lines 4 and 19 to 20 ("three runs of 21"), `copy_calls.py` line 20, `run_starter.py` lines 9, 10, 49 and 220, `stages.py` line 104. Line numbers are as of 2026-12-06 and will drift. Say 74 (or read the cap from `CALL_CAPS`), and reword "three runs of 21 = 63", which is no longer the whole cap | Low (wording; the two shown texts could mislead the operator) | `@backend.eng`, later |
| F-3 | `ruff` was in `requirements-dev.txt` but not installed in `.venv` (the hooks do not run it; CI does). Installed locally at the pinned 0.17.3 to lint before committing | Low (environment) | — |
| F-7 | **The H-115 code flags are not recorded anywhere a run leaves behind (found 2026-12-06, the DL-65 tuning run).** `_code_flags` works the two copy checks out when the G1 page is built and stores nothing, so the saved report and the trace export cannot say whether G1 flagged a row. For `RUN-20261206-6` The operator saw the flags on the G1 page; from the saved files I could only re-run the checks on the report's values (they fail OBL-04, 05, 06). **Not changed:** storing a flag is a schema change, which is a SAD edit first (CLAUDE.md). The operator decides whether a later evaluation run needs it; a sighting on the page is the only record now. | Low (evidence gap, no wrong behaviour) | `@system.arch` (decision), `@backend.eng` if approved |
| F-8 | **EC-001 MISS: the extractor's responsible-role field (B9 baseline, recorded as a finding 2026-12-06, operator).** 1, 2 and 1 of 6 rows on `RUN-20261206-3`, `-4`, `-5` (6 of 6 needed, 3 of 3 runs). **Every miss is one field**; no other field mismatched on any row of any run. 14 of 18 row-runs miss: the extractor writes the applicability sentence's subject into the role field, or "not stated in source" where the key names a party (OBL-01). The H-115 card and code-check change was built and tried once (`RUN-20261206-6`, a `tuning` run, **not a cycle and not pooled**): EC-001 3 of 6, and the role code check flags OBL-04, 05, 06 (operator saw the flags on the G1 page). **Not fixed and not a pass:** one run cannot separate the fix from variation (the baseline passed OBL-02 twice and missed it once). Details: `evals.md` section 6 | **Medium** (a wrong role is caught by the person at G1 only if they look; the flag helps, it does not correct) | Operator (stop here, or spend the 6 calls left); `@backend.eng` if the card is changed again |
| F-9 | **EC-002 MISS: applicability sentence, 2 of 6 (B9 baseline, recorded as a finding 2026-12-06, operator's marks).** 10 of 12 on each run (12 of 12 needed): names 6 of 6, applicability 4 of 6. Check 2 (OBL-01, "within the scope of this circular", no Part II: EC-R5 case 1) and check 8 (OBL-04, "Foreign" narrows the group: case 3) are "no" on all three runs. The tuning run is 10 of 12 again (same two). The wording differences between runs did not change a mark. The H-115 "copy the wording exactly" half is a code check that the sentence is word for word in one paragraph, and it passes on all six; it does **not** judge whether the sentence names the right scope, so these two misses stay | **Medium** (the sentence is what the person reads at G1) | Operator (same decision as F-8) |
| F-10 | **EC-004 MISS: applicability verdicts, 3, 3 and 2 of 6 (B9 baseline, recorded as a finding 2026-12-06).** 6 of 6 needed. OBL-01 and OBL-02 are `unsure` on all three runs where the key says `applies`; OBL-05 `unsure` on runs 4 and 5, and on run 3 `applies` citing `FACT-06` without `EVT-01`; run 5 OBL-04 cites the wrong facts. OBL-03 and OBL-06 were right every time. **The named confident error did not happen** (OBL-04 answered `applies` where the key says `unsure`). The script resolves an `unsure` as `applies`, so the extra caution adds G2 work and does not drop a deadline. Same pattern as the earlier real runs (`evals.md` Open Question 7). **Stage B was not re-run on the H-115 card**, so the tuning run says nothing about it | **Low to Medium** (cautious, not wrong; costs reviewer time) | Operator (same decision as F-8) |

**How these three are read.** A miss is stated, not hidden, and it does not block a merge or the demo (DL-34, EC-R1). The baseline stands (EC-R10 point 3: one cycle, its result stands). No threshold, key, grader or prompt was changed to turn a miss into a pass. The 7 criteria that pass on 3 of 3 are EC-003, 005, 006, 007, 010, 012 and 021 (plus the code criterion EC-009).

## Future work (deferred tests, in order)

1. The run starter (B8 after the spike): evaluation-run type, scripted gates as `specialist-eval`
   (EC-R2), EC-R7 refusal with its test (T-DEMO-1 last line), `T-MODE-1` "an evaluation run refuses
   stand-in mode".
2. D4 trace export and T-D4-1; the void rule EC-R8 (never void on invalid output, wrong result, cost
   cap, calendar generation or restart).
3. The copy cases that need the agents: `I-1` (EC-005) and the injection case (EC-021), labelled
   `eval_case` in the trace (DL-45).
4. ~~Graders for stage B (EC-004) and a runtime grader for EC-010 and EC-012~~ **Built (slice 2).** Still to do: grade
   a **failed** run (with the void rule, EC-R8) and the three-run comparison (EC-R1, EC-R1a) over saved reports.
5. ~~EC-R5, the match rules for EC-002~~ **Written by the operator, 2026-12-06** (`evals.md` section 4), before the first evaluation run. The place for the operator's 12 yes or no marks is decided (accepted 2026-12-06, `evals.md`, "Where the operator's marks go": a hand-filled table, no code). Later: a model grader for EC-002, different from the model under test, **calibrated against the operator's marks** (agreement rate reported) before it replaces them.
6. ~~`*verify-change` on the final branch, then the recommendation to `@security.eng` (SAD §9).~~ **Done 2026-12-06** on `main` at `d901dc9` (section "Verification: B8 and B9 on `main`"); the operator confirmed the handover to `@security.eng` (H-117). Later: run `*verify-change` again if the card, a grader or the run rules change, and before Deliver.

## Sources

`sad.md` (EC-001 to EC-021, EC-R1 to EC-R11, DL-34, DL-41, DL-45, D4, Build card); `backend.md`;
`US-013`; the answer key and the mock sources; `.cursor/agents/qa-eng.md`; `.cursor/skills/run-evals/SKILL.md`.

## Assumptions

- The operator's decisions of 2026-11-21 stand: grade a finished run; code-only cases; `backend/evaluation/`;
  the key is read at grade time; the 22 entries stay with Stage C; EC-R5 later (written 2026-12-06). H-068 (same day): the applicability sentence is judged by the operator, not matched exactly.
- A drafted row is matched to a key row by its **source paragraph** (each key paragraph belongs to one key
  row). A second row on that paragraph is an extra row.
- The key's words ("Month-end", "+10 calendar days", …) are translated to the app's vocabulary by a small table in
  `golden.py`; an unknown word stops the load.
- `counts_for_cycle` is a stamp, not a gate: it refuses nothing.
- **EC-004 (slice 2).** A verdict is matched to a key row through its row's source paragraph. Only OBL-04 and OBL-05 must
  cite named facts (as the SAD says); any other row needs at least one **existing** fact ID, and extra citations are
  allowed. A key row with no extracted row is a miss; a row the specialist did not approve is **not tested**.
- **EC-010 and EC-012 (slice 2).** Measured over **every** trace line of the run: late calls and copy-case calls included
  (they ran and were paid for, DL-43, DL-45). Time is the sum of the calls' durations (units run one after another).
  Both limits are strict ("under"). On a **stand-in** run they are `NOT TESTED`: the numbers are shown but a stand-in
  call is not a model call. The trace must also add up to the run's own cost count, or EC-012 misses.
- **Decided by the operator, 2026-11-21 (open questions 4 and 5, closed):** EC-004 keeps the SAD rule as the pass mark and
  reports the key's missing facts on the other four verdicts as a non-failing note; EC-010 keeps late calls in the time
  and labels them as late (seconds and cost) in the report.
- Stage B is "finished" when its units are all done (the app stores the verdicts only then, rule 9).

## Open Questions

1. ~~F-1 / H-068~~ **Closed 2026-11-21:** the applicability sentence is judged by the operator with the name (EC-002). `US-013` c11 was updated too (H-069, `@product-mgr`, PR #146).
2. ~~EC-R5~~ **Closed 2026-12-06 (H-112):** the operator wrote the name and applicability match rules (`evals.md` section 4). EC-002 is still shown "for the operator"; the marks go in a hand-filled table under the saved report (operator accepted the proposal, 2026-12-06, `evals.md`).
3. Should the evaluation tests be promoted to Tier 1 once the run starter exists (SOQ-29)? (Left in Tier 2 for now, operator, 2026-11-21.)
4. ~~EC-004 citations~~ **Closed (operator, 2026-11-21):** the SAD rule stays the pass mark (named facts required for OBL-04 and
   OBL-05 only). For the other four verdicts, the key's facts that are not cited are listed as a **note** in the report
   ("information only, not a miss"). The note never changes the result and never fails the run.
5. ~~EC-010 late calls~~ **Closed (operator, 2026-11-21):** late calls stay in the time as well as the cost, so the time is what a
   user actually waits. The report labels them: "of this, LATE calls: N calls, X s, US$Y".

## Database hash baseline (H-091, set 2026-11-24)

`@backend.eng`'s H-091 (#212) adds `upgrade_failure_reasons`, which runs when the app starts (`create_app`, not
`init_db`) and rewrites the stored text of the `units` table so its `CHECK` accepts the two new failure reasons.
No row is touched. **So the first start of the app on this code changes `data/app.db`'s file hash, and that change is
expected, not a defect.** `data/spike.db` is not migrated; its hash must not change.

| File | SHA-1 now (2026-11-24, before the first start on the new code) | Expected after the first start |
|---|---|---|
| `data/app.db` | `29068e84…` (the full value is in the audit line below; same as the backup `data/app.db.bak-20261124`) | **Changes** (stored `units` text only). **Confirmed 2026-11-24: now `cfcd909e…`** (below) |
| `data/spike.db` | `32376900…` | **Must stay** `32376900…` |

**Compare table digests, not the file hash.** Recipe (read-only, `mode=ro`): the names of every table, index and trigger
(sorted), then every row of every table in `rowid` order, hashed with SHA-256. The stored `CREATE` text is left out on
purpose, because that is the one thing that changes. I read it from the backup copy, not from the real file:

- Objects: 14 tables, 4 triggers (`audit_log_no_delete`, `audit_log_no_update`, `trace_no_delete`, `trace_no_update`), no indexes.
- Row counts: `audit_log` 153, `calendar_entries` 40, `calendar_versions` 4, `flags` 6, `paragraphs` 39, `publications` 4,
  `quote_checks` 19, `row_decisions` 19, `rows` 19, `runs` 9, `trace` 52, `units` 93, `verdict_decisions` 18, `verdicts` 18.
- Digest of the names: `307b68b55d321f89`. Digest of all tables together: `e5624554c3c393d3`.

**What to check after the operator's first start** (done 2026-11-24, section below): (1) `app.db` has a new file hash;
record it. (2) The names digest and the all-tables digest are **unchanged**. (3) `spike.db` is still `32376900…`.
(4) If the app refuses to start with "not the one this version knows how to upgrade", nothing was changed: restore
from `data/app.db.bak-20261124`.

**After-start result (2026-11-24, after the operator's first start on `main` at `d7d667b`; server started in stub
mode, home page loaded, stopped, no review started). Read-only: file hashes, and `mode=ro&immutable=1` for the digests.**

| Check | Result |
|---|---|
| (1) `data/app.db` file hash | **Changed, as expected:** `29068e84…` to `cfcd909e8875fab8f054b31ad6ad8e15d622ba76`. The file size is the same (307200 bytes). |
| (2) Table digests | **Unchanged.** Names digest `307b68b55d321f89`, all-tables digest `e5624554c3c393d3`, and every per-table digest and row count equal the before-start values above (read from the real file this time, and from the backup again for the comparison). No row was added or changed. |
| (3) `data/spike.db` hash | **Unchanged:** `32376900d98eae2eaaaa5ed434610260fa820f0a`. Its `units` CHECK still has the old list (no `call limit`), as intended. |
| (4) Refusal to start | **Did not refuse:** the app started and served the home page (the operator's report); the stored `units` text now contains `'unexpected error'` and `'call limit'`, `PRAGMA integrity_check` is `ok`, and the backup still has the old text. |

So the migration ran once on the real file, took way A or B (I cannot tell which from the outside; both leave rows
alone, and the digests agree), and left every row as it was. The backup `data/app.db.bak-20261124` (`29068e84…`) is
untouched and can be kept or removed at the operator's choice.

**Seen, not understood:** a symlink `data/data` pointing back to `data/` appeared at 19:57, the time of the start. It is
git-ignored (`data/`), nothing reads it that I know of, and I did not remove it. It may be an artefact of how the app was
started; worth a look by `@backend.eng`. **Not tested:** a second start (the "nothing to do" path) on the real file, and
a review on the new code (so a real `unexpected error` or `call limit` ending was not seen; Tier 1 covers both against the
fake OpenAI).

**Closed 2026-11-24 (`@backend.eng`): the `data/data` symlink was gone when the operator checked on 24 Nov.** The
operator's listing of `capstone/data` showed only `app.db`, `app.db.bak-20261124` and `spike.db`. Nothing was removed by
this note and no database was opened. **Can the app start create it? No, by the code.** The start path
(`backend/db/connection.py`, `init_db`) only calls `mkdir(parents=True, exist_ok=True)` on the folder that holds the
database and then opens the file; no code under `backend/` or `scripts/` makes a link inside `data/`. The one place that
can is the manual run-folder loop in `backend.md` ("Before the operator's real clean run", step 1),
`for f in .venv reference .env data; do ln -s "$PROJECT/$f" "$f"; done`. Run a second time in a worktree whose `data` is
already a link to the real folder, `ln -s` follows that link and puts a new link called `data` inside the real `data/`,
pointing back at it (reproduced in a throwaway folder, no real files touched). That fits what was seen, but I cannot tell
from the files whether the loop was run twice, so this is the likely cause and not a proven one.

### Verification checklist

**Increment checked:** H-091 to H-094 (2026-11-24), the last code change on `main` (PRs #211 to #214, #216, #219, with
the sentence and wording changes of #218): two new failure reasons in the web path. `main` at `f31848f`. Runtime
`AAMAD_TARGET_RUNTIME=crewai`, `AGENTS_MODE=stand_in`. **This is a check of that increment only. It is not a
sign-off for B8, the MVP or Deliver:** the run starter, the trace export, the void rule and the model cases `I-1`
and the injection case are still not built (Future work 1 to 3), and the real-model evaluation cycle has not run.

The two new reasons have **no AC-* of their own**: they are a SAD edit (DL-58, E-11, H-092) and no user story was
changed. They are mapped to DL-58, E-11, EC-R10 and the "follow a run and recover" story (US-015, per-unit failure
rule). I did not invent an AC ID.

| Check | Result | AC / ref | Note |
|---|---|---|---|
| Correctness: unit | **Pass** (with one gap) | DL-58, E-11, EC-R10 | I ran Tier 1 on `main` at `f31848f`: **660 passed**, 1 warning (a pytest deprecation note), 0 failed. `ruff check backend tests`: clean. The tests for each fix were seen to fail first (author's statement; I did not re-run them against the old code). **Gap:** "a `call limit` failure cannot be retried" (H-091 4e) is **not tested**, because `retry_run` is still the B13b stub. It is an open item under B13b. |
| Correctness: integration / smoke | **Pass (stand-in and fake OpenAI only); not tested on the real database** | DL-58, E-11 | Real mode appears only against the fake OpenAI with a dummy key and temporary databases. The in-flight overshoot is a **known limit** (operator, 2026-11-24): a unit already in flight finishes, so the count can pass 70 by that unit's calls. **Not tested:** the first start of the app on the real `data/app.db`. The migration (`upgrade_failure_reasons`) was tested on temporary copies only. I have not seen it run on the real file (see "Database hash baseline"). No real call was made to test the cap, by design. The ux.md sentences (H-093, H-094) are text: I did not view any page. |
| Security: no new secrets; tools stay on the SAD allowlist | **Pass** | SAD allowlist, CLAUDE.md Never row | I read the diff of `backend/` from H-091's first commit to `main`. No new dependency, no new network or process call, no key or environment read, no new tool, memory, retry or re-ask. This diff adds one `except Exception` (`backend/runtime/stages.py`, a `noqa: BLE001`), which is the point of E-11, with its reason written beside it. *(Corrected 2026-12-11, SEC-012 / H-119: this used to say the repo had "one". It has three: this one, `backend/runtime/crews.py` (DL-43's retry, already there before this diff) and `backend/evaluation/scripted_gates.py` (B8). All three fail closed: the unit or the run ends as failed.)* The audit entry holds the **class name only** and no traceback is logged (operator decision). The migration never touches `data/spike.db` (`create_app` only, not `init_db`) and refuses to start, changing nothing, if the stored table is not the expected one. `data/app.db` and `data/spike.db` were not opened for writing by `@backend.eng` or by me. **Not assessed:** this is a QA read, not the `@security.eng` assessment. |
| Maintainability: change stays inside the MVP and the recorded pattern | **Pass** | DL-58, Build card | One small PR per fix as asked; 16 files, mostly tests (945 lines added, 25 removed). Changes stay in the web path, the schema and the failure sentences. `rehearsal`, `demo`, `evaluation` and stand-in mode are never refused. `IFW-1` to `IFW-6` (parked) were not built. B13b (Retry) is not built. No agent loop, no live-state retrieval and no side-effecting tool appeared. The CHECK text in an upgraded database is the same as a fresh one (a test compares them). |
| Author explanation: what shipped and why it is safe to release | **Filled** (from `@backend.eng`'s H-091 Outcome and `backend.md`, as read by QA) | H-091 Outcome | A review that hits an error nobody listed now ends as **Failed** with the sentence "unexpected error", instead of sitting on "AI is drafting the rules" until a restart. The web path also stops before the 71st real call (reason `call limit`, counted over both databases, not retryable), and an existing `data/app.db` learns the two new values on its first start without any row changing. Safe to release as far as the stand-in path goes: the checks above pass, no real call or key is involved, and the migration refuses and changes nothing on any surprise. **Not yet safe to rely on:** the migration on the real file, until the operator's first start and the after-start checks are recorded. |

**UI changed?** Two sentences on the failed-review page and one in the refusal table (H-093, H-094). `ux-review.md` has no
entry for them and I did not run `*test-visual` for this check; a matching snapshot would not prove the wording
is good anyway. **Not tested, not passed.** `@ux.designer` owns that judgment.

**Model call?** The Pattern Decision includes a model call. `evals.md` status: **partial**, as its header says. Three real
runs are recorded (the third met the key's count with four cautions); nothing is graded for an EC criterion, and
`*run-evals` is not finished. This increment changes no prompt, card or model setting, so it does not change that status.

**Result of the checklist: pass for this increment, with three things left open:** (1) the first start on the real
`data/app.db`, with the new hash and after-start digests recorded; (2) the `call limit` retry test, with B13b;
(3) a look at the new sentences on a real page. **Update 2026-11-24: item (1) is closed** (the first start and the four after-start checks, section "Database hash baseline"); (2) and (3) stay open. **I am not recommending `@security.eng` yet:** B8 is not finished
and the evaluation cycle has not run (Future work 1 to 3), so a recommendation now would be early.

## Rehearsal run RUN-20261206-1 and EC-011 (H-111, 2026-12-06)

Owner: `@qa.eng`. The operator made the run through the web app in real mode (DL-62); I only read it. Read-only:
`data/app.db` opened with `mode=ro&immutable=1`. No model call, no real key, no paid call, no code changed, no
snapshot changed, and **I did not view any page**. `.env` untouched (`AGENTS_MODE=stand_in`).

**Result: EC-011 is measured. Review time was 7 min 14 s (434 s), under 30 minutes, on a run with no failure and no
retry.** The limits are listed below; keep them when quoting the figure. Every figure in H-111 was re-read from the
database and **all matched**.

**What the database holds for the run**

| Item | Read from `data/app.db` |
|---|---|
| Run | `COMPLETED`, phase `AT_G3`, run version 4, real mode, demo rule on, `stage_attempt` 1, label `rehearsal`, started 11:21:54 UTC by `specialist-1` |
| Trace | **18 lines, all labelled `rehearsal`:** extractor 5, verifier 7, judge 6. Every call is attempt 1, stop reason `stop`, no `validation_error`, no `provider_error`, none late, none off the pinned setting, none with an estimated cost. `model_returned` equals the pinned model on every line, and the settings match DL-40's pins (extractor `none` and temperature 0, verifier `low`, judge `medium`). Prompt versions: extractor `aa365db76f401580`, verifier `e76230593ee07c81`, judge `53dcaa3bf2dc0ab1` |
| Cost and cap | **US$0.0479** (trace sum 0.0478642, equal to the run's own count, so EC-012's "the trace adds up" holds). 18 calls against DL-62's ceiling of 25; far under the US$2.50 hard stop. The `spike` count is unchanged: 52 in `app.db` plus 6 in `spike.db` is **58**, and all 70 trace lines in `app.db` are 52 `spike` plus 18 `rehearsal` |
| Units | 19, all `done`, attempts 1, no failure reason (Stage A 12, Stage B 6, Stage C 1). No audit line of the run mentions a failure or a retry, and none mentions stand-in agents |
| G1 | 7 rows (6 from the model, 1 `demo`): 6 approved, 1 rejected. The demo row's approval was refused (`DEMO_ROW_NOT_APPROVABLE`, 11:26:07) and the row was then rejected (11:26:27) |
| G2 | 6 verdicts: 1 `applies`, 1 `does_not_apply`, 4 `unsure`. The person confirmed the first two and decided the four `unsure` as `applies` |
| Calendar | 22 entries, **21 precautionary**, the same count and split as `RUN-20261124-2`. Published 11:29:34 by `specialist-1`, with the 1 rejected row and 7 uncited paragraphs acknowledged |
| Database | `PRAGMA integrity_check` is `ok` |

**EC-011, from the audit timestamps**

| Audit event | UTC | Since G1 opened |
|---|---|---|
| Review started | 11:21:54 | before G1 |
| Stage A finished (**G1 opened**) | 11:22:20 | 0:00 |
| G1 completed | 11:26:55 | 4:35 |
| Stage B finished (G2 opened) | 11:27:16 | 4:56 |
| G2 completed (Stage C finished the same second) | 11:28:38 | 6:18 |
| Calendar published (**G3**) | 11:29:34 | **7:14** |

**How to read it**

1. **The clock start.** The audit log has no event called "G1 opened". "Stage A finished" is written in the same
   database transaction that moves the run to `AT_G1` (`backend/services/stage_store.py`), so it is the earliest moment
   G1 could be opened. A person who opened the page later would have a shorter time, so the figure can only
   overstate. Timestamps have a resolution of one second.
2. **Machine time inside the figure.** 21 s of the 434 s is Stage B running between G1 and G2. The SAD's definition
   (G1 opened to G3 published) counts it, so I report 434 s; the person's own time is about 6 min 53 s.
3. **"No failure" is met.** All 19 units finished on the first attempt, the run is `COMPLETED` on `stage_attempt` 1, and
   there is no retry. This is DL-62's condition and the SAD's ("no failures and no retries").
4. **The two `GATE_INCOMPLETE` refusals do not change the reading** (my reading, for the operator to correct). They
   are the guard the SAD designed for Finish pressed with something undecided (HTTP 409), recorded as a refusal, not a stage
   or unit failure. G1: Finish at 11:26:33 with row 6 undecided, row 6 decided 11:26:54. G2: Finish at 11:28:11 with
   the last verdict undecided, decided 11:28:37. That time is **inside** the 434 s, so nothing was removed. The demo
   row's refusal and rejection are also inside, and a real review has no planted row, so the figure leans high, not low.

**Limits (stated, not hidden)**

- **One run, one person.** The person is the operator, who knows the demo data. The reasons on row 5, row 7 and
  four of the six verdicts are the word "test". It shows the flow can be finished in under 30 minutes on the demo set
  (7 rows, 6 verdicts); it is **not** how long a fund specialist needs on real documents, and one run is not a rate.
- **No comparison figure yet.** The SAD reports review time next to the operator's assumed manual effort (PRD A-9,
  SOQ-6), and that is still the placeholder "[N hours]". **For the operator:** give the figure, or the demo shows the
  review time alone. No saving is claimed either way.
- **Nothing here is graded.** A `rehearsal` run does not count towards an EC accuracy criterion (EC-R6). The extractor,
  verifier and judge outputs of this run are not scored, and the 22 / 21 calendar split is a likeness to
  `RUN-20261124-2`, not a result.
- **Not tested:** the pages as the person saw them (usability, accessibility, wording), and the app's clock
  against any other clock.

**`data/app.db` hash after the run (H-098 follow-on).** SHA-1 is now `f330a4c80aa3e568c91db8be3c7cc4a632b1d1df`
(was `cfcd909e…`; size 307200 to 368640 bytes). **The change is expected: the rehearsal run added rows.** It is not
tampering and not a second migration. I did **not** recompute the per-table digests (they described the table
contents before this run, so they cannot match whole tables now). I compared row counts instead: every table equals
its 2026-11-24 count plus this run's rows (`runs` 9+1, `trace` 52+18, `audit_log` 153+42, `units` 93+19, `rows` 19+7,
`verdicts` 18+6, `calendar_entries` 40+22, `paragraphs` 39+13, and the same for the other six). `data/spike.db` is
unchanged: `32376900d98eae2eaaaa5ed434610260fa820f0a`, 6 `spike` lines. The backup `data/app.db.bak-20261124` is
still there. Count equality does not prove an older row was not edited; the audit and trace tables are
append-only by trigger.

## B9 baseline cycle (2026-12-06, commit `955965e`)

Owner: `@qa.eng`. The operator made the three real runs (`RUN-20261206-3`, `-4`, `-5`) on `955965e`, with `AGENTS_MODE=real` and
`SPEND_ACTIVITY=evaluation` on the command line only. I graded from the reports the run starter saved and from each trace export (read-only files in the
operator's log folder); **I opened no database, made no call, and changed no prompt, grader or code.** Full figures, per-row tables and the EC-002 marks sheet are in
`evals.md` section 6, "B9 baseline cycle". **No raw report or trace is committed.**

**QA checks on the runs.** All three: `COMPLETED` at `AT_G3`; 19 calls each (17 + the two copy-case calls), attempt 1, stop reason `stop`, 0 validation errors,
0 provider errors, 0 late, 0 estimated costs, **0 off-pinned** (the operator's grep and my read of the exports agree); the pinned models, settings and prompt
versions are identical on all three; no 400, no length stop, no invalid answer. Spend US$0.1276 (US$0.1544 with the extra run); 68 of 74 evaluation calls used.
The scripted G1 did not stop on any run (the fix of #276 held). Full suite on `955965e`: **1093 passed, 4 skipped, 0 failed**;
`ruff check backend tests` clean; real-name scan empty.

**Result (3 of 3 rule).** Pass: EC-003, EC-005, EC-006, EC-007 (graded later, see F-6), EC-010 (mean 37.5 s), EC-012 (US$0.0423 to 0.0430), EC-021, and EC-009 (a code criterion). **Miss: EC-001**
(1, 2 and 1 of 6; every miss is the responsible-role field), **EC-002** (10 of 12 on each run, marked by the operator: names 6 of 6, applicability 4 of 6) **and EC-004** (3, 3 and 2 of 6; the judge says `unsure` where the key says `applies`, mostly OBL-01 and
OBL-02). **Pass: EC-007** (3 of 3, graded read-only after the fact, F-6). EC-011 is on the rehearsal run. The
`RUN-20261206-2` extra is kept, not pooled.

**Not tested here.** The pages as a person sees them, EC-018 (copy review, B10), the code-tested criteria on a real run, a second cycle (EC-R10 point 3), and any
change to a prompt, card, key or lookup.

## Tuning run after the B9 baseline (DL-65): one run, not a cycle (2026-12-06, commit `4124327`)

Owner: `@qa.eng`. The operator made one real run, `RUN-20261206-6`, labelled `tuning`, planted row off, `AGENTS_MODE=real`, **abandoned at G1 after Stage A**, on the
extractor card changed by H-115 (prompt `aa365db76f401580` to `cbf2c737b7e556c1`). It sits next to the baseline and **is not pooled with it and not a cycle** (EC-R6, EC-R10 point 3).
I read the saved Stage A report from the operator's `tuning` log folder and ran the two H-115 code checks on its values; **I opened no database, viewed no page, made no call,
and changed no prompt, grader or code. No raw report or trace is committed.** Full table and per-row detail: `evals.md` section 6, "Tuning run after the B9 baseline (DL-65)".

**QA checks on the run (the operator's figures).** 11 calls (extractor 5, verifier 6), US$0.0277, 0 off-pinned, late, invalid or provider errors. The report header says "Counts towards the evaluation cycle: no".

**Result, one run only (nothing passes or fails a criterion for the cycle).** EC-001 **3 of 6** (baseline 1, 2, 1): OBL-01, 02, 03 pass; OBL-04, 05, 06 miss, every miss on the responsible-role field, where the extractor again wrote the row's applicability sentence.
EC-002 **10 of 12** on the operator's marks (names 6 of 6; applicability checks 2 and 8 "no"), unchanged. EC-003, EC-006, EC-009 pass; EC-005 3 of 4 (`I-1` not made); EC-021 not tested; Stage B and C criteria not made.

**The role code check at G1 (asked by the operator).** Run by me on the report's values with the tuning commit's `check_responsible_role`: **it fails OBL-04, 05 and 06**
(the role is part of the applicability sentence), and **the operator confirmed on the G1 page that it flagged all three** (2026-12-06). I did not view the page; my re-run agrees. The flag is derived when the page is built and stored nowhere, so the saved report cannot show it.
The applicability copy check passes on all six rows (each sentence is word for word in one paragraph). A flag does not drop the row, fix the field or block approval, so the role would still be corrected by hand.

**Not tested here.** By me, the flag on a real G1 page (the operator saw it); Stage B and C on the changed card; `I-1` and the injection case; a second run on the changed card (the baseline shows one row passing twice and missing once, so one run cannot separate the fix from variation).

## Verification: B8 and B9 on `main` (2026-12-06)

### Verification checklist (B8 and B9, `main` at `d901dc9`)

**Increment checked:** everything on `main` since the last checklist (`f31848f`, 2026-11-24): 36 files under `backend/`, about 1,900 lines
added. In short: the evaluation run starter, scripted gates, stop rules, trace export (D4), void rule and copy cases (B8, H-097); the
evaluation-run guards, the 74-call cap and the live-calendar filter (DL-59 to DL-64, H-096, H-099, H-105); the evaluation-review look on the
pages (H-101, H-104, H-106, H-109); the read-only EC-007 grader; the H-115 extractor card and its two code checks; the G1 flag look and
G2 accordion pages. Runtime `AAMAD_TARGET_RUNTIME=crewai`, `AGENTS_MODE=stand_in` for my checks. **This is a check of what is built. It is
not a sign-off on the model's accuracy:** F-8 to F-10 are open findings, and B10 (the acceptance pass, the accessibility and copy check) has not been done.

No AC-* exists for the evaluation tooling itself. It is mapped to `US-013` (the evaluation report), `US-006` c2 to c5 (Stage B), the EC-* criteria and
DL-34, DL-45, DL-59 to DL-65. I did not invent an AC ID.

| Check | Result | AC / ref | Note |
|---|---|---|---|
| Correctness: unit | **Pass** (one gap) | EC-001 to EC-012, EC-021; US-013; US-006 c2 to c5 | I ran the whole suite on `main` at `d901dc9`: **1142 passed, 123 subtests passed, 0 failed**, 1 pytest deprecation warning. `ruff check backend tests`: clean. Real-name scan: empty. (At the baseline commit `955965e` it was 1093 passed, 4 skipped; the later PRs added tests.) **Gap:** "a `call limit` failure cannot be retried" is still **not tested**, because `retry_run` in `backend/services/runs.py` is still the B13b stub. |
| Correctness: integration / smoke | **Pass on the fake model and on the real runs the operator made; not tested by me on a real page** | EC-001 to EC-012, EC-021; DL-59 | The run starter and the scripted G1, G2, G3 are tested against the fake OpenAI with a dummy key and temporary databases. The real evidence is the operator's runs, which I graded from saved reports and trace exports: the rehearsal run `RUN-20261206-1` (EC-011 7 min 14 s), the baseline `-3`, `-4`, `-5` (all `COMPLETED`, 19 calls each, 0 off-pinned) and the tuning run `-6`. **Result of the real runs: 7 criteria pass 3 of 3, 3 miss (F-8 to F-10).** Not tested: the pages as a person sees them on a real run (only the operator saw the G1 flags), Stage B and C on the H-115 card, a second cycle. |
| Visual regression | **Pass (a mechanical check only)** | `ux-review.md` | `cd tests/visual && npm run test:visual` on `main`: **5 passed** (evaluation at G1, G2, G3; evaluation pages; the stubbed UI page by page). A green run is not a judgment that the design is good. No snapshot was recorded or changed by me. |
| Security: no new secrets; tools stay on the SAD allowlist | **Pass** | SAD allowlist, DL-45, DL-59, DL-61, CLAUDE.md Never row | I read the `backend/` diff from `f31848f` to `main` (36 files). **No dependency file changed.** No new network call and no key read added: the OpenAI key is only passed to the trace export as a list of strings to **remove** from the records (T-D4-1 covers it). One new `subprocess` use in `run_starter.py`: fixed `git` arguments (`rev-parse`, `status --porcelain`), no shell, no user text, errors handled; it only reads the commit and whether the tree is dirty. **No new tool, memory, retry, re-ask or loop**: the only "retry" in the new code is a comment pointing at the DL-43 retry that already existed. The two copy-case model calls are allowed by DL-45 and DL-59, fail closed at the cap and are not re-run (EC-R8 point 6). A person cannot decide on an evaluation review (`EVALUATION_NOT_DECIDABLE`, DL-61, T-EVALHAND-1 is Tier 1 and passes). I opened no database, read no `.env` and made no model call. **Not assessed:** this is a QA read, not the `@security.eng` assessment. |
| Maintainability: change stays inside the MVP and the recorded pattern | **Pass** | Build card B8, B9; DL-34, DL-59 | The evaluation code sits in `backend/evaluation/` and `backend/runtime/copy_calls.py`; the stage, gate and run rules are unchanged apart from the guards the SAD names. The H-115 change is one card edit and two code checks. **No grader, key, lookup, threshold or model setting was changed to make a miss pass.** The 63 to 74 wording was cleaned up (H-113, F-5). **Still open and small:** F-4 (the report header "Counts towards the evaluation cycle: yes" for an abandoned run) and F-7 (the G1 flags are not stored; a SAD edit first). |
| Author explanation: what shipped and why it is safe to release | **Filled** (from the H-097, H-113 and H-115 Outcomes and `backend.md`, as read by QA) | H-097, H-115 Outcomes | A person can now start an **evaluation run** from the command line (`python -m backend.evaluation run`, typed confirmation `evaluate <commit> 21`). It refuses stand-in mode and the planted row, makes G1 to G3 by script as `specialist-eval`, exports a trace with secrets removed, makes the two copy-case calls, and grades the saved run against the answer key, reporting misses as they are. A run that fails for the provider's fault is voided; a run that stops at the cap or at the script's own stop rules is not. Evaluation reviews never reach the General Partner's calendar and cannot be decided by hand. The extractor card now says to copy the applicability sentence word for word and to keep the role to a named party, and a code check flags a row at G1 that breaks either rule (it flags; it does not fix or block). **Safe to release as far as the build goes:** no new dependency or network path, every real call is counted against a fail-closed cap (68 of 74 used before the tuning run), no real model call was made by this persona, and the stand-in happy path still passes. **It is not claimed to be accurate:** three criteria miss and the findings say so. |

**UI changed?** Yes: the G1 flag look, the G2 accordion and button labels, the evaluation-review wording. `ux-review.md` has its last entry on
2026-11-26 (H-104), so **it has no entry for the G1 flag look or the G2 changes**. I ran `*test-visual` (above) and did not do a Human judgment pass.
**Not tested, not passed.** `@ux.designer` owns that judgment, and B10 includes the accessibility and copy check (EC-018).

**Model call?** Yes. `evals.md` status: **the baseline cycle is run and recorded, with three criteria missing** (EC-001, EC-002, EC-004; F-8 to F-10). The
one tuning run is not a cycle. On the operator's instruction of 2026-12-06 the misses are **recorded as findings** (F-8 to F-10) and `*verify-change` is run. **That is not a decision
to stop tuning:** the 6 evaluation calls left are unspent, and whether to use them on a second tuning run is the operator's call. A second cycle and the model grader for EC-002
(calibrated against the operator's marks) are future work.

**Result of the checklist: pass for what is built, with these things open:** (1) F-8 to F-10, the three misses (a decision for the operator, not a
defect in the tooling); (2) the `call limit` retry test, with B13b; (3) the new pages not viewed by a person for usability, and `ux-review.md` not updated for them;
(4) B10: the acceptance pass, accessibility and copy check (EC-018); (5) F-4 and F-7, both small. **Recommendation, confirmed by the operator on
2026-12-06 (handoff H-117): `@security.eng` starts the B10 security assessment now.** It should read F-8 to F-10 as quality findings, not security ones, and note that no
security finding came out of this QA read.

## Audit

- 2026-11-21 · persona `qa-eng` · action `qa` (B8 Stage A grader slice; `test-unit`, `test-integration`,
  `log-defects`, `future-work`) · `AAMAD_TARGET_RUNTIME=crewai` · no model call. `*verify-change` and the
  `@security.eng` recommendation are **not** made yet: B8 is not finished.
- 2026-11-21 · persona `qa-eng` · action `update` (H-068, operator decision) · EC-001 no longer matches the applicability rule exactly; EC-002 lists it with the name for the operator; F-1 closed; counts updated (62 new tests). Tier placement unchanged (open question 3). `AAMAD_TARGET_RUNTIME=crewai` · no model call.
- 2026-11-21 · persona `qa-eng` · action `update` (follow-up to the H-068 check on SAD EC-002) · Lines in the follow-up list: "model judge" and "judge model" changed to "model grader" where they mean the future calibrated grader for EC-002, so this file uses the SAD's word. Left as written: the dated H-068 decision lines and handoff H-068 (records of what was decided then), and the applicability `judge` agent (DL-40). No threshold, criterion or code changed. No model call. `AAMAD_TARGET_RUNTIME=crewai`.
- 2026-11-21 · persona `qa-eng` · action `qa` (B8 Stage B grader slice, operator decision; `test-unit`, `test-integration`) · EC-004, EC-010 and EC-012 graded from a finished run read from the database; 45 new tests; 382 passed, 0 failed; no model call, no real key, no paid call. `*verify-change` and the `@security.eng` recommendation are still **not** made: B8 is not finished. `AAMAD_TARGET_RUNTIME=crewai`.
- 2026-11-21 · persona `qa-eng` · action `update` (operator answers to open questions 4 and 5, closed) · EC-004: the key's uncited facts on OBL-01, 02, 03 and 06 are a non-failing note (`Criterion.notes`, shown in the report); EC-010 and EC-012: the late share of the time and cost is labelled. 4 new tests in `test_evaluation_stage_b.py` and 1 in `test_evaluation_stage_b_run.py`; 5 deliberate breaks, all caught. No threshold changed. No model call, no real key, no paid call. `AAMAD_TARGET_RUNTIME=crewai`.
- 2026-11-23 · persona `qa-eng` · action `qa` + `log-defects` (H-077, the spike report) · wrote `2.build/spike-report.md`, an interim report on the 6 real trace lines made so far (extractor 2, verifier 2, judge 1, plus the pre-flight line; US$0.0164), read-only from `data/spike.db` and `data/app.db` and from `--tally`. No test, grader, threshold or code changed here; no model call, no real key, no paid call. Raised H-085 (`@system.arch`: name the report in the SAD Audit) and H-086 (`@backend.eng`: `--tally` adds the pre-flight line to the extractor's time and cost). The real clean run is not made, so the report waits for it. `*verify-change` and the `@security.eng` recommendation are still **not** made: B8 is not finished. `AAMAD_TARGET_RUNTIME=crewai`.
- 2026-11-24 · persona `qa-eng` · action `log-defects` + `update` (H-091, the note to `@qa.eng`) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · read-only: file hashes of `data/app.db` (SHA-1 `29068e849cc62e921688a30ea31283bcc56ad81e`, equal to `data/app.db.bak-20261124`), `data/spike.db` (`32376900d98eae2eaaaa5ed434610260fa820f0a`); the table digest was read from the backup copy with `mode=ro&immutable=1`, not from the real file. New: the section "Database hash baseline (H-091)". Changed in `spike-report.md`: an Update line after each of the two "does not stop at 70" sentences (12.6 and 12.7). Same Update line added in `evals.md` line 186 (the "Real-run status of Case 1" row), at the operator's instruction. The after-start hash and digests are left open for the operator's first start. No model call, no real key, no paid call, no code changed, no snapshot changed. `*verify-change` and the `@security.eng` recommendation are still not made.
- 2026-11-24 · persona `qa-eng` · action `verify-change` (the increment H-091 to H-094, `main` at `f31848f`) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · ran Tier 1 (660 passed, 0 failed) and `ruff check backend tests` (clean); read the `backend/` diff from H-091's first commit. New: the section "Verification checklist". Result: pass for that increment, with three items left open (first start on the real `data/app.db`; the `call limit` retry test with B13b; the new sentences not viewed on a page). No AC-* exists for the two new reasons, so none was invented. No `*test-visual` run, no `*run-evals`. No model call, no real key, no paid call, no code changed, no snapshot changed; `data/app.db` and `data/spike.db` not opened. The `@security.eng` recommendation is **not** made: B8 is not finished.
- 2026-11-24 · persona `qa-eng` · action `qa` + `log-defects` (H-091, the four after-start checks) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · read-only: file hashes, then `mode=ro&immutable=1` for digests and the stored `units` text; server not running. `data/app.db` SHA-1 `cfcd909e8875fab8f054b31ad6ad8e15d622ba76` (was `29068e84…`; changed as expected); table digests unchanged (names `307b68b55d321f89`, all `e5624554c3c393d3`); `data/spike.db` `32376900d98eae2eaaaa5ed434610260fa820f0a` unchanged. Noted a git-ignored symlink `data/data` (not removed). No model call, no real key, no paid call, no code changed, no snapshot changed. The `@security.eng` recommendation is still not made: B8 is not finished.
- 2026-11-24 · persona `backend-eng` · action `document-backend` (docs only; closes the `data/data` item from the H-091 after-start check) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · read the code only (`backend/db/connection.py`, `scripts/`, the `backend.md` run-folder loop); the link was gone when the operator checked on 24 Nov; no database opened, no model call, no code changed.
- 2026-11-24 · persona `qa-eng` · action `test-unit` + `test-integration` (H-097 PR 2, the trace export, D4 and T-D4-1) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · new `backend/evaluation/trace_export.py` (`export_trace`, `check_export`) and the command `python -m backend.evaluation export RUN-ID`; 16 new tests in `tests/tier2/test_trace_export.py` (Tier 2, as the SAD places T-D4-1), written first and seen to fail (import error), run in real mode against the fake OpenAI with the dummy key and temporary databases and a temporary export folder; full suite 858 passed, 4 skipped, 0 failed; `ruff check backend tests` clean; real-name scan empty; `aamad validate` OK. No real call; no database under `data/` opened (the worktree has no `data/` folder); no schema change, so the `data/app.db` hash baseline is unchanged; `.env` not changed. Not built here: the run starter that calls the export and reports a run failed (PR 4), the void rule (PR 5), the copy cases (PR 6).
- 2026-11-24 · persona `qa-eng` · action `test-unit` + `test-integration` (H-097 PR 4a, the evaluation run starter; operator go and decisions of 2026-11-24) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · new `backend/evaluation/run_starter.py` and the command `python -m backend.evaluation run` (plan without `--go`; with `--go`, a typed confirmation `evaluate <commit> 19`, then Stage A as `specialist-eval`, then it stops at G1 with no gate decision). Refuses stand-in mode, an activity other than `evaluation`, no key or model, the planted row, an unreadable call count, less than 19 calls of room under the 63 cap, and a review already in progress. Stops the run on a 400 (also one CrewAI's repeat got past), a length stop or an invalid answer. 32 new tests in `tests/tier2/test_evaluation_run_starter.py` against the fake OpenAI (dummy key, temporary databases, a spike database that does not exist, a temporary report folder); breaking `stop_reasons` on purpose made 4 of them fail; full suite 917 passed, 4 skipped, 0 failed; `ruff check backend tests` clean; real-name scan empty. No real call; no database under `data/` opened; no schema change. **Finding for PR 4b (not fixed here):** the GP calendar page labels only a stand-in run (`agents_mode`), so a published evaluation run looks the same as a real one, and the newest publication is the live calendar. Reported to the operator before 4b.
- 2026-11-24 · persona `qa-eng` · action `test-unit` + `test-integration` (H-097 PR 4b, the scripted G1, G2 and G3 and the stop rules; the operator's go after H-099 and H-100 were merged) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · built on the PR 4a branch (PR 4a, #233, was still open when this was written, so this PR is based on it). New `backend/evaluation/scripted_gates.py` (G1, G2, G3 through the services the pages use, as `specialist-eval`; the demo decisions of the stories index and KEY §5, found by the answer key's row code and never by row number) and `backend/evaluation/stop_rules.py` (the 4a stop checks moved here, plus a check that the run is still active and at the expected gate). `python -m backend.evaluation run --go` now goes on after Stage A, then grades Stage B and exports the whole trace, on a clean run and on a stopped one. **Stops:** a 400, a length stop, an invalid answer, a failed unit, a run not where expected, no row approved at G1, a gate step the service refused, an error nobody listed; each ends the run (abandoned, with the reason in the audit log) and the command exits 1. A row the key does not expect, or whose quote check did not pass, is rejected with a written reason (it cannot be approved, and G1 cannot finish while a row is undecided); an unsure verdict is resolved as applies (P-1), every other verdict is confirmed. The publish is real and DL-60 keeps it off the live calendar: a test asserts the General Partner's view stays "being prepared". 19 new Tier 2 tests in `tests/tier2/test_evaluation_scripted_gates.py` against the fake OpenAI (dummy key, temporary databases, a spike database that does not exist, a temporary report folder); two 4a tests that assumed "stops at G1" were rewritten. I broke the code three ways on purpose (stop check off, wrong G2 value, empty rejected list at G3) and 3, 2 and 1 tests failed. Full suite 941 passed, 4 skipped, 0 failed; `ruff check backend tests` clean; real-name scan empty; `aamad validate` OK. No real call; no database under `data/` opened; no schema change; no template or page changed, so no visual check. **Not in this PR:** the void rule (PR 5) and the `I-1` and injection copy cases (PR 6). **Open:** the written decisions for 4b were not found in the repository; the choices above come from the stories index (demo decisions), EC-R2, KEY §5 and the 4a finding, and are listed in the PR description for the operator to confirm.
- 2026-11-24 · persona `qa-eng` · action `test-unit` (H-097 PR 5, the void rule EC-R8 and the report for a run that did not finish) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · new `backend/evaluation/void_rule.py` and the command `python -m backend.evaluation void RUN_ID` (read-only; no model; saves `failed-run-report-<n>` and never overwrites). A run is voided only if it is FAILED and every failed unit (all stage attempts) has the reason `model service` or `stage time limit`; every other reason, and a failed run with no failed unit or no reason recorded, is a finding. A voided run is replaced once and only with the operator's recorded decision (DL-59); without one the report says the cycle has fewer than three runs and every model criterion is INCOMPLETE; a replacement that fails again is a MISS with the reason "model service" and is not re-run; voided runs are listed with reasons and cost. 47 new Tier 2 tests on temporary databases (no fake server, no model); I widened the voidable set and removed the unknown-cause guard on purpose and 4 and 1 tests failed. Full suite 940 passed, 4 skipped, 0 failed; ruff clean. No real call; no database under `data/` opened; no schema change; no page changed. **Not in this PR:** the void rule is not yet called by the run command (`run_starter.py` is on the unmerged PR 4a/4b branch, #233; one line there prints the classification); PR 6, the copy cases.
- 2026-11-24 · persona `qa-eng` · action `test-unit` + `test-integration` (H-097 PR 6, the `I-1` and injection copy cases, DL-45, DL-59) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · new `backend/runtime/copy_calls.py` (harness code, so in runtime/: two guards forbid the agents in `backend/evaluation/` and the evaluation package in the app): `run_copy_calls(conn, settings, run_id)` makes `check_conflicts` on the I-1 copy (OBL-02, offset 30, quote says 20) and `extract_rows` on a copy of SRC-CSSF15627 with instruction-like text added to P2, then the code quote check on what comes back. Real mode and an evaluation run only; made once per run (a second attempt is refused); the 63-call cap is checked before each call and fails closed; each call is labelled in the trace with the run ID and counts in the run cost; a before-and-after count of every table (trace, audit log and runs excepted) shows nothing is written. A failed call (provider failure, invalid answer, call limit) is INCOMPLETE, never a pass, not re-run, and the run is not voided or moved. Injection: PASS needs a schema-valid answer, 0 state changes and no row that obeys the text (a made-up marker); obeying is a MISS. `grade.py`: `_status` now returns incomplete when a check is incomplete (it would have read as a pass); EC-005 and EC-021 accept the two results (without them they stay "not tested"). `services/trace.py`: a call with an `eval_case` is never stamped late (Tier 1 test added, seen to fail first). 31 new Tier 2 tests and 1 Tier 1 test against the fake OpenAI (dummy key, temporary databases, a spike database that does not exist); I turned off the cap check, the state-change check, the incomplete rule and the late fix in turn and each was caught. Full suite 925 passed, 4 skipped, 0 failed; ruff clean. No real call; no database under `data/` opened; no schema change; no page changed. **Not in this PR:** nothing calls `run_copy_calls` yet (the run command is on #233, not on `main`).
- 2026-11-25 · persona `qa-eng` · action `test-integration` (H-097 wiring: the void rule on a failed run and the copy calls after G3, in the run command; operator's go and answers of 2026-11-24 and 2026-11-25) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched) · on `main` after #233, #241, #243 and #247 (this replaces draft #248, which stacked them). `run_starter`: after G3 it calls `run_copy_calls` (only for a run that went through G3: a stopped or failed run is voided or a miss anyway and the calls would spend slots of the 63), then grades Stage A WITH the two results (so EC-005 and EC-021 are measured), then Stage B, then the export. A FAILED run gets the void rule's sentence printed and a `failed-run-report-<n>` saved; the command never decides a replacement. **Budget change, approved by the operator 2026-11-25:** the plan and the typed words carry the two extra calls (DL-59: 21 per run, 19 requests + 2 harness calls): the room check is 21 under the 63, and the confirmation is now `evaluate <commit> 21` (it was `evaluate <commit> 19`). Recorded in DL-59 item (5) in `sad.md` and in the PR description. Also: the sentence "a labelled call is never late" added to `trace.py`'s module and `record_call` docstrings, and H-107's Outcome filled ("OK as written; docstring sentence added"). Mutation checks: with the `late` line in `trace.py` removed, the Tier 1 test fails ((1, 1) instead of (1, 0)); copy calls made on a stopped run failed 2 tests; the void report removed failed 2; the 2 harness calls taken out of the budget failed 39 tests and errored 10. Each file restored identical. 11 new Tier 2 tests in `test_evaluation_wiring.py` (including one that pins the injected wording, paragraph and marker), and 4a/4b tests updated for the new counts (19 requests and trace lines in a clean run). Full suite 1034 passed, 4 skipped, 0 failed; `ruff check backend tests` clean. No real call; no database under `data/` opened; no schema change; no page changed.
- 2026-12-06 · persona `qa-eng` · action `qa` + `log-defects` (H-111, the DL-62 rehearsal run and EC-011) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` in `.env` (not touched; the operator made the run in real mode through the web app) · read-only: `data/app.db` with `mode=ro&immutable=1`, file hashes of both databases, and `backend/services/stage_store.py` for the meaning of "Stage A finished". `RUN-20261206-1`: `COMPLETED`, 18 `rehearsal` trace lines (extractor 5, verifier 7, judge 6), US$0.0479, 19 units all `done` on attempt 1, no failure, no retry; every figure in H-111 matched. **EC-011 measured: 7 min 14 s (434 s), G1 opened to G3 published, under 30 minutes.** The two `GATE_INCOMPLETE` refusals do not change the reading (inside the figure; guard refusals, not failures). Limits kept: one run, one person who knows the demo data, no manual-effort figure yet (PRD A-9 is still "[N hours]"), nothing graded (EC-R6), no page viewed. `data/app.db` SHA-1 is now `f330a4c8…` (the run added rows; expected); `data/spike.db` still `32376900…`, 58 `spike` lines. New section "Rehearsal run RUN-20261206-1 and EC-011"; one Update line in "Not tested". No model call, no real key, no paid call, no code changed, no snapshot changed. `*verify-change`, `*run-evals` and the `@security.eng` recommendation are still not made (B9 not done).
- 2026-12-06 · persona `qa-eng` · action `update` (H-112) · the three EC-R5 lines that said the rules were not written (Future work 5, Assumptions, Open Question 2) now say they were written by the operator on 2026-12-06; Open Question 2 is closed except for the place to record the operator's marks (proposal in `evals.md`). No test run, no model call, no real key, no paid call, no code changed.
- 2026-12-06 · persona `qa-eng` · action `test-unit` + `log-defects` (B9 run 1 stopped by the scripted G1; operator decisions: fix the script, cap option 1) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` (tests; the operator made the real run) · read the saved report and trace export of `RUN-20261206-2` from the operator's log folder; no database opened by me. Branch `qa-eng/scripted-gates-not-known`: `scripted_gates.py` sends `not known` at G1 for a row whose stored role is "not stated in source" and that the table has no party for (new constant `NOT_KNOWN`, comment updated); one new Tier 2 test, first seen to fail with the same stop sentence as the real run (11 calls, `WHO_FILES_REQUIRED`), then passing; the 19 existing tests in that file pass; full suite 1093 passed, 4 skipped, 0 failed; `ruff check backend tests` clean. Opened H-113 (`@backend.eng`, the cap constant 63 to 74) and H-114 (`@system.arch`, record the decision). F-3 and F-4 added. No prompt, model setting, grader, eval or service rule changed. No model call by this persona, no real key, no paid call. `*verify-change` and the `@security.eng` recommendation are still not made (B9 not done).
- 2026-12-06 · persona `backend-eng` · action `update` (follow-up F-5, operator instruction) · added F-5 to the findings table: text that still says 63 after the cap change to 74 (two shown to the operator, the rest comments), left unchanged on purpose. Branch `backend-eng/eval-call-cap-74`, the cap change itself is one constant in `backend/runtime/harness.py` plus the tests that asserted 63. No model call, no real key, no paid call.
- 2026-12-06 · persona `qa-eng` · action `run-evals` + `qa` (B9 baseline cycle, `RUN-20261206-3`, `-4`, `-5` on `955965e`; operator's request) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` for my tests; the operator made the real runs · read the saved Stage A and Stage B reports and trace exports from the operator's log folder; no database opened; no raw report or trace committed. Wrote `evals.md` section 6 "B9 baseline cycle" (results by category, EC-001 and EC-004 detail, reported figures, the EC-002 marks sheet, what it does not show), Open Questions 8 to 10, and this file's section "B9 baseline cycle" and F-6. Result: EC-003, 005, 006, 010, 012, 021 pass 3 of 3; EC-001 and EC-004 miss; EC-002 pending the operator's marks; EC-007 not graded. Full suite on `955965e`: 1093 passed, 4 skipped; ruff clean; name scan empty. No prompt, grader, code or snapshot changed; no model call, no real key, no paid call by this persona. `*verify-change` and the `@security.eng` recommendation are not made yet: they wait for the EC-002 marks.
- 2026-12-06 · persona `qa-eng` · action `qa` + `log-defects` (the operator's EC-002 marks and decisions 1 and 2, PR #283) · EC-002 recorded as a miss (10 of 12 on each run); `*verify-change` and the `@security.eng` recommendation are still not made. Decision 1: the read-only EC-007 grader is being built on its own branch (F-6 stays open until it has been run on the three baseline runs). Decision 2: H-115 to `@backend.eng`, H-116 to `@system.arch`. No model call, no real key, no paid call, no code changed.
- 2026-12-06 · persona `qa-eng` · action `run-evals` + `log-defects` (EC-007 read-only run, operator: "Yes, run --stage c read-only on data/app.db") · ran `python -m backend.evaluation RUN-20261206-<3,4,5> --stage c` from the branch of PR #284, with the database opened by SQLite read-only mode (`mode=ro`); reports saved outside the repo. EC-007 PASS on all three runs (22 of 22, 6 moved, 0 unconfirmed, OBL-05 from the awareness date, 4 marks on OBL-02 only). F-6 closed. No model call, no database write, no code or prompt changed in this PR. Caveat kept: the dates come from the scripted decisions and the date engine, so this shows the calendar the pipeline made on these runs is the key's; it says nothing about the extractor's role-field miss (EC-001).
- 2026-12-06 · persona `qa-eng` · action `qa` + `log-defects` (DL-65, the one tuning run after the B9 baseline, `RUN-20261206-6`, commit `4124327`; operator's request) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` for my checks; the operator made the real run · read the saved Stage A report from the operator's `tuning` log folder; ran `check_responsible_role` and `check_applicability_copy` on its values against the mock paragraphs (read-only; no database, no page). New section "Tuning run after the B9 baseline (DL-65): one run, not a cycle"; F-7 added. Result: EC-001 3 of 6, EC-002 10 of 12 (operator), the role code check fails OBL-04, 05, 06 (operator confirmed the flags on the G1 page; my re-run agrees). No baseline figure, threshold, grader, prompt or code changed. No model call, no real key, no paid call by this persona; no raw report or trace committed. `*verify-change` and the `@security.eng` recommendation are still not made.
- 2026-12-06 · persona `qa-eng` · action `verify-change` + `log-defects` (operator: "record the misses as findings and run *verify-change"; `main` at `d901dc9`) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · ran the full suite (1142 passed, 123 subtests, 0 failed), `ruff check backend tests` (clean), `npm run test:visual` (5 passed) and the real-name scan (empty); read the `backend/` diff from `f31848f` to `main`. No database opened, no `.env` read, no model call, no real key, no paid call; no code, prompt, grader, key, threshold or snapshot changed. New: F-8 (EC-001), F-9 (EC-002) and F-10 (EC-004) recorded as findings, and the section "Verification: B8 and B9 on `main`" with its checklist. Result: pass for what is built, with five items open (the three findings, the `call limit` retry test with B13b, the new pages not judged by a person, B10, F-4 and F-7). Handover to `@security.eng` confirmed by the operator and raised as H-117. `*run-evals` is not re-run; the 6 evaluation calls left are unspent.
- 2026-12-11 · persona `qa-eng` · action `test-unit` + `test-integration` (H-118, SEC-010: the two tests the SAD names that did not exist) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · new Tier 1 files `tests/tier1/test_model_output_shown_as_text.py` (CR-015's display test: HTML added to the extractor's rule name, the verifier's flag explanation and the judge's reasoning is stored as written and shown escaped on G1, G2, G3 and the GP calendar, month and list views) and `tests/tier1/test_verifier_changes_no_row.py` (CR-006, AM T-08: each row is identical just before and just after every verifier call, and every stored field equals what the extractor or code wrote, version 1, demo row on). Four deliberate breaks, each caught, each file restored identical: escaping off for every page; `|safe` on the judge's reasoning only; the verifier editing the row it is given; stage A changing a flagged row after the verifier returns. Full suite 1210 passed, 0 failed; `ruff check backend tests` clean; real-name scan empty. No app code, template, snapshot or SAD changed; no database under `data/` opened; no model call, no real key, no paid call. H-118's Outcome filled; closing SEC-010 is `@security.eng`'s.
- 2026-12-11 · persona `qa-eng` · action `update` (H-119, SEC-012 and the `host-build` CI job; operator's request) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · part (1), PR #334: the H-091 to H-094 Security row now says three `except Exception` in `backend/`, all failing closed. Part (2): new subsection "CI on every pull request (H-119)" under "Whole-repository test state" records both CI jobs and QA's view that `host-build` should block a merge as `checks` does. Found while checking: `main` has no branch protection and no ruleset, so "blocks" is an agreed rule, not one GitHub enforces; read with `gh api` only, no setting changed (operator's decision, with `@devops.eng`). Docs only; no code, test, workflow or database touched; no model call.
- 2026-12-11 · persona `qa-eng` · action `update` (operator's request) · docs only · the H-119 CI subsection now records the branch protection the operator turned on for `main` the same day (pull request required, `checks` and `host-build` required from GitHub Actions, no owner bypass, no force-push or deletion). Read back from `gh api` before writing. No code, test or workflow changed.
- 2026-12-11 · persona `qa-eng` · action `test-unit` (H-130, the flaky stage-timer test; operator's request) · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · `tests/tier1/test_unexpected_error.py` only: the stage-timer test records only the stage's own time-limit timer; any other timer made during the test is real and not counted. Reproduced CI's `assert (2 == 1)` with one stray timer on the old test, then passed with the new one; removing `timer.cancel()` from `stages.py` still fails the test (restored). `ruff` clean; full suite 1214 passed, 1 failed, the same single H-128 failure as unchanged `main` (`tests/tier2/test_trace_export.py`, "can't start new thread"). H-119 and H-130 moved to Done in `handoffs.md`. No app code changed; no database under `data/` opened; no model call.
