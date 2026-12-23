"""Build GS-P01a candidate privacy.py from BASE 4d7b297 (LF git blob) with exact-once replacements."""
import hashlib
import subprocess
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/gs-p01a/candidate/src/recoryn/ui/privacy.py"
BASE_SHA = "186e3cf71c84031a35c959224dc5e0d162b2a6ab0b1c8a5b0c0ae5eae3e07e02"
PENDING = "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"

EDITS = [
    # 1. pending status wording as one module constant (C-G2 uses the existing :1076 wording).
    (
        'def _local_expiry(',
        f'_PENDING_STATUS = "{PENDING}"\n\n\ndef _local_expiry(',
    ),
    (
        f'            return "{PENDING}"\n',
        "            return _PENDING_STATUS\n",
    ),
    # 2. scope / data-type combos: their own handler (C-G3, C-G3b, C-G4, C-G5).
    (
        "            controls.scope.currentIndexChanged.connect(lambda index, k=kind: self._show_scope(k))\n"
        "            controls.data_type.currentIndexChanged.connect(\n"
        "                lambda index, k=kind: self._show_scope(k)\n"
        "            )\n",
        "            controls.scope.currentIndexChanged.connect(lambda index, k=kind: self._scope_changed(k))\n"
        "            controls.data_type.currentIndexChanged.connect(\n"
        "                lambda index, k=kind: self._scope_changed(k)\n"
        "            )\n",
    ),
    # 3. select_session: errors cleared on a generation change, status re-rendered (C-G1, C-G3).
    (
        "    def select_session(self, session_id: str | None) -> None:\n"
        "        previous = self._selection_origin if self._selection_pending else self._selected_session\n"
        "        changed = session_id != previous\n"
        "        if changed:\n"
        "            self._selection_generation += 1\n"
        "            self._views.clear()\n"
        "        self._selected_session = session_id\n"
        "        self._selection_pending = False\n"
        "        for kind, control in self.controls.items():\n"
        "            if changed:\n"
        "                self.provider_facts[kind].invalidate()\n"
        "                control.scope.setCurrentIndex(0)\n"
        "            self._show_scope(kind)\n"
        "            self.refresh_provider_facts(kind)\n",
        "    def select_session(self, session_id: str | None) -> None:\n"
        "        was_pending = self._selection_pending\n"
        "        previous = self._selection_origin if was_pending else self._selected_session\n"
        "        changed = session_id != previous\n"
        "        if changed:\n"
        "            self._selection_generation += 1\n"
        "            self._views.clear()\n"
        "            # G02B-01: an error belongs to the context it was raised in (C-G3).\n"
        "            self._status_errors.clear()\n"
        "        self._selected_session = session_id\n"
        "        self._selection_pending = False\n"
        "        for kind, control in self.controls.items():\n"
        "            if changed:\n"
        "                self.provider_facts[kind].invalidate()\n"
        "                # A selection change resets the scope itself; it is not a user T/D\n"
        "                # (GD-23 A), so a confirmed command keeps its nonce (G12-F).\n"
        "                blocked = control.scope.blockSignals(True)\n"
        "                control.scope.setCurrentIndex(0)\n"
        "                control.scope.blockSignals(blocked)\n"
        "            rendered = self._show_scope(kind)\n"
        "            if changed or was_pending:\n"
        "                # Never leave the previous context's fact or the pending wording behind.\n"
        "                control.status.setText(self._status_errors.get(kind) or rendered)\n"
        "            self.refresh_provider_facts(kind)\n",
    ),
    # 4. selection_pending: status shows the pending wording (C-G2).
    (
        "            control.scope_info.setText(\"선택 갱신 중 — 전송 불가\")\n",
        "            control.scope_info.setText(\"선택 갱신 중 — 전송 불가\")\n"
        "            control.status.setText(_PENDING_STATUS)\n",
    ),
    # 5. the new handler, next to _show_scope.
    (
        "    def _show_scope(self, kind: str) -> str:\n"
        "        self._request_view(kind)\n"
        "        return self._render_scope(kind)\n",
        "    def _show_scope(self, kind: str) -> str:\n"
        "        self._request_view(kind)\n"
        "        return self._render_scope(kind)\n"
        "\n"
        "    def _scope_changed(self, kind: str) -> None:\n"
        "        \"\"\"Scope/data-type change: new context for this kind, grants untouched (G02B-01).\n"
        "\n"
        "        A reply to a command sent for the previous context is dropped (GD-23 A), the\n"
        "        previous context's error and cached view are not shown for the new one, and\n"
        "        unlike _changed() nothing is invalidated or revoked.\n"
        "        \"\"\"\n"
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self._status_errors.pop(kind, None)\n"
        "        self._views.pop(kind, None)\n"
        "        self._controls(kind).status.setText(self._show_scope(kind))\n",
    ),
]


def main() -> None:
    base = subprocess.run(["git", "-C", str(REPO), "show", "4d7b297:src/recoryn/ui/privacy.py"],
                          capture_output=True, check=True).stdout
    assert hashlib.sha256(base).hexdigest() == BASE_SHA and b"\r" not in base
    text = base.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, old[:70]
        text = text.replace(old, new, 1)
    data = text.encode("utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    print(len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    sys.exit(main())
