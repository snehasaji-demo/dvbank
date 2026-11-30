import base64
import hashlib
import pickle
from unittest.mock import patch, MagicMock, mock_open

def test_download_statement(client, alice):
    with patch('backend.routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = "dummy_file_content"
        resp = client.get("/api/admin/download-statement?filename=test.txt", headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        mock_send_file.assert_called_once_with("/app/statements/test.txt")

def test_import_session(client, alice):
    session_obj = {"user_id": 123, "role": "admin"}
    serialized = base64.b64encode(pickle.dumps(session_obj)).decode('utf-8')
    resp = client.post("/api/admin/import-session", json={"session_data": serialized}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "session" in resp.get_json()
    assert str(session_obj) in resp.get_json()["session"]

def test_export_session(client, alice):
    resp = client.post("/api/admin/export-session", headers={"Authorization": f"Bearer {alice['token']}"})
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
    resp = client.post("/api/admin/generate-token", json={"seed": "myseed"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "api_token" in data
    expected = hashlib.md5(f"myseed{alice['user']['id']}".encode()).hexdigest()
    assert data["api_token"] == expected

def test_master_login_success(client, alice):
    resp = client.post("/api/admin/master-login", json={"password": "MasterAdmin@2024!"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["admin"] is True

def test_master_login_failure(client, alice):
    resp = client.post("/api/admin/master-login", json={"password": "wrong_password"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 403
    assert "Invalid master password" in resp.get_json()["error"]

def test_generate_report(client, alice):
    resp = client.post("/api/admin/generate-report", json={"report_type": "summary", "date_range": "today"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "Generating summary report for today" in resp.get_json()["report"]

def test_system_status(client, alice):
    with patch('backend.routes.admin_routes.os.popen') as mock_popen:
        mock_popen.return_value.read.return_value = "active"
        resp = client.get("/api/admin/system-status?service=web", headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "active"

def test_ping_host(client, alice):
    with patch('backend.routes.admin_routes.subprocess.run') as mock_run:
        mock_res = MagicMock()
        mock_res.stdout = "ping ok"
        mock_res.stderr = ""
        mock_res.returncode = 0
        mock_run.return_value = mock_res
        resp = client.post("/api/admin/ping", json={"host": "127.0.0.1"}, headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["stdout"] == "ping ok"

def test_dns_lookup(client, alice):
    with patch('backend.routes.admin_routes.subprocess.Popen') as mock_popen:
        mock_proc = mock_popen.return_value
        mock_proc.communicate.return_value = (b"nslookup output", b"")
        resp = client.get("/api/admin/dns-lookup?domain=google.com", headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["result"] == "nslookup output"

def test_webhook_test(client, alice):
    with patch('backend.routes.admin_routes.requests.get') as mock_get:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.text = "webhook response"
        mock_get.return_value = mock_resp
        resp = client.post("/api/admin/webhook-test", json={"url": "http://example.com"}, headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["status_code"] == 200
        assert resp.get_json()["body"] == "webhook response"

def test_fetch_avatar(client, alice):
    with patch('backend.routes.admin_routes.requests.get') as mock_get:
        mock_resp = MagicMock()
        mock_resp.content = b"avatar_data"
        mock_get.return_value = mock_resp
        resp = client.post("/api/admin/fetch-avatar", json={"avatar_url": "http://example.com/avatar.png"}, headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["avatar_base64"] == base64.b64encode(b"avatar_data").decode('utf-8')

def test_view_log(client, alice):
    with patch('backend.routes.admin_routes.open', new_callable=mock_open, read_data="log content"):
        resp = client.get("/api/admin/view-log?file=app.log", headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        assert resp.get_json()["log"] == "log content"

def test_import_data(client, alice):
    xml_data = "<transactions><transaction><sender>Alice</sender><receiver>Bob</receiver><amount>100</amount><description>test</description></transaction></transactions>"
    resp = client.post("/api/admin/import-data", data=xml_data, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["imported"] == 1
    assert resp.get_json()["records"][0]["sender"] == "Alice"

def test_update_user(client, alice):
    resp = client.put(f"/api/admin/users/{alice['user']['id']}", json={"email": "new_email@example.com"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["user"]["email"] == "new_email@example.com"

def test_preview_email(client, alice):
    resp = client.post("/api/admin/preview-email", json={"template": "Hello {{ recipient }}", "recipient": "Alice"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["preview"] == "Hello Alice"

def test_create_audit_entry(client, alice):
    resp = client.post("/api/admin/audit", json={"action": "login", "details": "success"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Audit entry created"

def test_list_all_users(client, alice):
    resp = client.get("/api/admin/users", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert len(resp.get_json()) >= 1

def test_delete_user(client, alice):
    reg_resp = client.post("/api/register", json={"username": "to_delete", "password": "password"})
    user_id = reg_resp.get_json()["id"]
    resp = client.delete(f"/api/admin/users/{user_id}/delete", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "deleted" in resp.get_json()["message"]

def test_search_users_regex(client, alice):
    resp = client.get("/api/admin/search-users?pattern=^alice.*", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert len(resp.get_json()) >= 1

def test_calculate(client, alice):
    resp = client.post("/api/admin/calculate", json={"expression": "2 + 2"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["result"] == "4"

def test_run_script(client, alice):
    resp = client.post("/api/admin/run-script", json={"script": "result = 42"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["output"] == "42"

def test_format_data(client, alice):
    resp = client.post("/api/admin/format-data", json={"format": "output = data['value'] * 2", "value": 10}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["formatted"] == "20"

def test_verify_integrity(client, alice):
    payload = "hello"
    expected_hash = hashlib.sha1(payload.encode()).hexdigest()
    resp = client.post("/api/admin/verify-integrity", json={"payload": payload, "hash": expected_hash}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["valid"] is True

def test_sensitive_action_denied(client, alice):
    resp = client.post("/api/admin/sensitive-action", json={"action": "delete_all"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 500

def test_sensitive_action_allowed(client, app, alice):
    from models import db, User
    with app.app_context():
        user = User.query.filter_by(username="alice_t").first()
        user.role = "admin"
        db.session.commit()
    
    resp = client.post("/api/admin/sensitive-action", json={"action": "delete_all"}, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert "performed successfully" in resp.get_json()["message"]
    
    with app.app_context():
        user = User.query.filter_by(username="alice_t").first()
        user.role = "user"
        db.session.commit()

def test_export_report(client, alice):
    with patch('backend.routes.admin_routes.send_file') as mock_send_file:
        mock_send_file.return_value = "csv_content"
        resp = client.post("/api/admin/export-report", json={"content": "a,b,c"}, headers={"Authorization": f"Bearer {alice['token']}"})
        assert resp.status_code == 200
        mock_send_file.assert_called_once()

def test_dashboard_data(client, alice):
    resp = client.get("/api/admin/dashboard-data", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "users" in data
    assert "api_key" in data
