"""Immutable R3 sources, new caches, finite normal and fault selections."""
import ast
import datetime
import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

H=Path(__file__).resolve().parent;repo=H.parents[1];A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r4'
R=H/'recheck-r3-evidence';R.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as out:out.write((json.dumps(v,indent=2)+'\n').encode())
assert sha((A/'report.md').read_bytes())=='9d5442bfc6cd4961c560db6fcec91efef386edf9dcdf81ac7bde41e1c0dccb86'
assert sha((H/'recheck-r2.md').read_bytes())=='ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821'
normal=read(F/'lf-new89-r1/input.json');reg=read(H/'lf-regression2338/spec.json');repeat=read(F/'crlf-integration4-repeat1/input.json')
overlay={n:(F/'candidate'/n).read_bytes() for n in normal['overlay']}
assert len(overlay)==15 and {n:sha(b) for n,b in overlay.items()}==normal['overlay']
with tarfile.open(H/'base.tar') as t:base={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert {n:sha(b) for n,b in base.items()}==read(H/'inputs.json')['member_map']
pins={str(p.relative_to(repo)):sha(p.read_bytes()) for p in [A/'report.md',A/'seal.json',F/'explicit-policies.json',F/'candidate.diff',F/'source-table.json',F/'source-table-BASE-alias.json',H/'recheck-r2.md',H/'recheck-r2-evidence/seal.json',H/'recheck-r3-plan.md']}
fleet=repo/'build/orchestrator-watchdog/fleet-events.log'
lines=fleet.read_text('utf8').splitlines()
selected=[{'line':i+1,'text':s} for i,s in enumerate(lines) if 'RCY VERDICT recoryn(U2 FIX-' in s]
save(R/'root-verdict-snapshot.json',{'read_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'build/orchestrator-watchdog/fleet-events.log','snapshot':selected,'scope':'Selected U2 verdict lines only; whole append-only log is not pinned as immutable'})
diff=[];changed=[]
for n,b in overlay.items():
    old=(A/'fix-r1/candidate'/n).read_bytes()
    if old!=b:
        changed.append(n);diff.extend(difflib.unified_diff(old.decode().splitlines(True),b.decode().splitlines(True),'FIX1/'+n,'FIX4/'+n))
(R/'fix1-to-fix4.patch').write_bytes(''.join(diff).encode())
shutil.copyfile(H/'review_runner.py',R/'runner.py')
save(R/'inputs.json',{'BASE':normal['BASE'],'read_pins':pins,'candidate15':{n:sha(b) for n,b in overlay.items()},'changed_since_fix1':changed,'member_map':{n:sha(b) for n,b in base.items()},'archive_sha256':sha((H/'base.tar').read_bytes()),'new89':normal['required_nodes'],'regression2338':reg['required_nodes'],'sensitive288':repeat['required_nodes'],'root_verdict_snapshot_sha256':sha((R/'root-verdict-snapshot.json').read_bytes()),'runner_sha256':sha((R/'runner.py').read_bytes())})
assert len(normal['required_nodes'])==89 and len(reg['required_nodes'])==2338 and len(repeat['required_nodes'])==288
pipeline=[]
def make(label,eol,selection,required=None,changes=None,extras=None,timeout=1500):
    ev=R/label;ev.mkdir();tree=ev/'tree';tree.mkdir()
    data=dict(base);data.update(overlay)
    if changes:data.update(changes)
    if extras:data.update(extras)
    mapping={}
    for n,b in data.items():
        if eol=='CRLF' and n.endswith('.py'):
            assert b'\r' not in b,n
            raw=b.replace(b'\n',b'\r\n');mapping[n]={'LF':sha(b),'raw':sha(raw)}
        else:raw=b
        target=tree/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);data[n]=raw
    spec={'tree':str(tree),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'selection':selection,'required_nodes':required or selection,'files':{n:sha(b) for n,b in data.items()},'timeout':timeout}
    save(ev/'spec.json',spec);save(ev/'newline-map.json',mapping);pipeline.append(str(ev/'spec.json'))
    return ev
make('lf89','LF',normal['selection'],normal['required_nodes']);make('crlf89','CRLF',normal['selection'],normal['required_nodes'])
make('crlf2338','CRLF',reg['selection'],reg['required_nodes']);make('crlf-sensitive288','CRLF',repeat['selection'],repeat['required_nodes'])

extras={n:(H/'recheck-r2-evidence/cleanup/tree'/n).read_bytes() for n in ('test_review_cleanup.py','test_recheck_cleanup.py')}
extras['test_review_nested_bootstrap.py']=(H/'recheck-r2-evidence/bootstrap-handled-outer/tree/test_review_nested_bootstrap.py').read_bytes()
sample=r'''import json
import pytest
from recoryn.jobs import JobStore
from recoryn.storage import Library

@pytest.mark.parametrize('body_fault',[False,True],ids=['close_only','body_primary'])
def test_job_local_primary_outer_context(body_fault,tmp_path,monkeypatch):
    jobs=JobStore(tmp_path/'standalone.sqlite');queue=jobs._sql_owner.coordinator
    original=queue.finish;primary=RuntimeError('independent-job-body');secondary=OSError('independent-job-finish');prior=ValueError('handled-outside-job')
    actual=None;calls=[]
    def finish(request):
        original(request);calls.append('real-finish');raise secondary
    try:
        try:raise prior
        except ValueError:
            with monkeypatch.context() as patch:
                patch.setattr(queue,'finish',finish)
                try:
                    with jobs._transaction():
                        jobs._db.execute('SELECT 1').fetchone()
                        if body_fault:raise primary
                except BaseException as error:actual=error
        assert actual is (primary if body_fault else secondary), 'JOB_LOCAL_PRIMARY_IDENTITY'
        assert getattr(actual,'__notes__',[])==(['secondary SQL cleanup error: OSError'] if body_fault else [])
        assert getattr(prior,'__notes__',[])==[] and calls==['real-finish'] and queue.snapshot()==()
        (tmp_path/'observation.json').write_text(json.dumps({'route':'job','body_fault':body_fault,'same_identity':True,'notes':getattr(actual,'__notes__',[]),'prior_unchanged':True,'calls':calls}))
    finally:jobs.close()

@pytest.mark.parametrize('body_fault',[False,True],ids=['close_only','body_primary'])
def test_reservation_local_primary_outer_context(body_fault,tmp_path):
    library=Library(tmp_path/'library');primary=RuntimeError('independent-reservation-body');secondary=OSError('independent-loan-return');prior=ValueError('handled-outside-reservation')
    actual=None;calls=[]
    try:
        try:raise prior
        except ValueError:
            try:
                with library._sql_reservation(None,connection=True) as (request,loan):
                    original=loan.release
                    def release(p=None):
                        original(p);calls.append('real-release');raise secondary
                    loan.release=release
                    loan.execute('SELECT 1').fetchone()
                    if body_fault:raise primary
            except BaseException as error:actual=error
        assert actual is (primary if body_fault else secondary), 'RESERVATION_LOCAL_PRIMARY_IDENTITY'
        assert getattr(actual,'__notes__',[])==(['secondary SQL cleanup error: OSError'] if body_fault else [])
        assert getattr(prior,'__notes__',[])==[] and calls==['real-release'] and library._sql_owner.coordinator.snapshot()==()
        (tmp_path/'observation.json').write_text(json.dumps({'route':'reservation','body_fault':body_fault,'same_identity':True,'notes':getattr(actual,'__notes__',[]),'prior_unchanged':True,'calls':calls}))
    finally:library.close()
'''
extras['test_review_local_primary.py']=sample.encode()
cleanup=read(H/'recheck-r2-evidence/cleanup/spec.json')['required_nodes']
nested='test_review_nested_bootstrap.py::test_finish_only_inside_unrelated_handled_exception'
sample_nodes=[f'test_review_local_primary.py::test_{route}_local_primary_outer_context[{mode}]' for route in ('job','reservation') for mode in ('close_only','body_primary')]
make('cleanup-and-local','LF',cleanup+[nested]+sample_nodes,extras=extras,timeout=120)
control='tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]'
p10='tests/integration/test_commit_publish_races.py::test_commit_publish_race[G04-HU2-P10]'
d08='tests/integration/test_management_commit_isolation.py::test_management_deadline[G04-HU2-D08]'
sites=[
 {'label':'M01','path':'src/recoryn/storage/library.py','cls':'Library','fn':'_sql_section','old':'                self._reconcile_entry_target(session_id, deadline=deadline)','new':'                pass  # mutation: skip target entry repair','target':p10,'goal':'later explicit committed get_session succeeds'},
 {'label':'M02','path':'src/recoryn/storage/library.py','cls':'Library','fn':'_sql_section','old':'            elif global_reconciliation == "best_effort":\n                self._reconcile_global_targets(deadline)','new':'            elif global_reconciliation == "none":\n                for target in self._sql_fenced.snapshot():\n                    self._reconcile_entry_target(target, deadline=deadline)\n            elif global_reconciliation == "best_effort":\n                self._reconcile_global_targets(deadline)','target':d08,'goal':'global none cannot depend on unresolved target S/ACK'},
 {'label':'M03','path':'src/recoryn/storage/library.py','cls':'Library','fn':'_reconcile_global_targets','old':'                continue','new':'                raise  # mutation: optional repair vetoes listing','target':d08,'goal':'best_effort repair failure must not refuse committed list'},
 {'label':'M04','path':'src/recoryn/storage/library.py','cls':'Library','fn':'_reconcile_sql_target','old':'            if not self._sql_fenced.discard_when(session_id, fence_stamp):','new':'            if not self._sql_fenced.discard_when(session_id, self._sql_fenced.version(session_id)):','target':p10,'goal':'old R snapshot cannot erase a newer fence stamp'},
 {'label':'M05','path':'src/recoryn/storage/library.py','cls':'Library','fn':'_reconcile_sql_target','old':'            if deadline is not None and time.monotonic() >= deadline:\n                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")\n','new':'            # mutation: omit final publication deadline\n','target':p10,'goal':'late snapshot cannot repair; independent pre-root deadline may MASK'},
 {'label':'M06','path':'src/recoryn/storage/_library_db.py','cls':None,'fn':'_bootstrap_write','old':'    finally:\n        try:\n','new':'    finally:\n        primary = __import__("sys").exc_info()[1]\n        try:\n','target':nested,'goal':'unrelated outer handled exception cannot swallow finish-only'}
]
for m in sites:
    source=overlay[m['path']].decode();t=ast.parse(source)
    scope=next(x for x in t.body if isinstance(x,ast.ClassDef) and x.name==m['cls']) if m['cls'] else t
    fn=next(x for x in scope.body if isinstance(x,ast.FunctionDef) and x.name==m['fn'])
    lines=source.splitlines(True);start=sum(map(len,lines[:fn.lineno-1]));end=sum(map(len,lines[:fn.end_lineno]));part=source[start:end]
    assert part.count(m['old'])==1,m['label']
    offset=start+part.index(m['old']);mutant=source[:offset]+m['new']+source[offset+len(m['old']):];ast.parse(mutant)
    assert mutant[:offset]+m['old']+mutant[offset+len(m['new']):]==source
    ev=make(m['label'],'LF',[control,m['target']],changes={m['path']:mutant.encode()},extras=extras if m['label']=='M06' else None,timeout=180)
    save(ev/'patch.json',{**m,'control':control,'offset':offset,'before_sha256':sha(source.encode()),'mutant_sha256':sha(mutant.encode()),'reverse_equal':True})
save(R/'pipeline.json',pipeline)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PIP_NO_INDEX='1',RUFF_CACHE_DIR=str(R/'ruff-cache'),MYPY_CACHE_DIR=str(R/'mypy-fresh'),TEMP=str(R),TMP=str(R))
assert not (R/'mypy-fresh').exists();static={}
for label,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),('format',['ruff','format','--check','src','tests','scripts','packaging']),('mypy',['mypy','--cache-dir',str(R/'mypy-fresh'),'src/recoryn','scripts','packaging'])]:
    start=time.monotonic();p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=R/'lf89/tree',env=env,capture_output=True,timeout=240)
    (R/(label+'.stdout.log')).write_bytes(p.stdout);(R/(label+'.stderr.log')).write_bytes(p.stderr)
    static[label]={'exit':p.returncode,'wall':time.monotonic()-start,'argv':args,'cache_TEMP_env':{k:env[k] for k in ('RUFF_CACHE_DIR','MYPY_CACHE_DIR','TEMP','TMP')}}
save(R/'static.json',static)
save(R/'preparation-history.json',{'prior_inline_read_command':'PowerShell quoting produced SyntaxError before any product import/test; no files or candidate changed. Subsequent work uses owned .py scripts.','auto_retry':0})
print(json.dumps({'changed_since_fix1':changed,'static':static,'runs':len(pipeline)}))
assert all(x['exit']==0 for x in static.values()),'Stop before product execution'
