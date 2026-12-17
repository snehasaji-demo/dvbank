import pytest
import pickle
import base64
from unittest.mock import patch
from flask import Response
from routes.admin_routes import admin_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

@patch('routes.admin_routes.send_file')
def test_download_statement(mock_send_file, client, alice):
    mock_send_file.return_value = Response("mocked statement", 200)
    resp = client.get("/api/admin/download-statement?filename=test.txt", headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.data == b"mocked statement"
    mock_send_file.assert_called_once_with("/app/statements/test.txt")

def test_import_session(client, alice):
    session_dict = {"user_id": 123, "username": "test_user"}
    session_data = base64.b64encode(pickle.dumps(session_dict)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": session_data},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "test_user" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post("/api/admin/export-session", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert "session_data" in data
    decoded = pickle.loads(base64.b64decode(data["session_data"]))
    assert decoded["username"] == alice["user"]["username"]

def test_open_redirect(client):
    resp = client.get("/api/redirect?url=https://example.com")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "https://example.com"

def test_generate_api_token(client, alice):
    resp = client.post(
        "/api/admin/generate-token",
        json={"seed": "myseed"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "api_token" in resp.get_json()

def test_master_login_success(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Admin access granted"

def test_master_login_failure(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid master password"
