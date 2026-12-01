"""Tree-sitter parsing engine.

This module handles safely parsing source files into ASTs using Tree-sitter.
"""

from pathlib import Path
from typing import Any
import tree_sitter_python as tspython
import tree_sitter_javascript as tsjavascript
import tree_sitter_typescript as tstypescript
import tree_sitter_java as tsjava

from tree_sitter import Language, Parser, Tree

# Load the languages
LANGUAGE_PYTHON = Language(tspython.language())
LANGUAGE_JAVASCRIPT = Language(tsjavascript.language())
LANGUAGE_TYPESCRIPT = Language(tstypescript.language_typescript())
LANGUAGE_TSX = Language(tstypescript.language_tsx())
LANGUAGE_JAVA = Language(tsjava.language())

LANGUAGE_MAP = {
    ".py": LANGUAGE_PYTHON,
    ".js": LANGUAGE_JAVASCRIPT,
    ".jsx": LANGUAGE_JAVASCRIPT,
    ".ts": LANGUAGE_TYPESCRIPT,
    ".tsx": LANGUAGE_TSX,
    ".java": LANGUAGE_JAVA,
}


def get_parser_for_file(file_path: Path) -> Parser | None:
    """Get a Tree-sitter parser for the file extension, or None if unsupported."""
    ext = file_path.suffix.lower()
    lang = LANGUAGE_MAP.get(ext)
    if not lang:
        return None
    
    parser = Parser()
    parser.language = lang
    return parser


def parse_file(file_path: Path) -> Tree | None:
    """Read a file and parse it into a Tree-sitter Tree.
    
    Returns None if the file is unsupported or unreadable.
    """
    parser = get_parser_for_file(file_path)
    if not parser:
        return None
    
    try:
        # Read as bytes to let Tree-sitter handle encoding
        source_code = file_path.read_bytes()
        return parser.parse(source_code)
    except Exception:
        # Malformed or unreadable file, skip it
        return None
