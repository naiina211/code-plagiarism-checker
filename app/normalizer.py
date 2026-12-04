"""Step 1: turn Python source into a structure-only token sequence.

Idea: two programs that differ only in variable/function names, constants,
comments, docstrings or formatting should produce the SAME token sequence.
"""
import ast
from typing import List


class _Normalizer(ast.NodeVisitor):
    def __init__(self) -> None:
        self.tokens: List[str] = []

    # --- helpers -------------------------------------------------------
    @staticmethod
    def _is_docstring(node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        )

    def _visit_body(self, body: list) -> None:
        for i, stmt in enumerate(body):
            # drop docstrings (first statement that is a bare string)
            if i == 0 and self._is_docstring(stmt):
                continue
            self.visit(stmt)

    # --- generic visit: emit node TYPE only, never names/values ---------
    def generic_visit(self, node: ast.AST) -> None:
        self.tokens.append(type(node).__name__)
        super().generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.tokens.append("FunctionDef")          # name is ignored
        self.visit(node.args)
        self._visit_body(node.body)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.tokens.append("ClassDef")
        for b in node.bases:
            self.visit(b)
        self._visit_body(node.body)

    def visit_Module(self, node: ast.Module) -> None:
        self._visit_body(node.body)

    # identifiers -> one placeholder, regardless of the name
    def visit_Name(self, node: ast.Name) -> None:
        self.tokens.append("Name")

    def visit_arg(self, node: ast.arg) -> None:
        self.tokens.append("arg")

    def visit_Attribute(self, node: ast.Attribute) -> None:
        self.tokens.append("Attribute")
        self.visit(node.value)

    # constants -> only their TYPE (so 10 vs 99 vs "a" are comparable)
    def visit_Constant(self, node: ast.Constant) -> None:
        self.tokens.append(f"Const_{type(node.value).__name__}")

    # imports carry no logic; skip so `import os` noise doesn't inflate scores
    def visit_Import(self, node: ast.Import) -> None:
        pass

    visit_ImportFrom = visit_Import


def normalize(source: str) -> List[str]:
    """Parse source and return its normalized structural token list.

    Raises SyntaxError if the code can't be parsed.
    """
    tree = ast.parse(source)
    n = _Normalizer()
    n.visit(tree)
    return n.tokens


def normalize_node(node: ast.AST) -> List[str]:
    """Normalize a single AST node (e.g. one function) instead of a whole file."""
    n = _Normalizer()
    n.visit(node)
    return n.tokens