"""GF-10 CLI rows: `recoryn --root R inventory [--verify]`, as a new `python -m recoryn`
process (this checkout's src) and in process. Expected outputs are hand literals.

The cp1252 runs stand in for an English Windows console or CI runner: every inventory line
and the help text must encode there (implementation note 2). No device, model or network.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from recoryn.cli import main
from recoryn.domain import SessionState
from recoryn.storage import Library
from tests.integration.test_inventory import sealed, snapshot

pytestmark = pytest.mark.e2e

SRC = Path(__file__).resolve().parents[2] / "src"
HELP_POINTS = (
    "Read-only",
    "Consent, edits, transcripts, summaries and job history are not restored",
    "the app and other commands cannot open this library",
    "file sizes and the last journal record only",
    "--verify reads all audio and journal records (about 1.2-1.6x the audio size)",
    "stdout is incomplete whenever the exit code is non-zero",
)


def environment(encoding: str | None = None) -> dict[str, str]:
    values = os.environ.copy()
    values["PYTHONPATH"] = str(SRC)
    values["PYTHONDONTWRITEBYTECODE"] = "1"
    values["PYTHONNOUSERSITE"] = "1"
    values.pop("PYTHONUTF8", None)
    values.pop("PYTHONIOENCODING", None)
    if encoding is not None:
        values["PYTHONIOENCODING"] = encoding
    return values


def process(root: Path, *args: str, encoding: str | None = None) -> tuple[int, str, str]:
    completed = subprocess.run(
        [sys.executable, "-m", "recoryn", "--root", str(root), *args],
        capture_output=True,
        env=environment(encoding),
        timeout=120,
        check=False,
    )
    codec = encoding or "utf-8"
    return (
        completed.returncode,
        completed.stdout.decode(codec, errors="replace"),
        completed.stderr.decode(codec, errors="replace"),
    )


def library(root: Path) -> Path:
    with Library(root) as store:
        store.create_session("sa")
        store.transition("sa", SessionState.RECORDING, 0)
        store.register_chunk(sealed(root, "sa", "mic", "sam1", (0, 1, 2)))
        store.transition("sa", SessionState.INTERRUPTED, 1)
    return root


EXPECTED_SA = {
    "session_id": "sa",
    "deletion_requested": False,
    "tracks": {
        "mic": {"epochs": 1, "bundles_ok": 1, "bundles_bad": 0, "frames": 1440, "seconds": 0.03}
    },
    "staging_entries": 0,
    "quarantine_entries": 0,
    "manifest": "MISSING",
    "manifest_generation": None,
    "inspection_error": None,
}


def test_cli1_command_lines_help_and_a_cp1252_console(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = library(tmp_path / "lib")
    before = snapshot(root)
    outputs = {}
    for level, extra in (("STRUCTURE", ()), ("FULL", ("--verify",))):
        code, out, err = process(root, "inventory", *extra)
        assert (code, err) == (0, "")
        lines = [json.loads(text) for text in out.splitlines()]
        assert lines[0]["verification"] == level
        assert lines[0]["consent"] == "NOT_RESTORED"
        assert lines[1:] == [EXPECTED_SA, {"sessions": 1, "complete": True}]
        outputs[level] = out
    # cp1252 stdout: the lines are ASCII, so the run ends normally with the same bytes.
    code, out, err = process(root, "inventory", encoding="cp1252")
    assert (code, err) == (0, "") and out == outputs["STRUCTURE"]
    assert snapshot(root) == before  # W across the process runs
    # In process: the same lines as the new process.
    capsys.readouterr()
    assert main(["--root", str(root), "inventory"]) == 0
    assert capsys.readouterr().out.splitlines() == outputs["STRUCTURE"].splitlines()
    assert snapshot(root) == before
    for encoding in (None, "cp1252"):
        code, out, err = process(root, "inventory", "--help", encoding=encoding)
        assert (code, err) == (0, "")
        text = " ".join(out.split())
        assert [point for point in HELP_POINTS if point not in text] == []
        assert "Traceback" not in out
    code, out, err = process(root, "--help")
    assert code == 0 and "inventory" in out


@pytest.mark.parametrize(
    "args",
    [
        ["inventory", "--page-size", "3"],
        ["inventory", "sa"],
        ["inventory", "--verify=x"],
        ["inventory", "--unfinished"],
    ],
    ids=["page-size", "positional", "verify-value", "list-option"],
)
def test_cli2_other_options_are_refused_before_anything_is_opened(
    tmp_path: Path, args: list[str]
) -> None:
    root = tmp_path / "absent" / "lib"
    code, out, err = process(root, *args)
    assert (code, out) == (2, "")
    assert "error:" in err and "Traceback" not in err
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(root), *args])
    assert refused.value.code == 2
    assert not (tmp_path / "absent").exists()
