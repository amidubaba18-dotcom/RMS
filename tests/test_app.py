"""Application shell and security-header tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint(settings):
    application = create_app(settings)
    with TestClient(application) as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["version"] == settings.app_version


def test_home_page_offers_sign_in(settings):
    application = create_app(settings)
    with TestClient(application) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Records management system" in response.text
    assert 'href="/login"' in response.text


def test_security_headers_are_present(settings):
    application = create_app(settings)
    with TestClient(application) as client:
        response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["Referrer-Policy"] == "same-origin"


def test_untrusted_host_is_rejected(settings):
    application = create_app(settings)
    with TestClient(application) as client:
        response = client.get("/healthz", headers={"host": "evil.example"})
    assert response.status_code == 400


def test_api_documentation_is_disabled_outside_debug(settings):
    application = create_app(settings)
    with TestClient(application) as client:
        response = client.get("/openapi.json", follow_redirects=False)
    # Private paths redirect anonymous users to sign-in before routing.
    assert response.status_code in (303, 404)
    assert "openapi" not in response.text.lower()
