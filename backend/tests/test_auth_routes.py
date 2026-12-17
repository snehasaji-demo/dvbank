from routes.auth_routes import auth_bp
from models import db, User
import hashlib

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
        "fullName": "Alice Tester",
        "phone": "123456789",
        "address": "123 Test St"
    }
    resp = client.put("/api/profile", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@example.com"
    assert data["profile"]["fullName"] == "Alice Tester"

def test_update_password_success(client, alice):
    user_id = alice["user"]["id"]
    payload = {
        "user_id": user_id,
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

def test_forgot_password_and_reset_password(client):
    # Register a temporary user to test forgot/reset flow
    username = "reset_user"
    client.post("/api/register", json={"username": username, "password": "oldpassword"})

    # Forgot password
    resp = client.post("/api/forgot-password", json={"username": username})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    token = data["debug_token"]
    assert token == hashlib.md5(username.encode()).hexdigest()

    # Reset password with invalid token
    resp_invalid = client.post("/api/reset-password", json={
        "username": username,
        "token": "invalid_token",
        "new_password": "newpassword"
    })
    assert resp_invalid.status_code == 403

    # Reset password with non-existent user
    resp_no_user = client.post("/api/reset-password", json={
        "username": "non_existent_user",
        "token": "some_token",
        "new_password": "newpassword"
    })
    assert resp_no_user.status_code == 404

    # Reset password with valid token
    resp_valid = client.post("/api/reset-password", json={
        "username": username,
        "token": token,
        "new_password": "newpassword"
    })
    assert resp_valid.status_code == 200
    assert resp_valid.get_json()["message"] == "Password has been reset"

def test_import_profile_success(client, alice):
    yaml_data = """
fullName: Alice Imported
phone: '987654321'
address: 456 Imported Rd
"""
    resp = client.post("/api/profile/import", json={"profile_yaml": yaml_data}, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Profile imported successfully"

def test_import_profile_invalid_format(client, alice):
    yaml_data = """
- item1
- item2
"""
    resp = client.post("/api/profile/import", json={"profile_yaml": yaml_data}, headers=_h(alice["token"]))
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "Invalid profile format"

def test_import_profile_exception(client, alice):
    # Invalid YAML syntax to trigger exception
    yaml_data = "fullName: : invalid"
    resp = client.post("/api/profile/import", json={"profile_yaml": yaml_data}, headers=_h(alice["token"]))
    assert resp.status_code == 400
    assert "error" in resp.get_json()
