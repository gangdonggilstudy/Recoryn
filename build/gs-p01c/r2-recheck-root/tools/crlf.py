"""Write candidate files into the CRLF tree as CRLF and audit .py line endings.
usage: crlf.py <tree> <src1> <rel1> [<src2> <rel2> ...]"""
import pathlib
import sys

tree = pathlib.Path(sys.argv[1])
args = sys.argv[2:]
for src, rel in zip(args[::2], args[1::2]):
    data = pathlib.Path(src).read_bytes()
    assert b"\r\n" not in data, src
    (tree / rel).write_bytes(data.replace(b"\n", b"\r\n"))
lf_only = []
total = 0
for p in list((tree / "src").rglob("*.py")) + list((tree / "tests").rglob("*.py")):
    total += 1
    b = p.read_bytes()
    if b.count(b"\n") and b.count(b"\r\n") != b.count(b"\n"):
        lf_only.append(str(p.relative_to(tree)))
print("py_total", total, "not_all_crlf", len(lf_only), lf_only[:5])
