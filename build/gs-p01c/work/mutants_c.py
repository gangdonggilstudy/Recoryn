"""GS-P01c mutants (root r35; case-space section 6, contract r4 cases.md c.3/c.4).

Original: the GS-P01c candidate main.py (work/apply_c.py applied to the BASE main.py
89feac97..., i.e. 2b8275a + X1 + GS-P01b candidates). Only main.py is mutated.

Each mutant is an exact replacement on the original: every span's old string must
occur exactly once in the original (and in the text it is applied to), and the
original is pinned by sha256. Applying a mutant writes the mutated file over the
target tree's main.py, so a target tree carries at most one mutant. RESTORE writes
the original back.

usage:
  python mutants_c.py CHECK                  dry run: counts, line, compile(), hash; writes nothing
  python mutants_c.py <ID> <target-tree>     apply one mutant to <target-tree>/src/recoryn/ui/main.py
  python mutants_c.py RESTORE <target-tree>  write the original back, print its hash

The target tree's main.py must equal the original or a known mutant of it (a BASE,
CRLF or unrelated tree is refused before any write). The candidate directory and
run/base-lf, run/cand-lf (the clean baseline tree) are refused outright: mutate an
owned copy. After a write, the tree's src/recoryn/ui/__pycache__/main.*.pyc entries
are removed (stale bytecode guard).

MLT-3's target rows are QT-S3-03/04 (tests/ui/test_desktop_ui.py), outside the GS-P01c
ids: run that file together with the GS-P01c module for MLT-3.
"""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01c")
SOURCE = ROOT / "candidate/src/recoryn/ui/main.py"
REL = "src/recoryn/ui/main.py"
PINNED = "d6e301c6348c9fed502b0678df4301ef2ebfe5a76886f5ccdbdb5b07d6db6fb7"
REFUSED_TREES = [ROOT / "candidate", ROOT / "run/base-lf", ROOT / "run/cand-lf"]

# --- shared spans (candidate text, LF) ----------------------------------------
FAIL_CALL = (  # operation() failure, C-O1/C-O2
    '            self._announce("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")\n'
)
RESULT_LINE = "        self.operation_status.setText(text)  # C-O6: written before the alert guard\n"
GUARD_LINE = "        if self._alert_text is not None and self.warning.text() == self._alert_text:\n"
GUARD_RETURN = (
    "            return  # G05R-01: never hide frame-loss/device warnings behind deletion news\n"
)
DELETE_REQUERY = (  # _delete_result failure branch, C-O3
    "            if not self._closing_requested:\n"
    "                self._adopt_pending(start, snapshot)\n"
    "                self.refresh_sessions()\n"
)
EXACT_LOOP = (  # _deletion_failure_code, GD-09a alpha-M exact matches
    "    for kind, closed in _DELETION_CODES:\n"
    "        if type(error) is kind and error.args == (closed,):\n"
    "            return closed\n"
)
CODE_FROM_ATTR = '    code = getattr(error, "code", None)\n'
TASK_RULE = (  # _deletion_failure_code, Task.run's rule for everything else
    CODE_FROM_ATTR
    + "    if isinstance(error, (StateConflict, ValidationError, RecordingError))"
    " and len(error.args) == 1:\n"
    "        candidate = error.args[0]\n"
    "        if isinstance(candidate, str) and candidate in Task.SAFE_CODES:\n"
    "            code = candidate\n"
    "    if not isinstance(code, str) or code not in Task.SAFE_CODES:\n"
    '        code = "OPERATION_FAILED_MEDIA_PRESERVED"\n'
    "    return code\n"
)
NOROW_ANNOUNCE = (  # _delete_result pending, no row
    "            self._announce(\n"
    '                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."\n'
    "            )\n"
)
NOTFOUND_ANNOUNCE = '            self._announce(_REFUSALS["NOT_FOUND"])\n'
EXPORTED_LAMBDA = (
    '            export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))\n'
)
STARTED_DIRECT = (  # GD-11a (b), the I2 exception
    '            self.operation_status.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")\n'
    '            self.warning.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")\n'
)
LTB_CLEAR = (  # operation() success, C-O7 LT-B
    "            if a11y.alive(self):  # C-O7 LT-B: a completed operation starts from no result\n"
    '                self.operation_status.setText("")\n'
)

# ID: (tier, expected rows (case-space section 6 / r4 c.4 / research/rows.md section 5),
#      [(old, new), ...]) -- spans apply in order
MUTANTS = {
    # ---- required 11 -------------------------------------------------------
    "R05b": ("required", "G05-{A0,A1}-PENDING-NOROW 2", [(
        NOROW_ANNOUNCE,
        "            self.warning.setText(\n"
        '                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."\n'
        "            )\n",
    )]),
    "R05d": ("required", "G05-{A0,A1}-NOTFOUND 2", [(
        NOTFOUND_ANNOUNCE,
        '            self.warning.setText(_REFUSALS["NOT_FOUND"])\n',
    )]),
    "MO-1": ("required", "O1-{K2,K3,K4}-{A1,A2}-* 11", [(
        FAIL_CALL,
        '            self.warning.setText("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")\n',
    )]),
    "MO-2": ("required", "O1 35 + G05 12 + S1(STARTED 제외) 12 = 59", [(RESULT_LINE, "")]),
    "MO-3": ("required", "O1-*-{A0,A1}-* 20 (G05·S1 A0·A1도 추가 검출)", [(
        GUARD_LINE,
        "        if not (self._alert_text is not None and self.warning.text() == self._alert_text):\n",
    )]),
    "MO-4": ("required", "O1-K4-A3-* 4 + O1-K1-A3-{F1,F3,F4} 3 = 7", [(
        GUARD_LINE,
        "        if self._alert_text is not None:\n",
    )]),
    "MO-5": ("required", "O1-K1-{A0..A3}-{F1,F3,F4} 12", [(DELETE_REQUERY, "")]),
    "MO-7": ("required", "O1-K1-{A0..A3}-{F3,F4} 8", [(EXACT_LOOP, "")]),
    "MO-8": ("required", "O1-K1-{A0..A3}-F1 4", [(
        CODE_FROM_ATTR,
        "    if error.args and isinstance(error.args[0], str):\n"
        "        return error.args[0]  # MO-8: any exception's text passes as the code\n"
        + CODE_FROM_ATTR,
    )]),
    "MG10": ("required", "G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND} 4 + RT 2 = 6", [(
        RESULT_LINE + GUARD_LINE + GUARD_RETURN,
        GUARD_LINE + GUARD_RETURN + RESULT_LINE,
    )]),
    "MG11": ("required", "S1-EXPORTED-{A0,A1} 2", [(
        EXPORTED_LAMBDA,
        "            export, lambda value: self.warning.setText("
        '"오디오 내보내기 완료: " + str(destination))\n',
    )]),
    # ---- recommended (GD-22a, not yet judged) ------------------------------
    "MO-12": ("recommended", "O1-K1-{A0,A1}-F2 2 (+ test_desktop_independent.py:691)", [(
        TASK_RULE,
        '    return "OPERATION_FAILED_MEDIA_PRESERVED"  # MO-12: the Task.SAFE_CODES rule is lost\n',
    )]),
    "MLT-1": ("recommended", "LT-02", [(LTB_CLEAR, "")]),
    # ---- optional ----------------------------------------------------------
    "MG11a": ("optional", "S1-STARTED-{A1,A2} (U16)", [(
        STARTED_DIRECT,
        '            self._announce("AI 실패는 원본 저장을 중단시키지 않습니다.")\n',
    )]),
    "MLT-3": ("optional", "QT-S3-03/04 (tests/ui/test_desktop_ui.py, GS-P01c ids 밖)", [(
        LTB_CLEAR,
        '            self.operation_status.setText("")\n',
    )]),
    "MO-6a": ("optional", "O1-K2-* (rows.md 5: 동등 가능성 큼)", [(
        DELETE_REQUERY,
        "            if not self._closing_requested:\n"
        "                self._adopt_pending(start, snapshot)\n"
        "                self.refresh_sessions(fresh_history=True)\n",
    )]),
    "MO-6b": ("optional", "O1-K2-* (rows.md 5: 동등 가능성 큼)", [(
        DELETE_REQUERY,
        "            self._adopt_pending(start, snapshot)\n"
        "            self.refresh_sessions()\n",
    )]),
    "MO-6c": ("optional", "O1-K2-* (rows.md 5: 동등 가능성 큼)", [(
        FAIL_CALL,
        FAIL_CALL
        + "            self.refresh_sessions()  # MO-6c: re-query after any failure, a close too\n",
    )]),
    "R05x-a": ("optional", "G05-A0-PENDING-NOROW (A1은 [추론])", [(
        NOROW_ANNOUNCE,
        "            self._announce(\n"
        '                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다."\n'
        "            )\n",
    )]),
    "R05x-b": ("optional", "G05-A0-PENDING-NOROW (A1은 [추론])", [(
        NOROW_ANNOUNCE,
        "            pass  # R05x-b: the pending, no-row result call is gone\n",
    )]),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def original() -> str:
    data = SOURCE.read_bytes()
    assert sha(data) == PINNED, ("original hash", sha(data))
    return data.decode("utf-8")


def mutate(ident: str, source: str) -> tuple[str, list[int]]:
    _, _, spans = MUTANTS[ident]
    text = source
    lines = []
    for old, new in spans:
        assert old != new, (ident, "identity span")
        assert source.count(old) == 1, (ident, "count in original", source.count(old))
        assert text.count(old) == 1, (ident, "count at apply", text.count(old))
        lines.append(source[: source.index(old)].count("\n") + 1)
        text = text.replace(old, new, 1)
    assert text != source, (ident, "no change")
    return text, lines


def known(source: str) -> set[str]:
    hashes = {sha(source.encode("utf-8"))}
    for ident in MUTANTS:
        text, _ = mutate(ident, source)
        hashes.add(sha(text.encode("utf-8")))
    assert len(hashes) == len(MUTANTS) + 1, "two mutants (or a mutant and the original) collide"
    return hashes


def target_path(tree_arg: str) -> pathlib.Path:
    tree = pathlib.Path(tree_arg).resolve()
    for refused in REFUSED_TREES:
        assert tree != refused.resolve(), ("refused target tree", str(tree))
    path = tree / REL
    assert path.is_file(), ("target file missing", str(path))
    return path


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    ident = argv[1]
    source = original()
    if ident == "CHECK":
        known(source)
        for name, (tier, rows, spans) in MUTANTS.items():
            text, lines = mutate(name, source)
            compile(text, REL, "exec")
            print(
                f"{name:6} {tier:11} spans={len(spans)} line={','.join(map(str, lines))} "
                f"count=1 compile=ok sha256={sha(text.encode('utf-8'))} rows: {rows}"
            )
        print("CHECK ok", len(MUTANTS), "mutants; original", PINNED)
        return 0
    if len(argv) != 3 or (ident != "RESTORE" and ident not in MUTANTS):
        print(__doc__)
        return 2
    path = target_path(argv[2])
    current = sha(path.read_bytes())
    assert current in known(source), (
        "target main.py is neither the original nor a known mutant", str(path), current,
    )
    out = source if ident == "RESTORE" else mutate(ident, source)[0]
    path.write_bytes(out.encode("utf-8"))
    removed = 0
    # a same-size rewrite in the same second (e.g. MO-4 vs MO-3 guard edits) could
    # otherwise reuse the bytecode of the previous content
    for pyc in path.parent.glob(f"__pycache__/{path.stem}.*.pyc"):
        pyc.unlink()
        removed += 1
    label = "restored" if ident == "RESTORE" else f"{ident} applied"
    print(label, f"{REL}={sha(path.read_bytes())}", f"pyc_removed={removed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
