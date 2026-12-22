import hashlib
import json
from pathlib import Path
import tarfile

H=Path(__file__).resolve().parent
repo=H.parents[1];candidate=repo/'build/g04-f3-hold-u2-implementation/stage-4-r4/candidate'
ev=H/'cleanup-counterexample';ev.mkdir();tree=ev/'tree';tree.mkdir()
with tarfile.open(H/'base.tar') as t:
    content={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
for n in json.loads((H/'inputs.json').read_bytes())['candidate']:content[n]=(candidate/n).read_bytes()
probe=r'''import json
import sqlite3
from recoryn.storage import _library_db as lanes

def execute_case(tmp_path, failing_close):
    native=sqlite3.connect(':memory:')
    primary=[]; closes=[]; calls=[]
    secondary=OSError('independent-secondary-cursor-close')
    def expression(value):
        calls.append(value)
        if value==2:raise ValueError('actual native fetch expression failure')
        return value
    native.create_function('independent_expression',1,expression)
    class Cursor:
        def __init__(self,real):self.real=real
        @property
        def description(self):return self.real.description
        @property
        def rowcount(self):return self.real.rowcount
        @property
        def lastrowid(self):return self.real.lastrowid
        def fetchall(self):
            try:return self.real.fetchall()
            except BaseException as error:primary.append(error);raise
        def close(self):
            self.real.close();closes.append('real-close-returned')
            if failing_close:raise secondary
    class Connection:
        def execute(self,sql,parameters):return Cursor(native.execute(sql,parameters))
    escaped=None
    try:
        try:
            lanes._SQLAccess.materialize(Connection(),'SELECT independent_expression(x) FROM (SELECT 1 AS x UNION ALL SELECT 2)',())
        except BaseException as error:escaped=error
    finally:native.close()
    assert len(primary)==1 and type(primary[0]) is sqlite3.OperationalError
    assert primary[0].sqlite_errorcode==1 and calls==[1,2]
    assert closes==['real-close-returned']
    (tmp_path/'observation.json').write_text(json.dumps({'failing_close':failing_close,'primary_type':type(primary[0]).__name__,'primary_args':primary[0].args,'primary_native_code':primary[0].sqlite_errorcode,'escaped_type':type(escaped).__name__,'escaped_args':escaped.args,'primary_identity_preserved':escaped is primary[0],'escaped_is_injected_secondary':escaped is secondary,'secondary_context_is_native_primary':getattr(escaped,'__context__',None) is primary[0],'native_calls':calls,'close_events':closes},indent=2))
    assert escaped is primary[0], 'NATIVE_FETCH_PRIMARY_MUST_SURVIVE_SECONDARY_CLOSE'

def test_native_fetch_error_control(tmp_path):execute_case(tmp_path,False)
def test_native_fetch_error_survives_close_fault(tmp_path):execute_case(tmp_path,True)
'''
content['test_review_cleanup.py']=probe.encode()
for n,b in content.items():
    p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
selection=['test_review_cleanup.py::test_native_fetch_error_control','test_review_cleanup.py::test_native_fetch_error_survives_close_fault']
spec={'tree':str(tree),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'files':{n:hashlib.sha256(b).hexdigest() for n,b in content.items()},'selection':selection,'required_nodes':selection,'timeout':60,'plan_sha256':hashlib.sha256((H/'cleanup-probe-plan.md').read_bytes()).hexdigest()}
with (ev/'spec.json').open('xb') as f:f.write((json.dumps(spec,indent=2)+'\n').encode())
print(json.dumps({'spec_sha256':hashlib.sha256((ev/'spec.json').read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(probe.encode()).hexdigest()}))
