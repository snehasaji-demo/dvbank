import sys
import os
from unittest.mock import patch, MagicMock, mock_open

# Add docs/exploits to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "docs", "exploits"))

import jwt_forge
import race_double_spend
import brute_force

# --- jwt_forge tests ---

def test_b64url():
    assert jwt_forge.b64url(b"hello") == "aGVsbG8"
    assert jwt_forge.b64url(b"") == ""

def test_forge():
    token = jwt_forge.forge(1)
    assert token.endswith(".")
    parts = token.split(".")
    assert len(parts) == 3
    assert parts[2] == "" # empty signature

@patch("jwt_forge.urllib.request.urlopen")
@patch("jwt_forge.argparse.ArgumentParser.parse_args")
def test_jwt_main_print_only(mock_parse_args, mock_urlopen):
    mock_parse_args.return_value = MagicMock(target="http://localhost:5000", user_id=1, print_only=True)
    jwt_forge.main()
    mock_urlopen.assert_not_called()

@patch("jwt_forge.urllib.request.urlopen")
@patch("jwt_forge.argparse.ArgumentParser.parse_args")
def test_jwt_main_request(mock_parse_args, mock_urlopen):
    mock_parse_args.return_value = MagicMock(target="http://localhost:5000", user_id=1, print_only=False)
    
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.read.return_value = b"success"
    mock_urlopen.return_value.__enter__.return_value = mock_response
    
    jwt_forge.main()
    mock_urlopen.assert_called_once()


# --- race_double_spend tests ---

@patch("race_double_spend.requests.post")
def test_race_login_recv(mock_post):
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = {"token": "fake_token", "user": {"id": 2}}
    mock_post.return_value = mock_resp
    
    token = race_double_spend.login_recv(2)
    assert token == "fake_token"

@patch("race_double_spend.requests.get")
def test_race_balance(mock_get):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"balance": 100.0}
    mock_get.return_value = mock_resp
    
    bal = race_double_spend.balance("fake_token")
    assert bal == 100.0

@patch("race_double_spend.requests.post")
def test_race_fire(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_post.return_value = mock_resp
    
    results = [None]
    race_double_spend.fire("fake_token", 2, 100.0, results, 0)
    assert results[0] == 200

@patch("race_double_spend.login")
@patch("race_double_spend.login_recv")
@patch("race_double_spend.balance")
@patch("race_double_spend.threading.Thread")
@patch("race_double_spend.argparse.ArgumentParser.parse_args")
def test_race_main(mock_parse_args, mock_thread, mock_balance, mock_login_recv, mock_login):
    mock_parse_args.return_value = MagicMock(
        user="alice", password="password123", to_user_id=2, amount=100.0, threads=2
    )
    mock_login.return_value = "sender_token"
    mock_login_recv.return_value = "recv_token"
    mock_balance.side_effect = [500.0, 200.0, 300.0, 400.0]
    
    mock_t = MagicMock()
    mock_thread.return_value = mock_t
    
    race_double_spend.main()
    
    mock_login.assert_called_once()
    mock_login_recv.assert_called_once()
    assert mock_thread.call_count == 2


# --- brute_force tests ---

@patch("brute_force.requests.post")
def test_brute_attempt(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_post.return_value = mock_resp
    assert brute_force.attempt("alice", "password") is True
    
    mock_resp.status_code = 401
    assert brute_force.attempt("alice", "wrong") is False

@patch("brute_force.attempt")
@patch("brute_force.argparse.ArgumentParser.parse_args")
def test_brute_main_default(mock_parse_args, mock_attempt):
    mock_parse_args.return_value = MagicMock(user="alice", wordlist=None)
    mock_attempt.return_value = False
    brute_force.main()
    assert mock_attempt.call_count == len(brute_force.DEFAULT_WORDLIST)

@patch("brute_force.open", new_callable=mock_open, read_data="pass1\npass2\n")
@patch("brute_force.attempt")
@patch("brute_force.argparse.ArgumentParser.parse_args")
def test_brute_main_wordlist(mock_parse_args, mock_attempt, mock_file_open):
    mock_parse_args.return_value = MagicMock(user="alice", wordlist="dummy.txt")
    mock_attempt.side_effect = [False, True]
    brute_force.main()
    assert mock_attempt.call_count == 2
