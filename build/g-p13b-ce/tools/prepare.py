"""G-P13b c-e trees: git archive of the base commit (blob-verified) + the candidate test file,
optionally CRLF (.py only) or one product mutant (exact string replacement, count == 1).
usage: prepare.py <label> [--crlf] [--mutant ID] ; prints the spec path
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
UNIT = H.parent
repo = UNIT.parents[1]
BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
SITE = str(repo / ".venv/Lib/site-packages")
TEST = "tests/ui/test_g13b_real_modal_ui.py"
NODE = TEST + "::test_the_real_confirmation_modal_records_only_an_explicit_yes[G13B-E-{:02d}]"
NODES = [NODE.format(i) for i in range(1, 19)] + [TEST + "::test_declared_e_denominator"]
sha = lambda b: hashlib.sha256(b).hexdigest()
COMMON = [
    b'    assert shown["buttons"] == YES | NO\n',
    b'    assert shown["default_is_no"] and shown["focus_is_no"]  # the real default is No\n',
]

CONFIRM_SPAN = '''        accepted, _ = a11y.confirm(
            self,
            "로컬 모델 사용 확인",
            "표시한 파일과 SHA256만 이 실행 동안 사용합니다. 출처는 인증되지 않았고 "
            "사용 권한 확인은 사용자 책임입니다. 전송 동의·비용 승인이 아닙니다. 확인할까요?",
            fallback=self.confirm_preview,
        )
'''


def question(buttons, default, rule):
    return f'''        answer = QMessageBox.question(
            self,
            "로컬 모델 사용 확인",
            "표시한 파일과 SHA256만 이 실행 동안 사용합니다. 출처는 인증되지 않았고 "
            "사용 권한 확인은 사용자 책임입니다. 전송 동의·비용 승인이 아닙니다. 확인할까요?",
            {buttons},
            {default},
        )
        accepted = {rule}
'''


Y, N, C = ("QMessageBox.StandardButton." + n for n in ("Yes", "No", "Cancel"))
MUTANTS = {
    # ME-1: a local Yes|No question whose default is Yes.
    "ME-1": ("src/recoryn/ui/models.py", CONFIRM_SPAN, question(f"{Y} | {N}", Y, f"answer == {Y}")),
    # ME-2: Yes|Cancel with Cancel as default, and "not No" taken as approval.
    "ME-2": ("src/recoryn/ui/models.py", CONFIRM_SPAN, question(f"{Y} | {C}", C, f"answer != {N}")),
    # ME3: a session change discards the open confirmation (main.py:794 at 8e4e533).
    "ME3": (
        "src/recoryn/ui/main.py",
        "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n"
        "        session_id = self.selected_session()\n",
        "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n"
        "        self.model_panel._confirm_token += 1\n"
        "        session_id = self.selected_session()\n",
    ),
    # ME4: recording a confirmation emits attestationChanged (privacy _changed("summary")).
    "ME4": (
        "src/recoryn/ui/models.py",
        "        self.confirm_button.setEnabled(False)\n"
        "        display = self.confirmations.display(snapshot)\n",
        "        self.confirm_button.setEnabled(False)\n"
        "        self.attestationChanged.emit(None)\n"
        "        display = self.confirmations.display(snapshot)\n",
    ),
}


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def base_files():
    raw = git("-c", "core.autocrlf=false", "archive", "--format=tar", BASE)
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        files = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    blobs = {}
    for line in git("ls-tree", "-r", BASE).decode().splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[name] = meta.split()[2]
    assert set(files) == set(blobs)
    for name, data in files.items():
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
    return files


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def main(argv):
    label = argv[0]
    crlf = "--crlf" in argv
    mutant = argv[argv.index("--mutant") + 1] if "--mutant" in argv else None
    files = base_files()
    assert TEST not in files
    candidate = (UNIT / "candidate" / TEST).read_bytes()
    assert bytes([13]) not in candidate
    if "--strip-common" in argv:  # diagnosis only: effect detection without the modal checks
        for line in COMMON:
            assert candidate.count(line) == 1, line
            candidate = candidate.replace(line, b"")
    changes = {TEST: candidate}
    if mutant:
        path, old, new = MUTANTS[mutant]
        text = files[path].decode()
        assert text.count(old) == 1, (mutant, text.count(old))
        changes[path] = text.replace(old, new).encode()
    data = {**files, **changes}
    ev = UNIT / "runs" / label
    tree = ev / "tree"
    tree.mkdir(parents=True)
    newline = {}
    for name, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and name.endswith(".py") else b
        if raw != b:
            newline[name] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[name] = raw
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": NODES,
            "required_nodes": NODES, "files": {n: sha(b) for n, b in data.items()}, "timeout": 900}
    save(ev / "spec.json", spec)
    save(ev / "overlay.json", {"base": BASE, "crlf": crlf, "mutant": mutant,
                               "changes_LF": {n: sha(b) for n, b in changes.items()}})
    save(ev / "newline-map.json", newline)
    print(ev / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1:])
