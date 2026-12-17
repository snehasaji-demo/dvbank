import pytest
import hashlib
from routes.auth_routes import auth_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_logout(client, alice):
    resp = client.post("/api/logout", headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Logged out successfully"

def test_get_profile(client, alice):
    resp = client.get("/api/profile", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert "fullName" in data
    assert "email" in data

def test_update_profile(client, alice):
    payload = {
        "fullName": "Alice Tester",
        "email": "alice@example.com",
        "phone": "123456789",
        "address": "123 Test St"
    }
    resp = client.put("/api/profile", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["fullName"] == "Alice Tester"
    assert data["profile"]["email"] == "alice@example.com"

def test_update_password(client, app):
    # Register a fresh user to avoid breaking other tests
    username = "pw_user"
    password = "oldpassword"
    client.post("/api/register", json={"username": username, "password": password})
    
    login_resp = client.post("/api/login", json={"username": username, "password": password})
    login_data = login_resp.get_json()
    token = login_data["token"]
    user_id = login_data["user"]["id"]
    
    # Update password
    resp = client.post(
        "/api/update-password",
        json={"user_id": user_id, "new_password": "newpassword"},
        headers=_h(token)
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"
    
    # Verify login with new password
    login_resp2 = client.post("/api/login", json={"username": username, "password": "newpassword"})
    assert login_resp2.status_code == 200
    assert "token" in login_resp2.get_json()

def test_update_password_not_found(client, alice):
    resp = client.post(
        "/api/update-password",
        json={"user_id": 999999, "new_password": "newpassword"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_forgot_and_reset_password(client):
    # Register a fresh user
    username = "reset_user"
    password = "password123"
    client.post("/api/register", json={"username": username, "password": password})
    
    # Forgot password
    resp = client.post("/api/forgot-password", json={"username": username})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data
    token = data["debug_token"]
    
    # Reset password
    resp2 = client.post(
        "/api/reset-password",
        json={"username": username, "token": token, "new_password": "newpassword123"}
    )
    assert resp2.status_code == 200
    assert resp2.get_json()["message"] == "Password has been reset"
    
    # Verify login with new password
    login_resp = client.post("/api/login", json={"username": username, "password": "newpassword123"})
    assert login_resp.status_code == 200
    assert "token" in login_resp.get_json()

def test_reset_password_invalid_token(client):
    resp = client.post(
        "/api/reset-password",
        json={"username": "reset_user", "token": "invalid_token", "new_password": "newpassword123"}
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"

def test_reset_password_user_not_found(client):
    resp = client.post(
        "/api/reset-password",
        json={"username": "nonexistent_user", "token": "some_token", "new_password": "newpassword123"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
