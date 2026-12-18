import hashlib
from models import User, db
import routes.auth_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_logout(client, alice):
    resp = client.post("/api/logout", headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Logged out successfully"

def test_logout_unauthenticated(client):
    resp = client.post("/api/logout")
    assert resp.status_code == 401
    assert "Token is missing" in resp.get_json()["error"]

def test_get_profile(client, alice):
    resp = client.get("/api/profile", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["fullName"] == "alice_t"
    assert data["email"] is None

def test_get_profile_unauthenticated(client):
    resp = client.get("/api/profile")
    assert resp.status_code == 401
    assert "Token is missing" in resp.get_json()["error"]

def test_update_profile(client, alice):
    resp = client.put(
        "/api/profile",
        json={
            "email": "alice_new@example.com",
            "fullName": "Alice Tester",
            "phone": "123456789",
            "address": "123 Test St"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@example.com"
    assert data["profile"]["fullName"] == "Alice Tester"

def test_update_profile_unauthenticated(client):
    resp = client.put("/api/profile", json={})
    assert resp.status_code == 401
    assert "Token is missing" in resp.get_json()["error"]

def test_update_password(client, alice):
    resp = client.post(
        "/api/update-password",
        json={
            "user_id": alice["user"]["id"],
            "new_password": "newpassword123"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_update_password_not_found(client, alice):
    resp = client.post(
        "/api/update-password",
        json={
            "user_id": 99999,
            "new_password": "newpassword123"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert "User not found" in resp.get_json()["error"]

def test_forgot_password(client):
    resp = client.post(
        "/api/forgot-password",
        json={"username": "alice_t"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data
    assert data["debug_token"] == hashlib.md5("alice_t".encode()).hexdigest()

def test_reset_password(client):
    # First trigger forgot password to set token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    
    token = hashlib.md5("alice_t".encode()).hexdigest()
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "alice_t",
            "token": token,
            "new_password": "resetpassword123"
        }
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"

def test_reset_password_invalid_token(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "alice_t",
            "token": "invalid_token",
            "new_password": "resetpassword123"
        }
    )
    assert resp.status_code == 403
    assert "Invalid reset token" in resp.get_json()["error"]

def test_reset_password_user_not_found(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "nonexistent_user",
            "token": "some_token",
            "new_password": "resetpassword123"
        }
    )
    assert resp.status_code == 404
    assert "User not found" in resp.get_json()["error"]
