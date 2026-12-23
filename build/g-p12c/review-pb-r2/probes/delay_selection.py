"""pytest plugin (reviewer probe, not a product test): delay GS-P01b's worker-side selection
read so it finishes after the row's fault is injected. Delay seconds from PB_SELECTION_DELAY."""
import os
import time


def pytest_configure(config):
    import recoryn.ui.main as main_module

    delay = float(os.environ.get("PB_SELECTION_DELAY", "0"))
    real = main_module.MainWindow._read_selection

    def slow(self, session_id):
        time.sleep(delay)
        return real(self, session_id)

    main_module.MainWindow._read_selection = slow
