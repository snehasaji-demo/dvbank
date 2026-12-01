from routes import transaction_routes

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is a transaction
    client.post(
        "/api/transfer",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 5,
            "description": "Transfer for list test"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    resp = client.get(
        "/api/transactions",
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    assert txs[0]["description"] == "Transfer for list test"

def test_quickpay_success(client, alice, bob):
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 10,
            "description": "QP test"
        },
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 10.0

def test_quickpay_receiver_not_found(client, alice):
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": 999999,
            "amount": 10,
            "description": "QP test"
        },
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": bob["user"]["id"],
            "to_user_id": alice["user"]["id"],
            "amount": 20,
            "description": "Split test"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["amount"] == 20.0

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": 999999,
            "to_user_id": alice["user"]["id"],
            "amount": 20,
            "description": "Split test"
        },
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
