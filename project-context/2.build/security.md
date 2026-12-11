# Security assessment: the MVP build (B10)

Owner: `@security.eng`. Handoff H-117 (from `@qa.eng`, operator decision 2026-12-06). Assessed on `origin/main` at `c22e49d`
(2026-12-06). Runtime `AAMAD_TARGET_RUNTIME=crewai`, `AGENTS_MODE=stand_in` for every check I ran: **no model call, no real key,
no paid call, no `.env` value read, `data/app.db` and `data/spike.db` not opened.** Read-only review: no code, prompt, config or
dependency was changed. This file is the only thing added.

QA's last code read was `d901dc9`. Between `d901dc9` and `c22e49d` only `qa.md` and `handoffs.md` changed (checked with `git diff`), so
QA's read of `backend/` still describes what I assessed.

## Result in plain words

- **No Critical or High finding.** Nothing I found lets a remote visitor spend money, publish a calendar, reach a model key, or change the
  audit trail through the application as built, provided the app stays on its default local address (SEC-004 explains what that rests on).
  So there was no reason to stop and ask before writing.
- **What holds, checked by running it, not only by reading it:** all 14 specialist-only routes refuse the General Partner role with
  403 and send a signed-out visitor to sign-in; a forged or tampered session cookie gains nothing beyond what the sign-in page already
  gives; the scripted evaluation identity (`specialist-eval`) cannot be forged into a cookie; model-written text is escaped on every page
  I tried; SQL-shaped ids do nothing; the full suite passes with no key and no `.env` (1138 passed, 4 skipped, 114 subtests).
- **14 findings: 1 Medium, 10 Low, 3 Info.** Six are **fix-now** (small, mostly one line or one command), five are **accepted gaps**
  for a local-only demo (four confirmed by the operator, section 5), three are **future work**. The one Medium is about dependencies (SEC-001).
- **Python vulnerability lookup (`pip-audit`), run by the operator after this document was first written:** 35 advisories in 2 transitive packages,
  `chromadb` (4 distinct, no fixed version listed) and `filelock` (30, fixed in 4.3.0). Neither is imported by our code; the `chromadb` ones concern a Chroma
  **server** we never run, and the `filelock` one I read is local-only and low impact (SEC-013, SEC-014). Not a clean result, and not an urgent one.
  The Node side: 0 known vulnerabilities.
- **Since then (2026-12-11):** the deploy work closed SEC-001, SEC-002 and SEC-013 and mostly closed SEC-011; handoff H-120 (#323) then
  closed SEC-003 and SEC-008, H-118 (#326) closed SEC-010, and H-119 (#334) closed SEC-012. All six fix-now findings are closed. See "Status since this assessment" below.

How I classify: **fix-now** = do before Deliver (small and mechanical, or a one-command operator action); **accepted gap** = a real
limit that is safe for a local-only demo with mock data, stated so nobody mistakes it for a control (needs the operator's confirmation,
section 5); **future work** = needed before any hosted or shared use, or cheap hardening that can wait.

## Status since this assessment (2026-12-11)

The findings table in section 2 is the record of what was found on `c22e49d` and is left as written. This table says where each fix-now
and future-work finding stands **now**. Each row was checked on `main` at `3f722f4` on 2026-12-11, not only read from `deploy.md`; the SEC-003 and SEC-008 rows were rechecked at `140a0a3` (after #323).
The accepted gaps (SEC-004, 005, 007, 009, 014) are unchanged; `deploy.md` ("Section 5 gaps") says how the hosted copy keeps each one safe.

| ID | Now | Evidence on `main` | Still open |
|----|-----|--------------------|------------|
| SEC-001 | **Closed** (deploy PR #305) | `requirements.lock`: 150 packages, every one hash-pinned; CI installs it with `pip install --require-hashes`. The host installs `requirements-host.lock` (19 packages, no CrewAI). `pip-audit` re-run on both lock files on 2026-12-06 (`deploy.md` section 2): host lock clean; full lock only `chromadb` (SEC-014, accepted). This also does Open Question 1's "re-run once the lock exists" | nothing |
| SEC-002 | **Closed** (#305) | `.gitignore` line 39: `project-context/2.build/logs/` | nothing |
| SEC-003 | **Closed** (#323, H-120) | The operator did `chmod 600` on the only `.env` (2026-12-06, `deploy.md`); `scripts/new-session.sh` line 37 runs `chmod 600` on each copy it makes. Checked 2026-12-11 (file modes only, no value read): the main `.env` is `rw-------`, no other worktree held a copy, and a new worktree's copy came out `rw-------` | nothing |
| SEC-006 | **Open** (future work) | Unchanged. The hosted copy cannot hit it: no key and no CrewAI on the host | `@backend.eng` |
| SEC-008 | **Closed** (#305, then #323, H-120) | CI installs from the hash-pinned lock; both jobs pin `actions/checkout@11d5960…` (v4.4.0) and `actions/setup-python@a26af69…` (v5.6.0) by commit hash, the commits the `v4` / `v5` tags pointed to | nothing. Moving to a newer major version is a separate change, not a gap |
| SEC-010 | **Closed** (#326, H-118) | Two Tier 1 tests (they block a merge): `tests/tier1/test_model_output_shown_as_text.py` (CR-015: HTML planted in three model-written fields is stored as written and shown escaped on G1, G2, G3 and the GP calendar) and `tests/tier1/test_verifier_changes_no_row.py` (CR-006, AM T-08: each row identical before and after every verifier call, and every stored field equal to what the extractor wrote, version 1). Rechecked 2026-12-11 at `deb4b87`: I read both, ran them (2 passed), and made one break of my own that QA had not tried, `\|safe` on the GP calendar's "why" (`calendar.html` line 159): the display test failed ("raw markup reached the page"); file restored, passes again | nothing |
| SEC-011 | **Mostly closed** (#305) | `backend/web/security_headers.py` sends `Content-Security-Policy` (`script-src 'none'`), `X-Frame-Options`, `X-Content-Type-Options` and `Referrer-Policy`; `/openapi.json` is served to signed-in visitors only (`backend/main.py`) | No app-level length limit on reason fields (`@backend.eng`; low, the form parser already refuses very large values) |
| SEC-012 | **Closed** (#334, H-119) | `qa.md` (H-091 to H-094 verification, Security row) now says that diff added one `except Exception` and the repo has three, all failing closed, with a dated correction note. Rechecked 2026-12-11 at `15e65c1`: still exactly three in `backend/` (`runtime/crews.py:210`, `runtime/stages.py:350`, `evaluation/scripted_gates.py:171`; the last has moved from `:165` since the assessment, its code unchanged), and each still fails closed | nothing |
| SEC-013 | **Closed** (#305) | `filelock==4.3.3` in `requirements.lock`, pinned by `requirements-overrides.txt`; `pip-audit` no longer lists it | nothing |

**Count now:** of the six fix-now findings, all 6 closed. Of the three future-work findings, SEC-008 is closed, SEC-011
mostly closed, SEC-006 open.

## 1. Control Register verification

I read each row's code path and ran the evidence tests (full suite, clean environment). "Present" means the control exists in the code and
fails in the direction the SAD says. Where the SAD names a test I did not find by name, the Notes column says so; that is an evidence gap,
not a missing control (SEC-010).

| ID | Control | Owner | Fail direction | Evidence path | Status | Notes |
|----|---------|-------|----------------|---------------|--------|-------|
| CR-001 | Gate bypass: backend owns gate state | Build crew · `@security.eng` | fail closed | `backend/services/guards.py`, `gates.py` (`_complete_gate`), `decisions.py`, `publishing.py`, `runs.py`; `tests/tier1/test_gate_and_publish_checks.py`, `test_run_checks.py` | present | Every state-changing service calls the guards in the SAD's order (decidable-by, active, phase, version). Pages only submit decisions. |
| CR-002 | No agent has a tool | Build crew | fail closed by construction | `backend/runtime/crews.py` (`tools=[]`, `allow_delegation` false, `memory=False`), `backend/config/agents.yaml` | present | No `Task.context`, `output_pydantic`, `human_input`, code execution or knowledge source anywhere in `backend/` (D2, D3, D6 hold). |
| CR-003 | Invalid model output is refused | Build crew | fail closed | `backend/domain/guardrails.py`, `schemas.py`, `backend/runtime/wire_schema.py`; `tests/tier1/test_guardrails.py`, `test_wire_schema.py` | present | |
| CR-004 | Server checks the role on every write | Build crew · `@security.eng` | fail closed | `backend/web/deps.py` (`specialist`), `backend/services/auth.py` (`require_role`); `tests/tier1/test_roles.py` | present | **My own probe:** 14 of 14 specialist routes: GP gets 403, signed-out gets 303 to sign-in. Every POST-only route answers GET with 405. Refusals are audited. |
| CR-005 | Unsourced row cannot be approved | Build crew | fail closed | `backend/domain/quote_check.py`, `backend/services/decisions.py`; `tests/tier1/test_quote_check.py` | present | |
| CR-006 | The verifier cannot change a row | Build crew | fail closed | `backend/services/stage_store.py` (the only write to `rows` is one `INSERT`, in stage A) | present | By construction: no `UPDATE` or `DELETE` of `rows` exists in `backend/`. The named before-and-after test (AM T-08) was **not found by name** (SEC-010). **Since 2026-12-11:** `tests/tier1/test_verifier_changes_no_row.py` (#326; see Status). |
| CR-007 | No approval over a flag; "who files" from the five parties only | Build crew | fail closed | `backend/services/decisions.py` (`WHO_FILES_REQUIRED`, `VALIDATION`); `tests/tier1/test_decision_checks.py` | present | |
| CR-008 | No model computes a date | Build crew · `@qa.eng` | fail closed | `backend/domain/dates.py` (imports only `calendar`, `dataclasses`, `datetime`) | present | |
| CR-009 | Decide once; version checks | Build crew | fail closed | `backend/db/schema.sql` (`UNIQUE` on `row_decisions.row_id`, `verdict_decisions.verdict_id`), `services/decisions.py`, `guards.py` (`VERSION_MISMATCH`) | present | The database enforces it a second time, as the SAD says. |
| CR-011 | Calendar is all or nothing | Build crew | fail closed | `backend/services/stage_store.py` (one transaction, rollback on any error), `publishing.py` | present | |
| CR-012 | GP sees only the published version | Build crew | fail closed | `backend/services/calendar.py` (`get_published_calendar`, `_live_publication`); `tests/tier1/test_evaluation_publish.py` | present | A publication made by an evaluation run is filtered out (DL-60). |
| CR-013 | Audit and trace are append-only | Build crew · `@security.eng` | fail closed | `backend/db/schema.sql` (four `BEFORE UPDATE/DELETE` triggers); `tests/tier1/test_attempt_trace.py` | present, with a stated limit | No code path updates, deletes or replaces rows in either table (no `INSERT OR REPLACE`, no upsert anywhere). **Limit, as the SAD says:** not tamper-evident; anyone with the file can drop a trigger (SEC-007). `connection.py` uses `writable_schema` once, only on the `units` table, so it cannot weaken these triggers. |
| CR-014 | No typed text reaches a prompt | Build crew | fail closed | `backend/runtime/prompts.py`, `stages.py` (input builders take stored paragraphs, rows and facts only) | present | No reason, identity or audit text feeds any builder. |
| CR-015 | Sources are data; output shown as text | Build crew · `@security.eng` | fail closed | `backend/web/templates/` (Jinja autoescape), `backend/domain/sources.py` | present | **My own probe:** markup planted in stored row and flag text, and typed as a reason, comes out escaped on the G1 page, the refusal page and the page after a decision. The only `\|safe` is on a constant string (`check_rules.html:160`). The named display test was not found by name (SEC-010). **Since 2026-12-11:** `tests/tier1/test_model_output_shown_as_text.py` (#326; see Status). |
| CR-016 | Answer key stays out of prompts | `@system.arch` · `@qa.eng` | fail closed | `backend/domain/sources.py` (drops blockquotes, headings, tables; stops at `## Amendments`); `tests/tier1/test_prompt_leak.py`, `test_source_loader.py` | present | |
| CR-017 | Token and cost exhaustion | Build crew · `@qa.eng` | fail closed | `backend/runtime/stages.py` (cost check before each call), `settings.py`, `backend/services/trace.py` | present | Counted from the trace in the same database file (SEC-007). |
| CR-018 | Every request has a trace record | Build crew | fail closed | `backend/runtime/crews.py` (`AttemptRecorder`), `attempts.py`, `backend/services/trace.py` | present | The request guard refuses anything but `POST .../chat/completions`. It checks method and path, **not the host** (SEC-006). |
| CR-019 | GP text implies no permission or advice | `@ux.designer` · specialist | n/a (human review) | `backend/domain/wording.py`, `copy_check.py` | not assessable by code | A human control. Its record is part of B10's copy check, which is not done yet (QA, open item 4). |
| CR-021 | Secrets and real data | Operator · `@security.eng` | fail closed | `backend/settings.py`, `.env.example`, `.gitignore`, `scripts/git-hooks/run-checks.sh` | present, with findings | Section 3. No key-shaped value in any tracked file or in 759 commits except obvious placeholders. SEC-003, SEC-004. |
| CR-023 | One active run; a way out | Build crew | fail closed | `backend/services/runs.py` (`RUN_ACTIVE`, abandon, restart handling in `main.py`) | present | |
| CR-027 | Open date convention is marked | Build crew · `@ux.designer` | fail safe | `config/regulation/lu-part2.yaml` (`OQ-7`); EC-007 passes 3 of 3 (QA) | present | Display control; no security impact. |
| CR-028 | Publish needs an acknowledgement that matches | Build crew | fail closed | `backend/services/publishing.py` (`ACK_REQUIRED`: unticked, or lists differ) | present | The server recomputes both lists. |
| CR-029 | Planted demo row cannot be approved | Build crew · `@qa.eng` | fail closed | `backend/services/decisions.py` (`DEMO_ROW_NOT_APPROVABLE`) | present | |
| CR-030 | Stand-in by default; real mode is deliberate; call caps | Build crew · `@qa.eng` | fail closed | `backend/settings.py`, `backend/runtime/harness.py` (`CALL_CAPS`), `backend/evaluation/run_starter.py` (`build_plan`) | present | Default is `stand_in`; real mode refuses to start without `SPEND_ACTIVITY`; an unreadable count refuses the call. The suite ran with no key and no `.env`. |
| CR-032 | Retry is bounded | Build crew · `@qa.eng` | fail closed | `backend/services/runs.py:404` (`retry_run`) | **missing** (stub, block B13b) | The stub changes nothing and returns a sentence, so it fails closed by doing nothing. It writes **no audit entry** and has none of the refusal codes CR-032 lists (SEC-009). |
| CR-033 | Failure demo cannot reach real or evaluation runs | Build crew · `@qa.eng` | fail closed | `backend/services/runs.py` (refused unless `stand_in`), `backend/web/routes/runs.py` | present | |
| CR-031 | *Parked (F-18); not built* | | | | n/a | Not assessed. Appendix A is out of scope for this build. |

**D1 to D6** (the adapter-rule deviations in SAD section 2), checked in `backend/runtime/crews.py` and `crewai_setup.py`: D1 `max_retry_limit=0`,
HTTP `max_retries=0`, CrewAI's rate-limit retry forced to one attempt, our one retry capped at `MAX_ATTEMPTS = 2` · D2 no `Task.context` ·
D3 no `output_pydantic`, strict `response_format` plus our own check · D4 trace export built and checked against the store (T-D4-1; see SEC-002
for where it writes) · D5 `guardrail_max_retries=0` · D6 gates live in the backend, no `human_input`. **All present.**

**Git hooks** (`scripts/git-hooks/`, `core.hooksPath`): pre-commit and pre-push both run `run-checks.sh`, which blocks a staged `reference/`, `.venv`
or `.env`, runs the real-name scan, `aamad validate` and `ruff`, and **fails closed** if the identifier list, the validator or ruff is missing.
I saw that in practice: in a fresh worktree the hook refuses until `reference` and `.venv` are linked in. I linked them and did not use `--no-verify`.
**Present.** One limit: the hooks are local, so they protect only a machine that has them installed (CI cannot run the name scan by design, EC-020).

## 2. Findings

Ranked. "Owner" is who should make the change; I have changed nothing.

| ID | Severity | Class | Category | Location | Summary | Recommended owner |
|----|----------|-------|----------|----------|---------|-------------------|
| SEC-001 | Medium | fix-now | Dependencies | `pyproject.toml`, `requirements-dev.txt`, `.github/workflows/ci.yml` | The SAD says versions are "pinned in a lock file". Only the 11 direct packages are pinned; **149** packages are installed, so about 138 transitive packages float. CrewAI brings a large tree the app never uses (`chromadb`, `lancedb`, `onnxruntime`, `kubernetes`, `grpcio`, `mcp`, OpenTelemetry exporters). Real mode runs all of it in one process that holds the provider key. CI installs the same floating set. | `@devops.eng` (lock or constraints file, CI installs from it); `@backend.eng` to confirm the tree is unused |
| SEC-002 | Low | fix-now | Repository hygiene (EC-020) | `backend/evaluation/report.py:13` (`DEFAULT_OUT`), `.gitignore` | Evaluation reports and the trace export default to `project-context/2.build/logs/<run_id>/`, inside the public tree, **not git-ignored** (D4 names that folder). A stray `git add .` after an evaluation run would publish raw model outputs and costs. The folder does not exist on the operator's machine today, so nothing has landed there; the operator has been passing `--out`. The real-name scan would still catch a real name. | `@devops.eng`: one `.gitignore` line for `project-context/2.build/logs/`, **in the deploy PR** (operator decision 2026-12-06: the export is never committed) |
| SEC-003 | Low | fix-now (operator) | Secrets handling | `.env` (permissions only; value not read), `scripts/new-session.sh` | `.env` is mode `rw-r--r--`, readable by other accounts on the machine, and the setup script copies it to every new worktree with the same mode. It is the one file that may hold the provider key. | Operator: `chmod 600` on `.env` and on each worktree copy; `@devops.eng`: make the script do it |
| SEC-004 | Low | accepted gap | Session secret | `backend/settings.py:136` to `140`, `backend/main.py`, `Makefile:19` | If `SESSION_SECRET` is empty or still the placeholder, the app silently signs the cookie with a **public constant** from the repo. **Probe:** a cookie forged with it works as `specialist-1` (which the sign-in page offers freely) and as `gp-1`; a forged `specialist-eval` is refused, because `identity_from_session` accepts only the two sign-in identities. No escalation locally. It becomes a real hole if anyone else can reach the app (then Medium). **"Local only" rests on the run command's default bind (`127.0.0.1`, because `make run` passes no `--host`), not on anything in the code:** nothing refuses `--host 0.0.0.0`. The cookie is `HttpOnly` and `SameSite=Lax`, with no `Secure` flag (plain http on localhost). | Accepted for local-only use; **trigger:** refuse to start in real mode or when hosted unless a real secret is set (`@backend.eng`, with CR-031) |
| SEC-005 | Low | accepted gap | CSRF | `backend/main.py` (`SessionMiddleware`) | No token on any form; `SameSite=Lax` is the whole defence, as the SAD states. Cross-site posts do not carry the cookie. Residual: cookies are not scoped by port, so another page served from `localhost` on a different port counts as same-site. In real mode `POST /specialist/runs` spends money. | Accepted, as SAD section 8 says; for a hosted copy, accepted only if it is stand-in only with mock data and no model key (DL-66); the parked CR-031 token is required before hosted use with real mode, a key or real data |
| SEC-006 | Low | future work | Key destination | `backend/runtime/crews.py` (`AttemptRecorder.on_outbound`), `backend/runtime/spike.py:666` | The request guard allows only `POST .../chat/completions` but does **not check the host**. The OpenAI client honours `OPENAI_BASE_URL` from the shell, so a stray value sends the real key to that host. Only the spike command prints the endpoint; the web app and the evaluation command do not. | `@backend.eng`: refuse a real call unless the host is the provider's (tests use `127.0.0.1`); a SAD note first (`@system.arch`) |
| SEC-007 | Low | accepted gap | Spend control, audit integrity | `backend/runtime/harness.py`, `backend/db/schema.sql`, `.gitignore` | The call caps and the cost count are read from the trace in the local database files, which the operator is told they can delete to "start from nothing"; deleting them resets every count. The append-only triggers are application-level and can be dropped by anyone with the file. Both are stated limits (SAD "not tamper-evident"), fine for a one-person local demo. The real backstop for money is a **spend limit at the provider**, which I cannot see. | Accepted; operator confirms a provider-side budget is set (Open Question 2) |
| SEC-008 | Low | future work | Supply chain, CI | `.github/workflows/ci.yml` | Actions are pinned by tag (`checkout@v4`, `setup-python@v5`), not by commit hash. The workflow itself is tight: `contents: read`, no secrets, no `pull_request_target`, no model key, stand-in only, Tier 2 non-blocking by design. | `@devops.eng`, with SEC-001 |
| SEC-009 | Low | accepted gap | Control register (missing) | `backend/services/runs.py:404` | CR-032 (Retry, B13b) is not built. The stub fails closed by changing nothing, but writes no audit entry for the refusal and has no `RETRY_*` codes. Also untested: "a `call limit` failure cannot be retried" (QA open item 2). DL-54 lets Retry be dropped. | Accepted until B13b; if built, `@security.eng` re-checks CR-032 and its audit |
| SEC-013 | Low | fix-now | Dependencies (known vulnerabilities) | `filelock` 4.2.12, required only by `huggingface_hub` | `pip-audit` reports 30 advisories (CVE-2026-144333 to 144404), all fixed in **4.3.0**. I read one (a read-write lock overlapping on a SQLite header: local access only, low integrity and availability impact); the other 29 I did not read individually. Our code does not import `filelock`, and it is not loaded when CrewAI loads in real mode. | `@devops.eng`: take 4.3.0 into the lock file (SEC-001) and run the suite |
| SEC-014 | Low | accepted gap | Dependencies (known vulnerabilities) | `chromadb` 1.5.9, required by `crewai` | `pip-audit` reports 4 distinct advisories (PYSEC-2026-311, 3813, 3814, 3815) and **lists no fixed version**, so an upgrade is not available. I read their titles: pre-authentication and authenticated code injection, and tenant or RBAC checks missing, all in Chroma's **server**. We never start a Chroma server, CrewAI memory is off (`memory=False`, CR-002) and no `backend/` code imports it. The library is loaded when CrewAI loads in real mode, which is not the same as running the vulnerable server. I read the titles only, not the advisory bodies. | Accepted while memory, knowledge and any Chroma server stay off; **trigger:** a SAD edit that turns CrewAI memory or knowledge on, or a fixed release (`@devops.eng` re-runs the lookup against the lock file) |
| SEC-010 | Info | fix-now | Test evidence | `tests/` | I did not find, by name or by content, the SAD's display test for CR-015 ("model output containing HTML is shown as text") or the before-and-after test for CR-006 (AM T-08). The behaviour is right (my probes show it), but the evidence the SAD promises is thin. | `@qa.eng` adds two small Tier 1 tests |
| SEC-011 | Info | future work | Hardening | `backend/main.py` | No security response headers (`Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`); `/openapi.json` is served to a signed-out visitor (18 paths) although `/docs` and `/redoc` are off; no app-level length limit on reason fields (the form parser refused a 2 MB value with 400). Harmless on localhost with working escaping. | `@backend.eng`, before any hosted use (with CR-031) |
| SEC-012 | Info | fix-now (wording) | Documentation | `qa.md` (verification section) | It says the repo has "one `except Exception`". There are three: `backend/runtime/crews.py:210`, `backend/runtime/stages.py:350` (the E-11 one), `backend/evaluation/scripted_gates.py:165`. I checked each: all three fail closed (the unit or the run ends as failed). `stages.py` keeps only the error's class name; the other two keep the error text, in the trace or the run's stop reason, which is stored in the git-ignored database and key-scrubbed on export. No risk; only the sentence is off. | `@qa.eng` |

Coverage the template asks for, in one line each: **direct injection** none possible (no typed text in a prompt, CR-014) · **indirect injection** sources are
fixed mock files placed as data, quotes checked in code (CR-015, CR-005), the injection copy case passes 3 of 3 (EC-021, QA) · **token and cost
exhaustion** per-call `max_tokens`, per-run cap, call caps (CR-017, CR-030; SEC-007) · **tool abuse** no tools, no delegation, no memory (CR-002) ·
**data exposure** local database in a git-ignored folder, mock data only, GP view reads the published version only (CR-012) · **fairness injection points**
the loader strips the answer key (CR-016) · **reconstructable decision logs** audit entry links to its trace record; tamper-evidence is a stated limit (CR-013, SEC-007).

**Checked, no finding:** the one `subprocess` call (`backend/evaluation/run_starter.py:155`) uses a fixed `git` argument list, no shell, no user text; the two
f-string SQL sites use a table name read from `sqlite_master` (`copy_calls.py:83`) and a constants dict (`connection.py:145`), never request input; every other
query is parameterised; the only network client imported is `httpx`, inside the request interceptor; `yaml.safe_load` is used; no `eval`, `exec`, `pickle` or `shell=True`;
static files do not serve `../` paths; CrewAI's telemetry, tracing and version check are forced off in code before import (`crewai_setup.py`), not only in `.env`.

## 3. Secrets and environment handling

- **Tracked files:** the only secret-shaped values are placeholders: `.env.example` (`sk-REPLACE-ME…`, `REPLACE-ME-with-a-local-random-value`) and
  four test files that use obviously fake keys to test the scrubber and the settings. No key, token, private key or credential file is tracked.
- **History:** I scanned the patch text of all 759 commits on every ref (name scan and key-shape scan; matched text never printed). **Real-name scan: 0 hits.**
  Key-shape scan: 5 hits, exactly the five placeholder files above. No `.env`, database, key or backup file was ever added on any branch.
- **Working tree real-name scan** (the CLAUDE.md command): empty.
- **Handling:** the key is read once in `backend/settings.py` into a field marked `repr=False`; it is passed only to the model client and to the trace export
  as a value to **remove** (`trace_export.remove_secrets` also removes anything shaped like `sk-…` or `Bearer …`). `.env` is git-ignored and was never read by me;
  `data/`, `reference/` and `docs/` are git-ignored too (`docs/` apart from the two public notes). CI holds no key.
- **Findings from this section:** SEC-002 (export folder), SEC-003 (`.env` mode and copies), SEC-004 (public fallback secret), SEC-006 (key destination).
- **Not checked, by instruction:** the contents of `.env`, so I cannot say whether a real key is set, whether `SESSION_SECRET` is a real value, or whether
  `OPENAI_BASE_URL` is set in your shell. See Open Question 3.

## 4. Dependency and supply-chain notes

- **Direct, pinned exactly:** `fastapi`, `uvicorn`, `jinja2`, `python-multipart`, `itsdangerous`, `pyyaml`, `crewai`; tests `pytest`, `httpx`; tools `aamad`, `ruff`.
  `pip check` reports no broken requirements. The Node side (`tests/visual`, Playwright, dev-only) has a lock file with 3 packages; `npm audit` found
  **0 known vulnerabilities**.
- **Transitive, not pinned (SEC-001):** 149 installed, 11 pinned. The CrewAI tree is the reason: it pulls in vector-store, ML-runtime, Kubernetes, gRPC and MCP
  packages that a "no tools, no memory, no retrieval" app does not use. The code switches memory, tools and delegation off (CR-002), so these packages are
  installed but not exercised; they are still attack surface at install time and import time.
- **Unfamiliar names, checked:** `httpx2` and `httpcore2` are required by `huggingface_hub`; their metadata gives the `pydantic/httpx2` repository and the original
  `httpx` author. I treat that as plausible, not proven; a lock file with hashes (SEC-001) would pin exactly what was reviewed.
- **Known-vulnerability lookup for Python (`pip-audit`, run by the operator):** 35 advisories in 2 packages, none in a direct dependency: `chromadb` (SEC-014) and `filelock` (SEC-013). It ran with `--no-deps` on the installed list, so it is only as good as that list; a hash-pinned lock file (SEC-001) would let it be re-run on exactly what CI installs.
- **Deferred:** licence review, SBOM, and a vendor-risk read of the model provider's terms are outside this MVP assessment.

## 5. Accepted risks

**SEC-004, SEC-005, SEC-007 and SEC-009 were confirmed by the operator on 2026-12-06** (Open Question 4), for local, single-user use with mock data. **SEC-014 was confirmed by the operator on 2026-12-06 (Open Question 8).** Conditions the operator attached are in the last column and in the note below the table.

| ID | Risk | Owner | Rationale | Trigger that ends the acceptance |
|----|------|-------|-----------|----------------------------------|
| SEC-004 | Public fallback session secret | Operator | Sign-in is a mock and offers both roles; the forged identity gains nothing the page does not give. `specialist-eval` cannot be forged. | The app is reachable by anyone else, or is hosted |
| SEC-005 | No CSRF token | Operator | Stated in SAD section 8; `SameSite=Lax`; local, or a hosted copy that is stand-in only with mock data and no model key (DL-66). | Hosted use with real mode, a model key or real data: the CR-031 token is required first (DL-66) |
| SEC-007 | Caps and audit protection rest on local files | Operator | One-person demo; mock data; a monthly hard-stop spend limit is set at the model provider (operator, 2026-12-06), which is the real money backstop. | More than one operator, or real data |
| SEC-009 | Retry (CR-032) not built | Operator | Fails closed by doing nothing; DL-54 allows dropping it. | B13b is built |
| SEC-014 | Known `chromadb` server advisories, no fixed version | Operator | Not reachable: no Chroma server, memory off, never imported (operator accepts it as a gap, 2026-12-06). | We enable CrewAI memory, or run Chroma; a fixed release also ends it |

**Operator's condition for the planned deploy (2026-12-06):** stand-in only, no model key on the host. SEC-004 and SEC-005 stay accepted *there* only if the host sets a real random
`SESSION_SECRET` (`@devops.eng`). **Resolved 2026-12-06.** (1) The SAD now records the answer as **DL-66** (`sad.md`, `decision-log.md`, merged as #302): a CSRF token is required before any hosted use with real mode, a model key or real data, and a stand-in-only deploy with mock data and no key may run with SEC-005 accepted. **DL-66 notes that no code stops a model key being set on a host** while `DEPLOY_MODE` is parked, so "no key on the host" depends on the host's configuration. (2) On a host, SEC-011 (no security headers, public `/openapi.json`) and the bind address (nothing in code refuses `--host 0.0.0.0`) go to `@devops.eng`'s deploy PR (operator, 2026-12-06).

## Sources

- `project-context/handoffs.md` (H-117); `2.build/qa.md` (sections "Verification: B8 and B9 on `main`", findings F-3 to F-10); `2.build/evals.md` (section 7);
  `2.build/backend.md`, `frontend.md`, `integration.md` (read for context; no change); `1.define/sad.md` (Control Register, section 8 threat table, D1 to D6, DL-45,
  DL-59, DL-61, E-11, EC-019, EC-020); `.cursor/agents/security-eng.md`; `.cursor/templates/security-template.md`; `aamad.config.yml` (runtime `crewai`).
- Code and config inspected on `c22e49d`: `backend/` (settings, main, web, services, db, domain, runtime, evaluation), `config/`, `.gitignore`, `.env.example`,
  `.github/workflows/ci.yml`, `scripts/git-hooks/`, `scripts/new-session.sh`, `pyproject.toml`, `requirements-dev.txt`, `tests/visual/package*.json`.
- Run on `c22e49d`, in a worktree with a scrubbed environment (no key, no `.env`): the full suite (`tests/tier1`, `tests/tier2`, `tests/test_answer_key.py`:
  1138 passed, 4 skipped, 114 subtests); two throwaway probes against a temporary database in stand-in mode (cookie flags and forgery, the route matrix,
  escaping, injection-shaped ids, response headers); `npm audit --package-lock-only`; `pip list` and `pip check`; the real-name and key-shape scans over the
  working tree and over all 759 commits.
- Not committed: the two probe scripts. They are about 120 lines each and can be handed to `@qa.eng` as the starting point for SEC-010.

## Assumptions

- The app is run **locally by one operator on mock data** (SD MN-001, SAD section 8). Every "accepted gap" depends on that and says what ends it.
- `AGENTS_MODE=stand_in` for all my checks. I did not assess real-mode behaviour beyond reading the code and the fake-provider tests; the real-run evidence is QA's.
- QA's account of the real runs (cost, call counts, 0 off-pinned calls) is taken as recorded; I opened no database to verify it.
- F-8 to F-10 (EC-001, EC-002, EC-004 misses) are **quality findings, not security findings** (DL-34); I did not re-grade them.
- My own attempt to run `pip-audit` was refused by the permission checker and I did not work around it; the operator then ran it and the output is recorded here. I read 5 of the 35 advisory titles (all 4 `chromadb`, 1 `filelock`) in the public advisory database; the other 29 `filelock` entries are assumed to be the same family, not read.
- The operator confirmed on 2026-12-06 that a monthly spend limit is set at the model provider. The amount is deliberately not written here (public repository). The operator confirmed it is a **hard stop** (requests are refused at the limit), not only an alert.

## Open Questions

1. **Closed 2026-12-06.** The operator ran `pip-audit`; see SEC-013 and SEC-014. Still to do: re-run it once the lock file exists (SEC-001), so it describes what CI installs. **Done 2026-12-06** by `@devops.eng` on both lock files (`deploy.md` section 2).
2. **Closed 2026-12-06.** The operator confirms a monthly limit is set at the model provider and that it is a **hard stop**, so it bounds the money even if a call-cap file is deleted (SEC-007).
3. **Three facts only you can read from `.env` and your shell** (I did not look): is `SESSION_SECRET` a real random value rather than empty or the placeholder (SEC-004);
   is `OPENAI_BASE_URL` unset in the shell you run real mode from (SEC-006); and which worktree folders hold a copy of `.env` that should be tightened or deleted (SEC-003). **The SEC-003 part is answered 2026-12-11:** no other worktree held a copy, and the script now locks each new one (file modes checked only).
4. **Closed 2026-12-06.** The operator confirms SEC-004, SEC-005, SEC-007 and SEC-009 (conditions in section 5). SEC-014 is closed by Question 8. `@devops.eng` can proceed once the six fix-now items are scheduled.
5. **Closed 2026-12-06.** The evaluation trace export is never committed (operator); `@devops.eng` adds it to `.gitignore` in the deploy PR (SEC-002).
6. **Closed 2026-12-06.** `@system.arch` recorded **DL-66** (merged as #302): the CSRF token (CR-031) is required before any hosted use with real mode, a model key or real data; a stand-in-only deploy with mock data and no key may run with SEC-005 accepted (section 5).
7. **Not done in B10 and not mine:** the acceptance pass, the accessibility check and the copy review (CR-019, EC-018) are still open per QA.
8. **Closed 2026-12-06.** The operator accepts SEC-014 (`chromadb`) as a gap: transitive via CrewAI, never imported, memory off, no Chroma server. **Trigger:** we enable CrewAI memory or run Chroma.

## Audit

- 2026-12-06 · persona `security-eng` · actions `assess-security`, `scan-secrets`, `review-deps`, `document-security` (handoff H-117) · `AAMAD_TARGET_RUNTIME=crewai` ·
  `AGENTS_MODE=stand_in` · on `origin/main` `c22e49d`, in its own worktree on branch `security-eng/assess-b10`. Read-only apart from this file.
  No code, prompt, config, dependency, test or snapshot changed. No model call, no real key, no paid call. `.env` values not read or printed; `data/app.db` and
  `data/spike.db` not opened. `npm audit` and the local scans ran; my own `pip-audit` attempt was refused by the permission checker, so the operator ran it, and SEC-013 and SEC-014 were recorded from its output and from five public advisory summaries. Update of the same day: the operator's answers to Open Questions 1 to 4 recorded. No `--no-verify`.
  Result: no Critical or High finding; 14 findings (1 Medium, 10 Low, 3 Info); 6 fix-now, 5 accepted gap, 3 future work. Handoff H-117's Outcome is left for the
  operator to close, because this task allowed only this one document to change.
- 2026-12-06 · persona `security-eng` (at the operator's instruction) · action `document-security` · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · docs only, this file only. Recorded the operator's decisions on #301: (1) SEC-014 accepted as a gap, trigger "we enable CrewAI memory or run Chroma" (new Open Question 8, closed); (2) the hard-stop spend limit was already recorded (Open Question 2); the amount stays out of the repo; (3) SEC-005 now cites DL-66 (#302) and Open Question 6 is closed; point 4, the host checks (headers, public `/openapi.json`, bind address), is for `@devops.eng`'s deploy PR and is only noted in section 5. No code, config, dependency or test changed; no model call. Not changed: the finding counts in the summary (SEC-014 was already counted as an accepted gap). No `--no-verify`.
- 2026-12-11 · persona `security-eng` (at the operator's instruction) · action `document-security` · `AAMAD_TARGET_RUNTIME=crewai` · docs only. Added "Status since this assessment": each fix-now and future-work finding checked on `main` at `3f722f4` (lock files, CI install line, `.gitignore`, `security_headers.py`, `/openapi.json` route, `filelock` version, `new-session.sh`, `qa.md`, `tests/`), not only read from `deploy.md`. Section 2's findings table left as the record of `c22e49d`. Open Question 1's re-run marked done. No code, config, dependency or test changed; no model call; `.env` not read. No `--no-verify`.
- 2026-12-11 · persona `security-eng` (at the operator's instruction) · action `document-security` · `AAMAD_TARGET_RUNTIME=crewai` · docs only, this file only. Marked SEC-003 and SEC-008 **Closed** after H-120 (#323): checked on `main` at `140a0a3` (`scripts/new-session.sh` line 37, the four `uses:` lines in `.github/workflows/ci.yml`), and the modes of the main `.env` and the worktree copies (modes only; no `.env` value read or printed). Summary line, Status table, count and Open Question 3 updated; section 2's findings table left as the record of `c22e49d`. Not rechecked here: SEC-010 (`@qa.eng`'s #326, H-118, merged since); its row still says "Open". No code, config, dependency or test changed; no model call. No `--no-verify`.
- 2026-12-11 · persona `security-eng` (at the operator's instruction) · action `document-security` · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · this file only. Rechecked SEC-010 after H-118 (#326) on `main` at `deb4b87`, in its own worktree: read both new Tier 1 tests, ran them (2 passed), and broke one thing QA had not tried (`\|safe` on the GP calendar's "why", `calendar.html` line 159): the display test failed, then passed once the file was restored (`git status` clean; no app file changed in the commit). Marked SEC-010 **Closed**; summary, Status table, count and the CR-006 and CR-015 Notes updated; section 2's findings table left as the record of `c22e49d`. For other owners (not edited): the "evidence thin" notes in `deploy.md` (`@devops.eng`) and `sad.md` (`@system.arch`) can now name the two tests, as H-118's Outcome says. No model call; `.env` not read. No `--no-verify`.
- 2026-12-11 · persona `security-eng` (at the operator's instruction) · action `document-security` · `AAMAD_TARGET_RUNTIME=crewai` · `AGENTS_MODE=stand_in` · docs only, this file only. Rechecked SEC-012 after H-119 part 1 (#334) on `main` at `15e65c1`: `qa.md` now states three `except Exception`; `grep` of `backend/` finds exactly three (`crews.py:210`, `stages.py:350`, `scripted_gates.py:171`); I read `scripted_gates.py` around the moved line and it still ends the run with the error's class and text (fail closed); the only change to the three files since `c22e49d` is `38fe33a` (H-126), which does not touch these handlers. Marked SEC-012 **Closed**; summary, Status table and count updated. Section 2's finding row left as written (it records `:165` as found). All six fix-now findings are now closed. No app code changed; no database opened; no model call.
