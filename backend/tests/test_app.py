import sqlite3
from unittest.mock import MagicMock, patch
from app import set_sqlite_pragma, after_request, not_found_error, internal_error, init_db
from models import User, Transaction

def test_set_sqlite_pragma():
    mock_conn = MagicMock(spec=sqlite3.Connection)
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    
    set_sqlite_pragma(mock_conn, None)
    
    mock_conn.cursor.assert_called_once()
    mock_cursor.execute.assert_any_call("PRAGMA journal_mode=WAL;")
    mock_cursor.execute.assert_any_call("PRAGMA synchronous=NORMAL;")
    mock_cursor.execute.assert_any_call("PRAGMA busy_timeout=10000;")
    mock_cursor.close.assert_called_once()

def test_set_sqlite_pragma_non_sqlite():
    mock_conn = MagicMock()
    set_sqlite_pragma(mock_conn, None)
    mock_conn.cursor.assert_not_called()

def test_after_request_cors(client):
    resp = client.get("/api/me", headers={"Origin": "http://malicious.com"})
    assert resp.headers.get("Access-Control-Allow-Origin") == "http://malicious.com"
    assert resp.headers.get("Access-Control-Allow-Credentials") == "true"

def test_after_request_no_cors(client):
    resp = client.get("/api/me")
    assert "Access-Control-Allow-Origin" not in resp.headers

def test_not_found_error(client):
    resp = client.get("/nonexistent-route-12345")
    assert resp.status_code == 404
    assert "error" in resp.get_json()

def test_internal_error(app):
    with app.app_context():
        with patch("models.db.session") as mock_session:
            resp, status_code = internal_error(Exception("Test internal error"))
            assert status_code == 500
            assert resp.get_json() == {"error": "Test internal error"}
            mock_session.rollback.assert_called_once()

def test_init_db(app):
    with app.app_context():
        init_db()
        alice = User.query.filter_by(username="alice").first()
        assert alice is not None
        assert alice.email == "alice@bank.com"
        
        tx_count = Transaction.query.count()
        assert tx_count > 0
