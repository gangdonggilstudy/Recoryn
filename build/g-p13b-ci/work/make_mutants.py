"""G-P13b-c-i required mutant MX1 of HEAD src/recoryn/models/_artifact_io.py (case-space section 4)."""

import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g-p13b-ci"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
IDENTITY = (
    "        if (\n"
    "            info.volume != named.st_dev & 0xFFFFFFFF\n"
    "            or index != named.st_ino\n"
    "            or info.attributes & 0x400\n"
    "            or (not directory and info.links != 1)\n"
    "        ):\n"
    '            raise ArtifactError("MODEL_CHECKSUM_MISMATCH", "GUARD_IDENTITY")\n'
)


def main() -> None:
    base = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:src/recoryn/models/_artifact_io.py"],
        capture_output=True,
        check=True,
    ).stdout
    text = base.decode("utf-8")
    assert text.count(IDENTITY) == 1
    assert text.splitlines()[199] == "        if (" and "GUARD_IDENTITY" in text.splitlines()[205]
    data = text.replace(IDENTITY, "", 1).encode("utf-8")
    compile(data, "MX1.py", "exec")
    out = UNIT / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    (out / "MX1.py").write_bytes(data)
    manifest = [{"id": "MX1", "span": "_artifact_io.py:200-206", "definition": "guard identity/reparse/link checks and GUARD_IDENTITY raise removed",
                 "rows": ["G13B-I-01", "G13B-I-02"], "sha256": hashlib.sha256(data).hexdigest()}]
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(hashlib.sha256(base).hexdigest()[:16], manifest[0]["sha256"][:16])


if __name__ == "__main__":
    main()
