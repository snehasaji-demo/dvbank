from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Make a transfer first to ensure there is at least one transaction
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "get_tx_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) >= 1
    # The transactions are ordered by created_at DESC, so the first one should be ours
    assert txs[0]["description"] == "get_tx_test"
    assert txs[0]["amount"] == 5.0

def test_get_transactions_with_user_id(client, alice, bob):
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 8, "description": "get_tx_user_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get(f"/api/transactions?user_id={alice['user']['id']}", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) >= 1
    found = [t for t in txs if t["description"] == "get_tx_user_test"]
    assert len(found) == 1
    assert found[0]["amount"] == 8.0

def test_quickpay_success(client, alice, bob):
    headers = {"Cookie": f"session_token={alice['token']}"}
    payload = {
        "to_user_id": bob["user"]["id"],
        "amount": 15.50,
        "description": "QuickPay test"
    }
    resp = client.post("/api/quickpay", json=payload, headers=headers)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 15.50

def test_quickpay_receiver_not_found(client, alice):
    headers = {"Cookie": f"session_token={alice['token']}"}
    payload = {
        "to_user_id": 999999,
        "amount": 10.00
    }
    resp = client.post("/api/quickpay", json=payload, headers=headers)
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill_success(client, alice, bob):
    payload = {
        "from_user_id": bob["user"]["id"],
        "to_user_id": alice["user"]["id"],
        "amount": 25.00,
        "description": "Dinner split"
    }
    resp = client.post("/api/split-bill", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["amount"] == 25.00

def test_split_bill_user_not_found(client, alice):
    payload = {
        "from_user_id": 999999,
        "to_user_id": alice["user"]["id"],
        "amount": 25.00
    }
    resp = client.post("/api/split-bill", json=payload, headers=_h(alice["token"]))
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
