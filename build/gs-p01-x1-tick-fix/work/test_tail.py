

# --- rows (docs/testing/gs-p01-x1-tick-cases.md section 3) ---------------------------------

UNKNOWN_CAPTURED = "수락된 오디오 (저장 확정과 별개): 확인 불가"
CAPTURED_PREFIX = "수락된 오디오 (저장 확정과 별개): mic "
ALL_SECTIONS = {
    "S0 elapsed": True,
    "S2/S3/S5 indicator": True,
    "S2/S5/S6 warning(alert)": True,
    "S4 track_health": True,
    "S7 captured": True,
    "S8 meter": True,
}
READY = {"status": "READY", "code": ""}

# case: (residue, live transcription, fault)
FACT_ROWS: dict[str, tuple[bool, bool, str]] = {
    "X1-R-S": (True, True, "storage"),
    "X1-R-S-off": (True, False, "storage"),
    "X1-R-D": (True, True, "device"),
    "X1-R-D-off": (True, False, "device"),
    "X1-C-S": (False, True, "storage"),
    "X1-C-D": (False, True, "device"),
}
KINDS: dict[str, Callable[[], BaseException]] = {
    "KeyError": lambda: KeyError("x1-fixture"),
    "StateConflict": lambda: StateConflict("X1_FIXTURE_CONFLICT"),
    "OSError": lambda: OSError("fixture: storage read failed"),
    "sqlite3": lambda: sqlite3.OperationalError("fixture: database is locked"),
}


def start(rig: Rig, *, live: bool) -> None:
    rig.window.live_stt.setChecked(live)
    baseline = rig.tick()
    assert baseline["error"] is None and baseline["indicator"] == REC
    if live:
        assert baseline["live_tick_reached_transcribe"]  # the live path is engaged
    assert rig.library.deletion_history_status() == READY  # receipt premise (RV-02)


def expected_texts(fault: str) -> tuple[str, str]:
    if fault == "storage":
        return STORAGE_INDICATOR, STORAGE_ALERT
    return DEVICE_INDICATOR, DEVICE_ALERT


@pytest.mark.parametrize("case", sorted(FACT_ROWS))
def test_recording_facts_show_on_the_first_tick(case: str, rig: Rig) -> None:
    residue, live, fault = FACT_ROWS[case]
    start(rig, live=live)
    inject(rig, residue=residue, fault=fault)
    rig.window._started_at = time.monotonic() - 3661
    ticks = [rig.tick() for _ in range(3)]  # ticks[0] is the very first tick after the fault
    marked = rig.tick(sentinels=True)
    timer = rig.timer_emit()
    indicator, warning = expected_texts(fault)
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    for item in ticks:
        assert item["indicator"] == indicator and item["warning"] == warning
        assert item["elapsed"].startswith("01:01:0")
        assert item["control_mode"] == "ACTIVE" and item["source_running"]
        expected_state = "INTERRUPTED" if fault == "storage" and not residue else "RECORDING"
        assert item["stored_state"] == expected_state
        if residue:
            assert item["captured"] == UNKNOWN_CAPTURED
        else:
            assert item["captured"].startswith(CAPTURED_PREFIX)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []
    if fault == "storage":
        assert all(item["storage_failed"] and not item["accepting"] for item in ticks)


def test_unisolated_ai_failure_still_follows_the_recording_facts(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X1-XO-tick: an error outside the safe set is not isolated, but comes last."""
    start(rig, live=True)
    inject(rig, residue=False, fault="storage")
    calls: list[int] = []

    def failing() -> None:
        calls.append(1)
        raise RuntimeError("fixture: unexpected AI failure")

    monkeypatch.setattr(rig.window.ai_bridge, "tick", failing)
    marked = rig.tick(sentinels=True)
    assert calls == [1]
    assert marked["error_type"] == "RuntimeError"
    assert marked["sections"] == ALL_SECTIONS
    assert marked["indicator"] == STORAGE_INDICATOR and marked["warning"] == STORAGE_ALERT


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_ai_tick_failure_is_isolated(kind: str, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """X1-TICK-<kind>"""
    start(rig, live=True)
    inject(rig, residue=False, fault="storage")
    calls: list[int] = []

    def failing() -> None:
        calls.append(1)
        raise KINDS[kind]()

    monkeypatch.setattr(rig.window.ai_bridge, "tick", failing)
    ticks = [rig.tick() for _ in range(2)]
    marked = rig.tick(sentinels=True)
    timer = rig.timer_emit()
    assert len(calls) == 4  # every tick reached the AI tick
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    assert all(item["indicator"] == STORAGE_INDICATOR for item in ticks)
    assert all(item["captured"].startswith(CAPTURED_PREFIX) for item in ticks)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_chunks_failure_is_isolated(kind: str, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """X1-CHUNKS-<kind>: only the tick's own chunks read fails."""
    start(rig, live=False)
    inject(rig, residue=False, fault="storage")
    original = rig.library.chunks
    fired: list[int] = []

    def chunks(session_id: str) -> Any:
        if sys._getframe(1).f_code.co_name == "_tick":
            fired.append(1)
            raise KINDS[kind]()
        return original(session_id)

    monkeypatch.setattr(rig.library, "chunks", chunks)
    ticks = [rig.tick() for _ in range(2)]
    marked = rig.tick(sentinels=True)
    timer = rig.timer_emit()
    assert len(fired) == 4
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    assert all(item["captured"] == UNKNOWN_CAPTURED for item in ticks)
    assert all(item["indicator"] == STORAGE_INDICATOR for item in ticks)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []


def test_real_timer_shows_the_storage_failure(rig: Rig) -> None:
    """X1-TIMER-R-S (wall clock, lenient): the real 250 ms timer, residue + live STT."""
    start(rig, live=True)
    inject(rig, residue=True, fault="storage")
    seen: list[str] = []
    with rig.monkeypatch.context() as patch:
        patch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
        rig.window.timer.start(250)
        started = time.monotonic()
        try:
            wait(rig.app, lambda: time.monotonic() - started >= 1.2, timeout=3)
        finally:
            rig.window.timer.stop()
    facts = rig.facts()
    assert seen == []
    assert facts["indicator"] == STORAGE_INDICATOR and facts["warning"] == STORAGE_ALERT
    assert facts["captured"] == UNKNOWN_CAPTURED
