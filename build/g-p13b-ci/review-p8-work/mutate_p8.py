"""p8's own mutants of HEAD e76cf56 src/recoryn/models/_artifact_io.py (independent of the
author's MX1.py). usage: mutate_p8.py <MX1p8|MXlink|MXreparse|RESTORE> <target file>"""
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path("D:/project/Recoryn")
base = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                       "e76cf56:src/recoryn/models/_artifact_io.py"], capture_output=True,
                      check=True).stdout.decode("utf-8")
COND = """        if (
            info.volume != named.st_dev & 0xFFFFFFFF
            or index != named.st_ino
            or info.attributes & 0x400
            or (not directory and info.links != 1)
        ):
"""
assert base.count(COND) == 1
MUTANTS = {
    # MX1 by its definition: none of the identity/reparse/link checks can raise GUARD_IDENTITY.
    "MX1p8": (COND, "        if False:  # MX1 (p8): identity, reparse and link checks removed\n"),
    # Term-wise (optional): only the link-count term, only the reparse-attribute term.
    "MXlink": ("            or (not directory and info.links != 1)\n", ""),
    "MXreparse": ("            or info.attributes & 0x400\n", ""),
}
ident, target = sys.argv[1], pathlib.Path(sys.argv[2])
if ident == "RESTORE":
    text = base
else:
    old, new = MUTANTS[ident]
    assert base.count(old) == 1, ident
    text = base.replace(old, new, 1)
compile(text, "_artifact_io.py", "exec")
target.write_bytes(text.encode("utf-8"))
for pyc in target.parent.glob("__pycache__/_artifact_io.*.pyc"):
    pyc.unlink()
print(ident, hashlib.sha256(text.encode("utf-8")).hexdigest()[:16])
