"""Tests for the cyclomatic complexity analyzer."""

from app.analysis.parser import parse_file
from app.analysis.rules.complexity import calculate_cyclomatic_complexity


def test_low_complexity_function(temp_python_file):
    """A simple function should not trigger a finding."""
    code = """
def simple_function(x):
    return x + 1
"""
    file_path = temp_python_file(code)
    tree = parse_file(file_path)
    
    findings = calculate_cyclomatic_complexity(tree, threshold=10)
    assert len(findings) == 0


def test_high_complexity_function(temp_python_file):
    """A function with many branches should trigger a finding."""
    code = """
def complex_function(x):
    if x > 0:
        if x > 10:
            if x > 20:
                print("high")
            else:
                print("mid")
        else:
            print("low")
    else:
        for i in range(10):
            if i % 2 == 0:
                while i > 0:
                    i -= 1
"""
    file_path = temp_python_file(code)
    tree = parse_file(file_path)
    
    # Set threshold to 5 to force a finding
    findings = calculate_cyclomatic_complexity(tree, threshold=5)
    
    assert len(findings) == 1
    assert findings[0]["rule"] == "cyclomatic_complexity"
    assert findings[0]["metrics"]["complexity"] > 5


def test_unsupported_file_returns_none(tmp_path):
    """Parsing an unsupported file should return None without crashing."""
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("hello")
    tree = parse_file(txt_file)
    assert tree is None
