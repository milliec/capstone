# Deploy runbook: hosted, stand-in-only copy (free plan)

Owner: `@devops.eng`. Runtime `AAMAD_TARGET_RUNTIME=crewai` (from `aamad.config.yml`). **The host runs stand-in mode only and does not
install CrewAI at all.** Built on `origin/main` at `03388e8` (2026-12-06), branch `devops-eng/standin-deploy`.
**Deployed on 2026-12-06** to https://compliance-calendar-demo.onrender.com (Render free plan), by the operator from the Blueprint in `render.yaml` (merged to `main` as `64068be`; the log does not show which commit Render built). The live evidence is in the section "Live evidence (2026-12-06)" below. Before that, everything was built and rehearsed on a laptop with the host's exact build and start commands.

## Result in plain words

- **Host:** Render, free web service plan. No card is asked for (Render's free-plan pages say so). If Render ever asks for a card or payment, **stop**: that is
  outside this deploy.
- **What visitors can do:** sign in as the mock specialist or the mock General Partner and run the whole stand-in review (fixed test outputs, mock data).
  **They cannot cause a model call:** no key exists on the host, `AGENTS_MODE` is `stand_in`, and the host does not even install the agent library.
- **What a restart does:** the free plan wipes the host's files on every restart, redeploy and after 15 idle minutes, so the database starts empty each time. For a
  mock-data demo that is fine and it is also a clean reset. The first visit after an idle spell takes about a minute to wake up.
- **Checklist:** **every row is met live (rows 1 to 17).** Evidence: the guard's HOST CHECK block from the live log, a 16 of 16 smoke run on the live URL by `@devops.eng`, the same 16 of 16 reproduced by the operator from a second machine, the operator's own G1 to G3 click-through (fonts and layout fine), and the operator's confirmation that Render asked for no card or payment. **SEC-003 is also closed** (the operator's `chmod 600` on the only `.env`).

## 1. Release scope

- **Version:** `0.0.1` (`pyproject.toml`), unchanged. This is a hosting step, not a new release of the product. No feature was added.
- **QA status (`qa.md`):** pass for what is built, with open items stated there: F-8 to F-10 (quality misses, not security), the `call limit` retry test (B13b), the
  new pages not yet judged by a person, B10 acceptance and accessibility. None of them changes what a stand-in-only host can do. **Scoped known gap:** QA did not
  test the pages on a real host; the smoke script below does the mechanical part.
- **`security.md` status:** B10 done at `c22e49d`: no Critical or High; 14 findings. This PR closes **SEC-001** (lock file), **SEC-002** (export folder ignored),
  **SEC-008** (CI installs from the lock; since H-120, 2026-12-11, both actions are pinned by commit hash in both jobs), **SEC-011** (headers, `/openapi.json`) and **SEC-013** (`filelock`).
  **SEC-003** (`.env` file mode): the operator did `chmod 600` on the only `.env` on 2026-12-06, and since H-120 `scripts/new-session.sh` sets mode 600 on each copy it makes. Closed since by other owners: **SEC-010** (#326, H-118: the two named Tier 1 tests for CR-015 and CR-006) and **SEC-012** (#334, H-119: `qa.md` wording). Not closed: SEC-006 (`@backend.eng`, future work; the host cannot hit it, as it has no key and no CrewAI). `security.md` records the final status of each (`@security.eng`).
- **`evals.md` status:** baseline cycle recorded, three criteria missing. **Not applicable to this host:** the host makes no model call, so evals.md's Production
  Monitoring Recommendations (trace fields, cost dashboards, alert thresholds) have nothing to attach to here. They stay with the local evaluation runs.
- **App code changed in this PR (small, display and hosting only):** `backend/web/security_headers.py` (new), `backend/main.py` (about 14 lines: headers, and
  `/openapi.json` served to signed-in visitors only). No gate, decision, prompt, schema or model setting was touched. Operator asked for both on 2026-12-06.

## 2. Hosting and CI

| Item | Value |
|---|---|
| Host | Render, **free** web service (`render.yaml`, name `compliance-calendar-demo`) |
| Python | `PYTHON_VERSION=3.12.11`. **Needed:** Render's default is 3.14 and this project requires `<3.14` |
| Build command | `pip install --require-hashes -r requirements-host.lock` (19 packages, every one hash-checked; CrewAI not installed) |
| Start command | `python scripts/check_host_env.py && python -m uvicorn backend.main:create_app --factory --host 0.0.0.0 --port $PORT` |
| Why `0.0.0.0` | Render must reach the app. The app's own default is `127.0.0.1` (SEC-004). The host is the only place that sets it. |
| Port | `$PORT`, set by Render |
| Health check | `GET /health` (`{"status":"ok"}`), already in the app |
| Auto deploys | **after green CI** (`autoDeployTrigger: checksPass`, which replaces the deprecated `autoDeploy: false`). Deploys now happen automatically: each push to `main` runs CI, and Render deploys that commit only if every check passes. Render does not deploy if a check fails or if no checks are detected, so a red `main` stays on the previous deploy. **Why this is safe:** auto deploy changes *when* a build starts, not *what* runs. Every deploy still goes through the same build and the same start command, so the start-up guard (`scripts/check_host_env.py`) runs on every automatic deploy and refuses to start if a model key or `AGENTS_MODE=real` ever appears. A manual deploy from the dashboard still works. |
| Disk | none (free plan). The SQLite file `data/app.db` is created on start and lost on restart |
| Free-plan limits | spins down after 15 idle minutes (about 1 minute to wake); 512 MB; pooled 750 instance-hours a month, then suspended until next month (a hard stop, not a charge); Render may restart it at any time; no shell access |

**CI** (`.github/workflows/ci.yml`), no model call, no key:

| Job | Stage | What changed |
|---|---|---|
| `checks` | install | **Now installs from `requirements.lock` with hashes enforced** (SEC-001), then the app with no dependency lookup |
| `checks` | lint, Tier 1 (blocking), Tier 2 (not blocking), `aamad validate` | unchanged |
| `host-build` (new) | install `requirements-host.lock` only, run the guard, start the app, run `scripts/smoke_host.sh` | proves on every pull request that the host recipe still builds and starts without CrewAI |
| visual | not added | No template or stylesheet changed. The existing `tests/visual` check stays a local command; **I ran it on this branch: 5 passed, nothing re-recorded** |

**Lock files** (all hash-pinned, work on macOS and Linux, regenerate with the command in each file's first lines):

| File | Contents |
|---|---|
| `requirements.lock` | **150 pinned packages** (the whole tree, including CrewAI and the test and dev tools). Was: 11 pinned, about 138 floating. `filelock` is **4.3.3** (SEC-013). |
| `requirements-host.in` / `requirements-host.lock` | The 6 direct packages without CrewAI: **19 packages**, same versions as the full lock |
| `requirements-overrides.txt` | the one override (`filelock>=4.3.0`), so the lock is reproducible |

**`pip-audit` re-run on the lock files (2026-12-06):** `requirements-host.lock`: **no known vulnerabilities**. `requirements.lock`: **only `chromadb` 1.5.9** (PYSEC-2026-311,
3813, 3814, 3815; no fixed version listed), which is **SEC-014, accepted by the operator**. **`filelock` is gone.** `pip-audit` covered 147 of the 150 packages; the other
three (`colorama`, `pywin32`, `httpx2-jsfetch`) are marked for Windows or browser-only use in the lock and are never installed on macOS, Linux or the host.

## 3. Environment and access

**Variables on the host (names; values only where they are not secret):**

| Name | Value | Who sets it |
|---|---|---|
| `AGENTS_MODE` | `stand_in` | `render.yaml` |
| `SESSION_SECRET` | random, 256-bit, **generated by Render** (`generateValue: true`) | Render, on first deploy. Never in git, never shown to Claude. Kept on later deploys. |
| `SESSION_COOKIE_SECURE` | `true` | `render.yaml`. Puts the `Secure` flag on the session cookie (#306); off by default so local runs over http still work |
| `PYTHON_VERSION` | `3.12.11` | `render.yaml` |
| `PORT` | set by Render | Render |

**Names that must NOT exist on the host, ever** (the guard refuses to start if one does, even with an empty value): `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_*`, anything ending
`_API_KEY`, `LLM_MODEL_*`, `SPEND_ACTIVITY`; `AGENTS_MODE` set to anything but `stand_in`; a `.env` file in the app folder; a missing, short (under 32 characters) or placeholder `SESSION_SECRET`.
The other `.env.example` names (`RUN_COST_CAP_USD`, `STAGE_TIME_LIMIT_*`, `CALL_TIMEOUT_*`, `LLM_MAX_TOKENS_*`, `STAND_IN_UNIT_PAUSE_S`, `DATABASE_PATH`) are not set; the app's defaults apply
(pause 1 s per unit, database `data/app.db`).

**Access, least privilege:** Render reads the public GitHub repository (no deploy key, no write access, no GitHub app needed for a public repository). The host holds **no** model key and **no**
other credential. The only value an operator ever types is their own Render sign-in.

## 4. Live Control Register

Carried from the SAD and `security.md` section 1. "Live evidence" is what shows the control on the **hosted** copy: the Tier 1 test that runs in CI on the same commit, or the smoke or guard line.
Escalation for every row: the person who sees it tells the operator; the operator opens a handoff to the owner named. Any row that stops holding on the host means **suspend the service first** (section 7), then escalate.

| ID | Control | Owner | Fail direction | Live evidence on the host | Status here |
|----|---------|-------|----------------|---------------------------|-------------|
| CR-001 | Backend owns gate state | Build crew · `@security.eng` | fail closed | `tests/tier1/test_gate_and_publish_checks.py`, `test_run_checks.py` (CI) | present, unchanged |
| CR-002 | No agent has a tool | Build crew | fail closed | `backend/runtime/crews.py`; **and CrewAI is not installed on the host** (guard line `crewai installed here: no`) | present, plus host removes the library |
| CR-003 | Invalid model output refused | Build crew | fail closed | `test_guardrails.py`, `test_wire_schema.py` | present; no model on the host |
| CR-004 | Role checked on every write | Build crew · `@security.eng` | fail closed | `test_roles.py` (CI); smoke: signed-out `/openapi.json` redirects | present |
| CR-005 | Unsourced row cannot be approved | Build crew | fail closed | `test_quote_check.py` | present |
| CR-006 | Verifier cannot change a row | Build crew | fail closed | by construction (`stage_store.py`); `tests/tier1/test_verifier_changes_no_row.py` (#326, closed SEC-010) | present |
| CR-007 | No approval over a flag | Build crew | fail closed | `test_decision_checks.py` | present |
| CR-008 | No model computes a date | Build crew · `@qa.eng` | fail closed | `backend/domain/dates.py` | present |
| CR-009 | Decide once; version checks | Build crew | fail closed | database `UNIQUE` plus `guards.py` | present |
| CR-011 | Calendar is all or nothing | Build crew | fail closed | `stage_store.py` one transaction | present |
| CR-012 | GP sees only the published version | Build crew | fail closed | `test_evaluation_publish.py` | present |
| CR-013 | Audit and trace append-only | Build crew · `@security.eng` | fail closed | `test_attempt_trace.py`. **On the host the database is wiped on restart**, so the audit trail does not outlive a restart (not tamper-evident, SEC-007) | present, with stated limit |
| CR-014 | No typed text reaches a prompt | Build crew | fail closed | `prompts.py`; no prompt is built on the host | present |
| CR-015 | Output shown as text | Build crew · `@security.eng` | fail closed | Jinja autoescape; **plus the new policy `script-src 'none'`**, so even an escaping slip could not run a script (smoke check) | present, strengthened |
| CR-016 | Answer key out of prompts | `@system.arch` · `@qa.eng` | fail closed | `test_prompt_leak.py` | present |
| CR-017 | Token and cost exhaustion | Build crew · `@qa.eng` | fail closed | n/a on the host: **no model call is possible** | present; not exercised |
| CR-018 | Every request has a trace record | Build crew | fail closed | `test_request_guard.py`; host makes no model request | present; not exercised |
| CR-019 | GP text implies no permission | `@ux.designer` | human review | not assessable by code; B10 copy check still open | open (not mine) |
| CR-021 | Secrets and real data | Operator · `@security.eng` | fail closed | **Guard output at every start** (names only); `render.yaml` has no key; no `.env` in the repo; `.gitignore` | present |
| CR-023 | One active run; a way out | Build crew | fail closed | `runs.py` `RUN_ACTIVE`. **On a public copy two visitors share one site**, so one visitor's run can block another's until it is abandoned | present; see Open Questions |
| CR-027 | Open date convention marked | Build crew · `@ux.designer` | fail safe | EC-007 | present |
| CR-028 | Publish needs matching acknowledgement | Build crew | fail closed | `publishing.py` | present |
| CR-029 | Planted demo row cannot be approved | Build crew · `@qa.eng` | fail closed | `DEMO_ROW_NOT_APPROVABLE` | present |
| CR-030 | Stand-in by default; real mode deliberate | Build crew · `@qa.eng` | fail closed | `settings.py`; **host adds 3 more layers: no key, guard, no CrewAI** (section 5 of the checklist) | present, strengthened |
| CR-032 | Retry is bounded | Build crew | fail closed | **missing** (B13b stub); SEC-009 accepted | accepted gap |
| CR-033 | Failure demo cannot reach real runs | Build crew · `@qa.eng` | fail closed | `runs.py` | present |
| CR-031 | *Parked (F-18); not built* | | | `DEPLOY_MODE` and T-HOST-1 are **not** used. The guard is a deploy-layer script, not that control (DL-66) | n/a |

**Host controls added by this deploy** (not SAD register rows; no ID invented in the SAD's numbering):

| ID | Control | Fail direction | Live evidence |
|----|---------|----------------|---------------|
| HOST-1 | No model key or real-mode setting can exist on the host | refuses to start | deploy log "HOST CHECK" block; `tests/tier1/test_host_deploy.py` |
| HOST-2 | CrewAI is not installed on the host | real mode cannot run | guard line `crewai installed here: no`; `test_host_lock_has_no_crewai_...` |
| HOST-3 | Real random `SESSION_SECRET`, made on the host | refuses to start if missing, short or a placeholder | guard line `SESSION_SECRET: set (44 characters, value not shown)` |
| HOST-4 | Security headers on every response, no script allowed | n/a | `scripts/smoke_host.sh`; `test_host_deploy.py` |
| HOST-5 | `/openapi.json` hidden from signed-out visitors | answers like any missing page | smoke script |
| HOST-6 | Every package hash-pinned; build fails on a changed package | build fails | `--require-hashes` in the build command; `host-build` job |
| HOST-7 | Evaluation export never committed (SEC-002) | n/a | `.gitignore` line; test |

## 5. Spend and rate posture

- **`aamad.config.yml` has no `spend` or `model` block** (it holds only `runtime.target`), so there is no per-request ceiling or model allowlist to copy. Stated, not invented.
- **Model spend on the host: none, by construction.** No key, no real mode, no CrewAI. A visitor cannot cause a paid call. The provider-side hard-stop limit (security.md, SEC-007) bounds
  *local* real runs only and is irrelevant to the host.
- **Hosting spend: US$0.** The free plan has no overage; at the 750-hour pool it is suspended, not charged. No card is on file.
- **Rate posture:** the app has no rate limit. The worst a visitor can do is slow the single 512 MB instance or fill a run slot (CR-023). Both end with a restart. If traffic looks abusive: suspend (section 7).

## 6. Observability

- **Per request:** Render's log stream shows uvicorn's line per request (method, path, status; no cookies, no bodies). The app's own audit and trace tables hold run history, but they are wiped on restart.
- **At every start:** the guard prints the host's environment variable **names** (never values) and the proof lines (`OPENAI_API_KEY: absent`, `AGENTS_MODE=real: absent`, `app mode on start: stand_in`).
- **Dashboards:** only what Render's dashboard shows for a free service (logs, deploy events, basic metrics). **No cost, p50/p95 or model-error dashboards**, because nothing here calls a model.
- **Business-KPI translation from `evals.md`:** not applicable (no model call on the host). Recorded as a scoped gap.
- **Alert threshold:** none automatic on the free plan. The operator's manual check is the smoke script (section 8).

### Outcome Document

- **Before metric:** no hosted copy exists; nobody except the operator can try the review end to end.
- **Auditable control:** the deploy log's HOST CHECK block plus a passing `scripts/smoke_host.sh https://<the service URL>` (16 checks on https), saved by the operator.
- **Measurement owner:** the operator.
- **When the after metric will be recorded:** **recorded 2026-12-06.** The operator ran `scripts/smoke_host.sh` on the live URL from a second machine: 16 of 16 PASS (see Live evidence). Re-run it after every redeploy or restart the operator notices.
- **Reuse note:** `scripts/smoke_host.sh` works against any URL, including `http://127.0.0.1:8000`. `scripts/check_host_env.py` can guard any other host.

## 7. Rollback

- **Model or prompt change rollback criterion:** not applicable. No model or prompt runs on the host, and none may be added. A model or prompt change goes through the local evaluation rule (DL-34) and never to this host.
- **Kill switch (fastest, no data to lose):** Render dashboard, the service, **Suspend**. The site is unreachable at once and nothing is charged. **Resume** brings it back.
- **Roll back a bad deploy:** dashboard, the service, **Events** (or **Deploys**), choose one of the two most recent previous deploys, **Rollback**. (Free plan: only the two most recent; Render's own limit.)
  Or **Manual Deploy**, choose a specific commit.
- **Data:** there is nothing to restore; the database is rebuilt empty on every start.
- **Secret:** `SESSION_SECRET` can be rotated by deleting the variable in the dashboard and redeploying (Render makes a new one). Everyone is then signed out. Do this if you ever suspect it leaked.
- **If a key ever appears on the host:** the guard stops the next start. Remove the variable, **rotate that key at the provider**, and redeploy.

## 8. Deploy checklist (the proof)

Status: **Met (rehearsal)** = shown on a clean copy with the host's exact build and start commands; **Met (rehearsal and live)** = also shown on the live host; **Blocked** = still needs the operator.

| # | Requirement | Evidence | Status |
|---|---|---|---|
| 1 | Stand-in mode only on the host | `render.yaml` sets `AGENTS_MODE=stand_in`; guard prints `app mode on start: stand_in`; specialist page says "stand-in agents (… no AI model is called)" and never "real model" | **Met (rehearsal and live)** |
| 2 | **No model key on the host:** variable names listed, `OPENAI_API_KEY` absent | Guard prints all variable **names** (values never) then `OPENAI_API_KEY: absent`. Rehearsal names: `AGENTS_MODE, HOME, LC_CTYPE, PATH, PORT, PWD, PYTHON_VERSION, SESSION_SECRET, SHLVL, _, __CF_USER_TEXT_ENCODING`. No key-shaped name. | **Met (rehearsal and live)** |
| 3 | `AGENTS_MODE=real` absent | Guard prints `AGENTS_MODE=real: absent`. **Negative test:** with `AGENTS_MODE=real` the guard prints `REFUSED` and the server did not start | **Met (rehearsal and live)** |
| 4 | Guard refuses a key | **Negative test:** with a fake `OPENAI_API_KEY` (and separately `LLM_MODEL_JUDGE`) the guard exits non-zero and uvicorn never starts | **Met (rehearsal)** |
| 5 | The app starts in stand-in | Uvicorn started (`Application startup complete`) after the guard; the whole stand-in happy path (87 tests incl. green path, demo row, demo failure, roles) passed **on the host-only install** | **Met (rehearsal and live)** |
| 6 | CrewAI cannot run on the host | Not installed: build lists 19 packages; guard prints `crewai installed here: no (real mode cannot run)` | **Met (rehearsal)** |
| 7 | Real random `SESSION_SECRET` set on the host, never committed | `generateValue: true`; guard prints `set (44 characters, value not shown)`; test fails if `render.yaml` holds a value | **Met (rehearsal and live)** |
| 8 | Basic security headers | 6 headers + a policy with `script-src 'none'`, `frame-ancestors 'none'`; smoke checks 2 to 9 | **Met (rehearsal and live)** |
| 9 | `/openapi.json` hidden from signed-out visitors | smoke: 303 to `/sign-in`, no route list; signed-in still served | **Met (rehearsal and live)** |
| 10 | Full lock file, hashes enforced (SEC-001) | `requirements.lock` (150), `requirements-host.lock` (19); this worktree's `.venv` built from it with `--require-hashes`; full suite on it | **Met** |
| 11 | `filelock` 4.3.0 or newer (SEC-013) | 4.3.3 in the lock; `pip-audit` no longer lists it | **Met** |
| 12 | `pip-audit` on the lock files | host lock: clean; full lock: only accepted `chromadb` (SEC-014) | **Met** |
| 13 | Evaluation export ignored (SEC-002) | `.gitignore` line; `git check-ignore` matches `project-context/2.build/logs/…`; test | **Met** |
| 14 | Free tier, no card | Render free web service; no card on Render's free-plan pages; **the operator confirmed on 2026-12-06 that Render asked for no card or payment** | **Met (live)** |
| 15 | Live host answers and passes the smoke script | `scripts/smoke_host.sh https://<service URL>` | **Met (live): 16 of 16, 2026-12-06** |
| 17 | Session cookie has the `Secure` flag on the host (SEC-004 follow-up, #306) | `render.yaml` sets `SESSION_COOKIE_SECURE=true`; `test_host_deploy.py` checks it; `tests/tier1/test_session_cookie_secure.py` (#306) shows the flag is on the cookie only when set; smoke script check `Secure flag on the session cookie` | **Met (rehearsal and live)** |
| 16 | CI green on the PR (new `host-build` job on Linux) | PR #305: `checks` passed (install from the lock, lint, tests) and `host-build` passed (guard, start, smoke script) on Linux | **Met** |

### Live evidence (2026-12-06)

From the host's own deploy log (pasted by the operator) and a smoke run from outside. **Names only; no value appears.**

- **Guard, live:** `RESULT: OK. Stand-in is the only mode; no model key is present.` Lines: `OPENAI_API_KEY: absent`, `AGENTS_MODE=real: absent`, `SESSION_SECRET: set (44 characters, value not shown)`, `app mode on start: stand_in`, `model key loaded by the app: no`, `crewai installed here: no (real mode cannot run)`.
- **Variable names on the host:** the guard printed the full list. I read every name: none ends in `_API_KEY`, none starts with `OPENAI_` or `LLM_MODEL_`, and `SPEND_ACTIVITY` is absent. Ours are `AGENTS_MODE`, `PYTHON_VERSION`, `SESSION_SECRET`, `SESSION_COOKIE_SECURE` (plus `PORT`); the rest are Render's own (`RENDER_*`, `KUBERNETES_*`, tool paths). The list is long because the free build image carries many tool variables; none of them is ours or a key.
- **Start:** uvicorn started after the guard; Render's `/health` checks returned 200. `HEAD /` returned 405 (Render's own probe; the app does not allow HEAD on `/`; harmless).
- **Smoke, from outside:** `scripts/smoke_host.sh https://compliance-calendar-demo.onrender.com` gave **16 of 16 PASS**, including the six security headers, `script-src 'none'`, the signed-out `/openapi.json` redirect with no route list, the **`Secure` flag on the session cookie**, and the specialist page saying "stand-in agents" and never "real model".
- **Operator, 2026-12-06:** reproduced `scripts/smoke_host.sh` **16 of 16 PASS** on the live URL from a second machine; completed a **G1 to G3 click-through on the live site, fonts and layout fine** (so the live font download works under the policy); confirmed **Render asked for no card or payment**; and did **`chmod 600` on the only `.env`** (SEC-003). `@devops.eng` checked the file's permissions only (mode 600) and that no worktree holds a copy; no value was read.
- **Not covered:** nothing from the original list. Not tested: behaviour under many simultaneous visitors.

**Section 5 gaps: does the hosted deploy keep each one safe?** (`security.md` section 5, accepted by the operator for local use; the planned-deploy condition is stand-in only, no key.)

| Gap | Kept safe by the deploy? | How, and what stays open |
|---|---|---|
| **SEC-004** public fallback session secret | **Yes, as long as the host's secret is real.** | The host sets a random 256-bit `SESSION_SECRET` and the guard **refuses to start** with a missing, short or placeholder one, so the public constant can never sign a cookie there. Still true: mock sign-in offers both roles to anyone, so a signed cookie proves nothing beyond "someone chose a role". The cookie now carries `Secure` on the host (`SESSION_COOKIE_SECURE=true`, row 17). |
| **SEC-005** no CSRF token | **Yes (DL-66 condition).** | DL-66 allows this deploy because it is stand-in only, mock data, and no model key. The host has no key (HOST-1), so a forged post cannot spend money; `SameSite=Lax` stays; `form-action 'self'` and `frame-ancestors 'none'` now also limit cross-site forms and framing. The token (CR-031) is **required before** any real mode, key or real data on a host. |
| **SEC-007** caps and audit rest on local files | **Yes.** | Nothing on the host is spendable (no model call possible). The database is wiped on restart, so a deleted cap file resets nothing that matters. Audit durability is **worse**, not better: the log does not survive a restart. Fine for a demo; the real audit is the local one. |
| **SEC-009** Retry (CR-032) not built | **Yes.** | The stub changes nothing and calls nothing; there is no model to retry. Unchanged. |
| **SEC-014** `chromadb` server advisories | **Yes, and stronger.** | `chromadb` is **not installed on the host** (not in `requirements-host.lock`). In the full lock it remains, and `pip-audit` still lists it: accepted, trigger unchanged (memory on, or a Chroma server). |

## What the operator must do (nothing here can be done by Claude)

1. ~~Review and merge the PR~~ **Done** (#305 and #306 merged). The Blueprint reads `render.yaml` from the branch you choose; to deploy before merging, pick `devops-eng/standin-deploy`.
2. ~~Create a Render account~~ **Done.**  *(Original rule:* free; **if it asks for a card or any payment, stop and tell me.***)* **If it asks for a card or any payment, stop and tell me.**
3. ~~(done 2026-12-06)~~ In Render: **New, Blueprint**, connect the public repository (the repository's GitHub URL), choose the branch, **Apply**. It should list one **Free** web service and no secrets to fill in. If the plan shown is not Free, stop.
4. ~~(done 2026-12-06)~~ Wait for the deploy to turn **Live**. Open **Logs**: find the block starting `HOST CHECK (stand-in only)` and confirm it ends `RESULT: OK`. **Copy that block** (names only, no values) into the PR or to me: it is the live proof for checklist rows 1 to 7.
5. ~~(covered 2026-12-06 by the guard's name list in the live log)~~ In **Environment**, confirm only `AGENTS_MODE`, `PYTHON_VERSION`, `SESSION_SECRET` exist (Render adds `PORT` and its own at run time). **Do not add anything**, least of all a model key.
6. ~~(done 2026-12-06, run by `@devops.eng`: 16 of 16)~~ On your laptop run `scripts/smoke_host.sh https://<the service URL>`; all checks (15 on plain http, 16 on the https host: the extra one is the `Secure` cookie flag) should say PASS. First call may take a minute while the free host wakes.
7. ~~(done 2026-12-06 by the operator: G1 to G3, fonts and layout fine)~~ **Click through it once yourself:** sign in as the specialist, start a review, go through G1, G2, G3. Check the page looks right.
8. ~~(SEC-003 done 2026-12-06: `chmod 600` on the only `.env`)~~ Decide the open items below.

## Future Work (deferred, not MVP)

Custom domain; uptime monitor to keep the free host awake (a ping every 10 minutes would also use up the 750-hour pool faster, so not done); persistent database (needs a paid disk or a Postgres port, not planned); pinning GitHub Actions by commit hash (SEC-008); the CSRF token and `DEPLOY_MODE` (parked F-18) before any real-mode or real-data hosting; autoscaling and multi-region (never for this demo).

## Sources

- `project-context/2.build/security.md` (sections 1, 2, 5; SEC-001, 002, 004, 005, 007, 009, 011, 013, 014; Open Questions 5, 6); `qa.md` (verification of B8 and B9); `evals.md` status as read in `qa.md`;
  `project-context/1.define/sad.md` (DL-66, section 5, CR-031, `.env` names); `aamad.config.yml`; `.env.example`; `Makefile`; `.github/workflows/ci.yml`; `scripts/new-session.sh`.
- Render's public documentation (free web services, Blueprint spec, Python version, rollbacks), read 2026-12-06.

## Assumptions

- **Hosting target.** Render free web service, chosen because the operator said "free tier only" and "if anything needs payment or a card, stop". SAD Appendix A's parked design names Railway; **Appendix A is not used** (Build card, Never row) and
  this is **not** `DEPLOY_MODE`. Render's free-plan pages say no card is needed; I have not signed up, so I cannot prove it until the operator does (checklist row 14).
- Stand-in only, mock data, no key, per the operator's instruction of 2026-12-06 and DL-66. The accepted gaps are accepted **for this condition only**.
- A reviewer of the live copy may share one running site with other visitors (CR-023); the database is empty after every restart.
- The scope is "run the existing MVP end to end", not a product launch: no sign-off on the model's accuracy (F-8 to F-10 stay open) and no B10 acceptance claimed.

## Open Questions

1. **SAD wording (`@system.arch`).** SAD section 5 still says "Hosting: local only", and the Never row keeps `DEPLOY_MODE` parked. DL-66 allows a stand-in-only host, and the operator asked for this one. Should section 5 name this hosted copy? (I did not edit the SAD.)
2. **Host choice (operator).** Confirm Render. If you prefer another free host, the guard, the lock files and the smoke script carry over; only `render.yaml` changes.
3. **`Secure` cookie flag: resolved.** #306 added `SESSION_COOKIE_SECURE`; `render.yaml` sets it to `true` (checklist row 17).
4. **Page look under the new policy: resolved.** The pages need `style="..."` attributes and Google Fonts, so the policy allows both; scripts are fully blocked and no template uses one. The visual snapshot check passed (5 passed, nothing re-recorded) but feeds the pages a pinned copy of the font stylesheet. **The operator's live click-through on 2026-12-06 found fonts and layout fine**, which covers the live font download.
5. **Google Fonts** is loaded from Google by every page (existing behaviour), so each visitor's browser contacts Google. Fine for a mock demo; say if you want the fonts served from the app instead (a `@frontend.eng` change).
6. **Who else can reach it?** The link is public, sign-in is a mock, and both roles are offered to anyone. Share the link only as widely as you are comfortable with. When to record the after metric (Outcome Document) is yours to set.
7. **`ux-review.md`** has no entry for the G1 flag look or G2 changes (QA open item 3); not a deploy blocker, noted under the template's "UI in scope" rule.
8. **Tested live:** the guard and smoke script on the real host (16 of 16, by `@devops.eng` and again by the operator from a second machine), and a full G1 to G3 click-through by the operator. Still untested: load from many simultaneous visitors.
9. **Small, not mine (`@qa.eng` or `@frontend.eng`):** the visual harness leaves `tests/visual/.tmp-eval-g1`, `-g2` and `-g3` folders that `.gitignore` does not cover (it lists only `.tmp-eval/`), so a stray `git add .` after a visual run would add them. I deleted mine and did not change the ignore rule.

## Audit

- 2026-12-06 · persona `devops-eng` · actions `prepare-release`, `define-deploy`, `configure-cicd`, `document-deploy` · `AAMAD_TARGET_RUNTIME=crewai` (resolved from `aamad.config.yml`); the host itself runs `AGENTS_MODE=stand_in` with CrewAI not installed ·
  branch `devops-eng/standin-deploy` in its own worktree, from `origin/main` `03388e8`. `.env` not created in the worktree, no `.env` value read or printed; `data/app.db` and `data/spike.db` not opened; no model call, no key, no paid call; no live
  resource created and nothing deployed; no `--no-verify`. Ran: full suite (1173 passed, 4 skipped), `ruff`, the visual check (5 passed), a clean-copy rehearsal of the host build and start commands, `scripts/smoke_host.sh` (15 of 15), guard negative tests, `pip-audit` on both lock files.
- Handoffs to open (operator): `@qa.eng` (`host-build` job, SEC-010, the visual-folder ignore rule), `@system.arch` (SAD section 5 wording).
- 2026-12-06 · persona `devops-eng` · action `document-deploy` (operator request) · `AAMAD_TARGET_RUNTIME=crewai` · merged `origin/main` (with #306, `9f672cf`) into the branch (merge, no rebase, no force-push); resolved the `backend/main.py` conflict keeping both `https_only=settings.session_cookie_secure` and the security headers; added `SESSION_COOKIE_SECURE=true` to `render.yaml` and checklist row 17; closed Open Question 3. **Doc sync (operator approved all):** `setup.md` (CI install sentence), `README.md` (CI line, dependencies line, `3.deliver/` line). Spec drift left for `@system.arch`: SAD section 5 "Hosting: local only". No `--no-verify`.
- 2026-12-06 · persona `devops-eng` · action `document-deploy` (operator request) · `AAMAD_TARGET_RUNTIME=crewai` · recorded the live deploy: the operator's deploy log (guard `RESULT: OK`, names only) and a smoke run of the live URL, 16 of 16. Rows 1 to 3, 5, 7 to 9, 15, 17 now met live. No code or config changed; no model call; no key; `.env` not read; no `--no-verify`. Doc sync: no updates.
- 2026-12-06 · persona `devops-eng` · action `document-deploy` (operator request) · `AAMAD_TARGET_RUNTIME=crewai` · recorded the operator's confirmations: smoke 16 of 16 reproduced from a second machine, a G1 to G3 click-through on the live site (fonts and layout fine), no card or payment asked by Render (row 14 met), and SEC-003 done (`chmod 600` on the only `.env`; only the file's mode was read, never a value). Open Questions 4 and 8 and the Outcome Document updated. Also this PR: README live-demo block and settings row, `.gitignore` rule for `tests/visual/.tmp-eval-g*/`. Docs and ignore rule only; no code, config or key touched; no `--no-verify`. Doc sync: README edited at the operator's request; nothing else stale.
- 2026-12-11 · persona `devops-eng` · H-120 (from `@security.eng`) · `AAMAD_TARGET_RUNTIME=crewai` · branch `devops-eng/h120-sec003-sec008` in its own worktree, from `origin/main` `e21aa87`. SEC-003: `scripts/new-session.sh` now runs `chmod 600` on each `.env` copy (the existing worktree copy checked: already `rw-------`; only the mode was read, never a value). SEC-008: `actions/checkout` pinned to `11d5960…` (= `v4` = `v4.4.0`) and `actions/setup-python` to `a26af69…` (= `v5` = `v5.6.0`) in both jobs, so CI runs the same code as before. Checked with `bash -n` and a YAML parse; CI on the pull request is the real test. No app code touched; no model call; no key; no `--no-verify`. Newer major versions exist (checkout v7, setup-python v7): not adopted, out of scope. Doc sync (operator approved): `setup.md` `.env` row (mode 600); learning note in theme 4.
- 2026-12-11 · persona `devops-eng` · H-129 (from `@backend.eng`) · `AAMAD_TARGET_RUNTIME=crewai` · branch `devops-eng/h129-auto-install` in its own worktree, from `origin/main` `775eb86`. `scripts/new-session.sh` now runs `make -C <worktree> install` after the links are made, and stops (exit 1) with a "STOPPED: make install failed" message and the manual command if it fails; the worktree still gets its own `.venv`, never a shared one. `setup.md` "Start a session" updated to match (asked for in H-129). Tested on two throwaway worktrees, both then removed with their branches: (1) normal run: exit 0, `.venv` is a real folder, `backend` imports from that worktree, `core.hooksPath` is `scripts/git-hooks`; (2) `uv` hidden from `PATH`: exit 1 with the STOPPED message. Doc sync: nothing else stale (README's `make install` is the first-time main-folder setup). No app code touched; no model call; no `.env` value read; no `--no-verify`.
- 2026-12-11 · persona `devops-eng` · action `document-deploy` (operator request) · `AAMAD_TARGET_RUNTIME=crewai` · branch `devops-eng/deploy-sec-status` in its own worktree, from `origin/main` `08fdc4a`. Brought section 1 in line with `security.md`: SEC-010 (#326) and SEC-012 (#334) now listed as closed, SEC-006 the only one open. CR-006 row now names `tests/tier1/test_verifier_changes_no_row.py` instead of "named test not found", as `security.md`'s Audit asked. The 2026-12-06 handoff line above is left as the record of that day. This file only; no code, config or test touched; no model call; no `.env` read; no `--no-verify`. Doc sync: not run (docs-only change).
