import pytest
from backend.routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is a transaction
    transfer_resp = client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "UniqueTransferDesc"},
        headers=_h(alice["token"]),
    )
    assert transfer_resp.status_code == 200

    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert isinstance(txs, list)
    assert len(txs) > 0
    descriptions = [t["description"] for t in txs]
    assert "UniqueTransferDesc" in descriptions

def test_quickpay(client, alice, bob):
    # Set the session_token cookie for cookie_auth
    client.set_cookie('localhost', 'session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 15,
            "description": "QuickPay test"
        }
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 15.0

def test_split_bill(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": bob["user"]["id"],
            "to_user_id": alice["user"]["id"],
            "amount": 25,
            "description": "Split lunch"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["amount"] == 25.0
