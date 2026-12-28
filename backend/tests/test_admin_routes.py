from unittest.mock import patch
from routes import admin_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}


def test_download_statement(client, alice):
    with patch("routes.admin_routes.send_file") as mock_send_file:
        mock_send_file.return_value = "dummy statement file"
        resp = client.get("/api/admin/download-statement?filename=test.pdf", headers=_h(alice["token"]))
        assert resp.status_code == 200
        assert resp.data == b"dummy statement file"
        mock_send_file.assert_called_once_with("/app/statements/test.pdf")


def test_export_and_import_session(client, alice):
    # Test export session
    resp_export = client.post("/api/admin/export-session", json={}, headers=_h(alice["token"]))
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


def test_master_login_success(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "MasterAdmin@2024!"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["admin"] is True


def test_master_login_failure(client, alice):
    resp = client.post(
        "/api/admin/master-login",
        json={"password": "wrong_password"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 403
    assert "error" in resp.get_json()
