"""CI-TIMING-01 detection checks (analysis section 6.4) against a copy tree.
usage: mutants.py <MU7p8|MS1|MQ0|RESTORE> <tree>"""
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path("D:/project/Recoryn")
CAND = REPO / "build/ci-timing-01/candidate/tests/integration/test_seal_mutex.py"
CHUNKS = "src/recoryn/storage/chunks.py"
TEST = "tests/integration/test_seal_mutex.py"


def head(path: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                           f"e76cf56:{path}"], capture_output=True, check=True).stdout.decode()


MUTANTS = {
    # MU7 (case document): preparation (sync and read-back verification) under the mutex.
    "MU7p8": (CHUNKS, """            try:
                descriptor = self._prepare()
                with root_mutex(self.root):
""", """            try:
                with root_mutex(self.root):  # MU7p8: prepare under the root mutex
                    descriptor = self._prepare()
                with root_mutex(self.root):
"""),
    # A non-SQLite delay under the mutex must still be attributable.
    "MS1": (CHUNKS, """    def _publish(self) -> None:
        mkdir(self.path.parent)
""", """    def _publish(self) -> None:
        __import__("time").sleep(0.6)  # MS1: non-SQLite work under the root mutex
        mkdir(self.path.parent)
"""),
    # Broken accounting: SQLite time never reaches the hold.
    "MQ0": (TEST, """            result = self.meter.sqlite_call(call)
""", """            result = call()  # MQ0: SQLite time not accounted
"""),
}
ident, tree = sys.argv[1], pathlib.Path(sys.argv[2])
originals = {CHUNKS: head(CHUNKS), TEST: CAND.read_text(encoding="utf-8")}
for rel, text in originals.items():
    (tree / rel).write_bytes(text.encode("utf-8"))  # restore both first
if ident != "RESTORE":
    rel, old, new = MUTANTS[ident]
    assert originals[rel].count(old) == 1, ident
    mutated = originals[rel].replace(old, new, 1)
    compile(mutated, rel, "exec")
    (tree / rel).write_bytes(mutated.encode("utf-8"))
for pyc in tree.rglob("__pycache__/*.pyc"):
    if pyc.stem.split(".")[0] in ("chunks", "test_seal_mutex"):
        pyc.unlink()
print(ident, {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest()[:16] for rel in originals})
