"""r7 tree/spec builder. usage: prepare.py GROUP  (base | probes | mutants)

Each run gets a fresh tree = raw BASE archive (469, git-blob verified) + exact23 LF overlay
(+ optional reviewer extras / one mutant span). CRLF runs convert only *.py like r6.
"""
import ast
import hashlib
import json
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parent
H = R.parent
repo = H.parents[1]
SPEC = repo / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json"
sha = lambda b: hashlib.sha256(b).hexdigest()


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


spec23 = json.loads(SPEC.read_bytes())
assert sha(SPEC.read_bytes()) == "c154fca8ccc6f6d434ea5da63fea0cc67d2a88790807e186aa5e5b07a22ffb04"
overlay = {}
for name, value in spec23["files"].items():
    raw = (repo / value["source"]).read_bytes()
    assert b"\r" not in raw and sha(raw) == value["lf_sha256"], name
    overlay[name] = raw
assert len(overlay) == 23
with tarfile.open(H / "base.tar") as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert len(base) == 469 and sha((H / "base.tar").read_bytes()) == "0551662909720f5234a13aca3204a74c12954ece13c0cd5005d4b452819d73ee"
NEW89 = json.loads((repo / "build/g04-f3-hold-u2-implementation/fix-r15/nodes-new89.json").read_bytes())
assert len(NEW89) == len(set(NEW89)) == 89
SITE = str(repo / ".venv/Lib/site-packages")


def make(label, selection, required=None, crlf=False, changes=None, extras=None, timeout=1800):
    ev = R / label
    ev.mkdir()
    tree = ev / "tree"
    tree.mkdir()
    data = {**base, **overlay, **(changes or {}), **(extras or {})}
    mapping = {}
    for n, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        if raw != b:
            assert b"\r" not in b, n
            mapping[n] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[n] = raw
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": selection,
            "required_nodes": required or selection, "files": {n: sha(b) for n, b in data.items()},
            "timeout": timeout}
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    return str(ev / "spec.json")


def mutant(path, cls, fn, old, new):
    src = overlay[path].decode()
    tree = ast.parse(src)
    scope = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls) if cls else tree
    method = next(n for n in scope.body if isinstance(n, ast.FunctionDef) and n.name == fn)
    lines = src.splitlines(True)
    start = sum(map(len, lines[: method.lineno - 1]))
    end = sum(map(len, lines[: method.end_lineno]))
    part = src[start:end]
    assert part.count(old) == 1, (path, fn)
    offset = start + part.index(old)
    mut = src[:offset] + new + src[offset + len(old):]
    ast.parse(mut)
    assert mut[:offset] + old + mut[offset + len(new):] == src
    return mut.encode(), {"path": path, "function": fn, "offset": len(src[:offset].encode()), "old": old,
                          "new": new, "before_sha256": sha(src.encode()), "mutant_sha256": sha(mut.encode()),
                          "reverse_equal": True}


if __name__ == "__main__":
    group = sys.argv[1]
    pipeline = []
    if group == "base":
        canonical = (H / "recheck-r5-gs02.py.txt").read_bytes()
        actual = (H / "recheck-r6-evidence/original-GS02-harness-CRLF.py.txt").read_bytes()
        assert sha(canonical) == "c2cb6ee12f876da616a93ee65cf1cc86c97479588cd8d050119329f5bf375313"
        assert sha(actual) == "7f23da58e4ac7182cf55ac8d2a13efa082ada32df8a4b6bcbdef2a05c4909471"
        assert canonical.replace(b"\n", b"\r\n") == actual
        gn = [f"test_review_gs02.py::test_review_gs02_repeat[GS02-owned-{r}-{t}]" for r in range(4) for t in (1, 2)]
        for i in (1, 2, 3):
            spec = make(f"gs02-eight-{i}", ["test_review_gs02.py"], gn, crlf=True,
                        extras={"test_review_gs02.py": canonical}, timeout=900)
            assert json.loads(Path(spec).read_bytes())["files"]["test_review_gs02.py"] == sha(actual)
            pipeline.append(spec)
        pipeline.append(make("lf89", NEW89))
        pipeline.append(make("crlf89", NEW89, crlf=True))
    elif group in {"probes", "mutants"}:
        probe = (R / "probes/test_review_r7.py").read_bytes()
        assert b"\r" not in probe
        extras = {"test_review_r7.py": probe}
        P = "test_review_r7.py::"
        pn = ([P + f"test_fenced_query_matches_unfenced_public_outcome[{s}]" for s in
               ("normal", "missing", "db_row_only", "journal_tmp", "corrupt_row", "user_version2", "public_deleted")]
              + [P + "test_uncommitted_external_writer_is_not_returned",
                 P + "test_strict_public_write_never_clears_a_newer_fence"]
              + [P + f"test_query_single_stamp_change_takes_new_stable_cut[{k}]" for k in ("chunks", "page", "session")]
              + [P + "test_query_persistent_stamp_change_refuses_after_budget"])
        control = "tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]"
        author = [n for n in NEW89 if any(n.endswith(f"[G04-HU2-{i}]") for i in ("L14", "L21", "P10", "P13", "P14", "D08"))]
        assert len(author) == 6
        if group == "probes":
            pipeline.append(make("probes-lf", pn, extras=extras, timeout=600))
            pipeline.append(make("probes-crlf", pn, crlf=True, extras=extras, timeout=600))
        else:
            L = "src/recoryn/storage/library.py"
            sites = [
                ("M01", "Library", "_query_only_read",
                 "                        if row is None:\n                            raise KeyError(session_id)\n",
                 "                        for sid, stamp in after.stamps:\n                            self._sql_fenced.discard_when(sid, stamp)\n"
                 "                        if row is None:\n                            raise KeyError(session_id)\n"),
                ("M02", "Library", "_query_only_read",
                 "                    changed = before != after\n",
                 "                    changed = (before.instance, before.epoch, before.history_version, before.controllers) != (after.instance, after.epoch, after.history_version, after.controllers)\n"),
                ("M03", "Library", "_reconcile_sql_target",
                 "            if not self._sql_fenced.discard_when(session_id, fence_stamp):\n",
                 "            if not self._sql_fenced.discard_when(session_id, self._sql_fenced.version(session_id)):\n"),
                ("M04", "Library", "_query_only_read",
                 "                        if kind != \"page\" and session_id in negative:\n",
                 "                        if False:\n"),
                ("M05", "Library", "_sql_section",
                 "                    retry_contention=getattr(self._capture_scopes, \"current\", None) is None\n"
                 "                    and getattr(self._sql_capture, \"value\", None) is None,\n",
                 "                    retry_contention=True,\n"),
            ]
            manifest = []
            for label, cls, fn, old, new in sites:
                mut, patch = mutant(L, cls, fn, old, new)
                spec = make(label, [control, *author, *pn], extras=extras, changes={L: mut}, timeout=900)
                save(R / label / "patch.json", {"label": label, **patch, "control": control})
                manifest.append({"label": label, **{k: patch[k] for k in ("function", "offset", "before_sha256", "mutant_sha256")}})
                pipeline.append(spec)
            save(R / "mutant-manifest.json", manifest)
    elif group == "capture":
        probe = (R / "probes/test_review_r7_capture.py").read_bytes()
        assert b"\r" not in probe
        r11 = (repo / "build/g04-f3-hold-u2-implementation/fix-r11/candidate/src/recoryn/storage/library.py").read_bytes()
        assert b"\r" not in r11 and sha(r11) == "a6e05842c4c7f2e66b03dc630a997526507dfd721649609926d1862efdabbec3"
        P = "test_review_r7_capture.py::"
        cn = [P + "test_capture_scoped_top_level_read_after_new_fence[get_session]",
              P + "test_capture_scoped_top_level_read_after_new_fence[chunks]",
              P + "test_capture_controlled_recover_after_new_fence"]
        extras = {"test_review_r7_capture.py": probe}
        pipeline.append(make("capture-r15", cn, extras=extras, timeout=300))
        pipeline.append(make("capture-r11lib", cn, extras=extras, changes={"src/recoryn/storage/library.py": r11},
                             timeout=300))
    elif group in {"probes2", "mutants2"}:
        probe = (R / "probes/test_review_r7b.py").read_bytes()
        assert b"\r" not in probe
        extras = {"test_review_r7b.py": probe}
        P = "test_review_r7b.py::"
        pn = ([P + "test_strict_public_write_never_clears_a_newer_fence"]
              + [P + f"test_query_single_stamp_change_takes_new_stable_cut[{k}]" for k in ("chunks", "page", "session")]
              + [P + "test_query_persistent_stamp_change_refuses_after_budget"])
        control = "tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]"
        if group == "probes2":
            pipeline.append(make("probes2-lf", pn, extras=extras, timeout=300))
            pipeline.append(make("probes2-crlf", pn, crlf=True, extras=extras, timeout=300))
        else:
            first = json.loads((R / "mutant-manifest.json").read_bytes())
            L = "src/recoryn/storage/library.py"
            for row in first:
                patch = json.loads((R / row["label"] / "patch.json").read_bytes())
                mut, again = mutant(L, "Library", patch["function"], patch["old"], patch["new"])
                assert again["mutant_sha256"] == patch["mutant_sha256"] and again["offset"] == patch["offset"]
                label = row["label"] + "b"
                pipeline.append(make(label, [control, *pn], extras=extras, changes={L: mut}, timeout=300))
                save(R / label / "patch.json", {**again, "label": label, "control": control, "same_as": row["label"]})
    elif group == "race":
        probe = (R / "probes/test_review_r7_race.py").read_bytes()
        assert b"\r" not in probe
        P = "test_review_r7_race.py::test_fence_cleared_between_refusal_and_second_proof"
        pipeline.append(make("race-r15", [P + "[get_session]", P + "[chunks]"],
                             extras={"test_review_r7_race.py": probe}, timeout=300))
    else:
        raise SystemExit("unknown group")
    save(R / f"pipeline-{group}.json", pipeline)
    print(json.dumps({"group": group, "runs": len(pipeline)}))
