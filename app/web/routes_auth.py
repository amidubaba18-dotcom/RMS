"""Authentication and password-management web routes."""

from __future__ import annotations

from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.web.templating import TEMPLATES

from app.config import Settings
from app.db import get_db
from app.security.csrf import new_csrf_token, verify_csrf_token
from app.services import auth
from app.web.deps import get_current_session, require_csrf

router = APIRouter()
LOGIN_CSRF_COOKIE = "rms_login_csrf"


def _base_context(request: Request) -> dict:
    settings: Settings = request.app.state.settings
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


def _safe_next(value: str | None) -> str:
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return "/"


@router.get("/login")
def login_page(request: Request, next: str = "/dashboard") -> Response:
    settings: Settings = request.app.state.settings
    token = new_csrf_token()
    context = _base_context(request)
    context.update({"csrf_token": token, "next": _safe_next(next), "error": None})
    response = TEMPLATES.TemplateResponse(request, "login.html", context)
    response.set_cookie(
        LOGIN_CSRF_COOKIE,
        token,
        httponly=False,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=600,
    )
    return response


@router.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(...),
    next: str = Form("/dashboard"),
    db: Session = Depends(get_db),
):
    settings: Settings = request.app.state.settings
    expected = request.cookies.get(LOGIN_CSRF_COOKIE)
    if not verify_csrf_token(expected, csrf_token):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")

    result = auth.login(
        db,
        username,
        password,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        settings=settings,
    )
    if not result.succeeded:
        # Persist the failed-attempt counter, login attempt and audit row.
        db.commit()
        context = _base_context(request)
        context.update(
            {
                "csrf_token": csrf_token,
                "next": _safe_next(next),
                "error": "Sign-in failed. Check your username and password.",
            }
        )
        response = TEMPLATES.TemplateResponse(request, "login.html", context)
        response.set_cookie(
            LOGIN_CSRF_COOKIE,
            csrf_token,
            httponly=False,
            samesite="lax",
            secure=settings.cookie_secure,
            max_age=600,
        )
        return response

    db.commit()
    target = (
        "/change-password"
        if result.user and result.user.must_change_password
        else _safe_next(next)
    )
    response = RedirectResponse(target, status_code=303)
    response.set_cookie(
        settings.session_cookie_name,
        result.raw_token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.session_absolute_hours * 3600,
    )
    response.delete_cookie(LOGIN_CSRF_COOKIE)
    return response


@router.post("/logout")
def logout_submit(
    request: Request,
    db: Session = Depends(get_db),
    user_session=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    settings: Settings = request.app.state.settings
    auth.logout(
        db,
        user_session,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.commit()
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie(settings.session_cookie_name)
    return response


@router.get("/change-password")
def change_password_page(request: Request, user_session=Depends(get_current_session)):
    context = _base_context(request)
    context.update(
        {"csrf_token": user_session.csrf_token, "errors": [], "notice": None}
    )
    return TEMPLATES.TemplateResponse(request, "change_password.html", context)


@router.post("/change-password")
def change_password_submit(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    errors: list[str] = []
    if new_password != confirm_password:
        errors.append("New passwords do not match.")
    errors.extend(
        auth.change_password(
            db,
            user.user,
            current_password,
            new_password,
            current_session_id=user.id,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    )
    if errors:
        db.rollback()
        context = _base_context(request)
        context.update(
            {"csrf_token": user.csrf_token, "errors": errors, "notice": None}
        )
        return TEMPLATES.TemplateResponse(request, "change_password.html", context)

    db.commit()
    return RedirectResponse("/?password_changed=1", status_code=303)


@router.get("/reset/{token}")
def reset_page(request: Request, token: str):
    context = _base_context(request)
    context.update({"token": token, "errors": [], "csrf_token": None})
    return TEMPLATES.TemplateResponse(request, "reset_password.html", context)


@router.post("/reset/{token}")
def reset_submit(
    request: Request,
    token: str,
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    errors: list[str] = []
    if new_password != confirm_password:
        errors.append("Passwords do not match.")
    if not errors:
        user, errors = auth.consume_password_reset_token(
            db,
            token,
            new_password,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
    if errors:
        db.rollback()
        context = _base_context(request)
        context.update({"token": token, "errors": errors})
        return TEMPLATES.TemplateResponse(request, "reset_password.html", context)

    db.commit()
    return RedirectResponse("/login?reset=1", status_code=303)
