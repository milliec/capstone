"""Builds the app: settings, database, session cookie, routes and the error pages.

Run it with `make run` (or: .venv/bin/python -m uvicorn backend.main:create_app --factory).
`--factory` tells uvicorn to call create_app() itself, so merely importing this file (as the tests
do) creates no app and no database file.
"""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from backend.db.connection import connect, init_db, upgrade_failure_reasons
from backend.services.auth import Forbidden, identity_from_session
from backend.services.refusals import NotFound, Refused
from backend.services.runs import fail_interrupted_runs
from backend.settings import Settings, load_settings
from backend.web.deps import NotSignedIn, render
from backend.web.refusal_pages import render_refused
from backend.web.routes import calendar, gates, runs, sign_in
from backend.web.security_headers import SecurityHeadersMiddleware


def create_app(settings: Settings | None = None) -> FastAPI:
    """Make one app. Tests pass their own settings (temporary database, pause 0)."""
    settings = settings or load_settings()
    init_db(settings.database_path)
    # Start-up rule (SAD rule 7): a review that was mid-stage when the app stopped cannot finish.
    conn = connect(settings.database_path)
    try:
        # An older database learns the two new failure reasons (DL-58). Here and not in init_db, so the
        # spike runner's data/spike.db is never changed. Idempotent: a second start does nothing.
        upgrade_failure_reasons(conn)
        fail_interrupted_runs(conn)
    finally:
        conn.close()

    app = FastAPI(title="Compliance calendar (demo)", docs_url=None, redoc_url=None,
                  openapi_url=None)
    app.state.settings = settings

    # The signed session cookie that holds the mock identity (SAD §4). Signed means the browser
    # cannot change it without the server noticing; it is not encrypted, and holds no secret.
    # https_only adds the Secure flag: the browser then sends the cookie only over https. It is off by
    # default (localhost is plain http) and switched on by SESSION_COOKIE_SECURE=true on a host.
    app.add_middleware(SessionMiddleware, secret_key=settings.session_secret,
                       session_cookie="session", same_site="lax",
                       https_only=settings.session_cookie_secure)
    # Basic security headers on every response (SEC-011).
    app.add_middleware(SecurityHeadersMiddleware)

    for module in (sign_in, runs, gates, calendar):
        app.include_router(module.router)

    @app.get("/openapi.json", include_in_schema=False)
    def openapi_json(request: Request):
        # SEC-011: the list of every route is not for signed-out visitors. They get the same answer
        # as for any page that does not exist (a redirect to sign-in, see http_error below).
        if identity_from_session(request.session) is None:
            raise StarletteHTTPException(status_code=404)
        return JSONResponse(app.openapi())

    # Display only (frontend.md W-3): serve the one stylesheet at /static/site.css (SAD §3).
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "web" / "static"),
              name="static")

    @app.exception_handler(NotSignedIn)
    def not_signed_in(request: Request, exc: NotSignedIn):
        return RedirectResponse("/sign-in", status_code=303)

    @app.exception_handler(Forbidden)
    def forbidden(request: Request, exc: Forbidden):
        # The refusal was already written to the audit log by auth.require_role.
        return render(request, None, "pages/no_access.html", exc.identity, status_code=403,
                      refusal=exc.refusal)

    @app.exception_handler(Refused)
    def refused(request: Request, exc: Refused):
        # A service refused the request and already audited it (ux.md §5): show the same page
        # again, with the refusal and the text the person typed.
        return render_refused(request, exc.refusal)

    @app.exception_handler(NotFound)
    def not_found(request: Request, exc: NotFound):
        identity = identity_from_session(request.session)
        return render(request, None, "pages/not_found.html", identity, status_code=404)

    @app.exception_handler(StarletteHTTPException)
    def http_error(request: Request, exc: StarletteHTTPException):
        identity = identity_from_session(request.session)
        if exc.status_code == 404:
            if identity is None:
                return RedirectResponse("/sign-in", status_code=303)
            return render(request, None, "pages/not_found.html", identity, status_code=404)
        # Any other HTTP error (405, ...): a plain line, nothing changed.
        return render(request, None, "pages/not_found.html", identity,
                      status_code=exc.status_code)

    @app.exception_handler(Exception)
    def server_error(request: Request, exc: Exception):
        # Display only (frontend.md W-4): an unexpected error shows the plain ux.md §1.7 page,
        # with the sentence for the signed-in role, and never the error's details. Nothing is
        # decided here. (The test client still raises the error, so tests see real failures.)
        identity = identity_from_session(request.session)
        return render(request, None, "pages/server_error.html", identity, status_code=500)

    return app
