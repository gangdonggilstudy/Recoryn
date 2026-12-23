"""pytest plugin (reviewer probe, not a product test): force the order "the selection read
finishes after the fault, right before the fault tick runs".

Per window: every worker-side selection read waits (at most 3 s) for the start of the
window's second `_tick` after the first selection request (the row's fault tick); that tick waits (at most 3 s) for the read
to finish and delivers its queued result before running. A row that injects its fault
before the selection read has finished then sees the late refusal (AP-1 reset) first.
"""
import threading


def _state(window):
    state = window.__dict__.get("_pb_order")
    if state is None:
        state = {"armed": False, "ticks": 0, "fault_tick": threading.Event(), "read_done": threading.Event(), "reads": 0}
        window.__dict__["_pb_order"] = state
    return state


def pytest_configure(config):
    import recoryn.ui.main as main_module
    from PySide6.QtWidgets import QApplication

    real_read = main_module.MainWindow._read_selection
    real_tick = main_module.MainWindow._tick
    real_request = main_module.MainWindow._request_selection

    def request(self, generation, session_id):
        _state(self)["armed"] = True  # GUI thread: ticks count from the first request on
        return real_request(self, generation, session_id)

    def read(self, session_id):
        state = _state(self)
        state["fault_tick"].wait(3.0)
        try:
            return real_read(self, session_id)
        finally:
            state["reads"] += 1
            state["read_done"].set()

    def tick(self):
        state = _state(self)
        if state["armed"]:
            state["ticks"] += 1
        if state["armed"] and state["ticks"] == 2:
            state["fault_tick"].set()
            state["read_done"].wait(3.0)
            QApplication.processEvents()  # deliver the read's queued result first
        return real_tick(self)

    main_module.MainWindow._read_selection = read
    main_module.MainWindow._tick = tick
    main_module.MainWindow._request_selection = request
