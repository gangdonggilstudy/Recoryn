"""GS-P11b: one coalesced session-page reader for the desktop list.

This module creates no worker, pool or parser. The GUI runs ``execute`` on its existing
serial inventory executor and reports the outcome back on its own thread. A page is
``Library.sessions_page``: a keyset page of at most 128 rows whose cost does not depend
on the deletion history size. A failed read never turns the last rows into an empty,
confirmed list; a late or superseded read is never applied.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from recoryn.domain import Session, StateConflict, ValidationError

PAGE_LIMIT = 128
HISTORY_UNAVAILABLE = "DELETION_HISTORY_UNAVAILABLE"
STALE = "STALE_SESSION_VERSION"
# A walk restarts from the first page when the catalog changed between two pages; the
# first page itself cannot be stale, so a stale walk ends after this many tries.
WALK_ATTEMPTS = 3

Kind = Literal["refresh", "next", "previous"]
Status = Literal["LOADING", "READY", "HISTORY_UNAVAILABLE", "FAILED"]


class PageSource(Protocol):
    def sessions_page(
        self,
        *,
        cursor: str | None = None,
        limit: int = 128,
        expected_catalog_version: int | None = None,
    ) -> dict[str, Any]: ...


@dataclass(frozen=True)
class PageRequest:
    generation: int
    kind: Kind
    index: int  # the page to show
    cursor: str | None  # a direct read of that page; None for a refresh walk
    anchor: str | None  # refresh: show the page that holds this session id
    cursors: tuple[str | None, ...]  # known cursors of pages 0..index-1 at request time


@dataclass(frozen=True)
class PageOutcome:
    status: Literal["READY", "HISTORY_UNAVAILABLE", "FAILED"]
    rows: tuple[Session, ...] = ()
    index: int = 0
    cursors: tuple[str | None, ...] = (None,)  # the cursor that read each page 0..index
    next: str | None = None
    version: int | None = None
    code: str | None = None


def _code(error: BaseException) -> str | None:
    if len(error.args) == 1 and isinstance(error.args[0], str):
        return error.args[0]
    return None


class SessionPageView:
    """GUI-thread state: one read in flight, at most the newest request waiting."""

    def __init__(self, source: PageSource, *, limit: int = PAGE_LIMIT) -> None:
        if type(limit) is not int or not 1 <= limit <= PAGE_LIMIT:
            raise ValueError("page limit")
        self.source = source
        self.limit = limit
        self.generation = 0
        self.closed = False
        self.inflight: PageRequest | None = None
        self._pending: PageRequest | None = None
        self.rows: tuple[Session, ...] = ()
        self.index = 0
        self._cursors: tuple[str | None, ...] = (None,)
        self._next: str | None = None
        self.version: int | None = None
        self.status: Status = "LOADING"
        self.code: str | None = None
        self.confirmed = False

    # -- GUI thread ----------------------------------------------------------------------

    @property
    def loading(self) -> bool:
        return self.inflight is not None or self._pending is not None

    @property
    def has_next(self) -> bool:
        return self._next is not None

    @property
    def has_previous(self) -> bool:
        return self.index > 0

    def refresh(self, anchor: str | None = None) -> PageRequest | None:
        return self._request("refresh", self.index, None, anchor)

    def next_page(self) -> PageRequest | None:
        if self._next is None:
            return None
        return self._request("next", self.index + 1, self._next, None)

    def previous_page(self) -> PageRequest | None:
        if self.index == 0:
            return None
        return self._request("previous", self.index - 1, self._cursors[self.index - 1], None)

    def invalidate(self) -> None:
        """The deletion-history authority was replaced: no earlier read may apply."""
        self.generation += 1
        self._pending = None
        self.status = "LOADING"
        self.confirmed = False

    def unavailable(self) -> None:
        """The history check ended without authority; the shown rows stay, unconfirmed."""
        self.status = "HISTORY_UNAVAILABLE"
        self.code = HISTORY_UNAVAILABLE
        self.confirmed = False

    def close(self) -> None:
        self.closed = True
        self.generation += 1
        self._pending = None

    def completed(
        self, request: PageRequest, outcome: PageOutcome | None
    ) -> tuple[bool, PageRequest | None]:
        """Apply the outcome if it is still the newest request; return the next request.

        ``None`` is a read that raised past ``execute`` (the executor's own failure)."""
        if self.inflight is request:
            self.inflight = None
        applied = False
        if not self.closed and request.generation == self.generation:
            self._apply(outcome if outcome is not None else PageOutcome("FAILED"))
            applied = True
        following = None
        if not self.closed and self.inflight is None and self._pending is not None:
            following, self._pending = self._pending, None
            self.inflight = following
        return applied, following

    def _request(
        self, kind: Kind, index: int, cursor: str | None, anchor: str | None
    ) -> PageRequest | None:
        if self.closed:
            return None
        self.generation += 1
        request = PageRequest(self.generation, kind, index, cursor, anchor, self._cursors)
        if self.inflight is not None:
            self._pending = request  # only the newest waiting request remains
            return None
        self.inflight = request
        return request

    def _apply(self, outcome: PageOutcome) -> None:
        self.code = outcome.code
        if outcome.status == "READY":
            self.rows = outcome.rows
            self.index = outcome.index
            self._cursors = outcome.cursors
            self._next = outcome.next
            self.version = outcome.version
            self.status = "READY"
            self.confirmed = True
        else:
            # The last rows stay on screen, marked unconfirmed; never an empty success.
            self.status = outcome.status
            self.confirmed = False

    # -- worker --------------------------------------------------------------------------

    def execute(self, request: PageRequest) -> PageOutcome:
        """Read on the caller's worker. Uses the request only, never the view's state."""
        try:
            if request.kind != "refresh" and (request.cursor is not None or request.index == 0):
                try:
                    page = self.source.sessions_page(cursor=request.cursor, limit=self.limit)
                    cursors = request.cursors[: request.index] + (request.cursor,)
                    return self._ok(page, request.index, cursors)
                except StateConflict as error:
                    if _code(error) != STALE:
                        raise
            return self._walk(request)
        except (ValidationError, StateConflict) as error:
            code = _code(error)
            if code == HISTORY_UNAVAILABLE:
                return PageOutcome("HISTORY_UNAVAILABLE", code=code)
            return PageOutcome("FAILED", code=code if code == STALE else "STATE_CONFLICT")
        except (OSError, sqlite3.Error, KeyError, ValueError):
            return PageOutcome("FAILED", code="STORAGE_ERROR")

    def _walk(self, request: PageRequest) -> PageOutcome:
        for _ in range(WALK_ATTEMPTS):
            cursors: list[str | None] = [None]
            cursor: str | None = None
            version: int | None = None
            index = 0
            try:
                while True:
                    page = self.source.sessions_page(
                        cursor=cursor, limit=self.limit, expected_catalog_version=version
                    )
                    version = page["catalog_version"]
                    following = page["next"]
                    if following is None or self._reached(request, page["sessions"], index):
                        return self._ok(page, index, tuple(cursors))
                    cursor = following
                    cursors.append(cursor)
                    index += 1
            except StateConflict as error:
                if _code(error) != STALE:
                    raise
        return PageOutcome("FAILED", code=STALE)

    @staticmethod
    def _reached(request: PageRequest, rows: list[Session], index: int) -> bool:
        if request.anchor is not None:
            # Keyset order is session_id order: the anchor's page is the first page with
            # a row at or after it (or the last page if it is gone).
            return any(row.session_id >= request.anchor for row in rows)
        return index >= request.index

    @staticmethod
    def _ok(page: dict[str, Any], index: int, cursors: tuple[str | None, ...]) -> PageOutcome:
        return PageOutcome(
            "READY",
            rows=tuple(page["sessions"]),
            index=index,
            cursors=cursors,
            next=page["next"],
            version=page["catalog_version"],
        )
