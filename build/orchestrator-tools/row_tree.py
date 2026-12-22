"""HEAD + listed working-tree files + selected assignment-table rows; print the tree id.

Usage: python row_tree.py <repo> --rows "<prefix>" [--rows ...] -- <file> [<file> ...]
Each --rows prefix selects one line of docs/collaboration/assignments.md: the HEAD line
with that prefix is replaced by the working-tree line with the same prefix (or the
working-tree line is inserted after the preceding HEAD line when it is new).
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

repo = Path(sys.argv[1])
args = sys.argv[2:]
split = args.index("--")
prefixes = [args[i + 1] for i in range(0, split, 2) if args[i] == "--rows"]
files = args[split + 1 :]
TABLE = "docs/collaboration/assignments.md"
index = Path(tempfile.mkdtemp(prefix="recoryn-row-index-")) / "index"
env = {**os.environ, "GIT_INDEX_FILE": str(index)}


def git(*cmd: str, data: bytes | None = None) -> str:
    done = subprocess.run(["git", *cmd], cwd=repo, env=env, input=data, capture_output=True,
                          check=True)
    return done.stdout.decode("utf-8").strip()


git("read-tree", "HEAD")
if files:
    git("update-index", "--add", "--", *files)
head = subprocess.run(["git", "show", f"HEAD:{TABLE}"], cwd=repo, capture_output=True,
                      check=True).stdout.decode("utf-8").split("\n")
work = (repo / TABLE).read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
for prefix in prefixes:
    new = [line for line in work if line.startswith(prefix)]
    assert len(new) == 1, (prefix, len(new))
    old = [i for i, line in enumerate(head) if line.startswith(prefix)]
    if old:
        assert len(old) == 1, (prefix, "duplicate in HEAD")
        head[old[0]] = new[0]
        continue
    # New row: insert it before the line that follows it in the working tree.
    # Walk down past other new rows until a line that exists once in HEAD.
    anchor: list[int] = []
    for following in work[work.index(new[0]) + 1 :]:
        anchor = [i for i, line in enumerate(head) if line == following]
        if len(anchor) == 1:
            break
    assert len(anchor) == 1, (prefix, "no unique anchor in HEAD")
    head.insert(anchor[0], new[0])
blob = git("hash-object", "-w", "--no-filters", "--stdin", data="\n".join(head).encode("utf-8"))
git("update-index", "--cacheinfo", f"100644,{blob},{TABLE}")
tree = git("write-tree")
print(subprocess.run(["git", "diff", "--stat", "HEAD", tree], cwd=repo, capture_output=True,
                     text=True).stdout)
print("TREE", tree)
