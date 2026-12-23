"""CI-TIMING-01 r2 (decisions-r2): r1 candidate test 64db5e5f -> r2 candidate.
CIT01R-01 wording, -02 SQLite null without a meter, -03 risk wording and writer root-acquire
wait, -04 (a) outside-lock wiring control and (c) release in finally, -05 per-hold CPU check.
Every replacement must match exactly once; the result is formatted by the repository's ruff."""
import hashlib
import pathlib
import subprocess

REPO = pathlib.Path("D:/project/Recoryn")
SRC = REPO / "build/ci-timing-01/candidate/tests/integration/test_seal_mutex.py"
OUT = REPO / "build/ci-timing-01/r2/candidate/tests/integration/test_seal_mutex.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("64db5e5f102ebca6"), "r1 candidate"
E = [
    # CIT01R-02/03: metered flag and acquire waits.
    ('''    SQLiteCallMeter) and the thread's CPU time (CI-TIMING-01). The attributable hold is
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
''', '''    SQLiteCallMeter) and the thread's CPU time (CI-TIMING-01). The attributable hold is
    the wall clock minus that SQLite time, as tests/integration/test_unfinished_recovery.py
    judges management holds (db2edae). Without a SQLiteCallMeter the SQLite time is unknown
    (printed as null). The wait before each outermost acquire is recorded too."""

    def __init__(self, lock: Any) -> None:
        self.lock = lock
        self.local = threading.local()
        self.holds: list[tuple[str, float]] = []
        self.details: list[dict[str, Any]] = []
        self.waits: list[tuple[str, float]] = []
        self.sql_metered = False  # set by the first SQLiteCallMeter forwarding to this meter
        self.guard = threading.Lock()

    def __enter__(self) -> RootHoldMeter:
        outermost = getattr(self.local, "depth", 0) == 0
        asked = time.perf_counter()
        self.lock.acquire()
        depth = getattr(self.local, "depth", 0)
        if depth == 0:
            self.local.started = time.perf_counter()
            if outermost:
                with self.guard:
                    self.waits.append(
                        (threading.current_thread().name, self.local.started - asked)
                    )
'''),
    # CIT01R-04 (c): the release cannot be skipped by a recording error.
    ('''    def __exit__(self, *exc: Any) -> None:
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
''', '''    def __exit__(self, *exc: Any) -> None:
        self.local.depth -= 1
        try:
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
        finally:
            self.lock.release()  # never keep the root mutex because recording failed
'''),
    ('''    def longest_detail(self, prefix: str) -> dict[str, Any] | None:
''', '''    def longest_cpu(self, prefix: str) -> float:
        with self.guard:
            return max(
                (d["cpu_seconds"] for d in self.details if d["thread"].startswith(prefix)),
                default=0.0,
            )

    def longest_wait(self, prefix: str) -> float:
        with self.guard:
            return max((s for name, s in self.waits if name.startswith(prefix)), default=0.0)

    def wait_p99(self, prefix: str) -> float:
        with self.guard:
            values = sorted(s for name, s in self.waits if name.startswith(prefix))
        return values[min(len(values) - 1, int(len(values) * 0.99))] if values else 0.0

    def longest_detail(self, prefix: str) -> dict[str, Any] | None:
'''),
    ('''        Each is [thread, wall, SQLite, CPU seconds, product frames where it ended], so a slow
        CI hold shows its cause."""
        with self.guard:
            return [
                [
                    d["thread"],
                    round(d["seconds"], 4),
                    round(d["sqlite_seconds"], 4),
''', '''        Each is [thread, wall, SQLite, CPU seconds, product frames where it ended], so a slow
        CI hold shows its cause. SQLite is null when no SQLiteCallMeter was installed."""
        with self.guard:
            return [
                [
                    d["thread"],
                    round(d["seconds"], 4),
                    round(d["sqlite_seconds"], 4) if self.sql_metered else None,
'''),
    ('''        self.target = target
        self.meter = meter
        self.delay = delay
''', '''        self.target = target
        self.meter = meter
        self.delay = delay
        meter.sql_metered = True
'''),
    # CIT01R-01/03/05: judgement comment.
    ('''#   of test_unfinished_recovery.py, db2edae). The sealer registers each chunk with a WAL
#   commit under the mutex (synchronous=FULL); on CI disks that commit alone held it 0.52 s
#   (dbff6b4, 3.13) and 3.61 s (d2c4f07, 3.11). Wall clock, SQLite and CPU time are still
#   printed for every long hold. A slow commit dropping capture blocks is a storage risk this
#   test does not close. Moving preparation (sync, read-back verification) under the mutex
#   is judged by structure: the sealer never calls chunks.sync or _verified while holding it.
''', '''#   of test_unfinished_recovery.py, db2edae). On CI the sealer's wall-clock hold reached
#   0.52 s (dbff6b4, 3.13), 0.82 s (7a849e2, 3.13) and 3.61 s (d2c4f07, 3.11); its in-lock
#   WAL commit (synchronous=FULL) is the most likely cause, not yet measured by component.
#   Each sealer hold's CPU time must also stay under the bound, so Python run inside a
#   SQLite call cannot hide behind the subtraction. Wall clock, SQLite, CPU and the product
#   frames are printed for every long hold, with the writer's root-acquire wait. Moving
#   preparation (sync, read-back verification) under the mutex is judged by structure, with
#   an outside-lock wiring check. Slow disks can still drop capture blocks
#   (DEF-G15-SLOWDISK, S2, owner G-P17): through the consumer's per-block fsync throughput
#   and possibly the sealer's in-lock commit; this test does not close that risk.
'''),
    ('''SEALER_LOCKED = ("sealer_locked_sync", "sealer_locked_verify")
''', '''SEALER_LOCKED = ("sealer_locked_sync", "sealer_locked_verify")
SEALER_WIRING = ("sealer_unlocked_sync", "sealer_unlocked_verify")  # positive controls
'''),
    ('''    seen: dict[str, list[str]] = {kind: [] for kind in STRUCTURE + SEALER_LOCKED}
''', '''    seen: dict[str, list[str]] = {
        kind: [] for kind in STRUCTURE + SEALER_LOCKED + SEALER_WIRING
    }
'''),
    # CIT01R-04 (a): the same wrappers see the sealer's normal outside-lock calls.
    ('''    def sealer_locked() -> bool:
        return measured.holding() and threading.current_thread().name.startswith("recoryn-sealer-")

    def sync(stream: Any) -> None:
        if sealer_locked():
            note("sealer_locked_sync")
        original_sync(stream)

    def verified(*args: Any) -> Any:
        note("verify")
        if sealer_locked():
            note("sealer_locked_verify")
        return original_verified(*args)
''', '''    def sealer_note(kind: str) -> None:
        if threading.current_thread().name.startswith("recoryn-sealer-"):
            note(f"sealer_locked_{kind}" if measured.holding() else f"sealer_unlocked_{kind}")

    def sync(stream: Any) -> None:
        sealer_note("sync")
        original_sync(stream)

    def verified(*args: Any) -> Any:
        note("verify")
        sealer_note("verify")
        return original_verified(*args)
'''),
    ('''            "sealer_longest_hold": {
''', '''            "sealer_root_cpu_max_s": round(measured.longest_cpu("recoryn-sealer-"), 4),
            "writer_root_wait_max_s": round(measured.longest_wait("recoryn-writer-"), 4),
            "writer_root_wait_p99_s": round(measured.wait_p99("recoryn-writer-"), 4),
            "sealer_unlocked_sync": len(seen["sealer_unlocked_sync"]),
            "sealer_unlocked_verify": len(seen["sealer_unlocked_verify"]),
            "sealer_longest_hold": {
'''),
    ('''        assert len(seen["seal"]) == len(seen["register"]) >= 1  # the sealer did the work
        assert all(0 <= d["sqlite_seconds"] <= d["seconds"] for d in measured.details)
        assert measured.longest_attributable("recoryn-sealer-") < HOLD_LIMIT_SECONDS
        if commit_delay:
            # The injected delay ran inside a sealer hold and was counted as SQLite time.
            longest = measured.longest_detail("recoryn-sealer-")
            assert longest is not None and longest["sqlite_seconds"] >= commit_delay
            assert longest["seconds"] >= commit_delay
''', '''        assert len(seen["seal"]) == len(seen["register"]) >= 1  # the sealer did the work
        # Wiring: the probes see each seal's preparation outside the mutex (sync, verify).
        assert len(seen["sealer_unlocked_sync"]) >= len(seen["seal"])
        assert len(seen["sealer_unlocked_verify"]) >= len(seen["seal"])
        assert all(0 <= d["sqlite_seconds"] <= d["seconds"] for d in measured.details)
        assert measured.longest_attributable("recoryn-sealer-") < HOLD_LIMIT_SECONDS
        assert measured.longest_cpu("recoryn-sealer-") < HOLD_LIMIT_SECONDS
        if commit_delay:
            # The injected delay ran inside a sealer hold and was counted as SQLite time
            # (a 50 ms margin below the injected value for timer granularity).
            longest = measured.longest_detail("recoryn-sealer-")
            assert longest is not None and longest["sqlite_seconds"] >= commit_delay - 0.05
            assert longest["seconds"] >= commit_delay - 0.05
'''),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:70], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
subprocess.run([str(REPO / ".venv/Scripts/python.exe"), "-m", "ruff", "format", "-q", str(OUT)],
               cwd=REPO, check=True)
data = OUT.read_bytes()
print(len(data), hashlib.sha256(data).hexdigest())
