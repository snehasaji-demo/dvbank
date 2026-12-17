from models import db, User, Transaction, LoginAttempt
from datetime import datetime
from decimal import Decimal

def test_user_password_hashing(app):
    with app.app_context():
        user = User(username="test_user", email="test@example.com")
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
            balance=Decimal("123.45"),
            role="user",
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            last_login=datetime(2023, 1, 2, 12, 0, 0)
        )
        d = user.to_dict()
        assert d["username"] == "dict_user"
        assert d["email"] == "dict@example.com"
        assert d["balance"] == 123.45
        assert d["role"] == "user"
        assert d["created_at"] == "2023-01-01T12:00:00"
        assert d["last_login"] == "2023-01-02T12:00:00"

def test_transaction_to_dict(app):
    with app.app_context():
        tx = Transaction(
            sender_id=1,
            receiver_id=2,
            amount=Decimal("50.00"),
            description="Test payment",
            status="completed",
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            completed_at=datetime(2023, 1, 1, 12, 5, 0)
        )
        d = tx.to_dict()
        assert d["sender_id"] == 1
        assert d["receiver_id"] == 2
        assert d["amount"] == 50.00
        assert d["description"] == "Test payment"
        assert d["status"] == "completed"
        assert d["created_at"] == "2023-01-01T12:00:00"
        assert d["completed_at"] == "2023-01-01T12:05:00"

def test_login_attempt(app):
    with app.app_context():
        attempt = LoginAttempt(
            user_id=1,
            username="attempt_user",
            ip_address="127.0.0.1",
            user_agent="Mozilla/5.0",
            success=True
        )
        assert attempt.user_id == 1
        assert attempt.username == "attempt_user"
        assert attempt.ip_address == "127.0.0.1"
        assert attempt.user_agent == "Mozilla/5.0"
        assert attempt.success is True
