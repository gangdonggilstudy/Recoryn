"""Build a reviewed GS11a commit object using only the tested overlay and two documents."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


repo = Path(__file__).resolve().parents[2]
review_root = repo / 'build/gs11a-x00-review'
state = json.loads((review_root / 'state.json').read_text(encoding='utf-8'))
parent = 'b30b3a7b7223fa20ca19ae17fe1975aa80e598f2'
review_path = 'docs/reviews/gs11-deletion-history-scale-review.md'
assignments_path = 'docs/collaboration/assignments.md'
temp_only = {'tests/ui/test_basis_a11y_ui.py', 'tests/ui/test_local_server_notice_ui.py'}


def git(*args, data=None, env=None):
    return subprocess.check_output(['git', *args], cwd=repo, env=env, input=data)


def lf(data):
    return data.replace(b'\r\n', b'\n')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def selected_assignments():
    prefix = '| GS11 /'
    work = lf((repo / assignments_path).read_bytes()).decode('utf-8').splitlines()
    old = git('show', f'{parent}:{assignments_path}').decode('utf-8').splitlines(keepends=True)
    new = [line for line in work if line.startswith(prefix)]
    matches = [i for i, line in enumerate(old) if line.startswith(prefix)]
    assert len(matches) == len(new) == 1
    assert 'VERIFIED(GS-P11a)' in new[0]
    assert 'GS05-CI84' not in new[0]
    old[matches[0]] = new[0] + '\n'
    return ''.join(old).encode('utf-8')


def verify_message(message):
    assert not git('interpret-trailers', '--parse', data=message).strip()
    assert not re.search(rb'co-authored|signed-off|generated with|claude\.com', message, re.I)


assert state['base'] == parent and state['status'] == 'PASSED'
assert len(state['overlay']) == 27 and len(state['full_junit']) == 1
assert state['integration_fixture']['path'] in temp_only
suite = state['full_junit'][0]
assert suite['tests'] and all(suite[field] == 0 for field in ('failures', 'errors', 'skipped'))
assert git('symbolic-ref', 'HEAD').strip() == b'refs/heads/main'
assert git('rev-parse', 'HEAD').decode().strip() == parent
assert not git('diff', '--cached', '--name-only').strip()
candidate_dir = (Path(state['evidence']) / 'sealed-tree').resolve()
assert candidate_dir.is_relative_to(review_root.resolve())
review = lf((repo / review_path).read_bytes())
assert '최종 합성 판정'.encode() in review and b'OPEN 0' in review
assert f"{suite['tests']:,}".encode() in review
assert all(sha((candidate_dir / name).read_bytes()) == digest
           for name, digest in state['candidate_files'].items())

inputs = {name: (candidate_dir / name).read_bytes() for name in state['overlay']}
assert all(sha(data) == state['overlay'][name] for name, data in inputs.items())
for name, data in inputs.items():
    if name not in temp_only:
        assert lf((repo / name).read_bytes()) == data, name
inputs.update({review_path: review, assignments_path: selected_assignments()})
assert len(inputs) == 29

index = Path(tempfile.mkdtemp(prefix='recoryn-gs11a-index-')) / 'index'
env = {**os.environ, 'GIT_INDEX_FILE': str(index)}
git('read-tree', parent, env=env)
for name, content in inputs.items():
    mode_entry = git('ls-tree', parent, '--', name).split(b' ', 1)[0]
    mode = mode_entry.decode() if mode_entry else '100644'
    blob = git('hash-object', '-w', '--no-filters', '--stdin', data=content).decode().strip()
    git('update-index', '--add', '--cacheinfo', f'{mode},{blob},{name}', env=env)
tree = git('write-tree', env=env).decode().strip()
assert set(git('diff', '--name-only', parent, tree).decode().splitlines()) == set(inputs)
assert not git('diff', '--check', parent, tree)
assert all(git('show', f'{tree}:{name}') == content for name, content in inputs.items())

message = b'''feat: bound deletion history lookups with verified receipts

Reuse verified deletion history for bounded Job and session lookups and
expire management authority without discarding known deletion facts.
Keep capture shutdown and reader acknowledgements available during a
failed audit, and preserve incomplete deletion records in place.

Cover history expiry, staged records, pagination, Job publication, and
capture independence with 510 case IDs and the associated regressions.
'''
verify_message(message)
commit = git('-c', 'commit.gpgsign=false', 'commit-tree', tree, '-p', parent,
             data=message).decode().strip()
actual = git('show', '-s', '--format=%B', commit)
verify_message(actual)
assert actual.rstrip(b'\n') == message.rstrip(b'\n')
assert git('rev-parse', commit + '^{tree}').decode().strip() == tree
assert git('rev-parse', commit + '^').decode().strip() == parent
assert git('rev-parse', 'HEAD').decode().strip() == parent
assert not git('diff', '--cached', '--name-only').strip()
record = {'parent': parent, 'tree': tree, 'commit': commit,
          'paths_lf_sha256': {name: sha(content) for name, content in inputs.items()},
          'actual_message': actual.decode('utf-8'), 'trailers': [],
          'required_previous_ci': '45757743149', 'main_ref_updated': False}
(review_root / 'candidate.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
print(actual.decode('utf-8'))
print(f'PREPARED {commit} / {tree} / {len(inputs)} files')
