"""R3 checker: r2 -> r2b test module is AST-equal once docstrings are removed.

usage: ast_cmp.py <r2 test file> <r2b test file>
Prints JSON: full-AST equality, docstring-stripped equality, changed docstrings, comment diff.
"""
import ast
import hashlib
import io
import json
import sys
import tokenize
from pathlib import Path

DOC_OWNERS = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def docstrings(tree: ast.AST) -> dict[str, str]:
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, DOC_OWNERS):
            doc = ast.get_docstring(node, clean=False)
            if doc is not None:
                name = getattr(node, "name", "<module>")
                out[f"{name}@{getattr(node, 'lineno', 0)}"] = doc
    return out


def strip(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, DOC_OWNERS) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
    return tree


def comments(src: str) -> list[str]:
    return [t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.COMMENT]


def main() -> int:
    a_path, b_path = map(Path, sys.argv[1:3])
    a_src, b_src = a_path.read_text("utf-8"), b_path.read_text("utf-8")
    a_tree, b_tree = ast.parse(a_src), ast.parse(b_src)
    full_equal = ast.dump(a_tree) == ast.dump(b_tree)
    da, db = docstrings(a_tree), docstrings(b_tree)
    changed = {k: {"r2": da.get(k), "r2b": db.get(k)} for k in sorted(set(da) | set(db)) if da.get(k) != db.get(k)}
    sa, sb = ast.dump(strip(ast.parse(a_src))), ast.dump(strip(ast.parse(b_src)))
    ca, cb = comments(a_src), comments(b_src)
    result = {
        "r2_sha256": hashlib.sha256(a_path.read_bytes()).hexdigest(),
        "r2b_sha256": hashlib.sha256(b_path.read_bytes()).hexdigest(),
        "full_ast_equal": full_equal,
        "stripped_ast_equal": sa == sb,
        "stripped_dump_sha256": [hashlib.sha256(sa.encode()).hexdigest(), hashlib.sha256(sb.encode()).hexdigest()],
        "docstrings_r2_r2b": [len(da), len(db)],
        "changed_docstrings": changed,
        "comments_equal": ca == cb,
        "comment_count": [len(ca), len(cb)],
    }
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0 if result["stripped_ast_equal"] else 1


if __name__ == "__main__":
    sys.exit(main())
