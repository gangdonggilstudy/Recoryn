"""CI-TIMING-01 root review r1: reviewer's own mutants on tree-mut (LF, 8e4e533 + candidate).

usage: mutants.py <R1|R2|R3|RESTORE>
Each run restores chunks.py and library.py to 8e4e533 bytes first, then applies one mutant.
R1  descriptor fsync (chunks.sync) moved inside the sealer's root section of _prepare
R2  0.6 s CPU-bound hashing (non-SQLite) inside register_chunk's transaction, under root,
    between two SQLite calls (must stay attributable)
R3  fooling probe: the same 0.6 s CPU work, but run from a lazy parameter generator that
    sqlite3 consumes inside executemany (Python work inside a timed SQLite call)
"""

import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path("D:/project/Recoryn")
TREE = REPO / "build/ci-timing-01/review-root-r1/tree-mut"
CHUNKS = "src/recoryn/storage/chunks.py"
LIBRARY = "src/recoryn/storage/library.py"
BASE = "8e4e533"

MUTANTS = {
    "R1": (
        CHUNKS,
        """            try:
                write_all(stream, encoded)
            except BaseException:
                stream.close()
                raise
        with stream:
            sync(stream)
""",
        """            try:
                write_all(stream, encoded)
                sync(stream)  # R1: descriptor fsync under the root mutex
            except BaseException:
                stream.close()
                raise
        with stream:
            pass
""",
    ),
    "R2": (
        LIBRARY,
        """                if overlap is not None:
                    raise StateConflict("Overlapping source sequence ranges")
                connection.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?)",
""",
        """                if overlap is not None:
                    raise StateConflict("Overlapping source sequence ranges")
                _r2 = time.perf_counter()  # R2: 0.6 s CPU hashing under root, between SQL
                while time.perf_counter() - _r2 < 0.6:
                    _history_digest(b"r2" * 32768).digest()
                connection.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?)",
""",
    ),
    "R3": (
        LIBRARY,
        """                connection.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?)",
                    (descriptor.chunk_id, descriptor.session_id, descriptor.relative_path, encoded),
                )
""",
        """                def _r3_rows() -> Iterator[tuple[str, str, str, str]]:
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
""",
    ),
}


def base(path: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:{path}"],
        capture_output=True,
        check=True,
    ).stdout


ident = sys.argv[1]
for rel in (CHUNKS, LIBRARY):
    (TREE / rel).write_bytes(base(rel))
if ident != "RESTORE":
    rel, old, new = MUTANTS[ident]
    text = base(rel).decode("utf-8")
    assert text.count(old) == 1, (ident, text.count(old))
    mutated = text.replace(old, new, 1)
    compile(mutated, rel, "exec")
    (TREE / rel).write_bytes(mutated.encode("utf-8"))
print(
    ident,
    {
        rel: hashlib.sha256((TREE / rel).read_bytes()).hexdigest()[:16]
        for rel in (CHUNKS, LIBRARY, "tests/integration/test_seal_mutex.py")
    },
)
