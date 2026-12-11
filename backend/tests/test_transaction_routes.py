import backend.routes.transaction_routes

def test_get_transactions(client, alice, bob):
    # Perform a transfer first to ensure there is at least one transaction
    client.post('/api/transfer', json={
        'to_user_id': bob['user']['id'],
        'amount': 5,
        'description': 'get_transactions_test'
    }, headers={"Authorization": f"Bearer {alice['token']}"})
    
    resp = client.get('/api/transactions', headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    txs = resp.get_json()
    assert len(txs) > 0
    assert txs[0]['description'] == 'get_transactions_test'

def test_quickpay(client, alice, bob):
    resp = client.post('/api/quickpay', json={
        'to_user_id': bob['user']['id'],
        'amount': 10,
        'description': 'QuickPay test'
    }, headers={'Cookie': f'session_token={alice["token"]}'})
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'QuickPay sent'

def test_split_bill(client, alice, bob):
    resp = client.post('/api/split-bill', json={
        'from_user_id': bob['user']['id'],
        'to_user_id': alice['user']['id'],
        'amount': 15,
        'description': 'Split bill test'
    }, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'Bill split'
