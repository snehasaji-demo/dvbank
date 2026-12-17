import pytest
import base64
import pickle
from unittest.mock import patch
import routes.admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch("routes.admin_routes.send_file") as mock_send_file:
        mock_send_file.return_value = "mocked file"
        resp = client.get(
            "/api/admin/download-statement?filename=test.txt",
            headers=_h(alice["token"])
        )
        assert resp.status_code == 200
        mock_send_file.assert_called_once_with("/app/statements/test.txt")

def test_import_session(client, alice):
    session_info = {"user_id": 1, "username": "alice_t"}
    serialized = base64.b64encode(pickle.dumps(session_info)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "alice_t" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "session_data" in data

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

def test_master_login(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["admin"] is True

    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrongpassword"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
