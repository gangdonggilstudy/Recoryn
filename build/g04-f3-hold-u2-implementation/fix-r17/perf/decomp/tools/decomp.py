"""Decompose per-trace time of the G05 depth-4 worker path (instrumentation only).

Runs tests.property.test_pending_deletion_case_space.worker_main (the code each pytest
worker child runs) in this one process over a deterministic slice of the depth-4 trace
indexes. Every wrapper is installed on already-imported objects in this process only; no
product or test file is changed.

modes
  plain     only a perf_counter around run_trace (unperturbed per-trace wall)
  full      timing/counting wrappers, a sqlite3 statement trace callback, a sqlite3.Connection
            subclass (via connect(factory=...)) that times close/execute, and a raw sqlite3
            micro-benchmark on a template clone after the traces
  cprofile  plain + cProfile around worker_main; writes pstats text to --out

usage
  python -I -W error::ResourceWarning decomp.py --tree T --work W --out O --label L
         --mode plain|full|cprofile [--stride 40] [--offset 0] [--limit 0] [--micro 300]
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import shutil
import sqlite3
import statistics
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

parser = argparse.ArgumentParser()
parser.add_argument("--tree", required=True)
parser.add_argument("--work", required=True)
parser.add_argument("--out", required=True)
parser.add_argument("--label", required=True)
parser.add_argument("--mode", choices=("plain", "full", "cprofile"), required=True)
parser.add_argument("--stride", type=int, default=40)
parser.add_argument("--offset", type=int, default=0)
parser.add_argument("--limit", type=int, default=0)
parser.add_argument("--micro", type=int, default=300)
args = parser.parse_args()

tree = Path(args.tree).resolve()
work = Path(args.work)
out = Path(args.out)
sys.path[:0] = [str(tree / "src"), str(tree)]
os.chdir(tree)
work.mkdir(parents=True, exist_ok=False)
FULL = args.mode == "full"
perf = time.perf_counter
process_started = perf()

# ---------------------------------------------------------------- timing machinery
stats: dict[str, list[float]] = collections.defaultdict(lambda: [0, 0.0, 0.0])  # n, incl, self
contexts: dict[tuple[str, str], list[float]] = collections.defaultdict(lambda: [0, 0.0])
callers: dict[tuple[str, str], list[float]] = collections.defaultdict(lambda: [0, 0.0])
sql: collections.Counter[str] = collections.Counter()
threads: set[int] = set()
_tls = threading.local()
_stems: dict[str, str] = {}
CONTEXT_PREFIXES = (
    "owner._open",
    "owner._configure",
    "owner._scalar",
    "owner.try_borrow",
    "identity.check",
    "loan.release",
    "loan._check",
    "cursor._check",
    "Library._db",
    "check_path@",
)


def _stack() -> list[list[Any]]:
    try:
        return _tls.stack  # type: ignore[no-any-return]
    except AttributeError:
        _tls.stack = []
        threads.add(threading.get_ident())
        return _tls.stack  # type: ignore[no-any-return]


def call(name: str, caller: str | None, fn: Callable[..., Any], a: tuple, k: dict) -> Any:
    stack = _stack()
    frame = [name, 0.0, name.startswith(CONTEXT_PREFIXES)]
    stack.append(frame)
    began = perf()
    try:
        return fn(*a, **k)
    finally:
        elapsed = perf() - began
        stack.pop()
        if stack:
            stack[-1][1] += elapsed
        record = stats[name]
        record[0] += 1
        record[1] += elapsed
        record[2] += elapsed - frame[1]
        chain = ">".join([item[0] for item in stack if item[2]]) or "-"
        record = contexts[(name, chain)]
        record[0] += 1
        record[1] += elapsed
        if caller is not None:
            record = callers[(name, caller)]
            record[0] += 1
            record[1] += elapsed


def _caller(depth: int = 2) -> str:
    frame = sys._getframe(depth)
    code = frame.f_code
    stem = _stems.get(code.co_filename)
    if stem is None:
        stem = _stems[code.co_filename] = os.path.basename(code.co_filename).removesuffix(".py")
    return f"{stem}:{code.co_name}"


def wrap(fn: Callable[..., Any], name: str | Callable[..., str], *, want_caller: bool = False) -> Any:
    dynamic = callable(name)

    def wrapper(*a: Any, **k: Any) -> Any:
        label = name(a, k) if dynamic else name  # type: ignore[operator]
        return call(label, _caller() if want_caller else None, fn, a, k)

    wrapper.__wrapped__ = fn  # type: ignore[attr-defined]
    wrapper._rcy = True  # type: ignore[attr-defined]
    wrapper.__name__ = getattr(fn, "__name__", "wrapped")
    wrapper.__qualname__ = getattr(fn, "__qualname__", wrapper.__name__)
    return wrapper


installed: list[str] = []
absent: list[str] = []


def patch(cls: type | None, attr: str, name: Any, *, want_caller: bool = False) -> None:
    label = f"{getattr(cls, '__name__', '<missing>')}.{attr}"
    raw = None if cls is None else cls.__dict__.get(attr)
    if raw is None:
        absent.append(label)
        return
    if isinstance(raw, staticmethod):
        setattr(cls, attr, staticmethod(wrap(raw.__func__, name, want_caller=want_caller)))
    elif isinstance(raw, classmethod):
        setattr(cls, attr, classmethod(wrap(raw.__func__, name, want_caller=want_caller)))
    elif isinstance(raw, property):
        fget = wrap(raw.fget, name, want_caller=want_caller)  # type: ignore[arg-type]
        setattr(cls, attr, property(fget, raw.fset, raw.fdel, raw.__doc__))
    else:
        setattr(cls, attr, wrap(raw, name, want_caller=want_caller))
    installed.append(label)


# ---------------------------------------------------------------- sqlite3 hooks (full only)
_orig_connect = sqlite3.connect


class TimedConnection(sqlite3.Connection):
    _rcy_ro = False

    def close(self) -> None:
        name = "conn.close:ro" if self._rcy_ro else "conn.close:rw"
        return call(name, None, sqlite3.Connection.close, (self,), {})  # type: ignore[no-any-return]

    def execute(self, *a: Any) -> sqlite3.Cursor:
        name = "conn.execute:ro" if self._rcy_ro else "conn.execute:rw"
        return call(name, None, sqlite3.Connection.execute, (self, *a), {})  # type: ignore[no-any-return]

    def executemany(self, *a: Any) -> sqlite3.Cursor:
        name = "conn.executemany:ro" if self._rcy_ro else "conn.executemany:rw"
        return call(name, None, sqlite3.Connection.executemany, (self, *a), {})  # type: ignore[no-any-return]


def _tracer(ro: bool) -> Callable[[str], None]:
    tag = "ro" if ro else "rw"

    def traced(statement: str) -> None:
        sql["total"] += 1
        sql["conn:" + tag] += 1
        words = statement.split(None, 2)
        if not words:
            kind = "<empty>"
        elif words[0].upper() == "PRAGMA" and len(words) > 1:
            kind = "PRAGMA " + words[1].split("=")[0].lower()
        else:
            kind = words[0].upper()
        sql["kind:" + kind] += 1
        sql[f"kind@{tag}:" + kind] += 1

    return traced


def connect(*a: Any, **k: Any) -> sqlite3.Connection:
    database = a[0] if a else k.get("database", "")
    ro = "mode=ro" in str(database)
    if "factory" not in k and len(a) < 6:
        k["factory"] = TimedConnection
    name = "sqlite3.connect:ro" if ro else "sqlite3.connect:rw"
    connection = call(name, _caller(), _orig_connect, a, k)
    if isinstance(connection, TimedConnection):
        connection._rcy_ro = ro
    connection.set_trace_callback(_tracer(ro))
    return connection  # type: ignore[no-any-return]


if FULL:
    sqlite3.connect = connect  # type: ignore[assignment]

# ---------------------------------------------------------------- imports from the tree
import recoryn  # noqa: E402
from recoryn.storage import Library  # noqa: E402
from recoryn.storage import _safe  # noqa: E402

import tests.property.test_pending_deletion_case_space as m  # noqa: E402

try:
    from recoryn.storage import _library_db as sqlmod  # noqa: E402
except ImportError:
    sqlmod = None  # BASE has no U2 lane module
_orig_check_path = _safe.check_path
_orig_identity_read = None if sqlmod is None else sqlmod._DatabaseIdentity.__dict__["read"].__func__

# ---------------------------------------------------------------- template (not measured)
template_started = perf()
template = m.build_template(work / "template" / "library", finalized=False)
assert len(m.originals(template)) == 6
template_seconds = perf() - template_started

# ---------------------------------------------------------------- wrappers (full only)
check_path_modules: list[dict[str, str]] = []


def patch_check_path() -> None:
    for modname, module in sorted(sys.modules.items()):
        if module is None or not modname.startswith(("recoryn", "tests")):
            continue
        fn = module.__dict__.get("check_path")
        if fn is None or not callable(fn) or getattr(fn, "_rcy", False):
            continue
        short = modname.removeprefix("recoryn.")
        module.check_path = wrap(fn, f"check_path@{short}", want_caller=True)  # type: ignore[attr-defined]
        check_path_modules.append({"module": modname, "defined_in": getattr(fn, "__module__", "?")})


if FULL:
    if sqlmod is not None:
        Owner, Loan, CursorLoan = sqlmod._DatabaseOwner, sqlmod._ConnectionLoan, sqlmod._CursorLoan
        patch(Owner, "_open", lambda a, k: f"owner._open:{a[1] if len(a) > 1 else k['lane']}")
        patch(
            Owner,
            "_configure",
            lambda a, k: "owner._configure:ro" if k.get("readonly") else "owner._configure:rw",
        )
        patch(Owner, "_scalar", lambda a, k: f"owner._scalar:{a[1] if len(a) > 1 else k['sql']}")
        patch(Owner, "try_borrow", lambda a, k: f"owner.try_borrow:{a[1] if len(a) > 1 else k['lane']}")
        patch(sqlmod._DatabaseIdentity, "check", "identity.check", want_caller=True)
        patch(sqlmod._DatabaseIdentity, "read", "identity.read", want_caller=True)
        patch(Loan, "release", lambda a, k: f"loan.release:{a[0].lane}")
        patch(Loan, "_check", "loan._check", want_caller=True)
        patch(CursorLoan, "_check", "cursor._check")
        patch(sqlmod._SQLAccess, "execute", "sqlaccess.execute")
        patch(sqlmod._SQLAccess, "materialize", "sqlaccess.materialize")
    else:
        for label in (
            "_DatabaseOwner._open",
            "_DatabaseOwner._configure",
            "_DatabaseOwner._scalar",
            "_DatabaseOwner.try_borrow",
            "_DatabaseIdentity.check",
            "_DatabaseIdentity.read",
            "_ConnectionLoan.release",
            "_ConnectionLoan._check",
            "_CursorLoan._check",
            "_SQLAccess.execute",
            "_SQLAccess.materialize",
        ):
            absent.append(label)
    patch(Library, "_db", "Library._db", want_caller=True)
    patch(Library, "_sql_call", "Library._sql_call")
    patch(Library, "__init__", "Library.__init__")
    patch(Library, "close", "Library.close")
    for method in (
        "delete_session",
        "retry_deletion",
        "recover_session",
        "finalize_unfinished",
        "list_sessions",
        "verify_deletion_history",
    ):
        patch(Library, method, f"Library.{method}")
    patch_check_path()
    m._export = wrap(m._export, "cli._export")
    m.clone = wrap(m.clone, "clone(copytree)")

# ---------------------------------------------------------------- per-trace wrapper (all modes)
stats.clear()
contexts.clear()
callers.clear()
sql.clear()
indexes = [index for index, seq in enumerate(m.TRACES) if len(seq) == 4]
chosen = indexes[args.offset :: args.stride]
if args.limit:
    chosen = chosen[: args.limit]
per_trace: list[dict[str, Any]] = []
original_run = m.run_trace
TRACE_KEYS = (
    "sqlite3.connect:ro",
    "sqlite3.connect:rw",
    "owner._open:R",
    "owner.try_borrow:R",
    "identity.check",
    "Library._db",
    "conn.close:ro",
)


def run_trace(index: int, template: Path, base: Path, baseline: dict[str, str]) -> str | None:
    before = {key: list(value) for key, value in stats.items()} if FULL else {}
    before_sql = sql["total"]
    began = perf()
    result = original_run(index, template, base, baseline)
    elapsed = perf() - began
    item: dict[str, Any] = {
        "id": m.TRACE_IDS[index],
        "commands": list(m.TRACES[index]),
        "seconds": round(elapsed, 5),
        "failure": result,
    }
    if FULL:
        item["sql"] = sql["total"] - before_sql
        counts = {}
        for key, value in stats.items():
            delta = value[0] - before.get(key, [0])[0]
            if delta:
                counts[key] = delta
        item["counts"] = counts
        cp = sum(
            value[1] - before.get(key, [0, 0.0])[1]
            for key, value in stats.items()
            if key.startswith("check_path@")
        )
        item["check_path_ms_incl_all"] = round(cp * 1000, 3)
    per_trace.append(item)
    return result


m.run_trace = run_trace
assigned = work / "assigned.json"
assigned.write_text(json.dumps(chosen), encoding="utf-8")
output = work / "results.json"
worker_args = [str(template), str(work / "w"), str(assigned), str(output)]
example_db = work / "w" / m.TRACE_IDS[chosen[0]] / "library" / "library.sqlite"

profile = None
if args.mode == "cprofile":
    import cProfile

    profile = cProfile.Profile()
    profile.enable()
started = perf()
m.worker_main(worker_args)
wall = perf() - started
if profile is not None:
    profile.disable()

results = json.loads(output.read_text(encoding="utf-8"))
failures = [value for value in results.values() if value is not None]
n = len(per_trace)
seconds = [item["seconds"] for item in per_trace]


def wall_summary(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    return {
        "mean": round(statistics.fmean(ordered), 5),
        "median": round(statistics.median(ordered), 5),
        "min": round(ordered[0], 5),
        "p90": round(ordered[int(0.9 * (len(ordered) - 1))], 5),
        "max": round(ordered[-1], 5),
        "sum": round(sum(ordered), 4),
    }


coverage_meta: dict[str, Any] = {"active": False}
if "coverage" in sys.modules:
    try:
        import coverage

        current = coverage.Coverage.current()
        if current is not None:
            info = dict(current.sys_info())
            coverage_meta = {
                "active": True,
                "version": coverage.__version__,
                "core": info.get("core"),
                "branch": current.config.branch,
                "source": current.config.source,
            }
    except Exception as error:  # report, never hide
        coverage_meta = {"active": "unknown", "error": repr(error)}

meta: dict[str, Any] = {
    "label": args.label,
    "mode": args.mode,
    "tree": str(tree),
    "recoryn_file": recoryn.__file__,
    "python": sys.version,
    "sqlite": sqlite3.sqlite_version,
    "coverage": coverage_meta,
    "stride": args.stride,
    "offset": args.offset,
    "limit": args.limit,
    "traces": n,
    "trace_indexes": chosen,
    "failures": len(failures),
    "failure_samples": failures[:3],
    "template_seconds": round(template_seconds, 3),
    "worker_main_wall_seconds": round(wall, 3),
    "example_db_path": str(example_db),
    "example_db_path_components": len(Path(os.path.abspath(example_db)).parts),
}

if args.mode == "cprofile":
    import io
    import pstats

    stream = io.StringIO()
    stats_view = pstats.Stats(profile, stream=stream)
    stream.write(f"# cProfile {args.label}: {n} depth-4 traces, failures={len(failures)}\n")
    stream.write(f"# worker_main wall (profiled) {wall:.3f} s; per-trace {wall_summary(seconds)}\n")
    stream.write(f"# tree {tree}\n# python {sys.version}\n\n")
    stream.write("## sorted by cumulative time (top 40)\n")
    stats_view.sort_stats("cumulative").print_stats(40)
    stream.write("\n## sorted by internal time (top 40)\n")
    stats_view.sort_stats("tottime").print_stats(40)
    text = stream.getvalue().replace(str(tree / "src") + os.sep, "<tree>/src/")
    text = text.replace(str(tree) + os.sep, "<tree>/")
    text = text.replace(sys.base_prefix + os.sep, "<python>/")
    out.write_text(text, encoding="utf-8")
    print(json.dumps({"traces": n, "failures": len(failures), "wall": round(wall, 3)}))
    sys.exit(0)

document: dict[str, Any] = {"meta": meta, "per_trace_wall_seconds": wall_summary(seconds)}

if FULL:
    late = []
    for modname, module in sorted(sys.modules.items()):
        if module is None or not modname.startswith(("recoryn", "tests")):
            continue
        fn = module.__dict__.get("check_path")
        if fn is not None and callable(fn) and not getattr(fn, "_rcy", False):
            late.append(modname)

    # -------- wrapper overhead calibration (after the traces; its stats are removed)
    def noop() -> None:
        return None

    plain_noop, wrapped_noop = noop, wrap(noop, "calibration")
    wrapped_caller = wrap(noop, "calibration", want_caller=True)
    rounds = 100_000
    began = perf()
    for _ in range(rounds):
        plain_noop()
    base_cost = perf() - began
    began = perf()
    for _ in range(rounds):
        wrapped_noop()
    wrapped_cost = perf() - began
    began = perf()
    for _ in range(rounds):
        wrapped_caller()
    caller_cost = perf() - began
    stats.pop("calibration", None)
    for key in [key for key in contexts if key[0] == "calibration"]:
        contexts.pop(key)
    for key in [key for key in callers if key[0] == "calibration"]:
        callers.pop(key)
    overhead_ns = (wrapped_cost - base_cost) / rounds * 1e9
    overhead_caller_ns = (caller_cost - base_cost) / rounds * 1e9
    wrapped_calls = sum(int(value[0]) for value in stats.values())

    def ms(value: float) -> float:
        return round(value * 1000 / n, 4)

    def ctx(name_test: Callable[[str], bool], chain_test: Callable[[str], bool]) -> tuple[int, float]:
        count, total = 0, 0.0
        for (name, chain), (c, t) in contexts.items():
            if name_test(name) and chain_test(chain):
                count += int(c)
                total += t
        return count, total

    def has(token: str) -> Callable[[str], bool]:
        return lambda chain: token in chain.split(">")

    def lacks(*tokens: str) -> Callable[[str], bool]:
        return lambda chain: not any(token in chain.split(">") for token in tokens)

    def is_(name: str) -> Callable[[str], bool]:
        return lambda value: value == name

    def any_chain(chain: str) -> bool:
        return True

    open_r = stats.get("owner._open:R", [0, 0.0, 0.0])
    connect_open = ctx(is_("sqlite3.connect:ro"), has("owner._open:R"))
    configure_open = ctx(is_("owner._configure:ro"), has("owner._open:R"))
    scalar_journal = ctx(is_("owner._scalar:PRAGMA journal_mode"), has("owner._configure:ro"))
    scalar_version = ctx(is_("owner._scalar:PRAGMA user_version"), has("owner._configure:ro"))
    identity_open = ctx(is_("identity.check"), has("owner._open:R"))
    identity_other = ctx(is_("identity.check"), lacks("owner._open:R"))
    close_release = ctx(is_("conn.close:ro"), has("loan.release:R"))
    close_other_ro = ctx(is_("conn.close:ro"), lacks("loan.release:R"))
    release_r = stats.get("loan.release:R", [0, 0.0, 0.0])
    connect_other_ro = ctx(is_("sqlite3.connect:ro"), lacks("owner._open:R"))
    check_path_outside = ctx(lambda name: name.startswith("check_path@"), lacks("identity.check"))
    check_path_inside = ctx(lambda name: name.startswith("check_path@"), has("identity.check"))
    pragma_scope = ("owner._configure:ro", "owner._configure:rw", "owner._scalar:PRAGMA journal_mode")
    exec_ro = ctx(is_("conn.execute:ro"), lacks(*pragma_scope))
    exec_rw = ctx(
        lambda name: name in ("conn.execute:rw", "conn.executemany:rw"),
        lacks("owner._configure:ro", "owner._configure:rw"),
    )
    exec_pragma_ro = ctx(is_("conn.execute:ro"), has("owner._configure:ro"))
    configure_set = (
        configure_open[0],
        configure_open[1] - scalar_journal[1] - scalar_version[1],
    )
    open_other = open_r[1] - connect_open[1] - configure_open[1] - identity_open[1]
    release_other = release_r[1] - close_release[1]
    buckets = {
        "R.open.connect": ms(connect_open[1]),
        "R.open.configure.set_pragmas(foreign_keys,busy_timeout,query_only)": ms(configure_set[1]),
        "R.open.configure.journal_mode": ms(scalar_journal[1]),
        "R.open.configure.user_version": ms(scalar_version[1]),
        "R.open.identity_check(x2)": ms(identity_open[1]),
        "R.open.other": ms(open_other),
        "R.release.close": ms(close_release[1]),
        "R.release.other": ms(release_other),
        "identity_check.outside_open": ms(identity_other[1]),
        "check_path.outside_identity": ms(check_path_outside[1]),
        "execute.business.ro(first stmt on fresh R incl. schema load)": ms(exec_ro[1]),
        "execute.business.rw(L/M/W lanes)": ms(exec_rw[1]),
        "other_ro_connect(outside _open)": ms(connect_other_ro[1]),
        "other_ro_close(outside release)": ms(close_other_ro[1]),
    }
    accounted = sum(buckets.values())
    trace_ms = statistics.fmean(seconds) * 1000
    buckets["rest(python logic, files, clone, etc.)"] = round(trace_ms - accounted, 4)
    counts_per_trace = {
        "R borrows (owner.try_borrow:R)": round(stats.get("owner.try_borrow:R", [0])[0] / n, 3),
        "R opens (owner._open:R)": round(open_r[0] / n, 3),
        "connect:ro under _open": round(connect_open[0] / n, 3),
        "connect:ro elsewhere": round(connect_other_ro[0] / n, 3),
        "connect:rw": round(stats.get("sqlite3.connect:rw", [0])[0] / n, 3),
        "close:ro in release": round(close_release[0] / n, 3),
        "identity.check under _open": round(identity_open[0] / n, 3),
        "identity.check elsewhere": round(identity_other[0] / n, 3),
        "check_path outside identity": round(check_path_outside[0] / n, 3),
        "check_path inside identity": round(check_path_inside[0] / n, 3),
        "Library._db": round(stats.get("Library._db", [0])[0] / n, 3),
        "conn.execute:ro business": round(exec_ro[0] / n, 3),
        "conn.execute:ro under _configure (5 per R open)": round(exec_pragma_ro[0] / n, 3),
        "conn.execute:rw business": round(exec_rw[0] / n, 3),
        "sql statements (trace callback)": round(sql["total"] / n, 3),
    }
    document["decomposition_per_trace_ms"] = buckets
    document["decomposition_counts_per_trace"] = counts_per_trace
    document["stats"] = {
        name: {
            "count": int(value[0]),
            "per_trace_count": round(value[0] / n, 3),
            "incl_s": round(value[1], 5),
            "per_trace_incl_ms": ms(value[1]),
            "per_call_incl_us": round(value[1] / value[0] * 1e6, 2) if value[0] else 0,
            "self_s": round(value[2], 5),
        }
        for name, value in sorted(stats.items())
    }
    document["contexts"] = [
        {"name": name, "chain": chain, "count": int(c), "per_trace_count": round(c / n, 3),
         "per_trace_incl_ms": ms(t), "per_call_us": round(t / c * 1e6, 2) if c else 0}
        for (name, chain), (c, t) in sorted(contexts.items(), key=lambda item: -item[1][1])
    ]
    document["callers"] = [
        {"name": name, "caller": caller, "count": int(c), "per_trace_count": round(c / n, 3),
         "per_trace_incl_ms": ms(t)}
        for (name, caller), (c, t) in sorted(callers.items(), key=lambda item: -item[1][1])
    ]
    document["sql_per_trace"] = {key: round(value / n, 3) for key, value in sorted(sql.items())}
    document["instrumentation"] = {
        "installed": installed,
        "absent_in_this_tree(counted_as_0)": absent,
        "check_path_wrapped_modules": check_path_modules,
        "check_path_unwrapped_late_imports": late,
        "threads_seen": len(threads),
        "wrapper_overhead_ns_per_call": round(overhead_ns, 1),
        "wrapper_overhead_with_caller_ns_per_call": round(overhead_caller_ns, 1),
        "wrapped_calls_per_trace": round(wrapped_calls / n, 1),
        "estimated_wrapper_overhead_ms_per_trace": round(
            wrapped_calls / n * overhead_caller_ns / 1e6, 3
        ),
        "note": "sqlite3 trace callback and Connection subclass overhead not in the estimate",
    }

    # -------- raw sqlite3/identity micro-benchmark on a template clone (no wrappers)
    if args.micro:
        root = work / "micro" / "library"
        shutil.copytree(template, root)
        db = root / "library.sqlite"
        canonical = db.resolve(strict=True)
        uri = canonical.as_uri() + "?mode=ro"
        writer = _orig_connect(str(db), timeout=5, check_same_thread=False)
        assert str(writer.execute("PRAGMA journal_mode").fetchone()[0]).lower() == "wal"
        writer.execute("SELECT count(*) FROM sessions").fetchone()
        sid = m.SID
        select = "SELECT generation,status FROM deleted_sessions WHERE session_id=?"
        phases: dict[str, list[float]] = collections.defaultdict(list)
        pooled = _orig_connect(uri, uri=True, timeout=0, check_same_thread=False, isolation_level=None)
        for statement in ("PRAGMA foreign_keys=ON", "PRAGMA busy_timeout=0", "PRAGMA query_only=ON"):
            pooled.execute(statement).close()
        pooled.execute(select, (sid,)).fetchall()
        try:
            for _ in range(args.micro):
                t0 = perf()
                c = _orig_connect(uri, uri=True, timeout=0, check_same_thread=False, isolation_level=None)
                t1 = perf()
                for statement in ("PRAGMA foreign_keys=ON", "PRAGMA busy_timeout=0", "PRAGMA query_only=ON"):
                    c.execute(statement).close()
                t2 = perf()
                cur = c.execute("PRAGMA journal_mode")
                cur.fetchone()
                cur.close()
                cur = c.execute("PRAGMA user_version")
                cur.fetchone()
                cur.close()
                t3 = perf()
                cur = c.execute(select, (sid,))
                cur.fetchall()
                cur.close()
                t4 = perf()
                c.close()
                t5 = perf()
                phases["fresh.connect"].append(t1 - t0)
                phases["fresh.set_pragmas"].append(t2 - t1)
                phases["fresh.journal_mode+user_version"].append(t3 - t2)
                phases["fresh.first_select(schema load)"].append(t4 - t3)
                phases["fresh.close"].append(t5 - t4)
                phases["fresh.total"].append(t5 - t0)
                t0 = perf()
                cur = pooled.execute("PRAGMA journal_mode")
                cur.fetchone()
                cur.close()
                cur = pooled.execute("PRAGMA user_version")
                cur.fetchone()
                cur.close()
                t1 = perf()
                cur = pooled.execute(select, (sid,))
                cur.fetchall()
                cur.close()
                t2 = perf()
                phases["pooled.journal_mode+user_version"].append(t1 - t0)
                phases["pooled.select"].append(t2 - t1)
                phases["pooled.total"].append(t2 - t0)
                t0 = perf()
                _orig_check_path(db)
                t1 = perf()
                canonical_again = db.resolve(strict=True)
                t2 = perf()
                canonical_again.stat()
                t3 = perf()
                phases["check_path(db)"].append(t1 - t0)
                phases["resolve(strict)"].append(t2 - t1)
                phases["stat"].append(t3 - t2)
                if _orig_identity_read is not None:
                    t0 = perf()
                    _orig_identity_read(sqlmod._DatabaseIdentity, db)
                    phases["identity.read(=check cost)"].append(perf() - t0)
                t0 = perf()
                os.lstat(db)
                phases["one lstat"].append(perf() - t0)
        finally:
            pooled.close()
            writer.close()
        document["micro_us"] = {
            key: {
                "median": round(statistics.median(values) * 1e6, 2),
                "mean": round(statistics.fmean(values) * 1e6, 2),
                "p90": round(sorted(values)[int(0.9 * (len(values) - 1))] * 1e6, 2),
            }
            for key, values in phases.items()
        }
        document["micro_meta"] = {
            "iterations": args.micro,
            "db": str(db),
            "db_path_components": len(Path(os.path.abspath(db)).parts),
            "select": select,
            "note": "interleaved fresh/pooled; raw sqlite3 (no trace callback, no subclass)",
        }

document["per_trace"] = per_trace
document["meta"]["process_seconds"] = round(perf() - process_started, 3)
out.write_text(json.dumps(document, indent=1, ensure_ascii=False), encoding="utf-8")
summary = {
    "label": args.label,
    "mode": args.mode,
    "coverage": coverage_meta.get("active"),
    "traces": n,
    "failures": len(failures),
    "worker_main_wall": round(wall, 3),
    "per_trace": document["per_trace_wall_seconds"],
}
if FULL:
    summary["buckets_ms"] = document["decomposition_per_trace_ms"]
    summary["counts"] = document["decomposition_counts_per_trace"]
    summary["overhead"] = {
        k: document["instrumentation"][k]
        for k in ("wrapper_overhead_with_caller_ns_per_call", "wrapped_calls_per_trace",
                  "estimated_wrapper_overhead_ms_per_trace", "threads_seen",
                  "check_path_unwrapped_late_imports")
    }
    summary["context_ms"] = {
        key: document["stats"][key]["per_trace_incl_ms"]
        for key in ("clone(copytree)", "Library.__init__", "Library.close", "cli._export",
                    "Library._sql_call", "sqlaccess.execute", "Library._db", "Library.list_sessions",
                    "Library.delete_session")
        if key in document["stats"]
    }
    summary["micro_us_median"] = {k: v["median"] for k, v in document.get("micro_us", {}).items()}
print(json.dumps(summary, indent=1))
