"""FIX-R14: re-pin the D-file's authenticated copy of the P hand file (LF len + SHA256)."""
import hashlib
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
p = (root / "tests/integration/test_commit_publish_races.py").read_bytes()
assert b"\r" not in p
d_path = root / "tests/integration/test_management_commit_isolation.py"
d = d_path.read_bytes().decode("utf8")
digest = hashlib.sha256(p).hexdigest()
d, n1 = re.subn(
    r"# The pinned original LF blob is \d+ bytes",
    f"# The pinned original LF blob is {len(p)} bytes",
    d,
)
d, n2 = re.subn(r"len\(literal\) == \d+\n", f"len(literal) == {len(p)}\n", d)
d, n3 = re.subn(
    r'(hashlib\.sha256\(literal\)\.hexdigest\(\) == \(\n\s+")[0-9a-f]{64}(")',
    lambda m: m.group(1) + digest + m.group(2),
    d,
)
assert (n1, n2, n3) == (1, 1, 1), (n1, n2, n3)
d_path.write_bytes(d.encode("utf8"))
print(len(p), digest)
