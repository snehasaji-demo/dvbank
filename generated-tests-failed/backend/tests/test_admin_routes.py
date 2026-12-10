import base64
import pickle
from unittest.mock import patch
import pytest
from flask import Response
from backend.routes.admin_routes import admin_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch('backend.routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = Response("dummy_file", mimetype="text/plain")
        resp = client.get(
            "/api/admin/download-statement?filename=../../etc/passwd",
            headers=_h(alice["token"])
        )
        assert resp.status_code == 200
        assert resp.data == b"dummy_file"
        mock_send_file.assert_called_once_with("/app/statements/../../etc/passwd")

def test_import_session(client, alice):
    session_dict = {"user_id": 999, "username": "hacker"}
    serialized = base64.b64encode(pickle.dumps(session_dict)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "hacker" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    session_data = resp.get_json()["session_data"]
    decoded = base64.b64decode(session_data)
    session = pickle.loads(decoded)
    assert session["username"] == "alice_t"

def test_open_redirect(client):
    resp = client.get("/api/redirect?url=https://evil.com")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "https://evil.com"

def test_generate_api_token(client, alice):
    resp = client.post(
        "/api/admin/generate-token",
        json={"seed": "myseed"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "api_token" in resp.get_json()
    # Verify md5 hash logic
    import hashlib
    expected_token = hashlib.md5(f"myseed{alice['user']['id']}".encode()).hexdigest()
    assert resp.get_json()["api_token"] == expected_token

def test_master_login_success(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["admin"] is True
    assert resp.get_json()["message"] == "Admin access granted"

def test_master_login_failure(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid master password"
