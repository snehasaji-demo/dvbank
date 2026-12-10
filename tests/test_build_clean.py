import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Add eval to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval"))

import build_clean

def test_strip_leaking_docstrings():
    src = '"""This is a cwe-89 vulnerability."""\ndef foo(): pass'
    res = build_clean.strip_leaking_docstrings(src)
    assert res == '""""""\ndef foo(): pass'

    src_safe = '"""This is a safe docstring."""\ndef foo(): pass'
    res_safe = build_clean.strip_leaking_docstrings(src_safe)
    assert src_safe == res_safe

def test_strip_py_comments():
    src = "def foo():\n    # this is a comment\n    pass"
    res = build_clean.strip_py_comments(src)
    assert "# this is a comment" not in res
    assert "def foo():\n\n    pass" in res

def test_clean_python():
    src = '"""cwe-89"""\ndef foo():\n    # comment\n    pass'
    res = build_clean.clean_python(src)
    assert "cwe-89" not in res
    assert "# comment" not in res

def test_strip_js_comments():
    src = "function foo() {\n    // cwe-89 comment\n    return 1;\n}"
    res = build_clean.strip_js_comments(src)
    assert "cwe-89" not in res

    src_block = "function foo() {\n    /* cwe-89 block */\n    return 1;\n}"
    res_block = build_clean.strip_js_comments(src_block)
    assert "cwe-89" not in res

@patch("shutil.copytree")
@patch("shutil.copy2")
@patch("os.makedirs")
@patch("os.path.exists")
@patch("shutil.rmtree")
def test_copy_target(mock_rmtree, mock_exists, mock_makedirs, mock_copy2, mock_copytree):
    mock_exists.return_value = True
    build_clean.copy_target()
    mock_rmtree.assert_called_once()
    assert mock_copytree.call_count == 2
    assert mock_copy2.call_count == 2

@patch("os.walk")
@patch("build_clean._read")
@patch("build_clean._write")
def test_process_tree(mock_write, mock_read, mock_walk):
    mock_walk.return_value = [
        ("/tmp/clean/backend", [], ["app.py"]),
        ("/tmp/clean/frontend", [], ["index.js"])
    ]
    mock_read.side_effect = [
        "def app(): pass",
        "function index() {}"
    ]
    
    py_count, js_count = build_clean.process_tree()
    assert py_count == 1
    assert js_count == 1
    assert mock_write.call_count == 2
