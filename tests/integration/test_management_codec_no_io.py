"""TEST-CODEC-ORDER-S3: the management codec does no I/O, import or codec search.

Each environment x codec-warmth cell runs in a fresh interpreter, so the result does not
depend on which test module ran first. ``builtins.__import__`` is either untouched, the real
PySide6/shiboken6 replacement, or a synthetic hook that calls ``os.stat`` like shiboken's
source lookup. Inside the copied management guard every wire fixture case is decoded and,
when accepted, encoded again; codec searches, ``__import__`` calls, ``import``/``open``
audit events and guard attempts must all be zero.

Oracles are hand fields of the wire fixture and the hand UTF-16 length table below. No
product function or constant is used to compute an expectation.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src"
FIXTURE = ROOT / "tests" / "fixtures" / "g09_management_wire_literals_v1.json"
ENVIRONMENTS = ("none", "shiboken", "synthetic")
WARMTH = ("cold", "module", "warm")

# The child is self-contained: it imports nothing from the test tree and only the product,
# the standard library and (for "shiboken") PySide6.QtCore. All file reads happen before the
# measured window; results are printed after it.
_CHILD = r"""
import builtins, codecs, ctypes, io, json, os, socket, sqlite3, subprocess, sys, threading

parent_path = json.loads(sys.argv[1])
source, fixture_path, mode = sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, source)
# Same third-party packages as the test process (e.g. PySide6), after the product source.
sys.path.extend(entry for entry in parent_path if entry not in sys.path)
from recoryn import schema as s  # noqa: E402

environment, warmth = sys.argv[5], sys.argv[6]
pre = {"product_from_source": os.path.normcase(os.path.abspath(s.__file__)).startswith(
    os.path.normcase(os.path.abspath(source)))}
hook_calls = [0]
if environment == "shiboken":
    before = builtins.__import__
    import PySide6.QtCore  # noqa: F401
    pre["import_replaced"] = builtins.__import__ is not before
elif environment == "synthetic":
    original_import = builtins.__import__
    stat_target = sys.executable

    def synthetic_import(name, globals=None, locals=None, fromlist=(), level=0):
        hook_calls[0] += 1
        os.stat(stat_target)  # like a source-reading import hook
        return original_import(name, globals, locals, fromlist, level)

    builtins.__import__ = synthetic_import
    import json as _check  # noqa: F401,F811  (cached module; must still reach the hook)
    pre["hook_reached"] = hook_calls[0] >= 1
pre["utf16_loaded_before_warmth"] = "encodings.utf_16_le" in sys.modules
if warmth == "module":
    import encodings.utf_16_le  # noqa: F401
elif warmth == "warm":
    pre["lookup_name"] = codecs.lookup("utf-16-le").name
pre["utf16_loaded"] = "encodings.utf_16_le" in sys.modules

if mode == "cases":
    with open(fixture_path, encoding="utf8") as stream:
        fixture = json.load(stream)
    work = []
    for row in fixture["caw"]:
        work.append(("caw:" + row["id"], row["kind"], bytes.fromhex(row["raw_hex"])))
    for row in fixture["can"]:
        work.append(("can+:" + row["id"], row["kind"], row["positive_raw"].encode("utf8")))
        work.append(("can-:" + row["id"], row["kind"], row["raw_utf8"].encode("utf8")))
    for kind, row in fixture["hand6"].items():
        work.append(("hand6:" + kind, kind, row["raw_utf8"].encode("utf8")))
else:
    work = [("length:" + sys.argv[7], None, json.loads(sys.argv[8]))]

counts = {"search": 0, "imports": 0, "audit": 0, "guard": 0}
active = [False]
inner_import = builtins.__import__


def counting_import(*args, **kwargs):
    if active[0]:
        counts["imports"] += 1
    return inner_import(*args, **kwargs)


def profile(frame, event, arg):
    if active[0] and event == "call" and frame.f_code.co_name == "search_function":
        name = frame.f_code.co_filename.replace("\\", "/")
        if name.endswith("encodings/__init__.py"):
            counts["search"] += 1


def audit(event, args):
    if active[0] and event in ("import", "open"):
        counts["audit"] += 1


def denied(label):
    def stop(*args, **kwargs):
        counts["guard"] += 1
        raise AssertionError("MANAGEMENT_IO_ATTEMPT:" + label)

    return stop


targets = [
    (builtins, "open"), (io, "open"), (sqlite3, "connect"), (socket, "socket"),
    (socket, "create_connection"), (socket, "getaddrinfo"), (socket, "gethostbyname"),
    (subprocess, "Popen"), (threading.Thread, "start"), (ctypes, "CDLL"), (ctypes, "PyDLL"),
    (ctypes.LibraryLoader, "LoadLibrary"),
]
targets += [(os, name) for name in (
    "open", "fdopen", "read", "write", "stat", "lstat", "listdir", "scandir", "mkdir",
    "remove", "unlink", "rename", "replace", "system")]
targets += [(ctypes, name) for name in ("WinDLL", "OleDLL") if hasattr(ctypes, name)]
saved = [(owner, name, getattr(owner, name)) for owner, name in targets]
sys.addaudithook(audit)
records = []
for case_id, kind, payload in work:
    for key in counts:
        counts[key] = 0
    outcome = None
    builtins.__import__ = counting_import
    for owner, name, _ in saved:
        setattr(owner, name, denied(owner.__name__ + "." + name))
    sys.setprofile(profile)
    active[0] = True
    try:
        if kind is None:
            value = s._mb_name(payload)
            outcome = ["returned", value == payload and type(value) is str]
        else:
            document = s.decode_management(payload, kind=getattr(s.ManagementObjectKind, kind))
            encoded = s.encode_management(document)
            outcome = ["returned", encoded == payload]
    except s.SchemaWireError as error:
        outcome = ["wire", error.kind]
    except BaseException as error:  # noqa: BLE001 - only the class name leaves the child
        outcome = ["other", type(error).__name__]
    finally:
        active[0] = False
        sys.setprofile(None)
        for owner, name, original in saved:
            setattr(owner, name, original)
        builtins.__import__ = inner_import
    records.append({"id": case_id, "outcome": outcome, **counts})
print(json.dumps({"pre": pre, "records": records}))
"""


def _child(mode: str, environment: str, warmth: str, *extra: str, cwd: Path) -> dict:
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTHON")}
    env["QT_QPA_PLATFORM"] = "offscreen"
    process = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            _CHILD,
            json.dumps([entry for entry in sys.path if isinstance(entry, str) and entry]),
            str(SOURCE),
            str(FIXTURE),
            mode,
            environment,
            warmth,
            *extra,
        ],
        capture_output=True,
        text=True,
        encoding="utf8",
        timeout=120,
        cwd=cwd,
        env=env,
    )
    assert process.returncode == 0, process.stderr[-4000:]
    return json.loads(process.stdout.strip().splitlines()[-1])


def _hand_cases() -> list[tuple[str, tuple[str, ...] | None]]:
    """Case id -> expected outcome from the fixture's hand fields (None: no hand expectation)."""
    fixture = json.loads(FIXTURE.read_text(encoding="utf8"))

    def expected(value: str) -> tuple[str, ...]:
        if value in {"ROUNDTRIP", "ROUNDTRIP_HAND_B1_FROZEN_IO0"}:
            return ("returned", True)
        assert value == "MALFORMED", value
        return ("wire", "MALFORMED")

    cases: list[tuple[str, tuple[str, ...] | None]] = []
    cases += [("caw:" + row["id"], expected(row["expected"])) for row in fixture["caw"]]
    for row in fixture["can"]:
        cases.append(("can+:" + row["id"], None))
        cases.append(("can-:" + row["id"], expected(row["expected"])))
    cases += [("hand6:" + kind, ("returned", True)) for kind in fixture["hand6"]]
    return cases


def test_management_codec_case_space_literals() -> None:
    cases = _hand_cases()
    assert len(cases) == len({case_id for case_id, _ in cases}) == 60
    assert len(ENVIRONMENTS) * len(WARMTH) * len(cases) == 540
    assert len(_LENGTH_ROWS) == 8


@pytest.mark.parametrize(
    ("environment", "warmth"),
    [(environment, warmth) for environment in ENVIRONMENTS for warmth in WARMTH],
    ids=[f"{environment}-{warmth}" for environment in ENVIRONMENTS for warmth in WARMTH],
)
def test_management_codec_no_io(environment: str, warmth: str, tmp_path: Path) -> None:
    result = _child("cases", environment, warmth, cwd=tmp_path)
    pre = result["pre"]
    assert pre["product_from_source"] is True
    assert pre["utf16_loaded_before_warmth"] is False, "cold start must not preload the codec"
    if environment == "shiboken":
        assert pre["import_replaced"] is True, "PySide6 must replace builtins.__import__"
    if environment == "synthetic":
        assert pre["hook_reached"] is True
    assert pre["utf16_loaded"] is (warmth != "cold")
    if warmth == "warm":
        assert pre["lookup_name"] == "utf-16-le"
    expected = _hand_cases()
    records = result["records"]
    assert [record["id"] for record in records] == [case_id for case_id, _ in expected]
    for record, (case_id, outcome) in zip(records, expected, strict=True):
        counters = (record["search"], record["imports"], record["audit"], record["guard"])
        assert counters == (0, 0, 0, 0), ("CODEC_NO_IO", environment, warmth, case_id, counters)
        assert record["outcome"][0] in {"returned", "wire"}, (case_id, record["outcome"])
        if outcome is not None:
            assert tuple(record["outcome"]) == outcome, (case_id, record["outcome"])


# Hand UTF-16LE length table: bytes = 2 * (characters + supplementary characters), accept <= 510.
_LENGTH_ROWS = [
    ("CODEC-L-01", "a" * 255, ("returned", True)),  # 2*255 = 510
    ("CODEC-L-02", "a" * 256, ("wire", "MALFORMED")),  # 2*256 = 512
    ("CODEC-L-03", "\U0001f600" * 127 + "a", ("returned", True)),  # 2*(128+127) = 510
    ("CODEC-L-04", "\U0001f600" * 128, ("wire", "MALFORMED")),  # 2*(128+128) = 512
    ("CODEC-L-05", "\U0001f600" * 127 + "aa", ("wire", "MALFORMED")),  # 2*(129+127) = 512
    ("CODEC-L-06", "가" * 255, ("returned", True)),  # Hangul, 2*255 = 510
    ("CODEC-L-07", "a\ud800b", ("wire", "MALFORMED")),  # lone surrogate, refused before length
    ("CODEC-L-08", "", ("wire", "MALFORMED")),  # empty name
]


@pytest.mark.parametrize(
    ("case_id", "value", "outcome"), _LENGTH_ROWS, ids=[row[0] for row in _LENGTH_ROWS]
)
def test_management_name_length_boundary(
    case_id: str, value: str, outcome: tuple[str, ...], tmp_path: Path
) -> None:
    result = _child("length", "none", "cold", case_id, json.dumps(value), cwd=tmp_path)
    (record,) = result["records"]
    assert record["id"] == "length:" + case_id
    counters = (record["search"], record["imports"], record["audit"], record["guard"])
    assert counters == (0, 0, 0, 0), ("CODEC_NO_IO", case_id, counters)
    assert tuple(record["outcome"]) == outcome, (case_id, record["outcome"])
