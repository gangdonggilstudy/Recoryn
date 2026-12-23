"""CI-TIMING-01 r2 recheck mutants on the LF copy (main 8a11ecf + r2 candidate test).
usage: mutants.py <R1|R3|MW0|MW1|MCPUWALL|RESTORE> <tree>
R1, R3: review-root-r1 definitions (also used by the author r2), applied to 8a11ecf.
MW0: test does not wrap chunks.sync (outside-lock sync wiring must fail).
MW1 (recheck): test does not wrap chunks._verified (outside-lock verify wiring must fail).
MCPUWALL (recheck): the per-hold "CPU" is the hold's wall clock (CPU auxiliary check on wall).
"""
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path("D:/project/Recoryn")
CAND = REPO / "build/ci-timing-01/r2/candidate/tests/integration/test_seal_mutex.py"
CAND_SHA = "41b053082afc3e6a90cf53e30d2426866983b01c5dedc1ee78ad33ea611ee8a1"
CHUNKS, LIBRARY = "src/recoryn/storage/chunks.py", "src/recoryn/storage/library.py"
TEST = "tests/integration/test_seal_mutex.py"


def base(path: str) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                           f"8a11ecf:{path}"], capture_output=True, check=True).stdout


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
    "MW1": (TEST, """    monkeypatch.setattr(chunks, "_verified", verified)
""", """    pass  # MW1: chunks._verified is not wrapped
"""),
    "MCPUWALL": (TEST, """                    "cpu_seconds": time.thread_time() - self.local.cpu_started,
""", """                    "cpu_seconds": elapsed,  # MCPUWALL: CPU check judged on wall time
"""),
}
ident, tree = sys.argv[1], pathlib.Path(sys.argv[2])
cand = CAND.read_bytes()
assert hashlib.sha256(cand).hexdigest() == CAND_SHA
originals = {CHUNKS: base(CHUNKS), LIBRARY: base(LIBRARY), TEST: cand}
for rel, data in originals.items():
    (tree / rel).write_bytes(data)
if ident != "RESTORE":
    rel, old, new = MUTANTS[ident]
    text = originals[rel].decode("utf-8")
    assert text.count(old) == 1, (ident, text.count(old))
    mutated = text.replace(old, new, 1)
    compile(mutated, rel, "exec")
    (tree / rel).write_bytes(mutated.encode("utf-8"))
print(ident, {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest()[:16] for rel in originals})
