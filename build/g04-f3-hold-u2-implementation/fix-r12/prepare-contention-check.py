from pathlib import Path
import hashlib,json,subprocess,sys
s=Path(__file__).resolve().parent
# The same transparent observer can run against the old library without adding behavior.
p=s/'candidate/tests/integration/test_commit_publish_races.py';b=p.read_text('utf8')
a='real_wait = library_module._entry_wait';assert b.count(a)==1
b=b.replace(a,'real_wait = getattr(library_module, "_entry_wait", library_module._registration_wait)')
a='local.setattr(library_module, "_entry_wait", wait)';assert b.count(a)==1
b=b.replace(a,'local.setattr(library_module, "_entry_wait", wait, raising=False)')
old=p.read_bytes();p.write_bytes(b.encode())
load=s/'candidate/tests/integration/test_management_commit_isolation.py';text=load.read_text('utf8')
for a,z in [(f'LF blob is {len(old)} bytes',f'LF blob is {len(p.read_bytes())} bytes'),(f'len(literal) == {len(old)}',f'len(literal) == {len(p.read_bytes())}'),(hashlib.sha256(old).hexdigest(),hashlib.sha256(p.read_bytes()).hexdigest())]:
 assert text.count(a)==1;text=text.replace(a,z)
load.write_bytes(text.encode())
for label in ('before-contention-r1','after-contention-r1'):
 nodes=['test_review_contention.py::test_contention['+mode+']' for mode in ('root','S','root-after-R','budget','uncertain','capture-default')]
 path=s/(label+'-nodes.json');path.write_text(json.dumps(nodes),'utf8')
 subprocess.run([sys.executable,'-I','-B',str(s/'prepare-run.py'),label,str(path),'crlf'],check=True)
 e=s/label;inp=json.loads((e/'input.json').read_text('utf8'))
 hand='''import pytest
from tests.integration import test_commit_publish_races as hand
@pytest.mark.parametrize("mode",["root","S","root-after-R","budget","uncertain","capture-default"])
def test_contention(tmp_path,monkeypatch,mode):
    hand._r12_entry_wait_case(tmp_path,monkeypatch,mode)
'''
 name='test_review_contention.py';q=e/'tree'/name;q.write_bytes(hand.encode().replace(b'\n',b'\r\n'));inp['overlay'][name]=hashlib.sha256(q.read_bytes()).hexdigest()
 if label.startswith('before'):
  name='src/recoryn/storage/library.py';original=(s.parent/'fix-r11/candidate'/name).read_bytes();q=e/'tree'/name;q.write_bytes(original.replace(b'\n',b'\r\n'));inp['overlay'][name]=hashlib.sha256(q.read_bytes()).hexdigest();inp['canonical_LF_candidate19'][name]=hashlib.sha256(original).hexdigest()
 inp['purpose']='R12 same hand, before/after only library source; formal denominator0'
 (e/'input.json').write_text(json.dumps(inp,indent=2)+'\n','utf8')
print('two immutable six-subtrace probes pinned before import')
