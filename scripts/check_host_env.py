"""Start-up check for the hosted, stand-in-only copy. Run it BEFORE the web server starts.

Why it exists: DL-66 says a stand-in-only deploy with mock data and NO model key may run with the
CSRF token (CR-031) not built. But no application code stops someone adding a model key to a host
(DEPLOY_MODE is parked). So the host's start command runs this first, and if the check fails the
server never starts. It is a deploy-layer guard, not a new application feature.

What it does:
  1. Prints the NAMES of the host's environment variables (never a value).
  2. Refuses if any model-key-shaped variable exists (OPENAI_API_KEY, anything ending _API_KEY,
     OPENAI_*, LLM_MODEL_*, SPEND_ACTIVITY), even with an empty value.
  3. Refuses if AGENTS_MODE is anything but "stand_in" (absent is fine; "real" never is).
  4. Refuses if a .env file exists in the repository folder (the app would read it).
  5. Refuses if SESSION_SECRET is missing, short, or still a placeholder.
  6. Loads the app's own settings and proves they come out as stand_in with no key.

Exit code 0 = safe to start. Exit code 1 = do not start. Values are never printed.
"""

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_NAMES = ("OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_API_BASE", "SPEND_ACTIVITY")
FORBIDDEN_PREFIXES = ("OPENAI_", "LLM_MODEL_")
FORBIDDEN_SUFFIXES = ("_API_KEY",)
MIN_SECRET_LENGTH = 32
FALLBACK_SECRET = "local-dev-only-not-a-secret"  # the public constant in backend/settings.py


def check(env: dict[str, str], root: Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (problems, report lines). Neither ever contains a variable's value."""
    problems: list[str] = []
    report = ["environment variable NAMES on this host (values are never printed):",
              "  " + (", ".join(sorted(env)) or "(none)")]

    # 2. Anything shaped like a model key or a real-mode setting.
    forbidden = sorted(name for name in env
                       if name in FORBIDDEN_NAMES
                       or name.startswith(FORBIDDEN_PREFIXES)
                       or name.endswith(FORBIDDEN_SUFFIXES))
    for name in ("OPENAI_API_KEY", "AGENTS_MODE=real"):
        if name == "AGENTS_MODE=real":
            present = env.get("AGENTS_MODE", "").strip() == "real"
        else:
            present = name in env
        report.append(f"  {name}: {'PRESENT' if present else 'absent'}")
    for name in forbidden:
        problems.append(f"{name} must not exist on this host (no model key, no real-mode setting)")

    # 3. AGENTS_MODE: absent or exactly stand_in.
    mode = env.get("AGENTS_MODE")
    if mode is not None and mode != "stand_in":
        problems.append("AGENTS_MODE must be absent or exactly 'stand_in'")

    # 4. A .env file would be read by the app and could carry anything.
    if (root / ".env").exists():
        problems.append(".env exists in the repository folder; the host must use only its own variables")

    # 5. The session secret: a real random value, set by the host.
    secret = env.get("SESSION_SECRET", "").strip()
    if not secret:
        problems.append("SESSION_SECRET is not set")
    elif secret.startswith("REPLACE-ME") or secret == FALLBACK_SECRET:
        problems.append("SESSION_SECRET is still a placeholder")
    elif len(secret) < MIN_SECRET_LENGTH:
        problems.append(f"SESSION_SECRET is shorter than {MIN_SECRET_LENGTH} characters")
    else:
        report.append(f"  SESSION_SECRET: set ({len(secret)} characters, value not shown)")

    # 6. The app's own settings, exactly as the server will read them.
    sys.path.insert(0, str(ROOT))  # the app's code always comes from this repository
    try:
        from backend.settings import SettingsError, load_settings
        try:
            settings = load_settings(dict(env))
        except SettingsError as error:
            problems.append(f"the app refuses these settings: {error}")
        else:
            if settings.agents_mode != "stand_in":
                problems.append(f"the app would start in {settings.agents_mode}, not stand_in")
            if settings.openai_api_key:
                problems.append("the app would load a model key")
            report.append(f"  app mode on start: {settings.agents_mode}")
            report.append(f"  model key loaded by the app: {'YES' if settings.openai_api_key else 'no'}")
    finally:
        sys.path.remove(str(ROOT))

    # Informational: with the host's lock file the agent library is not installed at all, so real
    # mode could not run even if a key were added. (Dev machines and CI do have it; not a failure.)
    report.append("  crewai installed here: "
                  + ("yes" if importlib.util.find_spec("crewai") else "no (real mode cannot run)"))
    return problems, report


def main() -> int:
    problems, report = check(dict(os.environ))
    print("HOST CHECK (stand-in only)")
    print("\n".join(report))
    if problems:
        print("RESULT: REFUSED. The server will not start:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: OK. Stand-in is the only mode; no model key is present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
