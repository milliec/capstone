"""The hosted, stand-in-only deploy (devops-eng, 2026-12-06): headers, /openapi.json, the start-up
guard, and the deploy files. No model is called; no .env is read.

Four groups:
  1. Security headers on every response (SEC-011).
  2. /openapi.json is for signed-in visitors only (SEC-011).
  3. scripts/check_host_env.py refuses a model key, real mode or a weak session secret.
  4. render.yaml, requirements-host.lock and requirements.lock say what the deploy checklist says.
"""

import importlib.util
import re
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
GOOD_SECRET = "x" * 44

_spec = importlib.util.spec_from_file_location("check_host_env", ROOT / "scripts" / "check_host_env.py")
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


# ---- 1. security headers -------------------------------------------------------------------

EXPECTED_HEADERS = ("content-security-policy", "x-content-type-options", "x-frame-options",
                    "referrer-policy", "permissions-policy", "strict-transport-security")


@pytest.mark.parametrize("path", ["/sign-in", "/health", "/static/site.css", "/no-such-page"])
def test_every_response_carries_the_security_headers(client, path):
    response = client.get(path, follow_redirects=False)
    for header in EXPECTED_HEADERS:
        assert header in response.headers, f"{header} missing on {path}"


def test_a_redirect_and_a_post_also_carry_them(client):
    redirect = client.post("/sign-in", data={"identity_id": "gp-1"}, follow_redirects=False)
    assert redirect.status_code == 303
    assert "content-security-policy" in redirect.headers


def test_the_policy_allows_no_script_and_no_framing(client):
    policy = client.get("/sign-in").headers["content-security-policy"]
    assert "script-src 'none'" in policy
    assert "frame-ancestors 'none'" in policy
    assert "unsafe-eval" not in policy
    # 'unsafe-inline' is allowed for STYLES only (the pages use style="..."), never for scripts.
    assert "script-src 'none'" in policy and "script-src 'unsafe-inline'" not in policy
    assert client.get("/sign-in").headers["x-frame-options"] == "DENY"


def test_no_template_needs_a_script():
    """The policy forbids scripts, so this fails if a template ever adds one."""
    pattern = re.compile(r"<script|\son[a-z]+=|javascript:", re.IGNORECASE)
    for path in (ROOT / "backend" / "web" / "templates").rglob("*.html"):
        assert not pattern.search(path.read_text()), f"{path.name} has a script or event handler"


# ---- 2. /openapi.json ----------------------------------------------------------------------

def test_openapi_is_hidden_from_a_signed_out_visitor(client):
    response = client.get("/openapi.json", follow_redirects=False)
    assert response.status_code == 303 and response.headers["location"] == "/sign-in"
    assert "paths" not in response.text


def test_openapi_is_served_to_a_signed_in_visitor(specialist_client):
    response = specialist_client.get("/openapi.json")
    assert response.status_code == 200 and "/health" in response.json()["paths"]


def test_docs_pages_stay_off(client):
    for path in ("/docs", "/redoc"):
        assert client.get(path, follow_redirects=False).status_code == 303


# ---- 3. the start-up guard -----------------------------------------------------------------

def clean_env(**extra):
    return {"PATH": "/usr/bin", "SESSION_SECRET": GOOD_SECRET, "AGENTS_MODE": "stand_in", **extra}


def run_guard(env, tmp_path):
    return guard.check(env, root=tmp_path)  # tmp_path has no .env


def test_a_clean_host_passes_and_proves_stand_in(tmp_path):
    problems, report = run_guard(clean_env(), tmp_path)
    assert problems == []
    text = "\n".join(report)
    assert "OPENAI_API_KEY: absent" in text and "AGENTS_MODE=real: absent" in text
    assert "app mode on start: stand_in" in text and "model key loaded by the app: no" in text


@pytest.mark.parametrize("name", ["OPENAI_API_KEY", "OPENAI_BASE_URL", "ANTHROPIC_API_KEY",
                                  "SOME_OTHER_API_KEY", "LLM_MODEL_JUDGE", "SPEND_ACTIVITY"])
def test_a_model_key_or_real_setting_is_refused_even_when_empty(tmp_path, name):
    problems, _ = run_guard(clean_env(**{name: ""}), tmp_path)
    assert any(name in problem for problem in problems)


@pytest.mark.parametrize("mode", ["real", "", "Stand_In", "anything"])
def test_agents_mode_must_be_exactly_stand_in(tmp_path, mode):
    problems, _ = run_guard(clean_env(AGENTS_MODE=mode), tmp_path)
    assert any("AGENTS_MODE" in problem for problem in problems)


def test_agents_mode_may_be_absent(tmp_path):
    env = clean_env()
    del env["AGENTS_MODE"]
    assert run_guard(env, tmp_path)[0] == []


@pytest.mark.parametrize("secret", ["", "REPLACE-ME-with-a-local-random-value",
                                    "local-dev-only-not-a-secret", "short"])
def test_a_missing_placeholder_or_short_secret_is_refused(tmp_path, secret):
    problems, _ = run_guard(clean_env(SESSION_SECRET=secret), tmp_path)
    assert any("SESSION_SECRET" in problem for problem in problems)


def test_an_env_file_in_the_folder_is_refused(tmp_path):
    (tmp_path / ".env").write_text("")
    problems, _ = run_guard(clean_env(), tmp_path)
    assert any(".env" in problem for problem in problems)


def test_no_value_is_ever_printed(tmp_path):
    secret_value = "VALUE-THAT-MUST-NOT-APPEAR-" + "z" * 20
    key_value = "sk-VALUE-THAT-MUST-NOT-APPEAR"
    problems, report = run_guard(clean_env(SESSION_SECRET=secret_value,
                                           OPENAI_API_KEY=key_value, AGENTS_MODE="real"), tmp_path)
    everything = "\n".join(report + problems)
    assert secret_value not in everything and key_value not in everything
    assert "OPENAI_API_KEY" in everything  # the NAME is shown


# ---- 4. the deploy files -------------------------------------------------------------------

def _pins(lines):
    """{package: version} from lines like 'fastapi==0.163.1  # note'."""
    pins = {}
    for line in lines:
        match = re.match(r"^([A-Za-z0-9_.-]+)==([^\s;\\]+)", line)
        if match:
            pins[match.group(1).lower().replace("_", "-")] = match.group(2)
    return pins


def test_render_blueprint_has_no_key_and_is_stand_in():
    blueprint = yaml.safe_load((ROOT / "render.yaml").read_text())
    (service,) = blueprint["services"]
    assert service["plan"] == "free" and service["autoDeployTrigger"] == "checksPass"
    variables = {item["key"]: item for item in service["envVars"]}
    assert variables["AGENTS_MODE"]["value"] == "stand_in"
    assert variables["SESSION_SECRET"]["generateValue"] is True and "value" not in variables["SESSION_SECRET"]
    assert variables["PYTHON_VERSION"]["value"].startswith("3.12.")
    assert variables["SESSION_COOKIE_SECURE"]["value"] == "true"  # Secure cookie on the https host (#306)
    for name in variables:
        assert name != "OPENAI_API_KEY" and not name.endswith("_API_KEY")
        assert not name.startswith(("OPENAI_", "LLM_MODEL_")) and name != "SPEND_ACTIVITY"
    assert service["startCommand"].startswith("python scripts/check_host_env.py && ")
    assert "--require-hashes" in service["buildCommand"] and "requirements-host.lock" in service["buildCommand"]


def test_render_blueprint_contains_nothing_secret_shaped():
    text = (ROOT / "render.yaml").read_text()
    assert not re.search(r"sk-[A-Za-z0-9]{8,}", text)


def test_host_input_matches_pyproject_without_crewai():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["dependencies"]
    wanted = {k: v for k, v in _pins(project).items() if k != "crewai"}
    assert _pins((ROOT / "requirements-host.in").read_text().splitlines()) == wanted


def test_host_lock_has_no_crewai_and_every_package_has_hashes():
    text = (ROOT / "requirements-host.lock").read_text()
    pins = _pins(text.splitlines())
    for heavy in ("crewai", "chromadb", "onnxruntime", "lancedb", "kubernetes", "grpcio", "openai"):
        assert heavy not in pins
    blocks = re.split(r"\n(?=[A-Za-z0-9_.-]+==)", text)[1:]
    assert len(blocks) == len(pins) and all("--hash=sha256:" in block for block in blocks)


def test_host_lock_uses_the_same_versions_as_the_full_lock():
    full = _pins((ROOT / "requirements.lock").read_text().splitlines())
    host = _pins((ROOT / "requirements-host.lock").read_text().splitlines())
    assert {name: version for name, version in host.items()} == {name: full[name] for name in host}


def test_full_lock_pins_everything_with_hashes_and_filelock_is_fixed():
    text = (ROOT / "requirements.lock").read_text()
    pins = _pins(text.splitlines())
    assert len(pins) > 100 and "crewai" in pins  # the whole tree, not just the 11 direct packages
    blocks = re.split(r"\n(?=[A-Za-z0-9_.-]+==)", text)[1:]
    assert len(blocks) == len(pins) and all("--hash=sha256:" in block for block in blocks)
    major, minor = (int(part) for part in pins["filelock"].split(".")[:2])
    assert (major, minor) >= (4, 3), "SEC-013: filelock 4.3.0 or newer"


def test_evaluation_export_folder_is_git_ignored():
    lines = (ROOT / ".gitignore").read_text().splitlines()
    assert "project-context/2.build/logs/" in lines  # SEC-002
