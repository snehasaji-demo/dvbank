from routes.transaction_routes import transaction_bp
from models import db, User, Transaction
from decimal import Decimal

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice):
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    # Ensure we can parse the list items
    for tx in data:
        assert "amount" in tx
        assert "description" in tx

def test_get_transaction_not_found(client, alice):
    resp = client.get("/api/transactions/999999", headers=_h(alice["token"]))
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Transaction not found"

def test_get_transaction_unauthorized(client, alice, bob):
    from datetime import datetime
    tx = Transaction(
        sender_id=bob["user"]["id"],
        receiver_id=bob["user"]["id"],
        amount=Decimal("10.00"),
        description="private",
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.session.add(tx)
    db.session.commit()

    resp = client.get(f"/api/transactions/{tx.id}", headers=_h(alice["token"]))
    assert resp.status_code == 403
    assert resp.get_json()["error"] == "Unauthorized"

def test_get_transaction_success(client, alice, bob):
    from datetime import datetime
    tx = Transaction(
        sender_id=alice["user"]["id"],
        receiver_id=bob["user"]["id"],
        amount=Decimal("15.00"),
        description="shared",
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.session.add(tx)
    db.session.commit()

    resp = client.get(f"/api/transactions/{tx.id}", headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["amount"] == 15.0
    assert resp.get_json()["description"] == "shared"

def test_search_transactions(client, alice, bob):
    from datetime import datetime
    tx = Transaction(
        sender_id=alice["user"]["id"],
        receiver_id=bob["user"]["id"],
        amount=Decimal("15.00"),
        description="unique_search_term",
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.session.add(tx)
    db.session.commit()

    resp = client.get("/api/transactions/search?description=unique_search_term", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert data[0]["description"] == "unique_search_term"

def test_quickpay_success(client, alice, bob):
    client.set_cookie("session_token", alice["token"])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 20, "description": "QP Test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "QuickPay sent"
    assert resp.get_json()["transaction"]["amount"] == 20.0

def test_quickpay_receiver_not_found(client, alice):
    client.set_cookie("session_token", alice["token"])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": 999999, "amount": 20, "description": "QP Test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_transaction_receipt_success(client, alice, bob):
    from datetime import datetime
    tx = Transaction(
        sender_id=alice["user"]["id"],
        receiver_id=bob["user"]["id"],
        amount=Decimal("5.00"),
        description="Receipt Memo",
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.session.add(tx)
    db.session.commit()

    resp = client.get(f"/api/transactions/{tx.id}/receipt")
    assert resp.status_code == 200
    assert "Receipt Memo" in resp.get_data(as_text=True)
    assert "DVBank Payment Receipt" in resp.get_data(as_text=True)

def test_transaction_receipt_not_found(client):
    resp = client.get("/api/transactions/999999/receipt")
    assert resp.status_code == 404
    assert "Receipt not found" in resp.get_data(as_text=True)

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": bob["user"]["id"], "to_user_id": alice["user"]["id"], "amount": 30},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Bill split"
    assert resp.get_json()["transaction"]["amount"] == 30.0

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": 999999, "to_user_id": alice["user"]["id"], "amount": 30},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
