import base64
import pickle
import hashlib
from unittest.mock import patch
from routes import admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

@patch('routes.admin_routes.send_file')
def test_download_statement(mock_send_file, client, alice):
    mock_send_file.return_value = "mocked file"
    resp = client.get(
        "/api/admin/download-statement?filename=../../tmp/test.txt",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    mock_send_file.assert_called_once_with("/app/statements/../../tmp/test.txt")

def test_import_session(client, alice):
    session_obj = {"user_id": 123, "role": "admin"}
    serialized = base64.b64encode(pickle.dumps(session_obj)).decode('utf-8')
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "session" in resp.get_json()
    assert "123" in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post(
        "/api/admin/export-session",
        json={},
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
        json={"seed": "myseed"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "api_token" in data
    expected = hashlib.md5(f"myseed{alice['user']['id']}".encode()).hexdigest()
    assert data["api_token"] == expected

def test_master_login(client, alice):
    # Correct password
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["admin"] is True

    # Incorrect password
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
