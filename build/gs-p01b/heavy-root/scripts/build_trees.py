"""GS-P01b heavy gate: build LF and CRLF exact trees with overlays.

Writes only under build/gs-p01b/heavy-root/.
"""
import hashlib
import json
import pathlib
import subprocess
import sys
import tarfile

REPO = pathlib.Path("D:/project/Recoryn")
HR = REPO / "build/gs-p01b/heavy-root"
COMMIT = "2b8275a46e92039b36b14e98f0fac2970866df61"
X1 = REPO / "build/gs-p01-x1-tick-fix/candidate"
R3 = REPO / "build/gs-p01b/r3/candidate"
EXPECT_MAIN = "89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd"

# Order matters: X1 first, then R3 (R3 main.py replaces X1 main.py).
OVERLAYS = [
    (X1, "src/recoryn/ui/main.py"),
    (X1, "tests/ui/test_x1_tick_isolation_ui.py"),
    (X1, "docs/testing/gs-p01-x1-tick-cases.md"),
    (R3, "src/recoryn/ui/main.py"),
    (R3, "tests/ui/test_gsp01b_safe_reads_ui.py"),
    (R3, "tests/ui/test_track_health_ui.py"),
    (R3, "docs/testing/gs-p01b-safe-reads-cases.md"),
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def build(label: str, autocrlf: str, crlf: bool) -> dict:
    tree = HR / "trees" / label
    if tree.exists():
        raise SystemExit(f"tree exists already: {tree}")
    tree.mkdir(parents=True)
    tar_path = HR / "trees" / f"{label}.tar"
    with open(tar_path, "wb") as fh:
        subprocess.run(
            ["git", "-C", str(REPO), "-c", f"core.autocrlf={autocrlf}",
             "archive", "--format=tar", COMMIT],
            stdout=fh, check=True,
        )
    tar_sha = sha(tar_path.read_bytes())
    with tarfile.open(tar_path) as tf:
        tf.extractall(tree, filter="data")
    tar_path.unlink()
    info = {"label": label, "path": str(tree), "autocrlf": autocrlf,
            "archive_tar_sha256": tar_sha, "overlays": []}
    for src_root, rel in OVERLAYS:
        data = (src_root / rel).read_bytes()
        if b"\r" in data:
            raise SystemExit(f"candidate not LF: {src_root / rel}")
        dst = tree / rel
        existed = dst.exists()
        out = data.replace(b"\n", b"\r\n") if crlf else data
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(out)
        info["overlays"].append({
            "from": str(src_root / rel), "rel": rel, "replaced_existing": existed,
            "source_sha256_lf": sha(data), "written_sha256": sha(out),
        })
    # Final state checks.
    finals = {}
    for rel in sorted({r for _, r in OVERLAYS}):
        raw = (tree / rel).read_bytes()
        finals[rel] = {"raw_sha256": sha(raw), "lf_normalized_sha256": sha(raw.replace(b"\r\n", b"\n")),
                       "crlf_count": raw.count(b"\r\n"), "lf_count": raw.count(b"\n")}
    info["final"] = finals
    main_norm = finals["src/recoryn/ui/main.py"]["lf_normalized_sha256"]
    info["main_py_ok"] = main_norm == EXPECT_MAIN
    # Sanity: line-ending style of an untouched tracked file.
    probe = (tree / "tests/ui/test_basis_a11y_ui.py").read_bytes()
    info["probe_test_basis_a11y_ui"] = {
        "raw_sha256": sha(probe), "has_crlf": b"\r\n" in probe,
        "bare_lf": probe.count(b"\n") - probe.count(b"\r\n"),
    }
    # Compare untouched file to git blob.
    blob = subprocess.run(["git", "-C", str(REPO), "show", f"{COMMIT}:tests/ui/test_basis_a11y_ui.py"],
                          stdout=subprocess.PIPE, check=True).stdout
    info["probe_test_basis_a11y_ui"]["lf_normalized_equals_blob"] = probe.replace(b"\r\n", b"\n") == blob
    return info


def main() -> None:
    result = {"commit": COMMIT, "expect_main_sha256": EXPECT_MAIN,
              "trees": [build("lf", "false", False), build("crlf", "true", True)]}
    (HR / "trees.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    ok = all(t["main_py_ok"] for t in result["trees"])
    print(json.dumps({t["label"]: {"main_py_ok": t["main_py_ok"],
                                   "main_raw": t["final"]["src/recoryn/ui/main.py"]["raw_sha256"],
                                   "probe_crlf": t["probe_test_basis_a11y_ui"]["has_crlf"],
                                   "probe_bare_lf": t["probe_test_basis_a11y_ui"]["bare_lf"],
                                   "probe_eq_blob": t["probe_test_basis_a11y_ui"]["lf_normalized_equals_blob"]}
                      for t in result["trees"]}, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
