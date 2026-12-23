"""G-P13b-b: the diarization reply carries the child's recomputed bundle digest (G13R-09 g).

Contract G-P13b r2 unit b (build/g-p13b-contract/r2/ section 3.2; decisions-r1 R1-01
option 2, decisions-r2 D16 A; r2: decisions-r7, G-08 for a complete reply with an empty
digest). Expected digests are written by hand (``by_hand`` over hand rows); expected codes are
hand literals. Fake children send hand-written reply dicts, never built from the product
dataclass, and live at module top level so a spawn child can import them. Case document:
section G-P13b-b of docs/testing/g13-manual-model-cases.md.
"""

from __future__ import annotations

import json
import threading
import wave
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from recoryn.diarization import (
    DiarizationConfig,
    DiarizationRequest,
    DiarizationResult,
    LocalDiarizationProcess,
    backend,
    process,
)
from recoryn.diarization.models import verified_bundle
from recoryn.models import artifacts as art
from recoryn.models._artifact_io import acquire, release, release_idle
from recoryn.providers import ProviderError
from tests.unit.test_manual_models import (
    DIARIZATION_LOADER,
    by_hand,
    confirm,
    diarization_of,
    manifest,
    sha,
)

pytestmark = pytest.mark.unit

FORGED = "f" * 64
NAMES = ("embedding.onnx", "manifest.json", "segmentation.onnx")  # hand list of the entries


def hand_digest(folder: Path) -> str:
    """The canonical diarization digest from the folder's bytes, written out by hand."""
    rows = []
    for name in NAMES:
        data = (folder / name).read_bytes()
        rows.append((name, len(data), sha(data), "PRESENT"))
    return by_hand(DIARIZATION_LOADER, "diarization", rows)


def reply(config: Any, audio_hash: str, digest: str, *, error_code: str | None = None) -> bytes:
    """A hand-written reply with the eight keys; complete unless an error code is given."""
    complete = error_code is None
    return json.dumps(
        {
            "turns": [],
            "complete": complete,
            "cancelled": False,
            "error_code": error_code,
            "audio_sha256": audio_hash if complete else "",
            "model_manifest_sha256": config.manifest_sha256 if complete else "",
            "warnings": ["ANONYMOUS_ESTIMATE"] if complete else [],
            "model_artifact_digest": digest,
        }
    ).encode()


def _forged_child(
    config: Any,
    request: Any,
    audio_hash: str,
    gate: Any,
    cancel: Any,
    channel: Any,
    bundle: Any = None,
) -> None:
    try:
        assert gate.wait(5)
        channel.send_bytes(reply(config, audio_hash, FORGED))
    finally:
        channel.close()


def _echo_child(
    config: Any,
    request: Any,
    audio_hash: str,
    gate: Any,
    cancel: Any,
    channel: Any,
    bundle: Any = None,
) -> None:
    try:
        assert gate.wait(5)
        channel.send_bytes(reply(config, audio_hash, bundle["artifact_digest"]))
    finally:
        channel.close()


def _failed_child(
    config: Any,
    request: Any,
    audio_hash: str,
    gate: Any,
    cancel: Any,
    channel: Any,
    bundle: Any = None,
) -> None:
    try:
        assert gate.wait(5)
        channel.send_bytes(reply(config, audio_hash, "", error_code="SYNTHETIC_CHILD_FAILED"))
    finally:
        channel.close()


def _empty_child(
    config: Any,
    request: Any,
    audio_hash: str,
    gate: Any,
    cancel: Any,
    channel: Any,
    bundle: Any = None,
) -> None:
    try:
        assert gate.wait(5)
        channel.send_bytes(reply(config, audio_hash, ""))  # complete, but no digest value
    finally:
        channel.close()


def _available(self: Any) -> dict[str, Any]:
    return {"platform_supported": True, "dependencies": {"fake": "installed"}}


def audio(tmp: Path) -> DiarizationRequest:
    path = tmp / "derived.wav"
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        stream.writeframes(b"\0\0" * 16000)
    return DiarizationRequest(path, 0, "mic")


def confirmed(folder: Path, variant: bytes = b"") -> tuple[DiarizationConfig, Any, Any]:
    config = manifest(folder, variant=variant)
    files, _ = verified_bundle(config)
    return config, confirm(art.ConfirmationRegistry(), diarization_of(config)), files


def parent(
    tmp: Path, monkeypatch: pytest.MonkeyPatch, child: Any
) -> tuple[LocalDiarizationProcess, DiarizationRequest, list[Any], Any]:
    """A provider over a confirmed synthetic model whose seal is recorded; the fake child."""
    config, evidence, _ = confirmed(tmp / "diarization")
    provider = LocalDiarizationProcess(config, model_evidence=evidence, bundle_parent=tmp)
    monkeypatch.setattr(LocalDiarizationProcess, "capabilities", _available)
    monkeypatch.setattr(process, "_worker", child)
    sealed: list[Any] = []
    original = provider._seal

    def record(execution: Any) -> Any:
        bundle = original(execution)
        sealed.append(bundle)
        return bundle

    monkeypatch.setattr(provider, "_seal", record)
    return provider, audio(tmp), sealed, evidence


def released(sealed: list[Any]) -> None:
    """The copy went back idle (not in use): the idle sweep can close it."""
    assert len(sealed) == 1
    assert release_idle() == 0
    assert sealed[0].state == "CLOSED" and not sealed[0].directory.exists()


class Proto:
    """A minimal ONNX message stand-in without external data (audit_onnx accepts it)."""

    def __init__(self, name: str) -> None:
        self.DESCRIPTOR = SimpleNamespace(full_name=name)
        self.external_data: list[Any] = []
        self.data_location = 0

    def HasField(self, name: str) -> bool:
        return True

    def ListFields(self) -> list[Any]:
        return []


@pytest.mark.parametrize("case_id", ["G13B-G-01"], ids=["G13B-G-01"])
def test_the_child_reply_carries_the_digest_it_recomputed(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import numpy as np

    config, evidence, files = confirmed(tmp_path / "diarization")

    def settings(**kwargs: Any) -> Any:
        return SimpleNamespace(**kwargs, validate=lambda: True)

    class Native:
        sample_rate = 16000

        def __init__(self, value: Any) -> None:
            pass

        def process(self, samples: Any, callback: Any) -> Any:
            assert callback(1, 1) == 0
            turn = SimpleNamespace(start=0.0, end=0.5, speaker=0)
            return SimpleNamespace(sort_by_start_time=lambda: [turn])

    sdk = SimpleNamespace(
        **{
            name: settings
            for name in (
                "OfflineSpeakerDiarizationConfig",
                "OfflineSpeakerSegmentationModelConfig",
                "OfflineSpeakerSegmentationPyannoteModelConfig",
                "SpeakerEmbeddingExtractorConfig",
                "FastClusteringConfig",
            )
        },
        OfflineSpeakerDiarization=Native,
    )
    parser = SimpleNamespace(load_model_from_string=lambda data, format: Proto("model"))
    monkeypatch.setattr(
        backend,
        "_module",
        lambda name, version=None: {"sherpa_onnx": sdk, "onnx": parser, "numpy": np}[name],
    )
    request = audio(tmp_path)
    audio_hash = sha(request.audio_path.read_bytes())
    bundle = acquire(evidence, data=files, parent=tmp_path)
    try:
        result = backend.compute(
            config, request, threading.Event(), audio_hash, bundle.description()
        )
    finally:
        release(bundle)
    assert result.complete and len(result.turns) == 1
    expected = hand_digest(tmp_path / "diarization")
    assert result.model_artifact_digest == evidence.snapshot.artifact_digest == expected
    assert release_idle() == 0


@pytest.mark.parametrize("case_id", ["G13B-G-02"], ids=["G13B-G-02"])
def test_a_reply_naming_other_bytes_is_refused_and_the_child_cleaned_up(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider, request, sealed, evidence = parent(tmp_path, monkeypatch, _forged_child)
    assert evidence.snapshot.artifact_digest == hand_digest(tmp_path / "diarization") != FORGED
    try:
        result = provider.diarize(request)
        assert not result.complete and result.turns == ()
        assert result.error_code == "DIARIZATION_MODEL_CHECKSUM"
        assert provider._process is None and provider._bundle is None
    finally:
        provider.close()
    released(sealed)


@pytest.mark.parametrize("case_id", ["G13B-G-03"], ids=["G13B-G-03"])
def test_the_reply_is_compared_with_the_confirmation_not_the_description(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider, request, sealed, evidence = parent(tmp_path, monkeypatch, _echo_child)
    _, other, other_files = confirmed(tmp_path / "other", variant=b"-other")
    assert hand_digest(tmp_path / "other") != hand_digest(tmp_path / "diarization")
    assert other.snapshot.artifact_digest == hand_digest(tmp_path / "other")

    def other_copy(execution: Any) -> Any:  # a channel mix-up: another confirmed bundle
        bundle = acquire(other, data=other_files, parent=tmp_path)
        sealed.append(bundle)
        return bundle

    monkeypatch.setattr(provider, "_seal", other_copy)
    try:
        result = provider.diarize(request)
        assert not result.complete and result.turns == ()
        assert result.error_code == "DIARIZATION_MODEL_CHECKSUM"
        assert provider._process is None
    finally:
        provider.close()
    released(sealed)


def decode_case(tmp: Path, value: dict[str, Any]) -> DiarizationResult:
    request = DiarizationRequest(tmp / "audio.wav", 1000, "mic")
    return process._decode(json.dumps(value).encode(), request, 1000, "a" * 64, "b" * 64)


SEVEN = {
    "turns": [],
    "complete": True,
    "cancelled": False,
    "error_code": None,
    "audio_sha256": "a" * 64,
    "model_manifest_sha256": "b" * 64,
    "warnings": ["ANONYMOUS_ESTIMATE"],
}


@pytest.mark.parametrize("case_id", ["G13B-G-04"], ids=["G13B-G-04"])
def test_a_reply_without_the_digest_key_is_invalid(case_id: str, tmp_path: Path) -> None:
    with pytest.raises(ProviderError, match="DIARIZATION_RESULT_INVALID"):
        decode_case(tmp_path, dict(SEVEN))


@pytest.mark.parametrize("case_id", ["G13B-G-05"], ids=["G13B-G-05"])
def test_a_reply_with_an_unknown_key_is_invalid(case_id: str, tmp_path: Path) -> None:
    value = dict(SEVEN, model_artifact_digest="c" * 64, unexpected="x")
    with pytest.raises(ProviderError, match="DIARIZATION_RESULT_INVALID"):
        decode_case(tmp_path, value)


@pytest.mark.parametrize("case_id", ["G13B-G-06"], ids=["G13B-G-06"])
def test_a_malformed_digest_is_refused_by_the_result_itself(case_id: str) -> None:
    with pytest.raises(ProviderError, match="DIARIZATION_MANIFEST_INVALID"):
        DiarizationResult((), False, model_artifact_digest="xyz")


@pytest.mark.parametrize("case_id", ["G13B-G-07"], ids=["G13B-G-07"])
def test_an_incomplete_reply_keeps_its_own_code(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider, request, sealed, _ = parent(tmp_path, monkeypatch, _failed_child)
    try:
        result = provider.diarize(request)
        assert not result.complete and result.turns == ()
        assert result.error_code == "SYNTHETIC_CHILD_FAILED"
        assert provider._process is None
    finally:
        provider.close()
    released(sealed)


@pytest.mark.parametrize("case_id", ["G13B-G-08"], ids=["G13B-G-08"])
def test_a_complete_reply_without_a_digest_is_refused(
    case_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 (decisions-r7, review G13BB-R1-01): an empty digest is not "no digest to check";
    it differs from the confirmation, so the complete reply is refused like any mismatch."""
    provider, request, sealed, evidence = parent(tmp_path, monkeypatch, _empty_child)
    assert evidence.snapshot.artifact_digest == hand_digest(tmp_path / "diarization") != ""
    try:
        result = provider.diarize(request)
        assert not result.complete and result.turns == ()
        assert result.error_code == "DIARIZATION_MODEL_CHECKSUM"
        assert provider._process is None and provider._bundle is None
    finally:
        provider.close()
    released(sealed)
