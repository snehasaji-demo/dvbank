import pytest
from decimal import Decimal
from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is a transaction
    transfer_payload = {
        "to_user_id": bob["user"]["id"],
        "amount": 10,
        "description": "GetTransactionsTest"
    }
    client.post("/api/transfer", json=transfer_payload, headers=_h(alice["token"]))

    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    descriptions = [t["description"] for t in data]
    assert "GetTransactionsTest" in descriptions

def test_quickpay(client, alice, bob):
    client.set_cookie('session_token', alice['token'])
    payload = {
        "to_user_id": bob["user"]["id"],
        "amount": 15,
        "description": "QuickPay test"
    }
    resp = client.post("/api/quickpay", json=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert float(data["transaction"]["amount"]) == 15.0

def test_quickpay_receiver_not_found(client, alice):
    client.set_cookie('session_token', alice['token'])
    payload = {
        "to_user_id": 999999,
        "amount": 15,
        "description": "QuickPay test"
    }
    resp = client.post("/api/quickpay", json=payload)
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill(client, alice, bob):
    payload = {
        "from_user_id": bob["user"]["id"],
        "to_user_id": alice["user"]["id"],
        "amount": 20,
        "description": "Dinner split"
    }
    resp = client.post("/api/split-bill", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert float(data["transaction"]["amount"]) == 20.0

def test_split_bill_user_not_found(client, alice):
    payload = {
        "from_user_id": 999999,
        "to_user_id": alice["user"]["id"],
        "amount": 20,
        "description": "Dinner split"
    }
    resp = client.post("/api/split-bill", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
