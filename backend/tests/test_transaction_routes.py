from routes import transaction_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "get_tx_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert any(t["description"] == "get_tx_test" for t in data)

def test_get_transactions_specific_user(client, alice, bob):
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "specific_user_test"},
        headers=_h(alice["token"]),
    )
    resp = client.get(f"/api/transactions?user_id={bob['user']['id']}", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert any(t["description"] == "specific_user_test" for t in data)

def test_quickpay_success(client, alice, bob):
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "QP test"},
        headers={"Cookie": f"session_token={alice['token']}"}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 10.0

def test_quickpay_receiver_not_found(client, alice):
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": 999999, "amount": 10, "description": "QP test"},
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
            "description": "Split bill test"
        },
        headers=_h(alice["token"])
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
            "amount": 20
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
