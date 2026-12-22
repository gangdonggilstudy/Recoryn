"""Read-only Git verification of the four-document H-P02 candidate."""
from __future__ import annotations

import hashlib
import json
import posixpath
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[2]
TREE = '55a89e27c6dcf9c71568bc5bc47c404d4677d47e'
BASE = '7420a4e247274f3a6ed3c67e842c3406a566df0e'
FILES = ['docs/collaboration/assignments.md',
         'docs/collaboration/orchestrator-handoff-h02.md',
         'docs/implementation/v1-gap-plan.md',
         'docs/implementation/s3-bundle-plan.md']

def git(*args: str) -> bytes:
    return subprocess.check_output(['git', *args], cwd=REPO)

assert git('rev-parse', 'HEAD').decode().strip() == BASE
changed=git('diff', '--name-only', BASE, TREE).decode().splitlines()
assert set(changed) == set(FILES), changed
assert not git('diff', '--cached', '--name-only').strip()
subprocess.run(['git','diff','--check',BASE,TREE],cwd=REPO,check=True)
listing = set(git('ls-tree','-r','--name-only',TREE).decode().splitlines())
hashes={}
working_hashes={}
checked=[]
for name in FILES:
    blob=git('show',TREE+':'+name)
    work=(REPO/name).read_bytes().replace(b'\r\n',b'\n')
    normalized=blob.replace(b'\r\n',b'\n')
    if name == FILES[0]:
        without_gs11=lambda data: b'\n'.join(line for line in data.splitlines() if not line.startswith(b'| GS11 /'))
        assert without_gs11(normalized)==without_gs11(work),name
    else:
        assert normalized == work, name
    hashes[name]=hashlib.sha256(normalized).hexdigest()
    working_hashes[name]=hashlib.sha256(work).hexdigest()
    for match in re.finditer(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)',blob.decode('utf-8')):
        target=match[1].strip().split('#',1)[0]
        if not target or '://' in target or target.startswith('mailto:'):continue
        target=unquote(target.strip('<>'))
        resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),target))
        assert resolved in listing,(name,target,resolved)
        checked.append({'source':name,'target':target,'resolved':resolved})
assert hashes[FILES[1]]=='76a0e5e8102fbc6992c8ab1b7d710ab70f766f7a7679f730eb04881b3c8f3a6b'
out=Path(tempfile.mkdtemp(prefix='recoryn-h-p02-docs-'))
result={'base':BASE,'tree':TREE,'files_sha256_lf':hashes,
        'working_files_sha256_lf':working_hashes,
        'excluded_working_delta':'GS11 row only: scope decision belongs to GS-P11a, not H-P02',
        'changed_files':changed,'local_links_checked':len(checked),'links':checked,
        'shared_index_staged_paths':[],'product_test_changes_in_tree':[],
        'document_gate':'PASS','runtime_tests':'NOT_RUN: documentation-only unit',
        'independent_review':'PENDING: w5:p8, X00-authored handoff/assignment additions',
        'preceding_ci':'PENDING: 45714605921, push prohibited until success'}
(out/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'evidence':str(out/'report.json'),**result},ensure_ascii=False,indent=2))
