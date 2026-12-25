"""GS-P03c: the CLI catch-all prints one closed JSON line for exceptions outside the caught kinds.

GS-P03 contract r4 unit c (build/gs-p03-contract/r4/, accepted by decisions-r5). Ten rows inject
``TypeError(canary)`` at each command's own first call. Supplementary rows (outside the
denominator): X-01 pins that ``SystemExit`` still passes through; X-02 and X-03 give a closed code
or an identifier phrase as the first argument, so the choice of the closed code function is
observed (r2, review S3-3). Every catch-all row also pins an empty stderr and no log record with
the exception or the canary (r2, review S3-1 and S3-2). Expected values are hand literals and a
hand table; no closed code set or code function of ``recoryn.cli`` is imported for an oracle.
Spies inside ``cli.main`` only record; assertions run outside it, because the catch-all also
catches AssertionError (review O-3). This module does not import the GS-P03b test module. Case
document: docs/testing/gs-p03c-cli-catch-all-cases.md.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pytest

from recoryn import cli
from recoryn.storage import Library

pytestmark = pytest.mark.e2e

CANARY = "GSP03_CANARY C:\\GSP03\\secret tok-5f1e"
MESSAGE = "Operation failed; media preserved"

# Hand table (contract r4 C-C2, cases c.1): argv after --root, the injected Library method and
# whether the payload carries "code". Every coded row expects "STORAGE_ERROR" for a canary.
COMMANDS: dict[str, tuple[list[str], str, bool]] = {
    "EXPORT": (["export", "s1", "--output", "{out}"], "get_session", False),
    "SIMULATE": (["simulate", "--seconds", "0.05"], "create_session", False),
    "INSPECT": (["inspect", "s1"], "get_session", False),
    "LIST": (["list"], "sessions_page", False),
    "LISTU": (["list", "--unfinished"], "unfinished_sessions", True),
    "FINALIZE": (["finalize", "s1"], "finalize_unfinished", True),
    "RECOVER": (["recover", "s1"], "recover_session", True),
    "DELETE": (["delete", "s1"], "delete_session", False),
    "LISTD": (["list", "--delete-pending"], "pending_deletions", True),
    "RETRY": (["delete", "s1", "--retry-only"], "deletion_generation", True),
}


def inject(monkeypatch: pytest.MonkeyPatch, name: str, error: BaseException) -> list[int]:
    """Replace one Library method so its first call raises ``error``; returns the call log."""
    calls: list[int] = []

    def refuse(self: Any, *args: Any, **kwargs: Any) -> Any:
        calls.append(1)
        raise error

    monkeypatch.setattr(Library, name, refuse)
    return calls


def one_json(out: str) -> dict[str, Any]:
    lines = out.strip().splitlines()
    assert len(lines) == 1, out
    value = json.loads(lines[0])
    assert isinstance(value, dict)
    return value


def clean(text: str, *paths: Path) -> None:
    """No canary, no traceback and no given path (raw or JSON-escaped) in the output."""
    assert CANARY not in text and "GSP03_CANARY" not in text
    assert "Traceback" not in text
    for path in paths:
        raw = str(path)
        assert raw not in text and json.dumps(raw)[1:-1] not in text


def no_leaked_record(caplog: pytest.LogCaptureFixture) -> None:
    """No log record carries the exception (exc_info) or the canary (review S3-2)."""
    leaked = [r for r in caplog.records if r.exc_info or "GSP03_CANARY" in r.getMessage()]
    assert leaked == []


@pytest.mark.parametrize("command", list(COMMANDS), ids=[f"GSP03C-CE-{c}-TYPE" for c in COMMANDS])
def test_an_uncaught_exception_kind_prints_the_internal_error_line(
    command: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    root, out_dir = tmp_path / "lib", tmp_path / "out"
    template, method, coded = COMMANDS[command]
    argv = [part.replace("{out}", str(out_dir)) for part in template]
    calls = inject(monkeypatch, method, TypeError(CANARY))
    with caplog.at_level(logging.DEBUG):
        code = cli.main(["--root", str(root), *argv])
    out, err = capsys.readouterr()
    assert code == 1, out + err
    assert err == ""  # review S3-1: not even a type name on stderr
    payload = one_json(out)
    if coded:
        assert payload == {"error": "INTERNAL_ERROR", "code": "STORAGE_ERROR", "message": MESSAGE}
    else:
        assert payload == {"error": "INTERNAL_ERROR", "message": MESSAGE}
    assert calls, "the named injection point was reached"
    clean(out + err, root, out_dir)
    no_leaked_record(caplog)
    if command == "EXPORT":
        assert not out_dir.exists()


@pytest.mark.parametrize("case_id", ["GSP03C-X-01"], ids=["GSP03C-X-01"])
def test_system_exit_still_passes_through(
    case_id: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Supplementary (outside the denominator): SystemExit is not an Exception (contract C-C3)."""
    root = tmp_path / "lib"
    error = SystemExit(CANARY)
    calls = inject(monkeypatch, "check_management_history", error)
    with pytest.raises(SystemExit) as raised:
        cli.main(["--root", str(root), "list"])
    out, err = capsys.readouterr()
    assert raised.value is error
    assert out == ""
    assert calls
    clean(err, root)


# Review S3-3: a closed code or an identifier phrase as the first argument shows which closed
# code function the catch-all uses (outside the denominator; hand-written expected codes).
FIRST_ARGUMENT: dict[str, tuple[list[str], str, str, str]] = {
    "GSP03C-X-02": (
        ["list", "--delete-pending"],
        "pending_deletions",
        "DELETION_HISTORY_UNAVAILABLE",
        "DELETION_HISTORY_UNAVAILABLE",
    ),
    "GSP03C-X-03": (
        ["finalize", "s1"],
        "finalize_unfinished",
        "Unsafe identifier",
        "STORAGE_ERROR",
    ),
}


@pytest.mark.parametrize("case_id", list(FIRST_ARGUMENT), ids=list(FIRST_ARGUMENT))
def test_the_closed_code_function_follows_the_command_family(
    case_id: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    root = tmp_path / "lib"
    argv, method, first, expected = FIRST_ARGUMENT[case_id]
    calls = inject(monkeypatch, method, TypeError(first))
    with caplog.at_level(logging.DEBUG):
        code = cli.main(["--root", str(root), *argv])
    out, err = capsys.readouterr()
    assert code == 1 and err == "", out + err
    assert one_json(out) == {"error": "INTERNAL_ERROR", "code": expected, "message": MESSAGE}
    assert calls
    clean(out + err, root)
    no_leaked_record(caplog)
