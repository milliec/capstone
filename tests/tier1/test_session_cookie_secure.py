"""The session cookie's Secure flag (SEC-004 follow-up from the hosted deploy, #305).

Secure means a browser sends the cookie only over https. On localhost (plain http) it must stay off,
or sign-in would silently stop working; on a host served over https it must be on. The setting is
SESSION_COOKIE_SECURE (default false). No model is called.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.settings import SettingsError, load_settings


def settings_with(tmp_path, **extra):
    return load_settings({"AGENTS_MODE": "stand_in", "STAND_IN_UNIT_PAUSE_S": "0",
                          "SESSION_SECRET": "test-only", "DATABASE_PATH": str(tmp_path / "t.db"),
                          **extra})


def sign_in_cookie_header(settings):
    """The raw Set-Cookie line the browser would receive when signing in."""
    client = TestClient(create_app(settings))
    response = client.post("/sign-in", data={"identity_id": "specialist-1"}, follow_redirects=False)
    return response.headers["set-cookie"].lower()


# ---- the setting ---------------------------------------------------------------------------

def test_default_is_off(tmp_path):
    assert settings_with(tmp_path).session_cookie_secure is False


@pytest.mark.parametrize("raw, expected", [("true", True), ("TRUE", True), (" True ", True),
                                           ("false", False), ("False", False), ("", False)])
def test_true_false_and_empty_are_read(tmp_path, raw, expected):
    assert settings_with(tmp_path, SESSION_COOKIE_SECURE=raw).session_cookie_secure is expected


@pytest.mark.parametrize("raw", ["yes", "1", "on", "secure"])
def test_anything_else_is_refused_at_start_up(tmp_path, raw):
    with pytest.raises(SettingsError, match="SESSION_COOKIE_SECURE"):
        settings_with(tmp_path, SESSION_COOKIE_SECURE=raw)


# ---- what the browser gets -----------------------------------------------------------------

def test_the_host_setting_puts_secure_on_the_cookie(tmp_path):
    header = sign_in_cookie_header(settings_with(tmp_path, SESSION_COOKIE_SECURE="true"))
    assert "secure" in header.split("; ")


def test_localhost_default_has_no_secure_flag(tmp_path):
    header = sign_in_cookie_header(settings_with(tmp_path))
    assert "secure" not in header.split("; ")


@pytest.mark.parametrize("secure", ["true", "false"])
def test_the_other_flags_stay_either_way(tmp_path, secure):
    header = sign_in_cookie_header(settings_with(tmp_path, SESSION_COOKIE_SECURE=secure))
    assert "httponly" in header and "samesite=lax" in header


def test_local_sign_in_still_works_over_plain_http(specialist_client):
    """The default fixtures use plain http and the default setting: the cookie must come back."""
    assert specialist_client.get("/specialist/runs", follow_redirects=False).status_code == 200
