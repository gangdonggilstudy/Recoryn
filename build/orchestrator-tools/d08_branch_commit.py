"""D08 backup/task-branch commits without touching the shared worktree or index (root only).

A temporary GIT_INDEX_FILE is filled from a parent tree (or empty for an orphan), exact LF
bytes are written with `hash-object --no-filters`, then write-tree / commit-tree. Before any
ref update or push: a staged-content secret scan of every added/changed blob, a full-message
check (no trailers via `git interpret-trailers --parse`, no attribution lines), and a size cap.
The push is never forced: a branch update must fast-forward from the current remote head.
After push, `git ls-remote` must show the new SHA.

usage: python -I d08_branch_commit.py SPEC.json [--push]
SPEC: {"branch": "task/x", "parent": "<sha>|null", "message_file": "...",
       "files": {"repo/path": "source/path", ...},  # sources relative to repo root
       "max_bytes": 52428800}
Writes SPEC-result.json next to SPEC.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("D:/project/Recoryn")
REMOTE = "https://github.com/gangdonggilstudy/Recoryn.git"
SECRET_PATTERNS = [
    ("github_token", re.compile(rb"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("github_pat", re.compile(rb"github_pat_[A-Za-z0-9_]{40,}")),
    ("anthropic_key", re.compile(rb"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("openai_key", re.compile(rb"sk-(?:proj-)?[A-Za-z0-9]{32,}")),
    ("aws_access_key", re.compile(rb"AKIA[0-9A-Z]{16}")),
    ("google_api_key", re.compile(rb"AIza[0-9A-Za-z_-]{35}")),
    ("slack_token", re.compile(rb"xox[baprs]-[0-9A-Za-z-]{10,}")),
    ("private_key", re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("assigned_secret", re.compile(
        rb"(?i)(?:api[_-]?key|secret|passw(?:or)?d|access[_-]?token)\s*[:=]\s*[\"'][^\"'\s]{16,}[\"']")),
]
ATTRIBUTION = re.compile(r"(?im)^(co-authored-by|signed-off-by|generated with|🤖)")


def git(*args: str, env: dict | None = None, data: bytes | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=REPO, env=env, input=data, capture_output=True)
    if result.returncode:
        raise SystemExit(f"git {' '.join(args[:3])} failed: {result.stderr.decode('utf8', 'replace')[:400]}")
    return result.stdout.decode("utf8", "replace").strip()


def main() -> None:
    spec_path = Path(sys.argv[1]).resolve()
    push = "--push" in sys.argv
    spec = json.loads(spec_path.read_text("utf8"))
    branch, parent = spec["branch"], spec.get("parent")
    assert re.fullmatch(r"(task|backup)/[a-z0-9._/-]+", branch), branch
    message = (REPO / spec["message_file"]).read_bytes().decode("utf8")
    assert "\r" not in message and message.endswith("\n")
    trailers = subprocess.run(["git", "interpret-trailers", "--parse"], cwd=REPO,
                              input=message.encode("utf8"), capture_output=True).stdout
    assert trailers.strip() == b"", ("trailers present", trailers)
    assert not ATTRIBUTION.search(message), "attribution line present"
    remote_line = git("ls-remote", REMOTE, f"refs/heads/{branch}")
    remote_head = remote_line.split()[0] if remote_line else None
    if remote_head is not None:
        assert parent == remote_head, f"non fast-forward: remote {remote_head} vs parent {parent}"
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        if parent:
            git("read-tree", parent, env=env)
        else:
            git("read-tree", "--empty", env=env)
        added, total = [], 0
        for rel, source in sorted(spec["files"].items()):
            assert not rel.startswith(("/", "../")) and "\\" not in rel, rel
            data = (REPO / source).read_bytes()
            total += len(data)
            blob = git("hash-object", "-w", "--no-filters", "--stdin", data=data)
            old = git("ls-files", "-s", "--", rel, env=env)
            if not old or old.split()[1] != blob:
                old_data = b""
                if old:
                    old_data = subprocess.run(["git", "cat-file", "blob", old.split()[1]], cwd=REPO,
                                              capture_output=True, check=True).stdout
                added.append((rel, blob, data, old_data))
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}", env=env)
        assert total <= spec.get("max_bytes", 50 * 1024 * 1024), total
        hits, preexisting = [], []
        for rel, _blob, data, old_data in added:
            for name, pattern in SECRET_PATTERNS:
                for match in pattern.finditer(data):
                    entry = {"path": rel, "kind": name, "offset": match.start(),
                             "excerpt": data[max(0, match.start() - 20):match.end() + 10].decode("utf8", "replace")}
                    # A match whose exact bytes already exist in the parent's blob of the same path,
                    # or anywhere in the published main tree, was introduced (and scanned) by an
                    # earlier commit; only new matches block.
                    known = match.group(0) in old_data or subprocess.run(
                        ["git", "grep", "-q", "-F", "-e", match.group(0).decode("ascii", "replace"),
                         "refs/remotes/origin/main", "--"], cwd=REPO, capture_output=True).returncode == 0
                    (preexisting if known else hits).append(entry)
        tree = git("write-tree", env=env)
    result = {"branch": branch, "parent": parent, "remote_head_before": remote_head, "tree": tree,
              "files": len(spec["files"]), "changed_blobs": len(added), "bytes": total,
              "secret_hits": hits, "secret_preexisting": preexisting, "message_sha_lines": len(message.splitlines())}
    if hits:
        result["status"] = "BLOCKED_SECRET_SCAN"
    else:
        args = ["commit-tree", tree, "-F", "-"] + (["-p", parent] if parent else [])
        commit = git(*args, data=message.encode("utf8"))
        body = git("cat-file", "-p", commit)
        assert "Co-authored-by" not in body and "Signed-off-by" not in body
        result["commit"] = commit
        local = subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/heads/{branch}"],
                               cwd=REPO, capture_output=True, text=True).stdout.strip() or None
        assert local in (None, parent), f"local {branch} at {local}, expected {parent}"
        git("update-ref", f"refs/heads/{branch}", commit, local or "0" * 40)
        result["status"] = "COMMITTED_LOCAL"
        if push:
            git("push", REMOTE, f"{commit}:refs/heads/{branch}")
            after = git("ls-remote", REMOTE, f"refs/heads/{branch}").split()[0]
            assert after == commit, (after, commit)
            result["remote_head_after"] = after
            result["status"] = "PUSHED_VERIFIED"
    out = spec_path.with_name(spec_path.stem + "-result.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf8")
    print(json.dumps({k: result[k] for k in result if k != "secret_hits"} | {"secret_hits": len(hits)}, ensure_ascii=False))
    if hits:
        for hit in hits[:20]:
            print("HIT", hit["path"], hit["kind"], repr(hit["excerpt"]))


if __name__ == "__main__":
    main()
