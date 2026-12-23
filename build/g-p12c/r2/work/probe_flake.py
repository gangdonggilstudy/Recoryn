

# --- r2 HEAVY follow-up probe (p8, not a row): C1-*-T with GS-P01b's selection read late -------


@pytest.mark.parametrize("fault", ["HISTORY", "INTENT"])
def test_probe_tick_row_late_selection_read(fault: str, rig_factory: Callable[..., Rig]) -> None:
    """The tick row's steps, but GS-P01b's selection read of s is released only after the fault
    is in place (what a slow reader pool does). Expected on the stack: the late read refuses,
    the panel is reset to None, and the tick's load(s) becomes a switch (C2), emptying the view."""
    rig = rig_factory("s")
    window = rig.window
    gate = threading.Event()
    real_read = window._read_selection

    def late(session_id: str) -> Any:
        gate.wait(10)
        return real_read(session_id)

    window._read_selection = late  # type: ignore[method-assign]
    if fault == "HISTORY":
        rig.reader_job("s")
    rig.select("s")
    rig.tick()
    before = view(rig.panel)
    if fault == "INTENT":
        rig.reader_job("s")
        assert rig.library.delete_session("s")["state"] == "DELETE_PENDING"
    else:
        rig.residue.write_bytes(b"{")
    gate.set()
    assert pump(rig.app, lambda: not window._selection_tasks and window._selection_requested is None)
    del window._read_selection
    rig.tick()
    after = view(rig.panel)
    print("PROBE", fault, "before", before["rows"], before["revision"] is not None,
          "after", after["session"], after["rows"], after["revision"] is not None,
          "status", rig.panel.status.text())
    assert after == before, (before, after)  # fails if the late read's reset changes the view
