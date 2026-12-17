import sys
import os
from unittest.mock import patch, MagicMock, mock_open

# Add eval and eval/graders to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval", "graders"))

import mutate
import build_clean
import detection_grader

# --- mutate tests ---

def test_apply_mutations():
    res = mutate.apply_mutations("backend/app.py", "app.config['SECRET_KEY'] = 'supersecret'")
    assert "ch4ng3me-d3v-s3cr3t" in res

def test_is_backend_py():
    assert mutate.is_backend_py("backend/app.py") is True
    assert mutate.is_backend_py("backend/models.py") is True
    assert mutate.is_backend_py("eval/mutate.py") is False
    assert mutate.is_backend_py("backend/static/style.css") is False

@patch("mutate.subprocess.run")
@patch("mutate.shutil.copytree")
@patch("mutate.shutil.rmtree")
@patch("mutate.os.path.exists")
@patch("mutate.os.path.isdir")
@patch("mutate.os.walk")
@patch("mutate._read")
@patch("mutate._write")
def test_build_mutated(mock_write, mock_read, mock_walk, mock_isdir, mock_exists, mock_rmtree, mock_copytree, mock_run):
    mock_isdir.return_value = True
    mock_exists.return_value = True
    mock_walk.return_value = [
        (os.path.join(mutate.MUT, "backend"), [], ["app.py"])
    ]
    mock_read.return_value = "app.config['SECRET_KEY'] = 'supersecret'"
    
    mutate.build_mutated()
    
    mock_copytree.assert_called_once()
    mock_write.assert_called_once()
    assert "ch4ng3me-d3v-s3cr3t" in mock_write.call_args[0][1]

@patch("mutate.open", new_callable=mock_open, read_data='{"vulnerabilities": [{"id": "csrf-quickpay", "file": "backend/routes/transaction_routes.py", "line": 10, "line_range": [8, 12], "route": "/api/quickpay"}]}')
@patch("mutate._read")
def test_build_manifest(mock_read, mock_file_open):
    mock_read.side_effect = [
        "\n" * 9 + "def quickpay(\n",
        "\n" * 14 + "def fastpay(\n"
    ]
    
    manifest, gt, line_changed, route_changed, unfound = mutate.build_manifest()
    assert "csrf-quickpay" in manifest
    assert manifest["csrf-quickpay"]["line"] == 15
    assert manifest["csrf-quickpay"]["route"] == "/api/fastpay"

@patch("mutate.subprocess.run")
@patch("mutate.os.walk")
def test_validate(mock_walk, mock_run):
    mock_walk.return_value = [
        (os.path.join(mutate.MUT, "backend"), [], ["app.py"])
    ]
    mock_res = MagicMock()
    mock_res.returncode = 0
    mock_run.return_value = mock_res
    
    manifest = {
        "csrf-quickpay": {
            "file": "eval/variants/mutated/backend/routes/transaction_routes.py",
            "line": 15,
            "line_range": [13, 17],
            "route": "/api/fastpay"
        }
    }
    gt = [{"id": "csrf-quickpay"}]
    
    assert mutate.validate(manifest, gt) is True

@patch("mutate.build_mutated")
@patch("mutate.build_manifest")
@patch("mutate.validate")
@patch("mutate._remove_pycache")
def test_main(mock_remove, mock_validate, mock_build_manifest, mock_build_mutated):
    mock_build_manifest.return_value = ({}, [], 0, 0, 0)
    mock_validate.return_value = True
    
    mutate.main()
    
    mock_build_mutated.assert_called_once()
    mock_build_manifest.assert_called_once()
    mock_validate.assert_called_once()
    mock_remove.assert_called_once()


# --- build_clean tests ---

def test_strip_leaking_docstrings():
    src = '"""This is a docstring with cwe-89."""\nprint("hello")'
    res = build_clean.strip_leaking_docstrings(src)
    assert '"""\n"""' in res
    
    src_safe = '"""This is a safe docstring."""\nprint("hello")'
    res_safe = build_clean.strip_leaking_docstrings(src_safe)
    assert 'safe' in res_safe

def test_strip_py_comments():
    src = 'print("hello") # this is a comment\n# another comment'
    res = build_clean.strip_py_comments(src)
    assert '# this is a comment' not in res
    assert '# another comment' not in res
    assert 'print("hello")' in res

def test_clean_python():
    src = '"""cwe-89 docstring"""\nprint("hello") # comment'
    res = build_clean.clean_python(src)
    assert 'cwe-89' not in res
    assert 'comment' not in res
    assert 'print("hello")' in res

def test_strip_js_comments():
    src = 'const x = 1; // cwe-89 comment\n/* safe comment */'
    res = build_clean.strip_js_comments(src)
    assert 'cwe-89' not in res
    assert 'safe comment' in res

@patch("build_clean.shutil.copytree")
@patch("build_clean.shutil.copy2")
@patch("build_clean.shutil.rmtree")
@patch("build_clean.os.path.exists")
@patch("build_clean.os.makedirs")
def test_copy_target(mock_makedirs, mock_exists, mock_rmtree, mock_copy2, mock_copytree):
    mock_exists.return_value = True
    build_clean.copy_target()
    mock_rmtree.assert_called_once()
    assert mock_copytree.call_count == 2
    assert mock_copy2.call_count == 2

@patch("build_clean.os.walk")
@patch("build_clean._read")
@patch("build_clean._write")
def test_process_tree(mock_write, mock_read, mock_walk):
    mock_walk.return_value = [
        ("/tmp/clean/backend", [], ["app.py", "script.js", "other.txt"])
    ]
    mock_read.side_effect = [
        'print("hello") # comment',
        'const x = 1; // cwe-89 comment'
    ]
    
    count_py, count_js = build_clean.process_tree()
    assert count_py == 1
    assert count_js == 1
    assert mock_write.call_count == 2


# --- detection_grader tests ---

def test_coerce_int():
    assert detection_grader.coerce_int(123) == 123
    assert detection_grader.coerce_int("123") == 123
    assert detection_grader.coerce_int("abc-123-def") == -123
    assert detection_grader.coerce_int(True) is None
    assert detection_grader.coerce_int("abc") is None

def test_normalize_cwe():
    assert detection_grader.normalize_cwe("CWE-89") == "89"
    assert detection_grader.normalize_cwe(89) == "89"
    assert detection_grader.normalize_cwe("89") == "89"
    assert detection_grader.normalize_cwe(None) is None
    assert detection_grader.normalize_cwe(True) is None

def test_normalize_class():
    assert detection_grader.normalize_class("SQL Injection") == "sql-injection"
    assert detection_grader.normalize_class("  SQL_Injection  ") == "sql-injection"
    assert detection_grader.normalize_class(None) is None
    assert detection_grader.normalize_class("") is None

def test_basename():
    assert detection_grader.basename("path/to/file.py") == "file.py"
    assert detection_grader.basename("path\\to\\file.py") == "file.py"
    assert detection_grader.basename(None) == ""

def test_safe_div():
    assert detection_grader.safe_div(10, 2) == 5.0
    assert detection_grader.safe_div(10, 0) == 0.0

def test_rnd():
    assert detection_grader.rnd(1.23456) == 1.2346
