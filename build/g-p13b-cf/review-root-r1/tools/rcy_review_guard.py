"""Review-only pytest plugin (root non-author review of G-P13b c-e / c-f).

Loaded with ``-p rcy_review_guard``. It never changes product behaviour on the success
path; it only records and refuses:

* network: ``socket.connect`` / ``socket.getaddrinfo`` audit events are recorded and
  refused (RuntimeError), so any egress attempt fails the run loudly;
* credentials: ``WindowsCredentialBackend.read/write/delete`` (the real Windows Credential
  Manager backend) are wrapped to record and refuse; every ``CredentialVault`` built is
  recorded with its backend class name;
* processes: ``subprocess.Popen`` / ``_winapi.CreateProcess`` / ``os.system`` /
  ``os.startfile`` audit events are recorded (not refused);
* identity: which ``recoryn`` package was imported (must be the archive tree).

The record is written to the JSON path in ``RCY_GUARD_OUT`` at session end.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

RECORD: dict[str, Any] = {
    "socket": [],
    "process": [],
    "credential_backend_calls": [],
    "vaults_built": [],
    "recoryn_file": None,
    "qmessagebox_question_at_start": None,
}
_BLOCK = {"socket.connect", "socket.getaddrinfo"}
_PROCESS = {"subprocess.Popen", "_winapi.CreateProcess", "os.system", "os.startfile"}


def _hook(event: str, args: tuple[Any, ...]) -> None:
    if event in _BLOCK:
        RECORD["socket"].append([event, repr(args)[:300]])
        raise RuntimeError("rcy review guard: network refused (" + event + ")")
    if event in _PROCESS:
        RECORD["process"].append([event, repr(args)[:300]])


def pytest_configure(config: Any) -> None:
    sys.addaudithook(_hook)
    import recoryn
    import recoryn.security.vault as vault

    RECORD["recoryn_file"] = recoryn.__file__
    backend = vault.WindowsCredentialBackend

    def refuse(name: str):
        def method(self: Any, *args: Any, **kwargs: Any) -> Any:
            RECORD["credential_backend_calls"].append(name)
            raise RuntimeError("rcy review guard: real Credential Manager refused")

        return method

    for name in ("read", "write", "delete"):
        setattr(backend, name, refuse(name))
    original_init = vault.CredentialVault.__init__

    def init(self: Any, *args: Any, **kwargs: Any) -> None:
        original_init(self, *args, **kwargs)
        RECORD["vaults_built"].append(type(self._backend).__name__)

    vault.CredentialVault.__init__ = init  # type: ignore[method-assign]
    try:
        from PySide6.QtWidgets import QMessageBox

        RECORD["qmessagebox_question_at_start"] = repr(QMessageBox.question)
    except Exception as error:  # noqa: BLE001
        RECORD["qmessagebox_question_at_start"] = "error: " + repr(error)


def pytest_sessionfinish(session: Any, exitstatus: int) -> None:
    out = os.environ.get("RCY_GUARD_OUT")
    if out:
        RECORD["exitstatus"] = int(exitstatus)
        with open(out, "w", encoding="utf-8") as handle:
            json.dump(RECORD, handle, ensure_ascii=False, indent=2)
