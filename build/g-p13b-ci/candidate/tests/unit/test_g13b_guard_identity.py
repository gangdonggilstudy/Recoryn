"""G-P13b-c-i: the seal guard refuses a hardlinked file and a junction folder (tests only).

G-P13b contract r2 (build/g-p13b-contract/r2/, accepted by decisions-r2) unit c-i, rows
G13B-I-01/02: the guard's handle-to-name identity, reparse and link checks
(src/recoryn/models/_artifact_io.py, the GUARD_IDENTITY branch of _windows_guard) are reached
by a real OS change made right before the first file guard (the X-20/X-22 seam). Mutant MX1
(those checks removed) survived every earlier row. Expected codes are hand literals. Real
Windows hardlinks and junctions are made without administrator rights; no model, no network.
Case document: docs/testing/g13-manual-model-cases.md section G-P13b-c-i.
"""

from __future__ import annotations

import _winapi
import hashlib
import os
from pathlib import Path
from typing import Any

import pytest

from recoryn.models import artifacts as art
from recoryn.models._artifact_io import ArtifactIo, freeze, whisper_snapshot
from recoryn.providers import ProviderError
from tests.unit.test_manual_models import FILES, confirm, write

pytestmark = pytest.mark.unit


def digests(folder: Path) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())}


class Hook(ArtifactIo):
    """Runs ``change`` once, right before the first file guard of the copy."""

    def __init__(self, change: Any) -> None:
        self.change, self.done = change, False

    def guard(self, path: Path, *, directory: bool) -> Any:
        if not self.done and not directory:
            self.done = True
            self.change(path)
        return super().guard(path, directory=directory)


@pytest.mark.parametrize("case_id", ["G13B-I-01"], ids=["G13B-I-01"])
def test_a_hardlinked_bundle_file_is_refused_by_its_guard(case_id: str, tmp_path: Path) -> None:
    folder = write(tmp_path / "model", FILES)
    source = digests(folder)
    evidence = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    bundles, alias = tmp_path / "bundles", tmp_path / "alias.bin"
    bundles.mkdir()
    first: list[Path] = []

    def link(path: Path) -> None:
        first.append(path)
        os.link(path, alias)  # a second name outside the bundle (link count 2)

    try:
        with pytest.raises(ProviderError) as raised:
            freeze(evidence, parent=bundles, io=Hook(link))
        assert raised.value.code == "MODEL_CHECKSUM_MISMATCH"
        assert getattr(raised.value, "detail", None) == "GUARD_IDENTITY"
        assert list(bundles.iterdir()) == []  # its own copy was removed
        assert digests(folder) == source  # the user's model is untouched
        assert alias.read_bytes() == FILES[first[0].name]  # the test-owned name stays
        assert os.stat(alias).st_nlink == 1
    finally:
        alias.unlink(missing_ok=True)


@pytest.mark.parametrize("case_id", ["G13B-I-02"], ids=["G13B-I-02"])
def test_a_bundle_folder_replaced_by_a_junction_is_refused(case_id: str, tmp_path: Path) -> None:
    folder = write(tmp_path / "model", FILES)
    source = digests(folder)
    evidence = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    bundles, moved = tmp_path / "bundles", tmp_path / "moved"
    bundles.mkdir()
    places: list[Path] = []

    def junction(path: Path) -> None:
        directory = path.parent
        places.append(directory)
        os.replace(directory, moved)  # no guard is held yet
        _winapi.CreateJunction(str(moved), str(directory))

    try:
        with pytest.raises(ProviderError) as raised:
            freeze(evidence, parent=bundles, io=Hook(junction))
        assert raised.value.code == "MODEL_CHECKSUM_MISMATCH"
        assert getattr(raised.value, "detail", None) == "GUARD_IDENTITY"
        assert list(bundles.iterdir()) == []  # the junction itself was removed
        assert digests(folder) == source
        assert [p for p in moved.rglob("*") if p.is_file()] == []  # owned names removed
    finally:
        for place in places:
            if os.path.lexists(place):
                os.rmdir(place)  # a junction only
        if moved.exists():
            for leftover in sorted(moved.rglob("*"), reverse=True):
                leftover.unlink() if leftover.is_file() else leftover.rmdir()
            moved.rmdir()
