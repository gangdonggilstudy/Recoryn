"""GF-14 (docs/testing/gf14-sync-root-cases.md): the active store root is never a network or sync
folder. Detector rows run the real active_store_root on a fake probe of hand literals; the side
effect, CLI and GUI rows use real temporary folders. Every expectation is a hand literal of the
sealed case space; no product helper computes an expected value."""

from __future__ import annotations

import hashlib
import itertools
import json
import logging
import ntpath
import os
import socket
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from recoryn.domain import ValidationError
from recoryn.storage import Library, _safe
from recoryn.storage._safe import StorageRootRejected, SyncProbe

pytestmark = pytest.mark.unit
windows = pytest.mark.skipif(sys.platform != "win32", reason="Windows root classification")

SYNC = "STORAGE_ROOT_SYNC_FOLDER"
NETWORK = "STORAGE_ROOT_NETWORK"
UNAVAILABLE = "STORAGE_ROOT_DRIVE_UNAVAILABLE"
LINK = "STORAGE_ROOT_LINK"
CLOUD = "CLOUD_FILES_SYNC_ROOT"
PLACEHOLDER = "CLOUD_PLACEHOLDER_ATTRIBUTE"
ONEDRIVE = "ONEDRIVE_FOLDER"
DROPBOX = "DROPBOX_FOLDER"

LOCAL = r"C:\Users\a\AppData\Local"
ROAMING = r"C:\Users\a\AppData\Roaming"
PROGRAMS = r"C:\Program Files"
OD = r"C:\Users\a\OneDrive"
ODB = r"C:\Users\a\OneDrive - Contoso"
DBX = r"C:\Users\a\Dropbox (Team)"
EXE_L = r"C:\Users\a\AppData\Local\Microsoft\OneDrive\OneDrive.exe"
EXE_P = r"C:\Program Files\Microsoft OneDrive\OneDrive.exe"
INFO_L = r"C:\Users\a\AppData\Local\Dropbox\info.json"
INFO_R = r"C:\Users\a\AppData\Roaming\Dropbox\info.json"
BASE_EXISTING = ("C:\\", r"C:\Users", r"C:\Users\a")
SHORT_OD = r"C:\Users\a\ONEDRI~1"
SHORT_DBX = r"C:\Users\a\DROPBO~1"
SUBST = "S:\\"

# §1.3 product texts, copied by hand from the sealed case space.
TEXT_SYNC = (
    "이 라이브러리 위치는 동기화 폴더(OneDrive·Dropbox 등) 안이라 열지 않았습니다. "
    "이미 있는 녹음 파일은 그대로입니다. 옮기려면 먼저 동기화 앱에서 이 폴더의 파일이 모두 "
    "이 PC에 내려받아져 있는지(온라인 전용 파일이 없는지) 확인하고, Recoryn을 닫은 뒤 "
    "동기화되지 않는 로컬 폴더로 옮기세요. 지금은 앱 안에서 위치를 바꿀 수 없습니다. "
    "다른 위치로 열려면 명령줄에서 recoryn --root <폴더> gui 명령을 쓰세요. "
    "이 폴더를 동기화하지 않는데(로그아웃·연결 해제 뒤 남은 설정) 이 안내가 나오면, "
    "같은 명령으로 다른 위치를 쓰세요."
)
TEXT_NETWORK = (
    "네트워크 위치에는 녹음 라이브러리를 둘 수 없습니다. 이 PC의 로컬 디스크 폴더를 "
    "명령줄 recoryn --root <폴더> gui 명령으로 지정하세요."
)
TEXT_DRIVE = (
    "라이브러리 위치의 드라이브를 찾을 수 없습니다(없는 드라이브 문자이거나 빠진 저장 장치일 "
    "수 있습니다). 드라이브를 다시 연결하거나, 명령줄 recoryn --root <폴더> gui 명령으로 "
    "다른 위치를 지정하세요."
)
TEXT_LINK = (
    "링크나 특수 폴더 아래에는 녹음 라이브러리를 둘 수 없습니다. 일반 로컬 폴더를 "
    "명령줄 recoryn --root <폴더> gui 명령으로 지정하세요."
)
FAILED = "Operation failed; media preserved"


def key(path: str) -> str:
    return ntpath.normcase(ntpath.normpath(path))


class FakeProbe:
    """The §2 literal probe. `real=True` reads existence, attributes and final paths of real
    folders (side-effect rows); everything else comes from the row's tables."""

    def __init__(
        self,
        *,
        env: dict[str, str] | None = None,
        registry: tuple[str, ...] = (),
        files: dict[str, bytes] | None = None,
        existing: tuple[str, ...] = (),
        sync_default: str = "NOT_UNDER",
        attrs: dict[str, int] | None = None,
        final: dict[str, str] | None = None,
        real: bool = False,
    ) -> None:
        self.env_table = {"LOCALAPPDATA": LOCAL, "APPDATA": ROAMING, "ProgramFiles": PROGRAMS}
        self.env_table.update(env or {})
        self.registry = list(registry)
        self.files = {key(path): data for path, data in (files or {}).items()}
        self.existing = {key(path) for path in BASE_EXISTING + existing}
        self.sync_default = sync_default
        self.attrs = {key(path): value for path, value in (attrs or {}).items()}
        self.final = {key(path): value for path, value in (final or {}).items()}
        self.real = real
        self.calls: list[tuple[str, str]] = []

    def _exists(self, path: str) -> bool:
        self.calls.append(("exists", path))
        return os.path.exists(path) if self.real else key(path) in self.existing

    def _attributes(self, path: str) -> int | None:
        self.calls.append(("attributes", path))
        if key(path) in self.attrs:
            return self.attrs[key(path)]
        if self.real:
            try:
                return int(getattr(os.lstat(path), "st_file_attributes", 0))
            except OSError:
                return None
        return 0x10 if key(path) in self.existing else None

    def _final(self, path: str) -> str | None:
        self.calls.append(("final_path", path))
        if key(path) in self.final:
            return self.final[key(path)]
        present = os.path.exists(path) if self.real else key(path) in self.existing
        return path if present else None

    def _sync(self, path: str) -> str:
        self.calls.append(("sync_root", path))
        return self.sync_default

    def _read(self, path: str, limit: int) -> bytes | None:
        self.calls.append(("read_file", path))
        return self.files.get(key(path))

    def _env(self, name: str) -> str | None:
        self.calls.append(("env", name))
        return self.env_table.get(name)

    def _registry(self) -> list[str]:
        self.calls.append(("registry_folders", ""))
        return list(self.registry)

    def probe(self) -> SyncProbe:
        return SyncProbe(
            env=self._env,
            registry_folders=self._registry,
            read_file=self._read,
            exists=self._exists,
            sync_root=self._sync,
            attributes=self._attributes,
            final_path=self._final,
        )


def judge(patch: pytest.MonkeyPatch, root: str, fake: FakeProbe) -> tuple[str, str | None]:
    """The real active_store_root on a literal root: drive type 3, check_path passes."""
    patch.setattr(_safe, "_drive_type", lambda anchor: 3)
    patch.setattr(_safe, "check_path", lambda path: None)
    try:
        _safe.active_store_root(Path(root), probe=fake.probe())
    except StorageRootRejected as error:
        return error.reason, error.evidence
    return "OPEN", None


def dropbox_info(kind: str, folder: str) -> bytes:
    return json.dumps({kind: {"path": folder}}).encode("utf-8")


# --- §3.2 / §3.3: detector rows -------------------------------------------------------------

DETECTOR_ROWS: dict[str, tuple[str, Callable[[], FakeProbe], tuple[str, str | None]]] = {
    "SY-01": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), sync_default="UNDER"),
        (SYNC, CLOUD),
    ),
    "SY-02": (
        OD + r"\new\lib",
        lambda: FakeProbe(existing=(OD,), sync_default="UNDER"),
        (SYNC, CLOUD),
    ),
    "SY-03": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD: 0x400010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-04-OFFLINE": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD: 0x1010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-04-RECALL_ON_OPEN": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD: 0x40010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-04-PINNED": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD: 0x80010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-04-UNPINNED": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD: 0x100010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-05": (
        OD + r"\lib",
        lambda: FakeProbe(existing=(OD, OD + r"\lib"), attrs={OD + r"\lib": 0x80010}),
        (SYNC, PLACEHOLDER),
    ),
    "SY-06": (OD, lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD, EXE_L)), (SYNC, ONEDRIVE)),
    "SY-07": (
        ODB + r"\x\lib",
        lambda: FakeProbe(env={"OneDriveCommercial": ODB}, existing=(ODB, EXE_P)),
        (SYNC, ONEDRIVE),
    ),
    "SY-08": (
        ODB + r"\lib",
        lambda: FakeProbe(registry=(ODB,), existing=(ODB, EXE_L)),
        (SYNC, ONEDRIVE),
    ),
    "SY-09": (
        DBX + r"\lib",
        lambda: FakeProbe(
            files={INFO_L: dropbox_info("business", DBX)}, existing=(DBX, DBX + r"\.dropbox")
        ),
        (SYNC, DROPBOX),
    ),
    "SY-10": (
        r"C:\USERS\A\OneDrive\lib",
        lambda: FakeProbe(env={"OneDrive": r"C:\Users\a\onedrive"}, existing=(OD, EXE_L)),
        (SYNC, ONEDRIVE),
    ),
    "SY-11": (
        r"X:\lib",
        lambda: FakeProbe(
            env={"OneDrive": OD}, existing=(OD, EXE_L, r"X:\lib"), final={r"X:\lib": OD + r"\lib"}
        ),
        (SYNC, ONEDRIVE),
    ),
    "SY-12": (
        r"C:\Users\a\ONEDRI~1\lib",
        lambda: FakeProbe(
            env={"OneDrive": OD},
            existing=(OD, EXE_L, r"C:\Users\a\ONEDRI~1\lib"),
            final={r"C:\Users\a\ONEDRI~1\lib": OD + r"\lib"},
        ),
        (SYNC, ONEDRIVE),
    ),
    "SY-13": (
        OD + r"\lib",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD, EXE_L)),
        (SYNC, ONEDRIVE),
    ),
    "SN-01": (
        r"C:\Users\a\OneDriveBackup\lib",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD, EXE_L)),
        ("OPEN", None),
    ),
    "SN-02": (
        r"C:\Users\a",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD, EXE_L)),
        ("OPEN", None),
    ),
    "SN-03": (
        r"D:\OneDrive\lib",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD, EXE_L)),
        ("OPEN", None),
    ),
    "SN-04": (r"C:\Users\a\lib", lambda: FakeProbe(), ("OPEN", None)),
    "SN-05": (r"C:\Users\a\lib", lambda: FakeProbe(sync_default="UNAVAILABLE"), ("OPEN", None)),
    "SN-06": (r"C:\Users\a\lib", lambda: FakeProbe(sync_default="ERROR"), ("OPEN", None)),
    "SN-07": (
        DBX + r"\lib",
        lambda: FakeProbe(files={INFO_L: b"{not json"}, existing=(DBX, DBX + r"\.dropbox")),
        ("OPEN", None),
    ),
    "SN-08": (
        DBX + r"\lib",
        lambda: FakeProbe(
            files={
                INFO_L: dropbox_info("business", DBX)
                + b" " * (65_537 - len(dropbox_info("business", DBX)))
            },
            existing=(DBX, DBX + r"\.dropbox"),
        ),
        ("OPEN", None),
    ),
    "SN-09": (
        r"C:\Users\a\Acct32\lib",
        lambda: FakeProbe(
            registry=tuple(rf"C:\Users\a\Acct{i}" for i in range(33)),
            existing=tuple(rf"C:\Users\a\Acct{i}" for i in range(33)) + (EXE_L,),
        ),
        ("OPEN", None),
    ),
    "SN-10": (
        r"C:\Users\a\lib",
        lambda: FakeProbe(env={"OneDrive": ""}, existing=(EXE_L,)),
        ("OPEN", None),
    ),
    "SN-11": (
        OD + r"\lib",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(OD,)),
        ("OPEN", None),
    ),
    "SN-12": (
        DBX + r"\lib",
        lambda: FakeProbe(files={INFO_L: dropbox_info("business", DBX)}, existing=(DBX,)),
        ("OPEN", None),
    ),
    "SN-13": (
        OD + r"\lib",
        lambda: FakeProbe(env={"OneDrive": OD}, existing=(EXE_L,)),
        ("OPEN", None),
    ),
    # r2 §8.3 (decisions r1 S3-3): the settings folder is resolved when the plain
    # comparison fails (8.3 names, SUBST drives).
    "SY-14": (
        OD + r"\lib",
        lambda: FakeProbe(
            env={"OneDrive": SHORT_OD},
            existing=(SHORT_OD, OD, EXE_L),
            final={SHORT_OD: OD},
        ),
        (SYNC, ONEDRIVE),
    ),
    "SY-15": (
        OD + r"\lib",
        lambda: FakeProbe(registry=(SUBST,), existing=(SUBST, OD, EXE_L), final={SUBST: OD}),
        (SYNC, ONEDRIVE),
    ),
    "SY-16": (
        DBX + r"\lib",
        lambda: FakeProbe(
            files={INFO_L: dropbox_info("business", SHORT_DBX)},
            existing=(SHORT_DBX, SHORT_DBX + r"\.dropbox", DBX),
            final={SHORT_DBX: DBX},
        ),
        (SYNC, DROPBOX),
    ),
}


@windows
@pytest.mark.parametrize("row", list(DETECTOR_ROWS), ids=list(DETECTOR_ROWS))
def test_detector_row(monkeypatch: pytest.MonkeyPatch, row: str) -> None:
    root, make, expected = DETECTOR_ROWS[row]
    assert judge(monkeypatch, root, make()) == expected


# --- Addendum rows (docs/testing/gf14-sync-root-cases.md §7) -----------------------------------


@windows
def test_sn10a_an_empty_onedrive_value_is_never_asked_about(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """AD-2: the empty value is dropped before the probe sees it (SN-10 alone cannot tell,
    since exists("") is False both here and on Windows)."""
    fake = FakeProbe(env={"OneDrive": "", "OneDriveCommercial": ""}, existing=(EXE_L,))
    assert judge(monkeypatch, r"C:\Users\a\lib", fake) == ("OPEN", None)
    asked = [path for name, path in fake.calls if name in ("exists", "final_path")]
    assert "" not in asked


@windows
def test_sn14_settings_paths_are_asked_about_only_after_the_comparison(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """r2 §8.3 SN-14 (S3-4 a): unrelated settings folders, clients and markers: exists 0."""
    other, sync, elsewhere = r"C:\Users\a\Other", r"E:\Sync", r"C:\Users\a\Elsewhere"
    fake = FakeProbe(
        env={"OneDrive": other},
        registry=(sync,),
        files={INFO_L: dropbox_info("personal", elsewhere)},
        existing=(other, sync, elsewhere, elsewhere + r"\.dropbox", EXE_L),
    )
    assert judge(monkeypatch, r"C:\Users\a\lib", fake) == ("OPEN", None)
    asked = {key(path) for name, path in fake.calls if name == "exists"}
    never = {other, sync, EXE_L, EXE_P, elsewhere, elsewhere + r"\.dropbox"}
    assert asked.isdisjoint({key(path) for path in never})


@windows
def test_sn15_network_settings_paths_are_never_queried(monkeypatch: pytest.MonkeyPatch) -> None:
    """r2 §8.3 SN-15 (S3-4 b): UNC and drive type 4 settings paths: no query of any kind."""
    fake = FakeProbe(
        env={"OneDrive": r"\\server\od", "APPDATA": r"\\server\profiles\a\Roaming"},
        registry=(r"N:\OneDrive",),
        files={INFO_L: dropbox_info("personal", r"M:\Dropbox")},
    )
    monkeypatch.setattr(
        _safe, "_drive_type", lambda anchor: 4 if anchor.upper() in ("N:\\", "M:\\") else 3
    )
    monkeypatch.setattr(_safe, "check_path", lambda path: None)
    _safe.active_store_root(Path(r"C:\Users\a\lib"), probe=fake.probe())
    queried = [path for name, path in fake.calls if name not in ("env", "registry_folders")]
    assert queried
    assert not [p for p in queried if p.upper().startswith(("\\\\SERVER", "N:", "M:"))]


@windows
def test_sn16_a_linked_settings_folder_is_not_resolved(monkeypatch: pytest.MonkeyPatch) -> None:
    """r2 §8.3 SN-16 (8.1 extension): a reparse settings folder is never resolved."""
    link = r"C:\Users\a\odlink"
    fake = FakeProbe(
        env={"OneDrive": link},
        existing=(link, EXE_L),
        attrs={link: 0x410},
        final={link: r"\\server\od"},
    )
    assert judge(monkeypatch, r"C:\Users\a\lib", fake) == ("OPEN", None)
    assert key(link) not in {key(path) for name, path in fake.calls if name == "final_path"}


@windows
def test_sr08_a_link_root_is_refused_without_following_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """r2 §8.3 SR-08 (S3-4 c): top-down attributes up to the link only, nothing else."""
    link = r"C:\Users\a\link"
    fake = FakeProbe(
        env={"OneDrive": link},
        existing=(link, EXE_L),
        attrs={link: 0x410},
        sync_default="UNDER",
    )
    assert judge(monkeypatch, link + r"\lib", fake) == (LINK, None)
    assert [path for name, path in fake.calls if name == "attributes"] == [
        "C:\\",
        r"C:\Users",
        r"C:\Users\a",
        link,
    ]
    assert [name for name, path in fake.calls if name != "attributes"] == []


@windows
@pytest.mark.parametrize(
    "data",
    [
        b'{"business": {"path": "C:\\\\Users\\\\a\\\\Dropbox (Team)"}, "x": NaN}',
        b"[" * 65_536,
    ],
    ids=["SN-07a-nan", "SN-07b-deep"],
)
def test_sn07ab_non_standard_or_deep_info_json_is_no_evidence(
    monkeypatch: pytest.MonkeyPatch, data: bytes
) -> None:
    """AD-3: NaN/Infinity constants and nesting past the recursion limit are no evidence,
    never an exception out of the Library constructor."""
    fake = FakeProbe(files={INFO_L: data}, existing=(DBX, DBX + r"\.dropbox"))
    assert judge(monkeypatch, DBX + r"\lib", fake) == ("OPEN", None)


# --- §4: pairwise hand table (copied from build/gf-14/impl/work/pairwise.json) ----------------

DOMAINS: dict[str, tuple[str, ...]] = {
    "DT": ("LOCAL", "UNAVAILABLE", "REMOTE"),
    "K1": ("NOT_UNDER", "UNDER", "ERROR", "UNAVAILABLE"),
    "K2": ("NONE", "ANCESTOR", "SELF"),
    "K3": ("NONE", "ENV_CLIENT", "REGISTRY_CLIENT", "ENV_NO_CLIENT"),
    "K4": ("NONE", "PERSONAL_MARKER", "BUSINESS_MARKER", "PERSONAL_NO_MARKER"),
    "REL": ("EQUAL", "UNDER", "PARENT", "PREFIX_SIBLING", "OTHER_DRIVE"),
    "RP": ("NO", "YES"),
}
F = r"C:\Users\a\Sync"
ROOTS = {
    "EQUAL": F,
    "UNDER": F + r"\lib\x",
    "PARENT": r"C:\Users\a",
    "PREFIX_SIBLING": r"C:\Users\a\SyncBackup\lib",
    "OTHER_DRIVE": r"D:\Sync\lib",
}
PAIRWISE: tuple[tuple[str, ...], ...] = (  # r2 spec (decisions r1 S3-4 c)
    ("GF14-PW-01", "LOCAL", "NOT_UNDER", "NONE", "NONE", "NONE", "EQUAL", "NO", "OPEN", "—"),
    (
        "GF14-PW-02",
        "LOCAL",
        "UNDER",
        "ANCESTOR",
        "ENV_CLIENT",
        "PERSONAL_MARKER",
        "UNDER",
        "YES",
        "STORAGE_ROOT_LINK",
        "—",
    ),
    (
        "GF14-PW-03",
        "UNAVAILABLE",
        "NOT_UNDER",
        "SELF",
        "REGISTRY_CLIENT",
        "BUSINESS_MARKER",
        "PARENT",
        "YES",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-04",
        "UNAVAILABLE",
        "ERROR",
        "ANCESTOR",
        "ENV_NO_CLIENT",
        "PERSONAL_NO_MARKER",
        "PREFIX_SIBLING",
        "NO",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-05",
        "REMOTE",
        "UNAVAILABLE",
        "NONE",
        "NONE",
        "PERSONAL_NO_MARKER",
        "OTHER_DRIVE",
        "YES",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-06",
        "REMOTE",
        "UNDER",
        "SELF",
        "ENV_CLIENT",
        "NONE",
        "PARENT",
        "NO",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-07",
        "LOCAL",
        "ERROR",
        "SELF",
        "REGISTRY_CLIENT",
        "PERSONAL_MARKER",
        "OTHER_DRIVE",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "CLOUD_PLACEHOLDER_ATTRIBUTE",
    ),
    (
        "GF14-PW-08",
        "LOCAL",
        "UNAVAILABLE",
        "NONE",
        "ENV_NO_CLIENT",
        "BUSINESS_MARKER",
        "UNDER",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "DROPBOX_FOLDER",
    ),
    (
        "GF14-PW-09",
        "UNAVAILABLE",
        "UNAVAILABLE",
        "ANCESTOR",
        "REGISTRY_CLIENT",
        "NONE",
        "EQUAL",
        "YES",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-10",
        "UNAVAILABLE",
        "UNDER",
        "NONE",
        "NONE",
        "PERSONAL_MARKER",
        "PREFIX_SIBLING",
        "YES",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-11",
        "REMOTE",
        "NOT_UNDER",
        "ANCESTOR",
        "ENV_NO_CLIENT",
        "PERSONAL_MARKER",
        "EQUAL",
        "YES",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-12",
        "REMOTE",
        "ERROR",
        "NONE",
        "ENV_CLIENT",
        "BUSINESS_MARKER",
        "EQUAL",
        "YES",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-13",
        "LOCAL",
        "NOT_UNDER",
        "SELF",
        "ENV_CLIENT",
        "PERSONAL_NO_MARKER",
        "PREFIX_SIBLING",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "CLOUD_PLACEHOLDER_ATTRIBUTE",
    ),
    (
        "GF14-PW-14",
        "LOCAL",
        "ERROR",
        "ANCESTOR",
        "NONE",
        "BUSINESS_MARKER",
        "PARENT",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "CLOUD_PLACEHOLDER_ATTRIBUTE",
    ),
    (
        "GF14-PW-15",
        "REMOTE",
        "UNDER",
        "NONE",
        "REGISTRY_CLIENT",
        "PERSONAL_NO_MARKER",
        "UNDER",
        "NO",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-16",
        "UNAVAILABLE",
        "UNDER",
        "ANCESTOR",
        "ENV_CLIENT",
        "BUSINESS_MARKER",
        "OTHER_DRIVE",
        "NO",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-17",
        "UNAVAILABLE",
        "ERROR",
        "SELF",
        "NONE",
        "NONE",
        "UNDER",
        "NO",
        "STORAGE_ROOT_DRIVE_UNAVAILABLE",
        "—",
    ),
    (
        "GF14-PW-18",
        "LOCAL",
        "UNAVAILABLE",
        "SELF",
        "ENV_NO_CLIENT",
        "PERSONAL_MARKER",
        "PARENT",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "CLOUD_PLACEHOLDER_ATTRIBUTE",
    ),
    (
        "GF14-PW-19",
        "LOCAL",
        "NOT_UNDER",
        "NONE",
        "ENV_NO_CLIENT",
        "NONE",
        "OTHER_DRIVE",
        "NO",
        "OPEN",
        "—",
    ),
    (
        "GF14-PW-20",
        "LOCAL",
        "UNDER",
        "SELF",
        "ENV_NO_CLIENT",
        "PERSONAL_NO_MARKER",
        "EQUAL",
        "NO",
        "STORAGE_ROOT_SYNC_FOLDER",
        "CLOUD_FILES_SYNC_ROOT",
    ),
    (
        "GF14-PW-21",
        "REMOTE",
        "UNAVAILABLE",
        "NONE",
        "ENV_CLIENT",
        "NONE",
        "PREFIX_SIBLING",
        "NO",
        "STORAGE_ROOT_NETWORK",
        "—",
    ),
    (
        "GF14-PW-22",
        "LOCAL",
        "NOT_UNDER",
        "NONE",
        "NONE",
        "PERSONAL_NO_MARKER",
        "PARENT",
        "NO",
        "OPEN",
        "—",
    ),
    (
        "GF14-PW-23",
        "LOCAL",
        "NOT_UNDER",
        "NONE",
        "REGISTRY_CLIENT",
        "BUSINESS_MARKER",
        "PREFIX_SIBLING",
        "NO",
        "OPEN",
        "—",
    ),
    ("GF14-PW-24", "LOCAL", "NOT_UNDER", "NONE", "NONE", "NONE", "UNDER", "NO", "OPEN", "—"),
)


def ancestors(path: str) -> list[str]:
    """The path and every parent up to its drive root."""
    out = [path]
    while ntpath.dirname(out[-1]) != out[-1]:
        out.append(ntpath.dirname(out[-1]))
    return out


def pairwise_probe(row: dict[str, str]) -> FakeProbe:
    root = ROOTS[row["REL"]]
    existing: list[str] = [F]
    attrs: dict[str, int] = {}
    env: dict[str, str] = {}
    registry: tuple[str, ...] = ()
    files: dict[str, bytes] = {}
    if row["K2"] == "ANCESTOR":
        attrs[r"C:\Users\a"] = 0x400010
    if row["K2"] == "SELF":
        existing.append(root)
        attrs[root] = 0x80010
    if row["K3"] in ("ENV_CLIENT", "ENV_NO_CLIENT"):
        env["OneDrive"] = F
    if row["K3"] == "REGISTRY_CLIENT":
        registry = (F,)
    if row["K3"] in ("ENV_CLIENT", "REGISTRY_CLIENT"):
        existing.append(EXE_L)
    if row["RP"] == "YES":
        # r2: a reparse point on the existing root (and its parents exist), as check_path sees.
        existing.extend(ancestors(root))
        attrs[root] = attrs.get(root, 0x10) | 0x400
    if row["K4"] != "NONE":
        kind = "business" if row["K4"] == "BUSINESS_MARKER" else "personal"
        files[INFO_L] = dropbox_info(kind, F)
        if row["K4"] != "PERSONAL_NO_MARKER":
            existing.append(F + r"\.dropbox")
    return FakeProbe(
        env=env,
        registry=registry,
        files=files,
        existing=tuple(existing),
        sync_default=row["K1"],
        attrs=attrs,
    )


@windows
@pytest.mark.parametrize("values", PAIRWISE, ids=[values[0] for values in PAIRWISE])
def test_pairwise_row(monkeypatch: pytest.MonkeyPatch, values: tuple[str, ...]) -> None:
    ident, *factors, reason, kind = values
    row = dict(zip(DOMAINS, factors, strict=True))
    fake = pairwise_probe(row)
    drive = {"LOCAL": 3, "UNAVAILABLE": 1, "REMOTE": 4}[row["DT"]]
    monkeypatch.setattr(_safe, "_drive_type", lambda anchor: drive)

    def check(path: Path) -> None:
        if row["RP"] == "YES":
            raise ValidationError("Links and reparse points are not supported")

    monkeypatch.setattr(_safe, "check_path", check)
    try:
        _safe.active_store_root(Path(ROOTS[row["REL"]]), probe=fake.probe())
        outcome: tuple[str, str | None] = ("OPEN", None)
    except StorageRootRejected as error:
        outcome = (error.reason, error.evidence)
    assert outcome == (reason, None if kind == "—" else kind)


def test_pairwise_table_covers_every_pair() -> None:
    """Audit: every value pair of the seven factors appears, ids are unique."""
    names = list(DOMAINS)
    needed = {
        (a, x, b, y)
        for i, a in enumerate(names)
        for b in names[i + 1 :]
        for x in DOMAINS[a]
        for y in DOMAINS[b]
    }
    seen = set()
    for values in PAIRWISE:
        row = dict(zip(names, values[1:8], strict=True))
        assert all(row[name] in DOMAINS[name] for name in names)
        for a, b in itertools.combinations(names, 2):
            seen.add((a, row[a], b, row[b]))
    assert needed <= seen
    assert len({values[0] for values in PAIRWISE}) == len(PAIRWISE) == 24


# --- §3.1: existing refusals and the reason split ---------------------------------------------


class Recorder:
    def __init__(self, result: Any = None) -> None:
        self.calls: list[Any] = []
        self.result = result

    def __call__(self, *args: Any) -> Any:
        self.calls.append(args)
        return self.result


@pytest.mark.parametrize(
    "root", [r"\\server\share\lib", "//server/share/lib"], ids=["SR-01", "SR-02"]
)
def test_unc_is_refused_before_any_probe(monkeypatch: pytest.MonkeyPatch, root: str) -> None:
    fake = FakeProbe()
    drive, check = Recorder(3), Recorder()
    monkeypatch.setattr(_safe, "_drive_type", drive)
    monkeypatch.setattr(_safe, "check_path", check)
    with pytest.raises(StorageRootRejected) as caught:
        _safe.active_store_root(Path(root), probe=fake.probe())
    assert caught.value.reason == NETWORK
    assert caught.value.args == ("UNC and device namespace roots are not supported",)
    assert fake.calls == [] and drive.calls == [] and check.calls == []


def fake_drive_type(monkeypatch: pytest.MonkeyPatch, value: int) -> None:
    import ctypes

    class FakeDriveType:
        def __call__(self, anchor: str) -> int:
            assert anchor.endswith("\\")
            return value

    monkeypatch.setattr(ctypes.windll.kernel32, "GetDriveTypeW", FakeDriveType())  # type: ignore[attr-defined]


def use_probe(monkeypatch: pytest.MonkeyPatch, fake: FakeProbe) -> list[int]:
    made: list[int] = []

    def default() -> SyncProbe:
        made.append(1)
        return fake.probe()

    monkeypatch.setattr(_safe, "_default_probe", default)
    return made


@windows
@pytest.mark.parametrize(
    ("drive", "reason"),
    [(0, UNAVAILABLE), (1, UNAVAILABLE), (4, NETWORK)],
    ids=["SR-03a-0", "SR-03a-1", "SR-03b-4"],
)
def test_drive_types_keep_their_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drive: int, reason: str
) -> None:
    fake_drive_type(monkeypatch, drive)
    made = use_probe(monkeypatch, FakeProbe(real=True))
    with pytest.raises(StorageRootRejected) as caught:
        Library(tmp_path / "lib")
    assert caught.value.reason == reason
    assert caught.value.args == ("Unknown or network drive roots are not supported",)
    assert made == []
    assert not (tmp_path / "lib").exists()


@windows
@pytest.mark.parametrize("drive", [2, 3, 6], ids=["SR-04-2", "SR-04-3", "SR-04-6"])
def test_local_drive_types_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drive: int
) -> None:
    fake_drive_type(monkeypatch, drive)
    use_probe(monkeypatch, FakeProbe(real=True))
    Library(tmp_path / "lib").close()


@pytest.fixture
def junction_root(tmp_path: Path) -> Iterator[Path]:
    if sys.platform != "win32":
        pytest.skip("Windows junction")
    import _winapi

    outside = tmp_path / "outside"
    outside.mkdir()
    link = tmp_path / "link"
    _winapi.CreateJunction(str(outside), str(link))
    yield link / "lib"


@windows
def test_sr05_a_junction_root_is_a_link(
    junction_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_probe(monkeypatch, FakeProbe(real=True))
    with pytest.raises(StorageRootRejected) as caught:
        Library(junction_root)
    assert caught.value.reason == LINK
    assert caught.value.args == ("Links and reparse points are not supported",)


@windows
def test_sr06_a_link_root_is_refused_before_any_detection(
    junction_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 §8.2 SR-06 (decisions r1 S3-4 c): LINK, and no detector query at all."""
    fake = FakeProbe(real=True, sync_default="UNDER")
    use_probe(monkeypatch, fake)
    with pytest.raises(StorageRootRejected) as caught:
        Library(junction_root)
    assert caught.value.reason == LINK
    assert caught.value.args == ("Links and reparse points are not supported",)
    detector = {"sync_root", "exists", "final_path", "read_file", "env", "registry_folders"}
    assert [name for name, path in fake.calls if name in detector] == []


@windows
def test_sr06b_a_hard_linked_file_root_keeps_order_3_before_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 §8.3 SR-06b: a refusal that is not a reparse point keeps sync evidence first."""
    (tmp_path / "f").write_bytes(b"x")
    os.link(tmp_path / "f", tmp_path / "g")
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    with pytest.raises(StorageRootRejected) as caught:
        Library(tmp_path / "g")
    assert (caught.value.reason, caught.value.evidence) == (SYNC, CLOUD)


def failing_probe(monkeypatch: pytest.MonkeyPatch) -> None:
    def never() -> SyncProbe:
        raise AssertionError("the model stores never run the sync check")

    monkeypatch.setattr(_safe, "_default_probe", never)


def test_sr07b_root_path_on_a_local_root_runs_no_detection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 §8.3 SR-07b (S3-2, RV-01)."""
    failing_probe(monkeypatch)
    assert _safe.root_path(tmp_path) == Path(os.path.abspath(tmp_path))


def test_sr07c_a_model_store_constructor_runs_no_detection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 §8.3 SR-07c (S3-2): ModelManager, a root_path caller."""
    from recoryn.models.manager import ModelManager

    failing_probe(monkeypatch)
    assert ModelManager(tmp_path / "models").root == Path(os.path.abspath(tmp_path / "models"))


def test_sr07_the_model_store_root_path_is_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    def never() -> SyncProbe:
        raise AssertionError("root_path must not run the sync check")

    monkeypatch.setattr(_safe, "_default_probe", never)
    with pytest.raises(ValidationError) as caught:
        _safe.root_path(Path("//example.invalid/share/library"))
    assert type(caught.value) is ValidationError
    assert caught.value.args == ("UNC and device namespace roots are not supported",)


# --- §3.4: side effects, CLI, GUI -------------------------------------------------------------


def tree_facts(root: Path) -> dict[str, tuple[int, str, int]]:
    facts = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            data = path.read_bytes()
            facts[path.relative_to(root).as_posix()] = (
                len(data),
                hashlib.sha256(data).hexdigest(),
                path.stat().st_mtime_ns,
            )
        else:
            facts[path.relative_to(root).as_posix() + "/"] = (0, "", 0)
    return facts


@windows
def test_se01_a_refused_existing_library_is_left_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "lib"
    use_probe(monkeypatch, FakeProbe(real=True))
    Library(root).close()
    before, siblings = tree_facts(root), sorted(p.name for p in tmp_path.iterdir())
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    with pytest.raises(StorageRootRejected) as caught:
        Library(root)
    assert (caught.value.reason, caught.value.evidence) == (SYNC, CLOUD)
    assert tree_facts(root) == before
    assert sorted(p.name for p in tmp_path.iterdir()) == siblings


@windows
def test_se02_a_refused_new_root_creates_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    with pytest.raises(StorageRootRejected):
        Library(tmp_path / "new" / "lib")
    assert not (tmp_path / "new").exists()


def run_cli(argv: list[str], capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    from recoryn import cli

    code = cli.main(argv)
    return code, capsys.readouterr().out


@windows
def test_se03_the_cli_names_the_reason_and_the_fixed_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "lib"
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    code, out = run_cli(["--root", str(root), "list"], capsys)
    assert code == 1
    assert json.loads(out) == REFUSED_SYNC  # r2 §8.2: the closed evidence key (O-2)
    assert no_path(out, tmp_path)


REFUSED_SYNC = {
    "code": SYNC,
    "error": "ValidationError",
    "evidence": CLOUD,
    "hint": TEXT_SYNC,
    "message": FAILED,
}
CLI_ROWS = {
    "CLI-SIM": ["simulate"],
    "CLI-LIST": ["list"],
    "CLI-LISTU": ["list", "--unfinished"],
    "CLI-LISTD": ["list", "--delete-pending"],
    "CLI-PAGE": ["list", "--page-size", "2"],
    "CLI-INSPECT": ["inspect", "s1"],
    "CLI-RECOVER": ["recover", "s1"],
    "CLI-EXPORT": ["export", "s1", "--output", "OUT"],
    "CLI-DELETE": ["delete", "s1"],
    "CLI-RETRY": ["delete", "s1", "--retry-only"],
    "CLI-FINALIZE": ["finalize", "s1"],
}


@windows
@pytest.mark.parametrize("row", list(CLI_ROWS), ids=list(CLI_ROWS))
def test_cli_every_lane_names_the_root_refusal_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], row: str
) -> None:
    """r2 §8.3 CLI-* (decisions r1 S3-1): the root refusal code comes first in every lane."""
    root, out_dir = tmp_path / "lib", tmp_path / "out"
    argv = [str(out_dir) if part == "OUT" else part for part in CLI_ROWS[row]]
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    code, out = run_cli(["--root", str(root), *argv], capsys)
    assert code == 1
    assert json.loads(out) == REFUSED_SYNC
    assert not root.exists() and not out_dir.exists()


def no_path(text: str, folder: Path) -> bool:
    """Neither the folder nor its JSON-escaped spelling appears."""
    return str(folder) not in text and json.dumps(str(folder))[1:-1] not in text


def run_gui(root: str, monkeypatch: pytest.MonkeyPatch) -> tuple[int, list[str]]:
    pytest.importorskip("PySide6")
    from recoryn.ui import main as ui_main

    def no_window(library: Library) -> Any:
        raise AssertionError("the refused root opened a window")

    shown: list[str] = []
    monkeypatch.setattr(ui_main, "_show_root_rejection", shown.append)
    monkeypatch.setattr(ui_main, "user_window", no_window)  # never reach exec()
    return ui_main.run(root), shown


@windows
def test_se04_the_gui_says_the_fixed_text_and_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "lib"
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    code, shown = run_gui(str(root), monkeypatch)
    assert code == 1
    assert shown == [TEXT_SYNC]
    text = shown[0]
    # Contract §3.3 order (addendum AD-1): download check, close the app, move, then --root.
    # "옮기려면" opens the sentence, so the move is the instruction "옮기세요".
    assert text.index("내려받") < text.index("닫은 뒤") < text.index("옮기세요")
    assert text.index("옮기세요") < text.index("--root")
    assert "고르세요" not in text
    assert no_path(text, tmp_path)


@windows
def test_se05_no_log_record_holds_the_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """SE-01..04 again under DEBUG capture: existing root, new root, CLI and GUI."""
    caplog.set_level(logging.DEBUG)
    root = tmp_path / "lib"
    use_probe(monkeypatch, FakeProbe(real=True))
    Library(root).close()
    use_probe(monkeypatch, FakeProbe(real=True, sync_default="UNDER"))
    with pytest.raises(StorageRootRejected):
        Library(root)
    with pytest.raises(StorageRootRejected):
        Library(tmp_path / "new" / "lib")
    assert run_cli(["--root", str(root), "list"], capsys)[0] == 1
    assert run_gui(str(root), monkeypatch) == (1, [TEXT_SYNC])
    logging.getLogger("recoryn.storage.library").debug("GF14-SENTINEL")
    assert "GF14-SENTINEL" in caplog.text  # the DEBUG capture reaches the storage logger
    assert no_path(caplog.text, tmp_path)
    assert all(no_path(str(record.args), tmp_path) for record in caplog.records)


@windows
def test_se06_the_real_probe_opens_no_socket(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_socket(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("socket during the sync check")

    monkeypatch.setattr(socket, "socket", no_socket)
    root = tmp_path / "lib"
    assert _safe.active_store_root(root) == Path(os.path.abspath(root))


@windows
def test_se07_only_the_two_dropbox_files_are_read(monkeypatch: pytest.MonkeyPatch) -> None:
    root, make, expected = DETECTOR_ROWS["SY-09"]
    fake = make()
    monkeypatch.setattr(_safe, "_drive_type", lambda anchor: 3)
    monkeypatch.setattr(_safe, "check_path", lambda path: None)
    with pytest.raises(StorageRootRejected):
        _safe.active_store_root(Path(root), probe=fake.probe())
    assert [path for name, path in fake.calls if name == "read_file"] == [INFO_R, INFO_L]


@windows
def test_se08_a_missing_drive_is_not_called_a_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_drive_type(monkeypatch, 1)
    use_probe(monkeypatch, FakeProbe(real=True))
    code, out = run_cli(["--root", str(tmp_path / "lib"), "list"], capsys)
    payload = json.loads(out)
    assert code == 1 and payload["code"] == UNAVAILABLE and payload["hint"] == TEXT_DRIVE
    assert "네트워크" not in payload["hint"]
    gui_code, shown = run_gui(str(tmp_path / "lib"), monkeypatch)
    assert gui_code == 1 and shown == [TEXT_DRIVE]


@windows
def test_se09_network_and_link_texts(
    junction_root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_probe(monkeypatch, FakeProbe(real=True))
    code, out = run_cli(["--root", "//server/share/lib", "list"], capsys)
    network = json.loads(out)
    assert code == 1 and network["code"] == NETWORK and network["hint"] == TEXT_NETWORK
    code, out = run_cli(["--root", str(junction_root), "list"], capsys)
    link = json.loads(out)
    assert code == 1 and link["code"] == LINK and link["hint"] == TEXT_LINK
    assert "--root" in network["hint"] and "--root" in link["hint"]
    assert "evidence" not in network and "evidence" not in link  # r2 §8.2 (O-2)


@windows
def test_rd01_the_real_probe_opens_a_local_temporary_root(
    tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    """RD-01: the real Windows probe on a local temporary folder (measure K1's answer)."""
    answer = _safe._cloud_sync_root(str(tmp_path))
    request.node.user_properties.append(("k1", answer))
    assert answer != "UNDER"
    Library(tmp_path / "lib").close()
