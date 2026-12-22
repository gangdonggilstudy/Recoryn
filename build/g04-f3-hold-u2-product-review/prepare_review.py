"""Read-only git archive, immutable inputs and owned independent copies."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile

H=Path(__file__).resolve().parent
REPO=H.parents[1]
A=REPO/'build/g04-f3-hold-u2-implementation'
S=A/'stage-4-r4'
BASE='cf1e561f8972f19c72f1417590fca8e69cdb6cde'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())

assert sha((A/'report.md').read_bytes())=='a275284c2586a032ffd4dbbb15958755ca986f39cf65b31e4c0db1cdf997881c'
pins={str(p.relative_to(REPO)):sha(p.read_bytes()) for p in (A/'report.md',A/'seal.json',A/'plan-r3.md',A/'plan-r4.md',A/'hand-oracle.json',REPO/'build/g04-f3-hold-u2-scope/proposal-r2.md',REPO/'build/g04-f3-hold-u2-scope/adopted.json',S/'mutation-proposals.json')}
candidate={p.relative_to(S/'candidate').as_posix():p.read_bytes() for p in (S/'candidate').rglob('*') if p.is_file()}
assert len(candidate)==15
author=read(S/'final2338-r1/input.json')
assert {n:sha(b) for n,b in candidate.items()}==author['overlay']
archive=H/'base.tar'
with archive.open('xb') as f:
    subprocess.run(['git','-c','core.autocrlf=false','archive',BASE],cwd=REPO,stdout=f,stderr=subprocess.PIPE,check=True)
with tarfile.open(archive) as t:
    members={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert len(members)==469
assert {n:sha(b) for n,b in members.items()}==author['base_files']
new=read(S/'new89-r2/input.json')
expected={f'G04-HU2-{axis}{i:02}' for axis,count in [('L',24),('A',12),('D',12),('I',14),('P',24)] for i in range(1,count+1)}
newids={x.split('[')[-1][:-1] for x in new['required_nodes'] if '[' in x}
assert newids==expected and len(new['required_nodes'])==89
assert len(author['required_nodes'])==len(set(author['required_nodes']))==2338
diffs=[]
for n,b in candidate.items():
    diffs.extend(difflib.unified_diff(members.get(n,b'').decode().splitlines(True),b.decode().splitlines(True),'BASE/'+n,'candidate/'+n))
(H/'candidate-vs-base.patch').write_bytes(''.join(diffs).encode())
save(H/'inputs.json',{'BASE':BASE,'fixed_inputs':pins,'plan_sha256':sha((H/'plan.md').read_bytes()),'archive_sha256':sha(archive.read_bytes()),'member_map':{n:sha(b) for n,b in members.items()},'candidate':{n:sha(b) for n,b in candidate.items()},'new89':new['required_nodes'],'regression2338':author['required_nodes'],'nonoverlay458':sum(n not in candidate for n in members),'existing_overlay11':sum(n in candidate for n in members),'new_files4':len(set(candidate)-set(members))})
pipeline=[]
for label,mode,selection,required,overlay in (
    ('lf-new89','LF',new['selection'],new['required_nodes'],True),
    ('lf-regression2338','LF',author['selection'],author['required_nodes'],True),
    ('crlf-new89','CRLF',new['selection'],new['required_nodes'],True),
    ('crlf-regression2338','CRLF',author['selection'],author['required_nodes'],True),
):
    ev=H/label;ev.mkdir();tree=ev/'tree';tree.mkdir()
    for n,b in members.items():
        p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    assert all((tree/n).read_bytes()==b for n,b in members.items())
    content=dict(members)
    if overlay:content.update(candidate)
    converted={}
    for n,b in content.items():
        raw=b
        if mode=='CRLF' and n.endswith('.py'):
            assert b'\r' not in b,n
            raw=b.replace(b'\n',b'\r\n')
            assert raw.replace(b'\r\n',b'\n')==b
            converted[n]={'original_sha256':sha(b),'crlf_sha256':sha(raw)}
        p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        content[n]=raw
    save(ev/'newline-map.json',converted)
    spec={'BASE':BASE,'tree':str(tree),'evidence':str(ev),'site_packages':str(REPO/'.venv/Lib/site-packages'),'selection':selection,'required_nodes':required,'files':{n:sha(b) for n,b in content.items()},'timeout':1800,'mode':mode}
    save(ev/'spec.json',spec);pipeline.append(str(ev/'spec.json'))
save(H/'normal-pipeline.json',pipeline)
print(json.dumps({'inputs_sha256':sha((H/'inputs.json').read_bytes()),'candidate15':len(candidate),'archive469':len(members),'normal_runs':len(pipeline)}))
