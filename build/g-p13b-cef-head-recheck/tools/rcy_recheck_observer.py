"""Recheck-only pytest plugin (G-P13b c-e / c-f on HEAD after G11b). Observes, never alters.

Loaded with ``-p rcy_recheck_observer``. Per test node it records, by wrapping and
re-raising (return values and exceptions pass through unchanged):

* ``MainWindow._tick`` calls and exceptions that escape it;
* ``DesktopAI.tick`` / ``_selected_tick`` / ``_live_tick`` / ``_live_step`` calls and every
  exception raised inside them (an exception in ``_live_step`` that ``_live_tick`` swallows
  is the G11b hold path);
* ``DesktopAI._live_hold`` after each ``_live_tick`` (non-None = G11b hold was taken);
* ``DesktopAI._transcribe`` calls with ``provisional``/``expected`` and the caller chain;
* every ``_live_blocked.add/discard`` with the calling function, file line and parent chain;
* ``DesktopAI.retry_live`` calls; ``panel.job_status`` texts after each ``_live_tick``.

The record is written to the JSON path in ``RCY_OBS_OUT`` at session end.
"""

from __future__ import annotations

import functools
import json
import os
import sys
from typing import Any

RECORD: dict[str, Any] = {"nodes": {}}
CURRENT: dict[str, Any] = {"node": "<collect>"}
DEPTH = {"live_tick": 0, "live_step": 0}


def _rec() -> dict[str, Any]:
    return RECORD["nodes"].setdefault(
        CURRENT["node"],
        {
            "main_tick": 0,
            "main_tick_exc": [],
            "bridge_tick": 0,
            "bridge_tick_exc": [],
            "selected_tick_exc": [],
            "live_tick": 0,
            "live_tick_exc": [],
            "live_step": 0,
            "live_step_exc": [],
            "live_hold_nonnull": [],
            "transcribe": [],
            "blocked_events": [],
            "retry_live": 0,
            "job_status_after_live_tick": [],
        },
    )


def _chain(start: int, depth: int = 6) -> list[str]:
    names = []
    frame = sys._getframe(start)
    while frame is not None and len(names) < depth:
        names.append(
            f"{frame.f_code.co_name}@{os.path.basename(frame.f_code.co_filename)}:{frame.f_lineno}"
        )
        frame = frame.f_back
    return names


class RecSet(set):
    def add(self, item: Any) -> None:  # type: ignore[override]
        _rec()["blocked_events"].append(
            {
                "op": "add",
                "session": str(item)[:12],
                "chain": _chain(2, 4),
                "in_live_tick": DEPTH["live_tick"] > 0,
                "in_live_step": DEPTH["live_step"] > 0,
            }
        )
        super().add(item)

    def discard(self, item: Any) -> None:  # type: ignore[override]
        _rec()["blocked_events"].append(
            {"op": "discard", "session": str(item)[:12], "chain": _chain(2, 3)}
        )
        super().discard(item)


def _wrap(owner: Any, name: str, before=None, after=None, exc_key: str | None = None) -> None:
    original = getattr(owner, name)

    @functools.wraps(original)
    def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
        if before is not None:
            before(self, args, kwargs)
        try:
            result = original(self, *args, **kwargs)
        except BaseException as error:
            if exc_key is not None:
                _rec()[exc_key].append(f"{type(error).__name__}: {error!r}"[:240])
            if after is not None:
                after(self, True)
            raise
        if after is not None:
            after(self, False)
        return result

    setattr(owner, name, wrapper)


def pytest_configure(config: Any) -> None:
    import recoryn.ui.ai_bridge as ab
    import recoryn.ui.main as main_module

    RECORD["ai_bridge_file"] = ab.__file__
    desktop = ab.DesktopAI
    original_init = desktop.__init__

    @functools.wraps(original_init)
    def init(self: Any, *args: Any, **kwargs: Any) -> None:
        original_init(self, *args, **kwargs)
        self._live_blocked = RecSet(self._live_blocked)
        RECORD.setdefault("bridges", 0)
        RECORD["bridges"] += 1

    desktop.__init__ = init  # type: ignore[method-assign]

    def count(key: str):
        def before(self: Any, args: Any, kwargs: Any) -> None:
            _rec()[key] += 1

        return before

    _wrap(main_module.MainWindow, "_tick", before=count("main_tick"), exc_key="main_tick_exc")
    _wrap(desktop, "tick", before=count("bridge_tick"), exc_key="bridge_tick_exc")
    _wrap(desktop, "_selected_tick", exc_key="selected_tick_exc")

    def live_before(self: Any, args: Any, kwargs: Any) -> None:
        _rec()["live_tick"] += 1
        DEPTH["live_tick"] += 1

    def live_after(self: Any, raised: bool) -> None:
        DEPTH["live_tick"] -= 1
        hold = getattr(self, "_live_hold", "<absent>")
        if hold is not None:
            _rec()["live_hold_nonnull"].append(repr(hold)[:120])
        text = self.panel.job_status.text()
        texts = _rec()["job_status_after_live_tick"]
        if not texts or texts[-1] != text:
            texts.append(text[:160])

    _wrap(desktop, "_live_tick", before=live_before, after=live_after, exc_key="live_tick_exc")

    def step_before(self: Any, args: Any, kwargs: Any) -> None:
        _rec()["live_step"] += 1
        DEPTH["live_step"] += 1

    def step_after(self: Any, raised: bool) -> None:
        DEPTH["live_step"] -= 1

    _wrap(desktop, "_live_step", before=step_before, after=step_after, exc_key="live_step_exc")

    def transcribe_before(self: Any, args: Any, kwargs: Any) -> None:
        _rec()["transcribe"].append(
            {
                "provisional": bool(kwargs.get("provisional", False)),
                "expected": kwargs.get("expected") is not None,
                "retry": bool(kwargs.get("retry", False)),
                "chain": _chain(3, 4),
                "in_live_tick": DEPTH["live_tick"] > 0,
                "in_live_step": DEPTH["live_step"] > 0,
            }
        )

    _wrap(desktop, "_transcribe", before=transcribe_before)
    _wrap(desktop, "retry_live", before=count("retry_live"))


def pytest_runtest_setup(item: Any) -> None:
    CURRENT["node"] = item.nodeid


def pytest_runtest_teardown(item: Any) -> None:
    CURRENT["node"] = item.nodeid


def pytest_sessionfinish(session: Any, exitstatus: int) -> None:
    out = os.environ.get("RCY_OBS_OUT")
    if out:
        RECORD["exitstatus"] = int(exitstatus)
        with open(out, "w", encoding="utf-8") as handle:
            json.dump(RECORD, handle, ensure_ascii=False, indent=2)
