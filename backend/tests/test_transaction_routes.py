from backend.routes import transaction_routes

def _h(token):
    return {"Authorization": f"Bearer {token}"}

def test_get_transactions(client, alice, bob):
    # Perform a transfer first
    client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 50, "description": "pytest_get_tx"},
        headers=_h(alice["token"]),
    )
    resp = client.get("/api/transactions", headers=_h(alice["token"]))
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    assert txs[0]["description"] == "pytest_get_tx"

def test_quickpay(client, alice, bob):
    client.set_cookie('session_token', alice["token"])
    resp = client.post("/api/quickpay", json={
        "to_user_id": bob["user"]["id"],
        "amount": 10,
        "description": "quick"
    })
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "QuickPay sent"
    assert resp.get_json()["transaction"]["description"] == "quick"

def test_split_bill(client, alice, bob):
    resp = client.post("/api/split-bill", json={
        "from_user_id": bob["user"]["id"],
        "to_user_id": alice["user"]["id"],
        "amount": 20,
        "description": "split"
    }, headers=_h(alice["token"]))
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Bill split"
    assert resp.get_json()["transaction"]["amount"] == 20.0
