import hashlib
import base64
import pickle
from unittest.mock import patch
import routes.admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch("routes.admin_routes.send_file") as mock_send_file:
        mock_send_file.return_value = "mocked file response"
        resp = client.get(
            "/api/admin/download-statement?filename=statement_123.pdf",
            headers=_h(alice["token"])
        )
        assert resp.status_code == 200
        assert resp.data == b"mocked file response"
        mock_send_file.assert_called_once_with("/app/statements/statement_123.pdf")

def test_export_and_import_session(client, alice):
    # Test export session
    resp_export = client.post(
        "/api/admin/export-session",
        json={},
        headers=_h(alice["token"])
    )
    assert resp_export.status_code == 200
    data_export = resp_export.get_json()
    assert "session_data" in data_export
    
    # Test import session
    resp_import = client.post(
        "/api/admin/import-session",
        json={"session_data": data_export["session_data"]},
        headers=_h(alice["token"])
    )
    assert resp_import.status_code == 200
    data_import = resp_import.get_json()
    assert "session" in data_import
    assert "alice_t" in data_import["session"]

def test_open_redirect(client):
    resp = client.get("/api/redirect?url=http://example.com")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "http://example.com"

def test_generate_api_token(client, alice):
    resp = client.post(
        "/api/admin/generate-token",
        json={"seed": "myseed"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "api_token" in data
    expected_token = hashlib.md5(f"myseed{alice['user']['id']}".encode()).hexdigest()
    assert data["api_token"] == expected_token

def test_master_login_success(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Admin access granted"
    assert data["admin"] is True

def test_master_login_failure(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert "Invalid master password" in resp.get_json()["error"]
