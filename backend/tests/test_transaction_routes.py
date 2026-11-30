import routes.transaction_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice):
    resp = client.get(
        "/api/transactions",
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)

def test_quickpay_success(client, alice, bob):
    # Use Cookie header for cookie_auth
    headers = {
        "Cookie": f"session_token={alice['token']}"
    }
    payload = {
        "to_user_id": bob["user"]["id"],
        "amount": 50.00,
        "description": "Lunch split"
    }
    resp = client.post(
        "/api/quickpay",
        json=payload,
        headers=headers
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert float(data["transaction"]["amount"]) == 50.00

def test_quickpay_receiver_not_found(client, alice):
    headers = {
        "Cookie": f"session_token={alice['token']}"
    }
    payload = {
        "to_user_id": 999999,
        "amount": 50.00
    }
    resp = client.post(
        "/api/quickpay",
        json=payload,
        headers=headers
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Receiver not found"

def test_split_bill_success(client, alice, bob):
    payload = {
        "from_user_id": bob["user"]["id"],
        "to_user_id": alice["user"]["id"],
        "amount": 25.00,
        "description": "Split bill"
    }
    resp = client.post(
        "/api/split-bill",
        json=payload,
        headers=_h(alice["token"])
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Bill split"
    assert float(data["transaction"]["amount"]) == 25.00

def test_split_bill_user_not_found(client, alice):
    payload = {
        "from_user_id": 999999,
        "to_user_id": alice["user"]["id"],
        "amount": 25.00
    }
    resp = client.post(
        "/api/split-bill",
        json=payload,
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "User not found"
