"""Tests for the suspicious pattern scanner."""

from app.analysis.rules.patterns import scan_file_for_patterns


def test_eval_detection(temp_python_file):
    """eval() should be flagged."""
    code = "def bad(x):\n    eval(x)\n"
    file_path = temp_python_file(code)
    
    findings = scan_file_for_patterns(file_path)
    rules = [f["rule"] for f in findings]
    assert "dangerous_eval" in rules
    assert findings[0]["severity"] == "high"


def test_hardcoded_secret_detection(temp_python_file):
    """A hardcoded password should be flagged as critical."""
    code = "password = 'supersecret123'\n"
    file_path = temp_python_file(code)
    
    findings = scan_file_for_patterns(file_path)
    rules = [f["rule"] for f in findings]
    assert "hardcoded_secret" in rules
    assert findings[0]["severity"] == "critical"


def test_clean_file_no_findings(temp_python_file):
    """A clean file should return zero findings."""
    code = "def safe(x):\n    return x * 2\n"
    file_path = temp_python_file(code)
    
    findings = scan_file_for_patterns(file_path)
    assert len(findings) == 0


def test_binary_file_ignored(tmp_path):
    """A non-UTF8 binary file should be skipped gracefully."""
    binary_file = tmp_path / "test.bin"
    binary_file.write_bytes(b"\x80\x04\x95\x0f\x00\x00\x00\x00\x00\x00\x00")
    
    findings = scan_file_for_patterns(binary_file)
    assert len(findings) == 0
