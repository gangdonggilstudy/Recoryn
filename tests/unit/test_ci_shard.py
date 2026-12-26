"""CI-SHARDS local rows (docs/testing/ci-shards-cases.md): U (the plan function and its input
refusals), D (the file list against real pytest collection), V (verify), G (the aggregate) and
S (the workflow text). Rows A, F and R need GitHub Actions and are the CI run's evidence.
Expectations are hand literals or brute force; the scripts are imported only as the subject."""

from __future__ import annotations

import importlib.util
import itertools
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shard = _load("ci_shard")
gate_module = _load("ci_gate")
NAMES = [f"tests/t{i}/test_x{i}.py" for i in range(7)]
VALUES = (0.0, 1.0, 2.0, 5.0, None)  # None: absent from the table (default weight)
DEFAULT = 30.0


def _weight(table: dict[str, float], name: str) -> float:
    return table.get(name, DEFAULT)


# --- U: the plan function -------------------------------------------------------------------


def test_u_all_every_small_cell_partitions_in_order() -> None:
    """U-ALL: n 0..6 x five weight values x k 1..4 (78,124 cells): P1 disjoint, P2 complete,
    P3 deterministic and order free, P4 k=1 is the whole list, P5 global order kept, P7 no empty
    shard when n >= k."""
    cells = 0
    for n in range(7):
        names = NAMES[:n]
        for values in itertools.product(VALUES, repeat=n):
            table = {name: v for name, v in zip(names, values, strict=True) if v is not None}
            for k in range(1, 5):
                cells += 1
                got = shard.assign(names, table, DEFAULT, k)
                flat = [name for part in got for name in part]
                assert len(got) == k
                assert sorted(flat) == sorted(names) and len(flat) == len(set(flat))
                assert got == shard.assign(list(reversed(names)), table, DEFAULT, k)
                assert got == shard.assign(names[1::2] + names[0::2], table, DEFAULT, k)
                if k == 1:
                    assert got == [sorted(names, key=lambda p: tuple(p.split("/")))]
                for part in got:
                    assert part == sorted(part, key=lambda p: tuple(p.split("/")))
                if n >= k:
                    assert all(got)
    assert cells == 78124


def _optimum(weights: tuple[float, ...], k: int) -> float:
    best = math.inf
    for choice in itertools.product(range(k), repeat=len(weights)):
        loads = [0.0] * k
        for w, j in zip(weights, choice, strict=True):
            loads[j] += w
        best = min(best, max(loads))
    return best if weights else 0.0


def test_u_all_p6_lpt_stays_within_grahams_bound() -> None:
    """P6: n <= 6, k <= 3, the longest shard <= (4/3 - 1/(3k)) x the brute-force optimum."""
    cache: dict[tuple[tuple[float, ...], int], float] = {}
    cells = 0
    for n in range(7):
        names = NAMES[:n]
        for values in itertools.product(VALUES, repeat=n):
            table = {name: v for name, v in zip(names, values, strict=True) if v is not None}
            weights = tuple(sorted(_weight(table, name) for name in names))
            for k in range(1, 4):
                cells += 1
                key = (weights, k)
                if key not in cache:
                    cache[key] = _optimum(weights, k)
                got = shard.assign(names, table, DEFAULT, k)
                longest = max(sum(_weight(table, name) for name in part) for part in got)
                assert longest <= (4 / 3 - 1 / (3 * k)) * cache[key] + 1e-9
    assert cells == 58593


def test_u_b01_backslashes_are_normalised() -> None:
    assert shard.assign(["tests\\a\\test_x.py"], {}, 1.0, 1) == [["tests/a/test_x.py"]]


def test_u_b02_a_path_twice_is_refused() -> None:
    with pytest.raises(shard.ShardError, match="^DUPLICATE_PATH$"):
        shard.assign(["tests/a/test_x.py", "tests\\a\\test_x.py"], {}, 1.0, 2)


@pytest.mark.parametrize(
    "bad", [-1.0, math.nan, math.inf, "3", True], ids=["neg", "nan", "inf", "str", "bool"]
)
def test_u_b03_a_bad_weight_is_refused(bad: Any, tmp_path: Path) -> None:
    with pytest.raises(shard.ShardError, match="^BAD_WEIGHT$"):
        shard.assign(["tests/a/test_x.py"], {"tests/a/test_x.py": bad}, 1.0, 1)
    table = tmp_path / "w.json"
    table.write_text(
        json.dumps({"default_s": 1, "files": {"tests/a/test_x.py": 0}}), encoding="utf-8"
    )
    with pytest.raises(shard.ShardError, match="^BAD_WEIGHT$"):  # the file's weights are > 0
        shard.load_weights(table)


@pytest.mark.parametrize("text", ["0/4", "5/4", "1/0", "a/b", "1"])
def test_u_b04_a_bad_shard_is_refused(text: str, tmp_path: Path) -> None:
    with pytest.raises(shard.ShardError, match="^BAD_SHARD$"):
        shard.parse_shard(text)
    assert shard.main(["plan", "--shard", text, "--out", str(tmp_path / "a.txt")]) == 2


def _repo(tmp_path: Path, names: list[str]) -> Path:
    for name in names:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    return tmp_path


def test_u_b05_stale_weights_are_counted_not_used(tmp_path: Path, capsys: Any) -> None:
    root = _repo(tmp_path / "r", ["tests/u/test_a.py", "tests/u/test_b.py"])
    table = tmp_path / "w.json"
    files = {"tests/u/test_a.py": 5, "tests/gone/test_z.py": 9}
    table.write_text(json.dumps({"default_s": 2, "files": files}), encoding="utf-8")
    code = shard.main(
        [
            "plan",
            "--shard",
            "1/2",
            "--out",
            str(tmp_path / "a.txt"),
            "--plan",
            str(tmp_path / "p.json"),
            "--weights",
            str(table),
            "--root",
            str(root),
        ]
    )
    assert code == 0
    assert "stale=1" in capsys.readouterr().out
    assert (tmp_path / "a.txt").read_text(encoding="utf-8") == "tests/u/test_a.py\n"


def test_u_b06_equal_weights_split_evenly() -> None:
    names = [f"tests/t/test_{i:03}.py" for i in range(185)]
    sizes = sorted(len(part) for part in shard.assign(names, {}, 1.0, 4))
    assert sizes == [46, 46, 46, 47]


def test_u_b07_the_committed_weights_split_into_these_loads() -> None:
    """The committed table's own 185 files at k = 4 (stable: changes only with the table)."""
    weights, default, digest = shard.load_weights(ROOT / "scripts" / "ci_shard_weights.json")
    parts = shard.assign(sorted(weights), weights, default, 4)
    assert digest == "05e9e1189ad53911"
    loads = [round(sum(weights[f] for f in p), 1) for p in parts]
    assert [len(p) for p in parts] == [47, 46, 46, 46]
    assert loads == [2009.8, 2009.7, 2009.6, 2009.7]  # regression literals (case space U-B07)
    assert round(sum(loads), 1) == round(sum(weights.values()), 1) == 8038.8


def test_u_b08_no_zero_weight_and_the_default() -> None:
    weights, default, _ = shard.load_weights(ROOT / "scripts" / "ci_shard_weights.json")
    assert min(weights.values()) > 0 and default == 118.6 and len(weights) == 185


def test_u_b09_an_empty_shard_never_runs_the_whole_suite(tmp_path: Path) -> None:
    root = _repo(tmp_path / "r", ["tests/u/test_a.py"])
    args = [
        "plan",
        "--shard",
        "2/2",
        "--out",
        str(tmp_path / "a.txt"),
        "--plan",
        str(tmp_path / "p.json"),
        "--root",
        str(root),
    ]
    assert shard.main(args) == 2
    assert not (tmp_path / "a.txt").exists()


# --- D: the file list against real pytest ------------------------------------------------------

FIXTURE = {
    "tests/test_a.py": "def test_a():\n    pass\n",
    "tests/b_test.py": "def test_b():\n    pass\n",
    "tests/helper.py": "def test_h():\n    pass\n",
    "tests/conftest.py": "",
    "tests/__init__.py": "",
    "tests/test_empty.py": "X = 1\n",
    "tests/sub/test_c.py": "def test_c():\n    pass\n",
    "tests/test_d.txt": "def test_d():\n    pass\n",
    "tests/test_skipmod.py": "import pytest\npytest.skip('x', allow_module_level=True)\n",
    "tests/test_importskip.py": "import pytest\npytest.importorskip('no_such_module_rcy')\n",
}


def _child_pytest(root: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    env = {
        k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "COV_CORE", "COVERAGE"))
    }
    return subprocess.run(
        [
            sys.executable,
            "-X",
            "utf8",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "--rootdir",
            str(root),
            "--import-mode=importlib",
            *extra,
            "tests",
        ],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )


def test_d_01_the_file_list_matches_pytest_and_collection_skips_balance(tmp_path: Path) -> None:
    root = tmp_path / "fixture"
    for name, text in FIXTURE.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    assert shard.discover(root) == [
        "tests/b_test.py",
        "tests/sub/test_c.py",
        "tests/test_a.py",
        "tests/test_empty.py",
        "tests/test_importskip.py",
        "tests/test_skipmod.py",
    ]
    collected = _child_pytest(root, "--collect-only")
    nodes = [line for line in collected.stdout.splitlines() if "::" in line]
    assert {n.split("::")[0] for n in nodes} == {
        "tests/test_a.py",
        "tests/b_test.py",
        "tests/sub/test_c.py",
    }
    run = _child_pytest(root, "--junitxml", str(root / "junit.xml"))
    assert run.returncode == 0, run.stdout + run.stderr
    cases, skips, errors = shard.junit_counts(root / "junit.xml")
    assert (cases, skips, errors) == (5, 2, [])
    assert cases - skips == len(nodes) == 3


# --- V: verify --------------------------------------------------------------------------------

TREE = ["tests/u/test_a.py", "tests/u/test_b.py", "tests/u/test_c.py", "tests/u/test_d.py"]
COLLECTED = [
    "tests/u/test_a.py::test_1",
    "tests/u/test_a.py::test_2",
    "tests/u/test_b.py::test_1",
    "tests/u/test_c.py::test_1",
]  # test_d.py collects nothing


def _junit(cases: int, collection_skips: int = 0, collection_errors: int = 0) -> str:
    body = "".join(f'<testcase classname="t" name="c{i}"/>' for i in range(cases))
    body += "".join(
        f'<testcase classname="t" name="s{i}"><skipped message="collection skipped"/></testcase>'
        for i in range(collection_skips)
    )
    body += "".join(
        f'<testcase classname="t" name="e{i}"><error message="collection failure"/></testcase>'
        for i in range(collection_errors)
    )
    return (
        f'<?xml version="1.0"?><testsuites><testsuite name="pytest">{body}</testsuite></testsuites>'
    )


def _artifacts(tmp_path: Path, shards: list[dict[str, Any]]) -> tuple[Path, Path]:
    root = _repo(tmp_path / "repo", TREE)
    out = tmp_path / "shards"
    for spec in shards:
        folder = out / spec.get("name", f"core-311-s{spec['shard']}")
        folder.mkdir(parents=True)
        record = {
            "shard": spec["shard"],
            "count": spec.get("count", 2),
            "weights": spec.get("weights", "w"),
            "commit": spec.get("commit", "c"),
            "attempt": spec.get("attempt", "1"),
            "files": spec["files"],
        }
        (folder / "shard-plan.json").write_text(json.dumps(record), encoding="utf-8")
        if spec.get("coverage", True):
            (folder / ".coverage").write_bytes(b"")
        (folder / "junit.xml").write_text(
            _junit(spec["cases"], spec.get("skips", 0), spec.get("errors", 0)), encoding="utf-8"
        )
    return out, root


GOOD = [
    {"shard": 1, "files": ["tests/u/test_a.py", "tests/u/test_d.py"], "cases": 2},
    {"shard": 2, "files": ["tests/u/test_b.py", "tests/u/test_c.py"], "cases": 2},
]


def _verify(
    tmp_path: Path, shards: list[dict[str, Any]], collected: list[str] = COLLECTED
) -> list[str]:
    out, root = _artifacts(tmp_path, shards)
    return list(shard.check(out, 2, collected, root))


def _with(index: int, **change: Any) -> list[dict[str, Any]]:
    shards = [dict(s) for s in GOOD]
    shards[index].update(change)
    return shards


def test_v_01_09_17_a_good_set_passes_with_an_empty_file_and_attempts(
    tmp_path: Path, capsys: Any
) -> None:
    shards = _with(1, attempt="2")  # V-17: a re-run shard keeps its own attempt
    out, root = _artifacts(tmp_path, shards)
    collected = tmp_path / "collected.txt"
    collected.write_text("\n".join(COLLECTED) + "\n\n4 tests collected\n", encoding="utf-8")
    code = shard.main(
        [
            "verify",
            "--dir",
            str(out),
            "--count",
            "2",
            "--collected",
            str(collected),
            "--root",
            str(root),
        ]
    )
    assert code == 0
    assert (
        capsys.readouterr().out.strip() == "OK shards=2 files=4 nodes=4 empty=1 attempts=1,2"
    )  # V-01, V-09


@pytest.mark.parametrize(
    ("row", "shards", "first"),
    [
        ("V-02", GOOD[:1], "MISSING_SHARD 2"),
        ("V-03", _with(1, shard=5), "BAD_SHARD core-311-s5"),
        ("V-04", _with(1, count=3), "COUNT_MISMATCH ['2', '3']"),
        ("V-05", _with(1, weights="other"), "WEIGHTS_MISMATCH ['other', 'w']"),
        (
            "V-06",
            _with(1, files=["tests/u/test_a.py", "tests/u/test_c.py"]),
            "OVERLAP tests/u/test_a.py",
        ),
        ("V-07", _with(1, files=["tests/u/test_c.py"]), "UNASSIGNED tests/u/test_b.py"),
        (
            "V-08",
            _with(1, files=["tests/u/test_b.py", "tests/u/test_c.py", "tests/u/test_zz.py"]),
            "UNKNOWN tests/u/test_zz.py",
        ),
        ("V-10", _with(1, cases=3), "NODE_COUNT 5!=4"),
        (
            "V-11",
            [GOOD[0] | {"files": ["tests/u/test_a.py", "tests/u/test_b.py"]}],
            "MISSING_SHARD 2",
        ),
        (
            "V-12",
            _with(
                1, files=["tests/u/test_a.py", "tests/u/test_b.py", "tests/u/test_c.py"], cases=3
            ),
            "OVERLAP tests/u/test_a.py",
        ),
        ("V-14", _with(1, errors=1), "COLLECTION_ERROR 2 t.e0"),
        ("V-15", GOOD + [GOOD[1] | {"name": "core-311-s2-again"}], "DUPLICATE_SHARD 2"),
        ("V-16", _with(1, commit="other"), "COMMIT_MISMATCH ['c', 'other']"),
        ("V-18", _with(1, coverage=False), "MISSING_COVERAGE 2"),
    ],
    ids=lambda value: value if isinstance(value, str) and value.startswith("V-") else "",
)
def test_v_findings(tmp_path: Path, row: str, shards: list[dict[str, Any]], first: str) -> None:
    findings = _verify(tmp_path, shards)
    assert findings and findings[0] == first, (row, findings)


def test_v_13_collection_skips_are_not_counted(tmp_path: Path) -> None:
    assert _verify(tmp_path, _with(1, skips=2)) == []


# --- G: the aggregate -------------------------------------------------------------------------

RESULTS = ("success", "failure", "cancelled", "skipped")
EXPECT = ["static-311", "shard-311", "coverage-311"]


@pytest.mark.parametrize(
    "results", list(itertools.product(RESULTS, repeat=3)), ids=lambda r: "-".join(r)
)
def test_g_all_64_cells(results: tuple[str, str, str]) -> None:
    needs = {
        name: {"result": result, "outputs": {}}
        for name, result in zip(EXPECT, results, strict=True)
    }
    code, _ = gate_module.gate(json.dumps(needs), EXPECT)
    assert code == (0 if results == ("success", "success", "success") else 1)


@pytest.mark.parametrize(
    "needs",
    [None, "", "{not json", json.dumps({"static-311": {"result": "success"}})],
    ids=["G-B01-none", "G-B01-empty", "G-B02", "G-B03"],
)
def test_g_bad_needs_fail(needs: str | None) -> None:
    assert gate_module.gate(needs, EXPECT)[0] == 1


# --- S: the workflow text ---------------------------------------------------------------------

WORKFLOW = (ROOT / ".github" / "workflows" / "core.yml").read_text(encoding="utf-8")


def _jobs(text: str) -> dict[str, str]:
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"^  ([a-z0-9-]+):\n", body, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


JOBS = _jobs(WORKFLOW)
OFFLINE = ("QT_QPA_PLATFORM: offscreen", "HF_HUB_OFFLINE: '1'", "HF_HUB_DISABLE_TELEMETRY: '1'")


def test_s_12_the_job_names_root_tools_read() -> None:
    names = {job: re.search(r"^    name: (.+)$", block, flags=re.M) for job, block in JOBS.items()}
    assert {job: (m.group(1) if m else None) for job, m in names.items()} == {
        "static-311": "static (3.11)",
        "shard-311": "core shard ${{ matrix.shard }}/4 (3.11)",
        "coverage-311": "core coverage (3.11)",
        "core-311": "core (3.11)",
        "static-313": "static (3.13)",
        "shard-313": "core shard ${{ matrix.shard }}/4 (3.13)",
        "coverage-313": "core coverage (3.13)",
        "core-313": "core (3.13)",
        "optional-runtime": None,
    }


def test_s_05_the_two_python_blocks_differ_only_in_the_version() -> None:
    for kind in ("static", "shard", "coverage", "core"):
        a = JOBS[f"{kind}-311"].replace("3.11", "V").replace("311", "W")
        b = JOBS[f"{kind}-313"].replace("3.13", "V").replace("313", "W")
        assert a == b, kind


@pytest.mark.parametrize("version", ["311", "313"])
def test_s_01_02_08_11_13_a_shard_job(version: str) -> None:
    block = JOBS[f"shard-{version}"]
    assert "        shard: [1, 2, 3, 4]\n" in block and '      SHARD_COUNT: "4"\n' in block  # S-02
    assert "--shard ${{ matrix.shard }}/${{ env.SHARD_COUNT }}" in block
    tests = block.split("- name: Offline core tests (shard ${{ matrix.shard }}/4)\n", 1)[1]  # S-13
    tests = tests.split("      - name:", 1)[0]
    assert all(line in tests for line in OFFLINE)  # S-01
    command = re.search(r"run: (python -m pytest .+)$", tests, flags=re.M)
    assert command is not None
    assert command.group(1) == (  # S-08
        "python -m pytest -q -p no:cacheprovider -W error::ResourceWarning --durations=50 "
        '--junitxml=junit.xml --cov=recoryn --cov-branch --cov-report= "@shard-args.txt"'
    )
    upload = block.split("- name: Keep shard results\n", 1)[1]  # S-11
    assert "        if: always()\n" in upload
    for line in (
        f"name: core-{version}-s${{{{ matrix.shard }}}}",
        "include-hidden-files: true",
        "overwrite: true",
    ):
        assert f"          {line}\n" in upload


@pytest.mark.parametrize("version", ["311", "313"])
def test_s_01_02_04_13_a_coverage_job(version: str) -> None:
    block = JOBS[f"coverage-{version}"]
    assert f"    needs: shard-{version}\n" in block
    collect = block.split("- name: Collect the test set\n", 1)[1].split("      - name:", 1)[0]
    assert all(line in collect for line in OFFLINE)  # S-01
    assert "- name: Verify shards\n" in block and "--count 4" in block  # S-13, S-02
    combine = " ".join(f"shards/core-{version}-s{i}/.coverage" for i in range(1, 5))
    assert f"python -m coverage combine --keep {combine}\n" in block  # S-02
    assert "python -m coverage report --show-missing --fail-under=85\n" in block  # S-04
    assert "python scripts/check_coverage.py coverage.json\n" in block


def test_s_03_every_action_is_pinned() -> None:
    uses = re.findall(r"uses: (\S+)(.*)$", WORKFLOW, flags=re.M)
    assert uses and all(
        re.fullmatch(r"actions/[a-z-]+@[0-9a-f]{40}", u) and c.startswith(" # v") for u, c in uses
    )


def test_s_06_timeouts() -> None:
    minutes = {
        job: int(re.search(r"^    timeout-minutes: (\d+)$", b, flags=re.M).group(1))
        for job, b in JOBS.items()
    }  # type: ignore[union-attr]
    assert minutes == {
        "static-311": 20,
        "shard-311": 75,
        "coverage-311": 20,
        "core-311": 5,
        "static-313": 20,
        "shard-313": 75,
        "coverage-313": 20,
        "core-313": 5,
        "optional-runtime": 20,
    }


def test_s_07_permissions_stay_read_only() -> None:
    assert WORKFLOW.count("permissions:") == 1 and "permissions:\n  contents: read\n" in WORKFLOW


@pytest.mark.parametrize("version", ["311", "313"])
def test_s_09_the_aggregate(version: str) -> None:
    block = JOBS[f"core-{version}"]
    assert (
        f"    needs: [static-{version}, shard-{version}, coverage-{version}]\n    if: always()\n"
        in block
    )
    assert f"--expect static-{version} shard-{version} coverage-{version}" in block
    assert "NEEDS: ${{ toJSON(needs) }}" in block
    dotted = f"{version[0]}.{version[1:]}"
    setup = (  # CIMPL-02: the gate runs on the pinned Python of its own version
        "      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6\n"
        f'        with:\n          python-version: "{dotted}"\n      - name: Aggregate ({dotted})\n'
    )
    assert setup in block


def test_s_10_optional_runtime_is_unchanged() -> None:
    assert JOBS["optional-runtime"] == (
        "    runs-on: windows-latest\n"
        "    timeout-minutes: 20\n"
        "    steps:\n"
        "      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6\n"
        "        with:\n"
        "          persist-credentials: false\n"
        "      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6\n"
        "        with:\n"
        "          python-version: '3.13'\n"
        "      - name: Install pinned optional runtimes without model weights\n"
        "        run: |\n"
        "          python -m pip install --require-hashes -r requirements-dev.txt\n"
        "          python -m pip install '.[local-ai,packaging,diarization]'\n"
        "      - name: Optional runtime contracts and release fixtures\n"
        "        env:\n"
        "          QT_QPA_PLATFORM: offscreen\n"
        "          HF_HUB_OFFLINE: '1'\n"
        "          HF_HUB_DISABLE_TELEMETRY: '1'\n"
        "        run: python -m pytest -q -p no:cacheprovider -W error::ResourceWarning tests/contract "
        "tests/release tests/unit/test_diarization.py tests/integration/test_diarization_independent.py "
        "tests/integration/test_release_independent.py\n"
        "      - name: Synthetic source release smoke without inference\n"
        "        env:\n"
        "          QT_QPA_PLATFORM: offscreen\n"
        "          HF_HUB_OFFLINE: '1'\n"
        "          HF_HUB_DISABLE_TELEMETRY: '1'\n"
        "        run: python packaging/entry_cli.py --release-smoke\n"
    )
