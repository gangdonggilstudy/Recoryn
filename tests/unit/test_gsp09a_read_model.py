"""GS-P09a: summary freshness, machine-latest pointers, the classified event log and the
Job link read (sealed case-space build/gs-p09a/case-space.md, rows F/P/E/J0/X).

Expected values are hand tables. Nothing imports summary_is_current, _key,
_execution_key, _encode or the store's serialisation to build an expectation (X-03 compares
with summary_is_current on purpose: it is the relation under test). Old bodies and the
FK-off links are raw INSERTs with hand-written encode arguments and hashlib.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

import recoryn.jobs as jobs_module
from recoryn.content import Claim, ContentStore, Segment, SummarySelectionExpectation
from recoryn.content.store import summary_is_current
from recoryn.domain import ValidationError
from recoryn.jobs import AttemptRecord, JobStore
from recoryn.storage import Library

S = "s1"
SEGMENTS = [Segment("a", 0, 10, "one")]


@dataclass
class World:
    library: Library
    content: ContentStore
    jobs: JobStore | None

    def attempt(self, kind: str) -> AttemptRecord:
        assert self.jobs is not None
        job = self.jobs.create(kind, uuid4().hex)
        self.jobs.bind_session(job.job_id, S)
        return self.jobs.claim(job.job_id, "gs09a")

    def publish(
        self,
        attempt: AttemptRecord,
        *,
        complete: bool = True,
        kind: str = "corrected",
        expected_active: str | None = None,
        parent: str | None = None,
        coverage: dict[str, Any] | None = None,
    ) -> str:
        assert self.jobs is not None
        return self.content.publish_transcript(
            self.jobs,
            attempt,
            S,
            SEGMENTS,
            complete=complete,
            kind=kind,
            parent_revision_id=parent,
            expected_active=expected_active,
            coverage=coverage,
        )

    def active(self) -> str | None:
        return self.content.selection_state(S)["transcript_id"]

    def raw(self) -> sqlite3.Connection:
        return sqlite3.connect(self.library.db_path)


@contextmanager
def world(tmp_path: Path, *, jobs: bool = True) -> Iterator[World]:
    with Library(tmp_path / "library") as library:
        library.create_session(S)
        with ContentStore(library) as content:
            if jobs:
                with JobStore(library.db_path) as store:
                    yield World(library, content, store)
            else:
                yield World(library, content, None)


def other_id() -> str:
    return uuid4().hex


def hand_encode(value: dict[str, Any]) -> str:
    """The stored-body encoding, arguments written by hand (not imported)."""
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def raw_revision(w: World, body: dict[str, Any], revision_type: str = "transcript") -> None:
    encoded = hand_encode(body)
    with closing(w.raw()) as db:
        db.execute(
            "INSERT INTO content_revisions VALUES(?,?,?,?,?)",
            (
                body["revision_id"],
                body["session_id"],
                revision_type,
                encoded,
                hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
            ),
        )
        db.execute(
            "INSERT INTO content_events(session_id,revision_id,revision_type,selected) VALUES(?,?,?,0)",
            (body["session_id"], body["revision_id"], revision_type),
        )
        db.commit()


def old_edit_row(w: World, parent: str) -> str:
    """An edit body as written before GS-P09b: kind edited, no edited_segment_id.

    GS-P09b (decisions-r5 A-7): edit_segment now writes edited_segment_id, so an old edit
    row is inserted by hand. The GS-P09a meaning (old edit row -> user_or_direct) is kept.
    """
    revision = other_id()
    raw_revision(
        w,
        {
            "schema_version": 1,
            "revision_id": revision,
            "session_id": S,
            "kind": "edited",
            "segments": [
                {
                    "segment_id": "a",
                    "start_ms": 0,
                    "end_ms": 10,
                    "text": "edited",
                    "speaker": None,
                    "provenance": "user_assertion",
                    "track_id": None,
                    "timing_quality": "unverified",
                }
            ],
            "parent_revision_id": parent,
            "complete": True,
            "coverage": {
                "schema_version": 1,
                "planned": ["a"],
                "completed": ["a"],
                "failed": [],
                "missing": [],
            },
            "audio_revision_id": None,
        },
    )
    return revision


# PI-3 (sealed oracle): read-model output carries no local path, folder name, endpoint or
# API-key-shaped string. The list is written by hand.
SECRET_SHAPES = ("api_key", "sk-", "Bearer ", "http://", "https://", ":\\", "\\\\")


def assert_no_secret(w: World, *values: Any) -> None:
    text = json.dumps(values, ensure_ascii=False)
    for local in (str(w.library.root), str(w.library.db_path), w.library.root.parent.name):
        assert local not in text
    assert [shape for shape in SECRET_SHAPES if shape in text] == []


def pointer(revision: str, job: str | None, planned: list[str], audio: str | None = None) -> dict:
    return {"revision_id": revision, "job_id": job, "audio_revision_id": audio, "planned": planned}


def publication(revision: str, rtype: str, origin: str, job=None, attempt=None) -> dict:
    return {
        "revision_id": revision,
        "revision_type": rtype,
        "cause": "publication",
        "actor": None,
        "origin": origin,
        "job_id": job,
        "attempt_id": attempt,
    }


def selection(revision: str, rtype: str) -> dict:
    return {
        "revision_id": revision,
        "revision_type": rtype,
        "cause": "selection",
        "actor": "user",
        "origin": None,
        "job_id": None,
        "attempt_id": None,
    }


# --- F freshness (15 = t 3 x k 5) ----------------------------------------------------------

T_CASES = ("match", "mismatch", "none")
K_CASES = ("equal", "differ", "summary_missing", "request_missing", "both_missing")
HAND = {
    ("match", "equal"): ("CURRENT", None),
    ("match", "differ"): ("OUTDATED", "SETTINGS"),
    ("match", "summary_missing"): ("UNVERIFIED", "KEY_MISSING"),
    ("match", "request_missing"): ("UNVERIFIED", "KEY_MISSING"),
    ("match", "both_missing"): ("UNVERIFIED", "KEY_MISSING"),
}
for _t in ("mismatch", "none"):
    for _k in K_CASES:
        HAND[(_t, _k)] = ("OUTDATED", "TRANSCRIPT")
F_ROWS = [(t, k) for t in T_CASES for k in K_CASES]
F_IDS = [f"GS09A-F-{n:02}" for n in range(1, 16)]


def freshness_world(w: World, t: str, k: str) -> str:
    """One summary whose (T, K) is the row's; returns the summary id."""
    if t == "none":
        source = w.content.create_transcript(S, SEGMENTS, kind="draft")  # never selected
        assert w.active() is None
    else:
        source = w.content.create_transcript(S, SEGMENTS)
    keyed = k in ("equal", "differ", "request_missing")
    if keyed:
        summary = w.content.publish_summary(
            w.jobs,
            w.attempt("summarization"),
            S,
            source,
            [Claim("x", ("a",))],
            complete=t != "none",
            expected_transcript=source,
            settings_key="K1",
        )
    else:
        summary = w.content.create_summary(
            S, source, [Claim("x", ("a",))], expected_transcript=source
        )
    if k in ("equal", "summary_missing"):
        w.content.request_summary_settings(S, "K1")
    elif k == "differ":
        w.content.request_summary_settings(S, "K2")
    if t == "mismatch":
        w.content.create_transcript(S, SEGMENTS, expected_active=source)
        assert w.active() != source
    return summary


@pytest.mark.parametrize(("t", "k"), F_ROWS, ids=F_IDS)
def test_freshness_table(tmp_path: Path, t: str, k: str) -> None:
    with world(tmp_path) as w:
        summary = freshness_world(w, t, k)
        value = w.content.summary(summary)
        assert (value["freshness"], value["freshness_reason"]) == HAND[(t, k)]


# --- P pointers (11) -----------------------------------------------------------------------


def test_p01_active_is_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-01"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        assert w.active() == r1
        assert w.content.content_pointers(S) == {
            "session_id": S,
            "origin_known": True,
            "active_transcript": pointer(r1, a.job_id, ["a"]),
            "active_summary": None,
            "machine_latest_transcript": pointer(r1, a.job_id, ["a"]),
            "machine_latest_partial": None,
        }
        assert_no_secret(w, w.content.content_pointers(S), w.content.event_log(S))


def test_p02_edited_active_and_new_unselected_stt(tmp_path: Path) -> None:
    """GS09A-P-02"""
    with world(tmp_path) as w:
        r1 = w.publish(w.attempt("transcription"))
        e1 = w.content.edit_segment(S, r1, "a", "edited", expected_active=r1)
        b = w.attempt("transcription")
        r2 = w.publish(b, expected_active=r1)  # stale expectation: a candidate
        assert w.active() == e1
        value = w.content.content_pointers(S)
        assert value["active_transcript"] == pointer(e1, None, ["a"])
        assert value["machine_latest_transcript"] == pointer(r2, b.job_id, ["a"])
        assert value["machine_latest_partial"] is None


def test_p03_no_active_and_a_complete_stt(tmp_path: Path) -> None:
    """GS09A-P-03"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a, expected_active=other_id())
        assert w.active() is None
        value = w.content.content_pointers(S)
        assert value["active_transcript"] is None
        assert value["machine_latest_transcript"] == pointer(r1, a.job_id, ["a"])


def test_p04_partial_only(tmp_path: Path) -> None:
    """GS09A-P-04"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        p1 = w.publish(a, complete=False)
        value = w.content.content_pointers(S)
        assert value["machine_latest_transcript"] is None
        assert value["machine_latest_partial"] == pointer(p1, a.job_id, ["a"])


def test_p05_diarization_result_is_not_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-05"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        d1 = w.publish(w.attempt("diarization"), parent=r1, expected_active=r1)
        assert w.active() == d1
        value = w.content.content_pointers(S)
        assert value["machine_latest_transcript"] == pointer(r1, a.job_id, ["a"])


def test_p06_diarization_edited_is_not_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-06"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        e1 = w.content.edit_segment(S, r1, "a", "edited", expected_active=r1)
        d1 = w.publish(w.attempt("diarization"), kind="edited", parent=e1, expected_active=e1)
        assert w.active() == d1
        value = w.content.content_pointers(S)
        assert value["machine_latest_transcript"] == pointer(r1, a.job_id, ["a"])


def test_p07_direct_corrected_is_not_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-07"""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        value = w.content.content_pointers(S)
        assert value["origin_known"] is True
        assert value["active_transcript"] == pointer(c1, None, ["a"])
        assert value["machine_latest_transcript"] is None
        assert value["machine_latest_partial"] is None


def test_p08_no_jobs_table(tmp_path: Path) -> None:
    """GS09A-P-08"""
    with world(tmp_path, jobs=False) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        assert w.content.content_pointers(S) == {
            "session_id": S,
            "origin_known": False,
            "active_transcript": pointer(c1, None, ["a"]),
            "active_summary": None,
            "machine_latest_transcript": None,
            "machine_latest_partial": None,
        }


def test_p09_partial_plan_range(tmp_path: Path) -> None:
    """GS09A-P-09"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        plan = {
            "schema_version": 1,
            "planned": ["chunk-1", "chunk-2"],
            "completed": ["chunk-1"],
            "failed": [],
        }
        p1 = w.publish(a, complete=False, coverage=plan)
        value = w.content.content_pointers(S)
        assert value["machine_latest_partial"] == pointer(p1, a.job_id, ["chunk-1", "chunk-2"])
        assert_no_secret(w, value, w.content.event_log(S))


def test_p10_streaming_is_never_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-10"""
    with world(tmp_path) as w:
        a = w.attempt("streaming_transcription")
        w.publish(a, complete=False)
        final = w.publish(a, complete=True, kind="draft")
        assert w.active() == final
        value = w.content.content_pointers(S)
        assert value["active_transcript"] == pointer(final, a.job_id, ["a"])
        assert value["machine_latest_transcript"] is None
        assert value["machine_latest_partial"] is None


def test_p11_partial_order_against_machine_latest(tmp_path: Path) -> None:
    """GS09A-P-11: a partial before the machine latest is not shown; one after it is."""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        w.publish(a, complete=False)
        r1 = w.publish(a)
        before = w.content.content_pointers(S)
        assert before["machine_latest_transcript"] == pointer(r1, a.job_id, ["a"])
        assert before["machine_latest_partial"] is None
        b = w.attempt("transcription")
        p2 = w.publish(b, complete=False)
        after = w.content.content_pointers(S)
        assert after["machine_latest_transcript"] == pointer(r1, a.job_id, ["a"])
        assert after["machine_latest_partial"] == pointer(p2, b.job_id, ["a"])


# --- E event log (13) ----------------------------------------------------------------------


def test_e01_stt_complete(tmp_path: Path) -> None:
    """GS09A-E-01"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        assert w.content.event_log(S) == [
            publication(r1, "transcript", "transcription", a.job_id, a.attempt_id)
        ]


def test_e02_stt_partial(tmp_path: Path) -> None:
    """GS09A-E-02"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        p1 = w.publish(a, complete=False)
        assert w.content.event_log(S) == [
            publication(p1, "transcript", "transcription", a.job_id, a.attempt_id)
        ]


def test_e03_diarization(tmp_path: Path) -> None:
    """GS09A-E-03"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        d = w.attempt("diarization")
        d1 = w.publish(d, parent=r1, expected_active=r1)
        assert w.content.event_log(S) == [
            publication(r1, "transcript", "transcription", a.job_id, a.attempt_id),
            publication(d1, "transcript", "diarization", d.job_id, d.attempt_id),
        ]


def test_e04_user_selection(tmp_path: Path) -> None:
    """GS09A-E-04"""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        c2 = w.content.create_transcript(S, SEGMENTS, expected_active=other_id())
        assert w.content.select_transcript(S, c2, expected_active=c1)
        assert w.content.event_log(S) == [
            publication(c1, "transcript", "direct"),
            publication(c2, "transcript", "direct"),
            selection(c2, "transcript"),
        ]


def test_e05_candidate_selection(tmp_path: Path) -> None:
    """GS09A-E-05"""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        s1 = w.content.create_summary(S, c1, [Claim("x", ("a",))], expected_transcript=c1)
        s2 = w.content.create_summary(S, c1, [Claim("y", ("a",))], expected_summary=other_id())
        expected = SummarySelectionExpectation.from_state(w.content.selection_state(S))
        assert w.content.select_summary_candidate(S, s2, expected=expected, allow_outdated=True)
        assert w.content.event_log(S)[-3:] == [
            publication(s1, "summary", "direct"),
            publication(s2, "summary", "direct"),
            selection(s2, "summary"),
        ]


def test_e06_old_edit_row(tmp_path: Path) -> None:
    """GS09A-E-06: an old edit row (no new field, kind edited) without a link (A-7)."""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        e1 = old_edit_row(w, c1)
        assert w.content.event_log(S)[-1] == publication(e1, "transcript", "user_or_direct")
        # GS-P09b A-12: a real edit_segment result carries edited_segment_id -> "user".
        e2 = w.content.edit_segment(S, c1, "a", "edited again", expected_active=c1)
        assert w.content.event_log(S)[-1] == publication(e2, "transcript", "user")


def test_e07_direct_create(tmp_path: Path) -> None:
    """GS09A-E-07"""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        assert w.content.event_log(S) == [publication(c1, "transcript", "direct")]


def test_e08_no_jobs_table(tmp_path: Path) -> None:
    """GS09A-E-08"""
    with world(tmp_path, jobs=False) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        assert w.content.event_log(S) == [publication(c1, "transcript", "unknown")]


def test_e09_streaming(tmp_path: Path) -> None:
    """GS09A-E-09"""
    with world(tmp_path) as w:
        a = w.attempt("streaming_transcription")
        p = w.publish(a, complete=False)
        f = w.publish(a, complete=True, kind="draft")
        assert w.content.event_log(S) == [
            publication(p, "transcript", "streaming_transcription", a.job_id, a.attempt_id),
            publication(f, "transcript", "streaming_transcription", a.job_id, a.attempt_id),
        ]


def test_e10_summaries(tmp_path: Path) -> None:
    """GS09A-E-10: a summarization job and create_summary."""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        a = w.attempt("summarization")
        s1 = w.content.publish_summary(
            w.jobs, a, S, c1, [Claim("x", ("a",))], expected_transcript=c1
        )
        s2 = w.content.create_summary(S, c1, [Claim("y", ("a",))], expected_summary=other_id())
        assert w.content.event_log(S)[1:] == [
            publication(s1, "summary", "summarization", a.job_id, a.attempt_id),
            publication(s2, "summary", "direct"),
        ]
        assert_no_secret(w, w.content.event_log(S), w.content.content_pointers(S))


def test_e11_diarization_from_an_edit(tmp_path: Path) -> None:
    """GS09A-E-11: kind edited with a Job link is classified by the Job."""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        e1 = w.content.edit_segment(S, c1, "a", "edited", expected_active=c1)
        d = w.attempt("diarization")
        d1 = w.publish(d, kind="edited", parent=e1, expected_active=e1)
        assert w.content.event_log(S)[-1] == publication(
            d1, "transcript", "diarization", d.job_id, d.attempt_id
        )


def test_e12_new_edit_body(tmp_path: Path) -> None:
    """GS09A-E-12: a hand body carrying edited_segment_id and no link."""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        revision = other_id()
        raw_revision(
            w,
            {
                "schema_version": 1,
                "revision_id": revision,
                "session_id": S,
                "kind": "edited",
                "segments": [
                    {
                        "segment_id": "a",
                        "start_ms": 0,
                        "end_ms": 10,
                        "text": "edited",
                        "speaker": None,
                        "provenance": "user_assertion",
                        "track_id": None,
                        "timing_quality": "unverified",
                    }
                ],
                "parent_revision_id": c1,
                "complete": True,
                "coverage": {
                    "schema_version": 1,
                    "planned": ["a"],
                    "completed": ["a"],
                    "failed": [],
                    "missing": [],
                },
                "audio_revision_id": None,
                "edited_segment_id": "a",
            },
        )
        assert w.content.event_log(S)[-1] == publication(revision, "transcript", "user")


def test_e13_job_read_failure_is_a_closed_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09A-E-13: one link query fails with a SQLite error that is not 'no such table'."""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        w.publish(a, complete=False)
        w.publish(a)
        real = jobs_module._origin_rows

        def failing(connection: Any, sql: str, parameters: Any) -> Any:
            if "job_checkpoints" in sql:
                raise sqlite3.DatabaseError("database disk image is malformed")
            return real(connection, sql, parameters)

        monkeypatch.setattr(jobs_module, "_origin_rows", failing)
        for read in (w.content.event_log, w.content.content_pointers):
            with pytest.raises(ValidationError) as caught:
                read(S)
            assert caught.value.args == ("JOB_ORIGIN_UNAVAILABLE",)


# --- J0 link read (6) ----------------------------------------------------------------------


def origins(w: World, ids: list[str]) -> tuple[bool, dict]:
    with closing(w.raw()) as db:
        return jobs_module.content_origins(db, ids)


def test_j0_01_attempt_link(tmp_path: Path) -> None:
    """GS09A-J0-01"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        assert origins(w, [r1]) == (
            True,
            {r1: (a.job_id, a.attempt_id, "transcription", "attempts")},
        )


def test_j0_02_checkpoint_link(tmp_path: Path) -> None:
    """GS09A-J0-02"""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        p1 = w.publish(a, complete=False)
        assert origins(w, [p1]) == (
            True,
            {p1: (a.job_id, a.attempt_id, "transcription", "job_checkpoints")},
        )


def test_j0_03_no_link(tmp_path: Path) -> None:
    """GS09A-J0-03"""
    with world(tmp_path) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        assert origins(w, [c1]) == (True, {})


def test_j0_04_no_jobs_table(tmp_path: Path) -> None:
    """GS09A-J0-04"""
    with world(tmp_path, jobs=False) as w:
        c1 = w.content.create_transcript(S, SEGMENTS)
        assert origins(w, [c1]) == (False, {})


def test_j0_05_no_checkpoint_table(tmp_path: Path) -> None:
    """GS09A-J0-05: a real Library that only published complete results."""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        r1 = w.publish(a)
        e1 = old_edit_row(w, r1)  # an old edit row by hand (A-7)
        with closing(w.raw()) as db:
            names = {
                row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            events = db.execute(
                "SELECT COUNT(*) FROM content_events WHERE revision_id=?", (e1,)
            ).fetchone()[0]
        assert "jobs" in names and "job_checkpoints" not in names
        assert events == 1  # A-12: the hand row writes its content_events row
        assert origins(w, [r1, e1]) == (
            True,
            {r1: (a.job_id, a.attempt_id, "transcription", "attempts")},
        )
        assert w.content.event_log(S)[-1] == publication(e1, "transcript", "user_or_direct")


def test_j0_06_dangling_links_and_an_unknown_kind(tmp_path: Path) -> None:
    """GS09A-J0-06: FK-off raw links; only those three revisions are unknown."""
    with world(tmp_path) as w:
        a = w.attempt("transcription")
        real = w.publish(a, complete=False)  # creates job_checkpoints
        good = w.publish(a)
        dangling_attempt = w.content.create_transcript(S, SEGMENTS, expected_active=other_id())
        dangling_checkpoint = w.content.create_transcript(S, SEGMENTS, expected_active=other_id())
        future = w.content.create_transcript(S, SEGMENTS, expected_active=other_id())
        with closing(w.raw()) as db:
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute(
                "INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?)",
                ("att-ghost", "job-ghost", 1, "SUCCEEDED", 1, "x", dangling_attempt, None),
            )
            db.execute(
                "INSERT INTO job_checkpoints VALUES(?,?,?)",
                ("job-ghost-2", "att-ghost-2", dangling_checkpoint),
            )
            db.execute(
                "INSERT INTO jobs(job_id,kind,input_key,state) VALUES(?,?,?,?)",
                ("job-future", "future_kind", "k", "SUCCEEDED"),
            )
            db.execute(
                "INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?)",
                ("att-future", "job-future", 1, "SUCCEEDED", 1, "x", future, None),
            )
            db.commit()
        present, links = origins(w, [real, good, dangling_attempt, dangling_checkpoint, future])
        assert present is True
        assert links == {
            real: (a.job_id, a.attempt_id, "transcription", "job_checkpoints"),
            good: (a.job_id, a.attempt_id, "transcription", "attempts"),
            dangling_attempt: "unknown",
            dangling_checkpoint: "unknown",
            future: "unknown",
        }
        log = {e["revision_id"]: e["origin"] for e in w.content.event_log(S)}
        assert (log[dangling_attempt], log[dangling_checkpoint], log[future]) == ("unknown",) * 3
        assert (log[real], log[good]) == ("transcription", "transcription")
        latest = w.content.content_pointers(S)["machine_latest_transcript"]
        assert latest == pointer(good, a.job_id, ["a"])
        assert_no_secret(w, links, w.content.event_log(S))


# --- X compatibility (4) -------------------------------------------------------------------


def test_x01_old_body_reads(tmp_path: Path) -> None:
    """GS09A-X-01: a body without kind/coverage/audio keys reads as today (kind default)."""
    with world(tmp_path) as w:
        revision = other_id()
        body = {
            "schema_version": 1,
            "revision_id": revision,
            "session_id": S,
            "segments": [
                {
                    "segment_id": "a",
                    "start_ms": 0,
                    "end_ms": 10,
                    "text": "old",
                    "speaker": None,
                    "provenance": "audio",
                    "track_id": None,
                    "timing_quality": "model",
                }
            ],
            "parent_revision_id": None,
            "complete": True,
        }
        raw_revision(w, body)
        encoded = hand_encode(body)
        assert w.content.transcript(revision) == {
            **body,
            "revision_type": "transcript",
            "kind": "transcript",
            "content_hash": hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
        }


def test_x02_stale_keeps_its_meaning(tmp_path: Path) -> None:
    """GS09A-X-02"""
    with world(tmp_path) as w:
        t1 = w.content.create_transcript(S, SEGMENTS)
        s1 = w.content.create_summary(S, t1, [Claim("x", ("a",))], expected_transcript=t1)
        assert w.content.summary(s1)["stale"] is False
        w.content.create_transcript(S, SEGMENTS, expected_active=t1)
        assert w.content.summary(s1)["stale"] is True
        listed = [v for v in w.content.list_revisions(S) if v["revision_id"] == s1]
        assert listed[0]["stale"] is True


def test_x03_current_iff_summary_is_current(tmp_path: Path) -> None:
    """GS09A-X-03: over the 15 F configurations, CURRENT holds exactly when
    summary_is_current is true for the selection snapshot."""
    seen = []
    for t, k in F_ROWS:
        with world(tmp_path / f"{t}-{k}") as w:
            summary = freshness_world(w, t, k)
            value = w.content.summary(summary)
            expected = SummarySelectionExpectation.from_state(w.content.selection_state(S))
            seen.append(
                ((t, k), value["freshness"] == "CURRENT", summary_is_current(value, expected))
            )
    assert [row for row in seen if row[1] != row[2]] == []
    assert [row[0] for row in seen if row[1]] == [("match", "equal")]


def test_x04_list_and_summary_agree(tmp_path: Path) -> None:
    """GS09A-X-04"""
    with world(tmp_path) as w:
        t1 = w.content.create_transcript(S, SEGMENTS)
        s1 = w.content.create_summary(S, t1, [Claim("x", ("a",))], expected_transcript=t1)
        s2 = w.content.publish_summary(
            w.jobs,
            w.attempt("summarization"),
            S,
            t1,
            [Claim("y", ("a",))],
            expected_transcript=t1,
            expected_summary=s1,
            settings_key="K1",
        )
        w.content.request_summary_settings(S, "K2")
        listed = {v["revision_id"]: v for v in w.content.list_revisions(S, "summary")}
        for revision in (s1, s2):
            single = w.content.summary(revision)
            pair = (single["freshness"], single["freshness_reason"])
            assert pair == (listed[revision]["freshness"], listed[revision]["freshness_reason"])
        assert (listed[s2]["freshness"], listed[s2]["freshness_reason"]) == ("OUTDATED", "SETTINGS")
