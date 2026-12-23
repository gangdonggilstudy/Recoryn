

def _d28_replay_c04(native):
    # Frozen 30703fe src/recoryn/security/consent.py (blob be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc):
    # lines 65-77 executescript text and lines 78-85 conditional ALTER, replayed as literals.
    # Its INSERT (lines 86-89) writes data, not schema, and is omitted. CI cannot regenerate
    # these from history (shallow checkout), so the literals are the source.
    native.executescript(_D28_HAND["C04_SCRIPT"])
    cursor = native.execute(_D28_HAND["C04_COLUMNS_SQL"])
    try:
        columns = {row[1] for row in cursor.fetchall()}
    finally:
        cursor.close()
    altered = "expires" not in columns
    if altered:
        native.execute(_D28_HAND["C04_ALTER"]).close()
    return altered


def _d28_database(tmp_path, label):
    if label in _D28_SECURITY12_LABELS:
        return _d26_database(tmp_path)
    path = tmp_path / "g1u.sqlite"
    assert not path.exists()
    return path, {
        "constructor_calls": {"ConsentStore": 0, "CostLedger": 0, "Library": 0},
        "closed": True,
        "fresh_file": True,
    }


_D28_SECURITY12_LABELS = frozenset(
    {
        "cons2-gr",
        "cons2-gr-shape-gr",
        "cost1-gr",
        "cost2-gr",
        "t-gr-cost2",
        "cons2-no-meta-gr",
        "current-s-cons-gr",
        "quota-R",
        "quota-R-1",
        "quota-T",
        "quota-T-1",
    }
)


def _d28_prepare(native, row):
    identifier, family, origin, profile, label, version, expected, first = row
    config = _D28_HAND["configs24"][identifier]
    desired = {tuple(o) for o in config["logical"]}
    fk = native.execute("PRAGMA foreign_keys").fetchone()[0]
    native.execute("PRAGMA foreign_keys=OFF").close()
    replay = {"altered": None}
    if label in _D28_SECURITY12_LABELS:
        full = {tuple(obj) for c in _D26_HAND["components"] for obj in c[3]}
        original = _d24_schema_rows(native)
        assert {(name, r[0]) for name, r in original.items() if not name.startswith("sqlite_")} == full
        table_order = (
            "security_cost_usage_events",
            "security_cost_requests_v2",
            "security_cost_accounts_v2",
            "security_cost_meta_v2",
            "security_cost_requests",
            "security_cost_accounts",
            "security_cost_meta",
            "security_grants_v2",
            "security_local_endpoints",
            "security_sessions",
            "security_execution",
            "security_consent_meta",
        )
        for name in sorted(
            (name for name, kind in full - desired if kind == "table"), key=table_order.index
        ):
            native.execute('DROP TABLE "' + name + '"').close()
        if label == "current-s-cons-gr":
            native.executescript(_DDL["g09.management"])
            native.executemany(
                "INSERT INTO recoryn_schema_components VALUES(?,?,?,?)",
                _D28_HAND["registry_F2_S_CONS"],
            ).close()
            native.execute(
                "INSERT INTO recoryn_maintenance VALUES(?,?,?,?,?,?)", _D28_HAND["pointer_normal"]
            ).close()
        replay["altered"] = _d28_replay_c04(native)
        assert replay["altered"] is False  # the existing CONS2 endpoint table already has expires
    else:
        assert not _d24_schema_rows(native)
        if label == "library-c04":
            native.executescript(_DDL["library.core"])
        replay["altered"] = _d28_replay_c04(native)
        assert replay["altered"] is True  # the C04 endpoint table is created without expires
        if label == "c04-untyped":
            native.execute('DROP TABLE "security_grants"').close()
            native.execute(_D28_HAND["UNTYPED_GR_DDL"]).close()
        if label == "c05":
            native.executescript(_D28_HAND["C05_LEDGER_SCRIPT"])
        if label == "gr-only":
            for name in ("security_execution", "security_sessions", "security_local_endpoints"):
                native.execute('DROP TABLE "' + name + '"').close()
    reconstruction = None
    if config["shape_change"] is not None:
        table, before, after, _component = config["shape_change"]
        before_map = _d24_schema_rows(native)
        assert before_map[table][3].count(before) == 1
        changed = before_map[table][3].replace(before, after, 1)
        related = [
            r
            for r in before_map.values()
            if r[2] == table and r[0] in {"trigger", "index"} and r[3] is not None
        ]
        assert not related
        cursor = native.execute('SELECT count(*) FROM "' + table + '"')
        try:
            assert cursor.fetchone()[0] == 0
        finally:
            cursor.close()
        native.execute('DROP TABLE "' + table + '"').close()
        native.execute(changed).close()
        expected_map = dict(before_map)
        expected_map[table] = (*before_map[table][:3], changed)
        assert _d24_schema_rows(native) == expected_map, "D28_EXACT_SINGLE_COLUMN_SQL_CHANGE"
        reconstruction = {"table": table, "before": before, "after": after, "match1": True}
    native.execute("PRAGMA foreign_keys=" + str(fk)).close()
    assert native.execute("PRAGMA foreign_keys").fetchone()[0] == fk
    native.execute("PRAGMA user_version=" + str(version)).close()
    after_map = _d24_schema_rows(native)
    logical = sorted(
        (name, r[0]) for name, r in after_map.items() if not name.startswith("sqlite_")
    )
    assert logical == sorted(desired), "D28_PREPARED_LOGICAL"
    assert not any(
        n.startswith("sqlite_") and not n.startswith("sqlite_autoindex_") for n in after_map
    )
    return {
        "logical": logical,
        "engine_names": sorted(n for n in after_map if n.startswith("sqlite_")),
        "replay_C04_altered_endpoints": replay["altered"],
        "reconstruction": reconstruction,
        "FK_restored": fk,
        "user_version_caller_synthetic": version != 0,
    }


@pytest.mark.parametrize("row", _D28_CASES, ids=[r[0] for r in _D28_CASES])
def test_private_legacy_g1u(row, monkeypatch, request, tmp_path):
    identifier, family, origin, profile, label, version, expected, first = row
    database, constructors = _d28_database(tmp_path, label)
    state = {
        "phase": "entry",
        "case_label": label,
        "d25_label": label,
        "label": "",
        "E": None,
        "close_error": sqlite3.OperationalError("D28_CLOSE"),
        "executed": [],
        "prefix": [],
        "cursors": [],
        "stamps": {},
        "raised": [],
        "reads": [],
        "validations": [],
        "inventories": [],
        "legacy_shapes": [],
        "d22_calls": 0,
    }
    native = sqlite3.connect(database, isolation_level=None)
    io_events, writes = [], []
    log = {"ID": identifier, "family": family, "N_P": origin, "constructors": constructors}
    try:
        log["preparation"] = _d28_prepare(native, row)
        native.row_factory, native.text_factory = sqlite3.Row, str
        native.execute("BEGIN").close()
        changes = native.total_changes
        connection = _D23Connection(native, state)
        budgets = [s._InventoryReadBudget(1000000, 1000000) for _ in range(5)]
        q = _D28_HAND["quota"]
        if family == "QUOTA":
            budgets[2] = s._InventoryReadBudget(
                *{
                    "quota-R": (q["R"], 1000000),
                    "quota-R-1": (q["R"] - 1, 1000000),
                    "quota-T": (1000000, q["T"]),
                    "quota-T-1": (1000000, q["T"] - 1),
                }[label]
            )
        real_valid, real_response, real_read = (
            s._inventory_budget_valid,
            s._inventory_response,
            s._inventory_read_rows,
        )
        real_d22, real_inventory, real_shape = (
            s._inspect_schema_facts,
            s._collect_supplied_inventory,
            s._component_shape_wire_read,
        )
        real_registry = s._collect_registry_facts

        def record(fn, *args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except Exception as actual:
                state["raised"].append(actual)
                raise

        def registry(*args, **kwargs):
            return record(real_registry, *args, **kwargs)

        def valid(value):
            state["validations"].append(value)
            return record(real_valid, value)

        def read(c, sql, header, b, usage):
            if state["phase"] == "legacy":
                state["phase"] = "version"
            event = {"phase": state["phase"], "sql": sql, "before": list(usage), "usage_ref": usage}
            state["reads"].append(event)
            try:
                answer = record(real_read, c, sql, header, b, usage)
                event["rows"] = len(answer[1])
                event["header_UTF8"] = sum(len(v.encode("utf8")) for v in answer[0])
                event["cell_UTF8"] = sum(
                    len(v.encode("utf8")) for r in answer[1] for v in r if type(v) is str
                )
                return answer
            finally:
                event["after"] = list(usage)

        def d22(*args):
            state["d22_calls"] += 1
            assert args[0] is connection and all(
                a is b for a, b in zip(args[1:], budgets[:4], strict=True)
            )
            state["phase"] = "d22"
            try:
                answer = record(real_d22, *args)
                state["d22_result"] = answer
                assert answer is None
                return answer
            finally:
                state["phase"] = "legacy"

        def inventory(*args):
            phase = "d22" if state["phase"] == "d22" else "inventory2"
            state["phase"] = phase
            event = {"phase": phase}
            state["inventories"].append(event)
            try:
                answer = record(real_inventory, *args)
                event["projected"] = answer is not None
                event["logical"] = None if answer is None else answer.logical_objects
                event["candidate"] = (
                    None
                    if answer is None or answer.profile_candidate is None
                    else answer.profile_candidate.profile_id
                )
                return answer
            finally:
                state["phase"] = "d22" if phase == "d22" else "legacy"

        def shape(c, model, **kwargs):
            previous_phase = state["phase"]
            assert previous_phase != "d22"
            state["phase"], state["stamps"]["shape"] = "shape", 0
            event = {"component": model["component"], "phase": "shape"}
            state["legacy_shapes"].append(event)
            try:
                wire = record(real_shape, c, model, **kwargs)
                event["fingerprint"] = "recoryn-shape-v1:" + hashlib.sha256(wire).hexdigest()
                return wire
            finally:
                state["phase"] = previous_phase

        forbidden = {
            sqlite3.SQLITE_INSERT,
            sqlite3.SQLITE_UPDATE,
            sqlite3.SQLITE_DELETE,
            sqlite3.SQLITE_CREATE_TABLE,
            sqlite3.SQLITE_CREATE_INDEX,
            sqlite3.SQLITE_CREATE_TRIGGER,
            sqlite3.SQLITE_CREATE_VIEW,
            sqlite3.SQLITE_DROP_TABLE,
            sqlite3.SQLITE_DROP_INDEX,
            sqlite3.SQLITE_DROP_TRIGGER,
            sqlite3.SQLITE_DROP_VIEW,
            sqlite3.SQLITE_ALTER_TABLE,
            sqlite3.SQLITE_TRANSACTION,
            sqlite3.SQLITE_SAVEPOINT,
            sqlite3.SQLITE_ATTACH,
            sqlite3.SQLITE_DETACH,
        }

        def authorize(action, a, b, db, source):
            if action in forbidden or (
                action == sqlite3.SQLITE_PRAGMA
                and a in {"user_version", "freelist_count"}
                and b is not None
            ):
                writes.append((action, a, b))
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        native.set_authorizer(authorize)
        with monkeypatch.context() as patch:
            patch.setattr(s, "_inventory_budget_valid", valid)
            patch.setattr(s, "_inventory_response", lambda value: record(real_response, value))
            patch.setattr(s, "_inventory_read_rows", read)
            patch.setattr(s, "_inspect_schema_facts", d22)
            patch.setattr(s, "_collect_registry_facts", registry)
            patch.setattr(s, "_collect_supplied_inventory", inventory)
            patch.setattr(s, "_component_shape_wire_read", shape)
            with _management_no_io(io_events):
                result, error = _wire_capture(
                    lambda: s._inspect_schema_with_legacy_jobs(connection, *budgets)
                )
        for phase in ("d22", "inventory2", "shape", "version"):
            assert [sql for part, sql in state["executed"] if part == phase] == _D28_HAND[
                "prefix24"
            ][identifier][phase], "D28_HAND_PHASE_PREFIX:" + phase
        assert state["d22_calls"] == 1 and state["d22_result"] is None
        assert all(a is b for a, b in zip(state["validations"][:5], budgets, strict=True))
        if expected == "NONE":
            assert result is error is None
        else:
            assert (
                error is None
                and type(result) is s._SchemaInspectionFacts
                and result.kind == expected
            )
            assert (
                result.reason
                == {
                    "KNOWN_LEGACY": "MIGRATION_REQUIRED",
                    "INVALID": "SCHEMA_COMPONENT_MISMATCH",
                    "UNSUPPORTED": "UNSUPPORTED_SCHEMA",
                    "INDETERMINATE": "SCHEMA_INSPECTION_UNAVAILABLE",
                }[expected]
            )
            if expected == "KNOWN_LEGACY":
                dto = _D28_HAND["dto24"][identifier]
                assert dataclasses.asdict(result) == {
                    **dto,
                    "components": tuple(dto["components"]),
                }
                assert type(result.physical_version) is int and result.physical_version == version
                assert type(result.components) is tuple and all(
                    type(c) is s.ComponentFact for c in result.components
                )
                assert type(result.pointer) is s.AbsentPointer
            else:
                assert (
                    result.physical_version is result.profile_id is result.pointer is None
                    and result.components == ()
                )
            assert not hasattr(result, "__dict__")
            _, frozen = _wire_capture(lambda: setattr(result, "kind", "INVALID"))
            assert type(frozen) is dataclasses.FrozenInstanceError
        if first == "LIMIT":
            actual = state["raised"][-1]
            assert type(actual) is s._InventoryCollectionError and actual.args == ("LIMIT",)
        assert len(state["inventories"]) == 2
        assert all(v["candidate"] is None for v in state["inventories"])
        assert all(v["projected"] == (label != "c04-untyped") for v in state["inventories"])
        for v in state["inventories"]:
            if v["projected"]:
                assert sorted(tuple(o) for o in v["logical"]) == [
                    tuple(o) for o in log["preparation"]["logical"]
                ]
        change = _d28_shape_change(identifier)
        mismatch = None if change is None else change[3]
        fixed = {c[0]: c[2] for c in _D28_HAND["components"]}
        for event in state["legacy_shapes"]:
            if "fingerprint" in event:
                assert (event["fingerprint"] != fixed[event["component"]]) == (
                    event["component"] == mismatch
                )
        if family == "MATCH":
            assert not state["legacy_shapes"]
        else:
            names = _D28_HAND["profiles4"][profile][1]
            stop = names.index(mismatch) + 1 if mismatch else len(names)
            assert [e["component"] for e in state["legacy_shapes"]] == names[:stop]
            assert all("fingerprint" in e for e in state["legacy_shapes"]) == (
                family != "QUOTA" or not label.endswith("-1")
            )
        inventories = [
            e
            for e in state["reads"]
            if e["phase"] in {"d22", "inventory2"} and e["sql"] == "PRAGMA main.schema_version"
        ]
        assert inventories[1]["usage_ref"] is not inventories[-1]["usage_ref"]
        shape_reads = [r for r in state["reads"] if r["phase"] == "shape"]
        if shape_reads:
            assert all(r["usage_ref"] is shape_reads[0]["usage_ref"] for r in shape_reads)
            assert all(
                r["usage_ref"] is not shape_reads[0]["usage_ref"]
                for r in state["reads"]
                if r["phase"] != "shape"
            )
        if family == "QUOTA":
            for event, hand in zip(shape_reads, q["details"], strict=True):
                assert event["sql"] == hand["SQL"]
                if "rows" in event:
                    assert (event["rows"], event["header_UTF8"], event["cell_UTF8"]) == (
                        hand["rows_count"],
                        hand["header_UTF8"],
                        hand["cell_UTF8"],
                    ), "D28_INDEPENDENT_HAND_QUERY_COST"
            assert shape_reads[-1]["after"] == (
                [q["R"] - 1, q["T"]] if label.endswith("-1") else [q["R"], q["T"]]
            ), "D28_INDEPENDENT_CUMULATIVE_QUOTA"
            assert len(shape_reads) == q["queries"]
            if label == "quota-T-1":
                assert not state["cursors"][-1]["fetchmany"]
        assert (
            not io_events
            and not writes
            and native.total_changes == changes
            and native.in_transaction
        )
        assert native.row_factory is sqlite3.Row and native.text_factory is str
        assert all(c["close_attempt"] == 1 and c["closed"] for c in state["cursors"])
        native.execute("SELECT 1 /* D28 caller after */").close()
        log.update(
            phase_SQL={
                phase: [sql for part, sql in state["executed"] if part == phase]
                for phase in ("d22", "inventory2", "shape", "version")
            },
            inventories=state["inventories"],
            legacy_shapes=state["legacy_shapes"],
            result_kind=getattr(result, "kind", None),
            error_type=type(error).__name__ if error else None,
            first_error_type=type(state["raised"][-1]).__name__ if state["raised"] else None,
            first_error_args=state["raised"][-1].args if state["raised"] else None,
            usage=[{k: v for k, v in r.items() if k != "usage_ref"} for r in state["reads"]],
            cursor_count=len(state["cursors"]),
            cursor_close1=True,
            IO_attempts=io_events,
            write_attempts=writes,
        )
    finally:
        for actual in state["raised"]:
            actual.__traceback__ = None
        native.set_authorizer(None)
        native.rollback()
        native.close()
        _, closed = _wire_capture(lambda: native.execute("SELECT 1"))
        assert type(closed) is sqlite3.ProgrammingError
        log["native_closed"] = True
        request.node.user_properties.append(("d28_g1u", json.dumps(log, sort_keys=True)))


def _d28_shape_change(identifier):
    return _D28_HAND["configs24"][identifier]["shape_change"]


def test_private_legacy_g1u_literal_audit(request):
    raw = (Path(__file__).resolve().parents[1] / "fixtures/g09_schema_v1.json").read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "8b3611904a5db6371d2ebef831f7477a9cd8fa2c6b13ad55f0774417911dedbb"
    )
    golden = json.loads(raw)
    components = golden["components"]
    for name, version, fp, objects in _D28_HAND["components"]:
        if name in components:
            assert (
                version == components[name]["model"]["version"]
                and fp == components[name]["expected_fingerprint"]
            )
            assert tuple(map(tuple, objects)) == tuple(
                (o["name"], o["kind"]) for o in components[name]["model"]["objects"]
            )

    def hand_wire(component, objects):
        body = {
            "component": component,
            "format": "recoryn-shape-v1",
            "objects": objects,
            "version": 1,
        }
        return json.dumps(
            body, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        )

    typed = json.loads(json.dumps(golden["legacy_variants"]["G1U"]["model"]["objects"]))
    assert len(typed) == 1 and all(column[1] == "" for column in typed[0]["columns"])
    for column in typed[0]["columns"]:
        column[1] = _D28_HAND["gr_types_30703fe"][column[0]]
    trio = [
        o
        for o in components["security.consent"]["model"]["objects"]
        if o["name"] in _D28_HAND["t_object_names"]
    ]
    hand = {
        "security.consent.legacy": hand_wire("security.consent.legacy", trio),
        "security.grants_legacy": hand_wire("security.grants_legacy", typed),
    }
    assert hand == _D28_HAND["legacy_wires"]
    for name, version, fp, objects in _D28_HAND["components_legacy"]:
        wire = hand[name].encode("utf8")
        assert fp == "recoryn-shape-v1:" + hashlib.sha256(wire).hexdigest()
        assert version == 1 and name not in components
        assert [tuple(o) for o in objects] == [
            (o["name"], o["kind"]) for o in json.loads(hand[name])["objects"]
        ]
    assert {n: len(w.encode("utf8")) for n, w in hand.items()} == {
        "security.consent.legacy": 1047,
        "security.grants_legacy": 690,
    }
    assert s._LEGACY_COMPONENTS == tuple(
        (c[0], c[1], c[2], tuple(map(tuple, c[3]))) for c in _D28_HAND["components_legacy"]
    ), "D28_EXACT_LEGACY_COMPONENTS"
    assert not set(dict(s._LEGACY_COMPONENT_DDL)) & set(s._CATALOG)
    # AM0: the legacy-only components stay outside the public S1 surface (ValueError, no read).
    probe = sqlite3.connect(":memory:")
    try:
        for name, version, _, _ in _D28_HAND["components_legacy"]:
            for call in (
                lambda n=name, v=version: expected_shape_wire(n, v),
                lambda n=name: component_shape_wire(probe, n),
            ):
                _, refused = _wire_capture(call)
                assert type(refused) is ValueError
                assert refused.args == ("Unsupported component shape",)
        assert probe.total_changes == 0
    finally:
        probe.close()
    # Scope r3 R2-09: component reads and DTO components follow the profile tuple's name
    # order (catalog and legacy merged by name) for every legacy profile, not only GU021-024.
    pool = [component[0] for component in s._CP_COMPONENTS + s._LEGACY_COMPONENTS]
    for _profile_id, names, _physical in s._LEGACY_INSPECTION_PROFILES:
        assert list(names) == sorted(names)
        assert [name for name in pool if name in names] == sorted(names)
    expected = tuple(
        (p[0], tuple(p[1]), tuple(p[2])) for p in _D28_HAND["profiles22"] + _D28_HAND["profiles4"]
    )
    assert s._LEGACY_INSPECTION_PROFILES == expected and len(expected) == 26, (
        "D28_EXACT_ALL26_POLICY"
    )
    assert s._LEGACY_INSPECTION_PROFILES[:22] == tuple(
        (p[0], tuple(p[1]), tuple(p[2])) for p in _D27_HAND["profiles18"] + _D27_HAND["profiles4"]
    )
    assert len({p[0] for p in expected}) == 26
    by_name = {c[0]: c for c in _D27_HAND["components"] + _D28_HAND["components"]}
    objects = [frozenset(tuple(o) for n in p[1] for o in by_name[n][3]) for p in expected]
    assert len(set(objects)) == 26
    import re

    catalog_words = {
        word.lower()
        for _, ddl in s._CATALOG.values()
        for word in re.findall("[A-Za-z_][A-Za-z0-9_]*", ddl)
        if word.upper() not in s._KEYWORDS
    }
    assert set(s._IDENTIFIERS) - catalog_words == set(_D28_HAND["identifier_addition"])
    assert catalog_words <= set(s._IDENTIFIERS)
    ids = list(range(1, 25))
    assert [r[0] for r in _D28_CASES] == ["PRIVATE-GU" + str(i).zfill(3) for i in ids]
    assert Counter(r[1] for r in _D28_CASES) == {
        "PASS": 8,
        "VERSION": 2,
        "SHAPE": 3,
        "MATCH": 7,
        "QUOTA": 4,
    }
    assert Counter(r[2] for r in _D28_CASES) == {"N": 24}
    wire = json.dumps(_D28_HAND, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(wire).hexdigest() == _D28_HAND_SHA256
    nodes = {
        "tests/unit/test_schema_catalog.py::test_private_legacy_g1u[PRIVATE-GU"
        + str(i).zfill(3)
        + "]"
        for i in ids
    } | {"tests/unit/test_schema_catalog.py::test_private_legacy_g1u_literal_audit"}
    chosen = [i for i in request.session.items if "::test_private_legacy_g1u" in i.nodeid]
    assert len(chosen) == 25 and {i.nodeid for i in chosen} == nodes
    assert not any(i.get_closest_marker("skip") or i.get_closest_marker("xfail") for i in chosen)
    am1 = _D28_AM1_LS016
    # P9G-04: the LS016 oracle is exactly the pre-code sealed hand AM1 (`_D28_HAND` is bound
    # to the seal by `_D28_HAND_SHA256` above); only `components` is held as a tuple.
    sealed_am1 = _D28_HAND["AM1"]
    assert set(sealed_am1) == {"PRIVATE-LS016"}
    assert am1 == {
        **sealed_am1["PRIVATE-LS016"],
        "dto": {
            **sealed_am1["PRIVATE-LS016"]["dto"],
            "components": tuple(sealed_am1["PRIVATE-LS016"]["dto"]["components"]),
        },
    }
    assert tuple(am1["original_row"]) == next(r for r in _D26_CASES if r[0] == "PRIVATE-LS016")
    assert am1["original_row"][6] == "NONE" and am1["dto"]["kind"] == "KNOWN_LEGACY"
    assert am1["original_config"] == _D26_HAND["configs26"]["PRIVATE-LS016"]
    assert am1["original_prefix"] == _D26_HAND["prefix26"]["PRIVATE-LS016"]
    assert {k: am1["prefix"][k] for k in ("d22", "inventory2")} == {
        k: am1["original_prefix"][k] for k in ("d22", "inventory2")
    }
