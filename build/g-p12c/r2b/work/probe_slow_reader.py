

# --- r2b probe (p8, not a row): the selection read ends right after the fault -----------------


@pytest.fixture(autouse=True)
def _read_ends_after_the_fault(monkeypatch: pytest.MonkeyPatch) -> None:
    """Order fixture: each GS-P01b selection read waits (at most 3 s) for the second Rig.tick,
    i.e. the first tick after the T row's fault, and that tick starts only once the read is
    done. A row that injects its fault before the read ends (r2) meets the read's refusal; a
    row that waits for the read first (r2b) lets it time out before the fault instead."""
    release = threading.Event()
    real_read = MainWindow._read_selection
    real_tick = Rig.tick
    calls = {"tick": 0}

    def read(self: MainWindow, session_id: str) -> Any:
        release.wait(3.0)
        return real_read(self, session_id)

    def tick(self: Rig) -> list[str]:
        calls["tick"] += 1
        if calls["tick"] == 2:
            release.set()
            assert pump(self.app, lambda: selection_idle(self.window))
        return real_tick(self)

    monkeypatch.setattr(MainWindow, "_read_selection", read)
    monkeypatch.setattr(Rig, "tick", tick)
