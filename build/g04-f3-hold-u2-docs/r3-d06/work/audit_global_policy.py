"""Read-only AST count of global_reconciliation call sites per function (R5 vs R15 candidate)."""
import ast, json, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]
out = {}
for c in ["fix-r5", "fix-r15"]:
    path = REPO / f"build/g04-f3-hold-u2-implementation/{c}/candidate/src/recoryn/storage/library.py"
    src = path.read_text(encoding="utf-8")
    rows = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            seg = ast.get_source_segment(src, node) or ""
            n = len(re.findall(r'global_reconciliation="best_effort"', seg))
            m = len(re.findall(r'global_reconciliation="none"', seg))
            if n or m:
                rows.append(dict(function=node.name, best_effort=n, none=m))
    cap = re.findall(r"^SEAL_CAPACITY = (\d+)$", (path.parents[1] / "app/recording.py").read_text(encoding="utf-8"), re.M)
    out[c] = dict(functions=rows, best_effort_total=src.count('global_reconciliation="best_effort"'),
                  none_total=src.count('global_reconciliation="none"'), SEAL_CAPACITY=cap)
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
