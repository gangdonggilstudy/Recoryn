"""Print the attempt1 helper and the r2 final helper blocks (reviewer R2, read-only)."""

from pathlib import Path


def blk(p: str) -> str:
    t = Path(p).read_bytes().decode("utf-8")
    s = t.index("def settle_privacy(")
    e = t.index("\n\n\ndef prepare_privacy(")
    return t[s:e]


a = blk("D:/project/Recoryn/build/priv-flaky-01/candidate-attempt1.py")
c = blk("D:/project/Recoryn/build/gs-p01a/r2/candidate/tests/ui/test_secret_lifetime_ui.py")
print("=== attempt1 helper\n" + a)
print("=== r2 final helper\n" + c)
