from routes import transaction_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is a transaction
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "get_tx_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    assert any(tx["description"] == "get_tx_test" for tx in txs)

def test_quickpay(client, alice, bob):
    # Quickpay uses cookie auth
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "QP test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["description"] == "QP test"

def test_split_bill(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": bob["user"]["id"], "to_user_id": alice["user"]["id"], "amount": 15, "description": "Split test"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["description"] == "Split test"
