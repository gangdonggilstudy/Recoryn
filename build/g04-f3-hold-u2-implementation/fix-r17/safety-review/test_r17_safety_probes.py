"""FIX-R17 adversarial safety probes (pA sub-agent; reviewer evidence, not product tests).

Each probe runs the same scenario with the R17 pool (_READ_POOL_LIMIT=2) and with the
pool off (limit 0, the R16 release-closes path) and records the observed facts to
R17_PROBE_OUT. A probe *passes* when the recorded facts match what was asserted below;
the assertions state the observed R17 behaviour (counterexample reproduced) or the
invariant that was confirmed. Hand expectations only; no product helper computes them.
"""

from __future__ import annotations

import ctypes
import gc
import json
import os
import shutil
import sqlite3
import threading
import time
from pathlib import Path

import pytest

from recoryn.storage import _library_db as db

OUT = Path(os.environ["R17_PROBE_OUT"])
TREE = Path(os.environ["R17_PROBE_TREE"])


def test_p00_tree_is_candidate():
    here = Path(db.__file__).resolve()
    assert here.is_relative_to(TREE.resolve()), here
    assert hasattr(db._DatabaseOwner, "_READ_POOL_LIMIT")
    _record("p00-tree", {"module": str(here)})


def _record(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(
        json.dumps(data, indent=1, sort_keys=True, default=str), encoding="utf8"
    )


def _db(folder, rows=(7,)):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "db.sqlite"
    c = sqlite3.connect(path)
    try:
        c.execute("PRAGMA journal_mode=WAL").close()
        c.execute("PRAGMA user_version=1").close()
        c.execute("CREATE TABLE counter(n INTEGER)").close()
        c.executemany("INSERT INTO counter VALUES(?)", [(r,) for r in rows]).close()
        c.execute("CREATE TABLE marker(v INTEGER)").close()
        c.execute("INSERT INTO marker VALUES(1)").close()
        c.commit()
    finally:
        c.close()
    return path


def _side_files(path):
    wal = path.with_name(path.name + "-wal")
    shm = path.with_name(path.name + "-shm")
    return {
        "wal_exists": wal.exists(),
        "wal_size": wal.stat().st_size if wal.exists() else None,
        "shm_exists": shm.exists(),
    }


def _main_file_only(path, tmp, sql):
    copy = tmp / ("main-only-" + path.name)
    shutil.copyfile(path, copy)
    c = sqlite3.connect(copy)
    try:
        return c.execute(sql).fetchone()[0]
    except sqlite3.Error as error:
        return f"{type(error).__name__}: {error}"
    finally:
        c.close()


# --- P01: close order. Idle readonly R connections are closed after the read-write
# slots, so the last connection to close is readonly and cannot checkpoint/delete WAL.


@pytest.mark.parametrize("limit", [2, 0])
def test_p01_owner_close_leaves_wal(tmp_path, monkeypatch, limit):
    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    path = _db(tmp_path / "p01")
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
    legacy.execute("INSERT INTO counter VALUES(8)").close()  # committed (autocommit)
    with owner.borrow("R") as loan:
        assert loan.execute("SELECT count(*) FROM counter").fetchone()[0] == 2
    idle = len(owner._idle_readers)
    owner.close()
    facts = {"limit": limit, "idle_before_close": idle, **_side_files(path)}
    facts["main_file_only_rows"] = _main_file_only(path, tmp_path, "SELECT count(*) FROM counter")
    c = sqlite3.connect(path)
    try:
        facts["reopened_rows"] = c.execute("SELECT count(*) FROM counter").fetchone()[0]
    finally:
        c.close()
    _record(f"p01-owner-limit{limit}", facts)
    assert facts["reopened_rows"] == 2  # no loss for a full reopen (WAL recovery)
    if limit:
        assert idle == 1 and facts["wal_exists"] and facts["main_file_only_rows"] == 1
    else:
        assert idle == 0 and not facts["wal_exists"] and facts["main_file_only_rows"] == 2


@pytest.mark.parametrize("limit", [2, 0])
def test_p01_library_close_leaves_wal(tmp_path, monkeypatch, limit):
    from recoryn.storage import Library

    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    root = tmp_path / "lib"
    library = Library(root)
    try:
        library.create_session("s1")
        library.create_session("s2")
        listed = len(library.list_sessions())
        idle = len(library._sql_owner._idle_readers)
    finally:
        library.close()
    path = root / "library.sqlite"
    facts = {"limit": limit, "listed": listed, "idle_before_close": idle, **_side_files(path)}
    facts["main_file_only_sessions"] = _main_file_only(
        path, tmp_path, "SELECT count(*) FROM sessions"
    )
    from recoryn.storage import Library as _Library

    reopened = _Library(root)
    try:
        facts["reopened_sessions"] = len(reopened.list_sessions())
    finally:
        reopened.close()
    _record(f"p01-library-limit{limit}", facts)
    assert facts["reopened_sessions"] == 2  # a full reopen recovers from the WAL
    if limit:
        assert idle >= 1 and facts["wal_exists"]
        assert facts["main_file_only_sessions"] != 2  # main file alone lacks the commits
    else:
        assert idle == 0 and not facts["wal_exists"] and facts["main_file_only_sessions"] == 2


def test_p01_fix_direction_idle_first(tmp_path, monkeypatch):
    """Suggested fix check: closing idle readers *before* the read-write slots lets the
    last (read-write) close checkpoint and delete the WAL again."""
    real = db._DatabaseOwner._close_native

    def idle_first(owner):
        with owner._condition:
            if owner.state != "CLOSED":
                owner.state = "CLOSING"
            while owner._active:
                owner._condition.wait()
            idle, owner._idle_readers = owner._idle_readers, []
        for connection in idle:
            connection.close()
        return real(owner)

    path = _db(tmp_path / "p01fix")
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
    legacy.execute("INSERT INTO counter VALUES(8)").close()
    with owner.borrow("R") as loan:
        loan.execute("SELECT count(*) FROM counter").fetchone()
    idle = len(owner._idle_readers)
    monkeypatch.setattr(db._DatabaseOwner, "_close_native", idle_first)
    owner.close()
    facts = {"idle_before_close": idle, **_side_files(path)}
    facts["main_file_only_rows"] = _main_file_only(path, tmp_path, "SELECT count(*) FROM counter")
    _record("p01-fix-idle-first", facts)
    assert idle == 1 and not facts["wal_exists"] and facts["main_file_only_rows"] == 2


# --- P02: a reader whose statement is still active (read snapshot pinned) passes the
# `in_transaction` test, is retained, and the next loan reads the pinned snapshot.


@pytest.mark.parametrize("limit", [2, 0])
@pytest.mark.parametrize("shape", ["transaction", "plain", "frame_local"])
def test_p02_pinned_snapshot_reused(tmp_path, monkeypatch, limit, shape):
    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    path = _db(tmp_path / "p02", rows=(1, 2, 3))
    owner = db._DatabaseOwner(db._coordinator_for(path))
    writer = sqlite3.connect(path, isolation_level=None)
    leaked = []
    facts = {"limit": limit, "shape": shape}
    try:
        if shape == "frame_local":
            # The product pattern: a local raw cursor still referenced while the `with`
            # exits; the frame (and cursor) dies right after release, on return.
            def read():
                with owner.borrow("R") as loan, loan.transaction():
                    cursor = loan._check().execute("SELECT n FROM counter ORDER BY n")
                    facts["first_conn"] = id(loan.slot.connection)
                    return cursor.fetchone()

            read()
        else:
            with owner.borrow("R") as loan:
                facts["first_conn"] = id(loan.slot.connection)
                if shape == "transaction":  # ContentStore/JobStore _connection_read shape
                    with loan.transaction():
                        raw = loan._check()
                        cursor = raw.execute("SELECT n FROM counter ORDER BY n")
                        cursor.fetchone()
                        leaked.append(cursor)
                else:
                    raw = loan._check()
                    cursor = raw.execute("SELECT n FROM counter ORDER BY n")
                    cursor.fetchone()
                    leaked.append(cursor)
                facts["in_transaction_at_release"] = raw.in_transaction
        facts["retained"] = any(id(c) == facts["first_conn"] for c in owner._idle_readers)
        writer.execute("UPDATE marker SET v=2").close()
        with owner.borrow("R") as loan:
            facts["reused"] = id(loan.slot.connection) == facts["first_conn"]
            facts["seen_marker"] = loan.execute("SELECT v FROM marker").fetchone()[0]
        # A writer cannot checkpoint past a pinned reader either: (busy, log, checkpointed).
        facts["checkpoint"] = list(writer.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone())
    finally:
        leaked.clear()
        gc.collect()
        writer.close()
        owner.close()
    _record(f"p02-{shape}-limit{limit}", facts)
    if limit and shape != "frame_local":
        assert facts["in_transaction_at_release"] is False
        assert facts["retained"] and facts["reused"] and facts["seen_marker"] == 1  # stale
        assert facts["checkpoint"][1] > facts["checkpoint"][2]  # reused reader pins the WAL
    else:
        assert facts["seen_marker"] == 2  # fresh committed state


# --- P03: a raw handle captured from a returned R loan stays live and is lent again.


@pytest.mark.parametrize("limit", [2, 0])
def test_p03_stale_raw_reference(tmp_path, monkeypatch, limit):
    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    path = _db(tmp_path / "p03")
    owner = db._DatabaseOwner(db._coordinator_for(path))
    try:
        with owner.borrow("R") as loan:
            raw = loan._check()
        try:
            raw.execute("SELECT n FROM counter").fetchall()
            usable = True
        except sqlite3.ProgrammingError:
            usable = False
        with owner.borrow("R") as loan:
            shared = loan.slot.connection is raw
    finally:
        owner.close()
    _record(f"p03-limit{limit}", {"limit": limit, "usable_after_release": usable, "shared": shared})
    assert (usable, shared) == ((True, True) if limit else (False, False))


# --- P04: connection-local state that _configure does not rewrite survives reuse.


@pytest.mark.parametrize("limit", [2, 0])
def test_p04_connection_local_state(tmp_path, monkeypatch, limit):
    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    path = _db(tmp_path / "p04", rows=(1, 2, 3))
    owner = db._DatabaseOwner(db._coordinator_for(path))
    facts = {"limit": limit}
    try:
        with owner.borrow("R") as loan:
            loan.execute("PRAGMA reverse_unordered_selects=1").close()
            loan.execute("PRAGMA case_sensitive_like=1").close()
            for name, sql in (
                ("attach", "ATTACH DATABASE ':memory:' AS aux"),
                ("temp_table", "CREATE TEMP TABLE t(x)"),
            ):
                try:
                    loan.execute(sql).close()
                    facts[name] = "ok"
                except sqlite3.Error as error:
                    facts[name] = f"{type(error).__name__}: {error}"
        with owner.borrow("R") as loan:
            facts["reverse"] = loan.execute("PRAGMA reverse_unordered_selects").fetchone()[0]
            facts["like_a_A"] = loan.execute("SELECT 'a' LIKE 'A'").fetchone()[0]
            facts["databases"] = [r[1] for r in loan.execute("PRAGMA database_list").fetchall()]
    finally:
        owner.close()
    _record(f"p04-limit{limit}", facts)
    if limit:
        assert facts["reverse"] == 1 and facts["like_a_A"] == 0
    else:
        assert facts["reverse"] == 0 and facts["like_a_A"] == 1


@pytest.mark.parametrize("limit", [2, 0])
def test_p04_loose_pragma_call_form_reaches_pooled_r(tmp_path, monkeypatch, limit):
    """_LooseSQLAccess classifies `PRAGMA x(v)` (no '=') as a read and sends it to R."""
    from recoryn.storage import Library

    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    library = Library(tmp_path / "lib")
    try:
        library._db.execute("PRAGMA case_sensitive_like(1)")
        after = library._db.execute("SELECT 'a' LIKE 'A'").fetchone()[0]
    finally:
        library.close()
    _record(f"p04-loose-limit{limit}", {"limit": limit, "like_a_A_next_read": after})
    assert after == (0 if limit else 1)


# --- P05: P-ACQ invariant. For every caller statement issued through a loan API, an
# identity check happened after the previous caller statement (confirmation probe).


def test_p05_acquisition_cover_invariant(tmp_path, monkeypatch):
    path = _db(tmp_path / "p05")
    owner = db._DatabaseOwner(db._coordinator_for(path))
    events = []
    real_check = db._DatabaseIdentity.check

    def check(identity):
        events.append("CHECK")
        return real_check(identity)

    monkeypatch.setattr(db._DatabaseIdentity, "check", check)
    owner.trace_callback = lambda sql: events.append("SQL:" + sql)
    view = db._SQLAccess(owner, lambda operation: operation())
    flows = {}

    def flow(name, body):
        events.clear()
        body()
        flows[name] = list(events)

    try:
        flow("materialize_cold", lambda: view.execute("SELECT n FROM counter").fetchall())
        flow("materialize_warm", lambda: view.execute("SELECT n FROM counter").fetchall())

        def nested_in_borrow():
            with owner.borrow("R") as loan:
                loan.execute("SELECT 1").fetchall()
                view.execute("SELECT 2").fetchall()

        def nested_unused_borrow():
            with owner.borrow("R"):
                view.execute("SELECT 3").fetchall()

        def in_snapshot():
            with owner.borrow("R") as parent:
                with owner.readonly_snapshot():
                    view.execute("SELECT 4").fetchall()
                parent.execute("SELECT 5").fetchall()

        def explicit_loan_view():
            loan = owner.try_borrow("R")
            try:
                bound = db._SQLAccess(owner, lambda operation: operation(), loan=loan)
                bound.execute("SELECT 6").fetchall()
                bound.execute("SELECT 7").fetchall()
            finally:
                loan.release()

        def transaction_reads():
            with owner.borrow("R") as loan, loan.transaction():
                loan.execute("SELECT 8").fetchall()
                view.execute("SELECT 9").fetchall()

        for name, body in (
            ("nested_in_borrow", nested_in_borrow),
            ("nested_unused_borrow", nested_unused_borrow),
            ("in_snapshot", in_snapshot),
            ("explicit_loan_view", explicit_loan_view),
            ("transaction_reads", transaction_reads),
        ):
            flow(name, body)
    finally:
        owner.trace_callback = None
        monkeypatch.undo()
        owner.close()
    violations = {}
    for name, seq in flows.items():
        checked = False
        for item in seq:
            if item == "CHECK":
                checked = True
            elif item.startswith("SQL:"):
                if not checked and item not in ("SQL:COMMIT", "SQL:BEGIN"):
                    violations.setdefault(name, []).append(item)
                checked = False
    _record("p05-acq", {"flows": flows, "violations": violations})
    assert violations == {}


# --- P06: P-ID differential beyond H01 (R16 re-read rule vs R17 check).


def _short(path):
    buffer = ctypes.create_unicode_buffer(32768)
    size = ctypes.windll.kernel32.GetShortPathNameW(str(path), buffer, len(buffer))
    return Path(buffer.value) if size else path


def test_p06_identity_rule_differential(tmp_path):
    import os as _os

    def r16_rule(identity):
        if identity != db._DatabaseIdentity.read(identity.path):
            raise db._LaneError("DATABASE_REPLACED")

    def outcome(call):
        try:
            call()
        except Exception as error:
            return (type(error).__name__, str(error.args[:1]) if not isinstance(error, OSError) else "")
        return ("PASS", "")

    def fresh(name, *, via_short=False):
        folder = tmp_path / name / "LongDirectoryNameForShortProbe"
        folder.mkdir(parents=True)
        target = folder / "library.sqlite"
        target.write_bytes(b"x")
        source = _short(target) if via_short else target
        return target, db._DatabaseIdentity.read(source), source

    rows = {}

    def compare(state, identity):
        rows[state] = {"r17": outcome(identity.check), "r16": outcome(lambda: r16_rule(identity))}

    target, identity, source = fresh("short", via_short=True)
    rows["_short_path_used"] = str(source) != str(target)
    rows["_canonical_is_long"] = str(identity.path) == str(target.resolve())
    compare("short-unchanged", identity)
    target, identity, _ = fresh("case")
    _os.rename(target.parent, target.parent.with_name("longdirectorynameforshortprobe"))
    compare("parent-case-renamed", identity)
    target, identity, _ = fresh("case-file")
    _os.rename(target, target.with_name("LIBRARY.SQLITE"))
    compare("file-case-renamed", identity)
    target, identity, _ = fresh("parent-file")
    moved = target.parent.with_name("moved")
    _os.rename(target.parent, moved)
    target.parent.write_bytes(b"not a dir")
    compare("parent-replaced-by-file", identity)
    target, identity, _ = fresh("file-dir")
    target.unlink()
    target.mkdir()
    compare("file-replaced-by-dir", identity)
    target, identity, _ = fresh("hardlink")
    _os.link(target, target.with_name("alias.sqlite"))
    compare("hard-link-added", identity)
    target, identity, _ = fresh("parent-missing")
    shutil.rmtree(target.parent)
    compare("parent-missing", identity)
    # Not reachable in the product (identities come from read()): a non-canonical path.
    target, identity, source = fresh("noncanonical", via_short=True)
    raw = db._DatabaseIdentity(source, identity.device, identity.inode)
    compare("noncanonical-identity-path", raw)
    _record("p06-identity", rows)
    differing = {
        k: v for k, v in rows.items() if not k.startswith("_") and v["r16"] != v["r17"]
    }
    _record("p06-identity-diff", differing)
    if rows["_short_path_used"]:
        assert set(differing) == {"noncanonical-identity-path"}, differing
    else:
        assert set(differing) <= {"noncanonical-identity-path"}, differing


# --- P07: close racing borrow/release on several threads; every R connection closes.


@pytest.mark.parametrize("legacy_open", [True, False], ids=["legacy", "no-legacy"])
@pytest.mark.parametrize("limit", [2, 0])
def test_p07_close_release_race(tmp_path, monkeypatch, limit, legacy_open):
    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    created = []
    original_connect = sqlite3.connect

    def connect(*args, **kwargs):
        connection = original_connect(*args, **kwargs)
        if kwargs.get("uri"):
            created.append(connection)
        return connection

    monkeypatch.setattr(db.sqlite3, "connect", connect)
    summary = []
    for round_ in range(25):
        path = _db(tmp_path / f"p07-{round_}")
        legacy = (
            sqlite3.connect(path, check_same_thread=False, isolation_level=None)
            if legacy_open
            else None
        )
        owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
        created.clear()
        errors, stop = [], threading.Event()

        def reader():
            while not stop.is_set():
                try:
                    with owner.borrow("R") as loan:
                        loan.execute("SELECT n FROM counter").fetchall()
                except db._LaneError as error:
                    if error.args != ("DATABASE_OWNER_CLOSED",):
                        errors.append(error)
                    return
                except BaseException as error:
                    errors.append(error)
                    return

        threads = [threading.Thread(target=reader) for _ in range(4)]
        for thread in threads:
            thread.start()
        time.sleep(0.002 * (round_ % 5))
        owner.close()
        stop.set()
        for thread in threads:
            thread.join(10)
        open_after = 0
        for connection in created:
            try:
                connection.execute("SELECT 1").close()
                open_after += 1
            except sqlite3.ProgrammingError:
                pass
        summary.append(
            {
                "round": round_,
                "connections": len(created),
                "open_after_close": open_after,
                "idle": len(owner._idle_readers),
                "active": owner._active,
                "state": owner.state,
                "errors": [repr(e) for e in errors],
            }
        )
    label = f"p07-race-limit{limit}-{'legacy' if legacy_open else 'nolegacy'}"
    locked = sum(
        1 for r in summary for e in r["errors"] if e == "OperationalError('database is locked')"
    )
    other = [e for r in summary for e in r["errors"] if "database is locked" not in e]
    _record(label, {"rounds": summary, "locked_errors": locked, "other_errors": other})
    assert all(
        r["open_after_close"] == 0
        and r["idle"] == 0
        and r["active"] == 0
        and r["state"] == "CLOSED"
        for r in summary
    ), summary
    assert other == []
    if legacy_open:
        assert locked == 0  # the product shape: the legacy L handle keeps the WAL index


# --- P08: P-ACQ scope boundary guard. A loan-bound view (write section, or an explicit
# R loan) must check identity before its first statement even though try_borrow just
# checked: root re-acquisition and section work sit between the two. Passes on the
# candidate; written to kill the over-extension mutant MX14 (acquisition=True there).


@pytest.mark.parametrize("lane", ["M", "R"])
def test_p08_loan_view_first_statement_checked(tmp_path, monkeypatch, lane):
    from dataclasses import replace

    path = _db(tmp_path / "p08")
    queue = db._coordinator_for(path)
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(queue, legacy=legacy)
    foreign = tmp_path / "foreign.sqlite"
    sqlite3.connect(foreign).close()
    other = db._DatabaseIdentity.read(foreign)
    request = queue.request("management") if lane == "M" else None
    if request is not None:
        queue.acquire(request)
    outcome = None
    try:
        with owner.borrow(lane, request) as loan:
            assert loan.acquired_checked
            view = db._SQLAccess(owner, lambda operation: operation(), loan=loan)
            with monkeypatch.context() as local:
                local.setattr(owner, "identity", replace(owner.identity, inode=other.inode))
                try:
                    outcome = ("value", view.execute("SELECT n FROM counter").fetchall())
                except db._LaneError as error:
                    outcome = ("raise", list(error.args))
    finally:
        if request is not None:
            queue.finish(request)
        owner.close()
    _record(f"p08-{lane}", {"lane": lane, "outcome": outcome})
    assert outcome == ("raise", ["DATABASE_REPLACED"])


# --- P09: evidence for the author-acknowledged window (safety.md 2b). A replacement
# that becomes visible after try_borrow's entry check, while the reused reader is being
# configured, is not refused for that materialized read (pool on); with the pool off
# the _open post-connect check refuses it. The handle still reads the original file.


@pytest.mark.parametrize("limit", [2, 0])
def test_p09_swap_during_reuse_configure(tmp_path, monkeypatch, limit):
    from dataclasses import replace

    monkeypatch.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
    path = _db(tmp_path / "p09")
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
    view = db._SQLAccess(owner, lambda operation: operation())
    foreign = tmp_path / "foreign.sqlite"
    sqlite3.connect(foreign).close()
    other = db._DatabaseIdentity.read(foreign)
    original = owner.identity
    assert view.execute("SELECT n FROM counter").fetchall() == [(7,)]  # warm
    real_configure = db._DatabaseOwner._configure

    def configure(self, connection, *, readonly):
        real_configure(self, connection, readonly=readonly)
        if readonly and self is owner:
            self.identity = replace(original, inode=other.inode)

    try:
        with monkeypatch.context() as local:
            local.setattr(db._DatabaseOwner, "_configure", configure)
            try:
                outcome = ("value", view.execute("SELECT n FROM counter").fetchall())
            except db._LaneError as error:
                outcome = ("raise", list(error.args))
    finally:
        owner.identity = original
        owner.close()
    _record(f"p09-limit{limit}", {"limit": limit, "outcome": outcome})
    assert outcome == (("value", [(7,)]) if limit else ("raise", ["DATABASE_REPLACED"]))
