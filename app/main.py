"""Application factory and Phase 2 web shell.

Phase 2 adds authentication, sessions, CSRF, administration and audit. Records,
tracking and archive workflows arrive in later phases.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import Settings, get_settings
from app.db import build_engine, build_session_factory
from app.web.middleware import AuthenticationMiddleware
from app.web.routes_admin import router as admin_router
from app.web.routes_auth import router as auth_router
from app.web.routes.filing import router as filing_router
from app.web.routes_main import router as main_router
from app.web.templating import WEB_ROOT

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; "
        "script-src 'self'; frame-ancestors 'none'; base-uri 'self'; "
        "form-action 'self'"
    ),
}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        engine = build_engine(settings.database_url)
        application.state.engine = engine
        application.state.session_factory = build_session_factory(engine)
        try:
            yield
        finally:
            engine.dispose()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        docs_url="/docs" if settings.debug else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.debug else None,
    )
    application.state.settings = settings

    application.add_middleware(
        TrustedHostMiddleware, allowed_hosts=settings.allowed_host_list
    )
    application.add_middleware(AuthenticationMiddleware, settings=settings)

    application.mount(
        "/static", StaticFiles(directory=str(WEB_ROOT / "static")), name="static"
    )

    @application.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if settings.cookie_secure:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response

    @application.get("/healthz", tags=["system"])
    def healthz() -> dict[str, str]:
        return {
            "status": "ok",
            "application": settings.app_name,
            "version": settings.app_version,
        }

    application.include_router(main_router)
    application.include_router(auth_router)
    application.include_router(admin_router)
    application.include_router(filing_router)

    return application


app = create_app()
