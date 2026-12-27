"""DEF-CI-FLAKE-R18 (decision-ci-flake-r18): what a stalled recorder was doing, for a failure
message only.

A wait budget that runs out, or a stop that raises WRITER_ACK_PENDING, reports the live recorder
workers' innermost frames and each open Library's registration wait ring, so the next CI stall
names its point. Observation only: it reads thread frames and an in-memory ring, takes no lock
the product takes and returns text. A frame is `<package-relative file>:<line> <function>` (a
file outside recoryn/ and tests/ by its name only), a worker is named by its role, never by its
session id, and a ring entry keeps its closed fields. It never raises: a failure of its own is
reported as "unavailable", so it cannot replace the failure it describes. The body is
capped at _LINES lines in all.
"""

from __future__ import annotations

import sys
import threading
import traceback
from pathlib import PurePath

_ROLES = ("writer", "health", "sealer")
_FRAMES = 6
_WAITS = 8
_FIELDS = ("kind", "phase", "point", "seconds", "outcome", "past_deadline")
_LINES = 16  # the note's body lines in all; the rest is counted, not shown


def _where(filename: str) -> str:
    parts = PurePath(filename).parts
    for anchor in ("recoryn", "tests"):
        if anchor in parts:
            index = len(parts) - 1 - parts[::-1].index(anchor)
            return "/".join(parts[index:])
    return parts[-1] if parts else "?"


def _frames() -> list[str]:
    frames = sys._current_frames()
    lines = []
    for thread in threading.enumerate():
        role = next((r for r in _ROLES if thread.name.startswith(f"recoryn-{r}-")), None)
        if role is None or thread.ident not in frames:
            continue
        stack = traceback.extract_stack(frames[thread.ident])[-_FRAMES:]
        inner = " <- ".join(f"{_where(f.filename)}:{f.lineno} {f.name}" for f in reversed(stack))
        lines.append(f"  {role}: {inner}")
    return lines or ["  no live recorder worker"]


def _waits() -> list[str]:
    from recoryn.storage import library as library_module

    owners = getattr(library_module.Library, "_job_authorities", None)
    libraries = list(owners.values()) if owners is not None else []
    lines = []
    for index, library in enumerate(libraries):
        ring = getattr(library, "_publication_waits", None)
        if ring is None:
            continue
        entries = []
        for entry in list(ring)[-_WAITS:]:
            values = []
            for field in _FIELDS:
                value = entry.get(field)
                values.append(f"{value:.3f}" if isinstance(value, float) else str(value))
            entries.append("(" + ", ".join(values) + ")")
        lines.append(f"  library {index} waits {' '.join(entries) or 'none'}")
    return lines or ["  no open library with a wait ring"]


def stall_note() -> str:
    """The note text; never raises. Frames and waits are guarded apart, so a failure in
    one keeps the other; the body is capped at _LINES lines."""
    body: list[str] = []
    for name, part in (("frames", _frames), ("waits", _waits)):
        try:
            body.extend(part())
        except Exception as error:  # never replace the failure they describe
            body.append(f"  {name} unavailable: {type(error).__name__}")
    if len(body) > _LINES:
        body = body[:_LINES] + [f"  ... {len(body) - _LINES} more lines"]
    return "\nstall diagnostics (DEF-CI-FLAKE-R18):\n" + "\n".join(body)
