import base64
import pickle
import hashlib
from unittest.mock import patch
from routes.admin_routes import admin_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch('routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = "dummy_file"
        resp = client.get(
            "/api/admin/download-statement?filename=test.pdf",
            headers=_h(alice["token"])
        )
        assert resp.status_code == 200
        mock_send_file.assert_called_once_with("/app/statements/test.pdf")

def test_import_session(client, alice):
    session_obj = "my_test_session"
    serialized = base64.b64encode(pickle.dumps(session_obj)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["session"] == "my_test_session"

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        json={},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    session_data = resp.get_json()["session_data"]
    decoded = pickle.loads(base64.b64decode(session_data))
    assert decoded["user_id"] == alice["user"]["id"]
    assert decoded["username"] == alice["user"]["username"]

def test_open_redirect(client):
    resp = client.get("/api/redirect?url=http://example.com")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "http://example.com"

def test_generate_api_token(client, alice):
    seed = "myseed"
    resp = client.post(
        "/api/admin/generate-token",
        json={"seed": seed},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    expected_token = hashlib.md5(f"{seed}{alice['user']['id']}".encode()).hexdigest()
    assert resp.get_json()["api_token"] == expected_token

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
