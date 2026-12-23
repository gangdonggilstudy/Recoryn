"""GS-P01-OBS1-FIX r2: r1 candidate main.py + RV1-01 (ENDED is read from storage).
Each replacement must occur exactly once in the r1 candidate."""
import hashlib, pathlib, sys
R1 = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/candidate/src/recoryn/ui/main.py")
OUT = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/r2/candidate/src/recoryn/ui/main.py")
EDITS = [
    (
        '''        """Whether the recorder's session records or pauses; None when unknown.

        Recorder memory decides first. Storage is read only for modes memory cannot
        settle, and a failed read means unknown instead of an exception.
        """''',
        '''        """Whether the recorder's session records or pauses; None when unknown.

        Recorder memory decides only while capture runs (STARTING, ACTIVE, PAUSED).
        Every other mode is read from storage: ENDED means the stop task finished, not
        that the session was finalized (a DEFERRED stop leaves it PAUSED). A failed
        read means unknown instead of an exception.
        """''',
    ),
    (
        '''        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
        if mode == "ENDED":
            return False
''',
        '''        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
''',
    ),
]
text = R1.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("a738307c"), "r1 hash"
for old, new in EDITS:
    assert text.count(old) == 1, (old[:40], text.count(old))
    text = text.replace(old, new)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
