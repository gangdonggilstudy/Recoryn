"""CI-TIMING-01 candidate: tests/integration/test_seal_mutex.py (HEAD e76cf56 blob d6945bf6).
Judge the sealer's attributable root hold (wall clock minus actual SQLite call time, the
db2edae precedent), add structural sealer checks, record the hold breakdown, and add one
positive-control row. Every replacement must match exactly once."""
import hashlib
import pathlib
import subprocess

REPO = pathlib.Path("D:/project/Recoryn")
OUT = REPO / "build/ci-timing-01/candidate/tests/integration/test_seal_mutex.py"
text = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                       "e76cf56:tests/integration/test_seal_mutex.py"],
                      capture_output=True, check=True).stdout.decode("utf-8")
E = [
    ("import time\nfrom collections.abc", "import time\nimport traceback\nfrom collections.abc"),
    # 1. RootHoldMeter: SQLite time and CPU time per outermost hold.
    ('''class RootHoldMeter:
    """Outermost root-mutex ownership per thread, excluding wait time."""

    def __init__(self, lock: Any) -> None:
        self.lock = lock
        self.local = threading.local()
        self.holds: list[tuple[str, float]] = []
        self.guard = threading.Lock()

    def __enter__(self) -> RootHoldMeter:
        self.lock.acquire()
        depth = getattr(self.local, "depth", 0)
        if depth == 0:
            self.local.started = time.perf_counter()
        self.local.depth = depth + 1
        return self

    def __exit__(self, *exc: Any) -> None:
        self.local.depth -= 1
        if self.local.depth == 0:
            elapsed = time.perf_counter() - self.local.started
            with self.guard:
                self.holds.append((threading.current_thread().name, elapsed))
        self.lock.release()
''', '''class RootHoldMeter:
    """Outermost root-mutex ownership per thread, excluding wait time.

    Each hold also records the union of the actual SQLite call intervals inside it (via
    SQLiteCallMeter) and the thread's CPU time (CI-TIMING-01). The attributable hold is
    the wall clock minus that SQLite time, as tests/integration/test_unfinished_recovery.py
    judges management holds (db2edae)."""

    def __init__(self, lock: Any) -> None:
        self.lock = lock
        self.local = threading.local()
        self.holds: list[tuple[str, float]] = []
        self.details: list[dict[str, Any]] = []
        self.guard = threading.Lock()

    def __enter__(self) -> RootHoldMeter:
        self.lock.acquire()
        depth = getattr(self.local, "depth", 0)
        if depth == 0:
            self.local.started = time.perf_counter()
            self.local.cpu_started = time.thread_time()
            self.local.sqlite_seconds = 0.0
            self.local.sql_depth = 0
        self.local.depth = depth + 1
        return self

    def __exit__(self, *exc: Any) -> None:
        self.local.depth -= 1
        if self.local.depth == 0:
            elapsed = time.perf_counter() - self.local.started
            name = threading.current_thread().name
            detail = {
                "thread": name,
                "seconds": elapsed,
                "sqlite_seconds": self.local.sqlite_seconds,
                "cpu_seconds": time.thread_time() - self.local.cpu_started,
                "attributable_seconds": elapsed - self.local.sqlite_seconds,
            }
            if elapsed >= DIAGNOSTIC_SECONDS:  # where a long hold ended (product frames)
                detail["site"] = [
                    f"{frame.name}:{frame.lineno}"
                    for frame in traceback.extract_stack(limit=10)
                    if f"{os.sep}recoryn{os.sep}" in frame.filename
                ]
            with self.guard:
                self.holds.append((name, elapsed))
                self.details.append(detail)
        self.lock.release()

    def sqlite_call(self, call: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        """Run one SQLite call; inside a hold, add its outermost interval to the hold."""
        if not self.holding():
            return call(*args, **kwargs)
        depth = self.local.sql_depth
        self.local.sql_depth = depth + 1
        started = time.perf_counter() if depth == 0 else 0.0
        try:
            return call(*args, **kwargs)
        finally:
            self.local.sql_depth = depth
            if depth == 0:
                self.local.sqlite_seconds += time.perf_counter() - started
'''),
    ('''    def p99(self, prefix: str) -> float:
''', '''    def longest_attributable(self, prefix: str) -> float:
        with self.guard:
            return max(
                (d["attributable_seconds"] for d in self.details if d["thread"].startswith(prefix)),
                default=0.0,
            )

    def longest_detail(self, prefix: str) -> dict[str, Any] | None:
        """The breakdown of the longest wall-clock hold of these threads."""
        with self.guard:
            details = [d for d in self.details if d["thread"].startswith(prefix)]
        return max(details, key=lambda d: d["seconds"], default=None)

    def p99(self, prefix: str) -> float:
'''),
    ('''    def long_holds(self) -> list[list[Any]]:
        """Diagnostic record only: holds of DIAGNOSTIC_SECONDS or more, never judged."""
        with self.guard:
            return [[n, round(s, 4)] for n, s in self.holds if s >= DIAGNOSTIC_SECONDS]
''', '''    def long_holds(self) -> list[list[Any]]:
        """Diagnostic record only: holds of DIAGNOSTIC_SECONDS or more, never judged.
        Each is [thread, wall, SQLite, CPU seconds, product frames where it ended], so a slow
        CI hold shows its cause."""
        with self.guard:
            return [
                [
                    d["thread"],
                    round(d["seconds"], 4),
                    round(d["sqlite_seconds"], 4),
                    round(d["cpu_seconds"], 4),
                    d.get("site", []),
                ]
                for d in self.details
                if d["seconds"] >= DIAGNOSTIC_SECONDS
            ]


class SQLiteCallMeter:
    """Forward connection/cursor calls; time only the SQLite call itself (db2edae).

    ``delay(name)`` runs inside the timed call, so an injected delay is SQLite time."""

    def __init__(
        self, target: Any, meter: RootHoldMeter, delay: Callable[[str], None] | None = None
    ) -> None:
        self.target = target
        self.meter = meter
        self.delay = delay

    def __getattr__(self, name: str) -> Any:
        value = getattr(self.target, name)
        if not callable(value):
            if isinstance(value, sqlite3.Connection):
                return SQLiteCallMeter(value, self.meter, self.delay)
            return value

        def forwarded(*args: Any, **kwargs: Any) -> Any:
            def call() -> Any:
                if self.delay is not None:
                    self.delay(name)
                return value(*args, **kwargs)

            result = self.meter.sqlite_call(call)
            if result is self.target:
                return self
            if isinstance(result, sqlite3.Cursor):
                return SQLiteCallMeter(result, self.meter, self.delay)
            return result

        return forwarded

    def __iter__(self) -> SQLiteCallMeter:
        return self

    def __next__(self) -> Any:
        return self.meter.sqlite_call(next, self.target)
'''),
    # 2. Judgement comment.
    ('''# - Holds of DIAGNOSTIC_SECONDS or more are printed with each measurement and never fail.
HOLD_LIMIT_SECONDS = 0.5
''', '''# - Holds of DIAGNOSTIC_SECONDS or more are printed with each measurement and never fail.
# - CI-TIMING-01: in LAT the sealer bound applies to its attributable hold, the wall clock
#   minus the actual SQLite calls inside it (same method and value as the management bound
#   of test_unfinished_recovery.py, db2edae). The sealer registers each chunk with a WAL
#   commit under the mutex (synchronous=FULL); on CI disks that commit alone held it 0.52 s
#   (dbff6b4, 3.13) and 3.61 s (d2c4f07, 3.11). Wall clock, SQLite and CPU time are still
#   printed for every long hold. A slow commit dropping capture blocks is a storage risk this
#   test does not close. Moving preparation (sync, read-back verification) under the mutex
#   is judged by structure: the sealer never calls chunks.sync or _verified while holding it.
HOLD_LIMIT_SECONDS = 0.5
'''),
    # 3. Structure: the sealer never syncs or verifies under the root mutex.
    ('''STRUCTURE = ("seal", "register", "verify", "decode", "locked_journal_read")
''', '''STRUCTURE = ("seal", "register", "verify", "decode", "locked_journal_read")
SEALER_LOCKED = ("sealer_locked_sync", "sealer_locked_verify")
'''),
    ('''    seen: dict[str, list[str]] = {kind: [] for kind in STRUCTURE}
    guard = threading.Lock()
    original_seal = ChunkWriter.seal
''', '''    seen: dict[str, list[str]] = {kind: [] for kind in STRUCTURE + SEALER_LOCKED}
    guard = threading.Lock()
    original_seal = ChunkWriter.seal
    original_sync = chunks.sync
'''),
    ('''    def verified(*args: Any) -> Any:
        note("verify")
        return original_verified(*args)
''', '''    def sealer_locked() -> bool:
        return measured.holding() and threading.current_thread().name.startswith(
            "recoryn-sealer-"
        )

    def sync(stream: Any) -> None:
        if sealer_locked():
            note("sealer_locked_sync")
        original_sync(stream)

    def verified(*args: Any) -> Any:
        note("verify")
        if sealer_locked():
            note("sealer_locked_verify")
        return original_verified(*args)
'''),
    ('''    monkeypatch.setattr(chunks, "_verified", verified)
''', '''    monkeypatch.setattr(chunks, "_verified", verified)
    monkeypatch.setattr(chunks, "sync", sync)
'''),
    ('''    counts["locked_journal_reads"] = len(seen["locked_journal_read"])
    return counts
''', '''    counts["locked_journal_reads"] = len(seen["locked_journal_read"])
    for kind in SEALER_LOCKED:
        counts[kind] = len(seen[kind])
    return counts
'''),
    # 4. LAT rows: commit delay axis and the positive-control row.
    ('''LAT = [
    pytest.param(seal, append, 1, id=f"G15-LAT-seal{seal:g}-append{int(append * 1000)}ms")
    for append in (0.0, 0.005)
    for seal in (0.0, 0.2, 1.0, 3.0)
] + [
    # G05R-02 observation O1: two tracks lost frames on HEAD even without tombstones.
    pytest.param(seal, 0.0, 2, id=f"G15-LAT2-two-tracks-seal{seal:g}")
    for seal in (0.0, 1.0)
]


@pytest.mark.parametrize(("seal_delay", "append_delay", "track_count"), LAT)
def test_injected_latency_keeps_the_root_mutex_short(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    seal_delay: float,
    append_delay: float,
    track_count: int,
) -> None:
    root = tmp_path / "library"
    with Library(root) as library:
        measured = meter(monkeypatch, library)
''', '''LAT = [
    pytest.param(seal, append, 1, 0.0, id=f"G15-LAT-seal{seal:g}-append{int(append * 1000)}ms")
    for append in (0.0, 0.005)
    for seal in (0.0, 0.2, 1.0, 3.0)
] + [
    # G05R-02 observation O1: two tracks lost frames on HEAD even without tombstones.
    pytest.param(seal, 0.0, 2, 0.0, id=f"G15-LAT2-two-tracks-seal{seal:g}")
    for seal in (0.0, 1.0)
] + [
    # CI-TIMING-01 positive control: a slow commit under the mutex, as on CI disks, stays
    # SQLite time; the attributable hold must still be short.
    pytest.param(0.0, 0.0, 1, 0.7, id="G15-LATQ-seal0-commit700ms"),
]


@pytest.mark.parametrize(("seal_delay", "append_delay", "track_count", "commit_delay"), LAT)
def test_injected_latency_keeps_the_root_mutex_short(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    seal_delay: float,
    append_delay: float,
    track_count: int,
    commit_delay: float,
) -> None:
    root = tmp_path / "library"
    with Library(root) as library:
        measured = meter(monkeypatch, library)

        def slow_commit(name: str) -> None:
            if (
                commit_delay
                and name == "commit"
                and threading.current_thread().name.startswith("recoryn-sealer-")
            ):
                time.sleep(commit_delay)  # a slow WAL commit while the sealer holds the mutex

        monkeypatch.setattr(
            library, "_connection", SQLiteCallMeter(library._connection, measured, slow_commit)
        )
'''),
    ('''            "sealer_root_max_s": round(measured.longest("recoryn-sealer-"), 4),
            "rejected_blocks": sum(rejected.values()),
''', '''            "sealer_root_max_s": round(measured.longest("recoryn-sealer-"), 4),
            "sealer_root_attributable_max_s": round(
                measured.longest_attributable("recoryn-sealer-"), 4
            ),
            "sealer_longest_hold": {
                key: round(value, 4) if isinstance(value, float) else value
                for key, value in (measured.longest_detail("recoryn-sealer-") or {}).items()
                if key != "thread"
            },
            "commit_delay_s": commit_delay,
            "rejected_blocks": sum(rejected.values()),
'''),
    ('''        # Structure, the sealer bound and conservation carry the verdict. The consumer's
        # hold and the rejected blocks are measurements (CI disks: section 17).
        assert {key: measurement[key] for key in structure_counts(seen)} == dict.fromkeys(
            structure_counts(seen), 0
        )
        assert len(seen["seal"]) == len(seen["register"]) >= 1  # the sealer did the work
        assert measurement["sealer_root_max_s"] < HOLD_LIMIT_SECONDS
''', '''        # Structure, the sealer bound and conservation carry the verdict. The consumer's
        # hold and the rejected blocks are measurements (CI disks: section 17). The sealer
        # bound applies to its attributable hold (CI-TIMING-01, section 18).
        assert {key: measurement[key] for key in structure_counts(seen)} == dict.fromkeys(
            structure_counts(seen), 0
        )
        assert len(seen["seal"]) == len(seen["register"]) >= 1  # the sealer did the work
        assert all(0 <= d["sqlite_seconds"] <= d["seconds"] for d in measured.details)
        assert measured.longest_attributable("recoryn-sealer-") < HOLD_LIMIT_SECONDS
        if commit_delay:
            # The injected delay ran inside a sealer hold and was counted as SQLite time.
            longest = measured.longest_detail("recoryn-sealer-")
            assert longest is not None and longest["sqlite_seconds"] >= commit_delay
            assert longest["seconds"] >= commit_delay
'''),
]
E.append((
    "    assert len(CRASH) == 7 and len(LAT) == 8 + 2 and len(SEALER_ERRORS) == 2\n",
    "    # LAT: 8 one-track + 2 two-track + 1 slow-commit positive control (CI-TIMING-01)\n"
    "    assert len(CRASH) == 7 and len(LAT) == 8 + 2 + 1 and len(SEALER_ERRORS) == 2\n",
))
E.append((
    "    assert len(ids) == len(set(ids)) == 28 + 7 + 10 + 3 + 49 + 2 + 2\n",
    "    assert len(ids) == len(set(ids)) == 28 + 7 + 11 + 3 + 49 + 2 + 2\n",
))
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:70], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
# Layout only: the repository's ruff (pyproject.toml line length) formats the result.
subprocess.run([str(REPO / ".venv/Scripts/python.exe"), "-m", "ruff", "format", "-q", str(OUT)],
               cwd=REPO, check=True)
data = OUT.read_bytes()
print(len(data), hashlib.sha256(data).hexdigest())
