"""GS-P01a (G02B-01): consent panel status follows the current selection and context.

Cases: build/gs-p01a/case-space.md (276 = G2A 168 + G2B 90 + G2C 10 + G2S 8).
Oracle: an abstract model written here from the contract (C-G1..C-G6, C-G3b), with
hand-written wording; the product's _render_scope is never called or copied.
"""

from __future__ import annotations

import hashlib
import itertools
import os
import random
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from recoryn.security import ConsentScope
from recoryn.ui.privacy import PrivacyPanel
from tests.ui.test_consent_scope_ui import panel, seed
from tests.ui.test_secret_lifetime_ui import settle_privacy, spin_privacy


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


# ---------------------------------------------------------------- case IDs (hand rules)
SIGMA = ("sA", "sB", "sN", "P", "T", "R")


def _sel(event: str) -> str | None:
    return {"sA": "A", "sB": "B", "sN": "N"}.get(event)


def _valid(seq: tuple[str, ...], start: str) -> bool:
    prev = None
    for index, event in enumerate(seq):
        if index == 0 and event == "R":
            return False  # X1
        if prev == "R" and event == "R":
            return False  # X2
        if prev == "P" and event == "P":
            return False  # X3
        if _sel(event):
            if prev == event:
                return False  # X4: the same selection twice in a row
            if index == 0 and _sel(event) == start:
                return False  # X4: the first event re-selects the start selection
        prev = event
    return True


def _seqs(length: int, start: str) -> list[tuple[str, ...]]:
    return [q for q in itertools.product(SIGMA, repeat=length) if _valid(q, start)]


G2A = [
    (kind, fact, start, seq)
    for kind in ("stt", "summary")
    for fact in ("F1", "F2")
    for start, first in (("N0", "N"), ("A1", "A"))
    for seq in _seqs(2, first)
]
CX = {
    "E1": ("sA", "sB", "sN-same", "P-origin", "T", "cfg", "refresh"),
    "E2": ("sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"),
    "E3": ("sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"),
}
G2B = [
    (err, order, kind, cx)
    for err in ("E1", "E2", "E3")
    for order in ("ERCR", "ECR")
    for kind in ("stt", "summary")
    for cx in CX[err] + (("D",) if kind == "summary" else ())
]
G2C = [
    (state, kind)
    for state in ("locked", "unavailable", "deletedS", "deletedL", "tmpjournal")
    for kind in ("stt", "summary")
]


def _g2s() -> list[tuple[str, str, str, int, tuple[str, ...]]]:
    rows = []
    for kind in ("stt", "summary"):
        for seed_value in (101, 202, 303, 404):
            rng = random.Random(seed_value)
            first = "N" if seed_value % 2 else "A"
            fact = "F1" if seed_value < 300 else "F2"
            while True:
                seq = tuple(rng.choice(SIGMA) for _ in range(8))
                if _valid(seq, first):
                    break
            rows.append((kind, fact, "N0" if first == "N" else "A1", seed_value, seq))
    return rows


G2S = _g2s()
IDS = {
    "G2A": [f"GSP01A-G2A-{k}-{f}-{s}-{'.'.join(q)}" for k, f, s, q in G2A],
    "G2B": [f"GSP01A-G2B-{e}-{o}-{k}-{c}" for e, o, k, c in G2B],
    "G2C": [f"GSP01A-G2C-{s}-{k}" for s, k in G2C],
    "G2S": [f"GSP01A-G2S-{k}-{f}-{s}-s{n}-{'.'.join(q)}" for k, f, s, n, q in G2S],
}
# Hand pin of the contract r4 enumeration (build/gs-p01a/work/case-ids-a.json).
IDS_SHA256 = "eb2c98bf97c1e4d9e99cde3868d0c13d7d84d657a4d85b42e1dde904bc1b60dc"

# ---------------------------------------------------------------- hand wording
PENDING = "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"
CFG = "설정 변경 — 선택한 범위를 다시 허용하세요"
CHECKING_WORD = "동의 정보 확인 중"
ERRORS = {
    "E1": "CONSENT_REQUIRED",
    "E2": "SETTLEMENT_CONFIRMATION_REQUIRED",
    "E3": "VAULT_WRITE_FAILED",
}


def assert_status(text: str, expected: str) -> None:
    if expected == "CHECKING":
        assert CHECKING_WORD in text, text
        for word in ("동의 활성", "동의 없음", "전송 불가", "아직 완료되지 않았습니다"):
            assert word not in text, text
    elif expected == "PENDING":
        assert text == PENDING, text
    elif expected == "ACTIVE":
        assert "동의 활성" in text, text
    elif expected == "NONE":
        assert "동의 없음" in text and "동의 활성" not in text, text
    elif expected == "CFG":
        assert text == CFG, text
    else:
        assert text == expected, text  # exact error code


# ---------------------------------------------------------------- abstract model
class Model:
    """Contract model of one kind's status (case-space §3). Contexts are (sel, scope)."""

    def __init__(self, fact: str, start: str) -> None:
        self.fact = fact
        self.sel = "A" if start == "A1" else "N"
        self.pend = False
        self.origin: str | None = None
        self.scope = "S"
        self.cache: tuple[str, str] | None = (self.sel, "S")
        self.desired: tuple[str, str] | None = self.cache
        self.outstanding = False
        self.err: str | None = None
        self.status = self.fact_of(self.cache)

    def context(self) -> tuple[str, str]:
        return ("PEND", self.scope) if self.pend else (self.sel, self.scope)

    def fact_of(self, ctx: tuple[str, str] | None) -> str:
        if ctx is None:
            return "CHECKING"
        sel, scope = ctx
        if sel == "PEND":
            return "NONE"
        if self.fact == "F1":
            return "ACTIVE" if (sel, scope) == ("A", "S") else "NONE"
        if self.fact == "F2":
            return "ACTIVE" if scope == "L" else "NONE"
        return "NONE"

    def shown(self) -> str:
        return self.err if self.err else self.fact_of(self.cache)

    def select(self, target: str) -> None:
        was_pending = self.pend
        previous = self.origin if self.pend else self.sel
        changed = target != previous
        if changed:
            self.cache, self.scope, self.err = None, "S", None
        self.sel, self.pend = target, False
        self.desired, self.outstanding = self.context(), True
        if changed:
            self.status = "CHECKING"
        elif was_pending:
            self.status = self.shown()

    def pending(self) -> None:
        if not self.pend:
            self.origin = self.sel
        self.sel, self.pend = "N", True
        self.status = "PENDING"

    def context_change(self, toggle_scope: bool) -> None:
        if toggle_scope:
            self.scope = "L" if self.scope == "S" else "S"
        self.cache, self.err = None, None
        self.desired, self.outstanding = self.context(), True
        self.status = "PENDING" if self.pend else "CHECKING"

    def reply(self) -> None:
        if not self.outstanding:
            return
        self.cache, self.outstanding = self.desired, False
        self.status = (
            self.err if self.err else ("PENDING" if self.pend else self.fact_of(self.cache))
        )

    def event(self, event: str) -> None:
        if _sel(event):
            self.select(_sel(event) or "N")
        elif event == "P":
            self.pending()
        elif event == "T":
            self.context_change(True)
        elif event == "R":
            self.reply()
        else:
            raise AssertionError(event)


# ---------------------------------------------------------------- drivers
def apply_event(widget: PrivacyPanel, kind: str, event: str) -> None:
    controls = widget.controls[kind]
    if _sel(event):
        target = _sel(event)
        widget.select_session(None if target == "N" else target)
    elif event == "P":
        widget.selection_pending()
    elif event == "T":
        controls.scope.setCurrentIndex(1 - controls.scope.currentIndex())
    elif event == "D":
        controls.data_type.setCurrentIndex(1 - controls.data_type.currentIndex())
    elif event == "R":
        settle_privacy(widget)
    else:
        raise AssertionError(event)


def observe(widget: PrivacyPanel, kind: str, model: Model, where: str) -> None:
    controls = widget.controls[kind]
    assert_status(controls.status.text(), model.status)
    info = controls.scope_info.text()
    if model.pend:
        assert "선택 갱신 중" in info, (where, info)
        assert not controls.allow.isEnabled(), where
    elif model.cache is None:
        assert info.endswith(" / " + CHECKING_WORD), (where, info)
        assert " / 만료 " not in info, (where, info)
        assert not controls.allow.isEnabled(), where
    else:
        if model.fact_of(model.cache) == "ACTIVE":
            assert " / 만료 " in info, (where, info)
        enabled = model.scope == "L" or model.sel != "N"
        assert controls.allow.isEnabled() is enabled, where


@contextmanager
def started(tmp_path: Path, kind: str, fact: str, start: str) -> Iterator[PrivacyPanel]:
    with panel(tmp_path, kind) as (widget, _backend, _wire):
        if fact == "F1":
            seed(widget, kind, (ConsentScope.session("A"),))
        elif fact == "F2":
            seed(widget, kind, (ConsentScope.library(),))
        if start == "A1":
            widget.select_session("A")
        else:
            widget._action(kind, "refresh")  # re-read the seeded facts for N0
        settle_privacy(widget)
        yield widget


def run_sequence(tmp_path: Path, kind: str, fact: str, start: str, seq: tuple[str, ...]) -> None:
    with started(tmp_path, kind, fact, start) as widget:
        model = Model(fact, start)
        observe(widget, kind, model, "start")
        for index, event in enumerate(seq):
            apply_event(widget, kind, event)
            model.event(event)
            observe(widget, kind, model, f"after {index}:{event}")
        settle_privacy(widget)
        model.reply()
        observe(widget, kind, model, "settled")


# ---------------------------------------------------------------- tests
def test_gsp01a_case_ids() -> None:
    counts = {family: len(ids) for family, ids in IDS.items()}
    assert counts == {"G2A": 168, "G2B": 90, "G2C": 10, "G2S": 8}
    flat = [case for ids in IDS.values() for case in ids]
    assert len(flat) == len(set(flat)) == 276
    digest = hashlib.sha256("\n".join(flat).encode("utf-8")).hexdigest()
    assert digest == IDS_SHA256


@pytest.mark.parametrize(("kind", "fact", "start", "seq"), G2A, ids=IDS["G2A"])
def test_gsp01a_g2a_status_follows_selection_and_context(
    app: QApplication, tmp_path: Path, kind: str, fact: str, start: str, seq: tuple[str, ...]
) -> None:
    run_sequence(tmp_path, kind, fact, start, seq)


@pytest.mark.parametrize(("kind", "fact", "start", "seed_value", "seq"), G2S, ids=IDS["G2S"])
def test_gsp01a_g2s_fixed_seed_sequences(
    app: QApplication,
    tmp_path: Path,
    kind: str,
    fact: str,
    start: str,
    seed_value: int,
    seq: tuple[str, ...],
) -> None:
    run_sequence(tmp_path, kind, fact, start, seq)


class Replies:
    def __init__(self, widget: PrivacyPanel) -> None:
        self.tags: list[str] = []
        widget.work_ready.connect(lambda reply: self.tags.append(reply.tag))


def raise_error(widget: PrivacyPanel, kind: str, err: str) -> None:
    if err == "E1":
        widget._action(kind, "grant")
    elif err == "E2":
        widget._action(kind, "settle")
    else:
        widget.controls[kind].key.setText("GSP01A-KEY")
        widget._action(kind, "save")


def command_delivered(replies: Replies, err: str) -> bool:
    if err == "E1":
        return True
    return ("proposal" if err == "E2" else "key") in replies.tags


def apply_cx(widget: PrivacyPanel, kind: str, cx: str) -> None:
    controls = widget.controls[kind]
    if cx in ("sA", "sB", "sN"):
        apply_event(widget, kind, cx)
    elif cx in ("sA-same", "sN-same"):
        apply_event(widget, kind, cx[:2])
    elif cx == "P-origin":
        widget.selection_pending()
        widget.select_session(widget._selection_origin)
    elif cx in ("T", "D"):
        apply_event(widget, kind, cx)
    elif cx == "cfg":
        controls.max_output.setValue(controls.max_output.value() + 1)
    elif cx == "refresh":
        widget._action(kind, "refresh")
    else:
        raise AssertionError(cx)


@pytest.mark.parametrize(("err", "order", "kind", "cx"), G2B, ids=IDS["G2B"])
def test_gsp01a_g2b_error_lives_only_in_its_context(
    app: QApplication, tmp_path: Path, err: str, order: str, kind: str, cx: str
) -> None:
    start = "N0" if err == "E1" else "A1"
    code = ERRORS[err]
    with started(tmp_path, kind, "F0", start) as widget:
        controls = widget.controls[kind]
        replies = Replies(widget)
        raise_error(widget, kind, err)
        if order == "ERCR":
            spin_privacy(lambda: controls.status.text() == code)
            settle_privacy(widget)
            assert controls.status.text() == code
        apply_cx(widget, kind, cx)
        same = cx in ("sA-same", "sN-same", "P-origin")
        if order == "ERCR":
            if cx in ("sA", "sB", "sN", "T", "D"):
                assert_status(controls.status.text(), "CHECKING")
            elif same:
                assert controls.status.text() == code
            elif cx == "cfg":
                assert_status(controls.status.text(), "CFG")
            else:  # refresh: the error is dropped from the record; the label waits for the view
                assert controls.status.text() == code
        spin_privacy(lambda: command_delivered(replies, err))
        settle_privacy(widget)
        late_applies = order == "ECR" and same
        kept = (order == "ERCR" and same) or late_applies
        assert_status(controls.status.text(), code if kept else "NONE")
        assert (widget._status_errors.get(kind) == code) is kept


def _hold_lock(widget: PrivacyPanel) -> tuple[threading.Event, threading.Thread]:
    held, release = threading.Event(), threading.Event()

    def hold() -> None:
        with widget.consents.coordinator.lock:
            held.set()
            release.wait(5)

    worker = threading.Thread(target=hold)
    worker.start()
    assert held.wait(5)
    return release, worker


@pytest.mark.parametrize(("state", "kind"), G2C, ids=IDS["G2C"])
def test_gsp01a_g2c_view_states(app: QApplication, tmp_path: Path, state: str, kind: str) -> None:
    with started(tmp_path, kind, "F0", "A1") as widget:
        controls = widget.controls[kind]
        release = worker = None
        if state == "locked":
            release, worker = _hold_lock(widget)
        elif state == "unavailable":
            widget.consents._clock = lambda: widget.consents._last_clock - 3600.0
        elif state in ("deletedS", "deletedL"):
            widget.consents.revoke_session("C")
            if state == "deletedL":
                seed(widget, kind, (ConsentScope.library(),))
        elif state == "tmpjournal":
            journal = tmp_path / "deletion-journal"
            journal.mkdir(exist_ok=True)
            (journal / ".tmp-x").write_bytes(b"{")
        try:
            widget.select_session("C")
            assert_status(controls.status.text(), "CHECKING")
            if state == "deletedL":
                apply_event(widget, kind, "T")
                assert_status(controls.status.text(), "CHECKING")
            if state == "locked":
                # While the policy lock is held no fact may appear; events still run.
                for _ in range(50):
                    app.processEvents()
            else:
                settle_privacy(widget)
            text = controls.status.text()
            if state in ("locked", "tmpjournal"):
                assert_status(text, "CHECKING")
            elif state == "unavailable":
                assert "전송 불가" in text, text
            elif state == "deletedS":
                assert text == "삭제 진행 중 — 전송 불가", text
            else:
                assert_status(text, "ACTIVE")
        finally:
            if release is not None and worker is not None:
                release.set()
                worker.join(5)
                assert not worker.is_alive()
        if state == "locked":
            settle_privacy(widget)  # released: the retried view answers with the facts
            assert_status(controls.status.text(), "NONE")
