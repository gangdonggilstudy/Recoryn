"""G09a a-2b1 integration rows (seal build/g-p09a/a2/seal/case-space.md c813ee1a, addendum r6;
decisions a-2b r1; build/g-p09a/a2b/b1/design-s4-s11.md).

CT-01A..08B (constructor birth against a maintenance C1), FX-PC/AB/HP (peer birth anchor,
freeze preparation abort, committed freeze with a pending header) and HC-01..06 (the control
header's effect on normal admission, addendum r6 R6-3). Order is made with Events at named
cuts outside every product lock (canonical 545); no sleep. Each test redirects LOCALAPPDATA.
Expectations are the canonical literals (rows-literal.md) as far as a-2b1 owns them; before
images and DDL are a-3 and stay absent here.
"""

from __future__ import annotations

import copy
import json
import shutil
import sqlite3
import threading
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest

from recoryn.app import maintenance as entry
from recoryn.app.recording import RecordingService
from recoryn.content import ContentStore
from recoryn.domain import AudioFormat, PCMBlock, StateConflict, ValidationError
from recoryn.jobs import JobStore
from recoryn.maintenance import (
    ControlReason,
    DatasetLayout,
    MaintenanceError,
    RolePath,
    control_reason,
)
from recoryn.security import ConsentStore, CostLedger, CredentialVault
from recoryn.security.credentials import CredentialService
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import _coordination as c
from recoryn.storage import _library_db as ldb
from tests import g09a_layouts as g

pytestmark = pytest.mark.integration

BUSY = ("MAINTENANCE_BUSY",)
RESUME = ("MAINTENANCE_RESUME_REQUIRED",)
CONTROL = ("MAINTENANCE_CONTROL_UNAVAILABLE",)
FMT = AudioFormat(48000, 1)


@pytest.fixture
def control(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    base = tmp_path / "localappdata"
    base.mkdir()
    monkeypatch.setenv("LOCALAPPDATA", str(base))
    return base / "Recoryn" / "control" / "v1"


class Pause:
    """Hold one worker thread at a named cut, outside every product lock."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, name: str, thread: str) -> None:
        self.reached = threading.Event()
        self.go = threading.Event()
        self.thread = thread
        monkeypatch.setitem(c._cuts, name, self.hook)

    def hook(self) -> None:
        if threading.current_thread().name == self.thread and not self.reached.is_set():
            self.reached.set()
            assert self.go.wait(30)


def run_in(name: str, call: Callable[[], Any]) -> tuple[threading.Thread, dict[str, Any]]:
    box: dict[str, Any] = {}

    def target() -> None:
        try:
            box["value"] = call()
        except BaseException as error:  # noqa: BLE001 - the outcome is the oracle
            box["error"] = error

    worker = threading.Thread(target=target, name=name)
    worker.start()
    return worker, box


def layout_of(root: Path, layout: str) -> DatasetLayout:
    return DatasetLayout(
        root, tuple(RolePath(role, path) for role, path in g.role_paths(root, layout))
    )


def core(root: Path, layout: str) -> entry.MaintenanceFacade:
    return entry._assemble_core(layout_of(root, layout), factory=entry._core_factory())


def request_keys(root: Path, layout: str) -> frozenset[c._AnchorKey]:
    paths = [path for _, path in g.role_paths(root, layout)]
    return frozenset(
        {c._key_of_file(path) for path in paths if path.is_file()}
        | {c._key_of_directory(path.parent) for path in paths}
    )


def headers(keys: frozenset[c._AnchorKey]) -> dict[str, tuple[str, int] | None]:
    result: dict[str, tuple[str, int] | None] = {}
    for key in keys:
        header = c._read_header(key)
        result[key.name()] = None if header is None else (header.state, header.generation)
    return result


def busy(error: pytest.ExceptionInfo[MaintenanceError]) -> tuple[object, object, object]:
    return (error.value.code, error.value.phase, error.value.disposition)


class MemoryBackend:
    """A fake credential backend (no Windows Credential Manager)."""

    def __init__(self) -> None:
        self.values: dict[str, bytes] = {}

    def read(self, target: str) -> bytes | None:
        return self.values.get(target)

    def write(self, target: str, secret: bytes) -> None:
        self.values[target] = secret

    def delete(self, target: str) -> None:
        self.values.pop(target, None)


def block() -> PCMBlock:
    return PCMBlock(
        "ct07",
        "mic",
        "e1",
        0,
        FMT,
        480,
        b"\x10\0" * 480,
        1_000_000,
        1_000_000,
        device_frame_position=0,
    )


# (layout, participants that keep every requested DB key known, constructor, its real close)
Setup = tuple[
    str, Callable[[Path], list[Any]], Callable[[Path, list[Any]], Any], Callable[[Any], None]
]


def _close(store: Any) -> None:
    store.close()


CT: dict[str, Setup] = {
    "01": (
        "L",
        lambda root: [JobStore(root / "library.sqlite")],
        lambda root, p: Library(root),
        _close,
    ),
    "02": (
        "L",
        lambda root: [Library(root)],
        lambda root, p: JobStore(root / "library.sqlite"),
        _close,
    ),
    "03": ("L", lambda root: [Library(root)], lambda root, p: ContentStore(p[0]), _close),
    "04": (
        "P",
        lambda root: [Library(root), CostLedger(root / "security.sqlite")],
        lambda root, p: ConsentStore(root / "security.sqlite"),
        _close,
    ),
    "05": (
        "P",
        lambda root: [Library(root), ConsentStore(root / "security.sqlite")],
        lambda root, p: CostLedger(root / "security.sqlite"),
        _close,
    ),
    "06": (
        "L",
        lambda root: [Library(root)],
        lambda root, p: RecordingService(p[0], {"mic": FMT}, session_id="ct06"),
        lambda service: service.join_writer(),
    ),
    "07": (
        "L",
        lambda root: [Library(root)],
        lambda root, p: ChunkWriter(root, block()),
        lambda w: w.abort(),
    ),
    "08": (
        "P",
        lambda root: [Library(root), ConsentStore(root / "security.sqlite")],
        lambda root, p: CredentialService(
            CredentialVault(backend=MemoryBackend(), namespace="G09A-CT08"), consents=p[1]
        ),
        lambda service: service.await_shutdown(),
    ),
}
CT_IDS = [f"G09a-X-CT-{n}{order}" for n in CT for order in "AB"]


@pytest.mark.parametrize("row", CT_IDS)
def test_constructor_birth_linearization(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """CT A: the birth reservation wins the cut; the C1 attempt with the prior seal is
    MAINTENANCE_BUSY, nothing is closed, the constructor is not erased, and the reservation
    preceded the first resource effect (source unchanged at the pause); a fresh attempt after
    the real completion succeeds. CT B: C1 first; the new birth is StateConflict
    (MAINTENANCE_BUSY) with no source write, lock, SQL or public instance; after C1 ends the
    same constructor succeeds."""
    number, order = row[-3:-1], row[-1]
    layout, setup, construct, close = CT[number]
    root = tmp_path / "root"
    g.build_legacy(root, layout)
    participants = setup(root)
    facade = core(root, layout)
    keys = request_keys(root, layout)
    try:
        if order == "A":
            prior = c._seal_completeness(keys, domain="CORE")
            pause = Pause(monkeypatch, "effect.before_first", "ct-birth")
            before = g.snapshot(root)
            worker, box = run_in("ct-birth", lambda: construct(root, participants))
            assert pause.reached.wait(30)
            assert g.snapshot(root) == before  # the reservation precedes the first effect
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(facade, seal=prior)
            assert busy(refused) == ("MAINTENANCE_BUSY", None, None)
            assert all(value is None for value in headers(keys).values())  # no C1, no header
            pause.go.set()
            worker.join(30)
            assert "error" not in box, box.get("error")  # the accepted constructor completed
            made = box["value"]
            owner = entry._close_admission(facade)  # fresh seal: the normal positive control
            assert set(headers(keys).values()) == {("CLOSED", 1)}
            c._release_c1(owner)
            close(made)
        else:
            owner = entry._close_admission(facade)
            before = g.snapshot(root)
            with pytest.raises(StateConflict) as refused_birth:
                construct(root, participants)
            assert refused_birth.value.args == BUSY
            assert g.snapshot(root) == before  # no mkdir, lock O_CREAT, SQL or source write
            c._release_c1(owner)
            close(construct(root, participants))  # after C1 ends, a fresh birth succeeds
    finally:
        for store in reversed(participants):
            store.close()


# --- FX: peer birth anchor, freeze preparation abort, committed freeze header pending ------


@pytest.mark.parametrize("row", ["G09a-X-FX-PC-01A", "G09a-X-FX-PC-01B"])
def test_peer_birth_anchor_linearization(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """FX-PC (canonical node, addendum r10 S3-4): the peer birth anchor's real S/X."""
    if row == "G09a-X-FX-PC-01A":
        _peer_birth_pc_01a(tmp_path, monkeypatch)
    else:
        _peer_birth_pc_01b(tmp_path, monkeypatch)


def _peer_birth_pc_01a(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """G09a-X-FX-PC-01A: B's trusted birth of T/B holds T's admission S before its first
    mkdir; A's valid C1 tries the same T byte 0 X only and is refused (no commit, header write,
    retire); B completes with its protection intact; A's fresh C1 then succeeds."""
    t = tmp_path / "T"
    g.build_legacy(t, "L")
    participants = [Library(t)]
    facade = core(t, "L")
    keys = request_keys(t, "L")
    try:
        pause = Pause(monkeypatch, "effect.before_first", "pc-b")
        worker, box = run_in("pc-b", lambda: Library(t / "B"))
        assert pause.reached.wait(30)
        assert not (t / "B").exists()  # B's first mkdir has not happened
        with pytest.raises(MaintenanceError) as refused:
            entry._close_admission(facade)
        assert busy(refused) == ("MAINTENANCE_BUSY", None, None)
        assert all(value is None for value in headers(keys).values())
        pause.go.set()
        worker.join(30)
        assert "error" not in box
        made = box["value"]
        owner = entry._close_admission(facade)
        c._release_c1(owner)
        made.close()
    finally:
        participants[0].close()


def _peer_birth_pc_01b(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """G09a-X-FX-PC-01B: A committed C1 with DB and DIR X and waits before its header
    publication (OPEN/g still on disk); B's birth of T/B gets no S and reads no header: no
    mkdir, create or SQL, no public return; A publishes and ends; B's fresh birth succeeds."""
    t = tmp_path / "T"
    g.build_legacy(t, "L")
    participants = [Library(t)]
    facade = core(t, "L")
    keys = request_keys(t, "L")
    try:
        pause = Pause(monkeypatch, "c1.committed", "pc-a")
        worker, box = run_in("pc-a", lambda: entry._close_admission(facade))
        assert pause.reached.wait(30)
        assert all(value is None for value in headers(keys).values())  # OPEN/g beside X
        with pytest.raises(StateConflict) as refused:
            Library(t / "B")
        assert refused.value.args == BUSY
        assert not (t / "B").exists()
        pause.go.set()
        worker.join(30)
        owner = box["value"]
        assert set(headers(keys).values()) == {("CLOSED", 1)}
        c._release_c1(owner)
        Library(t / "B").close()  # a fresh, new-nonce birth
    finally:
        participants[0].close()


def write_header(key: c._AnchorKey, state: str, generation: int) -> None:
    admission = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)
    assert admission is not None
    try:
        c._write_header(key, c._Header(key.encoded().hex(), "f" * 32, generation, state), admission)
    finally:
        admission.release()


@pytest.mark.parametrize("row", ["G09a-X-FX-AB-01", "G09a-X-FX-AB-02"])
def test_freeze_preparation_abort(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """FX-AB-01: an explicit cancel before the local C1 cut: header OPEN/7 unchanged, no
    commit, the aborted preparation never reused, the owner's fresh effect and a new
    preparation from current facts succeed. FX-AB-02: a legitimate JobStore birth advances
    membership between preparation and commit: the old seal's local recheck refuses, only the
    preparation is released (header OPEN/7), the birth completes, a fresh seal succeeds."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    library = Library(root)
    try:
        facade = core(root, "L")
        keys = request_keys(root, "L")
        for key in keys:
            write_header(key, "OPEN", 7)
        seal = c._seal_completeness(keys, domain="CORE")
        preparation = c._prepare_freeze(seal, request=keys, entry="CORE")
        if row.endswith("01"):
            c._abort_freeze(preparation)
            with pytest.raises(ValidationError):
                c._commit_c1(preparation, seal)  # the aborted preparation is never reused
        else:
            worker, box = run_in("ab-birth", lambda: JobStore(root / "library.sqlite"))
            reserved = threading.Event()
            for _ in range(3000):  # the RAM reservation shows up before its admission S
                if c._pending_births:
                    reserved.set()
                    break
                threading.Event().wait(0.001)
            assert reserved.is_set()
            with pytest.raises(StateConflict) as stale:
                c._commit_c1(preparation, seal)
            assert stale.value.args == BUSY
            worker.join(30)
            assert "error" not in box
            box["value"].close()
        assert set(headers(keys).values()) == {("OPEN", 7)}  # no header write
        assert library._resource is not None
        permit = c._admit_effect(library._resource.use, c.EffectKind.WORK_ACCEPT, remaining=1.0)
        c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce))  # a fresh effect
        owner = entry._close_admission(facade)  # current facts: fresh seal and preparation
        assert set(headers(keys).values()) == {("CLOSED", 8)}
        c._release_c1(owner)
    finally:
        library.close()


@pytest.mark.parametrize("row", ["G09a-X-FX-HP-01"])
def test_committed_freeze_header_pending(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """G09a-X-FX-HP-01: the local C1 cut committed, then the header I/O fails before CLOSED/g+1:
    not a pre-C1 abort; the broker keeps X, the closed gate and the accepted set; no new effect;
    the header generation is not reset; the caller gets the post-C1 hold, never a success."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    library = Library(root)
    try:
        facade = core(root, "L")
        keys = request_keys(root, "L")

        def failing(*args: object) -> None:
            raise OSError("header I/O")

        real_write = c._write_header
        monkeypatch.setattr(c, "_write_header", failing)
        with pytest.raises(MaintenanceError) as held:
            entry._close_admission(facade)
        assert busy(held) == ("MAINTENANCE_RESUME_REQUIRED", None, None)
        monkeypatch.setattr(c, "_write_header", real_write)  # not undo(): keep LOCALAPPDATA
        owners = {c._frozen.get(key) for key in keys}
        assert len(owners) == 1
        (owner,) = owners
        assert isinstance(owner, c._RetiringOwner) and owner.header_pending
        assert owner.accepted[c._key_of_file(root / "library.sqlite")]
        assert all(value is None for value in headers(keys).values())  # generation not reset
        with pytest.raises(StateConflict) as closed:  # no new effect
            JobStore(root / "library.sqlite")
        assert closed.value.args == BUSY
        c._release_c1(owner)
    finally:
        library.close()


# --- HC: the control header's effect on normal admission (addendum r6 R6-3) ---------------


def damage(control: Path, key: c._AnchorKey, how: str) -> Path:
    path = control / (key.name() + ".header")
    if how == "NOT_JSON":
        path.write_bytes(b"{")
    else:
        write_header(key, "OPEN", 1)
        value = json.loads(path.read_text("utf-8"))
        value["generation"] = 2  # integrity no longer matches
        path.write_text(json.dumps(value), "utf-8")
    return path


CAUSE = {
    "HC-01": ControlReason.HEADER_CORRUPT,
    "HC-02": ControlReason.HEADER_CORRUPT,
    "HC-04": ControlReason.NAMESPACE_UNAVAILABLE,
    "HC-05": ControlReason.HEADER_CORRUPT,
    "HC-08": ControlReason.HEADER_UNREADABLE,
    "HC-09": ControlReason.NAMESPACE_UNAVAILABLE,
}


@pytest.mark.parametrize(
    "row", ["HC-01", "HC-02", "HC-03", "HC-04", "HC-05", "HC-06", "HC-08", "HC-09"]
)
def test_control_header_effect(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """Addendum r6 R6-3 with the closed causes of addendum r7 R7-1/R7-9: the same exception
    instance carries control_reason through every constructor; CLOSED carries none."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    db = root / "library.sqlite"
    key = c._key_of_file(db)
    if row == "HC-05":
        library = Library(root)
        try:
            header = damage(control, key, "NOT_JSON")
            before = header.read_bytes()
            with pytest.raises(StateConflict) as refused:
                RecordingService(library, {"mic": FMT}, session_id="hc05")
            assert refused.value.args == CONTROL
            assert control_reason(refused.value) is CAUSE[row]
            assert header.read_bytes() == before
        finally:
            library.close()
        with closing(sqlite3.connect(db)) as read:  # no session row: no SQL effect before it
            assert read.execute(
                "SELECT count(*) FROM sessions WHERE session_id='hc05'"
            ).fetchone() == (0,)
        return
    before = g.snapshot(root)
    if row == "HC-06":
        Library(root).close()
        assert not (control / (key.name() + ".header")).exists()  # no header created
        assert (control / (key.name() + ".anchor")).exists()
        return
    if row in ("HC-01", "HC-02"):
        header = damage(control, key, "NOT_JSON" if row == "HC-01" else "INTEGRITY")
        expected = CONTROL
    elif row == "HC-03":
        write_header(key, "CLOSED", 1)
        header = control / (key.name() + ".header")
        expected = RESUME
    elif row == "HC-08":
        header = None
        (control / (key.name() + ".header")).mkdir()  # the header place cannot be read
        expected = CONTROL
    elif row == "HC-09":
        header = None
        occupied = tmp_path / "not-a-directory"
        occupied.write_bytes(b"x")
        monkeypatch.setenv("LOCALAPPDATA", str(occupied))
        expected = CONTROL
    else:
        monkeypatch.delenv("LOCALAPPDATA")
        header = None
        expected = CONTROL
    header_before = None if header is None else header.read_bytes()
    with pytest.raises(StateConflict) as refused:
        Library(root)
    assert refused.value.args == expected
    assert control_reason(refused.value) is CAUSE.get(row)
    assert g.snapshot(root) == before
    if header is not None:
        assert header.read_bytes() == header_before
    if row == "HC-08":
        assert (control / (key.name() + ".header")).is_dir()  # nothing repaired or replaced


# --- HC-07: the app start exit (addendum r7 R7-2) ------------------------------------------


class NoApplication:
    """run() needs only QApplication.instance(); no real application or modal dialog."""

    @staticmethod
    def instance() -> object:
        return object()


@pytest.mark.parametrize("row", ["HC-07", "HC-07R", "HC-07E"])
def test_app_start_control_exit(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """The Library refusal at app start shows one closed-cause dialog with no parent and ends
    with 1: no window, no user_window call, source and header bytes unchanged."""
    from recoryn.ui import main as ui_main

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    key = c._key_of_file(root / "library.sqlite")
    header: Path | None = None
    if row == "HC-07":
        header = damage(control, key, "NOT_JSON")
        words = ("손상", "수리")
    elif row == "HC-07R":
        write_header(key, "CLOSED", 1)
        header = control / (key.name() + ".header")
        words = ("끝나지 않은 유지보수", "재개")
    else:
        monkeypatch.delenv("LOCALAPPDATA")
        words = ("LOCALAPPDATA", "앱 데이터 위치를 확인")
    before = g.snapshot(root)
    header_before = None if header is None else header.read_bytes()
    shown: list[tuple[object, ...]] = []
    windows: list[object] = []
    monkeypatch.setattr(ui_main, "QApplication", NoApplication)
    monkeypatch.setattr(ui_main.QMessageBox, "critical", lambda *given: shown.append(given))
    monkeypatch.setattr(ui_main, "user_window", windows.append)
    assert ui_main.run(str(root)) == 1
    assert windows == []
    assert len(shown) == 1
    parent, title, text = shown[0]
    assert parent is None and title == "Recoryn"
    assert isinstance(text, str) and "녹음 원본은 바꾸지 않았습니다" in text
    assert all(word in text for word in words)
    assert g.snapshot(root) == before
    if header is not None:
        assert header.read_bytes() == header_before


# --- addendum r8: the current_data lease (LE) and the U2 rows --------------------------------


def lease_layout(root: Path) -> DatasetLayout:
    return layout_of(root, "L")


@pytest.mark.parametrize("row", ["LE-01", "LE-02", "LE-03", "LE-04"])
def test_current_data_lease(tmp_path: Path, control: Path, row: str) -> None:
    """Addendum r8 R8-7 (canonical :845-849, MAG-60): an actual use of every role of a CURRENT
    layout; legacy is MIGRATION_REQUIRED; a copy or a second close grants and changes nothing."""
    root = tmp_path / "root"
    g.make(root, "L", "LEGACY" if row == "LE-02" else "CURRENT2")
    db = root / "library.sqlite"
    key = frozenset({c._key_of_file(db)})
    before = g.snapshot(root)
    facade = entry.MaintenanceFacade()
    if row == "LE-02":
        with pytest.raises(MaintenanceError) as legacy:
            facade.current_data(lease_layout(root))
        assert busy(legacy) == ("MIGRATION_REQUIRED", None, None)
        assert not c._pending_births
        with pytest.raises(StateConflict) as unknown:  # no use was opened: no participant
            c._seal_completeness(key, domain="CORE")
        assert unknown.value.args == BUSY
        assert g.snapshot(root) == before
        return
    lease = facade.current_data(lease_layout(root))
    assert not hasattr(lease, "__dict__") and type(lease).__name__ == "CurrentDataLease"
    if row == "LE-04":
        owner = entry._close_admission(core(root, "L"))  # the lease use is the participant
        with pytest.raises(MaintenanceError) as closed:
            facade.current_data(lease_layout(root))
        assert busy(closed) == ("MAINTENANCE_BUSY", None, None)
        assert not c._pending_births
        assert owner.accepted[c._key_of_file(db)]  # only the first lease's use
        assert len(owner.accepted[c._key_of_file(db)]) == 1
        c._release_c1(owner)
        lease.close()
        return
    assert c._seal_completeness(key, domain="CORE").keys == key  # LE-01: a known participant
    assert g.snapshot(root) == before
    if row == "LE-03":
        copied = copy.copy(lease)
        with pytest.raises(ValidationError) as forged:
            copied.close()
        assert forged.value.args == ("MAINTENANCE_AUTHORITY_INVALID",)
        c._seal_completeness(key, domain="CORE")  # the copy closed nothing
        lease.close()
        with pytest.raises(StateConflict) as gone:  # the real close left the registry
            c._seal_completeness(key, domain="CORE")
        assert gone.value.args == BUSY
        epoch = dict(c._epochs)
        with pytest.raises(ValidationError) as again:
            lease.close()
        assert again.value.args == ("MAINTENANCE_AUTHORITY_INVALID",)
        assert dict(c._epochs) == epoch  # the second close changes nothing
        return
    lease.close()


def test_u2_epoch_constructor_gate(tmp_path: Path, control: Path) -> None:
    """U2-05 (addendum r8 R8-8): during C1 the last owner closes; a new store is refused at the
    constructor gate and no new coordinator appears (registry object identity unchanged)."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    db = root / "library.sqlite"
    library = Library(root)
    owner = entry._close_admission(core(root, "L"))
    library.close()  # the last owner closes inside the epoch
    registered = ldb._coordinators.get(db.resolve())
    assert ldb._observe(db).quiescent
    before = g.snapshot(root)
    for build in (lambda: Library(root), lambda: JobStore(db)):
        with pytest.raises(StateConflict) as refused:
            build()
        assert refused.value.args == BUSY
    assert ldb._observe(db).quiescent
    assert ldb._coordinators.get(db.resolve()) is registered  # new coordinator 0
    assert g.snapshot(root) == before
    c._release_c1(owner)
    Library(root).close()  # after the epoch the constructor is admitted again


def test_u2_identity_replacement(tmp_path: Path, control: Path) -> None:
    """U2-09 (addendum r8 R8-8): during C1, after the owner closed, a test actor replaces the
    DB file; a new birth is refused by the closed parent key, the new identity gets no header
    (partial publication 0), both files' bytes stay; after C1 the new file opens normally."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    db = root / "library.sqlite"
    library = Library(root)
    old_key = c._key_of_file(db)
    owner = entry._close_admission(core(root, "L"))
    library.close()
    shutil.copyfile(db, root / "replacement.sqlite")
    db.rename(root / "replaced.sqlite")
    (root / "replacement.sqlite").rename(db)
    new_key = c._key_of_file(db)
    assert new_key != old_key
    data = {name: (root / name).read_bytes() for name in ("library.sqlite", "replaced.sqlite")}
    for build in (lambda: Library(root), lambda: JobStore(db)):
        with pytest.raises(StateConflict) as refused:
            build()
        assert refused.value.args == BUSY
    new_view, old_view = c._peek_control(new_key), c._peek_control(old_key)
    assert (new_view.state, new_view.generation) == ("OPEN", 0)  # nothing published to it
    assert (old_view.state, old_view.generation) == ("CLOSED", 1)
    assert {name: (root / name).read_bytes() for name in data} == data
    c._release_c1(owner)
    released = c._peek_control(old_key)
    assert (released.state, released.generation) == ("OPEN", 2)
    Library(root).close()  # the replacement file opens normally after C1


# --- C2-S: the root protocol refusal of the maintenance entry (addendum r9) -----------------

C2S_ROWS = {
    "G09a-C2-S01": ("ATOMIC", "IDENTIFIABLE_ORPHAN"),
    "G09a-C2-S02": ("STAGE", "IDENTIFIABLE_ORPHAN"),
    "G09a-C2-S03": ("LEGACY_TMP", "IDENTIFIABLE_ORPHAN"),
    "G09a-C2-S04": ("ATOMIC", "TRUNCATED_ORPHAN"),
    "G09a-C2-S05": ("STAGE", "TRUNCATED_ORPHAN"),
    "G09a-C2-S06": ("LEGACY_TMP", "TRUNCATED_ORPHAN"),
    "G09a-C2-S07": ("ATOMIC", "JSON_ARRAY_WRONG_TYPE"),
    "G09a-C2-S08": ("STAGE", "JSON_ARRAY_WRONG_TYPE"),
    "G09a-C2-S09": ("LEGACY_TMP", "JSON_ARRAY_WRONG_TYPE"),
    "G09a-C2-S10": ("ACTOR", "CURRENT_EXACT_PENDING_ACK"),
    "G09a-C2-S11": ("ACTOR", "STAGE_NONCE_MISMATCH"),
    "G09a-C2-S12": ("ACTOR", "STAGE_OLD_ROOT_INSTANCE"),
}
C2S_NAMES = {
    "ATOMIC": ".deletion-atomic-{}.json",
    "STAGE": ".deletion-stage-{}.json",
    "LEGACY_TMP": ".tmp-{}",
}
# Hand literals (addendum r9 R9-2/R9-3).
INTENT = b'{"generation":1,"schema_version":1,"session_id":"c2s0001","state":"DELETE_REQUESTED"}\n'
HISTORY_UNAVAILABLE = {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"}
QUARANTINED = ("MAINTENANCE_RESUME_REQUIRED", None, "QUARANTINED")
ACK_PENDING = ("MAINTENANCE_BUSY", None, None)


def durable(root: Path) -> dict[str, tuple[int, str]]:
    return {name: fact for name, fact in g.snapshot(root).items() if not name.endswith("-shm")}


def protocol_files(root: Path) -> dict[str, bytes]:
    return {
        path.name: path.read_bytes()
        for path in root.iterdir()
        if path.name.startswith((".deletion-", ".tmp-"))
    }


@pytest.mark.parametrize("row", list(C2S_ROWS))
def test_root_protocol_refusal(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """C2-S (canonical :1136-1147, decisions a-2b r4, addendum r9): a provisional deletion
    protocol file in the library root refuses the maintenance entry before any seal; nothing
    is repaired, moved or deleted; Library.verify_deletion_history() stays BASE UNAVAILABLE."""
    import recoryn.storage.library as library_module

    protocol, state = C2S_ROWS[row]
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    library = Library(root)
    facade = core(root, "L")
    keys = request_keys(root, "L")
    token = object()
    registered: Path | None = None
    worker: threading.Thread | None = None
    pause: Pause | None = None
    try:
        assert library.verify_deletion_history(fresh=True) != HISTORY_UNAVAILABLE  # control
        c._release_c1(entry._close_admission(facade))  # cause control: no protocol file yet
        if protocol != "ACTOR":
            body = {
                "IDENTIFIABLE_ORPHAN": INTENT,
                "TRUNCATED_ORPHAN": INTENT[: len(INTENT) // 2],
                "JSON_ARRAY_WRONG_TYPE": b"[1, 2]",
            }[state]
            (root / C2S_NAMES[protocol].format("ab" * 16)).write_bytes(body)
            expected = QUARANTINED
        elif state == "CURRENT_EXACT_PENDING_ACK":
            # The real staging path, held right after the temporary file exists and before
            # its identity is recorded (the owner's ACK is pending).
            reached, go = threading.Event(), threading.Event()
            real_open = library_module.open_file

            def pausing(path: Path, *args: Any, **kwargs: Any) -> Any:
                handle = real_open(path, *args, **kwargs)
                if threading.current_thread().name == "c2s-actor" and not reached.is_set():
                    reached.set()
                    assert go.wait(30)
                return handle

            monkeypatch.setattr(library_module, "open_file", pausing)
            worker = threading.Thread(
                target=library._stage_intent, args=("c2s0010", 1), name="c2s-actor"
            )
            worker.start()
            assert reached.wait(30)
            expected = ACK_PENDING
            pause = Pause.__new__(Pause)  # only to release the actor in finally
            pause.go = go
        else:
            nonce = "cd" * 16
            name = ".deletion-stage-{}.json".format(
                "ef" * 16 if state == "STAGE_NONCE_MISMATCH" else nonce
            )
            instance = library._authority.instance if state == "STAGE_NONCE_MISMATCH" else object()
            registered = library.root / name
            with library._mutex:  # the exact tuple form of _stage_intent
                library._staged_files[registered] = (instance, nonce, token, None)
                library._staged_lifetimes.add(token)
            registered.write_bytes(INTENT)
            expected = QUARANTINED
        before, files = durable(root), protocol_files(root)
        assert files  # the protocol file is in the library root
        with pytest.raises(MaintenanceError) as refused:
            entry._close_admission(facade)
        disposition = refused.value.disposition
        assert (
            refused.value.code,
            refused.value.phase,
            None if disposition is None else disposition.value,
        ) == expected
        assert not c._frozen and not c._pending_births  # normal admission 0
        assert {(h.state, h.generation) for h in map(c._read_header, keys) if h} == {("OPEN", 2)}
        assert durable(root) == before and protocol_files(root) == files  # bytes and place
        assert library.verify_deletion_history(fresh=True) == HISTORY_UNAVAILABLE  # BASE
        assert protocol_files(root) == files  # no repair, move or delete by either
    finally:
        if pause is not None:
            pause.go.set()
        if worker is not None:
            worker.join(30)
        if registered is not None:
            with library._mutex:
                library._staged_files.pop(registered, None)
                library._staged_lifetimes.discard(token)
    if state == "CURRENT_EXACT_PENDING_ACK":
        assert not protocol_files(root)  # the actor finished its own staging
        c._release_c1(entry._close_admission(facade))  # the ACK came: the entry is admitted
    library.close()


# --- addendum r10: shared existing-target births (BT) and the b1 row audit -------------------


@pytest.mark.parametrize("row", ["BT-01", "BT-02", "BT-03"])
def test_shared_existing_target_birth(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """Addendum r10 R10-1 (MAG-74): two same-role births of one existing target both open with
    no wait; the second is not refused while the first is still inside its birth; both are
    participants at their BIRTH end. Only a nonexistent target keeps one pending slot (ID-04)."""
    root = tmp_path / "root"
    g.build_legacy(root, "L")
    db = root / "library.sqlite"
    library = Library(root)
    opened: list[Any] = []
    try:
        build: Callable[[], Any] = {
            "BT-01": lambda: ChunkWriter(root, block()),
            "BT-02": lambda: JobStore(db),
            "BT-03": lambda: ContentStore(library),
        }[row]
        key = c._key_of_directory(root) if row == "BT-01" else c._key_of_file(db)
        members, epoch = len(c._participants.get(key, ())), c._epochs.get(key, 0)
        pause = Pause(monkeypatch, "effect.before_first", "bt-first")
        worker, box = run_in("bt-first", build)
        assert pause.reached.wait(30)  # the first birth is pending inside its effect cut
        opened.append(build())  # the second opens at once (no MAINTENANCE_BUSY)
        pause.go.set()
        worker.join(30)
        assert "error" not in box, box.get("error")
        opened.append(box["value"])
        assert len(c._participants.get(key, ())) == members + 2
        assert c._epochs.get(key, 0) == epoch + 2
        assert not c._pending_births
    finally:
        for made in reversed(opened):
            if row == "BT-01":
                made.abort()
            else:
                made.close()
        library.close()


B1_ROWS: dict[str, list[str]] = {
    "test_constructor_birth_linearization": [
        f"G09a-X-CT-0{n}{order}" for n in range(1, 9) for order in "AB"
    ],
    "test_peer_birth_anchor_linearization": ["G09a-X-FX-PC-01A", "G09a-X-FX-PC-01B"],
    "test_freeze_preparation_abort": ["G09a-X-FX-AB-01", "G09a-X-FX-AB-02"],
    "test_committed_freeze_header_pending": ["G09a-X-FX-HP-01"],
    "test_root_protocol_refusal": [f"G09a-C2-S{n:02d}" for n in range(1, 13)],
    "test_registration_completion_binding": [
        "G09a-GS05-REG-01",
        "G09a-GS05-REG-02",
        "G09a-GS05-REG-03",
        "G09a-GS05-REG-04",
        "G09a-GS05-REG-05",
        "G09a-GS05-REG-07",
    ],
    "test_constructor_physical_binding": ["G09a-X-ID-01", "G09a-X-ID-04", "G09a-X-ID-05"],
    "test_busy_budget_case": [f"G09-B-{n:03d}" for n in range(1, 7)]
    + [f"G09-B-{n:03d}" for n in range(37, 46)]
    + [f"G09-B-{n:03d}" for n in range(91, 100)]
    + [f"G09-B-{n:03d}" for n in range(145, 154)],
}


def test_a2b1_rows_match_the_seal() -> None:
    """Addendum r10 S3-4: every one of the 75 b1 rows is collected under its canonical node
    (CT, FX, C2-S here; REG in unit; ID and B in migration_backup)."""
    import re
    import subprocess
    import sys

    tree = Path(__file__).resolve().parents[2]
    modules = [
        "tests/unit/test_maintenance.py",
        "tests/integration/test_maintenance_crash.py",
        "tests/integration/test_migration_backup.py",
    ]
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            *modules,
        ],
        cwd=tree,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    found: dict[str, list[str]] = {}
    for line in proc.stdout.splitlines():
        match = re.fullmatch(r".*::(test_\w+)\[(.+)\]", line.strip())
        if match:
            found.setdefault(match.group(1), []).append(match.group(2))
    total = 0
    for function, rows in B1_ROWS.items():
        assert len(rows) == len(set(rows)), function
        if function == "test_constructor_physical_binding":  # shared with a-2a ID-02/03
            assert set(rows) <= set(found[function]), function
        else:
            assert sorted(found[function]) == sorted(rows), function
        total += len(rows)
    assert total == 75


# --- a-2b1 r3 addendum r17: U2-12 with a contended holder (I-10b, MA-08) -----------------------


class _FixedBudget:
    """The shared remaining budget without real waiting (the coordination clock and wait)."""

    def __init__(self) -> None:
        self.now = 7000.0

    def clock(self) -> float:
        return self.now

    def wait(self, seconds: float) -> None:
        self.now += seconds


def _open_layout(root: Path, layout: str) -> list[Any]:
    """The participants that keep every requested DB key known (Library first)."""
    files = g.db_files(root, layout)
    opened: list[Any] = [Library(root)] if "library" in files else []
    if "security" in files:
        opened += [ConsentStore(files["security"]), CostLedger(files["security"])]
    return opened


@pytest.mark.parametrize("row", ["U2-12L", "U2-12C"])
def test_u2_root_hold_is_ram_only(
    tmp_path: Path, control: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """U2-12 (I-10b, MA-08; addendum r17 R17-1): while the C1 trigger's thread holds the
    Library root it opens no SQLite connection, reads or writes no control header, builds no
    security coordinator (a path check) and does not wait. L: a peer holds the root (the
    baseline). C: another holder keeps the security lock of library.sqlite, so the trigger
    must give the root back between attempts; the first attempt ends MAINTENANCE_BUSY at the
    shared budget, a free attempt succeeds."""
    from recoryn.security import _core as security_core

    layout = row[-1]
    root = tmp_path / "root"
    g.build_legacy(root, layout)
    stores = _open_layout(root, layout)
    mutex = stores[0]._mutex
    under_root: list[str] = []

    def owned() -> bool:
        return bool(mutex._is_owned())

    def watched(name: str, real: Any) -> Any:
        def traced(*args: Any, **kwargs: Any) -> Any:
            if owned():
                under_root.append(name)
            return real(*args, **kwargs)

        return traced

    monkeypatch.setattr(sqlite3, "connect", watched("sql", sqlite3.connect))
    monkeypatch.setattr(c, "_write_header", watched("header-write", c._write_header))
    monkeypatch.setattr(c, "_read_header", watched("header-read", c._read_header))
    monkeypatch.setattr(
        security_core.Coordinator,
        "__init__",
        watched("security-path", security_core.Coordinator.__init__),
    )
    held, go = threading.Event(), threading.Event()

    def holder() -> None:
        if layout == "L":
            lock: Any = mutex  # a peer root holder
        else:
            lock = security_core.Coordinator(g.db_files(root, layout)["security"]).lock
        lock.acquire()
        held.set()
        assert go.wait(30)
        lock.release()

    peer: threading.Thread | None = None
    owner: c._RetiringOwner | None = None
    try:
        peer, _ = run_in("u2-12-holder", holder)
        assert held.wait(30)
        budget = _FixedBudget()
        real_clock, real_wait = c._backend_clock, c._backend_wait

        def budget_wait(seconds: float) -> None:
            if owned():
                under_root.append("wait")
            budget.wait(seconds)

        monkeypatch.setattr(c, "_backend_clock", budget.clock)
        monkeypatch.setattr(c, "_backend_wait", budget_wait)
        try:
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(core(root, layout))
        finally:
            monkeypatch.setattr(c, "_backend_clock", real_clock)  # not undo(): LOCALAPPDATA
            monkeypatch.setattr(c, "_backend_wait", real_wait)
        assert busy(refused) == ("MAINTENANCE_BUSY", None, None)
        assert budget.now >= 7010.0  # the whole shared budget, then BUSY
        assert under_root == []  # no I/O and no wait while the root is held
        assert not c._frozen and not owned()
        go.set()
        peer.join(30)
        owner = entry._close_admission(core(root, layout))  # the free attempt
        assert under_root == []
        assert not owned()  # released with the registry cut
        keys = request_keys(root, layout)
        assert set(headers(keys).values()) == {("CLOSED", 1)}
        c._release_c1(owner)
        owner = None
    finally:
        go.set()
        if peer is not None:
            peer.join(30)
        if owner is not None:
            c._release_c1(owner)
        for store in reversed(stores):
            store.close()
