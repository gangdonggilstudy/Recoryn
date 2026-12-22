"""H-P03: verify the reviewed 2-file snapshot, build the exact tree, and (with --commit) commit.

Usage: python -I hp03_publish.py [--commit]
Blobs are written from the R2 frozen LF copies (no filters), so the commit contains
exactly the reviewed bytes. Shared working files are never modified; only the
shared index is reset to the new HEAD after update-ref.
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[2]
BASE = '643830e5883773e852dd2b9ab1c3e0b11492b154'
FROZEN = REPO / 'build/orchestrator-d01-handoff/hp03-candidate-r2'
FILES = {
    'docs/collaboration/assignments.md':
        'f3736969a6b87756e3b9cccfb8771d5b385755441b6db05324bac81c05a95e25',
    'docs/collaboration/orchestrator-handoff-d01.md':
        'db4d708ade0f301a0dfd22e21823e5a6fdb2850e64d68be94358276f5b0f1dc8',
}
REVIEW = {
    'build/d01-handoff-review/report.md': '2f5e7278',
    'build/d01-handoff-review/recheck-r2.md': '8fa69773',
}
MESSAGE = REPO / 'build/orchestrator-tools/hp03-message.txt'
OUT = REPO / 'build/orchestrator-d01-handoff/hp03-publish'
BANNED = [b'co-authored', b'signed-off', b'generated with', b'claude.com']


def git(*args, input=None, env=None):
    return subprocess.run(['git', *args], cwd=REPO, input=input, env=env,
                          capture_output=True, check=True).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


assert git('rev-parse', 'HEAD').decode().strip() == BASE, 'HEAD moved'
assert not git('diff', '--cached', '--name-only').strip(), 'shared index not empty'
for path, prefix in REVIEW.items():
    assert sha((REPO / path).read_bytes()).startswith(prefix), path
assert 'RECHECKED (OPEN 0)' in (REPO / 'build/d01-handoff-review/recheck-r2.md').read_text(
    encoding='utf-8')

blobs = {}
for path, expected in FILES.items():
    frozen = (FROZEN / Path(path).name).read_bytes()
    work = (REPO / path).read_bytes().replace(b'\r\n', b'\n')
    assert sha(frozen) == expected and sha(work) == expected, path
    assert b'\r' not in frozen
    blobs[path] = git('hash-object', '-w', '--no-filters', '--stdin', input=frozen).decode().strip()

index = Path(tempfile.mkdtemp(prefix='recoryn-hp03-index-')) / 'index'
env = {**os.environ, 'GIT_INDEX_FILE': str(index)}
git('read-tree', BASE, env=env)
for path, blob in blobs.items():
    git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (blob, path), env=env)
tree = git('write-tree', env=env).decode().strip()
changed = git('diff', '--name-only', BASE, tree).decode().splitlines()
assert set(changed) == set(FILES), changed
subprocess.run(['git', 'diff', '--check', BASE, tree], cwd=REPO, check=True)
for path, expected in FILES.items():
    assert sha(git('cat-file', 'blob', '%s:%s' % (tree, path))) == expected, path

listing = set(git('ls-tree', '-r', '--name-only', tree).decode('utf-8').splitlines())
links = []
for path in FILES:
    body = git('cat-file', 'blob', '%s:%s' % (tree, path)).decode('utf-8')
    for match in re.finditer(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)', body):
        target = match[1].strip().split('#', 1)[0]
        if not target or '://' in target or target.startswith('mailto:'):
            continue
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path),
                                                     unquote(target.strip('<>'))))
        links.append({'source': path, 'target': target, 'in_tree': resolved in listing})
broken = [item for item in links if not item['in_tree']]
assert not broken, broken

message = MESSAGE.read_bytes()
assert not git('interpret-trailers', '--parse', input=message).strip()
assert all(word not in message.lower() for word in BANNED)

result = {'unit': 'H-P03', 'base': BASE, 'tree': tree, 'blobs': blobs,
          'files_lf_sha256': FILES, 'changed': sorted(changed), 'links_checked': len(links),
          'review': 'w5:p8 R1 CHANGES_REQUESTED -> R2 RECHECKED (OPEN 0)',
          'message_sha256': sha(message), 'message_bytes': len(message)}

if '--commit' in sys.argv:
    protected = {}
    for row in git('status', '--porcelain=v1', '-uall').decode('utf-8').splitlines():
        protected[row[3:]] = sha((REPO / row[3:]).read_bytes())
    commit = git('-c', 'commit.gpgsign=false', 'commit-tree', tree, '-p', BASE, '-F',
                 str(MESSAGE)).decode().strip()
    actual = git('cat-file', 'commit', commit).split(b'\n\n', 1)[1]
    assert actual == message, 'message changed by git'
    assert not git('interpret-trailers', '--parse', input=actual).strip()
    assert all(word not in actual.lower() for word in BANNED)
    assert git('rev-parse', commit + '^{tree}').decode().strip() == tree
    git('update-ref', 'refs/heads/main', commit, BASE)
    git('reset', '-q')
    assert not git('diff', '--cached', '--name-only').strip()
    assert all(sha((REPO / path).read_bytes()) == value for path, value in protected.items())
    result.update({'commit': commit, 'protected_working_files_unchanged': len(protected),
                   'push': 'PENDING'})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'commit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                                     encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
