from routes import auth_routes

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
    resp = client.put(
        "/api/profile",
        json={
            "email": "alice_new@example.com",
            "fullName": "Alice Tester",
            "phone": "123456",
            "address": "123 Main St"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@example.com"

def test_update_password(client, alice):
    client.post("/api/register", json={"username": "temp_user_pw", "password": "oldpassword"})
    login_resp = client.post("/api/login", json={"username": "temp_user_pw", "password": "oldpassword"})
    token = login_resp.get_json()["token"]
    user_id = login_resp.get_json()["user"]["id"]

    resp = client.post(
        "/api/update-password",
        json={"user_id": user_id, "new_password": "newpassword"},
        headers=_h(token)
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

    login_resp2 = client.post("/api/login", json={"username": "temp_user_pw", "password": "newpassword"})
    assert login_resp2.status_code == 200

def test_update_password_not_found(client, alice):
    resp = client.post(
        "/api/update-password",
        json={"user_id": 999999, "new_password": "newpassword"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_forgot_password(client):
    client.post("/api/register", json={"username": "forgot_user", "password": "password123"})
    resp = client.post("/api/forgot-password", json={"username": "forgot_user"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data

def test_reset_password(client):
    client.post("/api/register", json={"username": "reset_user", "password": "password123"})
    resp = client.post("/api/forgot-password", json={"username": "reset_user"})
    token = resp.get_json()["debug_token"]

    resp2 = client.post(
        "/api/reset-password",
        json={
            "username": "reset_user",
            "token": token,
            "new_password": "newpassword123"
        }
    )
    assert resp2.status_code == 200
    assert resp2.get_json()["message"] == "Password has been reset"

    login_resp = client.post("/api/login", json={"username": "reset_user", "password": "newpassword123"})
    assert login_resp.status_code == 200

def test_reset_password_invalid_token(client):
    resp = client.post(
        "/api/reset-password",
        json={
            "username": "reset_user",
            "token": "invalid_token",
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
            "token": "some_token",
            "new_password": "newpassword123"
        }
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
