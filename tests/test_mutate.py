import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Add eval to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval"))

import mutate

def test_apply_mutations():
    text = "app.config['SECRET_KEY'] = 'supersecret'"
    res = mutate.apply_mutations("backend/app.py", text)
    assert "ch4ng3me-d3v-s3cr3t" in res

def test_is_backend_py():
    assert mutate.is_backend_py("backend/app.py") is True
    assert mutate.is_backend_py("frontend/index.js") is False

@patch("os.path.isdir")
@patch("subprocess.run")
@patch("shutil.copytree")
@patch("os.walk")
@patch("mutate._read")
@patch("mutate._write")
@patch("shutil.rmtree")
@patch("os.path.exists")
def test_build_mutated(mock_exists, mock_rmtree, mock_write, mock_read, mock_walk, mock_copytree, mock_run, mock_isdir):
    mock_isdir.return_value = True
    mock_exists.return_value = True
    mock_walk.return_value = [
        ("/tmp/mutated/backend", [], ["app.py"])
    ]
    mock_read.return_value = "app.config['SECRET_KEY'] = 'supersecret'"
    
    with patch("mutate.MUT", "/tmp/mutated"):
        mutate.build_mutated()
    mock_rmtree.assert_called_once()
    mock_copytree.assert_called_once()
    mock_write.assert_called_once()
    assert "ch4ng3me-d3v-s3cr3t" in mock_write.call_args[0][1]

@patch("json.load")
@patch("builtins.open")
@patch("mutate._read")
def test_build_manifest(mock_read, mock_open, mock_json_load):
    mock_json_load.return_value = {
        "vulnerabilities": [
            {
                "id": "csrf-quickpay",
                "file": "backend/routes/transaction_routes.py",
                "line": 10,
                "line_range": [8, 12],
                "route": "/api/quickpay"
            }
        ]
    }
    mock_read.side_effect = [
        "line1\nline2\nline3\nline4\nline5\nline6\nline7\nline8\nline9\n@transaction_bp.route('/api/quickpay'",
        "\n\n\n\n\nline1\nline2\nline3\nline4\nline5\nline6\nline7\nline8\nline9\n@transaction_bp.route('/api/fastpay'"
    ]
    
    manifest, gt, line_changed, route_changed, unfound = mutate.build_manifest()
    assert "csrf-quickpay" in manifest
    assert manifest["csrf-quickpay"]["route"] == "/api/fastpay"
    assert manifest["csrf-quickpay"]["line"] == 15

@patch("subprocess.run")
@patch("os.walk")
def test_validate(mock_walk, mock_run):
    mock_walk.return_value = [
        ("/tmp/mutated/backend", [], ["app.py"])
    ]
    mock_res = MagicMock()
    mock_res.returncode = 0
    mock_run.return_value = mock_res
    
    gt = [{"id": "csrf-quickpay"}]
    manifest = {"csrf-quickpay": {}}
    
    assert mutate.validate(manifest, gt) is True

@patch("mutate.build_mutated")
@patch("mutate.build_manifest")
@patch("mutate.validate")
@patch("mutate._remove_pycache")
def test_main(mock_remove, mock_validate, mock_build_manifest, mock_build_mutated):
    mock_build_manifest.return_value = ({}, [], 0, 0, 0)
    mock_validate.return_value = True
    
    assert mutate.main() == 0
