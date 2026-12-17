import pytest
from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Create a transaction first
    client.set_cookie('session_token', alice['token'])
    client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "GetTxTest"}
    )
    
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    # Find our transaction
    found = any(tx["description"] == "GetTxTest" for tx in txs)
    assert found is True

def test_quickpay_success(client, alice, bob):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "QP"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "QuickPay sent"

def test_quickpay_receiver_not_found(client, alice):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": 999999, "amount": 10, "description": "QP"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": bob["user"]["id"], "to_user_id": alice["user"]["id"], "amount": 15},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Bill split"

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": 999999, "to_user_id": alice["user"]["id"], "amount": 15},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
