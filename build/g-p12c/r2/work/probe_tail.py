

# --- r2 probes (p8, not rows): record the no-session states on the publish-order stack ---------

import json as _json

PROBE_OUT = Path(os.environ["G12C_PROBE_OUT"])


def _selection_idle(window: Any) -> bool:
    return not window._selection_tasks and window._selection_requested is None


def _record(name: str, rig: Rig, extra: dict[str, Any], announced: int) -> None:
    panel = rig.panel
    data = {
        "session_id": panel.session_id,
        "enabled": panel.isEnabled(),
        "status": panel.status.text(),
        "claims": panel.claims.toPlainText(),
        "details": rig.window.details.toPlainText(),
        "unreadable": rig.said.unreadable(announced),
        "slot_errors": rig.slot_errors,
        **extra,
    }
    PROBE_OUT.mkdir(parents=True, exist_ok=True)
    (PROBE_OUT / f"{name}.json").write_text(_json.dumps(data, ensure_ascii=False, indent=1), "utf-8")


@pytest.mark.parametrize("order", ["tick-then-read", "read-then-tick"])
def test_probe_combined_order(order: str, rig_factory: Callable[..., Rig]) -> None:
    rig = rig_factory("o", "t")
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    rig.reader_job("t")
    assert rig.library.delete_session("t")["state"] == "DELETE_PENDING"
    window = rig.window
    gate = threading.Event()
    real_read = window._read_selection

    def held(session_id: str) -> Any:
        gate.wait(10)
        return real_read(session_id)

    if order == "tick-then-read":
        window._read_selection = held  # type: ignore[method-assign]
    else:
        gate.set()
    announced, mark = len(rig.said.seen), len(rig.events)
    rig.select("t")
    after_select = {"session": rig.panel.session_id, "status": rig.panel.status.text(),
                    "enabled": rig.panel.isEnabled(), "events": rig.events[mark:]}
    if order == "read-then-tick":
        assert pump(rig.app, lambda: _selection_idle(window))
        after_read = {"session": rig.panel.session_id, "status": rig.panel.status.text()}
        tick_events = rig.tick()
    else:
        tick_events = rig.tick()
        after_read = {"session": rig.panel.session_id, "status": rig.panel.status.text()}
        gate.set()
        assert pump(rig.app, lambda: _selection_idle(window))
    rig.app.processEvents()
    _record(f"combined-{order}", rig, {"after_select": after_select, "mid": after_read,
                                       "tick_events": tick_events}, announced)


def test_probe_guard_sqlite(rig_factory: Callable[..., Rig]) -> None:
    rig = rig_factory("o", "t")
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    store = rig.panel.store
    real = store.active_transcript

    def refusing(session_id: str, *args: Any, **kwargs: Any) -> Any:
        if session_id == "t":
            raise sqlite3.OperationalError("database is locked")
        return real(session_id, *args, **kwargs)

    store.active_transcript = refusing  # type: ignore[method-assign]
    announced = len(rig.said.seen)
    rig.select("t")
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    tick_events = rig.tick()
    rig.app.processEvents()
    _record("guard-sqlite", rig, {"tick_events": tick_events}, announced)


def test_probe_live_empty(rig_factory: Callable[..., Rig]) -> None:
    rig = rig_factory("o")
    rig.library.create_session("e")
    rig.window.refresh_sessions()
    assert rig.settle()
    announced = len(rig.said.seen)
    rig.select("e")
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    tick_events = rig.tick()
    rig.app.processEvents()
    _record("live-empty", rig, {"tick_events": tick_events}, announced)


def test_probe_delete_done(rig_factory: Callable[..., Rig]) -> None:
    rig = rig_factory("o", "s")
    rig.select("s")
    rig.tick()
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    announced = len(rig.said.seen)
    rig.window.delete_selected()
    assert rig.settle(15)
    assert pump(rig.app, lambda: _selection_idle(rig.window))
    tick_events = rig.tick()
    rig.app.processEvents()
    listed = [rig.window.sessions.item(i).data(Qt.ItemDataRole.UserRole)
              for i in range(rig.window.sessions.count())]
    _record("delete-done", rig, {"tick_events": tick_events, "listed": listed,
                                 "selected": rig.window.selected_session(),
                                 "warning": rig.window.warning.text()}, announced)
