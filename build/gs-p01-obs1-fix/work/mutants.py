"""GS-P01-OBS1-FIX single-site mutants. Applies one exact replacement at a time to the
mutation copy's main.py, runs only tests/ui/test_operation_busy_ui.py, restores the fix.
usage: python mutants.py <ID>   (prints the replacement count check; run.sh does the run)
"""
import pathlib, sys

FIX = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/candidate/src/recoryn/ui/main.py")
TARGET = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/run/mut-lf/src/recoryn/ui/main.py")
MUTANTS = {
    "X1": ("""            task = Task(action)
        except BaseException:
            self.busy = False  # nothing was started, so no completion would clear it
            raise""", """            task = Task(action)
        except BaseException:
            raise"""),
    "X2": ("""            self.pool.start(task)
        except BaseException:
            self._tasks.discard(task)
            self.busy = False  # nothing was started, so no completion would clear it
            raise""", """            self.pool.start(task)
        except BaseException:
            raise"""),
    "X3": ("""        mode = self.recorder.capture_progress().control_mode
        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
        if mode == "ENDED":
            return False
""", """        mode = self.recorder.capture_progress().control_mode
"""),
    "X4": ("""        self.stop_button.setEnabled(not self.busy and not idle)""",
           """        self.stop_button.setEnabled(not self.busy and live is True)"""),
    "X5": ("""        idle = live is False  # unknown""", """        idle = live is not True  # unknown"""),
    "X6": ("""        if mode == "ENDED":
            return False
""", ""),
    "X7": ("""        except (KeyError, ValueError, OSError, sqlite3.Error):
            return None""", """        except (KeyError, OSError, sqlite3.Error):
            return None"""),
    "X8": ("""        self.busy = True
        try:
            task = Task(action)""", """        self.busy = True
        self._update_controls()
        try:
            task = Task(action)"""),
}
ident = sys.argv[1]
fixed = FIX.read_text(encoding="utf-8")
if ident == "RESTORE":
    TARGET.write_text(fixed, encoding="utf-8", newline="\n"); print("restored"); sys.exit(0)
old, new = MUTANTS[ident]
assert fixed.count(old) == 1, (ident, fixed.count(old))
TARGET.write_text(fixed.replace(old, new), encoding="utf-8", newline="\n")
print(ident, "applied")
