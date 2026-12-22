"""Build HEAD + the listed working-tree files in a temporary index; print the tree id.

Usage: python unit_tree.py <repo> <file> [<file> ...]
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

repo = Path(sys.argv[1])
files = sys.argv[2:]
index = Path(tempfile.mkdtemp(prefix="recoryn-unit-index-")) / "index"
env = {**os.environ, "GIT_INDEX_FILE": str(index)}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, check=True,
                          text=True, encoding="utf-8").stdout.strip()


git("read-tree", "HEAD")
git("update-index", "--add", "--", *files)
tree = git("write-tree")
print(subprocess.run(["git", "diff", "--stat", "HEAD", tree], cwd=repo, capture_output=True,
                     text=True).stdout)
print("TREE", tree)
