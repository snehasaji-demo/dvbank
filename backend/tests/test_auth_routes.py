import hashlib
import routes.auth_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_logout(client, alice):
    resp = client.post(
        "/api/logout",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Logged out successfully"

def test_get_profile(client, alice):
    resp = client.get(
        "/api/profile",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "fullName" in data
    assert "email" in data

def test_update_profile(client, alice):
    payload = {
        "email": "alice_new@bank.com",
        "fullName": "Alice New Name",
        "phone": "+1-555-9999",
        "address": "999 New St"
    }
    resp = client.put(
        "/api/profile",
        json=payload,
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@bank.com"
    assert data["profile"]["fullName"] == "Alice New Name"

def test_update_password_success(client, alice):
    payload = {
        "user_id": alice["user"]["id"],
        "new_password": "new_secure_password"
    }
    resp = client.post(
        "/api/update-password",
        json=payload,
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_update_password_not_found(client, alice):
    payload = {
        "user_id": 999999,
        "new_password": "new_secure_password"
    }
    resp = client.post(
        "/api/update-password",
        json=payload,
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_forgot_password(client):
    payload = {"username": "alice_t"}
    resp = client.post(
        "/api/forgot-password",
        json=payload
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data
    expected_token = hashlib.md5(b"alice_t").hexdigest()
    assert data["debug_token"] == expected_token

def test_reset_password_success(client):
    # First request forgot password to set reset_token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    token = hashlib.md5(b"alice_t").hexdigest()
    payload = {
        "username": "alice_t",
        "token": token,
        "new_password": "reset_password_123"
    }
    resp = client.post(
        "/api/reset-password",
        json=payload
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"

def test_reset_password_invalid_token(client):
    payload = {
        "username": "alice_t",
        "token": "invalid_token_here",
        "new_password": "reset_password_123"
    }
    resp = client.post(
        "/api/reset-password",
        json=payload
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"

def test_reset_password_user_not_found(client):
    payload = {
        "username": "non_existent_user",
        "token": "some_token",
        "new_password": "reset_password_123"
    }
    resp = client.post(
        "/api/reset-password",
        json=payload
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
