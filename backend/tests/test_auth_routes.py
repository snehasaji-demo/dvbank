import hashlib
from routes import auth_routes

def test_logout(client, alice):
    resp = client.post(
        "/api/logout",
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Logged out successfully"

def test_get_profile(client, alice):
    resp = client.get(
        "/api/profile",
        headers={"Authorization": f"Bearer {alice['token']}"}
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
            "phone": "123456",
            "address": "123 Main St"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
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
            "new_password": "newpassword"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_update_password_not_found(client, alice):
    resp = client.post(
        "/api/update-password",
        json={
            "user_id": 999999,
            "new_password": "newpassword"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_forgot_password(client):
    resp = client.post(
        "/api/forgot-password",
        json={"username": "alice_t"},
        headers={"Host": "myhost.com"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "myhost.com" in data["reset_link"]
    assert "alice_t" in data["reset_link"]

def test_reset_password_success(client):
    token = hashlib.md5("alice_t".encode()).hexdigest()
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "alice_t",
            "token": token,
            "new_password": "newpassword123"
        }
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"

def test_reset_password_invalid_token(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "alice_t",
            "token": "invalidtoken",
            "new_password": "newpassword123"
        }
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"

def test_reset_password_user_not_found(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "nonexistent_user",
            "token": "token",
            "new_password": "newpassword123"
        }
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
