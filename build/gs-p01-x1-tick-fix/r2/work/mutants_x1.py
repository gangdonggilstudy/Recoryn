"""GS-P01-X1-TICK-FIX mutants (case space section 5) against the candidate main.py.
usage: python mutants_x1.py <XT1..XT11|RESTORE> <tree>"""
import hashlib
import pathlib
import sys

FIX = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix/candidate/src/recoryn/ui/main.py")
ISOLATED_TICK = """        try:
            self.ai_bridge.tick()
        except _SAFE_READ_ERRORS:
            pass  # isolated: the AI status keeps its last text; recording facts are shown
"""
FIRST_SECTION = "        # GD-26: every recording, health, storage and device section runs before the AI\n"
CHUNKS = """            try:
                chunks = [] if self.busy else self.library.chunks(recording.session_id)
            except _SAFE_READ_ERRORS:
                chunks = None  # isolated: the sealed total is unknown this tick
"""
UNKNOWN = "                chunks = None  # isolated: the sealed total is unknown this tick\n"
CONST = "_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = (KeyError, ValueError, OSError, sqlite3.Error)"
PENDING = """        if self._pending_deletions:
            # Refresh only the dedicated area; recording/device alerts keep the warning slot.
            self._show_pending_deletions()
"""
METERS = """        for track, meter in self.meters.items():
            from recoryn.ui.meter import peak_percent

            meter.setValue(peak_percent(blocks[track]) if track in blocks else 0)
"""


def mutate(text: str, ident: str) -> str:
    def one(old: str, new: str) -> str:
        nonlocal text
        assert text.count(old) == 1, (ident, old[:50], text.count(old))
        text = text.replace(old, new)
        return text

    if ident == "XT1":  # order: the isolated AI tick moves back in front (2 spans)
        one(ISOLATED_TICK, "")
        one(FIRST_SECTION, ISOLATED_TICK + FIRST_SECTION)
    elif ident == "XT2":
        one(ISOLATED_TICK, "        self.ai_bridge.tick()\n")
    elif ident == "XT3":
        one(CHUNKS, "            chunks = [] if self.busy else self.library.chunks(recording.session_id)\n")
    elif ident == "XT4":
        one(UNKNOWN, "                chunks = []  # mutant: unknown shown as zero\n")
    elif ident == "XT5":
        one(UNKNOWN, "                return  # mutant: skip the rest of the tick\n")
    elif ident in {"XT6", "XT7", "XT8", "XT9"}:
        drop = {"XT6": "ValueError, ", "XT7": "KeyError, ", "XT8": "OSError, ", "XT9": ", sqlite3.Error"}[ident]
        one(CONST, CONST.replace(drop, ""))
    elif ident == "XT11":  # partial order: the pending-deletion section moves after the AI tick
        one(PENDING, "")
        one(ISOLATED_TICK, ISOLATED_TICK + PENDING)
    elif ident == "XT10":  # partial order: the meter section moves after the AI tick (2 spans)
        one(METERS, "")
        one(ISOLATED_TICK, ISOLATED_TICK + METERS)
    else:
        raise SystemExit(f"unknown mutant {ident}")
    return text


ident, tree = sys.argv[1], pathlib.Path(sys.argv[2])
target = tree / "src/recoryn/ui/main.py"
fixed = FIX.read_bytes().decode("utf-8")
assert hashlib.sha256(fixed.encode()).hexdigest().startswith("03105b52"), "candidate hash"
result = fixed if ident == "RESTORE" else mutate(fixed, ident)
compile(result, str(target), "exec")
target.write_bytes(result.encode("utf-8"))
for cached in (target.parent / "__pycache__").glob("main.*.pyc"):
    cached.unlink()
print(ident, hashlib.sha256(target.read_bytes()).hexdigest()[:16])
