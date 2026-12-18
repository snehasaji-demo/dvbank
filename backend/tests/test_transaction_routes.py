from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Create a transaction first
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "test_get_tx"},
        headers=_h(alice["token"]),
    )
    resp = client.get(
        "/api/transactions",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["description"] == "test_get_tx"

def test_get_transactions_with_user_id(client, alice, bob):
    # Create a transaction first
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 12, "description": "test_get_tx_user"},
        headers=_h(alice["token"]),
    )
    resp = client.get(
        f"/api/transactions?user_id={alice['user']['id']}",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) >= 1
    assert any(t["description"] == "test_get_tx_user" for t in data)

def test_quickpay_success(client, alice, bob):
    resp = client.post(
        "/api/quickpay",
        data={"to_user_id": bob["user"]["id"], "amount": "15.50", "description": "QuickPay test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 15.5

def test_quickpay_receiver_not_found(client, alice):
    resp = client.post(
        "/api/quickpay",
        data={"to_user_id": 999999, "amount": "15.50", "description": "QuickPay test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": bob["user"]["id"], "to_user_id": alice["user"]["id"], "amount": "25.00", "description": "Dinner split"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert data["transaction"]["amount"] == 25.0

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": 999999, "to_user_id": alice["user"]["id"], "amount": "25.00"},
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
