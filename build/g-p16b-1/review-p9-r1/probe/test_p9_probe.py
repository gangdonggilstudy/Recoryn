"""p9 probe for GP16B1-P9-01 (review evidence only, never published).

Path: transient start -> user browse -> the re-query reads a damaged file and adopts its
revision while browsing (shadow only) -> reset confirmed. The values are recorded, then
compared with the reviewer's static reading in report section 4.
"""

from __future__ import annotations

import json
from pathlib import Path

from tests.integration.test_device_policy import (
    GPU,
    INVALID_BYTES,
    Rig,
    rev,
    transient_start,
    v1,
)
from tests.integration.test_device_policy import (
    R as Read,
)

def test_reset_over_a_shadow_only_adopted_damaged_file(tmp_path: Path) -> None:
    rig = Rig(tmp_path, INVALID_BYTES, [Read("UNAVAILABLE", "CPU_ONLY", None, "LOCK_TIMEOUT")])
    transient_start(rig)
    record: dict[str, object] = {}
    rig.c.browse(GPU, source="user")
    rig.clock.t = 105.0
    assert rig.c.poll_retry() is True
    rig.step(1)
    view = rig.c.view()
    record["after_requery"] = {
        "state": view.state,
        "reset_allowed": view.reset_allowed,
        "chain_revision_is_invalid_rev": rig.c._chain.revision == rev(INVALID_BYTES),
        "requeried": rig.c._chain.requeried,
        "requery_shown": rig.c._requery_shown,
    }
    rig.c.reset(confirmed=True)
    rig.step(2)
    first = rig.worker.jobs[2]["result"]
    view = rig.c.view()
    record["first_reset"] = {
        "result": [first.state, first.reason],
        "state": view.state,
        "current": view.current,
        "reset_allowed": view.reset_allowed,
        "file_is_invalid": rig.path.read_bytes() == INVALID_BYTES,
        "announced": rig.announced(),
        "text": view.text,
    }
    print("P9PROBE1 " + json.dumps(record["first_reset"], ensure_ascii=True))
    rig.c.reset(confirmed=True)
    rig.step(3)
    second = rig.worker.jobs[3]["result"]
    view = rig.c.view()
    record["second_reset"] = {
        "result": [second.state, second.reason],
        "state": view.state,
        "current": view.current,
        "file_is_v1_gpu": rig.path.read_bytes() == v1(GPU),
    }
    record["store_calls"] = rig.store.calls
    print("P9PROBE " + json.dumps(record, ensure_ascii=False))
