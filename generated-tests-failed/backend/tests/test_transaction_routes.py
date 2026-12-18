import routes.transaction_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Set cookie for quickpay
    client.set_cookie('session_token', alice['token'])
    client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 15,
            "description": "GetTransactionsTest"
        }
    )
    
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert any(t["description"] == "GetTransactionsTest" for t in data)

def test_quickpay_success(client, alice, bob):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 10,
            "description": "QuickPay Test"
        }
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "QuickPay sent"
    assert data["transaction"]["amount"] == 10.0

def test_quickpay_unauthenticated(client, bob):
    client.set_cookie('session_token', '')
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": bob["user"]["id"],
            "amount": 10,
            "description": "QuickPay Test"
        }
    )
    assert resp.status_code == 401
    assert "Not authenticated" in resp.get_json()["error"]

def test_quickpay_receiver_not_found(client, alice):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={
            "to_user_id": 99999,
            "amount": 10,
            "description": "QuickPay Test"
        }
    )
    assert resp.status_code == 404
    assert "Receiver not found" in resp.get_json()["error"]

def test_split_bill_success(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={
            "from_user_id": bob["user"]["id"],
            "to_user_id": alice["user"]["id"],
            "amount": 20,
            "description": "Split Bill Test"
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
            "from_user_id": 99999,
            "to_user_id": alice["user"]["id"],
            "amount": 20,
            "description": "Split Bill Test"
        },
        headers=_h(alice["token"])
    )
    assert resp.status_code == 404
    assert "User not found" in resp.get_json()["error"]
