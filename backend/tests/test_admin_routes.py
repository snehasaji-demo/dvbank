import base64
import pickle
import hashlib
from unittest.mock import patch
from routes import admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch("routes.admin_routes.send_file") as mock_send_file:
        mock_send_file.return_value = "file_content"
        resp = client.get("/api/admin/download-statement?filename=test_statement.pdf", headers=_h(alice["token"]))
        assert resp.status_code == 200
        mock_send_file.assert_called_once_with("/app/statements/test_statement.pdf")

def test_import_session(client, alice):
    payload = base64.b64encode(pickle.dumps({"session_id": 12345})).decode()
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": payload},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "session_id" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "session_data" in data
    decoded = base64.b64decode(data["session_data"])
    session = pickle.loads(decoded)
    assert session["username"] == "alice_t"

def test_open_redirect(client):
    resp = client.get("/api/redirect?url=https://example.com")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "https://example.com"

def test_generate_api_token(client, alice):
    resp = client.post(
        "/api/admin/generate-token",
        json={"seed": "test_seed"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    expected = hashlib.md5(f"test_seed{alice['user']['id']}".encode()).hexdigest()
    assert resp.get_json()["api_token"] == expected

def test_master_login_success(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["admin"] is True

def test_master_login_failure(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Invalid master password"
