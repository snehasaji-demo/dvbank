import base64
import pickle
from unittest.mock import patch
from flask import make_response
from routes import admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch('backend.routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = make_response("dummy_file_content")
        resp = client.get("/api/admin/download-statement?filename=test.txt", headers=_h(alice["token"]))
        assert resp.status_code == 200
        assert resp.data == b"dummy_file_content"
        mock_send_file.assert_called_once_with('/app/statements/test.txt')

def test_import_session(client, alice):
    data = {"user_id": 1, "username": "alice"}
    serialized = base64.b64encode(pickle.dumps(data)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "alice" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post("/api/admin/export-session", headers=_h(alice["token"]))
    assert resp.status_code == 200
    session_data = resp.get_json()["session_data"]
    decoded = base64.b64decode(session_data)
    session = pickle.loads(decoded)
    assert session["username"] == "alice_t"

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
    assert len(resp.get_json()["api_token"]) == 32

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
        json={"password": "wrong"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid master password"
