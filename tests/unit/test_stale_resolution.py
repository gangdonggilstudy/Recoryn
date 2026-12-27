"""UI-STALE-WARNING W8 decision function, its whole domain (docs/testing/ui-stale-warning-cases.md
§2.1): 15 failure tags x 6 actions x w2_clean x gate value = 360 cells. Expectations are hand
literals (the 16 resolving cells); the texts are not imported from recoryn.app.status."""

from __future__ import annotations

import itertools

import pytest

from recoryn.app import status
from recoryn.ui.main import WarningTag, _stale_resolution

pytestmark = pytest.mark.unit

MP = "CAPTURE_START_FAILED_MEDIA_PRESERVED"
AP = "CAPTURE_START_FAILED_ACK_PENDING"
CAP = "CAPTURE_ACK_PENDING"
WRITER = "WRITER_ACK_PENDING"
OPF = "OPERATION_FAILED_MEDIA_PRESERVED"
# A: the failure tags the product control path can leave (contract §1)
PRIORS = [(a, c) for a in ("pause", "suspend", "stop") for c in (CAP, WRITER, OPF)] + [
    (a, c) for a in ("resume", "start") for c in (MP, AP, OPF)
]
ACTIONS = ("pause", "suspend", "resume", "stop", "start", "library")

RETRY = "앞의 녹음 시작 실패는 다시 시작해 해결됐습니다 · 그 전 원본은 보존돼 있습니다."
RETRY_ACK = "앞의 녹음 시작 실패는 다시 시작해 해결됐고 장치 종료 확인도 끝났습니다."
STOPPED = "앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다."
PAUSED = "앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다."
# (failed action, code, this action, w2_clean, gate) -> text; every other cell is None
RESOLVING = {
    ("resume", MP, "resume", True, True): RETRY,
    ("resume", MP, "resume", True, False): RETRY,
    ("start", MP, "resume", True, True): RETRY,
    ("start", MP, "resume", True, False): RETRY,
    ("resume", MP, "stop", True, True): STOPPED,
    ("resume", MP, "stop", True, False): STOPPED,
    ("start", MP, "stop", True, True): STOPPED,
    ("start", MP, "stop", True, False): STOPPED,
    ("resume", AP, "pause", True, True): PAUSED,
    ("resume", AP, "suspend", True, True): PAUSED,
    ("start", AP, "pause", True, True): PAUSED,
    ("start", AP, "suspend", True, True): PAUSED,
    ("resume", AP, "resume", True, True): RETRY_ACK,
    ("start", AP, "resume", True, True): RETRY_ACK,
    ("resume", AP, "stop", True, True): STOPPED,
    ("start", AP, "stop", True, True): STOPPED,
}
# the gate is read exactly once in these 16 cells and never elsewhere (UM-10)
GATE_READ = {
    (a, AP, b, True, g)
    for a in ("resume", "start")
    for b in ("pause", "suspend", "resume", "stop")
    for g in (True, False)
}
CELLS = [
    (a, c, b, w, g)
    for (a, c), b, w, g in itertools.product(PRIORS, ACTIONS, (True, False), (True, False))
]


def test_the_domain_and_the_hand_tables_have_their_sealed_sizes() -> None:
    assert len(CELLS) == len(set(CELLS)) == 360
    assert len(RESOLVING) == 16 and set(RESOLVING) <= set(CELLS)
    assert len(GATE_READ) == 16 and set(GATE_READ) <= set(CELLS)


@pytest.mark.parametrize(
    "cell", CELLS, ids=["-".join(str(part) for part in cell) for cell in CELLS]
)
def test_w8_cell(cell: tuple[str, str, str, bool, bool]) -> None:
    failed, code, action, clean, gate = cell
    calls: list[int] = []

    def ack_settled() -> bool:
        calls.append(1)
        return gate

    tag = WarningTag("failure", failed, code, "x", 7)
    assert _stale_resolution(tag, action, clean, ack_settled) == RESOLVING.get(cell)
    assert len(calls) == (1 if cell in GATE_READ else 0)


def test_u_k1_a_resolution_text_is_not_picked_again() -> None:
    """U-K1 (SW8-04's unit image): the result tag of a W8 pause resolution, then a resume."""
    calls: list[int] = []
    tag = WarningTag("result", "pause", None, PAUSED, 8)
    assert _stale_resolution(tag, "resume", True, lambda: calls.append(1) or True) is None
    assert calls == []


def test_sw8_c_01_the_retry_codes_stay_the_two_ack_codes() -> None:
    assert status.RETRY_CODES == {"WRITER_ACK_PENDING", "CAPTURE_ACK_PENDING"}


def test_sw8_c_02_the_start_failure_texts_cover_the_two_start_codes() -> None:
    assert set(status._START_FAILURE_TEXTS) == {MP, AP}
