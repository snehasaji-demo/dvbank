from routes.admin_routes import admin_bp
from models import db, User
import base64
import pickle
import hashlib
from unittest.mock import patch

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_download_statement(client, alice):
    with patch("routes.admin_routes.send_file") as mock_send_file:
        mock_send_file.return_value = "fake file response"
        resp = client.get("/api/admin/download-statement?filename=test.pdf", headers=_h(alice["token"]))
        assert resp.status_code == 200
        assert resp.get_data(as_text=True) == "fake file response"
        mock_send_file.assert_called_once()

def test_import_session(client, alice):
    session_obj = {"user_id": 1, "role": "admin"}
    serialized = base64.b64encode(pickle.dumps(session_obj)).decode("utf-8")
    resp = client.post(
        "/api/admin/import-session",
        json={"session_data": serialized},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "session" in resp.get_json()
    assert str(session_obj) in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post("/api/admin/export-session", json={}, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert "session_data" in data
    decoded = base64.b64decode(data["session_data"])
    session_info = pickle.loads(decoded)
    assert session_info["username"] == alice["user"]["username"]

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

def test_sensitive_action_admin(client, alice):
    # Set alice's role to admin
    user = User.query.filter_by(username=alice["user"]["username"]).first()
    original_role = user.role
    user.role = "admin"
    db.session.commit()

    try:
        resp = client.post(
            "/api/admin/sensitive-action",
            json={"action": "delete_logs"},
            headers=_h(alice["token"])
        )
        assert resp.status_code == 200
        assert "performed successfully" in resp.get_json()["message"]
    finally:
        # Restore original role
        user.role = original_role
        db.session.commit()
