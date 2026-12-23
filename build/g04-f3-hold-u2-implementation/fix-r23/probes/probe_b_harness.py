"""FIX-R23 (B) build probes, outside every denominator (run with run_nodes.py --extra).

B-P1: an actor that exits before ready, asked twice for the same key: both attempts fail
      with their own phase/elapsed/poll message, never FileExistsError, and leave no
      attempt directory behind.
B-P2: an actor that stalls in the work phase (guards shortened for the probe): actor.log
      carries the faulthandler stacks and the parent message names the phase.
The probe edits only the in-memory CHILD text and the guard constants of the test module.
"""

from __future__ import annotations

import pytest

import tests.integration.test_append_durability_crash as module

STARTED = "(root.parent/'started.json').write_text(json.dumps({'pid':os.getpid()}),encoding='utf-8')\n"


def test_b_p1_failed_attempts_judge_themselves(tmp_path, monkeypatch):
    assert module.CHILD.count(STARTED) == 1
    monkeypatch.setattr(module, "CHILD", module.CHILD.replace(STARTED, STARTED + "sys.exit(3)\n"))
    directory, cache = tmp_path / "g17-checkpoints", {}
    directory.mkdir()
    messages = []
    for _attempt in range(2):
        with pytest.raises(AssertionError) as caught:
            module.checkpoint_image((directory, cache), 2, 13)
        command, phase, elapsed, poll, log = caught.value.args[0]
        assert phase == "work" and poll == 3 and elapsed < module.WORK_GUARD
        messages.append((phase, poll))
    assert messages == [("work", 3), ("work", 3)]
    assert cache == {} and list(directory.iterdir()) == []  # every attempt cleaned up


def test_b_p2_a_stalled_actor_leaves_its_stacks(tmp_path, monkeypatch):
    child = module.CHILD.replace(STARTED, STARTED + "time.sleep(30)\n").replace(
        "faulthandler.dump_traceback_later(55,", "faulthandler.dump_traceback_later(1,"
    )
    assert child != module.CHILD
    monkeypatch.setattr(module, "CHILD", child)
    monkeypatch.setattr(module, "WORK_GUARD", 3.0)
    directory = tmp_path / "g17-checkpoints"
    directory.mkdir()
    with pytest.raises(AssertionError) as caught:
        module.checkpoint_image((directory, {}), 1, 1)
    command, phase, elapsed, poll, log = caught.value.args[0]
    assert phase == "work" and poll is None and elapsed >= 3.0
    assert "Thread" in log and "File" in log  # faulthandler's stack dump
    assert list(directory.iterdir()) == []
