import pytest
from models import db, User, Transaction, LoginAttempt, AuditLog
from datetime import datetime

def test_user_password_hashing(app):
    with app.app_context():
        user = User(username="test_user")
        user.set_password("my_secure_password")
        assert user.password_hash is not None
        assert user.check_password("my_secure_password") is True
        assert user.check_password("wrong_password") is False

def test_user_profile(app):
    with app.app_context():
        user = User(username="profile_user")
        assert user.get_profile() == {}
        
        profile_data = {"theme": "dark", "notifications": True}
        user.set_profile(profile_data)
        assert user.get_profile() == profile_data

def test_user_to_dict(app):
    with app.app_context():
        user = User(
            username="dict_user",
            email="dict@example.com",
            balance=123.45,
            role="admin",
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            last_login=datetime(2023, 1, 2, 12, 0, 0)
        )
        d = user.to_dict()
        assert d["username"] == "dict_user"
        assert d["email"] == "dict@example.com"
        assert d["balance"] == 123.45
        assert d["role"] == "admin"
        assert "2023-01-01" in d["created_at"]
        assert "2023-01-02" in d["last_login"]

def test_transaction_to_dict(app):
    with app.app_context():
        tx = Transaction(
            sender_id=1,
            receiver_id=2,
            amount=50.00,
            description="Test transfer",
            status="completed",
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            completed_at=datetime(2023, 1, 1, 12, 5, 0)
        )
        d = tx.to_dict()
        assert d["sender_id"] == 1
        assert d["receiver_id"] == 2
        assert d["amount"] == 50.00
        assert d["description"] == "Test transfer"
        assert d["status"] == "completed"
        assert "2023-01-01" in d["created_at"]
        assert "2023-01-01" in d["completed_at"]

def test_login_attempt(app):
    with app.app_context():
        attempt = LoginAttempt(
            user_id=1,
            username="attempt_user",
            ip_address="127.0.0.1",
            user_agent="Mozilla",
            success=True
        )
        assert attempt.user_id == 1
        assert attempt.username == "attempt_user"
        assert attempt.ip_address == "127.0.0.1"
        assert attempt.user_agent == "Mozilla"
        assert attempt.success is True

def test_audit_log_to_dict(app):
    with app.app_context():
        log = AuditLog(
            user_id=1,
            action="login",
            details='{"status": "success"}',
            ip_address="127.0.0.1",
            created_at=datetime(2023, 1, 1, 12, 0, 0)
        )
        d = log.to_dict()
        assert d["user_id"] == 1
        assert d["action"] == "login"
        assert d["details"] == {"status": "success"}
        assert d["ip_address"] == "127.0.0.1"
        assert "2023-01-01" in d["created_at"]

        log_no_details = AuditLog(
            user_id=1,
            action="logout",
            details=None,
            ip_address="127.0.0.1",
            created_at=datetime(2023, 1, 1, 12, 0, 0)
        )
        assert log_no_details.to_dict()["details"] is None
