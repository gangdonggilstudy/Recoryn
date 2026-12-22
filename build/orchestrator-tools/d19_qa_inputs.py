"""Build the D19 exact-tree QA inputs and manifest (no QA execution, no Git ref/index changes).

Usage: python -I d19_qa_inputs.py <tool_dir> <out_dir> <evidence_dir_name> <expected_count>

Inputs are frozen LF bytes: the 4 author/companion candidates and the 4 reviewed documents.
Writes into <out_dir>: tree.tar, qa-member-map.json, qa-base-member-map.json, qa-tree-proof.json,
base-commit.payload, independent-review.md, selected-evidence.json, manifest.json.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
EVIDENCE = REPO / 'build' / sys.argv[3]
EXPECTED = int(sys.argv[4])
CAND = 'build/g09a-profile-shape-d19-implementation/candidate/'
DOCS = 'build/orchestrator-d01-handoff/d19-docs-review-candidate-r4/'
SOURCES = {
    'src/recoryn/schema.py': CAND + 'src/recoryn/schema.py',
    'tests/unit/test_schema_catalog.py': CAND + 'tests/unit/test_schema_catalog.py',
    'tests/fixtures/g09_inventory_native_memory_literals_v1.json':
        CAND + 'tests/fixtures/g09_inventory_native_memory_literals_v1.json',
    'tests/property/test_management_wire_case_space.py':
        'build/g09a-profile-shape-d19-root-companion/candidate/tests/property/'
        'test_management_wire_case_space.py',
    'docs/collaboration/assignments.md': DOCS + 'assignments.md',
    'docs/implementation/v1-gap-plan.md': DOCS + 'v1-gap-plan.md',
    'docs/testing/g09-migration-backup-cases.md': DOCS + 'g09-migration-backup-cases.md',
    'docs/reviews/g09a-profile-shape-d19-review.md': DOCS + 'g09a-profile-shape-d19-review.md',
}


def git(*args, input=None, env=None):
    return subprocess.run(['git', *args], cwd=REPO, input=input, env=env,
                          capture_output=True, check=True).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def contract_literals():
    tree = ast.parse((TOOL / 'qa_contract.py').read_text(encoding='utf-8'))
    values = {}
    for node in tree.body:
        targets = [node.target] if isinstance(node, ast.AnnAssign) else getattr(node, 'targets', [])
        for target in targets:
            if isinstance(target, ast.Name) and target.id in {
                    'BASE', 'BASE_TREE', 'SOURCE_SHA', 'UNIT_SHA', 'COMPANION_SHA',
                    'NATIVE_FIXTURE_SHA', 'DOCUMENT_SHA256', '_PROFILE_SHAPE_SELECTED_SCOPE_FACTS'}:
                values[target.id] = ast.literal_eval(node.value)
    return values


def raw_map(treeish):
    rows = git('ls-tree', '-r', '-z', '--full-tree', treeish).split(b'\0')
    entries = []
    for row in rows:
        if not row:
            continue
        meta, path = row.split(b'\t', 1)
        mode, kind, oid = meta.decode().split()
        assert kind == 'blob' and mode in {'100644', '100755'}, (path, mode, kind)
        entries.append((path.decode('utf-8'), mode, oid))
    batch = git('cat-file', '--batch', input=''.join(e[2] + '\n' for e in entries).encode())
    files, offset = {}, 0
    for path, mode, oid in entries:
        header_end = batch.index(b'\n', offset)
        got_oid, kind, size = batch[offset:header_end].decode().split()
        assert got_oid == oid and kind == 'blob'
        data = batch[header_end + 1:header_end + 1 + int(size)]
        offset = header_end + 1 + int(size) + 1
        files[path] = {'bytes': len(data), 'raw_sha256': sha(data),
                       'lf_sha256': sha(data.replace(b'\r\n', b'\n')), 'git_blob_oid': oid,
                       'git_mode': mode}
    return files


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n',
                    encoding='utf-8', newline='\n')
    return {'path': str(path), 'raw_sha256': sha(path.read_bytes())}


c = contract_literals()
BASE = c['BASE']
assert git('rev-parse', 'HEAD').decode().strip() == BASE, 'HEAD must equal pinned BASE'
assert git('rev-parse', BASE + '^{tree}').decode().strip() == c['BASE_TREE']
assert all(type(v) is str for v in c['DOCUMENT_SHA256'].values()), 'documents not pinned'
assert not OUT.exists() and not EVIDENCE.exists()
OUT.mkdir(parents=True)

expected_pin = dict(c['DOCUMENT_SHA256'])
expected_pin.update({'src/recoryn/schema.py': c['SOURCE_SHA'],
                     'tests/unit/test_schema_catalog.py': c['UNIT_SHA'],
                     'tests/property/test_management_wire_case_space.py': c['COMPANION_SHA'],
                     'tests/fixtures/g09_inventory_native_memory_literals_v1.json':
                         c['NATIVE_FIXTURE_SHA']})
index = Path(tempfile.mkdtemp(prefix='recoryn-d19-qa-index-')) / 'index'
env = {**os.environ, 'GIT_INDEX_FILE': str(index)}
git('read-tree', BASE, env=env)
for path, source in SOURCES.items():
    data = (REPO / source).read_bytes()
    assert b'\r' not in data and sha(data) == expected_pin[path], 'pin mismatch: ' + path
    blob = git('hash-object', '-w', '--no-filters', '--stdin', input=data).decode().strip()
    git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (blob, path), env=env)
tree = git('write-tree', env=env).decode().strip()
assert set(git('diff', '--name-only', BASE, tree).decode().splitlines()) == set(SOURCES)

tar = git('-c', 'core.autocrlf=false', '-c', 'core.eol=lf', 'archive', '--format=tar', tree)
(OUT / 'tree.tar').write_bytes(tar)
files, base_files = raw_map(tree), raw_map(BASE)
payload = git('cat-file', 'commit', BASE)
assert hashlib.sha1(b'commit ' + str(len(payload)).encode() + b'\0' + payload).hexdigest() == BASE
(OUT / 'base-commit.payload').write_bytes(payload)
member_map = write_json(OUT / 'qa-member-map.json', {'format': 'recoryn-raw-map-v1', 'files': files})
base_map = write_json(OUT / 'qa-base-member-map.json',
                      {'format': 'recoryn-raw-map-v1', 'files': base_files})
proof = write_json(OUT / 'qa-tree-proof.json', {
    'format': 'recoryn-git-tree-proof-v1', 'BASE': BASE, 'base_tree': c['BASE_TREE'],
    'tree': tree, 'archive_raw_sha256': sha(tar),
    'member_map_raw_sha256': member_map['raw_sha256'],
    'base_member_map_raw_sha256': base_map['raw_sha256'],
    'changed_paths': sorted(SOURCES), 'created_by': 'rcy-claude04'})
review = OUT / 'independent-review.md'
review.write_bytes((REPO / SOURCES['docs/reviews/g09a-profile-shape-d19-review.md']).read_bytes())
selected = write_json(OUT / 'selected-evidence.json', {
    'profile_shape_selected_scope': c['_PROFILE_SHAPE_SELECTED_SCOPE_FACTS'],
    'accepted_by': 'rcy-claude04',
    'author_evidence': {'resume-r3': 'build/g09a-profile-shape-d19-implementation/resume-r3/',
                        'combined797-r1': 'build/g09a-profile-shape-d19-implementation/combined797-r1/',
                        'mutation20-r1': 'build/g09a-profile-shape-d19-implementation/mutation20-r1/'},
    'independent': {'product_review': 'R1 7be0ca03 + R2 89fd6631 ACCEPTABLE',
                    'mutation_audit': '49acb2d4 ACCEPTABLE', 'docs': 'D19-DOCS-R1..R3'}})
python = REPO / '.venv/Scripts/python.exe'
manifest = {
    'format': 'recoryn-profile-shape-d19-qa-input-v1',
    'approved_for_full_by_orchestrator': True, 'approver': 'rcy-claude04',
    'BASE': BASE, 'tree': tree, 'scope': sorted(SOURCES),
    'repository_root': str(REPO), 'python': str(python), 'python_raw_sha256': sha(python.read_bytes()),
    'archive': {'path': str(OUT / 'tree.tar'), 'raw_sha256': sha(tar)},
    'member_map': member_map, 'base_member_map': base_map, 'tree_proof': proof,
    'base_commit_payload': {'path': str(OUT / 'base-commit.payload'), 'raw_sha256': sha(payload)},
    'independent_review': {'path': str(review), 'raw_sha256': sha(review.read_bytes())},
    'selected_evidence': selected,
    'independent_review_accepted_by_orchestrator': True,
    'selected_evidence_accepted_by_orchestrator': True,
    'workflow_raw_sha256': files['.github/workflows/core.yml']['raw_sha256'],
    'helper_hashes': {name: sha((TOOL / name).read_bytes()) for name in (
        'qa_contract.py', 'qa_runner.py', 'qa_audit.py', 'qa_pytest_trace.py', 'qa_origin.py')},
    'evidence': str(EVIDENCE), 'stage_timeout_seconds': 900, 'full_timeout_seconds': 7200,
    'expected_collection_count': EXPECTED,
}
ref = write_json(OUT / 'manifest.json', manifest)
print(json.dumps({'tree': tree, 'files': len(files), 'base_files': len(base_files),
                  'nonowned': len(set(files) - set(SOURCES)), 'manifest': ref,
                  'expected_collection_count': EXPECTED}, indent=2))
