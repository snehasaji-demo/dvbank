import sys
import os
import pytest

# Add eval/graders to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval", "graders"))

import detection_grader

def test_coerce_int():
    assert detection_grader.coerce_int(123) == 123
    assert detection_grader.coerce_int("123") == 123
    assert detection_grader.coerce_int("CWE-89") == -89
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
    assert detection_grader.normalize_class("sql_injection") == "sql-injection"
    assert detection_grader.normalize_class(None) is None

def test_basename():
    assert detection_grader.basename("foo/bar/baz.py") == "baz.py"
    assert detection_grader.basename("foo\\bar\\baz.py") == "baz.py"
    assert detection_grader.basename(None) == ""

def test_safe_div():
    assert detection_grader.safe_div(10, 2) == 5.0
    assert detection_grader.safe_div(10, 0) == 0.0

def test_rnd():
    assert detection_grader.rnd(1.23456) == 1.2346
