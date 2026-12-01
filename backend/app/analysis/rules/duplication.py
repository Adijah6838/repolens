"""Duplicate Code Detector.

Finds identical functions by normalizing their source code and comparing hashes.
"""

import hashlib
from pathlib import Path
from tree_sitter import Tree, Node

FUNCTION_NODES = {
    "function_definition",   # Python
    "function_declaration",  # JS/TS
    "method_definition",     # JS/TS classes
    "method_declaration",    # Java
}


def normalize_code(code_bytes: bytes, func_name: str) -> str:
    """Basic normalization: remove whitespace, lowercase, and mask the function name."""
    text = code_bytes.decode("utf8", errors="ignore")
    # Remove the function name so identical logic with different names matches
    text = text.replace(func_name, "FUNC_NAME")
    return "".join(text.split()).lower()


def calculate_hash(normalized_code: str) -> str:
    """Calculate SHA-256 hash of the normalized code."""
    return hashlib.sha256(normalized_code.encode("utf8")).hexdigest()


def find_duplicates(tree: Tree, file_path: str, min_lines: int = 6) -> tuple[list[dict], dict[str, dict]]:
    """Find duplicate functions in a single file."""
    findings = []
    local_hashes = {}
    
    def walk(node: Node):
        if node.type in FUNCTION_NODES:
            start_line, _ = node.start_point
            end_line, _ = node.end_point
            line_count = end_line - start_line + 1
            
            if line_count >= min_lines:
                name_node = node.child_by_field_name("name")
                func_name = name_node.text.decode("utf8") if name_node else "<anonymous>"
                
                code_bytes = node.text
                if code_bytes:
                    normalized = normalize_code(code_bytes, func_name)
                    code_hash = calculate_hash(normalized)
                    
                    metadata = {
                        "name": func_name,
                        "file": file_path,
                        "line": start_line + 1,
                    }
                    
                    if code_hash in local_hashes:
                        findings.append({
                            "rule": "duplicate_code",
                            "severity": "medium",
                            "line": start_line + 1,
                            "message": f"Function '{func_name}' is a duplicate of '{local_hashes[code_hash]['name']}' (Line {local_hashes[code_hash]['line']}).",
                            "metrics": {"hash": code_hash, "duplicate_of": local_hashes[code_hash]}
                        })
                    
                    local_hashes[code_hash] = metadata
                    
            return
            
        for child in node.children:
            walk(child)

    walk(tree.root_node)
    return findings, local_hashes
