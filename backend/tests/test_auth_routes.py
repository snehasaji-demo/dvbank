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
    assert "phone" in data
    assert "address" in data

def test_update_profile(client, alice):
    payload = {
        "email": "new_alice@example.com",
        "fullName": "Alice Tester",
        "phone": "123456789",
        "address": "123 Test St"
    }
    resp = client.put("/api/profile", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["fullName"] == "Alice Tester"
    assert data["profile"]["email"] == "new_alice@example.com"

def test_update_password(client, alice):
    payload = {
        "user_id": alice["user"]["id"],
        "new_password": "new_secure_password"
    }
    resp = client.post("/api/update-password", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_forgot_password(client):
    payload = {"username": "alice_t"}
    resp = client.post("/api/forgot-password", json=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "If the account exists, a reset link has been sent" in data["message"]
    assert "reset_link" in data
    assert "debug_token" in data

def test_reset_password(client):
    # First trigger forgot password to get the token
    resp_forgot = client.post("/api/forgot-password", json={"username": "alice_t"})
    token = resp_forgot.get_json()["debug_token"]

    payload = {
        "username": "alice_t",
        "token": token,
        "new_password": "reset_password_123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"

def test_reset_password_invalid_token(client):
    payload = {
        "username": "alice_t",
        "token": "invalid_token",
        "new_password": "reset_password_123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"

def test_reset_password_user_not_found(client):
    payload = {
        "username": "nonexistent_user",
        "token": "some_token",
        "new_password": "reset_password_123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_import_profile_yaml(client, alice):
    yaml_payload = "fullName: Alice Imported\nphone: 987654321\naddress: 456 Imported Rd"
    resp = client.post("/api/profile/import", json={"profile_yaml": yaml_payload}, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Profile imported successfully"
