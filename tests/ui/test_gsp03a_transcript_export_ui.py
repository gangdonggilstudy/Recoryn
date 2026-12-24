"""GS-P03a UI rows (G01BR-15): TF 15, TR 5, TU 2, TD 1, TW 3, TV 2 on the real
``ContentPanel.export``.

Hand table: docs/testing/gs-p03a-transcript-export-cases.md. ``getSaveFileName`` is replaced
(the native dialog is a real-device observation); the operation is an inline runner, except
TW, which uses a real MainWindow's ``DesktopAI.operation`` and its content panel. Faults and
barriers patch ``ExportIo`` methods at class level. Expected bytes and status texts are hand
literals; nothing that produces them is imported. Offscreen Qt, OS TEMP, no device, network
or credential store (a fake CredentialVault backs every MainWindow).
"""

from __future__ import annotations

import contextlib
import errno
import hashlib
import json
import os
import re
import sqlite3
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication, QFileDialog, QVBoxLayout, QWidget

from recoryn.app.desktop import DesktopRecorder
from recoryn.content import ContentStore, Segment
from recoryn.domain import StateConflict, ValidationError
from recoryn.jobs import JobStore
from recoryn.storage import Library
from recoryn.ui import content as content_module
from recoryn.ui.content import ContentPanel

pytestmark = pytest.mark.ui

SESSION = "gsp03a"
SEGMENTS = [Segment("s", 0, 1, "한글"), Segment("hour", 3_599_999, 3_600_001, "&<tag>\r\n\r\n끝")]
LITERAL = {
    "srt": "1\n00:00:00,000 --> 00:00:00,001\n한글\n\n2\n00:59:59,999 --> 01:00:00,001\n&<tag>\n끝\n",
    "vtt": "WEBVTT\n\n1\n00:00:00.000 --> 00:00:00.001\n한글\n\n2\n00:59:59.999 --> "
    "01:00:00.001\n&amp;&lt;tag&gt;\n끝\n",
    "txt": "한글\n&<tag>\r\n\r\n끝",
}
CANARY = "GSP03_CANARY C:\\GSP03\\secret tok-5f1e"
FILTER = "SRT (*.srt);;VTT (*.vtt);;Text (*.txt);;JSON (*.json)"
DONE = "전사 내보내기를 완료했습니다."
TEXT = {
    "EXPORT_TARGET_EXISTS": "같은 이름의 파일이나 폴더가 있어 내보내지 않았습니다 · 다른 이름을 고르세요.",
    "EXPORT_TARGET_UNSAFE": "이 위치에는 내보낼 수 없습니다 · 네트워크·링크·장치 이름이 아닌 로컬 폴더에서 "
    "새 이름을 고르세요.",
    "EXPORT_TARGET_INSIDE_LIBRARY": "라이브러리 폴더 안에는 내보낼 수 없습니다 · 라이브러리 밖 폴더를 "
    "고르세요.",
    "EXPORT_TARGET_UNSUPPORTED_FORMAT": "지원하지 않는 형식입니다 · SRT·VTT·TXT·JSON 중 하나로 "
    "저장하세요.",
    "EXPORT_SESSION_DELETED": "이 세션은 삭제됐거나 삭제가 진행 중이라 내보내지 않았습니다.",
    "EXPORT_HISTORY_UNAVAILABLE": "삭제 이력을 확인할 수 없어 내보내지 않았습니다.",
    "EXPORT_FAILED": "전사를 내보내지 못했습니다.",
    "BUSY": "다른 AI 작업이 진행 중이라 내보내지 않았습니다 · 끝난 뒤 다시 내보내세요.",
}
AI_STOPPED = "AI 작업 중단"


def et() -> Any:
    """The module under test, imported per row (the base tree then reports row by row)."""
    from recoryn.app import export_target

    return export_target


TF_ROWS = {  # id -> (file name, chosen filter, final name or None, literal key)
    "GSP03A-TF-01": ("t.srt", "SRT (*.srt)", "t.srt", "srt"),
    "GSP03A-TF-02": ("t.SRT", "SRT (*.srt)", "t.SRT", "srt"),
    "GSP03A-TF-03": ("t.vtt", "SRT (*.srt)", "t.vtt", "vtt"),
    "GSP03A-TF-04": ("t.VTT", "SRT (*.srt)", "t.VTT", "vtt"),
    "GSP03A-TF-05": ("t.txt", "SRT (*.srt)", "t.txt", "txt"),
    "GSP03A-TF-06": ("t.TXT", "SRT (*.srt)", "t.TXT", "txt"),
    "GSP03A-TF-07": ("t.json", "SRT (*.srt)", "t.json", "json"),
    "GSP03A-TF-08": ("t.JSON", "SRT (*.srt)", "t.JSON", "json"),
    "GSP03A-TF-09": ("t", "SRT (*.srt)", "t.srt", "srt"),
    "GSP03A-TF-10": ("t", "VTT (*.vtt)", "t.vtt", "vtt"),
    "GSP03A-TF-11": ("t", "Text (*.txt)", "t.txt", "txt"),
    "GSP03A-TF-12": ("t", "JSON (*.json)", "t.json", "json"),
    "GSP03A-TF-13": ("t.doc", "SRT (*.srt)", None, None),
    "GSP03A-TF-14": ("t.txt", "SRT (*.srt)", "t.txt", "txt"),
    "GSP03A-TF-15": ("t", "Other (*.*)", None, None),
}
TR_IDS = [f"GSP03A-TR-{i:02d}" for i in range(1, 6)]
TU_IDS = ["GSP03A-TU-01", "GSP03A-TU-02"]
TW_IDS = ["GSP03A-TW-01", "GSP03A-TW-02", "GSP03A-TW-03"]
TV_IDS = ["GSP03A-TV-01", "GSP03A-TV-02"]


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


def pump(app: QApplication, predicate: Callable[[], bool], timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.002)
    app.processEvents()
    return predicate()


def json_expected(revision_id: str, loaded: dict[str, Any]) -> None:
    """Structure oracle (contract r4 cases a.3): a hand dict, the input's revision id, a
    64-hex content hash."""
    content_hash = loaded.pop("content_hash")
    assert re.fullmatch(r"[0-9a-f]{64}", content_hash)
    assert loaded == {
        "schema_version": 1,
        "revision_id": revision_id,
        "session_id": SESSION,
        "kind": "corrected",
        "segments": [
            {
                "segment_id": "s",
                "start_ms": 0,
                "end_ms": 1,
                "text": "한글",
                "speaker": None,
                "provenance": "audio",
                "track_id": None,
                "timing_quality": "model",
            },
            {
                "segment_id": "hour",
                "start_ms": 3599999,
                "end_ms": 3600001,
                "text": "&<tag>\r\n\r\n끝",
                "speaker": None,
                "provenance": "audio",
                "track_id": None,
                "timing_quality": "model",
            },
        ],
        "parent_revision_id": None,
        "complete": True,
        "coverage": {
            "schema_version": 1,
            "planned": ["s", "hour"],
            "completed": ["s", "hour"],
            "failed": [],
            "missing": [],
        },
        "audio_revision_id": None,
        "revision_type": "transcript",
    }


def check_json_bytes(raw: bytes, revision_id: str) -> None:
    assert not raw.startswith(b"\xef\xbb\xbf") and not raw.endswith(b"\n")
    parsed = json.loads(raw.decode("utf-8"))
    again = json.dumps(parsed, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    assert raw == again.encode("utf-8")  # standard-library re-serialization, no product code
    json_expected(revision_id, parsed)


class Inline:
    """The panel's operation: runs the work now and hands its value to ``done``."""

    def __init__(self) -> None:
        self.busy = False
        self.calls = 0

    def __call__(
        self, action: Callable[[], Any], done: Any = None, *, failed: Any = None, **_: Any
    ) -> bool:
        if self.busy:
            return False
        self.calls += 1
        value = action()
        if done is not None:
            done(value)
        return True


class Dialog:
    """Stands in for QFileDialog.getSaveFileName; records its arguments and can act while
    'open' (the modal's nested event loop)."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.answer: tuple[str, str] = ("", "")
        self.during: Callable[[], None] | None = None
        self.seen: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(self))

    def __call__(self, *args: Any, **kwargs: Any) -> tuple[str, str]:
        self.seen.append((args, kwargs))
        if self.during is not None:
            self.during()
        return self.answer


class Root(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.session: str | None = None

    def selected_session(self) -> str | None:
        return self.session


class Env:
    def __init__(self, app: QApplication, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.app = app
        self.library = Library(root / "library")
        self.store = ContentStore(self.library)
        self.jobs = JobStore(self.library.db_path)
        self.held: list[tuple[Any, Any]] = []
        self.out = root / "out"
        self.out.mkdir()
        self.dialog = Dialog(monkeypatch)
        self.operation = Inline()
        self.window = Root()
        QVBoxLayout(self.window)
        self.panel = ContentPanel(self.store, self.operation)
        self.window.layout().addWidget(self.panel)
        self.window.show()
        self.library.create_session(SESSION)
        self.revision = self.store.create_transcript(SESSION, SEGMENTS)
        self.panel.load(SESSION)
        assert self.panel.revision is not None

    def intent(self, session: str) -> None:
        """A deletion intent that stays pending: a claimed reader Job holds the session."""
        job = self.jobs.create("summarization", f"{session}-reader-{time.monotonic_ns()}")
        self.jobs.bind_session(job.job_id, session)
        held = self.jobs.claim(job.job_id, "reader")
        self.held.append((job, held))
        assert self.library.delete_session(session)["state"] == "DELETE_PENDING"

    def export(self, filename: str, chosen: str = "SRT (*.srt)") -> None:
        self.dialog.answer = (filename, chosen)
        self.panel.export()

    def close(self) -> None:
        # TEST-QT-LIFETIME-01: a row's closure keeps env (and its widget tree) in a cycle
        self.dialog.during = None
        residue = self.library.root / "deletion-journal" / ".tmp-gsp03a"
        if residue.exists():
            residue.unlink()
        for job, held in self.held:
            with contextlib.suppress(Exception):
                self.jobs.fail(job.job_id, held.attempt_id, held.fence, "DONE")
        self.panel.close()
        self.panel.deleteLater()
        self.window.close()
        self.app.processEvents()
        self.jobs.close()
        self.store.close()
        self.library.close()


@pytest.fixture
def env(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Env]:
    built = Env(app, tmp_path, monkeypatch)
    try:
        yield built
    finally:
        built.close()


@pytest.mark.parametrize("row", list(TF_ROWS), ids=list(TF_ROWS))
def test_gsp03a_formats(row: str, env: Env) -> None:
    name, chosen, final, key = TF_ROWS[row]
    jobs_text = env.panel.job_status.text()
    env.export(str(env.out / name), chosen)
    if final is None:
        assert env.panel.status.text() == TEXT["EXPORT_TARGET_UNSUPPORTED_FORMAT"]
        assert os.listdir(env.out) == []
    else:
        assert os.listdir(env.out) == [final]  # one final file, no temporary left
        raw = (env.out / final).read_bytes()
        if key == "json":
            check_json_bytes(raw, env.revision)
        else:
            assert raw == LITERAL[key].encode("utf-8")
        assert env.panel.status.text() == DONE
    assert env.panel.job_status.text() == jobs_text


@pytest.mark.parametrize("row", TR_IDS, ids=TR_IDS)
def test_gsp03a_timing_and_authority(row: str, env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    jobs_text = env.panel.job_status.text()
    target = env.out / "t.srt"
    if row == "GSP03A-TR-01":
        other = env.store.create_transcript(
            SESSION, [Segment("b", 0, 5, "다른 버전")], expected_active=env.revision
        )
        env.dialog.during = lambda: env.panel.show_transcript(env.store.transcript(other))
        env.export(str(target))
        assert target.read_bytes() == LITERAL["srt"].encode("utf-8")  # the clicked revision
        assert env.panel.status.text() == DONE
    elif row == "GSP03A-TR-02":
        env.library.create_session("other")
        after_switch: list[str] = []

        def switch() -> None:
            env.panel.load("other")
            assert env.panel.revision is None
            after_switch.append(env.panel.status.text())

        env.dialog.during = switch
        env.export(str(target))
        assert target.read_bytes() == LITERAL["srt"].encode("utf-8")
        assert env.panel.status.text() == after_switch[0]  # no completion on the new screen
    elif row == "GSP03A-TR-03":
        real_sync = et().ExportIo.sync

        def sync_then_delete(io: Any, stream: Any) -> None:
            real_sync(io, stream)
            env.intent(SESSION)  # after the temporary is written, before the recheck

        monkeypatch.setattr(et().ExportIo, "sync", sync_then_delete)
        env.export(str(target))
        assert env.panel.status.text() == TEXT["EXPORT_SESSION_DELETED"]
        assert os.listdir(env.out) == []
    elif row == "GSP03A-TR-04":
        env.dialog.during = lambda: env.intent(SESSION)
        opened: list[Path] = []
        real_open = et().ExportIo.open_new
        monkeypatch.setattr(
            et().ExportIo, "open_new", lambda io, path: opened.append(path) or real_open(io, path)
        )
        env.export(str(target))
        assert env.panel.status.text() == TEXT["EXPORT_SESSION_DELETED"]
        assert os.listdir(env.out) == [] and opened == []
    else:
        residue = env.library.root / "deletion-journal" / ".tmp-gsp03a"
        env.dialog.during = lambda: residue.write_bytes(b"{")
        opened = []
        real_open = et().ExportIo.open_new
        monkeypatch.setattr(
            et().ExportIo, "open_new", lambda io, path: opened.append(path) or real_open(io, path)
        )
        env.export(str(target))
        assert env.panel.status.text() == TEXT["EXPORT_HISTORY_UNAVAILABLE"]
        assert os.listdir(env.out) == [] and opened == []
    assert env.panel.job_status.text() == jobs_text


@pytest.mark.parametrize("row", TU_IDS, ids=TU_IDS)
def test_gsp03a_cancel_and_busy(row: str, env: Env) -> None:
    before = env.panel.status.text()
    if row == "GSP03A-TU-01":
        env.dialog.answer = ("", "")
        env.panel.export()
        assert env.panel.status.text() == before and env.operation.calls == 0
    else:
        env.operation.busy = True
        env.export(str(env.out / "t.srt"))
        assert env.panel.status.text() == TEXT["BUSY"]
    assert os.listdir(env.out) == []


@pytest.mark.parametrize("row", ["GSP03A-TD-01"], ids=["GSP03A-TD-01"])
def test_gsp03a_dialog_arguments(row: str, env: Env) -> None:
    """GSP03A-TD-01: no overwrite question (the no-replace publish decides) and a unique
    default name built by hand from the session and the clicked revision."""
    env.export("")  # cancelled: only the call is observed
    ((args, kwargs),) = env.dialog.seen
    values = list(args) + list(kwargs.values())
    assert f"transcript-{SESSION[:12]}-{env.revision[:8]}.srt" in values
    assert FILTER in values
    options = [v for v in values if isinstance(v, QFileDialog.Option)]
    assert options and all(v & QFileDialog.Option.DontConfirmOverwrite for v in options)


def media(library: Library) -> dict[str, str]:
    root = library.root / "sessions"
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name in ("audio.pcm", "blocks.jsonl")
    }


@pytest.mark.parametrize("row", ["GSP03A-TV-01"], ids=["GSP03A-TV-01"])
def test_gsp03a_inside_library_shows_its_refusal(row: str, env: Env) -> None:
    """GSP03A-TV-01 (S3-R4-1): the pre-judgement refusal (worker step 1, TARGET_REFUSED)."""
    from tests.e2e.test_ai_workflow import recording

    session = recording(env.library)
    env.store.create_transcript(session, SEGMENTS)
    env.panel.load(session)
    originals = media(env.library)
    assert originals  # a real recording's media
    jobs_text = env.panel.job_status.text()
    listed = set(os.listdir(env.library.root))
    env.export(str(env.library.root / "t.srt"))
    assert env.panel.status.text() == TEXT["EXPORT_TARGET_INSIDE_LIBRARY"]
    assert env.panel.job_status.text() == jobs_text and AI_STOPPED not in jobs_text
    assert set(os.listdir(env.library.root)) == listed and media(env.library) == originals
    # Side assertion (S3-R4-1): every result kind and code reads as the hand table.
    cases = [
        (et().ExportResult("DONE"), DONE),
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_UNSAFE"),
            TEXT["EXPORT_TARGET_UNSAFE"],
        ),
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_INSIDE_LIBRARY"),
            TEXT["EXPORT_TARGET_INSIDE_LIBRARY"],
        ),
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_EXISTS"),
            TEXT["EXPORT_TARGET_EXISTS"],
        ),
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_UNSUPPORTED_FORMAT"),
            TEXT["EXPORT_TARGET_UNSUPPORTED_FORMAT"],
        ),
        (et().ExportResult("PUBLISH_EXISTS"), TEXT["EXPORT_TARGET_EXISTS"]),
        (et().ExportResult("IO_FAILED", error=OSError(CANARY)), TEXT["EXPORT_FAILED"]),
        (
            et().ExportResult("IO_FAILED", error=OSError(CANARY), leftover=".recoryn-export-x.tmp"),
            TEXT["EXPORT_FAILED"] + " · 남은 임시 파일: .recoryn-export-x.tmp",
        ),
        (et().ExportResult("PLATFORM_UNSUPPORTED"), TEXT["EXPORT_FAILED"]),
        (
            et().ExportResult("READ_REFUSED", error=StateConflict("Session has a deletion intent")),
            TEXT["EXPORT_SESSION_DELETED"],
        ),
        (
            et().ExportResult("RECHECK_REFUSED", error=StateConflict("CONTENT_SESSION_DELETED")),
            TEXT["EXPORT_SESSION_DELETED"],
        ),
        (
            et().ExportResult(
                "READ_REFUSED", error=ValidationError("DELETION_HISTORY_UNAVAILABLE")
            ),
            TEXT["EXPORT_HISTORY_UNAVAILABLE"],
        ),
        (
            et().ExportResult(
                "RECHECK_REFUSED", error=StateConflict("DELETION_HISTORY_UNAVAILABLE")
            ),
            TEXT["EXPORT_HISTORY_UNAVAILABLE"],
        ),
        (et().ExportResult("READ_REFUSED", error=KeyError("r")), TEXT["EXPORT_FAILED"]),
        (
            et().ExportResult(
                "READ_REFUSED", error=StateConflict("Session has a deletion intent", 1)
            ),
            TEXT["EXPORT_FAILED"],
        ),
        (
            et().ExportResult(
                "READ_REFUSED", error=ValidationError("Session has a deletion intent")
            ),
            TEXT["EXPORT_FAILED"],
        ),
    ]
    # r2 (decisions-r1 R1-03 option A): a leftover temporary is named after every result.
    left = ".recoryn-export-y.tmp"
    named = " · 남은 임시 파일: " + left
    cases += [
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_UNSAFE", leftover=left),
            TEXT["EXPORT_TARGET_UNSAFE"] + named,
        ),
        (
            et().ExportResult("TARGET_REFUSED", code="EXPORT_TARGET_INSIDE_LIBRARY", leftover=left),
            TEXT["EXPORT_TARGET_INSIDE_LIBRARY"] + named,
        ),
        (et().ExportResult("PUBLISH_EXISTS", leftover=left), TEXT["EXPORT_TARGET_EXISTS"] + named),
        (
            et().ExportResult(
                "RECHECK_REFUSED",
                error=StateConflict("Session has a deletion intent"),
                leftover=left,
            ),
            TEXT["EXPORT_SESSION_DELETED"] + named,
        ),
        (
            et().ExportResult(
                "RECHECK_REFUSED",
                error=ValidationError("DELETION_HISTORY_UNAVAILABLE"),
                leftover=left,
            ),
            TEXT["EXPORT_HISTORY_UNAVAILABLE"] + named,
        ),
    ]
    for result, text in cases:
        assert content_module._export_text(result) == text, result


@pytest.mark.parametrize("row", ["GSP03A-TV-02"], ids=["GSP03A-TV-02"])
def test_gsp03a_existing_file_shows_its_refusal(row: str, env: Env) -> None:
    """GSP03A-TV-02 (S3-R4-1): a user file of the same name is never touched."""
    existing = env.out / "t.srt"
    existing.write_bytes(b"the user's own file")
    stamp = existing.stat().st_mtime_ns
    jobs_text = env.panel.job_status.text()
    env.export(str(existing))
    assert env.panel.status.text() == TEXT["EXPORT_TARGET_EXISTS"]
    assert env.panel.job_status.text() == jobs_text and AI_STOPPED not in jobs_text
    assert os.listdir(env.out) == ["t.srt"]
    assert existing.read_bytes() == b"the user's own file" and existing.stat().st_mtime_ns == stamp


class FakeVault:
    def read(self, key: str) -> bytes | None:
        return None

    def write(self, *args: Any) -> None:
        pytest.fail("no credential writes")

    def delete(self, *args: Any) -> None:
        pytest.fail("no credential deletion")


def forbidden(device: str, loopback: bool) -> Any:
    raise AssertionError("no capture device is opened")


@pytest.fixture
def real(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Any]:
    """A real MainWindow (its DesktopAI.operation and content panel), fresh per row."""
    import recoryn.security as security
    from recoryn.security import CredentialVault
    from recoryn.ui.main import MainWindow

    vault = FakeVault()
    monkeypatch.setattr(
        security, "CredentialVault", lambda: CredentialVault(backend=vault, namespace="gsp03a")
    )
    library = Library(tmp_path / "library")
    setup = ContentStore(library)
    library.create_session(SESSION)
    revision = setup.create_transcript(SESSION, SEGMENTS)
    setup.close()
    out = tmp_path / "out"
    out.mkdir()
    dialog = Dialog(monkeypatch)
    window = MainWindow(library, recorder=DesktopRecorder(library, forbidden))
    window.timer.stop()
    try:
        assert window.ai_bridge.panel.store.library is library
        panel = window.ai_bridge.panel
        panel.load(SESSION)
        assert panel.revision is not None and panel.revision["revision_id"] == revision
        yield {
            "app": app,
            "window": window,
            "panel": panel,
            "dialog": dialog,
            "out": out,
            "library": library,
            "revision": revision,
            "vault": vault,
        }
    finally:
        dialog.during = None  # TEST-QT-LIFETIME-01: a row's closure over `real`
        window.close()
        pump(app, lambda: window._closing)
        window.deleteLater()
        app.processEvents()
        library.close()


@pytest.mark.parametrize("row", TW_IDS, ids=TW_IDS)
def test_gsp03a_real_operation_results(
    row: str, real: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    window, panel, out = real["window"], real["panel"], real["out"]
    assert window.privacy_panel.vault._backend is real["vault"]
    target = out / "t.srt"
    jobs_text = panel.job_status.text()
    if row == "GSP03A-TW-01":

        def drop_revision() -> None:
            uri = Path(real["library"].db_path).resolve().as_uri()
            with contextlib.closing(sqlite3.connect(uri, uri=True)) as db:
                db.execute("DELETE FROM content_revisions WHERE revision_id=?", (real["revision"],))
                db.commit()

        real["dialog"].during = drop_revision
        expected = TEXT["EXPORT_FAILED"]
    elif row == "GSP03A-TW-02":

        def failing_write(io: Any, stream: Any, data: bytes) -> None:
            raise OSError(errno.EIO, CANARY)

        monkeypatch.setattr(et().ExportIo, "write", failing_write)
        expected = TEXT["EXPORT_FAILED"]
    else:
        real_sync = et().ExportIo.sync

        def sync_then_race(io: Any, stream: Any) -> None:
            real_sync(io, stream)
            target.write_bytes(b"another program won the name")

        monkeypatch.setattr(et().ExportIo, "sync", sync_then_race)
        expected = TEXT["EXPORT_TARGET_EXISTS"]
    real["dialog"].answer = (str(target), "SRT (*.srt)")
    panel.export()
    assert pump(real["app"], lambda: not window.ai_bridge.busy)
    shown, jobs = panel.status.text(), panel.job_status.text()
    assert shown == expected
    assert jobs == jobs_text and AI_STOPPED not in jobs
    for text in (shown, jobs):
        assert CANARY not in text and "Traceback" not in text
    if row == "GSP03A-TW-01":
        assert "삭제" not in shown and "보존" not in shown  # no false deletion or safety claim
        assert os.listdir(out) == []
    elif row == "GSP03A-TW-02":
        assert os.listdir(out) == []
    else:
        assert os.listdir(out) == ["t.srt"]
        assert target.read_bytes() == b"another program won the name"


def test_gsp03a_ui_census() -> None:
    assert len(TF_ROWS) == 15 and len(TR_IDS) == 5 and len(TU_IDS) == 2
    assert len(TW_IDS) == 3 and len(TV_IDS) == 2
    assert 15 + 5 + 2 + 1 + 3 + 2 == 28
