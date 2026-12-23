"""One pytest session over both G-P13b c-e/c-f candidates and the modules they share state
with: the Modals module (test_basis_a11y_ui), the module-scoped QMessageBox fake
(test_manual_model_ui, imported by c-e) and the live UI fixture module (test_live_ui,
imported by c-f). Base tree 8e4e533 (blob-verified) + the two candidate files.
usage: prepare_combined.py <label> [--crlf] ; prints the spec path
"""
import json
import os
import subprocess
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import prepare  # noqa: E402  (this unit's builder: base_files, sha, save, SITE)

CE = H.parents[1] / "g-p13b-ce" / "candidate" / "tests/ui/test_g13b_real_modal_ui.py"
CF = H.parent / "candidate" / "tests/ui/test_g13b_live_terms_ui.py"
ORDER = [
    "tests/ui/test_basis_a11y_ui.py",
    "tests/ui/test_manual_model_ui.py",
    "tests/ui/test_g13b_real_modal_ui.py",
    "tests/ui/test_live_ui.py",
    "tests/ui/test_g13b_live_terms_ui.py",
]


def main(argv):
    label, crlf = argv[0], "--crlf" in argv
    files = prepare.base_files()
    changes = {ORDER[2]: CE.read_bytes(), ORDER[4]: CF.read_bytes()}
    for name, data in changes.items():
        assert name not in files and bytes([13]) not in data
    data = {**files, **changes}
    ev = prepare.UNIT / "runs" / label
    tree = ev / "tree"
    tree.mkdir(parents=True)
    for name, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and name.endswith(".py") else b
        p = tree / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[name] = raw
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), QT_QPA_PLATFORM="offscreen",
               PYTHONDONTWRITEBYTECODE="1")
    out = subprocess.run(
        [sys.executable, "-I", "-B", "-c",
         "import sys; sys.path[:0] = [sys.argv[1], sys.argv[2]]; import pytest; "
         "sys.exit(pytest.main(['--collect-only', '-q', '-p', 'no:cacheprovider', *sys.argv[3:]]))",
         str(tree / "src"), str(tree), *ORDER],
        cwd=tree, env=env, capture_output=True, text=True, encoding="utf-8")
    nodes = [line for line in out.stdout.splitlines() if "::" in line]
    assert out.returncode == 0 and nodes, out.stdout[-2000:] + out.stderr[-2000:]
    after = {n: prepare.sha(tree.joinpath(n).read_bytes()) for n in data}
    assert after == {n: prepare.sha(b) for n, b in data.items()}  # collection wrote nothing
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": prepare.SITE,
            "selection": ORDER, "required_nodes": nodes,
            "files": {n: prepare.sha(b) for n, b in data.items()}, "timeout": 1800}
    prepare.save(ev / "spec.json", spec)
    prepare.save(ev / "overlay.json", {"base": prepare.BASE, "crlf": crlf, "order": ORDER,
                                       "changes_LF": {n: prepare.sha(b) for n, b in changes.items()},
                                       "node_count": len(nodes)})
    print(ev / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1:])
