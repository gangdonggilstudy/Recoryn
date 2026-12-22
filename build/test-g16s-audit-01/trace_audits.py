"""TEST-G16S-AUDIT-01 diagnosis plugin (`-p trace_audits`): who refreshes the receipt.

Wraps Library.verify_deletion_history and DeletionHistoryState.publish-side receipt
creation; records each call's short stack (recoryn/tests frames only) and result,
plus each job_authority yield value, into G16S_TRACE (JSON) at session end.
Diagnosis only; never shipped.
"""
import json
import os
import traceback
from collections import Counter
from contextlib import contextmanager

import pytest

from recoryn.storage import library as _lib

_calls: Counter = Counter()
_auth: Counter = Counter()
_orig_verify = _lib.Library.verify_deletion_history
_orig_job_authority = _lib.Library.job_authority


def _site() -> str:
    frames = [
        f"{os.path.basename(f.filename)}:{f.lineno}:{f.name}"
        for f in traceback.extract_stack()[:-2]
        if ("recoryn" in f.filename or "tests" in f.filename) and "trace_audits" not in f.filename
    ]
    return " <- ".join(reversed(frames[-6:]))


def _verify(self, *args, **kwargs):  # type: ignore[no-untyped-def]
    result = _orig_verify(self, *args, **kwargs)
    _calls[(_site(), json.dumps(kwargs.get("fresh", False)), result.get("status"))] += 1
    return result


@contextmanager
def _job_authority(db_path, session_id):  # type: ignore[no-untyped-def]
    with _orig_job_authority(db_path, session_id) as state:
        _auth[state] += 1
        yield state


_lib.Library.verify_deletion_history = _verify  # type: ignore[method-assign]
_lib.Library.job_authority = staticmethod(_job_authority)  # type: ignore[method-assign]


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):  # type: ignore[no-untyped-def]
    out = os.environ["G16S_TRACE"]
    rows = [
        {"site": k[0], "fresh": k[1], "status": k[2], "count": v} for k, v in _calls.most_common()
    ]
    with open(out, "w", encoding="utf8") as fh:
        json.dump({"verify": rows, "job_authority": dict(_auth)}, fh, indent=2)
