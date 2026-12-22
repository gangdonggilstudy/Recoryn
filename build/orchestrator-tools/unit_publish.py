"""Verify a reviewed unit spec, build the exact tree from frozen LF bytes, optionally commit.

Usage: python -I unit_publish.py <spec.json> [--commit]

spec = {
  "unit": "T-P01", "base": "<sha>",
  "files": {"<repo path>": {"source": "<frozen LF file>", "lf_sha256": "<sha>"}},
  "message": "<message file>",
  "evidence": {"<path>": "<sha256 prefix>"},       # review/evidence files that must match
  "must_contain": {"<path>": "<text>"},            # e.g. reviewer conclusion line
  "out": "<dir for commit.json>"
}
Blobs are written with --no-filters from the frozen bytes; the working tree is never written.
Only the shared index is reset to the new HEAD after update-ref.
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
BANNED = [b'co-authored', b'signed-off', b'generated with', b'claude.com']


def git(*args, input=None, env=None):
    return subprocess.run(['git', *args], cwd=REPO, input=input, env=env,
                          capture_output=True, check=True).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
BASE = spec['base']
FILES = spec['files']
assert git('rev-parse', 'HEAD').decode().strip() == BASE, 'HEAD moved'
assert not git('diff', '--cached', '--name-only').strip(), 'shared index not empty'
for path, prefix in spec.get('evidence', {}).items():
    assert sha((REPO / path).read_bytes()).startswith(prefix), 'evidence mismatch: ' + path
for path, text in spec.get('must_contain', {}).items():
    assert text in (REPO / path).read_text(encoding='utf-8'), 'missing text in ' + path

blobs = {}
for path, item in FILES.items():
    frozen = (REPO / item['source']).read_bytes()
    assert b'\r' not in frozen, 'frozen copy must be LF: ' + path
    assert sha(frozen) == item['lf_sha256'], 'frozen LF hash mismatch: ' + path
    if (REPO / path).exists():
        work = (REPO / path).read_bytes().replace(b'\r\n', b'\n')
        item['working_tree_equal'] = sha(work) == item['lf_sha256']
    blobs[path] = git('hash-object', '-w', '--no-filters', '--stdin', input=frozen).decode().strip()

index = Path(tempfile.mkdtemp(prefix='recoryn-unit-index-')) / 'index'
env = {**os.environ, 'GIT_INDEX_FILE': str(index)}
git('read-tree', BASE, env=env)
for path, blob in blobs.items():
    git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (blob, path), env=env)
tree = git('write-tree', env=env).decode().strip()
changed = git('diff', '--name-only', BASE, tree).decode().splitlines()
assert set(changed) == set(FILES), changed
subprocess.run(['git', 'diff', '--check', BASE, tree], cwd=REPO, check=True)
for path, item in FILES.items():
    assert sha(git('cat-file', 'blob', '%s:%s' % (tree, path))) == item['lf_sha256'], path

listing = set(git('ls-tree', '-r', '--name-only', tree).decode('utf-8').splitlines())
links = 0
for path in FILES:
    if not path.endswith('.md'):
        continue
    body = git('cat-file', 'blob', '%s:%s' % (tree, path)).decode('utf-8')
    # Code blocks and inline code spans are not Markdown links (e.g. `f[name](...)`).
    body = re.sub(r'(?ms)^(```|~~~).*?^\1[^\n]*$', '', body)
    body = re.sub(r'(`+)(?:(?!\1).)+?\1', '', body)
    for match in re.finditer(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)', body):
        target = match[1].strip().split('#', 1)[0]
        if not target or '://' in target or target.startswith('mailto:'):
            continue
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path),
                                                     unquote(target.strip('<>'))))
        assert resolved in listing, (path, target, resolved)
        links += 1

message = (REPO / spec['message']).read_bytes()
assert not git('interpret-trailers', '--parse', input=message).strip()
assert all(word not in message.lower() for word in BANNED)
result = {'unit': spec['unit'], 'base': BASE, 'tree': tree, 'blobs': blobs, 'files': FILES,
          'changed': sorted(changed), 'links_checked': links, 'message_sha256': sha(message)}

if '--commit' in sys.argv:
    protected = {}
    for row in git('status', '--porcelain=v1', '-uall').decode('utf-8').splitlines():
        if (REPO / row[3:]).is_file():
            protected[row[3:]] = sha((REPO / row[3:]).read_bytes())
    commit = git('-c', 'commit.gpgsign=false', 'commit-tree', tree, '-p', BASE, '-F',
                 str(REPO / spec['message'])).decode().strip()
    actual = git('cat-file', 'commit', commit).split(b'\n\n', 1)[1]
    assert actual == message, 'message changed by git'
    assert not git('interpret-trailers', '--parse', input=actual).strip()
    assert all(word not in actual.lower() for word in BANNED)
    assert git('rev-parse', commit + '^{tree}').decode().strip() == tree
    git('update-ref', 'refs/heads/main', commit, BASE)
    git('reset', '-q')
    assert not git('diff', '--cached', '--name-only').strip()
    assert all(sha((REPO / p).read_bytes()) == v for p, v in protected.items())
    result.update({'commit': commit, 'protected_working_files_unchanged': len(protected),
                   'push': 'PENDING'})
    out = REPO / spec['out']
    out.mkdir(parents=True, exist_ok=True)
    (out / 'commit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                                     encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
