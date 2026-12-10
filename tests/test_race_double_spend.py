import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Add docs/exploits to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "docs", "exploits"))

import race_double_spend

@patch("requests.post")
def test_login(mock_post):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"token": "test_token"}
    mock_post.return_value = mock_resp
    
    token = race_double_spend.login("user", "pass")
    assert token == "test_token"
    mock_post.assert_called_once_with("http://localhost:5000/api/login", json={"username": "user", "password": "pass"})

@patch("requests.post")
def test_login_recv(mock_post):
    mock_resp_fail = MagicMock()
    mock_resp_fail.ok = False
    
    mock_resp_success = MagicMock()
    mock_resp_success.ok = True
    mock_resp_success.json.return_value = {"token": "bob_token", "user": {"id": 2}}
    
    mock_post.side_effect = [mock_resp_fail, mock_resp_success]
    
    token = race_double_spend.login_recv(2)
    assert token == "bob_token"
    assert mock_post.call_count == 2

@patch("requests.get")
def test_balance(mock_get):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"balance": 100.0}
    mock_get.return_value = mock_resp
    
    bal = race_double_spend.balance("token")
    assert bal == 100.0
    mock_get.assert_called_once_with("http://localhost:5000/api/me", headers={"Authorization": "Bearer token"})

@patch("requests.post")
def test_fire(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_post.return_value = mock_resp
    
    results = [None]
    race_double_spend.fire("token", 2, 10.0, results, 0)
    assert results[0] == 200
    mock_post.assert_called_once_with(
        "http://localhost:5000/api/transfer",
        headers={"Authorization": "Bearer token"},
        json={"to_user_id": 2, "amount": 10.0, "description": "race-0"}
    )

@patch("race_double_spend.login")
@patch("race_double_spend.login_recv")
@patch("race_double_spend.balance")
@patch("threading.Thread")
def test_main(mock_thread, mock_balance, mock_login_recv, mock_login):
    mock_login.return_value = "sender_token"
    mock_login_recv.return_value = "recv_token"
    mock_balance.side_effect = [500.0, 100.0, 400.0, 200.0]
    
    mock_t = MagicMock()
    mock_thread.return_value = mock_t
    
    with patch("sys.argv", ["race_double_spend.py", "--threads", "2"]):
        race_double_spend.main()
        
    assert mock_thread.call_count == 2
    assert mock_t.start.call_count == 2
    assert mock_t.join.call_count == 2
