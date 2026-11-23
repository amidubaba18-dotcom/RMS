"""Authentication middleware for server-rendered web routes."""

from __future__ import annotations

from urllib.parse import quote

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from app.config import Settings
from app.security.sessions import resolve_session

PUBLIC_PATHS = {"/", "/healthz", "/login", "/favicon.ico"}
ALWAYS_ALLOWED = {"/logout", "/change-password"}


class AuthenticationMiddleware(BaseHTTPMiddleware):
    """Resolve the session cookie and protect private routes.

    The resolved session is kept open for the whole request and shared with
    route dependencies through ``request.state.db``. This avoids detached ORM
    instances when routes access relationships such as ``session.user.role``.
    """

    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self.settings = settings

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if path.startswith("/static/"):
            return await call_next(request)

        factory = request.app.state.session_factory
        db = factory()
        try:
            raw_token = request.cookies.get(self.settings.session_cookie_name)
            user_session = resolve_session(db, raw_token, self.settings, touch=True)
            request.state.user = user_session.user if user_session else None
            request.state.user_session = user_session
            request.state.db = db

            if user_session is None and path not in PUBLIC_PATHS:
                db.commit()
                target = path + (f"?{request.url.query}" if request.url.query else "")
                return RedirectResponse(
                    f"/login?next={quote(target, safe='')}", status_code=303
                )

            if (
                user_session is not None
                and user_session.user.must_change_password
                and path not in ALWAYS_ALLOWED
                and path != "/login"
            ):
                db.commit()
                return RedirectResponse("/change-password", status_code=303)

            db.commit()
            return await call_next(request)
        finally:
            db.close()
