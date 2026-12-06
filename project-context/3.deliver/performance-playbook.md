# Performance playbook

Owner: `@qa.eng`. 2026-12-06. Docs only: no code, prompt, grader, threshold or schema changed, and no model call was made.
Every figure below is copied from `project-context/2.build/evals.md` (section 6) or `project-context/2.build/qa.md`; nothing is
re-measured. No raw report, trace or log is committed, and no real name appears.

**What this is for.** A short, repeatable way to make the three agents faster, cheaper or more accurate **without** weakening
anything that keeps the product safe. It is a method and a log, not a result: it claims no pass.

## 1. What performance means here

Four numbers. Each one is read from a field the app already stores (the `trace` columns in `sad.md` section 4, "The `trace`
columns") or from a report the evaluation grader saves.

| # | Number | How it is worked out | Where it comes from | Threshold | Baseline (runs 3, 4, 5) |
|---|---|---|---|---|---|
| 1 | **Time per run** (agent time) | The sum of `duration_ms` over every trace line of the run: retries, late calls and the two copy-case calls included. It is not the time the specialist spends at a gate | `trace.duration_ms`; criterion EC-010 | Under 5 minutes on each run, 3 of 3 runs | 38.5 s, 37.8 s, 36.2 s (mean 37.5 s): pass 3 of 3 |
| 2 | **Cost per run** | The sum of `cost_usd` over every trace line, retries included. The trace must add up to the run's own cost count, and no line may be an estimate | `trace.cost_usd`, `trace.cost_estimated`; criterion EC-012 | Under US$2.00 on each run (US$2.50 is the hard stop), 3 of 3 runs | US$0.0423, US$0.0430, US$0.0423: pass 3 of 3 |
| 3 | **First-try success, per role** | For one role (extractor, verifier or judge): the share of its calls that were the first request of the unit (`attempt_n` 1), answered, with an empty `validation_error` and `provider_error`, and a `stop_reason` of `stop` | `trace.attempt_n`, `trace.validation_error`, `trace.provider_error`, `trace.stop_reason`; roles told apart by `step` and by the three `prompt_version` values | None in the SAD section 9 table. It is a monitoring number (`evals.md` section 7: "first-pass success per role (no re-ask, D5)") | 19 of 19 calls on every run: attempt 1, stop reason `stop`, 0 validation errors, 0 provider errors |
| 4 | **Accuracy** | The EC criteria, graded against the answer key. A model criterion passes only on **3 of 3** runs of one commit (EC-R1). EC-002 is marked by the operator (EC-R5) | The Stage A and Stage B reports (`backend/evaluation/`), and the operator's marks for EC-002 | Per criterion in `evals.md` section 2 | Pass 3 of 3: EC-003, 005, 006, 007, 009, 021. **Miss:** EC-001 (1, 2, 1 of 6), EC-002 (10 of 12 on each run), EC-004 (3, 3, 2 of 6) |

**Read number 3 carefully.** "First-try success" means the answer was usable (it matched its schema, on the first request). It does not mean
the answer was right. The baseline shows exactly that gap: 19 of 19 calls were first-try successes, and EC-001 still missed on every run. Number 3
tells you the plumbing works; number 4 tells you whether the content is right.

**Also measured, but not one of the four.** Review time (EC-011) is how long the person takes from G1 opened to G3 published. It comes from audit
timestamps, not the trace: 7 min 14 s on the rehearsal run `RUN-20261206-1` (`qa.md`; one run, one person who knows the demo data).

**Where the baseline stands today.** Numbers 1 and 2 have a very large margin (about 37.5 s against 300 s; about US$0.043 against US$2.00).
Number 4 is where the gap is. So the first target for any change is accuracy, not speed or cost.

## 2. The loop

Five steps. Do them in order, and change one thing per turn of the loop.

1. **Baseline.** One evaluation cycle: three real runs on one commit, with no prompt, model setting or code change between them (EC-R10 point 3).
   Read the saved reports and the trace export. The baseline stands until a new cycle replaces it (the B9 baseline is `RUN-20261206-3`, `-4`, `-5`).
2. **Find the top bottleneck from the traces.** Put the four numbers against their thresholds, then go one level down, by role. Today's reading, from
   `evals.md` section 6: the verifier is the costly role (US$0.0298 to 0.0304 per run), the judge is the slow one (17.4 to 18.9 s), and the extractor is where
   the accuracy misses start (every EC-001 miss is the responsible-role field, 14 of 18 row-runs). Fix the biggest gap against a threshold first, not the biggest number.
3. **Change ONE thing.** One card wording change, or one model setting, or one code check. The prompt version hash and the pinned model ID in the trace say
   which one moved (`evals.md` section 7, "Change attribution"). A model-facing change needs a recorded operator decision first (EC-R10 point 3).
4. **Re-measure on the same inputs, and re-check accuracy and safety.** Same mock data, same answer key, same graders. One run (label `tuning`, capped at
   60 calls, with the half-day limit of EC-R9) shows whether the change moved anything; **only a new cycle of three can claim a pass** (EC-R1). One run is reported as
   one run: never best-of, never pooled with runs on another prompt version (EC-R1a). Then check that nothing else moved: EC-003, EC-005, EC-006 and EC-021, and
   the Tier 1 tests, which block merges.
5. **Record it.** A decision-log row for the decision (`sad.md` decision table, `decision-log.md`), the figures in `evals.md` section 6, and one row in the
   improvements log in section 5 below. A change that is not in the log did not happen.

## 3. Levers, and whether they fit us

One line each. "Fit" is how well the lever matches this project today; "risk" is what could go wrong.

| Lever | Fit | Risk |
|---|---|---|
| **Prompt or card wording** | **Best fit.** It is the lever already used (H-115) and it aims at the real gap, accuracy. Cards live in `backend/config/agents.yaml` and `tasks.yaml` | Needs a new cycle to claim a pass, and runs on a different prompt hash are not like-for-like. Wording alone did not fix three rows (OBL-04, 05, 06); the code check flags them |
| **Model choice per role** | **Low fit now.** Models are pinned per role (DL-40) and DL-55 kept the verifier as it is; no comparison has been run. Time and cost have wide margins, so a faster or cheaper model buys little | A model change is model-facing: new cycle, new baseline. `model_returned` must still equal the pinned model |
| **Reasoning effort** | **Possible, unmeasured.** Pinned today at none for the extractor (temperature 0), low for the verifier, medium for the judge (DL-40). The judge answers "unsure" where the key says "applies" on OBL-01 and OBL-02, so more effort is a guess worth testing, once | More effort adds time and cost, and whether it would fix more rows than it disturbs is not known. A request that does not carry the pinned setting is flagged `off_pinned_setting` and must stay at 0 |
| **Fewer calls** | **Low fit.** A run is about 19 calls (5 extractions, 7 verifications, 6 judgements, plus the injection case), and costs about US$0.04 | Merging calls changes what the model sees, so it is a model-facing change and a new cycle. A new retry, re-ask, tool or memory is a SAD edit first (project rules) |
| **Caching** | **Poor fit.** It is not in the design, and calls are small (a few thousand input tokens each), so the saving would be cents | It would change what a trace line costs ("cost from the provider's usage data"), and the trace and cost cap rely on that being exact. Would need a SAD edit first |
| **Parallel calls** | **Not needed.** Units run one after another by decision (DL-56); about 37.5 s against a 5-minute limit | Running units in parallel is a release with a SAD edit first: it touches the stage timer, the order of `attempt_n` ("in the order sent") and how the cost cap counts each request |

## 4. Guardrails never traded away

Speed, cost or a better score is never a reason to loosen one of these. If a change needs one of them to move, stop and ask: it is a SAD edit and an
operator decision, not a tuning step.

- **The human gates (G1, G2, G3).** Nothing is approved, decided or published without a person. A change may make a gate easier to read, never skippable.
  The scripted gates exist for evaluation runs only.
- **The quote check (W-04, rule QN-1).** A row whose quote is not word for word in its paragraph cannot be approved, with no override. It is code, not a model.
- **The copy checks (H-115, `backend/domain/copy_check.py`).** The role check and the applicability copy check. They flag a row for the specialist; they do not drop it
  or fix it. A faster page or a cheaper run must still show them.
- **Agents never compute dates.** Dates and the business-day rule come from code (EC-003: 0 computed dates, the rule stays "not confirmed"; EC-007: calendar against the key).
- **The cost cap.** US$2.00 per run is a strict ceiling and US$2.50 is the hard stop (CR-017). Evaluation has its own call cap (74 for the one cycle, DL-64) and tuning has 60
  calls (EC-R9, DL-65). A change that needs more is an operator decision.
- **3 of 3 for a pass.** A model criterion passes only on three consecutive runs of one commit (EC-R1). One run is one run (EC-R1a).
- **No re-ask on a bad answer (D5).** An answer that fails its schema is never sent again. Without this, "first-try success" (number 3) would mean nothing.

## 5. Improvements log

One row per change. "Before" and "after" are the figures as recorded; where a figure was not measured, the cell says so rather than guessing.

| # | Change | Before | After | Cost | Decision |
|---|---|---|---|---|---|
| 1 | **Timeout retry (DL-43).** A call that fails on a transport or provider problem (timeout, no connection, rate limit, server error) is retried once, after a short wait; only a second failure ends the unit. Built earlier. Tests: `tests/tier1/test_crews.py` | Not measured: no real run has needed a retry, so there is no before-and-after figure | Not measured on a real failure: no retry has been needed. Every real call graded so far was attempt 1 (19 of 19 on each baseline run; 18 of 18 on the rehearsal run, `qa.md`). The tests show a failing call is exactly two requests (the call and one retry), not three, that the retry repeats the same prompt and settings, and that a bad answer is never retried | None seen in any real run. By design a retry is one extra request, written as its own trace line, charged and counted by the cost cap | **Keep.** It protects a run from a passing provider fault, and the tests pin its limits |
| 2 | **Extractor role field and applicability copy (H-115, #287, DL-65).** The extractor card was changed so the applicability sentence is copied word for word from the source and the responsible-role field is not filled from it, and two code checks (`check_responsible_role`, `check_applicability_copy`) flag a row at G1. Prompt version `aa365db76f401580` became `cbf2c737b7e556c1` | Baseline runs 3, 4, 5 (commit `955965e`): EC-001 **1, 2, 1 of 6**; EC-002 **10 of 12** on each run | Tuning run `RUN-20261206-6` (commit `4124327`): EC-001 **3 of 6**; EC-002 **10 of 12** | **11 calls, US$0.0277**, one run, **not a cycle** (`evals.md` section 6). It stopped at G1 after Stage A, so it is not like-for-like with the 19-call baseline runs (US$0.0423, US$0.0430, US$0.0423). Time was not recorded | **Keep the fix.** The three rows that still miss on the role field (OBL-04, 05, 06) were flagged by the code check at G1 and the operator confirmed it on the page, so the person can correct them. The two EC-002 misses (OBL-01 "this circular", OBL-04 "Foreign") come from the source's own wording; the person bridges them at G1 |

**Two things to keep in mind when reading row 2.**

- **It was not a one-thing change.** The card wording and the code checks were fixed together by the operator's decision (DL-65), so the log cannot say which half
  did what. The applicability copy half held (all six sentences are word for word in the source). The role half did not fully hold.
- **One run cannot tell a fix from luck.** OBL-01 and OBL-03 now pass, but OBL-06 now misses, and in the baseline OBL-06 passed twice and missed once. A second run, or a
  new cycle, is what would separate the two (`qa.md`, "Not tested here").

## 6. Production monitoring

The monitoring plan is `evals.md` section 7 ("Production Monitoring Recommendations"): trace fields to log, dashboard metrics, threshold alerts, change attribution and the
business-KPI translation. This playbook adds nothing to it except these two points.

- **A correction to that section.** It says "The raw stop reason is not a column; add it only if the spike shows it matters." That is out of date: `stop_reason` has been a
  trace column since H-073 (`sad.md` section 4), and the baseline read it on every call (`stop` on all 19 calls of each run). It is the field that shows a cut-off answer
  (`length`). The line in `evals.md` is corrected in the same pull request.
- **Known limitation, F-7 (`qa.md`).** The H-115 code flags are worked out when the G1 page is built and **stored nowhere**. A saved report or trace cannot say whether G1
  flagged a row; for `RUN-20261206-6` the operator's sighting on the page is the only record. So the flag rate per role, the most useful accuracy signal for the role field,
  cannot be a dashboard number today. **Next step if this went to production:** store each flag (row, check, result) when G1 is built, so flags per run can sit beside the
  four numbers. Storing it is a schema change, so it is a SAD edit first and the operator's decision (`@system.arch`, then `@backend.eng` if approved). It is a low-severity
  evidence gap: no behaviour is wrong today.

## Audit

- 2026-12-06 · persona `qa-eng` · action `document-performance` (docs only; operator request) · wrote this file; corrected one stale line in `evals.md` section 7 (the stop reason is a trace column, H-073). Figures read from `evals.md` and `qa.md`, `sad.md` section 4 and the decision table; nothing re-measured. `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · no model call, no database opened, no code, prompt, grader, threshold or schema changed.
