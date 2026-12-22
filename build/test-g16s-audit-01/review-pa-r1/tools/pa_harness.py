"""review-pa-r1 (w5:pA, non-author) pytest plugin: `-p pa_harness`. Test harness only.

Independent of root's short_lifetime.py / trace_audits.py / run_module.py.
Features are switched by environment variables:

PA_LIFETIME_NS  Shorten the receipt lifetime by replacing the *default argument* of
                HistoryClockSample.within (``__defaults__``). Calls that pass an explicit
                lifetime (the 5 s REQUEST_INTERVAL_NS due check, library.py:2782) keep
                theirs. Different mechanism from root's wrapper; same intended scope.
PA_DELAY_S      Real-time mode: sleep this many seconds before the setup of every S row,
                so the real 30 s receipt (no product patch at all) is crossed in-module.
PA_MUTANT       Named fault injection in this process only (never in any source file):
                  audit_unavailable  window-coordinator audits answer UNAVAILABLE
                  coordinator_never_due  HistoryAuditCoordinator.request ignores the
                                     5 s cadence (only fresh/force start an audit)
PA_TRACE        JSON output path (always written): import origin, audits by caller,
                job_authority states, receipt age at each S row start and at each
                HISTORY_UNAVAILABLE authority, per-row outcome.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from collections import Counter
from contextlib import contextmanager

import pytest

import recoryn
from recoryn.app import history as _history
from recoryn.storage import deletion_history as _dh
from recoryn.storage import library as _lib

S_NAME = "test_a_saved_choice_reaches_only_new_snapshots["

_state: dict = {
    "recoryn_origin": recoryn.__file__,
    "python": sys.version,
    "lifetime_ns": os.environ.get("PA_LIFETIME_NS"),
    "delay_s": os.environ.get("PA_DELAY_S"),
    "mutant": os.environ.get("PA_MUTANT"),
    "within_defaults_before": list(_dh.HistoryClockSample.within.__defaults__ or ()),
    "constants": {"LIFETIME_NS": _dh.LIFETIME_NS, "REQUEST_INTERVAL_NS": _dh.REQUEST_INTERVAL_NS},
}
_audits: Counter = Counter()
_auth: Counter = Counter()
_unavailable: list[dict] = []
_rows: list[dict] = []
_current: dict = {"node": None, "audits": 0}

# --- lifetime -----------------------------------------------------------------------
if os.environ.get("PA_LIFETIME_NS"):
    _short = int(os.environ["PA_LIFETIME_NS"])
    assert _dh.REQUEST_INTERVAL_NS < _short < _dh.LIFETIME_NS
    _dh.HistoryClockSample.within.__defaults__ = (_short,)
_state["within_defaults_after"] = list(_dh.HistoryClockSample.within.__defaults__ or ())


def _receipt_ages_ms() -> list[float]:
    ages = []
    now = time.monotonic_ns()
    for owner in list(_lib.Library._job_authorities.values()):
        receipt = getattr(owner._authority, "receipt", None)
        if receipt is not None:
            ages.append(round((now - receipt.started.monotonic_ns) / 1e6, 1))
    return ages


# --- audit counting (and the audit_unavailable mutant) --------------------------------
_orig_verify = _lib.Library.verify_deletion_history
_orig_execute = _history.HistoryAuditCoordinator.execute
_in_coordinator = threading.local()  # execute runs on the window's worker thread


def _execute(self, request):  # type: ignore[no-untyped-def]
    _in_coordinator.depth = getattr(_in_coordinator, "depth", 0) + 1
    try:
        if os.environ.get("PA_MUTANT") == "audit_unavailable":
            _audits[("coordinator", str(request.fresh), "MUTANT_UNAVAILABLE")] += 1
            return {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"}
        return _orig_execute(self, request)
    finally:
        _in_coordinator.depth -= 1


def _verify(self, *args, **kwargs):  # type: ignore[no-untyped-def]
    result = _orig_verify(self, *args, **kwargs)
    caller = "coordinator" if getattr(_in_coordinator, "depth", 0) else "other"
    _audits[(caller, str(kwargs.get("fresh", False)), result.get("status"))] += 1
    if caller == "coordinator":
        _current["audits"] += 1
    return result


_history.HistoryAuditCoordinator.execute = _execute  # type: ignore[method-assign]
_lib.Library.verify_deletion_history = _verify  # type: ignore[method-assign]

if os.environ.get("PA_MUTANT") == "coordinator_never_due":
    _orig_request = _history.HistoryAuditCoordinator.request

    def _request(self, *, fresh: bool = False, force: bool = False):  # type: ignore[no-untyped-def]
        if not (fresh or force):
            return None  # the cadence is gone; only explicit fresh/force audits start
        return _orig_request(self, fresh=fresh, force=force)

    _history.HistoryAuditCoordinator.request = _request  # type: ignore[method-assign]

# --- job_authority observation ----------------------------------------------------------
_orig_job_authority = _lib.Library.job_authority


@contextmanager
def _job_authority(db_path, session_id):  # type: ignore[no-untyped-def]
    with _orig_job_authority(db_path, session_id) as state:
        _auth[state] += 1
        if state == "HISTORY_UNAVAILABLE":
            _unavailable.append({"node": _current["node"], "receipt_age_ms": _receipt_ages_ms()})
        yield state


_lib.Library.job_authority = staticmethod(_job_authority)  # type: ignore[method-assign]


# --- pytest hooks ---------------------------------------------------------------------
@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):  # type: ignore[no-untyped-def]
    if item.name.startswith(S_NAME) and os.environ.get("PA_DELAY_S"):
        time.sleep(float(os.environ["PA_DELAY_S"]))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):  # type: ignore[no-untyped-def]
    _current["node"] = item.name
    _current["audits"] = 0
    ages = _receipt_ages_ms()
    started = time.monotonic_ns()
    yield
    if item.name.startswith(S_NAME):
        _rows.append(
            {
                "id": item.name[len(S_NAME) : -1],
                "receipt_age_ms_at_call_start": ages,
                "receipt_age_ms_at_call_end": _receipt_ages_ms(),
                "coordinator_audits_in_call": _current["audits"],
                "call_ms": round((time.monotonic_ns() - started) / 1e6, 1),
            }
        )


def pytest_runtest_logreport(report):  # type: ignore[no-untyped-def]
    if report.when == "call" and S_NAME in report.nodeid:
        cid = report.nodeid.split("[")[-1].rstrip("]")
        for row in reversed(_rows):
            if row["id"] == cid:
                row["outcome"] = report.outcome
                if report.failed:
                    text = str(report.longrepr)
                    row["history_unavailable_in_failure"] = "HISTORY_UNAVAILABLE" in text
                    row["failed_in_audit_helper"] = "in audit" in text
                break


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):  # type: ignore[no-untyped-def]
    out = os.environ.get("PA_TRACE")
    if not out:
        return
    _state["audits"] = [
        {"caller": k[0], "fresh": k[1], "status": k[2], "count": v} for k, v in sorted(_audits.items())
    ]
    _state["job_authority"] = dict(_auth)
    _state["unavailable_events"] = _unavailable
    _state["s_rows"] = _rows
    with open(out, "w", encoding="utf8") as fh:
        json.dump(_state, fh, indent=1, ensure_ascii=False)
