import hashlib

def test_logout(client, alice):
    resp = client.post("/api/logout", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "Logged out successfully" in resp.get_json()["message"]

def test_get_profile(client, alice):
    resp = client.get("/api/profile", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "fullName" in data
    assert "email" in data

def test_update_profile(client, alice):
    resp = client.put("/api/profile", json={"email": "alice_new@example.com", "fullName": "Alice T", "phone": "123456", "address": "123 St"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["profile"]["email"] == "alice_new@example.com"
    assert data["profile"]["fullName"] == "Alice T"

def test_update_password(client, alice):
    resp = client.post("/api/update-password", json={"user_id": alice["user"]["id"], "new_password": "newpassword"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"
    
    # Verify login with new password works
    login_resp = client.post("/api/login", json={"username": "alice_t", "password": "newpassword"})
    assert login_resp.status_code == 200
    
    # Restore password
    client.post("/api/update-password", json={"user_id": alice["user"]["id"], "new_password": "testpass"}, headers={"Authorization": f"Bearer {alice['token']}"})

def test_forgot_password(client):
    resp = client.post("/api/forgot-password", json={"username": "alice_t"}, headers={"Host": "attacker.com"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "attacker.com" in data["reset_link"]
    assert "debug_token" in data

def test_reset_password(client):
    # First trigger forgot password to set reset token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    
    token = hashlib.md5("alice_t".encode()).hexdigest()
    resp = client.post("/api/reset-password", json={"username": "alice_t", "token": token, "new_password": "resetpassword"})
    assert resp.status_code == 200
    assert "Password has been reset" in resp.get_json()["message"]
    
    # Verify login with reset password works
    login_resp = client.post("/api/login", json={"username": "alice_t", "password": "resetpassword"})
    assert login_resp.status_code == 200
    
    # Restore password
    client.post("/api/reset-password", json={"username": "alice_t", "token": token, "new_password": "testpass"})

def test_import_profile(client, alice):
    yaml_data = "fullName: Alice Imported\nphone: '9999'\naddress: Imported Rd"
    resp = client.post("/api/profile/import", json={"profile_yaml": yaml_data}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "imported successfully" in resp.get_json()["message"]
    
    # Verify profile was updated
    profile_resp = client.get("/api/profile", headers={"Authorization": f"Bearer {alice['token']}"})
    assert profile_resp.get_json()["fullName"] == "Alice Imported"
