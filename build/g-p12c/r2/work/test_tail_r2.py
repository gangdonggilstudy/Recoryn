def selection_idle(window: MainWindow) -> bool:
    """GS-P01b's selection read (reader pool) has finished and nothing newer waits."""
    return not window._selection_tasks and window._selection_requested is None


def shows_no_previous_session(rig: Rig) -> None:
    panel = rig.panel
    assert panel.revision is None and panel.table.rowCount() == 0
    assert panel.versions.count() == 0 and panel.summary_candidates.count() == 0
    assert "o-SUM" not in panel.claims.toPlainText()


@pytest.mark.parametrize("row", COMBINED_ROWS)
def test_g12c_combined_row(row: str, rig_factory: Callable[..., Rig]) -> None:
    """decisions-r3 on the publish-order stack (main -> X1 -> GS-P01b -> G-P12c): selecting t
    loads it and the load absorbs the deletion refusal (C2), so the main.py guard stays quiet;
    GS-P01b's selection read of t then refuses and resets the panel (AP-1, session None). The
    worker is held so that each order is one row: AP1-T (the reset first, the tick's load of t
    last: C2's notice is final) and T-AP1 (the tick's load first, the reset last: the neutral
    no-session text is final). Neither order may show the empty transcript's run prompt, and
    the final status keeps the deletion fact."""
    path, fault, axis = parse(row)
    assert (path, fault) == ("C2", "INTENT") and axis in ("AP1-T", "T-AP1")
    rig = rig_factory("o", "t")
    window, panel = rig.window, rig.panel
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    assert panel.session_id == "o" and "o-SUM" in panel.claims.toPlainText()
    rig.reader_job("t")
    assert rig.library.delete_session("t")["state"] == "DELETE_PENDING"  # t is still listed
    warning = window.warning.text()
    errors, announced, mark = len(rig.slot_errors), len(rig.said.seen), len(rig.events)
    gate = threading.Event()
    reads: list[str] = []
    real_read = window._read_selection

    def held_read(session_id: str) -> Any:
        reads.append(session_id)
        assert gate.wait(10), "the held selection read was never released"
        return real_read(session_id)

    window._read_selection = held_read  # type: ignore[method-assign]
    try:
        rig.select("t")
        selected = rig.events[mark:]
        # The load ran and absorbed the refusal: C2 with t's deletion notice, once.
        assert selected.count("load:t") == 1 and "load-end" in selected, selected
        assert "load-raised" not in selected, selected
        assert panel.session_id == "t"
        assert RUN_TRANSCRIPTION not in panel.status.text()
        assert_fact(panel.status.text(), DELETED, rig.said.unreadable(announced))
        if axis == "AP1-T":
            gate.set()
            assert pump(rig.app, lambda: selection_idle(window))  # the read refuses: AP-1
            assert panel.session_id is None and not panel.isEnabled()
            assert panel.status.text() == NEUTRAL  # never the run prompt without a session
            shows_no_previous_session(rig)
            events = rig.tick()  # the tick loads t again and that read refuses (C2)
            assert_tick_completed(events, "t")
            assert panel.session_id == "t"
            # A new screen of t: its notice is announced again (the G-P12b version rule).
            notices = rig.said.unreadable(announced)
            assert len(notices) == 2 and all(DELETED[0] in notice for notice in notices)
            assert notices[1] == panel.status.text()
            final_notice = True
        else:
            events = rig.tick()  # the tick's load of t refuses first (C2 again, same screen)
            assert_tick_completed(events, "t")
            assert panel.session_id == "t"
            assert RUN_TRANSCRIPTION not in panel.status.text()
            gate.set()
            assert pump(rig.app, lambda: selection_idle(window))  # the reset comes last
            assert panel.session_id is None
            assert panel.status.text() == NEUTRAL
            assert len(rig.said.unreadable(announced)) == 1  # the neutral text is not announced
            final_notice = False
    finally:
        gate.set()
        del window._read_selection
    assert reads == ["t"]
    status = panel.status.text()
    # decisions-r3: no run prompt, and the deletion fact survives in either final state.
    assert RUN_TRANSCRIPTION not in status
    assert (DELETED[0] in status) if final_notice else (status == NEUTRAL)
    assert "삭제" in status
    shows_no_previous_session(rig)
    assert not panel.isEnabled()
    assert window.warning.text() == warning
    assert rig.slot_errors[errors:] == []


# --- no-session rows (decisions-r3 N1/N2): the panel's own empty texts -------------------------


def run_n_guard(rig: Rig) -> None:
    """P2: the load of t raises outside the panel's set (sqlite3); the main.py selection guard
    resets the panel (GS-P01b AP-1). The tick's load of t fails again, isolated by X1."""
    window, panel = rig.window, rig.panel
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    store = panel.store
    real = store.active_transcript
    hits: list[str] = []

    def refusing(session_id: str, *args: Any, **kwargs: Any) -> Any:
        if session_id == "t":
            hits.append(session_id)
            raise sqlite3.OperationalError("database is locked")
        return real(session_id, *args, **kwargs)

    store.active_transcript = refusing  # type: ignore[method-assign]
    errors, announced, mark = len(rig.slot_errors), len(rig.said.seen), len(rig.events)
    rig.select("t")
    assert pump(rig.app, lambda: selection_idle(window))
    assert "load-raised" in rig.events[mark:]  # the guard, not the panel, caught it
    assert panel.session_id is None and not panel.isEnabled()
    assert panel.status.text() == NEUTRAL
    assert window.details.toPlainText() == SELECTION_SAFE
    events = rig.tick()
    assert "load:t" in events and "load-raised" in events  # fails again, isolated (X1)
    assert panel.session_id is None and panel.status.text() == NEUTRAL
    assert len(hits) >= 2  # the injection point was reached by both loads
    assert rig.said.unreadable(announced) == []  # outside the set: no unreadable notice
    assert rig.slot_errors[errors:] == []


def run_n_delete(rig: Rig) -> None:
    """P3: the selected session is deleted; main.py _delete_result resets the panel."""
    window, panel = rig.window, rig.panel
    rig.select("s")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    assert panel.session_id == "s"
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    window.delete_selected()  # QMessageBox.question answers Yes (Rig)
    assert rig.settle(15)
    assert pump(rig.app, lambda: selection_idle(window))
    rig.tick()
    listed = [
        window.sessions.item(index).data(Qt.ItemDataRole.UserRole)
        for index in range(window.sessions.count())
    ]
    assert listed == ["o"] and window.selected_session() is None
    assert window.warning.text() == DELETE_DONE
    assert panel.session_id is None
    assert panel.status.text() == NEUTRAL
    assert rig.said.unreadable(announced) == []
    assert rig.slot_errors[errors:] == []


def run_n_empty(rig: Rig) -> None:
    """N2 control: a live session without a revision keeps the run prompt."""
    window, panel = rig.window, rig.panel
    rig.library.create_session("e")
    window.refresh_sessions()
    assert rig.settle()
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    rig.select("e")
    assert pump(rig.app, lambda: selection_idle(window))
    events = rig.tick()
    assert "load:e" in events and "load-end" in events
    assert panel.session_id == "e" and panel.revision is None
    assert panel.status.text() == RUN_PROMPT
    assert rig.said.unreadable(announced) == []
    assert rig.slot_errors[errors:] == []


@pytest.mark.parametrize("row", [row for row in NO_SESSION_ROWS if row.endswith("-T")])
def test_g12c_no_session_row(row: str, rig_factory: Callable[..., Rig]) -> None:
    path, fault, axis = parse(row)
    assert (path, axis) == ("N", "T")
    if fault == "GUARD":
        run_n_guard(rig_factory("o", "t"))
    elif fault == "DELETE":
        run_n_delete(rig_factory("o", "s"))
    else:
        assert fault == "EMPTY", row
        run_n_empty(rig_factory("o"))


@pytest.mark.parametrize("row", [row for row in NO_SESSION_ROWS if not row.endswith("-T")])
def test_g12c_no_session_panel(row: str, world: World, app: QApplication) -> None:
    """G12C-N-PANEL (P4): the rule itself, as main.py's resets drive the panel members."""
    assert parse(row) == ("N", "PANEL", None)
    world.session("a")
    panel, said = world.panel(Split())
    panel.load("a")
    errors = len(world.slot_errors)
    panel.session_id = None  # what _disable_panel / _delete_result do before show_transcript
    panel.show_transcript(None)
    assert panel.status.text() == NEUTRAL
    panel.session_id = "a"  # a live session that truly has no revision keeps the prompt
    panel.show_transcript(None)
    assert panel.status.text() == RUN_PROMPT
    assert said.unreadable() == []
    assert world.slot_errors[errors:] == []
