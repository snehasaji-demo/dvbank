from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is a transaction
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "get_tx_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get(
        "/api/transactions",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    assert any(tx["description"] == "get_tx_test" for tx in txs)

def test_quickpay_success(client, alice, bob):
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 10,
            "description": "QuickPay Test"
        },
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "QuickPay sent" in data["message"]
    assert data["transaction"]["amount"] == 10.0

def test_quickpay_receiver_not_found(client, alice):
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": 999999,
            "amount": 10,
            "description": "QuickPay Test"
        },
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 404
    assert "Receiver not found" in resp.get_json()["error"]

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": bob["user"]["id"],
            "to_user_id": alice["user"]["id"],
            "amount": 15,
            "description": "Split Bill Test"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "Bill split" in data["message"]
    assert data["transaction"]["amount"] == 15.0

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": 999999,
            "to_user_id": alice["user"]["id"],
            "amount": 15,
            "description": "Split Bill Test"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert "User not found" in resp.get_json()["error"]
