import pytest
import sqlite3
from unittest.mock import MagicMock
from flask import Response
from app import set_sqlite_pragma, after_request, not_found_error, internal_error, init_db
from models import User

def test_set_sqlite_pragma():
    mock_conn = MagicMock(spec=sqlite3.Connection)
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    
    set_sqlite_pragma(mock_conn, None)
    
    mock_cursor.execute.assert_any_call("PRAGMA journal_mode=WAL;")
    mock_cursor.execute.assert_any_call("PRAGMA synchronous=NORMAL;")
    mock_cursor.execute.assert_any_call("PRAGMA busy_timeout=10000;")
    mock_cursor.close.assert_called_once()

def test_after_request_direct(app):
    resp = Response()
    with app.test_request_context(headers={"Origin": "http://malicious.com"}):
        res = after_request(resp)
        assert res.headers.get("Access-Control-Allow-Origin") == "http://malicious.com"
        assert res.headers.get("Access-Control-Allow-Credentials") == "true"

def test_not_found_error_direct(app):
    with app.app_context():
        resp, status_code = not_found_error(Exception("Not Found"))
        assert status_code == 404
        assert b"Not Found" in resp.data

def test_internal_error(app):
    with app.app_context():
        resp, status_code = internal_error(Exception("Test internal error"))
        assert status_code == 500
        assert b"Test internal error" in resp.data

def test_init_db(app):
    init_db()
    with app.app_context():
        alice = User.query.filter_by(username="alice").first()
        assert alice is not None
        assert alice.email == "alice@bank.com"
