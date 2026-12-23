"""Reviewer pytest plugin (-p rvaudit): count network/subprocess audit events in the test process.

Only observes; never blocks. Written for GS-P01a review root r1 (not an author file).
"""

from __future__ import annotations

import json
import os
import sys

_EVENTS = {"socket.connect": 0, "socket.getaddrinfo": 0, "socket.sendto": 0, "subprocess.Popen": 0}
_SAMPLES: list[str] = []


def _hook(event: str, args: tuple) -> None:
    if event in _EVENTS:
        _EVENTS[event] += 1
        if len(_SAMPLES) < 20:
            try:
                _SAMPLES.append(f"{event} {args!r}"[:300])
            except Exception:  # noqa: BLE001
                _SAMPLES.append(event)


def pytest_configure(config) -> None:  # noqa: ANN001
    sys.addaudithook(_hook)


def pytest_unconfigure(config) -> None:  # noqa: ANN001
    out = os.environ.get("RV_AUDIT_OUT")
    if out:
        with open(out, "w", encoding="utf-8") as handle:
            json.dump({"events": _EVENTS, "samples": _SAMPLES}, handle, ensure_ascii=False, indent=1)
