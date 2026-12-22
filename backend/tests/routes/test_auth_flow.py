"""Integration tests for the auth routes over a stubbed OIDC provider.

``create_auth_router`` is importable and testable without env bootstrap:
these tests build the real router over a stub provider client, behind real
SessionMiddleware, and exercise /login, /authorize, /logout as a browser would.
Next-URL validation rules are tested in ``test_sessions.py``.
"""

import pytest
from fastapi import FastAPI
from sqlalchemy import select
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse
from starlette.testclient import TestClient

from src.config import get_settings
from src.database import get_db
from src.models import User
from src.routes.auth import create_auth_router


class _StubKeycloak:
    """Minimal OIDC provider double: records calls, returns canned claims."""

    def __init__(self, claims):
        self.claims = claims
        self.keycloak = self
        self.redirect_uri = None
        self.nonce = None
        self.calls: list[str] = []

    async def authorize_redirect(self, request, redirect_uri, nonce=None, **kwargs):
        self.calls.append("authorize_redirect")
        self.redirect_uri = str(redirect_uri)
        self.nonce = nonce
        return RedirectResponse(url="/oidc-fake-callback")

    async def authorize_access_token(self, request):
        self.calls.append("authorize_access_token")
        return {"id_token": "canned"}

    async def parse_id_token(self, oidc_token, nonce):
        self.calls.append("parse_id_token")
        assert nonce == self.nonce
        return self.claims


@pytest.fixture
def auth_app(db, stub_claims):
    def _make(provider):
        route_app = FastAPI()
        route_app.add_middleware(
            SessionMiddleware, secret_key="test-secret", max_age=3600
        )
        route_app.include_router(
            create_auth_router(provider, get_settings()), prefix="/api"
        )

        def _override_get_db():
            yield db

        route_app.dependency_overrides[get_db] = _override_get_db
        return TestClient(route_app)

    return _make


@pytest.fixture
def stub_claims():
    return {
        "sub": "sub-oidc-test",
        "name": "Oidc Test",
        "email": "oidc@test.local",
        "email_verified": True,
        "groups": [],
    }


@pytest.fixture
def logged_in_client(auth_app, stub_claims):
    """A client that went through login + authorize with the stub provider."""
    provider = _StubKeycloak(stub_claims)
    client = auth_app(provider)
    client.get("/api/auth/login", follow_redirects=False)
    authorize = client.get("/api/auth/authorize", follow_redirects=False)
    return client, provider, authorize


def test_login_redirects_to_provider_and_records_nonce(stub_claims):
    provider = _StubKeycloak(stub_claims)
    auth_app = FastAPI()
    auth_app.add_middleware(SessionMiddleware, secret_key="test-secret", max_age=3600)
    auth_app.include_router(create_auth_router(provider, get_settings()), prefix="/api")
    client = TestClient(auth_app)

    response = client.get("/api/auth/login", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/oidc-fake-callback"
    assert provider.redirect_uri is not None
    assert provider.redirect_uri.endswith("/api/auth/authorize")
    assert provider.nonce


def test_authorize_without_login_returns_401(auth_app, stub_claims):
    client = auth_app(_StubKeycloak(stub_claims))

    response = client.get("/api/auth/authorize", follow_redirects=False)

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing nonce"


def test_authorize_happy_path(logged_in_client, db):
    client, provider, response = logged_in_client

    assert response.status_code == 307
    assert response.headers["location"] == "/"
    assert "has_session=1" in response.headers["set-cookie"]
    assert provider.calls == [
        "authorize_redirect",
        "authorize_access_token",
        "parse_id_token",
    ]
    user = db.scalar(select(User).where(User.sub == "sub-oidc-test"))
    assert user is not None
    assert user.name == "Oidc Test"


def test_logout_clears_indicator_session(logged_in_client):
    client, _provider, _response = logged_in_client

    logout = client.get("/api/auth/logout")

    assert logout.json() == {"status": "logged out"}
    assert 'has_session=""' in logout.headers["set-cookie"]
