"""r8 tree/spec builder. usage: prepare.py GROUP  (probes | r8probes | gs02 | i10 | new89 | d08)

Each run gets a fresh tree = BASE fb6c500 raw git blobs (verified against `git ls-tree`)
+ exact23 LF overlay from fix-r16/spec-exact23-r16-b.json (+ reviewer extras).
CRLF runs convert only *.py, like r6/r7.
"""
import hashlib
import json
import subprocess
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parent
H = R.parent
repo = H.parents[1]
R7 = H / "recheck-r7-evidence"
SPEC = repo / "build/g04-f3-hold-u2-implementation/fix-r16/spec-exact23-r16-b.json"
SPEC15 = repo / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json"
BASE_TAR = repo / "build/g09a-d28-g1u/impl/base-fb6c500-blobs.tar"
BASE = "fb6c500b7e314ba69c5c583af98741c73f3930ba"
sha = lambda b: hashlib.sha256(b).hexdigest()
SITE = str(repo / ".venv/Lib/site-packages")


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


def load_overlay(path, digest):
    raw = path.read_bytes()
    assert sha(raw) == digest, path
    spec = json.loads(raw)
    out = {}
    for name, value in spec["files"].items():
        data = (repo / value["source"]).read_bytes()
        assert b"\r" not in data and sha(data) == value["lf_sha256"], name
        out[name] = data
    assert len(out) == 23
    return spec, out


spec23, overlay = load_overlay(SPEC, "99b3718530431e95559c336feb496d820844123a050eb6e26580944c3e020bd3")
assert spec23["base"] == BASE
_, overlay15 = load_overlay(SPEC15, "c154fca8ccc6f6d434ea5da63fea0cc67d2a88790807e186aa5e5b07a22ffb04")
with tarfile.open(BASE_TAR) as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
listing = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", BASE], capture_output=True, check=True).stdout
blobs = {}
for line in listing.decode().splitlines():
    meta, name = line.split("\t", 1)
    mode, kind, oid = meta.split()
    if kind == "blob":
        blobs[name] = oid
assert set(base) == set(blobs), (len(base), len(blobs))
for name, data in base.items():
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
NEW89 = json.loads((repo / "build/g04-f3-hold-u2-implementation/fix-r16/nodes/new89.json").read_bytes())
assert len(NEW89) == len(set(NEW89)) == 89


def make(label, selection, required=None, crlf=False, changes=None, extras=None, timeout=1800,
         flags=None, env=None):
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
    if flags:
        spec["pytest_flags"] = flags
    if env:
        spec["env"] = env
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    return str(ev / "spec.json")


def probe(path):
    raw = path.read_bytes()
    assert b"\r" not in raw, path
    return raw


if __name__ == "__main__":
    group = sys.argv[1]
    pipeline = []
    if group == "probes":
        extras = {
            "test_review_r7.py": probe(R7 / "probes/test_review_r7.py"),
            "test_review_r7b.py": probe(R7 / "probes/test_review_r7b.py"),
            "test_review_r7_capture.py": probe(R7 / "probes/test_review_r7_capture.py"),
            "test_review_r7_race.py": probe(R7 / "probes/test_review_r7_race.py"),
        }
        P, B, C = "test_review_r7.py::", "test_review_r7b.py::", "test_review_r7_capture.py::"
        nodes = (
            [P + f"test_fenced_query_matches_unfenced_public_outcome[{s}]" for s in
             ("normal", "missing", "db_row_only", "journal_tmp", "corrupt_row", "user_version2", "public_deleted")]
            + [P + "test_uncommitted_external_writer_is_not_returned"]
            + [B + "test_strict_public_write_never_clears_a_newer_fence"]
            + [B + f"test_query_single_stamp_change_takes_new_stable_cut[{k}]" for k in ("chunks", "page", "session")]
            + [B + "test_query_persistent_stamp_change_refuses_after_budget"]
            + [C + "test_capture_scoped_top_level_read_after_new_fence[get_session]",
               C + "test_capture_scoped_top_level_read_after_new_fence[chunks]",
               C + "test_capture_controlled_recover_after_new_fence"]
            + ["test_review_r7_race.py::test_fence_cleared_between_refusal_and_second_proof[get_session]",
               "test_review_r7_race.py::test_fence_cleared_between_refusal_and_second_proof[chunks]"]
        )
        assert len(nodes) == 18
        pipeline.append(make("probes18-lf", nodes, extras=extras, timeout=600))
        pipeline.append(make("probes18-crlf", nodes, crlf=True, extras=extras, timeout=600))
    elif group == "r8probes":
        extras = {"test_review_r8.py": probe(R / "probes/test_review_r8.py")}
        P = "test_review_r8.py::"
        states = ["normal", "missing", "db_row_only", "journal_tmp", "corrupt_row", "user_version2",
                  "public_deleted", "tmp_corrupt", "tmp_uv2", "corrupt_uv2", "touch", "touch_corrupt"]
        nodes = ([P + f"test_r8_single_query_parity[{s}-{o}]" for s in states
                  for o in ("get_session", "chunks", "sessions_page", "list_sessions")]
                 + [P + f"test_r8_r08_retry_is_single_and_bounded[{o}-{m}]" for o in ("get_session", "chunks")
                    for m in ("refence", "budget")]
                 + [P + f"test_r8_every_identity_check_fails_closed[{n}]" for n in
                    ("list_plain", "list_fenced", "get_fenced", "chunks_fenced", "audit_plain")])
        assert len(nodes) == 57
        pipeline.append(make("r8probes-lf", nodes, extras=extras, timeout=900))
        pipeline.append(make("r8probes-crlf", nodes, crlf=True, extras=extras, timeout=900))
    elif group == "gs02":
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
    elif group == "i10":
        plugin = {"i10_delay.py": probe(R / "probes/i10_delay.py")}
        node = "tests/integration/test_management_commit_isolation.py::test_management_isolation[G04-HU2-I10]"
        T = "tests/integration/test_management_commit_isolation.py"
        r15test = {T: overlay15[T]}
        for label, delay, changes in (("i10-r16-d0", "0", None), ("i10-r16-d06", "0.6", None),
                                      ("i10-r16-d20", "2.0", None), ("i10-r15t-d06", "0.6", r15test),
                                      ("i10-r15t-d20", "2.0", r15test)):
            pipeline.append(make(label, [node], extras=plugin, changes=changes, timeout=600,
                                 flags=["-p", "i10_delay"], env={"I10_SAMPLE_DELAY_S": delay}))
    elif group == "d08":
        harness = probe(R / "probes/test_review_r8_d08.py")
        T = "tests/integration/test_review_r8_d08.py"
        nodes = [T + f"::test_review_d08_repeat[{i}]" for i in range(20)]
        pipeline.append(make("d08-repeat-crlf", nodes, crlf=True, extras={T: harness}, timeout=1800))
    elif group == "m05":
        L = "src/recoryn/storage/library.py"
        src = overlay[L].decode()
        old = "                    retry_contention=capture_scope is None and sql_capture is None,\n"
        new = "                    retry_contention=True,\n"
        assert src.count(old) == 1
        offset = src.index(old)
        mut = src[:offset] + new + src[offset + len(old):]
        assert mut[:offset] + old + mut[offset + len(new):] == src
        compile(mut, L, "exec")
        nodes = ["tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]",
                 "tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L21]"]
        pipeline.append(make("m05-control", nodes, timeout=900))
        pipeline.append(make("m05-mutant", nodes, changes={L: mut.encode()}, timeout=900))
        save(R / "m05-mutant" / "patch.json", {"path": L, "offset": len(src[:offset].encode()), "old": old, "new": new,
                                               "before_sha256": sha(src.encode()), "mutant_sha256": sha(mut.encode()),
                                               "reverse_equal": True})
    elif group == "r15uv2":
        L = "src/recoryn/storage/library.py"
        extras = {"test_review_r8.py": probe(R / "probes/test_review_r8.py")}
        nodes = [f"test_review_r8.py::test_r8_single_query_parity[tmp_uv2-{o}]"
                 for o in ("get_session", "chunks", "sessions_page", "list_sessions")]
        pipeline.append(make("r15lib-tmp-uv2", nodes, extras=extras, changes={L: overlay15[L]}, timeout=600))
    elif group == "new89":
        pipeline.append(make("new89-lf", NEW89))
        pipeline.append(make("new89-crlf", NEW89, crlf=True))
    else:
        raise SystemExit("unknown group")
    save(R / f"pipeline-{group}.json", pipeline)
    print(json.dumps({"group": group, "runs": len(pipeline)}))
