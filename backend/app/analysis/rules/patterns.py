"""Suspicious Pattern Analyzer.

Scans raw source code for dangerous patterns (eval, hardcoded secrets, etc.)
using regular expressions.
"""

import re
from pathlib import Path

# Format: (pattern_regex, rule_name, severity, message)
# Note: We keep it simple for now. Production tools use much more complex AST checks.
PATTERNS = [
    (
        re.compile(r"\beval\s*\("),
        "dangerous_eval",
        "high",
        "Use of eval() is dangerous and can lead to code injection.",
    ),
    (
        re.compile(r"\bexec\s*\("),
        "dangerous_exec",
        "high",
        "Use of exec() is dangerous and can lead to code injection.",
    ),
    (
        re.compile(r"except\s*:"),
        "bare_except",
        "medium",
        "Bare 'except:' catches all exceptions (including KeyboardInterrupt). Be specific.",
    ),
    (
        re.compile(r"(?i)(password|secret|api_key|token)\s*=\s*['\"][^'\"]+['\"]"),
        "hardcoded_secret",
        "critical",
        "Potential hardcoded secret or password found.",
    ),
    (
        re.compile(r"verify\s*=\s*False"),
        "disabled_tls_verify",
        "high",
        "TLS certificate verification is disabled (verify=False).",
    ),
]


def scan_file_for_patterns(file_path: Path) -> list[dict]:
    """Scan a file for suspicious patterns."""
    findings = []
    try:
        content = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return findings  # Skip binary or non-utf8 files

    lines = content.splitlines()
    
    for line_num, line in enumerate(lines, start=1):
        for regex, rule_name, severity, message in PATTERNS:
            if regex.search(line):
                findings.append({
                    "rule": rule_name,
                    "severity": severity,
                    "line": line_num,
                    "message": message,
                    # We return the line but redact it slightly for safety
                    "code_snippet": line.strip()[:100],
                })
                
    return findings
