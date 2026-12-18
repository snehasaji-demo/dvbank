import sys
import os
from unittest.mock import patch, MagicMock

# Add docs/exploits to sys.path so we can import jwt_forge and race_double_spend
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../docs/exploits")))
import jwt_forge
import race_double_spend

# ==========================================
# Tests for jwt_forge.py
# ==========================================

def test_b64url():
    assert jwt_forge.b64url(b"hello") == "aGVsbG8"
    assert jwt_forge.b64url(b"") == ""

def test_forge():
    token = jwt_forge.forge(1)
    assert token is not None
    assert token.endswith(".")
    parts = token.split(".")
    assert len(parts) == 3
    assert parts[2] == "" # empty signature for none alg

@patch("urllib.request.urlopen")
@patch("sys.argv", ["jwt_forge.py", "--print-only"])
def test_main_print_only(mock_urlopen):
    jwt_forge.main()
    mock_urlopen.assert_not_called()

@patch("urllib.request.urlopen")
@patch("sys.argv", ["jwt_forge.py", "--target", "http://test-target", "--user-id", "2"])
def test_main_with_request(mock_urlopen):
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.read.return_value = b"success"
    mock_urlopen.return_value.__enter__.return_value = mock_response

    jwt_forge.main()
    mock_urlopen.assert_called_once()
    args, kwargs = mock_urlopen.call_args
    req = args[0]
    assert req.full_url == "http://test-target/api/me"
    assert req.headers["Authorization"] is not None


# ==========================================
# Tests for race_double_spend.py
# ==========================================

@patch("requests.post")
def test_login_recv(mock_post):
    # Mock successful login for user_id 2
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = {"token": "token_bob", "user": {"id": 2}}
    mock_post.return_value = mock_resp

    token = race_double_spend.login_recv(2)
    assert token == "token_bob"

@patch("requests.get")
def test_balance(mock_get):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"balance": 500.0}
    mock_get.return_value = mock_resp

    bal = race_double_spend.balance("some_token")
    assert bal == 500.0

@patch("requests.post")
def test_fire(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_post.return_value = mock_resp

    results = [None]
    race_double_spend.fire("token", 2, 100.0, results, 0)
    assert results[0] == 200

@patch("requests.post")
@patch("requests.get")
@patch("sys.argv", ["race_double_spend.py", "--threads", "2"])
def test_race_main(mock_get, mock_post):
    # Mock login
    mock_login_resp = MagicMock()
    mock_login_resp.ok = True
    mock_login_resp.json.return_value = {"token": "token_alice", "user": {"id": 1}}
    
    # Mock login_recv
    mock_recv_resp = MagicMock()
    mock_recv_resp.ok = True
    mock_recv_resp.json.return_value = {"token": "token_bob", "user": {"id": 2}}
    
    mock_post.side_effect = [mock_login_resp, mock_recv_resp, MagicMock(status_code=200), MagicMock(status_code=200)]

    # Mock balance
    mock_bal_resp = MagicMock()
    mock_bal_resp.json.return_value = {"balance": 1000.0}
    mock_get.return_value = mock_bal_resp

    race_double_spend.main()
    assert mock_post.call_count >= 2
