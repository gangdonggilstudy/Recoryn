"""FIX-R15 (root, D05): L21 named subtraces for the query-only error/fallback branches.

No new test ID or denominator: the subtraces run inside the existing L21 node,
like the R13 query-only subtraces. Fences are explicit negative-stamp injections
(``_sql_fenced.add``), never a fake native COMMIT/ACK.
"""
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "tests/unit/test_library_db_lanes.py"
text = path.read_bytes().decode("utf8")
assert "\r" not in text

CALL_OLD = """            for mode in ("read", "stamp-once", "stamp-budget", "deleted", "tmp", "bad-row"):
                _r13_query_only_case(tmp_path, monkeypatch, mode)
"""
CALL_NEW = """            for mode in ("read", "stamp-once", "stamp-budget", "deleted", "tmp", "bad-row"):
                _r13_query_only_case(tmp_path, monkeypatch, mode)
            _r15_query_only_branches(tmp_path, monkeypatch)
"""
assert text.count(CALL_OLD) == 1
text = text.replace(CALL_OLD, CALL_NEW)

HELPER = '''

def _r15_query_only_branches(tmp_path, monkeypatch):
    """L21: query-only refusal/fallback branches with explicit fence injection.

    Hand values: create_session gives CREATED/0; no chunks; the unfenced Library
    is the differential oracle for original validation errors.
    """
    from recoryn.domain import StateConflict, ValidationError

    folder = tmp_path / "r15-query-only-branches"
    folder.mkdir()
    rows = []
    hand = ("CREATED", 0)
    unavailable = ("DELETION_HISTORY_UNAVAILABLE",)
    busy = ("SESSION_OPERATION_IN_PROGRESS",)
    with Library(folder / "plain") as plain, Library(folder / "library") as library:
        for value in (plain, library):
            value.create_session("old")
            value.create_session("other")
        fences = library._sql_fenced

        def state(sid="old"):
            value = library.get_session(sid)
            return (value.state.value, value.state_version)

        def unfence(sid="old"):
            if sid in fences:
                assert fences.discard_when(sid, fences.version(sid))
            assert sid not in fences

        def outcome(call):
            try:
                return ("RETURN", call())
            except BaseException as error:  # differential oracle records the actual error
                return ("RAISE", type(error).__name__, error.args)

        # 1. Non-string id with a fence: the original public validation decides.
        fences.add("old")
        stamp = fences.version("old")
        for name in ("get_session", "chunks"):
            actual = outcome(lambda name=name: getattr(library, name)(123))
            assert actual[0] == "RAISE"
            assert actual == outcome(lambda name=name: getattr(plain, name)(123))
            rows.append({"case": "invalid-id-" + name, "actual": actual})
        assert fences.version("old") == stamp

        # 2. Fenced page with a stale expected catalog version keeps the public literal.
        catalog = library.sessions_page()["catalog_version"]
        with pytest.raises(StateConflict) as stale:
            library.sessions_page(expected_catalog_version=catalog + 1)
        assert stale.value.args == ("STALE_SESSION_VERSION",)
        assert fences.version("old") == stamp
        rows.append({"case": "stale-page", "args": stale.value.args})

        # 3. A fenced unknown id has no committed row: KeyError, fence kept.
        fences.add("ghost")
        for name in ("get_session", "chunks"):
            with pytest.raises(KeyError):
                getattr(library, name)("ghost")
        unfence("ghost")
        rows.append({"case": "ghost", "error": "KeyError"})

        # 4. Deadline reached after a stable after-cut: refuse, fence kept.
        clock, calls = [1000.0], []
        real_cut = library._query_only_cut

        def late_cut(targets, *, page, real_cut=real_cut, clock=clock, calls=calls):
            result = real_cut(targets, page=page)
            calls.append(targets)
            if len(calls) == 2:
                clock[0] = 1001.0
            return result

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", lambda clock=clock: clock[0])
            local.setattr(library, "_query_only_cut", late_cut)
            with pytest.raises(StateConflict) as late:
                library.get_session("old")
        assert late.value.args == busy and len(calls) == 2
        assert fences.version("old") == stamp
        rows.append({"case": "deadline-after-stable-cut", "args": late.value.args})

        # 5. The fence disappears between cuts: the proof yields to the original read.
        removed = []

        def clearing_cut(targets, *, page, real_cut=real_cut, removed=removed):
            result = real_cut(targets, page=page)
            if not removed:
                removed.append(fences.discard_when("old", fences.version("old")))
            return result

        with monkeypatch.context() as local:
            local.setattr(library, "_query_only_cut", clearing_cut)
            assert state() == hand
        assert removed == [True] and "old" not in fences
        rows.append({"case": "fence-cleared-between-cuts", "result": list(hand)})

        # 6. Fallbacks around the original get_session/chunks queries (fence absent first).
        expected = {"get_session": hand, "chunks": []}
        for name, query in (("get_session", "_get_session_query"), ("chunks", "_chunks_query")):
            real = getattr(library, query)

            def shown(value, name=name):
                if name == "get_session":
                    return (value.state.value, value.state_version)
                return [item.to_dict() for item in value]

            for mode in ("fence-after-query", "conflict-then-fence", "conflict", "other"):
                unfence()
                raised = StateConflict(busy[0] if mode != "other" else "R15-hand-other")

                def wrapped(sid, real=real, mode=mode, raised=raised):
                    if mode == "fence-after-query":
                        value = real(sid)
                        fences.add(sid)
                        return value
                    if mode == "conflict-then-fence":
                        fences.add(sid)
                    raise raised

                with monkeypatch.context() as local:
                    local.setattr(library, query, wrapped)
                    if mode in ("fence-after-query", "conflict-then-fence"):
                        assert shown(getattr(library, name)("old")) == expected[name]
                        assert fences.version("old") > 0
                    else:
                        with pytest.raises(StateConflict) as again:
                            getattr(library, name)("old")
                        assert again.value is raised and "old" not in fences
                rows.append({"case": name + "-" + mode, "fence_after": fences.version("old")})

        # 7. A fence published during the original page read: the page proof answers.
        unfence()
        baseline = library.sessions_page()
        real_require = library._require_history
        added = []

        def require(real_require=real_require, added=added):
            result = real_require()
            if not added:
                fences.add("old")
                added.append(True)
            return result

        with monkeypatch.context() as local:
            local.setattr(library, "_require_history", require)
            page = library.sessions_page()
        assert added == [True] and fences.version("old") > 0
        listed = [(value.session_id, value.state.value, value.state_version) for value in page["sessions"]]
        assert listed == [("old", "CREATED", 0), ("other", "CREATED", 0)]
        assert page["catalog_version"] == baseline["catalog_version"] and page["next"] is None
        rows.append({"case": "page-fence-after-query", "sessions": listed})

        # 8-10. Committed facts the proof refuses (actual on-disk values, restored after).
        stamp = fences.version("old")
        native = sqlite3.connect(library.db_path, isolation_level=None, timeout=5)
        try:
            native.execute("PRAGMA user_version=2").close()
            with pytest.raises(ValidationError) as schema:
                library.get_session("old")
            native.execute("PRAGMA user_version=1").close()
            assert schema.value.args == ("Unsupported library schema",)
            rows.append({"case": "schema", "args": schema.value.args})

            meta = native.execute(
                "SELECT * FROM storage_catalog_meta WHERE singleton=1"
            ).fetchone()
            native.execute("DELETE FROM storage_catalog_meta WHERE singleton=1").close()
            missing = outcome(library.sessions_page)
            placeholders = ",".join("?" for _ in meta)
            native.execute(
                "INSERT INTO storage_catalog_meta VALUES (" + placeholders + ")", meta
            ).close()
            assert missing == ("RAISE", "ValidationError", unavailable)
            rows.append({"case": "catalog-meta-missing", "actual": missing})

            native.execute(
                "INSERT INTO deleted_sessions(session_id,generation,status) VALUES('old',1,'R15')"
            ).close()
            session_error = outcome(lambda: library.get_session("old"))
            page_error = outcome(library.sessions_page)
            native.execute("DELETE FROM deleted_sessions WHERE session_id='old'").close()
            assert session_error == ("RAISE", "ValidationError", unavailable)
            assert page_error == ("RAISE", "ValidationError", ("Unsupported deletion status",))
            rows.append(
                {"case": "deletion-status", "session": session_error, "page": page_error}
            )
        finally:
            native.close()
        assert fences.version("old") == stamp
        assert state() == hand and state("other") == hand
        unfence()
        assert state() == hand
    (tmp_path / "L21-R15-query-only-branches.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
'''
text = text.rstrip("\n") + "\n" + HELPER
path.write_bytes(text.encode("utf8"))
print("applied")
