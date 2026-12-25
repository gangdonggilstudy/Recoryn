"""GS-P03b: CLI default root, caught-error output and audio export regressions (tests only).

GS-P03 contract r4 unit b (build/gs-p03-contract/r4/, accepted by decisions-r5). Every row
pins the current HEAD behaviour; the product is unchanged. Expected values are hand literals
and hand tables; no closed code set or code function of ``recoryn.cli`` is imported for an
oracle. Case document: docs/testing/gs-p03b-cli-output-cases.md (52 rows; 49 here, 3 in
tests/ui/test_gsp03b_output_ui.py).
"""

from __future__ import annotations

import _winapi
import contextlib
import hashlib
import io
import json
import os
import sqlite3
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from recoryn import cli
from recoryn.storage import Library

pytestmark = pytest.mark.e2e

CANARY = "GSP03_CANARY C:\\GSP03\\secret tok-5f1e"
MESSAGE = "Operation failed; media preserved"
MEDIA = {"audio.pcm", "blocks.jsonl"}


# --- helpers ----------------------------------------------------------------------------------


def case(case_id: str) -> Any:
    """A single-row parametrize so the node ID carries the contract case ID."""
    return pytest.mark.parametrize("case_id", [case_id], ids=[case_id])


def run(argv: list[str]) -> tuple[int, str, str]:
    """``cli.main`` in-process with stdout and stderr captured (independent of pytest capture)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def finalized(root: Path) -> str:
    """A library with one FINALIZED synthetic session (the CLI's own simulate path)."""
    code, out, err = run(["--root", str(root), "simulate", "--seconds", "0.02"])
    assert code == 0, out + err
    return str(json.loads(out)["session_id"])


def mapping(folder: Path) -> dict[str, str]:
    """(relative path -> sha256) of every exported file except export.json (S2-4)."""
    return {
        path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and path.relative_to(folder).as_posix() != "export.json"
    }


def index(folder: Path) -> Any:
    """export.json parsed; HEAD has no nondeterministic key to drop."""
    return json.loads((folder / "export.json").read_text(encoding="utf-8"))


def media(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name in MEDIA
    }


def clean(text: str, *paths: Path | str) -> None:
    """No canary, no traceback and no given path (raw or JSON-escaped) in the output."""
    assert CANARY not in text and "GSP03_CANARY" not in text
    assert "Traceback" not in text
    for path in paths:
        raw = str(path)
        assert raw not in text and json.dumps(raw)[1:-1] not in text


def one_json(out: str) -> dict[str, Any]:
    lines = out.strip().splitlines()
    assert len(lines) == 1, out
    value = json.loads(lines[0])
    assert isinstance(value, dict)
    return value


# --- CR: CLI default root -----------------------------------------------------------------------

CR = {"GSP03B-CR-01": "set", "GSP03B-CR-02": "missing", "GSP03B-CR-03": "empty"}


@pytest.mark.parametrize("case", list(CR), ids=list(CR))
def test_cli_default_root_branches(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home, lad = tmp_path / "home", tmp_path / "LAD"
    monkeypatch.setenv("USERPROFILE", str(home))  # Path.home() on Windows
    monkeypatch.setenv("HOME", str(home))
    mode = CR[case]
    if mode == "set":
        monkeypatch.setenv("LOCALAPPDATA", str(lad))
        expected = lad / "Recoryn"
    else:
        if mode == "missing":
            monkeypatch.delenv("LOCALAPPDATA", raising=False)
        else:
            monkeypatch.setenv("LOCALAPPDATA", "")
        expected = home / ".local" / "share" / "recoryn"
    assert cli._default_root() == expected
    assert cli._parser().parse_args(["list"]).root == expected
    assert not expected.exists() and not home.exists() and not lad.exists()


# --- CE: caught exceptions print a closed payload ----------------------------------------------

COMMANDS: dict[str, tuple[list[str], str]] = {
    "EXPORT": (["export", "s1", "--output", "{out}"], "get_session"),
    "SIMULATE": (["simulate", "--seconds", "0.05"], "create_session"),
    "INSPECT": (["inspect", "s1"], "get_session"),
    "LIST": (["list"], "sessions_page"),
    "LISTU": (["list", "--unfinished"], "unfinished_sessions"),
    "FINALIZE": (["finalize", "s1"], "finalize_unfinished"),
    "RECOVER": (["recover", "s1"], "recover_session"),
    "DELETE": (["delete", "s1"], "delete_session"),
}
EXCEPTIONS: dict[str, tuple[Callable[[str], BaseException], str]] = {
    "VALUE": (ValueError, "ValueError"),
    "RUNTIME": (RuntimeError, "RuntimeError"),
    "OS": (OSError, "OSError"),
    "SQLITE": (sqlite3.Error, "Error"),  # sqlite3.Error.__name__
    "KEY": (KeyError, "KeyError"),
}
CODED = {"LISTU", "FINALIZE", "RECOVER"}  # hand table: the commands whose payload has "code"
CE = [(command, error) for command in COMMANDS for error in EXCEPTIONS]


def inject(monkeypatch: pytest.MonkeyPatch, name: str, error: BaseException) -> list[int]:
    calls: list[int] = []

    def refuse(self: Any, *args: Any, **kwargs: Any) -> Any:
        calls.append(1)
        raise error

    monkeypatch.setattr(Library, name, refuse)
    return calls


@pytest.mark.parametrize(("command", "error"), CE, ids=[f"GSP03B-CE-{c}-{e}" for c, e in CE])
def test_caught_errors_print_one_closed_json_line(
    command: str,
    error: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root, out_dir = tmp_path / "lib", tmp_path / "out"
    template, method = COMMANDS[command]
    argv = [part.replace("{out}", str(out_dir)) for part in template]
    kind, name = EXCEPTIONS[error]
    calls = inject(monkeypatch, method, kind(CANARY))
    code = cli.main(["--root", str(root), *argv])
    out, err = capsys.readouterr()
    assert code == 1, out + err
    payload = one_json(out)
    expected_keys = {"error", "code", "message"} if command in CODED else {"error", "message"}
    assert set(payload) == expected_keys
    assert payload["error"] == name and payload["message"] == MESSAGE
    if command in CODED:
        assert payload["code"] == ("NOT_FOUND" if error == "KEY" else "STORAGE_ERROR")
    assert calls, "the named injection point was reached"
    clean(out + err, root, out_dir)
    if command == "EXPORT":
        assert not out_dir.exists()
    if command == "DELETE":
        assert media(root) == {}  # vacuous by design: each row has an empty library (case doc)


@case("GSP03B-CE-KBI")
def test_keyboard_interrupt_prints_the_interrupted_payload(
    case_id: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "lib"
    calls = inject(monkeypatch, "check_management_history", KeyboardInterrupt(CANARY))
    code = cli.main(["--root", str(root), "list"])
    out, err = capsys.readouterr()
    assert code == 130
    assert one_json(out) == {"error": "INTERRUPTED", "recovery_available": True}
    assert calls
    clean(out + err, root)


# --- RE: audio export, repeated and refused ------------------------------------------------------


@case("GSP03B-RE-01")
def test_two_new_targets_hold_the_same_export(case_id: str, tmp_path: Path) -> None:
    root = tmp_path / "lib"
    session = finalized(root)
    before = media(root)
    assert before  # the finalized session has its original media (not a vacuous comparison)
    first, second = tmp_path / "a", tmp_path / "b"
    for target in (first, second):
        code, out, err = run(["--root", str(root), "export", session, "--output", str(target)])
        assert code == 0, out + err
        clean(out + err, root, target)
    assert mapping(first) and mapping(first) == mapping(second)
    assert index(first) == index(second)
    assert media(root) == before


@case("GSP03B-RE-03")
def test_same_target_again_is_refused_and_the_first_result_stays(
    case_id: str, tmp_path: Path
) -> None:
    root, target = tmp_path / "lib", tmp_path / "a"
    session = finalized(root)
    code, out, err = run(["--root", str(root), "export", session, "--output", str(target)])
    assert code == 0, out + err
    first, first_index = mapping(target), (target / "export.json").read_bytes()
    code, out, err = run(["--root", str(root), "export", session, "--output", str(target)])
    assert code == 1
    one_json(out)
    clean(out + err, root, target)
    assert mapping(target) == first and (target / "export.json").read_bytes() == first_index


@case("GSP03B-RE-04")
def test_network_target_is_refused_before_any_path_access(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, network = tmp_path / "lib", "\\\\srv\\share\\out"
    session = finalized(root)
    touched: list[str] = []

    def unc(value: Any) -> bool:
        return str(value).startswith(("\\\\", "//"))

    real_path_lstat, real_lstat, real_stat = Path.lstat, os.lstat, os.stat

    def path_lstat(self: Path, *args: Any, **kwargs: Any) -> Any:
        if unc(self):
            touched.append(str(self))
            raise AssertionError("a UNC path was touched")
        return real_path_lstat(self, *args, **kwargs)

    def guarded(real: Callable[..., Any]) -> Callable[..., Any]:
        def call(path: Any, *args: Any, **kwargs: Any) -> Any:
            if unc(path):
                touched.append(str(path))
                raise AssertionError("a UNC path was touched")
            return real(path, *args, **kwargs)

        return call

    monkeypatch.setattr(Path, "lstat", path_lstat)
    monkeypatch.setattr(os, "lstat", guarded(real_lstat))
    monkeypatch.setattr(os, "stat", guarded(real_stat))
    monkeypatch.setattr(os, "mkdir", guarded(os.mkdir))  # Path.mkdir goes through os.mkdir
    code, out, err = run(["--root", str(root), "export", session, "--output", network])
    assert code == 1
    assert one_json(out)["error"] == "ValueError"
    assert touched == []  # nothing was stat'ed or created on the network path
    clean(out + err, root, network)


@case("GSP03B-RE-05")
def test_linked_ancestor_is_refused(case_id: str, tmp_path: Path) -> None:
    """The junction target is outside the library (S3-6)."""
    root = tmp_path / "lib"
    session = finalized(root)
    target, link = tmp_path / "outside", tmp_path / "link"
    target.mkdir()
    _winapi.CreateJunction(str(target), str(link))
    try:
        given = link / "out"
        code, out, err = run(["--root", str(root), "export", session, "--output", str(given)])
        assert code == 1
        assert one_json(out)["error"] == "ValueError"
        assert list(target.iterdir()) == []
        clean(out + err, root, target, link, given)
    finally:
        os.rmdir(link)  # removes the junction only


@case("GSP03B-RE-06")
def test_existing_empty_directory_is_refused_and_stays_empty(case_id: str, tmp_path: Path) -> None:
    root, empty = tmp_path / "lib", tmp_path / "empty"
    session = finalized(root)
    empty.mkdir()
    code, out, err = run(["--root", str(root), "export", session, "--output", str(empty)])
    assert code == 1
    assert one_json(out)["error"] == "FileExistsError"
    assert empty.is_dir() and list(empty.iterdir()) == []
    clean(out + err, root, empty)
