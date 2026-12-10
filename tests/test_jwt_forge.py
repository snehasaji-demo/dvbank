import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Add docs/exploits to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "docs", "exploits"))

import jwt_forge

def test_b64url():
    res = jwt_forge.b64url(b"hello")
    assert res == "aGVsbG8"

def test_forge():
    token = jwt_forge.forge(1)
    assert token.startswith("eyJhbGciOiAibm9uZSIsICJ0eXAiOiAiSldUIn0")
    assert token.endswith(".")

@patch("urllib.request.urlopen")
@patch("urllib.request.Request")
def test_main(mock_request, mock_urlopen):
    # Mock urlopen response
    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_resp.read.return_value = b"success"
    mock_urlopen.return_value.__enter__.return_value = mock_resp

    # Test main with --print-only
    with patch("sys.argv", ["jwt_forge.py", "--print-only"]):
        jwt_forge.main()
    mock_urlopen.assert_not_called()

    # Test main with target
    with patch("sys.argv", ["jwt_forge.py", "--target", "http://test-target"]):
        jwt_forge.main()
    mock_request.assert_called_once()
    assert mock_request.call_args[0][0] == "http://test-target/api/me"
    mock_urlopen.assert_called_once()
