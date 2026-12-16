from routes.transaction_routes import transaction_bp

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # First, perform a split bill to ensure there is at least one transaction
    client.post(
        "/api/split-bill",
        json={
            "from_user_id": bob["user"]["id"],
            "to_user_id": alice["user"]["id"],
            "amount": 5,
            "description": "Get transactions test"
        },
        headers=_h(alice["token"])
    )
    
    resp = client.get(
        "/api/transactions",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    # Assert that the transaction we just created is in the list
    descriptions = [t["description"] for t in txs]
    assert "Get transactions test" in descriptions

def test_quickpay_success(client, alice, bob):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "QuickPay test"}
    )
    assert resp.status_code == 200
    assert "QuickPay sent" in resp.get_json()["message"]
    assert resp.get_json()["transaction"]["amount"] == 10.0

def test_quickpay_receiver_not_found(client, alice):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": 999999, "amount": 10, "description": "QuickPay test"}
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
            "description": "Split bill test"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert "Bill split" in resp.get_json()["message"]
    assert resp.get_json()["transaction"]["amount"] == 15.0

def test_split_bill_user_not_found(client, alice):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": 999999,
            "to_user_id": alice["user"]["id"],
            "amount": 15,
            "description": "Split bill test"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert "User not found" in resp.get_json()["error"]
