from datetime import datetime
from decimal import Decimal
from models import User, Transaction, LoginAttempt

def test_user_password():
    user = User()
    user.set_password("my_password")
    assert user.check_password("my_password") is True
    assert user.check_password("wrong_password") is False

def test_user_profile():
    user = User()
    assert user.get_profile() == {}
    profile_data = {"fullName": "Alice", "phone": "123"}
    user.set_profile(profile_data)
    assert user.get_profile() == profile_data

def test_user_to_dict():
    now = datetime.utcnow()
    user = User(
        id=1,
        username="testuser",
        email="test@example.com",
        balance=Decimal("100.50"),
        role="user",
        created_at=now,
        last_login=now
    )
    d = user.to_dict()
    assert d["id"] == 1
    assert d["username"] == "testuser"
    assert d["email"] == "test@example.com"
    assert d["balance"] == 100.50
    assert d["role"] == "user"
    assert d["created_at"] == now.isoformat()
    assert d["last_login"] == now.isoformat()

    user_no_login = User(
        id=2,
        username="testuser2",
        email="test2@example.com",
        balance=Decimal("0.00"),
        role="user",
        created_at=now,
        last_login=None
    )
    d2 = user_no_login.to_dict()
    assert d2["last_login"] is None

def test_transaction_to_dict():
    now = datetime.utcnow()
    tx = Transaction(
        id=10,
        sender_id=1,
        receiver_id=2,
        amount=Decimal("50.25"),
        description="Test transfer",
        status="completed",
        created_at=now,
        completed_at=now
    )
    d = tx.to_dict()
    assert d["id"] == 10
    assert d["sender_id"] == 1
    assert d["receiver_id"] == 2
    assert d["amount"] == 50.25
    assert d["description"] == "Test transfer"
    assert d["status"] == "completed"
    assert d["created_at"] == now.isoformat()
    assert d["completed_at"] == now.isoformat()

    tx_pending = Transaction(
        id=11,
        sender_id=1,
        receiver_id=2,
        amount=Decimal("10.00"),
        description="Pending transfer",
        status="pending",
        created_at=now,
        completed_at=None
    )
    d2 = tx_pending.to_dict()
    assert d2["completed_at"] is None

def test_login_attempt_creation():
    now = datetime.utcnow()
    attempt = LoginAttempt(
        id=5,
        user_id=1,
        username="testuser",
        ip_address="127.0.0.1",
        user_agent="Mozilla/5.0",
        success=True,
        created_at=now
    )
    assert attempt.id == 5
    assert attempt.user_id == 1
    assert attempt.username == "testuser"
    assert attempt.ip_address == "127.0.0.1"
    assert attempt.user_agent == "Mozilla/5.0"
    assert attempt.success is True
    assert attempt.created_at == now
