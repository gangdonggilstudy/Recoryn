"""GS-P01a author mutants: single-span edits of the candidate privacy.py (contract r4 a.4 definitions).

Writes build/gs-p01a/work/mutants/<ID>.py and mutants.json (id, definition, sha256, required).
"""
import hashlib
import json
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/gs-p01a")
CAND = UNIT / "candidate/src/recoryn/ui/privacy.py"
CAND_SHA = "ba778379825af75b197702d65d20490b6b56e7b6b5ecd9874e621964eba99b0d"

MUTANTS = [
    ("MG1", True, "select_session의 새 status 갱신 제거",
     "            if changed or was_pending:\n"
     "                # Never leave the previous context's fact or the pending wording behind.\n"
     "                control.status.setText(self._status_errors.get(kind) or rendered)\n",
     ""),
    ("MG2", True, "selection_pending의 status 갱신 제거",
     "            control.status.setText(_PENDING_STATUS)\n", ""),
    ("MG3", True, "세대 변경 때 _status_errors를 지우지 않음",
     "            # G02B-01: an error belongs to the context it was raised in (C-G3).\n"
     "            self._status_errors.clear()\n", ""),
    ("MG4", True, "T·D 때 캐시 view 무효화(_views.pop) 생략",
     "        self._views.pop(kind, None)\n        self._controls(kind).status.setText(self._show_scope(kind))\n",
     "        self._controls(kind).status.setText(self._show_scope(kind))\n"),
    ("MG6", True, "select_session의 status 쓰기가 오류 우선을 무시",
     "control.status.setText(self._status_errors.get(kind) or rendered)",
     "control.status.setText(rendered)"),
    ("MG7", True, "T(범위 콤보)의 handler가 _changed",
     "            controls.scope.currentIndexChanged.connect(lambda index, k=kind: self._scope_changed(k))\n",
     "            controls.scope.currentIndexChanged.connect(lambda index, k=kind: self._changed(k))\n"),
    ("MG5", False, "같은 선택 재선택(P→origin)에서도 오류를 지움",
     "        self._selected_session = session_id\n        self._selection_pending = False\n"
     "        for kind, control in self.controls.items():\n            if changed:\n",
     "        if was_pending:\n            self._status_errors.clear()\n"
     "        self._selected_session = session_id\n        self._selection_pending = False\n"
     "        for kind, control in self.controls.items():\n            if changed:\n"),
    ("MG8", False, "CHECKING 문구에 \"전송 불가\"를 붙임",
     '                "checking": "동의 정보 확인 중",\n',
     '                "checking": "동의 정보 확인 중 — 전송 불가",\n'),
    ("MSB", False, "select_session의 범위 되돌리기 신호 차단 제거(BASE의 setCurrentIndex 한 줄로)",
     "                blocked = control.scope.blockSignals(True)\n"
     "                control.scope.setCurrentIndex(0)\n"
     "                control.scope.blockSignals(blocked)\n",
     "                control.scope.setCurrentIndex(0)\n"),
    ("MG9", False, "T·D 때 명령 nonce 교체 제거(GD-23 A)",
     "        self._command_nonces[kind] = uuid.uuid4().hex\n        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n        self._controls(kind).status.setText(self._show_scope(kind))\n",
     "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n        self._controls(kind).status.setText(self._show_scope(kind))\n"),
]


def main() -> None:
    base = CAND.read_bytes()
    assert hashlib.sha256(base).hexdigest() == CAND_SHA
    text = base.decode("utf-8")
    out = UNIT / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for mid, required, definition, old, new in MUTANTS:
        assert text.count(old) == 1, (mid, text.count(old))
        data = text.replace(old, new, 1).encode("utf-8")
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "required": required, "definition": definition,
                         "sha256": hashlib.sha256(data).hexdigest(), "delta_bytes": len(data) - len(base)})
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    for m in manifest:
        print(m["id"], m["required"], m["delta_bytes"], m["sha256"][:16])


if __name__ == "__main__":
    main()
