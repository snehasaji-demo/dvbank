from routes.admin_routes import admin_bp
from unittest.mock import patch
import base64
import pickle

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch('routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = "statement_content"
        resp = client.get("/api/admin/download-statement?filename=test.pdf", headers=_h(alice["token"]))
        assert resp.status_code == 200
        assert resp.get_data(as_text=True) == "statement_content"
        mock_send_file.assert_called_once_with("/app/statements/test.pdf")

def test_import_session(client, alice):
    session_info = {"user_id": alice["user"]["id"], "username": "alice_t"}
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
    data = resp.get_json()
    assert "api_token" in data
    import hashlib
    expected = hashlib.md5(f"test_seed{alice['user']['id']}".encode()).hexdigest()
    assert data["api_token"] == expected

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
    assert "Invalid master password" in resp.get_json()["error"]
