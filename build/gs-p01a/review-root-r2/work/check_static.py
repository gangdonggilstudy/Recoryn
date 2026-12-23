"""GS-P01a root recheck R2 (reviewer-owned, read-only on inputs).

1. Byte identity: r2 product / new module vs r1 candidate (sha256 + git blob id).
2. Test-file delta: r2 tests/ui/test_secret_lifetime_ui.py == ddbb909 file with (a) line 869
   replaced by the adopted line and (b) exactly one new top-level function inserted.
   Checked by reconstruction (byte equality) and by AST (function set and per-function source).
3. New node vs reviewer R1 refresh variant (test_rv869_refresh.py) function body diff.
4. Independent helper-defect variants (AST-located helper replacement), compared with the
   author's variants.
Writes evidence/static-check.json and work/variants/*.py.
"""

from __future__ import annotations

import ast
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a"
RV = UNIT / "review-root-r2"
BASE = "ddbb909"
TEST_REL = "tests/ui/test_secret_lifetime_ui.py"
NEW_NODE = "test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view"
OLD_869 = '            assert panel._views["stt"] is previous_view\n'
NEW_869 = '            assert "stt" not in panel._views  # GD-04 A (C-G4): a scope change drops the cached view\n'
RETRY = (
    "    if not panel._closed and any(\n"
    '        view.scope.get("state") == "checking" for view in panel._views.values()\n'
    "    ):\n"
    "        panel._retry_scope_views()\n"
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def git_show(rev: str, rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{rev}:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def functions(text: str) -> dict[str, str]:
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    out = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = (node.decorator_list[0].lineno if node.decorator_list else node.lineno) - 1
            out[node.name] = "".join(lines[start : node.end_lineno])
    return out


def func_span(text: str, name: str) -> tuple[int, int]:
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node.lineno - 1, node.end_lineno
    raise KeyError(name)


def main() -> None:
    record: dict = {}
    # 1. byte identity
    ident = {}
    for rel in (
        "src/recoryn/ui/privacy.py",
        "tests/ui/test_gsp01a_consent_status_ui.py",
        TEST_REL,
        "docs/testing/gs-p01a-consent-status-cases.md",
    ):
        r1 = (UNIT / "candidate" / rel).read_bytes()
        r2 = (UNIT / "r2/candidate" / rel).read_bytes()
        ident[rel] = {
            "r1_sha256": sha(r1),
            "r2_sha256": sha(r2),
            "r1_blob": blob(r1),
            "r2_blob": blob(r2),
            "equal": r1 == r2,
            "r2_has_cr": b"\r" in r2,
            "r2_bytes": len(r2),
        }
    record["identity"] = ident

    # 2. test-file delta vs BASE
    base = git_show(BASE, TEST_REL).decode("utf-8")
    r1t = (UNIT / "candidate" / TEST_REL).read_bytes().decode("utf-8")
    r2t = (UNIT / "r2/candidate" / TEST_REL).read_bytes().decode("utf-8")
    r2_lines = r2t.splitlines(keepends=True)
    s, e = func_span(r2t, NEW_NODE)
    # remove the new function and the two blank lines that precede it
    assert r2_lines[s - 1] == "\n" and r2_lines[s - 2] == "\n", (r2_lines[s - 2], r2_lines[s - 1])
    removed = r2_lines[: s - 2] + r2_lines[e:]
    assert removed[868] == NEW_869, removed[868]
    reverted = removed[:868] + [OLD_869] + removed[869:]
    base_lines = base.splitlines(keepends=True)
    record["delta"] = {
        "base_blob": blob(base.encode()),
        "base_sha256": sha(base.encode()),
        "base_line_869": base_lines[868],
        "r2_line_869": r2_lines[868],
        "new_node_lines": [s + 1, e],
        "reconstruct_equals_base": "".join(reverted) == base,
        "r1_equals_r2_minus_new_node": "".join(removed) == r1t,
        "unified_diff_base_r2_hunks": sum(
            1 for ln in difflib.unified_diff(base_lines, r2_lines, n=0) if ln.startswith("@@")
        ),
    }
    fb, f2 = functions(base), functions(r2t)
    record["delta"]["ast"] = {
        "added": sorted(set(f2) - set(fb)),
        "removed": sorted(set(fb) - set(f2)),
        "changed": sorted(k for k in set(fb) & set(f2) if fb[k] != f2[k]),
        "base_functions": len(fb),
        "r2_functions": len(f2),
    }
    # the new node sits right after the 869 test
    names = list(f2)
    record["delta"]["ast"]["new_node_follows"] = names[names.index(NEW_NODE) - 1]

    # 3. new node vs reviewer R1 refresh variant
    rv = (UNIT / "review-root-r1/work/variants/test_rv869_refresh.py").read_bytes()
    record["rv869_refresh_sha256"] = sha(rv)
    rvf = functions(rv.decode("utf-8"))
    target = "test_settle_privacy_checking_other_kind_cannot_mask_rejected_scope"
    diff = list(
        difflib.unified_diff(
            rvf[target].splitlines(), f2[NEW_NODE].splitlines(), "rv869_refresh", "r2_new_node", n=0, lineterm=""
        )
    )
    record["new_node_vs_rv869_refresh_diff"] = diff

    # 4. independent helper-defect variants
    src = (REPO / "build/priv-flaky-01/candidate-attempt1.py").read_bytes()
    record["attempt1_source_sha256"] = sha(src)
    a1_text = src.decode("utf-8")
    a_s, a_e = func_span(a1_text, "settle_privacy")
    a1_helper = "".join(a1_text.splitlines(keepends=True)[a_s:a_e])
    first = "\n    spin_privacy(settled, timeout)\n"
    assert a1_helper.count(first) == 1
    a1b_helper = a1_helper.replace(first, "\n" + RETRY + "    spin_privacy(settled, timeout)\n", 1)
    c_s, c_e = func_span(r2t, "settle_privacy")
    variants = {
        "final": r2t,
        "attempt1": "".join(r2_lines[:c_s]) + a1_helper + "".join(r2_lines[c_e:]),
        "attempt1b": "".join(r2_lines[:c_s]) + a1b_helper + "".join(r2_lines[c_e:]),
    }
    out_dir = RV / "work/variants"
    out_dir.mkdir(parents=True, exist_ok=True)
    author = UNIT / "r2/work/helper-variants"
    r1_rv = UNIT / "review-root-r1/work/variants"
    vrec = {}
    for name, text in variants.items():
        data = text.encode("utf-8")
        ast.parse(text)
        path = out_dir / f"test_secret_lifetime_ui.{name}.py"
        path.write_bytes(data)
        entry = {"path": str(path.relative_to(RV)), "sha256": sha(data)}
        if name != "final":
            a = (author / f"test_secret_lifetime_ui.{name}.py").read_bytes()
            entry["author_sha256"] = sha(a)
            entry["equals_author"] = a == data
            # helper block equality with the R1 reviewer variant (independent derivation)
            r1v = (r1_rv / f"test_rv869_refresh_{name}.py").read_bytes().decode("utf-8")
            entry["helper_equals_r1_reviewer_variant"] = functions(r1v)["settle_privacy"] == functions(text)[
                "settle_privacy"
            ]
            # outside the helper, the variant equals the r2 file
            fv = functions(text)
            entry["only_helper_differs"] = all(fv[k] == f2[k] for k in f2 if k != "settle_privacy") and set(fv) == set(f2)
        vrec[name] = entry
    record["variants"] = vrec
    (RV / "evidence").mkdir(parents=True, exist_ok=True)
    (RV / "evidence/static-check.json").write_bytes(
        (json.dumps(record, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    )
    print(json.dumps(record, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
