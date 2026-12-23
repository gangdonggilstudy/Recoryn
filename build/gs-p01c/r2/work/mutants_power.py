"""GS-P01c r2 optional checks for the GSC-R1-02 assertions (candidate main.py d6e301c6).
usage: mutants_power.py <MP1|MP2|RESTORE> <tree>
MP1 resume does not audit the history again (no _request_history(force=True))
MP2 suspend/resume do not invalidate the deletion history receipt"""
import hashlib
import pathlib
import sys

SRC = pathlib.Path("D:/project/Recoryn/build/gs-p01c/candidate/src/recoryn/ui/main.py")
REL = "src/recoryn/ui/main.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("d6e301c6348c9fed")
MUTANTS = {
    "MP1": ("""                self.history.set_suspended(False)
                self._request_history(force=True)
""", """                self.history.set_suspended(False)
                pass  # MP1: no audit after resume
"""),
    "MP2": ("""            self.history.set_suspended(True)
            self.library.invalidate_deletion_history()
""", """            self.history.set_suspended(True)
            pass  # MP2: the receipt is not invalidated
"""),
}
ident, tree = sys.argv[1], pathlib.Path(sys.argv[2])
out = text
if ident != "RESTORE":
    old, new = MUTANTS[ident]
    assert text.count(old) == 1, ident
    out = text.replace(old, new, 1)
    compile(out, REL, "exec")
(tree / REL).write_bytes(out.encode("utf-8"))
for pyc in (tree / "src/recoryn/ui/__pycache__").glob("main.*.pyc"):
    pyc.unlink()
print(ident, hashlib.sha256(out.encode()).hexdigest()[:16])
