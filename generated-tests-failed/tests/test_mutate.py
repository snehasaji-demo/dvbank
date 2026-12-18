import sys
import os
from unittest.mock import patch, MagicMock, mock_open
import mutate
import build_clean
from graders import detection_grader

# ==========================================
# Tests for mutate.py
# ==========================================

def test_apply_mutations():
    text = "app.config['SECRET_KEY'] = 'supersecret'"
    mutated = mutate.apply_mutations("backend/app.py", text)
    assert mutated == "app.config['SECRET_KEY'] = 'ch4ng3me-d3v-s3cr3t'"

    text = "some other text"
    mutated = mutate.apply_mutations("backend/other.py", text)
    assert mutated == "some other text"

def test_is_backend_py():
    assert mutate.is_backend_py("backend/app.py") is True
    assert mutate.is_backend_py("backend/routes/auth.py") is True
    assert mutate.is_backend_py("frontend/app.py") is False
    assert mutate.is_backend_py("backend/app.js") is False

@patch("mutate.subprocess.run")
@patch("mutate.shutil.rmtree")
@patch("mutate.shutil.copytree")
@patch("mutate.os.walk")
@patch("mutate._read")
@patch("mutate._write")
@patch("mutate.os.path.isdir")
@patch("mutate.os.path.exists")
@patch("mutate.os.path.relpath")
def test_build_mutated(mock_relpath, mock_exists, mock_isdir, mock_write, mock_read, mock_walk, mock_copytree, mock_rmtree, mock_run):
    mock_isdir.return_value = True
    mock_exists.return_value = True
    mock_walk.return_value = [
        ("/tmp/mutated/backend", [], ["app.py"])
    ]
    mock_relpath.return_value = "backend/app.py"
    mock_read.return_value = "app.config['SECRET_KEY'] = 'supersecret'"

    mutate.build_mutated()

    mock_copytree.assert_called_once()
    mock_rmtree.assert_called_once()
    mock_write.assert_called()

@patch("mutate.open", new_callable=mock_open, read_data='{"vulnerabilities": [{"id": "csrf-quickpay", "file": "backend/routes/transaction_routes.py", "line": 1, "line_range": [1, 2], "route": "/api/quickpay"}]}')
@patch("mutate._read")
@patch("mutate._write")
def test_build_manifest(mock_write, mock_read, mock_open_file):
    mock_read.side_effect = [
        "def quickpay():\npass", # clean
        "\n\n\n\n\ndef quickpay():\npass" # mutated
    ]

    manifest, gt, line_changed, route_changed, unfound = mutate.build_manifest()
    assert "csrf-quickpay" in manifest
    assert manifest["csrf-quickpay"]["route"] == "/api/fastpay"

@patch("mutate.subprocess.run")
@patch("mutate.os.walk")
def test_validate(mock_walk, mock_run):
    mock_walk.return_value = [
        ("/tmp/mutated/backend", [], ["app.py"])
    ]
    mock_run.return_value = MagicMock(returncode=0)

    assert mutate.validate({}, []) is True

@patch("mutate.build_mutated")
@patch("mutate.build_manifest")
@patch("mutate.validate")
@patch("mutate._remove_pycache")
def test_main(mock_remove, mock_validate, mock_manifest, mock_build):
    mock_manifest.return_value = ({}, [], 0, 0, 0)
    mock_validate.return_value = True

    res = mutate.main()
    assert res == 0


# ==========================================
# Tests for build_clean.py
# ==========================================

def test_strip_leaking_docstrings():
    src = '"""This is a cwe-89 vulnerability"""\ndef foo():\n    pass'
    res = build_clean.strip_leaking_docstrings(src)
    assert 'cwe-89' not in res
    assert '"""' in res

    src2 = '"""This is a normal docstring"""\ndef foo():\n    pass'
    res2 = build_clean.strip_leaking_docstrings(src2)
    assert 'normal docstring' in res2

def test_strip_py_comments():
    src = 'def foo():\n    x = 1  # this is a comment\n    return x'
    res = build_clean.strip_py_comments(src)
    assert 'comment' not in res
    assert 'x = 1' in res

def test_clean_python():
    src = '"""cwe-89 leak"""\ndef foo():\n    x = 1  # comment\n    return x'
    res = build_clean.clean_python(src)
    assert 'cwe-89' not in res
    assert 'comment' not in res
    assert 'x = 1' in res

def test_strip_js_comments():
    src = 'const x = 1; // cwe-89 leak\nconst y = 2; /* normal comment */'
    res = build_clean.strip_js_comments(src)
    assert 'cwe-89' not in res
    assert 'normal comment' in res

@patch("build_clean.shutil.rmtree")
@patch("build_clean.os.makedirs")
@patch("build_clean.shutil.copytree")
@patch("build_clean.shutil.copy2")
def test_copy_target(mock_copy2, mock_copytree, mock_makedirs, mock_rmtree):
    build_clean.copy_target()
    mock_rmtree.assert_called_once()
    mock_makedirs.assert_called()
    mock_copytree.assert_called()
    mock_copy2.assert_called()

@patch("build_clean.os.walk")
@patch("build_clean._read")
@patch("build_clean._write")
def test_process_tree(mock_write, mock_read, mock_walk):
    mock_walk.return_value = [
        ("/tmp/clean/backend", [], ["app.py", "index.js"])
    ]
    mock_read.side_effect = [
        "def foo():\n    pass",
        "const x = 1;"
    ]

    count_py, count_js = build_clean.process_tree()
    assert count_py == 1
    assert count_js == 1
    assert mock_write.call_count == 2


# ==========================================
# Tests for detection_grader.py
# ==========================================

def test_coerce_int():
    assert detection_grader.coerce_int(123) == 123
    assert detection_grader.coerce_int("456") == 456
    assert detection_grader.coerce_int("abc") is None
    assert detection_grader.coerce_int(True) is None

def test_normalize_cwe():
    assert detection_grader.normalize_cwe("CWE-89") == "89"
    assert detection_grader.normalize_cwe(79) == "79"
    assert detection_grader.normalize_cwe("no-cwe") is None

def test_normalize_class():
    assert detection_grader.normalize_class("SQL Injection") == "sql-injection"
    assert detection_grader.normalize_class("  ") is None

def test_basename():
    assert detection_grader.basename("foo/bar/baz.py") == "baz.py"
    assert detection_grader.basename(None) == ""

def test_safe_div():
    assert detection_grader.safe_div(5, 2) == 2.5
    assert detection_grader.safe_div(5, 0) == 0.0

def test_rnd():
    assert detection_grader.rnd(1.23456) == 1.2346
