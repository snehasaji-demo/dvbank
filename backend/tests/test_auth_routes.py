import hashlib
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
        json={"email": "new_email@example.com", "fullName": "Alice Test", "phone": "123456", "address": "123 St"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["profile"]["fullName"] == "Alice Test"
    assert data["profile"]["email"] == "new_email@example.com"

def test_update_password(client, alice):
    resp = client.post(
        "/api/update-password",
        json={"user_id": alice["user"]["id"], "new_password": "new_password_123"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"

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
    # First trigger forgot password to set reset token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    
    token = hashlib.md5("alice_t".encode()).hexdigest()
    resp = client.post(
        "/api/reset-password",
        json={"username": "alice_t", "token": token, "new_password": "reset_password_123"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password has been reset"
