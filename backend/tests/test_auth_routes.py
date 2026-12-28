import io
import os
from routes import auth_routes
from routes import upload_routes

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
        "phone": "1234567890",
        "address": "123 Test St"
    }
    resp = client.put("/api/profile", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Profile updated successfully"
    assert data["profile"]["email"] == "alice_new@example.com"
    assert data["profile"]["fullName"] == "Alice Tester"


def test_update_password(client, alice):
    payload = {
        "user_id": alice["user"]["id"],
        "new_password": "newpassword123"
    }
    resp = client.post("/api/update-password", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Password updated"


def test_forgot_password(client):
    payload = {"username": "alice_t"}
    resp = client.post("/api/forgot-password", json=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "reset_link" in data
    assert "debug_token" in data


def test_reset_password(client):
    # First trigger forgot password to set the token
    client.post("/api/forgot-password", json={"username": "alice_t"})
    
    import hashlib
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
        "token": "invalid_token",
        "new_password": "resetpassword123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid reset token"


def test_reset_password_user_not_found(client):
    payload = {
        "username": "nonexistent_user",
        "token": "some_token",
        "new_password": "resetpassword123"
    }
    resp = client.post("/api/reset-password", json=payload)
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"


def test_upload_avatar_success(client, alice):
    data = {
        "file": (io.BytesIO(b"fake image content"), "avatar_test.png")
    }
    resp = client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    json_data = resp.get_json()
    assert json_data["message"] == "Avatar uploaded"
    assert "url" in json_data
    assert json_data["url"] == "/uploads/avatar_test.png"


def test_upload_avatar_no_file(client, alice):
    resp = client.post(
        "/api/upload-avatar",
        data={},
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "No file provided"


def test_serve_upload_success(client, alice):
    # First upload a file
    data = {
        "file": (io.BytesIO(b"fake image content"), "avatar_test_serve.png")
    }
    client.post(
        "/api/upload-avatar",
        data=data,
        content_type="multipart/form-data",
        headers=_h(alice["token"])
    )

    # Now serve it
    resp = client.get("/uploads/avatar_test_serve.png")
    assert resp.status_code == 200
    assert resp.data == b"fake image content"
    assert resp.content_type == "image/png"


def test_serve_upload_not_found(client):
    resp = client.get("/uploads/nonexistent_file_12345.png")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Not found"
