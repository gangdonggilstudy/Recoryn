"""P0: which encodings modules are loaded at each stage of a fresh -I interpreter."""
import sys
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(TREE / "src"))

def enc():
    return sorted(n for n in sys.modules if n.startswith("encodings.") or n in ("unicodedata", "idna", "stringprep"))

print("startup", enc())
import pytest  # noqa: E402
print("after_pytest", enc())
from recoryn import schema as s  # noqa: E402
print("schema_file", s.__file__)
print("after_schema", enc())
"".encode("utf-16-le")
print("after_encode", enc())
