import backend.routes.auth_routes

def test_logout(client, alice):
    resp = client.post('/api/logout', headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'Logged out successfully'

def test_get_profile(client, alice):
    resp = client.get('/api/profile', headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'email' in data
    assert data['fullName'] == 'alice_t'

def test_update_profile(client, alice):
    resp = client.put('/api/profile', json={
        'email': 'alice_new@example.com',
        'fullName': 'Alice Tester',
        'phone': '123456',
        'address': '123 St'
    }, headers={"Authorization": f"Bearer {alice['token']}"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['profile']['fullName'] == 'Alice Tester'
    assert data['profile']['email'] == 'alice_new@example.com'

def test_update_password(client):
    # Register temp user to avoid side effects
    client.post('/api/register', json={'username': 'temp_pwd_user', 'password': 'oldpassword'})
    login_resp = client.post('/api/login', json={'username': 'temp_pwd_user', 'password': 'oldpassword'})
    temp_user = login_resp.get_json()
    
    resp = client.post('/api/update-password', json={
        'user_id': temp_user['user']['id'],
        'new_password': 'newpassword123'
    }, headers={"Authorization": f"Bearer {temp_user['token']}"})
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'Password updated'
    
    # Verify login with new password
    login_resp2 = client.post('/api/login', json={'username': 'temp_pwd_user', 'password': 'newpassword123'})
    assert login_resp2.status_code == 200
    assert 'token' in login_resp2.get_json()

def test_forgot_password(client):
    resp = client.post('/api/forgot-password', json={'username': 'alice_t'})
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'reset_link' in data
    assert 'debug_token' in data

def test_reset_password(client):
    client.post('/api/register', json={'username': 'temp_reset_user', 'password': 'oldpassword'})
    resp_forgot = client.post('/api/forgot-password', json={'username': 'temp_reset_user'})
    token = resp_forgot.get_json()['debug_token']
    
    resp_reset = client.post('/api/reset-password', json={
        'username': 'temp_reset_user',
        'token': token,
        'new_password': 'newpassword123'
    })
    assert resp_reset.status_code == 200
    assert resp_reset.get_json()['message'] == 'Password has been reset'
    
    # Verify login with new password
    login_resp = client.post('/api/login', json={'username': 'temp_reset_user', 'password': 'newpassword123'})
    assert login_resp.status_code == 200
    assert 'token' in login_resp.get_json()
