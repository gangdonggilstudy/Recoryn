"""GS-P01-OBS1-FIX r2 single-site mutants (case space section 7). Applies one exact
replacement to the mutation copy's main.py; RESTORE writes the r2 fix back.
usage: python mutants.py <ID|RESTORE>
"""
import hashlib, pathlib, sys

FIX = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/r2/candidate/src/recoryn/ui/main.py")
TARGET = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/r2/run/g-mut/src/recoryn/ui/main.py")
MEMORY = '''        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
'''
EXCEPT = "        except (KeyError, ValueError, OSError, sqlite3.Error):"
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
    "X3": (MEMORY, ""),
    "X4": ("""        self.stop_button.setEnabled(not self.busy and not idle)""",
           """        self.stop_button.setEnabled(not self.busy and live is True)"""),
    "X5": ("""        idle = live is False  # unknown""", """        idle = live is not True  # unknown"""),
    "X6": (MEMORY, MEMORY + '''        if mode == "ENDED":
            return False
'''),
    "X7": (EXCEPT, "        except (KeyError, OSError, sqlite3.Error):"),
    "X8": ("""        self.busy = True
        try:
            task = Task(action)""", """        self.busy = True
        self._update_controls()
        try:
            task = Task(action)"""),
    "X9": (EXCEPT, "        except (ValueError, OSError, sqlite3.Error):"),
    "X10": (EXCEPT, "        except (KeyError, ValueError, sqlite3.Error):"),
    "X11": (EXCEPT, "        except (KeyError, ValueError, OSError):"),
    "X12": ('''        if mode in {"STARTING", "ACTIVE", "PAUSED"}:''',
            '''        if mode in {"STARTING", "ACTIVE"}:'''),
}
ident = sys.argv[1]
fixed = FIX.read_bytes().decode("utf-8")
assert hashlib.sha256(fixed.encode()).hexdigest().startswith("91d9ee8f"), "r2 fix hash"
if ident == "RESTORE":
    TARGET.write_bytes(fixed.encode()); print("restored", hashlib.sha256(TARGET.read_bytes()).hexdigest()[:16]); sys.exit(0)
old, new = MUTANTS[ident]
assert fixed.count(old) == 1, (ident, fixed.count(old))
TARGET.write_bytes(fixed.replace(old, new).encode())
print(ident, "applied", hashlib.sha256(TARGET.read_bytes()).hexdigest()[:16])
