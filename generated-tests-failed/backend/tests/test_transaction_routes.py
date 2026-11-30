def test_get_transactions(client, alice):
    resp = client.get("/api/transactions", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)

def test_quickpay(client, alice, bob):
    client.set_cookie('session_token', alice['token'])
    resp = client.post(
        "/api/quickpay",
        json={"to_user_id": bob["user"]["id"], "amount": 10, "description": "QuickPay test"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "QuickPay sent"

def test_split_bill(client, alice, bob):
    resp = client.post(
        "/api/split-bill",
        json={"from_user_id": bob["user"]["id"], "to_user_id": alice["user"]["id"], "amount": 20, "description": "Split bill test"},
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Bill split"

def test_get_transaction_by_id(client, alice, bob):
    transfer_resp = client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "test transfer"},
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    tx_id = transfer_resp.get_json()["transaction"]["id"]
    
    resp = client.get(f"/api/transactions/{tx_id}", headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()["id"] == tx_id

def test_transaction_receipt(client, alice, bob):
    transfer_resp = client.post(
        "/api/transfer",
        json={"to_user_id": bob["user"]["id"], "amount": 5, "description": "test transfer"},
        headers={"Authorization": f"Bearer {alice['token']}"}
    )
    tx_id = transfer_resp.get_json()["transaction"]["id"]
    
    resp = client.get(f"/api/transactions/{tx_id}/receipt")
    assert resp.status_code == 200
    assert "DVBank Payment Receipt" in resp.text
