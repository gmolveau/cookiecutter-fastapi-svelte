"""Tests for the API keys route seam: exception-to-status mapping and
happy paths, against the real service with the session dependency overridden.
"""

from src.dependencies import get_current_user_from_session
from src.services import api_keys as svc


def _authenticate_as(app, user):
    app.dependency_overrides[get_current_user_from_session] = lambda: user


def test_unauthenticated_returns_401(client):
    response = client.post("/api/api-keys", json={"name": "k"})
    assert response.status_code == 401


def test_create_returns_key_exactly_once(client, app, make_user):
    user = make_user()
    _authenticate_as(app, user)

    response = client.post("/api/api-keys", json={"name": "ci"})

    assert response.status_code == 201
    body = response.json()
    assert body["key"].startswith("mafsk_")
    assert body["key_prefix"].startswith("mafsk_")
    assert body["name"] == "ci"
    assert body["last_used_at"] is None


def test_create_rejects_bad_expiration_with_400(client, app, make_user):
    user = make_user()
    _authenticate_as(app, user)

    response = client.post(
        "/api/api-keys",
        json={"name": "k", "expires_at": "2000-01-01T00:00:00"},
    )

    assert response.status_code == 400
    assert "future" in response.json()["detail"]


def test_create_limit_maps_to_400(client, app, db, make_user):
    user = make_user()
    for _ in range(svc.MAX_KEYS_PER_USER):
        api_key, _ = svc.create_api_key(db, user, "k", expires_at=None)
    _authenticate_as(app, user)

    response = client.post("/api/api-keys", json={"name": "k"})

    assert response.status_code == 400
    assert "Maximum" in response.json()["detail"]


def test_list_returns_created_keys(client, app, make_user):
    user = make_user()
    _authenticate_as(app, user)
    client.post("/api/api-keys", json={"name": "one"})
    client.post("/api/api-keys", json={"name": "two"})

    response = client.get("/api/api-keys")

    assert response.status_code == 200
    assert [k["name"] for k in response.json()["api_keys"]] == ["two", "one"]


def test_delete_unknown_key_maps_to_404(client, app, make_user):
    _authenticate_as(app, make_user())

    response = client.delete("/api/api-keys/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "API key not found"


def test_delete_own_key_returns_204_and_removes_it(client, app, make_user):
    user = make_user()
    _authenticate_as(app, user)
    created = client.post("/api/api-keys", json={"name": "k"}).json()

    response = client.delete(f"/api/api-keys/{created['id']}")

    assert response.status_code == 204
    assert client.get("/api/api-keys").json()["api_keys"] == []
