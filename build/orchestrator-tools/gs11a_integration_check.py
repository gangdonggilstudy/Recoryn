"""Verify the frozen GS11a delivery on the current published GS04a base."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import time
from xml.etree import ElementTree
from zipfile import ZipFile


repo = Path(__file__).resolve().parents[2]
author = repo / 'build/gs11a-resume-64393bb3e6'
evidence_root = repo / 'build/gs11a-x00-review'
python = str(repo / '.venv/Scripts/python.exe')
parent = 'b30b3a7b7223fa20ca19ae17fe1975aa80e598f2'
delivery_hash = 'bb1ecdb5613628e341cdd74f33de69074ef59cdd7edf152887ff1fe3e8405f87'
author_report_hash = '300be01e35de0f9c100e9603fc47d7fbcf6c1d209e290c69df08ffa80868c541'
document = 'docs/testing/gs11-deletion-history-scale-cases.md'
a11y = 'tests/ui/test_basis_a11y_ui.py'
l003 = 'tests/ui/test_local_server_notice_ui.py'

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--l003-source', type=Path)
parser.add_argument('--l003-sha256')
args = parser.parse_args()
if (args.l003_source is None) != (args.l003_sha256 is None):
    parser.error('the L003 fixture path and LF SHA-256 must be paired')


def lf(data):
    return data.replace(b'\r\n', b'\n')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=repo)


def read_pinned(name, expected):
    data = lf((author / name).read_bytes())
    assert sha(data) == expected, name
    return json.loads(data.decode('utf-8-sig'))


delivery = read_pinned('delivery-effective26-hashes.json', delivery_hash)
source = read_pinned('final.json', author_report_hash)
assert source['full'] == {'tests': 29046, 'failed': 0, 'errors': 0, 'skipped': 0}
assert source['runtime_source_test_hashes_match']
assert source['temp_patch26']['path'] == a11y
assert {**source['files_lf_sha256'], a11y: source['temp_patch26']['patched_lf']} == delivery
assert len(delivery) == 26
assert git('rev-parse', 'HEAD').decode().strip() == parent
author_tree = Path(source['ci_root']).resolve()
assert author_tree.is_relative_to(Path(tempfile.gettempdir()).resolve())
base_changes = git('diff', '--name-only', source['base'], parent).decode().splitlines()
assert not set(delivery).intersection(base_changes)

evidence_root.mkdir(parents=True, exist_ok=True)
root = Path(tempfile.mkdtemp(prefix='recoryn-gs11a-x00-'))
out = evidence_root / root.name
out.mkdir()
tree = root / 'tree'
tree.mkdir()
archive = git('archive', '--format=tar', parent)
with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
    tar.extractall(tree, filter='data')
baseline_files = {p.relative_to(tree).as_posix(): sha(p.read_bytes())
                  for p in tree.rglob('*') if p.is_file()}
for name, expected in delivery.items():
    frozen = author_tree / name
    payload = lf(frozen.read_bytes())
    if name == document:
        appended = lf((repo / name).read_bytes())
        assert appended.startswith(payload)
        payload = appended
    assert sha(payload) == expected, name
    if name != a11y:
        assert sha(lf((repo / name).read_bytes())) == expected, name
    target = tree / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)

if args.l003_source is not None:
    test = args.l003_source.resolve(strict=True)
    assert test.is_relative_to(Path(tempfile.gettempdir()).resolve())
    assert test.name == Path(l003).name and l003 not in delivery
    payload = lf(test.read_bytes())
    assert sha(payload) == args.l003_sha256
    original = (tree / l003).read_bytes()
    assert sha(original) == baseline_files[l003]
    assert payload != lf(original)
    (tree / l003).write_bytes(payload)
    delivery[l003] = args.l003_sha256

all_hashes = {p.relative_to(tree).as_posix(): sha(p.read_bytes())
              for p in tree.rglob('*') if p.is_file()}
assert set(all_hashes) == set(baseline_files) | set(delivery)
assert {name for name, h in all_hashes.items() if baseline_files.get(name) != h} == set(delivery)
assert all(all_hashes[name] == h for name, h in delivery.items())

env = dict(os.environ)
env.update(
    PYTHONPATH=str(tree / 'src'), MYPYPATH=str(tree / 'src'),
    QT_QPA_PLATFORM='offscreen', HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
    PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1',
    PIP_NO_INDEX='1', PIP_DISABLE_PIP_VERSION_CHECK='1',
    GS11_REVIEW_SRC=str(tree / 'src'),
)
state = {
    'base': parent, 'author_base': source['base'], 'delivery_manifest_lf': delivery_hash,
    'author_report_lf': author_report_hash, 'root': str(tree), 'evidence': str(out),
    'base_changes': base_changes, 'overlay': delivery, 'candidate_files': all_hashes,
    'runs': [], 'status': 'RUNNING',
}
if args.l003_source is not None:
    state['integration_fixture'] = {'path': l003, 'sha256': args.l003_sha256,
                                    'source': str(args.l003_source.resolve())}


def write_state():
    path = evidence_root / 'state.json'
    payload = json.dumps(state, indent=2) + '\n'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(payload, encoding='utf-8')
    temporary.replace(path)
    (out / 'state.json').write_text(payload, encoding='utf-8')


def run(name, *args):
    started = time.monotonic()
    with (out / f'{name}.log').open('w', encoding='utf-8') as log:
        result = subprocess.run([python, *args], cwd=tree, env=env, stdout=log,
                                stderr=subprocess.STDOUT, timeout=7200)
    state['runs'].append({'name': name, 'exit': result.returncode,
                          'seconds': time.monotonic() - started, 'argv': args})
    write_state()
    print(name, result.returncode, flush=True)
    return result.returncode


origin = root / 'origin.py'
origin.write_text('''import importlib
import multiprocessing
import os
from pathlib import Path

def probe():
    src = Path(os.environ['GS11_REVIEW_SRC']).resolve()
    for name in ('recoryn', 'recoryn.storage.library', 'recoryn.jobs', 'recoryn.ui.main'):
        path = Path(importlib.import_module(name).__file__).resolve()
        assert path.is_relative_to(src), path
        print(name, path, flush=True)
    assert Path.cwd().resolve() == src.parent

if __name__ == '__main__':
    probe()
    child = multiprocessing.get_context('spawn').Process(target=probe)
    child.start()
    child.join(30)
    if child.is_alive():
        child.terminate()
        child.join()
        raise RuntimeError('spawn origin check timed out')
    assert child.exitcode == 0, child.exitcode
''', encoding='utf-8')

write_state()
print('EVIDENCE', out, flush=True)
try:
    assert run('origin', str(origin)) == 0
    run('ruff', '-m', 'ruff', 'check', 'src', 'tests', 'scripts', 'packaging')
    run('format', '-m', 'ruff', 'format', '--check', 'src', 'tests', 'scripts', 'packaging')
    run('mypy', '-m', 'mypy', 'src/recoryn', 'scripts', 'packaging')
    pytest = ('-m', 'pytest', '-q', '-c', str(tree / 'pyproject.toml'), '-p', 'no:cacheprovider',
              '-W', 'error::ResourceWarning', '--rootdir', str(tree))
    run('gs04-cross', *pytest, '--basetemp', str(root / 'gs04-temp'),
        '--junitxml', str(out / 'gs04-cross.xml'),
        'tests/ui/test_local_server_notice_ui.py', 'tests/ui/test_provider_facts_ui.py',
        'tests/ui/test_managed_install_ui.py', 'tests/unit/test_provider_facts.py',
        'tests/unit/test_summary_templates.py', 'tests/property/test_provider_facts_case_space.py')
    cov = out / 'coverage.json'
    run('full', *pytest, '--basetemp', str(root / 'full-temp'), '--junitxml', str(out / 'full.xml'),
        '--cov=recoryn', '--cov-branch', '--cov-report=term-missing',
        f'--cov-report=json:{cov}', '--cov-fail-under=85')
    if cov.exists():
        run('coverage', 'scripts/check_coverage.py', str(cov))
    dist = out / 'dist'
    run('wheel', '-m', 'pip', 'wheel', '--no-deps', '--no-build-isolation',
        '--no-cache-dir', '--wheel-dir', str(dist), '.')
    wheels = list(dist.glob('*.whl'))
    if len(wheels) == 1:
        with ZipFile(wheels[0]) as wheel:
            product = [name for name in delivery if name.startswith('src/')]
            assert all(wheel.read(name.removeprefix('src/')) == (tree / name).read_bytes()
                       for name in product)
        state['wheel_sha256'] = sha(wheels[0].read_bytes())
        state['wheel_exact_product_files'] = len(product)
    for name in ('full', 'gs04-cross'):
        path = out / f'{name}.xml'
        if path.exists():
            fields = ('tests', 'failures', 'errors', 'skipped')
            state[f'{name}_junit'] = [{f: int(row.attrib[f]) for f in fields}
                                      for row in ElementTree.parse(path).iter('testsuite')]
    assert all(sha((tree / name).read_bytes()) == h for name, h in all_hashes.items())
    expected = {'origin', 'ruff', 'format', 'mypy', 'gs04-cross', 'full', 'coverage', 'wheel'}
    state['status'] = ('PASSED' if expected == {r['name'] for r in state['runs'] if r['exit'] == 0}
                       and 'wheel_sha256' in state else 'FAILED')
finally:
    if state['status'] == 'RUNNING':
        state['status'] = 'INCOMPLETE'
    write_state()
print(state['status'], flush=True)
raise SystemExit(state['status'] != 'PASSED')
