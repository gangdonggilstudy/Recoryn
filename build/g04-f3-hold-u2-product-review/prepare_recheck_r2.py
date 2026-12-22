"""Pre-import R2 pins, narrow diffs, new isolated copies and literal fault plans."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

H=Path(__file__).resolve().parent
R=H/'recheck-r2-evidence';R.mkdir()
repo=H.parents[1];A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r1'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as out:out.write((json.dumps(v,indent=2)+'\n').encode())
assert sha((A/'report.md').read_bytes())=='1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774'
assert sha((H/'report.md').read_bytes())=='4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e'
pins={str(p.relative_to(repo)):sha(p.read_bytes()) for p in [A/'report.md',A/'seal.json',F/'static-audit.json',F/'embedded-hash-audit.json',F/'masked-guard-addendum.json',F/'mutation-proposals.json',F/'candidate-r2.diff',H/'report.md',H/'seal.json',H/'recheck-r2-plan.md']}
old=read(H/'inputs.json')['candidate'];overlay={n:(F/'candidate'/n).read_bytes() for n in old}
changed=[n for n,b in overlay.items() if sha(b)!=old[n]]
assert set(changed)=={'src/recoryn/storage/_library_db.py','src/recoryn/storage/_coordination.py','tests/unit/test_library_db_lanes.py','tests/integration/test_management_commit_isolation.py'}
diff=[]
for n in changed:
    before=(A/'stage-4-r4/candidate'/n).read_bytes()
    assert sha(before)==old[n]
    diff.extend(difflib.unified_diff(before.decode().splitlines(True),overlay[n].decode().splitlines(True),'R4/'+n,'FIX1/'+n))
(R/'independent-diff.patch').write_bytes(''.join(diff).encode())
shutil.copyfile(H/'review_runner.py',R/'runner.py')
with tarfile.open(H/'base.tar') as t:base={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert {n:sha(b) for n,b in base.items()}==read(H/'inputs.json')['member_map']
selection=read(H/'lf-new89/spec.json')
save(R/'inputs.json',{'BASE':read(H/'inputs.json')['BASE'],'archive_sha256':sha((H/'base.tar').read_bytes()),'read_pins':pins,'candidate15':{n:sha(b) for n,b in overlay.items()},'changed4':changed,'new89':selection['required_nodes'],'runner_sha256':sha((R/'runner.py').read_bytes())})

extra=r'''import json
import sqlite3
import pytest
from recoryn.storage import Library
from recoryn.storage import _library_db as db

@pytest.mark.parametrize('mode',['control','double','close_only'])
def test_scalar_cleanup(mode,tmp_path):
    native=sqlite3.connect(':memory:');primaries=[];closes=[];calls=[]
    secondary=OSError('independent-scalar-close')
    def fn(x):
        calls.append(x)
        if x==2:raise ValueError('native expression')
        return x
    native.create_function('scalar_probe',1,fn)
    class Cursor:
        def __init__(self,c):self.c=c
        def fetchone(self):
            try:return self.c.fetchone()
            except BaseException as e:primaries.append(e);raise
        def close(self):
            self.c.close();closes.append('actual-close')
            if mode!='control':raise secondary
    class Connection:
        def execute(self,sql):return Cursor(native.execute(sql))
    actual=None
    try:
        try:db._DatabaseOwner._scalar(Connection(),'SELECT 7' if mode=='close_only' else 'SELECT scalar_probe(x) FROM (SELECT 1 x UNION ALL SELECT 2)')
        except BaseException as e:actual=e
    finally:native.close()
    assert closes==['actual-close']
    if mode=='close_only':assert actual is secondary and primaries==[]
    else:
        assert len(primaries)==1 and calls==[1,2]
        assert type(primaries[0]) is sqlite3.OperationalError and primaries[0].sqlite_errorcode==1
        assert actual is primaries[0], 'SCALAR_NATIVE_PRIMARY_IDENTITY'
        assert getattr(actual,'__notes__',[])==(['secondary SQL cleanup error: OSError'] if mode=='double' else [])
    (tmp_path/'observation.json').write_text(json.dumps({'route':'scalar','mode':mode,'actual_type':type(actual).__name__,'actual_args':actual.args,'primary_same':mode=='close_only' or actual is primaries[0],'notes':getattr(actual,'__notes__',[]),'closes':closes}))

@pytest.mark.parametrize('body_fault',[True,False],ids=['body_primary','finish_only'])
def test_bootstrap_finish_cleanup(body_fault,tmp_path,monkeypatch):
    library=Library(tmp_path/'library');queue=library._sql_owner.coordinator
    native=sqlite3.connect(library.db_path,isolation_level=None)
    primary=ValueError('independent-bootstrap-body');secondary=OSError('independent-finish-after-real-terminal')
    real_finish=queue.finish;calls=[];actual=None
    def finish(request):
        real_finish(request);calls.append('real-finish');raise secondary
    try:
        with monkeypatch.context() as patch:
            patch.setattr(queue,'finish',finish)
            try:
                with db._bootstrap_write(library.db_path,native):
                    if body_fault:
                        native.execute('BEGIN IMMEDIATE').close();raise primary
            except BaseException as error:actual=error
        assert calls==['real-finish'] and queue.snapshot()==()
        assert actual is (primary if body_fault else secondary), 'BOOTSTRAP_PRIMARY_OR_CLOSE_ONLY_IDENTITY'
        assert getattr(actual,'__notes__',[])==(['secondary SQL cleanup error: OSError'] if body_fault else [])
        (tmp_path/'observation.json').write_text(json.dumps({'route':'bootstrap','body_fault':body_fault,'same_identity':actual is (primary if body_fault else secondary),'notes':getattr(actual,'__notes__',[]),'calls':calls}))
    finally:native.close();library.close()
'''
binding=r'''import ast
import hashlib
import importlib.util
from pathlib import Path
import sys

def test_actual_loader_accepts_same_module():
    path=Path('tests/integration/test_management_commit_isolation.py').resolve()
    tree=ast.parse(path.read_bytes())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_load_publish_hand')
    space={'Path':Path,'hashlib':hashlib,'sys':sys,'importlib':__import__('importlib'),'__file__':str(path),'_PUBLISH_HAND_SOURCE':{}}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),space)
    actual=space['_load_publish_hand']()
    assert Path(actual.__file__).resolve()==path.with_name('test_commit_publish_races.py')

def test_CR0_is_explicit_ast_contract():
    tree=ast.parse(Path('tests/integration/test_management_commit_isolation.py').read_bytes())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_load_publish_hand')
    conditions=[n for a in ast.walk(fn) if isinstance(a,ast.Assert) for n in ast.walk(a.test)]
    assert any(isinstance(n,ast.Compare) and isinstance(n.left,ast.Constant) and n.left.value==b'\r' and any(isinstance(op,ast.NotIn) for op in n.ops) for n in conditions), 'CR0_EXPLICIT_STATIC_CONTRACT'
'''
original_probe=(H/'cleanup-counterexample/tree/test_review_cleanup.py').read_bytes()
pipeline=[];manifests=[]
def make(label,mode,changes=None,extras=None,targets=None):
    ev=R/label;ev.mkdir();root=ev/'tree';root.mkdir()
    content=dict(base);content.update(overlay)
    if changes:content.update(changes)
    if extras:content.update(extras)
    newline={}
    for n,b in content.items():
        if mode=='CRLF' and n.endswith('.py'):
            assert b'\r' not in b
            raw=b.replace(b'\n',b'\r\n');newline[n]={'LF':sha(b),'raw':sha(raw)}
        else:raw=b
        p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);content[n]=raw
    targets=targets or selection['required_nodes']
    spec={'tree':str(root),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'files':{n:sha(b) for n,b in content.items()},'selection':selection['selection'] if label in ('lf89','crlf89') else targets,'required_nodes':targets,'timeout':600}
    save(ev/'spec.json',spec);save(ev/'newline-map.json',newline);pipeline.append(str(ev/'spec.json'))
    return ev
make('lf89','LF');make('crlf89','CRLF')
cleanup_nodes=['test_review_cleanup.py::test_native_fetch_error_control','test_review_cleanup.py::test_native_fetch_error_survives_close_fault',*[f'test_recheck_cleanup.py::test_scalar_cleanup[{m}]' for m in ('control','double','close_only')],*[f'test_recheck_cleanup.py::test_bootstrap_finish_cleanup[{m}]' for m in ('body_primary','finish_only')]]
make('cleanup','LF',extras={'test_review_cleanup.py':original_probe,'test_recheck_cleanup.py':extra.encode()},targets=cleanup_nodes)
oldmutants={m['label']:m for m in read(H/'mutant-manifest.json')}
sites=[]
for label in ('RM05','RM07'):
    m=oldmutants[label];sites.append({**m,'label':'old-'+label,'mode':'LF','kind':'ORIGINAL_MASKED_RECHECK'})
sites.extend([
    {'label':'N01','path':'src/recoryn/storage/_library_db.py','class':None,'function':'_closing_cursor','old':'            _notes(primary, [secondary])','new':'            raise  # replace primary by secondary','control':cleanup_nodes[0],'target':cleanup_nodes[1],'mode':'LF','kind':'PRIMARY_IDENTITY'},
    {'label':'N02','path':'src/recoryn/storage/_library_db.py','class':None,'function':'_closing_cursor','old':'            _notes(primary, [secondary])','new':'            pass  # omit secondary note','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L14]','mode':'LF','kind':'SECONDARY_NOTE'},
    {'label':'N03','path':'tests/integration/test_management_commit_isolation.py','class':None,'function':'_load_publish_hand','old':'    literal = raw.replace(b"\\r\\n", b"\\n")','new':'    literal = raw','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'test_review_binding.py::test_actual_loader_accepts_same_module','mode':'CRLF','kind':'LOADER_ACTUAL_CALL'},
    {'label':'N04','path':'tests/integration/test_management_commit_isolation.py','class':None,'function':'_load_publish_hand','old':'    assert b"\\r" not in literal and len(literal) == 31430','new':'    assert len(literal) == 31430','control':'tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]','target':'test_review_binding.py::test_CR0_is_explicit_ast_contract','mode':'LF','kind':'POLICY_AUDIT_ONLY_REDUNDANT_HASH'},
])
for m in sites:
    text=overlay[m['path']].decode();tree=ast.parse(text)
    scope=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==m['class']) if m['class'] else tree
    fn=next(n for n in scope.body if isinstance(n,ast.FunctionDef) and n.name==m['function'])
    lines=text.splitlines(True);start=sum(map(len,lines[:fn.lineno-1]));end=sum(map(len,lines[:fn.end_lineno]));part=text[start:end]
    assert part.count(m['old'])==1,m['label']
    pos=start+part.index(m['old']);new=text[:pos]+m['new']+text[pos+len(m['old']):]
    assert new[:pos]+m['old']+new[pos+len(m['new']):]==text;ast.parse(new)
    extras={'test_review_cleanup.py':original_probe} if m['label']=='N01' else {'test_review_binding.py':binding.encode()} if m['label'] in ('N03','N04') else None
    ev=make(m['label'],m['mode'],{m['path']:new.encode()},extras,[m['control'],m['target']])
    record={**m,'canonical_before_sha256':sha(text.encode()),'canonical_mutant_sha256':sha(new.encode()),'offset':pos,'reverse_equal':True}
    save(ev/'patch.json',record);manifests.append(record)
save(R/'mutation-manifest.json',manifests);save(R/'pipeline.json',pipeline)
env=dict(__import__('os').environ,PYTHONDONTWRITEBYTECODE='1',MYPY_CACHE_DIR=str(R/'fresh-mypy-cache'),RUFF_CACHE_DIR=str(R/'ruff-cache'),TEMP=str(R),TMP=str(R),PIP_NO_INDEX='1')
assert not (R/'fresh-mypy-cache').exists()
static={}
for name,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),('format',['ruff','format','--check','src','tests','scripts','packaging']),('mypy',['mypy','--cache-dir',str(R/'fresh-mypy-cache'),'src/recoryn','scripts','packaging'])]:
    start=time.monotonic();p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=R/'lf89/tree',env=env,capture_output=True,timeout=240)
    (R/(name+'.stdout.log')).write_bytes(p.stdout);(R/(name+'.stderr.log')).write_bytes(p.stderr)
    static[name]={'exit':p.returncode,'wall':time.monotonic()-start,'argv':args,'cwd':str(R/'lf89/tree')}
save(R/'static.json',static)
print(json.dumps({'changed':changed,'static':static,'planned_runs':len(pipeline)}))
assert all(r['exit']==0 for r in static.values()),'Stop before pytest on static failure'
