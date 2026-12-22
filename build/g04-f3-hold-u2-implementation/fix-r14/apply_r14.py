"""FIX-R14 (root, D05): R13HAND01 test-contract adaptations. Exact-once replacements."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1])


def edit(rel, pairs):
    path = ROOT / rel
    text = path.read_bytes().decode("utf8")
    assert "\r" not in text, rel
    for old, new in pairs:
        count = text.count(old)
        assert count == 1, (rel, count, old[:80])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf8"))


# ---------------------------------------------------------------- L14
edit(
    "tests/unit/test_library_db_lanes.py",
    [
        (
            """                flags["rollback"] = mode == "refuse"
                old = library.get_session("old")
                assert (old.state.value, old.state_version) == ("CREATED", 0)
                assert library._sql_fenced.version("old") == 0
                assert flags["M"].in_transaction
                # Record old-source absence without masking the committed-row oracle below.
                row.update(
                    debt_after_R=getattr(slot, "native_debt", "ABSENT_IN_PRIOR"),
                    M_transaction_after_R=True,
                    logical_fence_after_R=0,
                )
""",
            """                flags["rollback"] = mode == "refuse"
                stamp = library._sql_fenced.version("old")
                assert stamp > 0
                old = library.get_session("old")
                assert (old.state.value, old.state_version) == ("CREATED", 0)
                # R13HAND01(1): a query-only read keeps the logical fence stamp.
                assert library._sql_fenced.version("old") == stamp
                assert flags["M"].in_transaction
                # Record old-source absence without masking the committed-row oracle below.
                row.update(
                    debt_after_R=getattr(slot, "native_debt", "ABSENT_IN_PRIOR"),
                    M_transaction_after_R=True,
                    logical_fence_after_R=stamp,
                )
""",
        ),
        (
            """                health = library.capture_health("old")
                status = library.deletion_history_status()
                assert health == {} and slot.native_debt and flags["M"].in_transaction
""",
            """                health = library.capture_health("old")
                # R13HAND01(2): capture_health is a strict (non-query-only) entry.
                assert library._sql_fenced.version("old") == 0
                status = library.deletion_history_status()
                assert health == {} and slot.native_debt and flags["M"].in_transaction
""",
        ),
        (
            """            if mode in ("repair", "refuse"):
                assert row["debt_after_R"] is True
        assert owner._active == 0 and owner._local.current is None
""",
            """            if mode in ("repair", "refuse"):
                assert row["debt_after_R"] is True
                # R13HAND01(2): stamp 0 only after a strict write reconciles the fence.
                fence_before = library._sql_fenced.version("old")
                assert fence_before == (stamp if mode == "repair" else 0)
                library.transition("old", SessionState.RECORDING, 0)
                assert library._sql_fenced.version("old") == 0
                assert committed("old") == ("RECORDING", 1)
                row.update(
                    logical_fence_before_strict_write=fence_before,
                    logical_fence_after_strict_write=0,
                    committed_old_after_strict_write=committed("old"),
                )
        assert owner._active == 0 and owner._local.current is None
""",
        ),
    ],
)

# ---------------------------------------------------------------- D08
edit(
    "tests/integration/test_management_commit_isolation.py",
    [
        (
            """                "stamp_after_entry": library._sql_fenced.version("capture"),
                "ACK_after_entry": recorder.capture_control_state(),
""",
            """                "stamp_before_entry": fence["stamp_after"],
                "stamp_after_entry": library._sql_fenced.version("capture"),
                "ACK_after_entry": recorder.capture_control_state(),
""",
        ),
        (
            """    assert all(row["stamp_after_entry"] == 0 for row in observations)
""",
            """    # R13HAND01(1,2): query-only reads keep the stamp; the strict write clears it.
    for row in observations:
        if row["entry"] == "create_session":
            assert row["stamp_after_entry"] == 0
        else:
            assert row["stamp_after_entry"] == row["stamp_before_entry"] > 0
""",
        ),
    ],
)

# ---------------------------------------------------------------- P10/P13/P14
P = "tests/integration/test_commit_publish_races.py"
edit(
    P,
    [
        # P10 main flow: strict finalize after the query-only read is where stamp 0 is due.
        (
            """    elif case == 10:
        assert library.finalize_session("old")["state"] == "FINALIZED"
        assert_new(library, pending=0)
        for mode in ("root", "S", "root-after-R", "budget", "uncertain", "capture-default"):
            _r12_entry_wait_case(library.root.parent, patch, mode)
""",
            """    elif case == 10:
        assert library._sql_fenced.version("old") > 0
        assert library.finalize_session("old")["state"] == "FINALIZED"
        # R13HAND01(2): stamp 0 after the strict write reconciliation.
        assert library._sql_fenced.version("old") == 0
        assert_new(library, pending=0)
        # R13HAND01(4): query-only and strict-entry variants of the R12 contention subtraces.
        for mode in ("root", "S", "root-after-R", "budget", "uncertain"):
            for entry in ("query", "strict"):
                _r12_entry_wait_case(library.root.parent, patch, mode, entry)
        _r12_entry_wait_case(library.root.parent, patch, "capture-default", "strict")
""",
        ),
        # P13: strict same-instance repair after the query-only read.
        (
            """    assert_public_reconciled(library, case)
    patch.undo()
    if case == 14:
""",
            """    assert_public_reconciled(library, case)
    patch.undo()
    if case == 13:
        # R13HAND01(2): stamp 0 only after the strict write reconciliation.
        assert library.finalize_session("old")["state"] == "FINALIZED"
        assert library._sql_fenced.version("old") == 0
        assert_new(library, pending=0)
    if case == 14:
""",
        ),
        # assert_public_reconciled: read keeps the stamp.
        (
            """    assert observed == ["REAL_COMMITTED_R"]
    assert library._sql_fenced.version("old") == 0
    assert_new(library, pending=1)
""",
            """    assert observed == ["REAL_COMMITTED_R"]
    # R13HAND01(1): the query-only read keeps the fence stamp.
    assert library._sql_fenced.version("old") == stamp
    assert_new(library, pending=1)
""",
        ),
        (
            """                "stamp_before": stamp,
                "stamp_after": 0,
            }
        ),
        encoding="utf8",
    )
""",
            """                "stamp_before": stamp,
                "stamp_after": stamp,
                "query_only": True,
            }
        ),
        encoding="utf8",
    )
""",
        ),
        # P10 negative subtraces: query-only and strict-entry variants.
        (
            """    observations = []
    for mode in ("budget", "stamp"):
        returned, changed = threading.Event(), threading.Event()
""",
            """    observations = []
    for entry, mode in (
        ("query", "budget"),
        ("query", "stamp"),
        ("strict", "budget"),
        ("strict", "stamp"),
    ):
        returned, changed = threading.Event(), threading.Event()
""",
        ),
        (
            """            other = actor(peer)
            try:
                with pytest.raises(StateConflict) as raised:
                    library.get_session("old")
                assert raised.value.args == ("SESSION_OPERATION_IN_PROGRESS",)
            finally:
                changed.set()
                join(other)
        assert len(target) == 1 and target[0].closed
        after = library._sql_fenced.version("old")
        if mode == "budget":
            assert after == before
            assert trace == ["R_RETURN", "CLOCK_EXCEEDS_1_SECOND"]
            assert commits == errors == []
        else:
            assert after > before
            assert trace == ["R_RETURN", "NEW_STAMP_AFTER_REAL_COMMIT"]
            assert commits == ["REAL_COMMIT_RETURN"] and errors == [explicit]
        assert_new(library, pending=1)
        observations.append(
            {
                "mode": mode,
                "trace": trace,
                "stamp_before": before,
                "stamp_after": after,
                "clock": clock[0],
                "error_type": type(raised.value).__name__,
                "error_args": raised.value.args,
""",
            """            other = actor(peer)
            session = rejected = None
            try:
                if entry == "query" and mode == "stamp":
                    # R13HAND01(3): one stamp change, then a new stable R cut succeeds.
                    session = library.get_session("old")
                else:
                    with pytest.raises(StateConflict) as raised:
                        if entry == "query":
                            library.get_session("old")
                        else:
                            # R13HAND01(3,4): strict control/write entry reconciliation.
                            library._reconcile_entry_target("old", retry_contention=True)
                    rejected = raised.value
                    assert rejected.args == ("SESSION_OPERATION_IN_PROGRESS",)
            finally:
                changed.set()
                join(other)
        assert all(loan.closed for loan in target)
        after = library._sql_fenced.version("old")
        if mode == "budget":
            assert len(target) == 1
            assert after == before
            assert trace == ["R_RETURN", "CLOCK_EXCEEDS_1_SECOND"]
            assert commits == errors == []
        else:
            assert after > before
            assert trace == ["R_RETURN", "NEW_STAMP_AFTER_REAL_COMMIT"]
            assert commits == ["REAL_COMMIT_RETURN"] and errors == [explicit]
            if entry == "query":
                assert len(target) == 2
                assert session is not None
                assert (session.state.value, session.state_version) == ("FINALIZED", 4)
            else:
                # An old snapshot never clears a newer fence on the strict path.
                assert len(target) == 1
        assert_new(library, pending=1)
        observations.append(
            {
                "entry": entry,
                "mode": mode,
                "trace": trace,
                "stamp_before": before,
                "stamp_after": after,
                "clock": clock[0],
                "R_cuts": len(target),
                "result": None
                if session is None
                else [session.state.value, session.state_version],
                "error_type": None if rejected is None else type(rejected).__name__,
                "error_args": None if rejected is None else rejected.args,
""",
        ),
        # R12 entry-wait: query-only and strict-entry variants.
        (
            """def _r12_entry_wait_case(tmp_path, patch, mode):
    \"\"\"Existing P10: actual native fence plus real try root/S contention.\"\"\"
    folder = tmp_path / ("r12-" + mode)
""",
            """def _r12_entry_wait_case(tmp_path, patch, mode, entry):
    \"\"\"Existing P10: actual native fence plus real try root/S contention.

    R13HAND01(4): ``strict`` keeps the original R12 oracle on the strict entry
    reconciliation; ``query`` is the public query-only chunks read.
    \"\"\"
    folder = tmp_path / ("r12-" + mode if entry == "strict" else "r12-query-" + mode)
""",
        ),
        (
            """                if mode in ("budget", "capture-default"):
                    with pytest.raises(StateConflict) as rejected:
                        if mode == "capture-default":
                            target._reconcile_entry_target("old")
                        else:
                            target.chunks("old")
                    actual = rejected.value
                    assert actual.args == ("SESSION_OPERATION_IN_PROGRESS",)
                    assert target._sql_fenced.version("old") == stamp and reads == []
                    assert len(waits) == (1 if mode == "budget" else 0)
                elif mode == "uncertain":
                    with pytest.raises(OSError) as rejected:
                        target.chunks("old")
                    actual = rejected.value
                    assert actual is read_failure
                    assert target._sql_fenced.version("old") == stamp and waits == []
                    assert reads == ["REAL_R"]
                else:
                    values = target.chunks("old")
                    assert [value.to_dict() for value in values] == [CHUNK]
                    assert target._sql_fenced.version("old") == 0
                    assert 1 <= len(waits) <= 1000
                    assert all(0 < value <= 0.001 for value in waits)
                    assert reads == ["REAL_R"] * (2 if mode == "root-after-R" else 1)
""",
            """                def call():
                    if mode == "capture-default":
                        return target._reconcile_entry_target("old")
                    if entry == "strict":
                        return target._reconcile_entry_target("old", retry_contention=True)
                    return target.chunks("old")

                if mode in ("budget", "capture-default"):
                    with pytest.raises(StateConflict) as rejected:
                        call()
                    actual = rejected.value
                    assert actual.args == ("SESSION_OPERATION_IN_PROGRESS",)
                    assert target._sql_fenced.version("old") == stamp and reads == []
                    assert len(waits) == (1 if mode == "budget" else 0)
                elif mode == "uncertain":
                    with pytest.raises(OSError) as rejected:
                        call()
                    actual = rejected.value
                    assert actual is read_failure
                    assert target._sql_fenced.version("old") == stamp and waits == []
                    assert reads == ["REAL_R"]
                elif entry == "strict":
                    assert call() is None
                    assert target._sql_fenced.version("old") == 0
                    assert 1 <= len(waits) <= 1000
                    assert all(0 < value <= 0.001 for value in waits)
                    assert reads == ["REAL_R"] * (2 if mode == "root-after-R" else 1)
                else:
                    values = call()
                    assert [value.to_dict() for value in values] == [CHUNK]
                    # R13HAND01(1): query-only read keeps the stamp and needs no S.
                    assert target._sql_fenced.version("old") == stamp
                    assert len(waits) == (0 if mode == "S" else 1)
                    assert all(0 < value <= 0.001 for value in waits)
                    assert reads == ["REAL_R"] * (2 if mode == "root-after-R" else 1)
            if entry == "strict" and mode in ("root", "S", "root-after-R"):
                assert [value.to_dict() for value in target.chunks("old")] == [CHUNK]
""",
        ),
        (
            """                    {
                        "mode": mode,
                        "native_commit_returned": True,
""",
            """                    {
                        "mode": mode,
                        "entry": entry,
                        "native_commit_returned": True,
""",
        ),
    ],
)
print("applied")
