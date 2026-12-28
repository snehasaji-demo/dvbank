from routes import transaction_routes
from models import db, Transaction
from decimal import Decimal
from datetime import datetime

def _h(token):
    return {"Authorization": f"Bearer {token}"}


def test_get_transactions(client, alice, bob):
    # Directly insert a transaction into the database
    transaction = Transaction(
        sender_id=alice["user"]["id"],
        receiver_id=bob["user"]["id"],
        amount=Decimal("5.00"),
        description="Get transactions test memo",
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.session.add(transaction)
    db.session.commit()

    # Now retrieve transactions
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    # Assert on specific fields of the transaction
    assert data[0]["description"] == "Get transactions test memo"
    assert data[0]["amount"] == 5.0


def test_quickpay(client, alice, bob):
    # Set the session_token cookie via Cookie header
    headers = {"Cookie": f"session_token={alice['token']}"}
    payload = {
        "to_user_id": bob["user"]["id"],
        "amount": 10,
        "description": "QuickPay test"
    }
    resp = client.post("/api/quickpay", json=payload, headers=headers)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 10.0
    assert data["transaction"]["description"] == "QuickPay test"


def test_split_bill(client, alice, bob):
    payload = {
        "from_user_id": bob["user"]["id"],
        "to_user_id": alice["user"]["id"],
        "amount": 15,
        "description": "Split bill test"
    }
    resp = client.post("/api/split-bill", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["amount"] == 15.0
    assert data["transaction"]["description"] == "Split bill test"
