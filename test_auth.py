"""Tests for authentication, authorization, profile updates, and account deletion."""

from __future__ import annotations


def register_and_login(client, email="creator@example.com", username="creator_one", full_name="Creator One"):
    res = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "username": username,
            "full_name": full_name,
            "password": "StrongPassword123",
        },
    )
    assert res.status_code == 201, res.text
    data = res.json()
    return data["access_token"], data["user"]


def test_register_login_and_me(client):
    token, user = register_and_login(client)
    assert user["username"] == "creator_one"

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "creator@example.com"

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={
            "email": "creator@example.com",
            "username": "other_name",
            "full_name": "Other",
            "password": "StrongPassword123",
        },
    )
    assert dup.status_code == 409


def test_protected_route_requires_auth(client):
    res = client.get("/api/universe/creations")
    assert res.status_code == 401


def test_profile_update_export_and_delete_account(client):
    token, _ = register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    patch = client.patch("/api/users/me", json={"bio": "Luxury minimalism enthusiast"}, headers=headers)
    assert patch.status_code == 200
    assert patch.json()["bio"] == "Luxury minimalism enthusiast"

    exp = client.get("/api/users/me/export", headers=headers)
    assert exp.status_code == 200
    assert exp.json()["user"]["username"] == "creator_one"

    deleted = client.delete("/api/users/me", headers=headers)
    assert deleted.status_code == 200

    # Token no longer valid after account deletion
    after = client.get("/api/auth/me", headers=headers)
    assert after.status_code == 401


def test_login_wrong_password_and_cors_from_static_frontend(client):
    token, user = register_and_login(client, "cors@example.com", "cors_user", "Cors User")

    # Wrong password returns friendly JSON 401 (never plaintext or HTML)
    bad = client.post(
        "/api/auth/login",
        json={"identifier": "cors@example.com", "password": "WrongPassword!"},
        headers={"Origin": "http://127.0.0.1:5500"},
    )
    assert bad.status_code == 401
    assert "Invalid" in bad.json()["detail"]
    assert bad.headers.get("access-control-allow-origin") == "http://127.0.0.1:5500"

    # Valid login from static frontend origin succeeds with JWT
    good = client.post(
        "/api/auth/login",
        json={"identifier": "cors_user", "password": "StrongPassword123"},
        headers={"Origin": "http://127.0.0.1:5500"},
    )
    assert good.status_code == 200
    assert good.json()["access_token"]
    assert good.headers.get("access-control-allow-origin") == "http://127.0.0.1:5500"
    assert "hashed_password" not in good.json()["user"]
