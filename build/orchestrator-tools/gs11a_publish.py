"""Publish the independently verified GS11a commit after the preceding remote CI."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


repo = Path(__file__).resolve().parents[2]
out = repo / 'build/gs11a-x00-review'
state = json.loads((out / 'state.json').read_text(encoding='utf-8'))
record = json.loads((out / 'candidate.json').read_text(encoding='utf-8'))
commit = record['commit']
parent = record['parent']
url = 'https://github.com/gangdonggilstudy/Recoryn.git'
temp_only = ('tests/ui/test_basis_a11y_ui.py', 'tests/ui/test_local_server_notice_ui.py')
env = {**os.environ, 'GCM_INTERACTIVE': 'never'}


def git(*args, data=None):
    return subprocess.check_output(
        ['git', '-c', 'credential.interactive=false', *args], cwd=repo, env=env,
        input=data, timeout=55,
    )


def remote_main():
    return git('ls-remote', url, 'refs/heads/main').decode().split()[0]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def proof_of_previous_ci():
    probe = subprocess.run(
        [str(repo / '.venv/Scripts/python.exe'), 'build/q-ci-read.py', parent, '--jobs'],
        cwd=repo, env=env, capture_output=True, encoding='utf-8', check=True, timeout=55,
    )
    rows = [json.loads(line) for line in probe.stdout.splitlines() if line.strip()]
    runs = [run for row in rows for run in row.get('runs', [])]
    jobs = [job for row in rows for job in row.get('jobs', [])]
    assert not any('error' in row for row in rows), rows
    assert len(runs) == 1 and runs[0]['url'].endswith('/' + record['required_previous_ci']), runs
    assert runs[0]['head_sha'] == parent, runs
    assert runs[0]['status'] == 'completed' and runs[0]['conclusion'] == 'success', runs
    assert len(jobs) == 3 and {job['name'] for job in jobs} == {
        'core (3.11)', 'core (3.13)', 'optional-runtime',
    }, jobs
    assert all(job['status'] == 'completed' and job['conclusion'] == 'success' for job in jobs), jobs
    return rows


assert state['status'] == 'PASSED' and state['base'] == parent
assert git('symbolic-ref', 'HEAD').strip() == b'refs/heads/main'
local = git('rev-parse', 'HEAD').decode().strip()
assert local in {parent, commit}, local
assert not git('diff', '--cached', '--name-only').strip()
assert git('rev-parse', commit + '^').decode().strip() == parent
assert git('rev-parse', commit + '^{tree}').decode().strip() == record['tree']
hashes = record['paths_lf_sha256']
assert set(git('diff', '--name-only', parent, commit).decode().splitlines()) == set(hashes)
assert not git('diff', '--check', parent, commit)
assert set(hashes) - set(state['overlay']) == {
    'docs/collaboration/assignments.md', 'docs/reviews/gs11-deletion-history-scale-review.md',
}
assert all(hashes[name] == digest for name, digest in state['overlay'].items())
assert all(sha(git('show', f'{commit}:{name}')) == digest for name, digest in hashes.items())
message = git('show', '-s', '--format=%B', commit)
assert message.decode('utf-8') == record['actual_message']
assert not git('interpret-trailers', '--parse', data=message).strip()
assert not re.search(rb'co-authored|signed-off|generated with|claude\.com', message, re.I)

prior_ci = proof_of_previous_ci()
remote = remote_main()
assert remote in {parent, commit}, remote
protected = {name: sha((repo / name).read_bytes()) for name in temp_only}
print('ACTUAL_COMMIT_MESSAGE\n' + message.decode('utf-8'), flush=True)
if local == parent:
    git('update-ref', 'refs/heads/main', commit, parent)
    git('reset', '-q')
assert not git('diff', '--cached', '--name-only').strip()
assert all(sha((repo / name).read_bytes()) == digest for name, digest in protected.items())
if remote == parent:
    result = subprocess.run(
        ['git', '-c', 'credential.interactive=false', 'push', url, f'{commit}:refs/heads/main'],
        cwd=repo, env=env, capture_output=True, encoding='utf-8', timeout=55,
    )
    (out / 'push.log').write_text(result.stdout + result.stderr, encoding='utf-8')
    print(result.stdout + result.stderr, flush=True)
    assert result.returncode == 0, result.returncode
assert remote_main() == commit
git('fetch', url, 'main:refs/remotes/origin/main')
assert git('rev-parse', 'refs/remotes/origin/main').decode().strip() == commit
assert all(sha((repo / name).read_bytes()) == digest for name, digest in protected.items())
result = {**record, 'main_ref_updated': True, 'remote_main': commit, 'prior_ci': prior_ci}
(out / 'published.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(f'PUSHED {commit} / tree {record["tree"]}', flush=True)
