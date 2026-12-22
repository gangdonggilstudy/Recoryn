"""Freeze BASE comparison and at most ten finite single-span mutants."""
import ast
import hashlib
import json
from pathlib import Path
import tarfile

H=Path(__file__).resolve().parent
REPO=H.parents[1]
A=REPO/'build/g04-f3-hold-u2-implementation'
S=A/'stage-4-r4'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())
with tarfile.open(H/'base.tar') as t:
    members={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
overlay={n:(S/'candidate'/n).read_bytes() for n in read(H/'inputs.json')['candidate']}
site=str(REPO/'.venv/Lib/site-packages')
baseold=read(A/'stage-4-r3-cont/base2282-r1/input.json')
ev=H/'base-common2282';ev.mkdir();tree=ev/'tree';tree.mkdir()
for n,b in members.items():
    p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
spec={'tree':str(tree),'evidence':str(ev),'site_packages':site,'files':{n:sha(b) for n,b in members.items()},'selection':baseold['selection'],'required_nodes':baseold['required_nodes'],'timeout':1500}
assert len(spec['required_nodes'])==2282
save(ev/'spec.json',spec)

proposed=read(S/'mutation-proposals.json')['sites']
sites=[dict(m, label='RM'+str(i+1).zfill(2)) for i,m in enumerate(proposed)]
sites.extend([
    {'label':'RM07','path':'src/recoryn/storage/_library_db.py','class':'_SQLAccess','function':'commit','old':'        self.run(operation)\n','new':'        operation()  # mutant: root held during COMMIT\n','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'tests/integration/test_management_commit_isolation.py::test_management_isolation[G04-HU2-I06]','expected_goal':'root-SQL guard or held-root COMMIT prevents intended PCM-before-release; earlier guard is MASKED'},
    {'label':'RM08','path':'src/recoryn/storage/library.py','class':'Library','function':'_sql_section','old':'                    self._sql_fenced.add(session_id)\n','new':'                    pass  # mutant: lose uncertainty fence\n','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'tests/integration/test_commit_publish_races.py::test_commit_publish_race[G04-HU2-P13]','expected_goal':'actual RAM-publication exception must retain uncertainty fence'},
    {'label':'RM09','path':'src/recoryn/storage/library.py','class':'Library','function':'_register_chunk','old':'                    permit_error.sqlite_errorcode = sqlite3.SQLITE_BUSY\n','new':'                    permit_error.sqlite_errorcode = sqlite3.SQLITE_LOCKED\n','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'tests/integration/test_management_commit_isolation.py::test_management_deadline[G04-HU2-D10]','expected_goal':'register permit-only exact BUSY code5, not native LOCKED6'},
    {'label':'RM10','path':'src/recoryn/storage/library.py','class':'Library','function':'__init__','old':'CREATE TABLE IF NOT EXISTS sessions (','new':'CREATE  TABLE IF NOT EXISTS sessions (','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'test_review_ddl_policy.py::test_ddl_bytes_equal_base','expected_goal':'POLICY_AUDIT_ONLY: exact original DDL string bytes, whitespace included'},
])
manifest=[];pipeline=[]
for m in sites:
    n=m['path'];raw=overlay[n];text=raw.decode()
    module=ast.parse(text)
    cls=next(x for x in module.body if isinstance(x,ast.ClassDef) and x.name==m['class'])
    fn=next(x for x in cls.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==m['function'])
    lines=text.splitlines(keepends=True);start=sum(map(len,lines[:fn.lineno-1]));end=sum(map(len,lines[:fn.end_lineno]))
    scope=text[start:end];assert scope.count(m['old'])==1,m['label']
    at=start+scope.index(m['old']);newtext=text[:at]+m['new']+text[at+len(m['old']):]
    assert newtext[:at]+m['old']+newtext[at+len(m['new']):]==text
    ast.parse(newtext)
    ev=H/m['label'];ev.mkdir();tree=ev/'tree';tree.mkdir()
    content=dict(members);content.update(overlay);content[n]=newtext.encode()
    if m['label']=='RM10':
        bt=ast.parse(members[n].decode())
        expected=[x.value for x in ast.walk(bt) if isinstance(x,ast.Constant) and isinstance(x.value,str) and 'CREATE TABLE IF NOT EXISTS sessions (' in x.value]
        assert len(expected)==1
        probe="import ast\nfrom pathlib import Path\nEXPECTED="+repr(expected[0])+"\ndef test_ddl_bytes_equal_base():\n    t=ast.parse(Path('src/recoryn/storage/library.py').read_bytes())\n    actual=[x.value for x in ast.walk(t) if isinstance(x,ast.Constant) and isinstance(x.value,str) and 'CREATE' in x.value and 'sessions (' in x.value]\n    assert actual == [EXPECTED], 'DDL_LITERAL_BYTES_MUST_EQUAL_BASE'\n"
        content['test_review_ddl_policy.py']=probe.encode()
    for p,b in content.items():
        target=tree/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
    record={**m,'old_source_sha256':sha(raw),'mutant_source_sha256':sha(newtext.encode()),'span_start_char':at,'span_old_length':len(m['old']),'span_new_length':len(m['new']),'reverse_restores_original':True,'executed':False}
    save(ev/'patch.json',record);(ev/'forward.patch.txt').write_bytes((m['old']+'\n--- REPLACE WITH ---\n'+m['new']).encode())
    spec={'tree':str(tree),'evidence':str(ev),'site_packages':site,'files':{n:sha(b) for n,b in content.items()},'selection':[m['control'],m['target']],'required_nodes':[m['control'],m['target']],'timeout':180}
    save(ev/'spec.json',spec);pipeline.append(str(ev/'spec.json'));manifest.append(record)
save(H/'mutant-manifest.json',manifest)
save(H/'followup-pipeline.json',[str(H/'base-common2282/spec.json'),*pipeline])
print(json.dumps({'base_common':2282,'mutant_sites':len(sites),'single_span_reverse_equal':True}))
