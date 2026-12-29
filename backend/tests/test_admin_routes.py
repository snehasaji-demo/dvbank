import pickle
import base64
from unittest.mock import patch
from routes import admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

@patch('routes.admin_routes.send_file')
def test_download_statement(mock_send_file, client, alice):
    mock_send_file.return_value = "dummy statement content"
    resp = client.get(
        "/api/admin/download-statement?filename=statement.pdf",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.data == b"dummy statement content"
    mock_send_file.assert_called_once_with("/app/statements/statement.pdf")

def test_import_session(client, alice):
    session_obj = {"user_id": 1, "username": "admin"}
    pickled = base64.b64encode(pickle.dumps(session_obj)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": pickled},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "user_id" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "session_data" in data
    decoded = base64.b64decode(data["session_data"])
    session_info = pickle.loads(decoded)
    assert session_info["username"] == "alice_t"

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
    assert "api_token" in resp.get_json()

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
    assert "error" in resp.get_json()
