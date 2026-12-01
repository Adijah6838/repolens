"""Analysis Orchestrator.

Runs all configured rules against a repository directory and yields findings.
"""

from pathlib import Path
from typing import Generator

from app.analysis.parser import parse_file, LANGUAGE_MAP
from app.analysis.rules.complexity import calculate_cyclomatic_complexity
from app.analysis.rules.patterns import scan_file_for_patterns
from app.analysis.rules.duplication import find_duplicates
from app.core.config import settings


def analyze_repository_directory(repo_path: Path) -> Generator[dict, None, None]:
    """Walk the directory, analyze supported files, and yield findings.
    
    This is a generator so we don't load all findings into memory at once
    for very large repositories.
    """
    global_hashes = {}  # Tracks hashes across the entire repository

    # Walk the directory tree
    for file_path in repo_path.rglob("*"):
        if not file_path.is_file():
            continue
            
        ext = file_path.suffix.lower()
        if ext not in LANGUAGE_MAP:
            continue  # Skip unsupported files

        # Calculate relative path for cleaner reporting
        try:
            relative_path = file_path.relative_to(repo_path)
        except ValueError:
            relative_path = file_path

        # 1. Pattern Scanning (Raw text)
        pattern_findings = scan_file_for_patterns(file_path)
        for f in pattern_findings:
            yield {
                "rule": f["rule"],
                "severity": f["severity"],
                "file_path": str(relative_path),
                "line_number": f["line"],
                "message": f["message"],
                "metrics": None
            }

        # 2. AST-based Analysis (Parsing)
        tree = parse_file(file_path)
        if tree:
            # Complexity
            complexity_findings = calculate_cyclomatic_complexity(
                tree, threshold=settings.COMPLEXITY_THRESHOLD
            )
            for f in complexity_findings:
                yield {
                    "rule": f["rule"],
                    "severity": f["severity"],
                    "file_path": str(relative_path),
                    "line_number": f["line"],
                    "message": f["message"],
                    "metrics": f.get("metrics")
                }

            # Duplication
            dup_findings, local_hashes = find_duplicates(
                tree, 
                file_path=str(relative_path), 
                min_lines=settings.DUPLICATION_MIN_LINES
            )
            
            # Check for cross-file duplicates (against global hashes)
            for code_hash, metadata in local_hashes.items():
                if code_hash in global_hashes:
                    # This function duplicates something in another file
                    orig = global_hashes[code_hash]
                    yield {
                        "rule": "duplicate_code_cross_file",
                        "severity": "medium",
                        "file_path": str(relative_path),
                        "line_number": metadata["line"],
                        "message": f"Function '{metadata['name']}' duplicates '{orig['name']}' in {orig['file']}.",
                        "metrics": {"hash": code_hash, "duplicate_of": orig}
                    }
                else:
                    # First time seeing this hash, add to global memory
                    global_hashes[code_hash] = metadata

            # Local duplicates (same file)
            for f in dup_findings:
                yield {
                    "rule": f["rule"],
                    "severity": f["severity"],
                    "file_path": str(relative_path),
                    "line_number": f["line"],
                    "message": f["message"],
                    "metrics": f.get("metrics")
                }
