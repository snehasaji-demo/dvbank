import hashlib
from routes import auth_routes

def test_logout(client, alice):
    resp = client.post(
        "/api/logout",
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert "Logged out successfully" in resp.get_json()["message"]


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
            "email": "alice@example.com",
            "fullName": "Alice Tester",
            "phone": "123456",
            "address": "123 St"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["profile"]["fullName"] == "Alice Tester"


def test_update_password(client):
    # Register a temporary user
    client.post("/api/register", json={"username": "temp_user", "password": "old_password"})
    login_resp = client.post("/api/login", json={"username": "temp_user", "password": "old_password"})
    temp_token = login_resp.get_json()["token"]
    temp_id = login_resp.get_json()["user"]["id"]

    # Update password
    resp = client.post(
        "/api/update-password",
        json={"user_id": temp_id, "new_password": "new_password"},
        headers={"Authorization": f"Bearer {temp_token}"}
    )
    assert resp.status_code == 200
    assert "Password updated" in resp.get_json()["message"]

    # Verify login with new password
    login_resp2 = client.post("/api/login", json={"username": "temp_user", "password": "new_password"})
    assert login_resp2.status_code == 200


def test_forgot_password(client):
    resp = client.post("/api/forgot-password", json={"username": "alice_t"})
    assert resp.status_code == 200
    assert "reset_link" in resp.get_json()
    assert resp.get_json()["debug_token"] == hashlib.md5("alice_t".encode()).hexdigest()


def test_reset_password(client):
    # Register a temp user for reset
    client.post("/api/register", json={"username": "reset_user", "password": "old_password"})
    token = hashlib.md5("reset_user".encode()).hexdigest()
    resp = client.post(
        "/api/reset-password",
        json={"username": "reset_user", "token": token, "new_password": "reset_password"}
    )
    assert resp.status_code == 200
    assert "Password has been reset" in resp.get_json()["message"]

    # Verify login with reset password
    login_resp = client.post("/api/login", json={"username": "reset_user", "password": "reset_password"})
    assert login_resp.status_code == 200
