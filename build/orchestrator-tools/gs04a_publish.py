"""Recheck the reviewed GS04a tree and publish it after H-P02 CI succeeds."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


repo = Path(__file__).resolve().parents[2]
out = repo / 'build/orchestrator-watchdog'
record = json.loads((out / 'gs04a-candidate.json').read_text(encoding='utf-8'))
commit = record['prepared_commit_object']
parent = record['parent']
url = 'https://github.com/gangdonggilstudy/Recoryn.git'
review = 'docs/reviews/gs04-provider-facts-review.md'
env = {**os.environ, 'GCM_INTERACTIVE': 'never'}


def git(*args, data=None):
    return subprocess.check_output(
        ['git', '-c', 'credential.interactive=false', *args],
        cwd=repo, env=env, input=data, timeout=55,
    )


def remote_main():
    return git('ls-remote', url, 'refs/heads/main').decode().split()[0]


def lf_digest(content):
    return hashlib.sha256(content.replace(b'\r\n', b'\n')).hexdigest()


def verify_tree():
    assert git('symbolic-ref', 'HEAD').strip() == b'refs/heads/main'
    assert git('rev-parse', 'HEAD').decode().strip() in {parent, commit}
    assert git('rev-parse', commit + '^').decode().strip() == parent
    assert git('rev-parse', commit + '^{tree}').decode().strip() == record['candidate_tree']
    assert not git('diff', '--cached', '--name-only').strip()
    assert set(git('diff', '--name-only', parent, commit).decode().splitlines()) == set(record['paths'])
    assert not git('diff', '--check', parent, commit)
    differences = git('diff', '--name-only', record['review_base'], parent).decode().splitlines()
    assert set(differences) == set(record['parent_changes_since_independent_review'])
    assert all(path.endswith('.md') for path in differences)
    evidence = json.loads((repo / record['execution_evidence']).read_text(encoding='utf-8'))
    full = evidence['full']
    assert len(full) == 1 and full[0]['tests'] == '28839'
    assert all(full[0][field] == '0' for field in ('errors', 'failures', 'skipped'))
    hashes = evidence['input_files']
    assert set(record['paths']) == set(hashes) | {review, 'docs/collaboration/assignments.md'}
    for path, expected in hashes.items():
        assert lf_digest(git('show', f'{commit}:{path}')) == expected, path
        assert lf_digest((repo / path).read_bytes()) == expected, path
    review_blob = git('show', f'{commit}:{review}')
    assert lf_digest(review_blob) == lf_digest((repo / review).read_bytes())
    assert 'GS04-R1: 검토 범위에서 수락 가능 / 제품 OPEN 0' in review_blob.decode('utf-8')


def verify_prior_ci():
    query = subprocess.run(
        [str(repo / '.venv/Scripts/python.exe'), 'build/q-ci-read.py', parent, '--jobs'],
        cwd=repo, env=env, capture_output=True, text=True, encoding='utf-8',
        check=True, timeout=55,
    )
    rows = [json.loads(line) for line in query.stdout.splitlines() if line.strip()]
    runs = [item for row in rows for item in row.get('runs', [])]
    jobs = [item for row in rows for item in row.get('jobs', [])]
    assert len(runs) == 1 and runs[0]['url'].endswith('/45750864587'), rows
    assert runs[0]['head_sha'] == parent, runs
    assert runs[0]['status'] == 'completed' and runs[0]['conclusion'] == 'success', runs
    assert len(jobs) == 3 and {job['name'] for job in jobs} == {
        'core (3.11)', 'core (3.13)', 'optional-runtime',
    }, jobs
    assert all(job['status'] == 'completed' and job['conclusion'] == 'success' for job in jobs), jobs
    return rows


verify_tree()
prior_ci = verify_prior_ci()
message = git('show', '-s', '--format=%B', commit)
assert message.decode('utf-8') == record['actual_commit_message']
assert not git('interpret-trailers', '--parse', data=message).strip()
assert not re.search(rb'co-authored|signed-off|generated with|claude\.com', message, re.I)
print('ACTUAL_COMMIT_MESSAGE\n' + message.decode('utf-8'), flush=True)
local_before = git('rev-parse', 'HEAD').decode().strip()
remote_before = remote_main()
assert remote_before in {parent, commit}, remote_before
if local_before == parent:
    git('update-ref', 'refs/heads/main', commit, parent)
    git('reset', '-q')
assert not git('diff', '--cached', '--name-only').strip()
if remote_before == parent:
    push = subprocess.run(
        ['git', '-c', 'credential.interactive=false', 'push', url, f'{commit}:refs/heads/main'],
        cwd=repo, env=env, capture_output=True, text=True, encoding='utf-8', timeout=55,
    )
    (out / 'gs04a-push.log').write_text(push.stdout + push.stderr, encoding='utf-8')
    print(push.stdout + push.stderr, flush=True)
    assert push.returncode == 0, push.returncode
assert remote_main() == commit
git('fetch', url, 'main:refs/remotes/origin/main')
assert git('rev-parse', 'refs/remotes/origin/main').decode().strip() == commit
result = {**record, 'main_ref_updated': True, 'remote_main': commit, 'prior_ci': prior_ci}
(out / 'gs04a-published.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(f'PUSHED {commit} / tree {record["candidate_tree"]}', flush=True)
