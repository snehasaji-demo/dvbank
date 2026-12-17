import hashlib
import routes.auth_routes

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
        "email": "alice_new@example.com",
        "fullName": "Alice New Name",
        "phone": "555-1234",
        "address": "456 Oak Rd"
    }
    resp = client.put("/api/profile", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["fullName"] == "Alice New Name"
    assert data["profile"]["email"] == "alice_new@example.com"

def test_update_password(client, alice):
    payload = {
        "user_id": alice["user"]["id"],
        "new_password": "newpassword123"
    }
    resp = client.post("/api/update-password", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

def test_update_password_not_found(client, alice):
    payload = {
        "user_id": 999999,
        "new_password": "newpassword123"
    }
    resp = client.post("/api/update-password", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"

def test_forgot_password(client):
    payload = {"username": "alice_t"}
    resp = client.post("/api/forgot-password", json=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "If the account exists" in data["message"]
    assert "debug_token" in data

def test_reset_password(client):
    # First trigger forgot password to set reset_token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    
    token = hashlib.md5("alice_t".encode()).hexdigest()
    payload = {
        "username": "alice_t",
        "token": token,
        "new_password": "resetpassword123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"

def test_reset_password_invalid_token(client):
    payload = {
        "username": "alice_t",
        "token": "wrongtoken",
        "new_password": "resetpassword123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"

def test_reset_password_user_not_found(client):
    payload = {
        "username": "nonexistent_user",
        "token": "anytoken",
        "new_password": "resetpassword123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
