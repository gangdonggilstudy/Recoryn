

# ---- pB non-author review tail (GS-P01-X1-TICK-FIX r1) ---------------------------------
# Everything above `def dump` is the root repro harness (test_x1_live_tick.py 08fb1151...),
# copied byte for byte by prepare.py; nothing of the author's new test module is used.
# Hand oracles: the root literals above plus UNKNOWN (decision: "show unknown totals").

from recoryn.domain import StateConflict  # noqa: E402 - probe tail

UNKNOWN = "수락된 오디오 (저장 확정과 별개): 확인 불가"
CAPTURED_PREFIX = "수락된 오디오 (저장 확정과 별개): mic "
PB_OUT = Path(os.environ.get("PB_OUT", str(Path(__file__).parent / "pb-observations")))
MARKS = {
    "indicator": "SENTINEL-INDICATOR",
    "warning": "SENTINEL-WARNING",
    "track_health": "SENTINEL-TRACK-HEALTH",
    "captured": "SENTINEL-CAPTURED",
    "deletion_status": "SENTINEL-PENDING",
}


def record(name: str, value: Any) -> None:
    PB_OUT.mkdir(parents=True, exist_ok=True)
    (PB_OUT / f"{name}.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


class Order:
    """Order spy: wrappers call the real code and only append a label (no behavior change)."""

    def __init__(self, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
        self.events: list[str] = []
        window = rig.window
        for owner, name, label in (
            (window.recorder, "observations", "observations"),
            (window, "_show_capture_status", "capture_status"),
            (window.library, "chunks", "chunks"),
            (window, "_show_pending_deletions", "pending"),
            (window.ai_bridge, "tick", "ai_tick"),
        ):
            self._wrap(monkeypatch, owner, name, label)

    def _wrap(self, monkeypatch: pytest.MonkeyPatch, owner: Any, name: str, label: str) -> None:
        real = getattr(owner, name)
        events = self.events

        def spy(*args: Any, **kwargs: Any) -> Any:
            events.append(label)
            try:
                return real(*args, **kwargs)
            except BaseException as error:
                events.append(label + "!" + type(error).__name__)
                raise

        monkeypatch.setattr(owner, name, spy)

    def take(self) -> list[str]:
        out = list(self.events)
        self.events.clear()
        return out


def full_marked(rig: Rig) -> dict[str, Any]:
    """One _tick with every field marked, incl. the pending-deletion area (S9).

    A pending entry is shown only for this tick (the unconfirmed branch reads only the
    count); every field is read right after _tick, before processEvents, so only _tick
    could have changed a marker.
    """
    window = rig.window
    saved = (window._pending_deletions, window._pending_unconfirmed)
    window._pending_deletions = {"pb-ghost": {"session_id": "pb-ghost", "media_present": False}}
    window._pending_unconfirmed = True
    for field, mark in MARKS.items():
        getattr(window, field).setText(mark)
    window.meters["mic"].setValue(77)
    window.elapsed.setText("SENTINEL-ELAPSED")
    error: BaseException | None = None
    try:
        window._tick()
    except Exception as caught:  # noqa: BLE001 - the observation itself
        error = caught
    texts = {field: getattr(window, field).text() for field in MARKS}
    sections = {field: texts[field] != mark for field, mark in MARKS.items()}
    sections["elapsed"] = window.elapsed.text() != "SENTINEL-ELAPSED"
    sections["meter"] = window.meters["mic"].value() != 77
    window._pending_deletions, window._pending_unconfirmed = saved
    rig.app.processEvents()
    return {
        "error": None if error is None else repr(error),
        "error_type": None if error is None else type(error).__name__,
        "sections": sections,
        "texts": texts,
    }


def ai_status_texts(rig: Rig) -> dict[str, str]:
    panel = rig.window.ai_bridge.panel
    return {"job_status": panel.job_status.text(), "status": panel.status.text()}


FLIP: dict[str, tuple[bool, bool, str]] = {
    "R-S": (True, True, "storage"),
    "R-S-off": (True, False, "storage"),
    "R-D": (True, True, "device"),
    "R-D-off": (True, False, "device"),
    "C-S": (False, True, "storage"),
    "C-D": (False, True, "device"),
}


@pytest.mark.parametrize("case", list(FLIP))
def test_pb_flipped(case: str, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    residue, live, fault = FLIP[case]
    window = rig.window
    window.live_stt.setChecked(live)
    baseline = rig.tick()
    ai_before = ai_status_texts(rig)
    injected = inject(rig, residue=residue, fault=fault)
    window._started_at = time.monotonic() - 3661
    order = Order(rig, monkeypatch)
    ticks, events = [], []
    for _ in range(3):
        ticks.append(rig.tick())
        events.append(order.take())
    marked = full_marked(rig)
    marked_events = order.take()
    timer = rig.timer_emit()
    ai_after = ai_status_texts(rig)
    record(
        f"flip-{case}",
        {
            "baseline": baseline,
            "injected": injected,
            "ticks": ticks,
            "events": events,
            "marked": marked,
            "marked_events": marked_events,
            "timer": timer,
            "ai_status_before": ai_before,
            "ai_status_after": ai_after,
        },
    )
    indicator = STORAGE_INDICATOR if fault == "storage" else DEVICE_INDICATOR
    alert = STORAGE_ALERT if fault == "storage" else DEVICE_ALERT
    assert baseline["error"] is None and baseline["indicator"] == REC
    for item in ticks:
        assert item["error"] is None, item["error"]  # the first tick after the fault, too
        assert item["indicator"] == indicator and item["warning"] == alert
        assert item["elapsed"].startswith("01:01:0") and item["stt_calls"] == []
        if residue:
            assert item["captured"] == UNKNOWN
            assert not item["live_tick_reached_transcribe"]
        else:
            assert item["captured"].startswith(CAPTURED_PREFIX) and item["captured"].endswith("초")
    assert marked["error"] is None and all(marked["sections"].values()), marked
    assert timer["excepthook"] == [] and timer["indicator"] == indicator
    for sequence in [*events, marked_events]:
        # Labels after the AI tick's own outcome may come from processEvents callbacks.
        cut = sequence.index("ai_tick")
        head, outcome_label = sequence[:cut], sequence[cut + 1 : cut + 2]
        assert head[:2] == ["observations", "capture_status"], sequence
        failing_read = residue and live
        assert (outcome_label == ["ai_tick!ValidationError"]) is failing_read, sequence
        assert [e for e in sequence if e.startswith("ai_tick!")] in (
            [],
            ["ai_tick!ValidationError"],
        ), sequence
        assert ("chunks!ValidationError" in head) is residue, sequence
    assert "pending" in marked_events and marked_events.index("pending") < marked_events.index(
        "ai_tick"
    )


def test_pb_flipped_real_timer(rig: Rig) -> None:
    window = rig.window
    window.live_stt.setChecked(True)
    assert rig.tick()["error"] is None
    inject(rig, residue=True, fault="storage")
    seen: list[str] = []
    with rig.monkeypatch.context() as patch:
        patch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
        window.timer.start(250)
        started = time.monotonic()
        try:
            wait(rig.app, lambda: time.monotonic() - started >= 1.6, timeout=3)
        finally:
            window.timer.stop()
    facts = rig.facts()
    record("flip-real-timer", {"excepthook": seen, **facts})
    assert seen == []
    assert facts["indicator"] == STORAGE_INDICATOR and facts["warning"] == STORAGE_ALERT
    assert facts["captured"] == UNKNOWN


def test_pb_heal_after_residue_removed(rig: Rig) -> None:
    """Isolation is per tick: once the residue is gone the totals come back."""
    window = rig.window
    window.live_stt.setChecked(True)
    assert rig.tick()["error"] is None
    inject(rig, residue=True, fault="storage")
    hidden = rig.tick()
    rig.residue.unlink()
    healed = [rig.tick() for _ in range(2)]
    record("heal", {"with_residue": hidden, "healed": healed})
    assert hidden["error"] is None and hidden["captured"] == UNKNOWN
    for item in healed:
        assert item["error"] is None
        assert item["captured"].startswith(CAPTURED_PREFIX), item["captured"]
        assert item["indicator"] == STORAGE_INDICATOR and item["warning"] == STORAGE_ALERT


@pytest.mark.parametrize("kind", ["RuntimeError", "KeyError"])
def test_pb_ai_tick_failure_with_pending(kind: str, rig: Rig) -> None:
    """C-R4: the pending-deletion area also refreshes before the AI tick (R6-XO + S9)."""
    window = rig.window
    window.live_stt.setChecked(True)
    assert rig.tick()["error"] is None
    inject(rig, residue=False, fault="storage")
    fired: list[str] = []

    def failing_tick() -> None:
        fired.append(kind)
        raise (RuntimeError("pb-xo") if kind == "RuntimeError" else KeyError("pb-xo"))

    with rig.monkeypatch.context() as patch:
        patch.setattr(window.ai_bridge, "tick", failing_tick)
        marked = full_marked(rig)
    record(f"xo-{kind}", {"marked": marked, "fired": fired})
    assert fired == [kind]
    if kind == "RuntimeError":
        assert marked["error_type"] == "RuntimeError"  # outside the safe set: not isolated
    else:
        assert marked["error"] is None
    assert all(marked["sections"].values()), marked["sections"]
    assert marked["texts"]["indicator"] == STORAGE_INDICATOR
    assert marked["texts"]["warning"] == STORAGE_ALERT


@pytest.mark.parametrize("load_fails", [False, True], ids=["load-ok", "load-fails"])
def test_pb_gp12c_k6(load_fails: bool, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """K6: after this unit the rest of _tick runs even when panel.load fails, so only an
    oracle inside DesktopAI.tick (show_ai_status / _live_tick in the same tick) can still
    tell a fixed content load from a failing one."""
    window = rig.window
    bridge = window.ai_bridge
    window.live_stt.setChecked(True)
    first = rig.tick()
    assert first["error"] is None and first["live_tick_reached_transcribe"]
    # No sealed chunk yet, so the live path creates no Job; the inner oracles are the
    # _live_tick spy and show_ai_status (called by a successful panel.load) - K6 lists both.
    calls = {"load": 0, "show_ai_status": 0, "live_tick": 0}
    real_load, real_show, real_live = bridge.panel.load, bridge.panel.show_ai_status, bridge._live_tick

    def load(session_id: str) -> Any:
        calls["load"] += 1
        if load_fails:
            raise StateConflict("Session has a deletion intent")
        return real_load(session_id)

    def show(status: Any) -> Any:
        calls["show_ai_status"] += 1
        return real_show(status)

    def live() -> Any:
        calls["live_tick"] += 1
        return real_live()

    monkeypatch.setattr(bridge.panel, "load", load)
    monkeypatch.setattr(bridge.panel, "show_ai_status", show)
    monkeypatch.setattr(bridge, "_live_tick", live)
    monkeypatch.setattr(window, "selected_session", lambda: rig.session)
    bridge._last_snapshot = None  # the next tick sees a changed key and loads
    assert wait(rig.app, lambda: not (window.busy or bridge.busy))
    marked = full_marked(rig)
    record(f"k6-{'fails' if load_fails else 'ok'}", {"marked": marked, "calls": calls})
    assert calls["load"] == 1
    # rest of _tick: runs in both rows after this unit (no longer discriminating). No fault
    # is injected here, so no alert is due and the warning marker legitimately stays.
    ran = {k: v for k, v in marked["sections"].items() if k != "warning"}
    assert marked["error"] is None and all(ran.values()), marked
    # inside DesktopAI.tick: still discriminating
    # inside DesktopAI.tick: still discriminating (panel.load itself shows a status once)
    assert calls["live_tick"] == (0 if load_fails else 1), calls
    assert (calls["show_ai_status"] == 0) is load_fails, calls
