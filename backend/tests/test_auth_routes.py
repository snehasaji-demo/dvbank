import hashlib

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
    resp = client.put(
        "/api/profile",
        json={
            "email": "alice_new@example.com",
            "fullName": "Alice Tester",
            "phone": "1234567890",
            "address": "123 Test St"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@example.com"
    assert data["profile"]["fullName"] == "Alice Tester"

def test_update_password_success(client, alice):
    resp = client.post(
        "/api/update-password",
        json={
            "user_id": alice["user"]["id"],
            "new_password": "new_password_123"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_update_password_not_found(client, alice):
    resp = client.post(
        "/api/update-password",
        json={
            "user_id": 999999,
            "new_password": "new_password_123"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404

def test_forgot_password(client):
    resp = client.post(
        "/api/forgot-password",
        json={"username": "alice_t"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data
    assert data["debug_token"] == hashlib.md5(b"alice_t").hexdigest()

def test_reset_password_success(client):
    # First request forgot password to set reset_token
    client.post(
        "/api/forgot-password",
        json={"username": "alice_t"}
    )
    token = hashlib.md5(b"alice_t").hexdigest()
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "alice_t",
            "token": token,
            "new_password": "reset_password_123"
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
            "new_password": "reset_password_123"
        }
    )
    assert resp.status_code == 403

def test_reset_password_user_not_found(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "non_existent_user",
            "token": "some_token",
            "new_password": "reset_password_123"
        }
    )
    assert resp.status_code == 404
