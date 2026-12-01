"""Cyclomatic Complexity Analyzer.

Counts decision points (if, for, while, case, etc.) inside functions
to determine complexity.
"""

from tree_sitter import Tree, Node

# Tree-sitter node types that represent a decision point
# (These vary slightly depending on the language, so we group them)
DECISION_NODES = {
    # Python
    "if_statement",
    "for_statement",
    "while_statement",
    "except_clause",
    # JavaScript / TypeScript
    "if_statement",
    "for_statement",
    "for_in_statement",
    "while_statement",
    "do_statement",
    "switch_case",
    "catch_clause",
    "ternary_expression",
    # Java
    "if_statement",
    "for_statement",
    "while_statement",
    "do_statement",
    "catch_clause",
    "switch_rule",
    "ternary_expression",
}

FUNCTION_NODES = {
    "function_definition",   # Python
    "function_declaration",  # JS/TS
    "method_definition",     # JS/TS classes
    "method_declaration",    # Java
}


def calculate_cyclomatic_complexity(tree: Tree, threshold: int = 10) -> list[dict]:
    """Walk the AST, find functions, and calculate their cyclomatic complexity."""
    findings = []
    
    # We use a recursive walker
    def walk(node: Node, current_function: str | None = None):
        # Check if this node is a function definition
        if node.type in FUNCTION_NODES:
            # Try to get the function name
            name_node = node.child_by_field_name("name")
            func_name = name_node.text.decode("utf8") if name_node else "<anonymous>"
            
            # Calculate complexity for this function
            complexity = 1  # Base complexity is 1
            
            def count_decisions(n: Node):
                nonlocal complexity
                if n.type in DECISION_NODES:
                    complexity += 1
                # Don't recurse into nested functions (they get their own score)
                if n.type in FUNCTION_NODES and n != node:
                    return
                for child in n.children:
                    count_decisions(child)
            
            count_decisions(node)
            
            if complexity > threshold:
                findings.append({
                    "rule": "cyclomatic_complexity",
                    "severity": "high" if complexity > threshold * 1.5 else "medium",
                    "line": node.start_point[0] + 1,  # Tree-sitter is 0-indexed
                    "message": f"Function '{func_name}' has a complexity of {complexity} (threshold: {threshold}).",
                    "metrics": {"complexity": complexity, "function_name": func_name}
                })
            return  # Stop recursing into this function's children here
            
        # Recurse into children
        for child in node.children:
            walk(child, current_function)

    walk(tree.root_node)
    return findings
