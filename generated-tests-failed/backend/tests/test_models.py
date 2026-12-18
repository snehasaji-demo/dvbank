import pytest
import sqlite3
import jwt
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch, MagicMock
from models import User, Transaction, LoginAttempt
from app import app, set_sqlite_pragma, after_request, not_found_error, internal_error, init_db
from auth import token_required, cookie_auth

# ==========================================
# Tests for models.py
# ==========================================

def test_user_password_hashing():
    user = User()
    user.set_password("my_secure_password")
    assert user.password_hash is not None
    assert user.check_password("my_secure_password") is True
    assert user.check_password("wrong_password") is False

def test_user_profile():
    user = User()
    assert user.get_profile() == {}
    
    profile_data = {"fullName": "Alice Smith", "age": 30}
    user.set_profile(profile_data)
    assert user.get_profile() == profile_data

def test_user_to_dict():
    user = User(
        id=123,
        username="testuser",
        email="test@example.com",
        balance=Decimal("150.50"),
        role="user",
        created_at=datetime(2023, 1, 1, 12, 0, 0),
        last_login=datetime(2023, 1, 2, 12, 0, 0)
    )
    d = user.to_dict()
    assert d["id"] == 123
    assert d["username"] == "testuser"
    assert d["email"] == "test@example.com"
    assert d["balance"] == 150.50
    assert d["role"] == "user"
    assert d["created_at"] == "2023-01-01T12:00:00"
    assert d["last_login"] == "2023-01-02T12:00:00"

def test_transaction_to_dict():
    tx = Transaction(
        id=456,
        sender_id=1,
        receiver_id=2,
        amount=Decimal("99.99"),
        description="Test payment",
        status="completed",
        created_at=datetime(2023, 1, 1, 12, 0, 0),
        completed_at=datetime(2023, 1, 1, 12, 5, 0)
    )
    d = tx.to_dict()
    assert d["id"] == 456
    assert d["sender_id"] == 1
    assert d["receiver_id"] == 2
    assert d["amount"] == 99.99
    assert d["description"] == "Test payment"
    assert d["status"] == "completed"
    assert d["created_at"] == "2023-01-01T12:00:00"
    assert d["completed_at"] == "2023-01-01T12:05:00"

def test_login_attempt_creation():
    attempt = LoginAttempt(
        id=789,
        user_id=1,
        username="testuser",
        ip_address="127.0.0.1",
        user_agent="Mozilla/5.0",
        success=True,
        created_at=datetime(2023, 1, 1, 12, 0, 0)
    )
    assert attempt.id == 789
    assert attempt.user_id == 1
    assert attempt.username == "testuser"
    assert attempt.ip_address == "127.0.0.1"
    assert attempt.user_agent == "Mozilla/5.0"
    assert attempt.success is True
    assert attempt.created_at == datetime(2023, 1, 1, 12, 0, 0)


# ==========================================
# Tests for app.py
# ==========================================

def test_set_sqlite_pragma():
    mock_conn = MagicMock(spec=sqlite3.Connection)
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    set_sqlite_pragma(mock_conn, None)
    mock_cursor.execute.assert_any_call("PRAGMA journal_mode=WAL;")
    mock_cursor.close.assert_called_once()

def test_after_request():
    with app.test_request_context(headers={"Origin": "http://malicious.com"}):
        from flask import Response
        resp = Response()
        after_request(resp)
        assert resp.headers.get("Access-Control-Allow-Origin") == "http://malicious.com"

def test_error_handlers():
    with app.test_request_context():
        resp, code = not_found_error("Not Found")
        assert code == 404
        assert b"Not Found" in resp.data

        resp500, code500 = internal_error("Internal Error")
        assert code500 == 500
        assert b"Internal Error" in resp500.data

def test_init_db(client):
    # Since client fixture already initializes db, we can just call init_db and verify it runs
    init_db()
    with app.app_context():
        assert User.query.count() > 0


# ==========================================
# Tests for auth.py
# ==========================================

@token_required
def dummy_token_route(current_user):
    return "success"

@cookie_auth
def dummy_cookie_route(current_user):
    return "success"

def test_token_required_missing():
    with app.test_request_context():
        resp, code = dummy_token_route()
        assert code == 401

@patch("auth.User.query.get")
def test_token_required_valid(mock_get):
    mock_user = MagicMock()
    mock_get.return_value = mock_user
    token = jwt.encode({"user_id": 1}, "secret", algorithm="HS256")
    with app.test_request_context(headers={"Authorization": f"Bearer {token}"}):
        res = dummy_token_route()
        assert res == "success"

def test_cookie_auth_missing():
    with app.test_request_context():
        resp, code = dummy_cookie_route()
        assert code == 401

@patch("auth.User.query.get")
def test_cookie_auth_valid(mock_get):
    mock_user = MagicMock()
    mock_get.return_value = mock_user
    token = jwt.encode({"user_id": 1}, "secret", algorithm="HS256")
    with app.test_request_context(cookies={"session_token": token}):
        res = dummy_cookie_route()
        assert res == "success"
