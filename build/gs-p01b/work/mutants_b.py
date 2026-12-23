"""GS-P01b mutants (case-space section 6, contract r4 cases.md b.3/b.4).

Each mutant is an exact replacement on the candidate original: every span's old
string must occur exactly once in the original (and in the text it is applied to),
and both originals are pinned by sha256. Applying a mutant writes the mutated file
and writes the OTHER file back to its original, so a target tree carries at most one
mutant. RESTORE writes both originals back.

usage:
  python mutants_b.py CHECK                  dry run: counts, line, compile(), hash; writes nothing
  python mutants_b.py <ID> <target-tree>     apply one mutant to <target-tree>/src/recoryn/...
  python mutants_b.py RESTORE <target-tree>  write both originals back, print hashes

The target tree must already hold both files, each equal to its original or to a
known mutant of it (an unrelated, BASE or CRLF tree is refused). The candidate
directory and run/base-lf are refused outright. After a write, the two files'
__pycache__/*.pyc entries in the target tree are removed (stale bytecode guard).
"""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01b")
FILES = {
    # key: (original source, path inside the target tree, pinned sha256)
    "main": (
        ROOT / "candidate/src/recoryn/ui/main.py",
        "src/recoryn/ui/main.py",
        "ed8c24caf9c52fc20672be79607803bfd7f087627975c9046f258062bca2bcf7",
    ),
    "status": (
        ROOT / "run/base-lf/src/recoryn/app/status.py",
        "src/recoryn/app/status.py",
        "6987c7a5dc3ca553e6f2d00bfb9fff28c36154a38a1d886cd6c19638b4b4da7f",
    ),
}
REFUSED_TREES = [ROOT / "candidate", ROOT / "run/base-lf"]

# --- shared spans ------------------------------------------------------------
PAUSED = (
    '    if facts.control_mode == "PAUSED":\n'
    '        return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"\n'
)
FLAGS = (
    "    if facts.storage_failed:\n"
    '        return "저장 오류 · 확정된 원본 보존 · 종료 확인 필요"\n'
    "    if facts.ack_pending:\n"
    '        return "종료 확인 대기 · 일부 원본 보존"\n'
    "    if facts.failure:\n"
    '        return "장치 오류 · 일부 원본 보존 · 상태 확인 필요"\n'
    '    if facts.control_mode == "START_FAILED":\n'
    '        return "시작 실패 · 기존 원본 보존 · 시작 조건을 확인하세요"\n'
)
TICK_GUARD = (
    "        try:\n"
    "            self.ai_bridge.tick()\n"
    "        except _SAFE_READ_ERRORS:\n"
    "            pass  # C-R4: isolated; the AI status keeps its last text until a later tick\n"
)
TICK_FIRST = (
    "        # C-R4 (GD-26): recording, device and storage facts come first, so an AI or\n"
)
CACHE_LINE = (
    "                previous = cached[1] if cached is not None and cached[0] == key else {}\n"
)
READ_BODY = (
    "        session = self.library.get_session(session_id)\n"
    "        chunks = self.library.chunks(session_id)\n"
    "        return session, chunks, self.library.capture_health(session_id)\n"
)

# ID: (file key, required?, [(old, new), ...]) -- spans apply in order
MUTANTS = {
    # ---- required 11 -------------------------------------------------------
    "MC-1": ("status", True, [(
        '        return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"\n',
        '        return "Ⅱ 일시정지"\n',
    )]),
    "MC-2": ("status", True, [(FLAGS + PAUSED, PAUSED + FLAGS)]),
    "M3": ("main", True, [(
        "            self._set_selection_details(_SELECTION_SAFE)"
        "  # a failed read leaves no stale detail\n",
        "",
    )]),
    "M4": ("main", True, [(
        "            self._disable_panel(reset=session_id != self._selection_shown)\n",
        "            self._disable_panel(reset=False)\n",
    )]),
    "M5": ("main", True, [(
        "_SAFE_READ_ERRORS: tuple[type[BaseException], ...]"
        " = (KeyError, ValueError, OSError, sqlite3.Error)\n",
        "_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = (KeyError, ValueError, OSError)\n",
    )]),
    "M6": ("main", True, [(TICK_GUARD, "        self.ai_bridge.tick()\n")]),
    "M7": ("main", True, [(
        "                    chunks = None  # C-R4: isolated; the cached sealed time stays shown\n",
        "                    return\n",
    )]),
    "M8": ("main", True, [(
        "        if generation != self._selection_generation"
        " or session_id != self.selected_session():\n"
        "            return  # superseded by a newer selection read\n",
        "",
    )]),
    "M10": ("main", True, [(
        READ_BODY,
        "        try:\n"
        "            session = self.library.get_session(session_id)\n"
        "            chunks = self.library.chunks(session_id)\n"
        "            return session, chunks, self.library.capture_health(session_id)\n"
        "        except Exception:  # M10: a failed read passes as an empty, normal detail\n"
        '            fake = type("S", (), {"state": SessionState.FINALIZED, "state_version": -1})()\n'
        "            return fake, [], {}\n",
    )]),
    "M11": ("main", True, [(
        "chunk.epoch_id != epochs[track]",
        "chunk.epoch_id == epochs[track]",
    )]),
    "M15": ("main", True, [(
        '                self.indicator.setText("저장 오류 · 녹음 지속을 확인할 수 없습니다")\n',
        '                self.indicator.setText("저장 오류 · 녹음 지속 확인 불가")\n',
    )]),
    # ---- optional ----------------------------------------------------------
    "M17": ("main", False, [(
        CACHE_LINE,
        "                previous = cached[1] if cached is not None else {}\n",
    )]),
    "M18": ("main", False, [(
        '            self.captured.setText("수락된 오디오: 없음")\n',
        "",
    )]),
    "M19": ("main", False, [(CACHE_LINE, "                previous = {}\n")]),
    "M20": ("main", False, [(
        "            if self._closing_requested or not a11y.alive(self):\n"
        "                return  # closing or destroyed: a late selection result changes nothing\n",
        "",
    )]),
    "M21": ("main", False, [(
        "        if writes != self._details_writes:\n"
        "            return  # C-R1d: an explicit detail shown after this request keeps the slot\n",
        "",
    )]),
    "M22": ("main", False, [(
        "        self._selection_generation += 1\n"
        "        generation = self._selection_generation\n",
        "        self._selection_generation += 1 if session_id != self._selection_session else 0\n"
        "        generation = self._selection_generation\n",
    )]),
    "M23": ("main", False, [(
        "        # The serial reader pool (closing waits for it), never the recording control pool.\n"
        "        self._inventory_pool.start(task)\n",
        "        # The serial reader pool (closing waits for it), never the recording control pool.\n"
        "        self.pool.start(task)\n",
    )]),
    "M24": ("main", False, [(
        "        if changed:\n"
        "            self._set_selection_details(_SELECTION_PENDING)\n",
        "",
    )]),
    # two spans: the isolated ai_bridge.tick() block moves from the end of _tick
    # back to before the recording facts (BASE order); the guard itself is kept
    "M6b": ("main", False, [
        (TICK_GUARD, ""),
        (TICK_FIRST, TICK_GUARD + TICK_FIRST),
    ]),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def originals() -> dict[str, str]:
    texts = {}
    for key, (source, _, pinned) in FILES.items():
        data = source.read_bytes()
        assert sha(data) == pinned, (key, "original hash", sha(data))
        texts[key] = data.decode("utf-8")
    return texts


def mutate(ident: str, texts: dict[str, str]) -> tuple[str, str, list[int]]:
    key, _, spans = MUTANTS[ident]
    original = texts[key]
    text = original
    lines = []
    for old, new in spans:
        assert original.count(old) == 1, (ident, "count in original", original.count(old))
        assert text.count(old) == 1, (ident, "count at apply", text.count(old))
        lines.append(original[: original.index(old)].count("\n") + 1)
        text = text.replace(old, new, 1)
    assert text != original, (ident, "no change")
    return key, text, lines


def known(texts: dict[str, str]) -> dict[str, set[str]]:
    sets = {key: {sha(text.encode("utf-8"))} for key, text in texts.items()}
    for ident in MUTANTS:
        key, text, _ = mutate(ident, texts)
        sets[key].add(sha(text.encode("utf-8")))
    return sets


def target_paths(tree_arg: str) -> dict[str, pathlib.Path]:
    tree = pathlib.Path(tree_arg).resolve()
    for refused in REFUSED_TREES:
        assert tree != refused.resolve(), ("refused target tree", str(tree))
    paths = {key: tree / rel for key, (_, rel, _) in FILES.items()}
    for key, path in paths.items():
        assert path.is_file(), ("target file missing", str(path))
    return paths


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    ident = argv[1]
    texts = originals()
    if ident == "CHECK":
        for name, (key, required, spans) in MUTANTS.items():
            _, text, lines = mutate(name, texts)
            compile(text, FILES[key][1], "exec")
            print(
                f"{name:5} {'required' if required else 'optional'} {FILES[key][1]} "
                f"spans={len(spans)} line={','.join(map(str, lines))} count=1 compile=ok "
                f"sha256={sha(text.encode('utf-8'))}"
            )
        print("CHECK ok", len(MUTANTS), "mutants")
        return 0
    if len(argv) != 3 or (ident != "RESTORE" and ident not in MUTANTS):
        print(__doc__)
        return 2
    paths = target_paths(argv[2])
    allowed = known(texts)
    for key, path in paths.items():
        current = sha(path.read_bytes())
        assert current in allowed[key], (
            "target file is neither the original nor a known mutant", str(path), current,
        )
    out = dict(texts)
    if ident != "RESTORE":
        key, text, _ = mutate(ident, texts)
        out[key] = text
    removed = 0
    for key, path in paths.items():
        path.write_bytes(out[key].encode("utf-8"))
        # a same-size rewrite in the same second (e.g. M11 "!=" -> "==") could
        # otherwise reuse the bytecode of the previous content
        for pyc in path.parent.glob(f"__pycache__/{path.stem}.*.pyc"):
            pyc.unlink()
            removed += 1
    label = "restored" if ident == "RESTORE" else f"{ident} applied"
    print(label, " ".join(f"{FILES[k][1]}={sha(paths[k].read_bytes())}" for k in paths),
          f"pyc_removed={removed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
