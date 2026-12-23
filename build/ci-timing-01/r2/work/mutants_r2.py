"""CI-TIMING-01 r2 detection checks on the scratchpad copy tree (main 8e4e533 + r2 test).
usage: mutants_r2.py <R1|R3|MW0|RESTORE> <tree>
R1 and R3 are the reviewer's definitions (review-root-r1/mutants.py), applied to 8e4e533:
R1  descriptor fsync (chunks.sync) moved inside the sealer's root section of _prepare
R3  0.6 s CPU work run from a lazy executemany parameter generator (Python inside SQLite)
MW0 broken wiring: the test no longer wraps chunks.sync (the outside-lock control must fail)
"""
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path("D:/project/Recoryn")
CAND = REPO / "build/ci-timing-01/r2/candidate/tests/integration/test_seal_mutex.py"
CHUNKS, LIBRARY = "src/recoryn/storage/chunks.py", "src/recoryn/storage/library.py"
TEST = "tests/integration/test_seal_mutex.py"


def base(path: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                           f"8e4e533:{path}"], capture_output=True, check=True).stdout.decode()


MUTANTS = {
    "R1": (CHUNKS, """            try:
                write_all(stream, encoded)
            except BaseException:
                stream.close()
                raise
        with stream:
            sync(stream)
""", """            try:
                write_all(stream, encoded)
                sync(stream)  # R1: descriptor fsync under the root mutex
            except BaseException:
                stream.close()
                raise
        with stream:
            pass
"""),
    "R3": (LIBRARY, """                connection.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?)",
                    (descriptor.chunk_id, descriptor.session_id, descriptor.relative_path, encoded),
                )
""", """                def _r3_rows() -> Iterator[tuple[str, str, str, str]]:
                    _r3 = time.perf_counter()  # R3: 0.6 s CPU inside a timed SQLite call
                    while time.perf_counter() - _r3 < 0.6:
                        _history_digest(b"r3" * 32768).digest()
                    yield (
                        descriptor.chunk_id,
                        descriptor.session_id,
                        descriptor.relative_path,
                        encoded,
                    )

                connection.executemany("INSERT INTO chunks VALUES(?,?,?,?)", _r3_rows())
"""),
    "MW0": (TEST, """    monkeypatch.setattr(chunks, "sync", sync)
""", """    pass  # MW0: chunks.sync is not wrapped
"""),
}
ident, tree = sys.argv[1], pathlib.Path(sys.argv[2])
originals = {CHUNKS: base(CHUNKS), LIBRARY: base(LIBRARY), TEST: CAND.read_text(encoding="utf-8")}
for rel, text in originals.items():
    (tree / rel).write_bytes(text.encode("utf-8"))
if ident != "RESTORE":
    rel, old, new = MUTANTS[ident]
    assert originals[rel].count(old) == 1, (ident, originals[rel].count(old))
    mutated = originals[rel].replace(old, new, 1)
    compile(mutated, rel, "exec")
    (tree / rel).write_bytes(mutated.encode("utf-8"))
for pyc in tree.rglob("__pycache__/*.pyc"):
    if pyc.stem.split(".")[0] in ("chunks", "library", "test_seal_mutex"):
        pyc.unlink()
print(ident, {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest()[:16] for rel in originals})
