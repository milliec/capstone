"""Basic security response headers for every page (SEC-011, operator decision 2026-12-06).

Display and hosting only: no decision, gate or data is touched. Added for the hosted, stand-in-only
copy; they are harmless on localhost.

The Content-Security-Policy is as strict as the pages allow today (checked on the templates):
- No script anywhere: no template has a <script> tag or an event handler, so `script-src 'none'`.
  That is the part that stops an injected script from running.
- Styles: the pages use inline style="..." attributes (for example the sign-in cards), so styles
  must allow 'unsafe-inline'. Plus Google Fonts, which base.html loads.
- Nothing may frame these pages, and forms may only post back to this site.
"""

from starlette.datastructures import MutableHeaders

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'none'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com; "
    "img-src 'self' data:; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)

SECURITY_HEADERS = {
    "Content-Security-Policy": CONTENT_SECURITY_POLICY,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    # Browsers ignore this over plain http (localhost); on the https host it keeps them on https.
    "Strict-Transport-Security": "max-age=15552000",
}


class SecurityHeadersMiddleware:
    """Adds SECURITY_HEADERS to every http response. A plain ASGI middleware, so it never
    touches the request body or the session."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in SECURITY_HEADERS.items():
                    headers[name] = value
            await send(message)

        await self.app(scope, receive, send_with_headers)
