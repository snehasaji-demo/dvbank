import pytest
from decimal import Decimal
from datetime import datetime
from models import User, Transaction, LoginAttempt

def test_user_password_hashing():
    user = User(username="test_user")
    user.set_password("my_password")
    assert user.password_hash is not None
    assert user.check_password("my_password") is True
    assert user.check_password("wrong_password") is False

def test_user_profile():
    user = User(username="test_user")
    # Test empty profile
    assert user.get_profile() == {}
    
    # Test setting and getting profile
    profile_data = {"fullName": "Test User", "phone": "123-456"}
    user.set_profile(profile_data)
    assert user.get_profile() == profile_data

def test_transaction_to_dict():
    t = Transaction(
        sender_id=1,
        receiver_id=2,
        amount=Decimal("100.50"),
        description="Test transaction",
        status="completed",
        created_at=datetime(2023, 1, 1, 12, 0, 0),
        completed_at=datetime(2023, 1, 1, 12, 5, 0)
    )
    d = t.to_dict()
    assert d["sender_id"] == 1
    assert d["receiver_id"] == 2
    assert d["amount"] == 100.50
    assert d["description"] == "Test transaction"
    assert d["status"] == "completed"
    assert d["created_at"] == "2023-01-01T12:00:00"
    assert d["completed_at"] == "2023-01-01T12:05:00"

def test_login_attempt_creation():
    attempt = LoginAttempt(
        user_id=1,
        username="test_user",
        ip_address="127.0.0.1",
        user_agent="Mozilla",
        success=True
    )
    assert attempt.user_id == 1
    assert attempt.username == "test_user"
    assert attempt.ip_address == "127.0.0.1"
    assert attempt.user_agent == "Mozilla"
    assert attempt.success is True
