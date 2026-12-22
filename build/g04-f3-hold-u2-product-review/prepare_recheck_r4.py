import ast, difflib, hashlib, json, os, shutil, subprocess, sys, tarfile, time
from pathlib import Path
H=Path(__file__).resolve().parent;repo=H.parents[1];A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r5';R=H/'recheck-r4-evidence';R.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as out:out.write((json.dumps(v,indent=2)+'\n').encode())
assert sha((A/'report.md').read_bytes())=='f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080'
prior=read(H/'recheck-r3-evidence/inputs.json');normal=read(H/'recheck-r3-evidence/lf89/spec.json')
overlay={n:(F/'candidate'/n).read_bytes() for n in prior['candidate15']}
with tarfile.open(H/'base.tar') as t:base={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert {n:sha(b) for n,b in base.items()}==prior['member_map']
changed=[];diff=[]
for n,b in overlay.items():
    old=(A/'fix-r4/candidate'/n).read_bytes()
    if old!=b:changed.append(n);diff+=list(difflib.unified_diff(old.decode().splitlines(True),b.decode().splitlines(True),'FIX4/'+n,'FIX5/'+n))
assert set(changed)=={'src/recoryn/storage/library.py','src/recoryn/storage/_library_db.py','tests/unit/test_library_db_lanes.py'}
(R/'delta.patch').write_bytes(''.join(diff).encode())
shutil.copyfile(H/'recheck-r3-evidence/runner.py',R/'runner.py')
pins={str(p.relative_to(repo)):sha(p.read_bytes()) for p in (A/'report.md',A/'seal.json',F/'candidate.diff',F/'plan.md',H/'recheck-r3.md',H/'recheck-r3-evidence/seal.json',H/'recheck-r4-plan.md')}
save(R/'inputs.json',{'BASE':prior['BASE'],'read_pins':pins,'candidate15':{n:sha(b) for n,b in overlay.items()},'changed3':changed,'member_map':prior['member_map'],'archive_sha256':sha((H/'base.tar').read_bytes()),'runner_sha256':sha((R/'runner.py').read_bytes())})
pipeline=[]
def make(label,selection,required=None,eol=False,changes=None,extras=None):
    ev=R/label;ev.mkdir();tree=ev/'tree';tree.mkdir();data={**base,**overlay,**(changes or {}),**(extras or {})};mapping={}
    for n,b in list(data.items()):
        raw=b.replace(b'\n',b'\r\n') if eol and n.endswith('.py') else b
        if raw!=b:assert b'\r' not in b;mapping[n]={'LF':sha(b),'raw':sha(raw)}
        p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);data[n]=raw
    spec={'tree':str(tree),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'selection':selection,'required_nodes':required or selection,'files':{n:sha(b) for n,b in data.items()},'timeout':360}
    save(ev/'spec.json',spec);save(ev/'newline-map.json',mapping);pipeline.append(str(ev/'spec.json'));return ev
make('lf89',normal['selection'],normal['required_nodes']);make('crlf89',normal['selection'],normal['required_nodes'],eol=True)
original=(H/'recheck-r3-evidence/native-debt/tree/test_review_native_debt.py').read_bytes()
extra=(H/'recheck-r4-independent.py.txt').read_bytes()
extras={'test_review_native_debt.py':original,'test_review_debt_r4.py':extra}
orig_nodes=read(H/'recheck-r3-evidence/native-debt/spec.json')['required_nodes']
extra_nodes=[f'test_review_debt_r4.py::test_cleanup_precedes_business[{kind}-{mode}]' for kind in ('library','job','content') for mode in ('raise','noop')]+['test_review_debt_r4.py::test_frame_owner_is_thread_and_request','test_review_debt_r4.py::test_legacy_depth_connection_identity']
make('independent10',orig_nodes+extra_nodes,extras=extras)
save(R/'probe-inputs.json',{'original_probe_sha256':sha(original),'original_probe_bytes_equal':True,'independent_probe_sha256':sha(extra),'nodes':orig_nodes+extra_nodes})
control='tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]'
sites=[
('M01','src/recoryn/storage/library.py','Library','_sql_section','                self._reconcile_entry_target(session_id, deadline=deadline)','                pass  # independent skip target repair','tests/integration/test_management_commit_isolation.py::test_management_deadline[G04-HU2-D08]'),
('M02','src/recoryn/storage/_library_db.py','_DatabaseOwner','try_borrow','                    if slot.connection.in_transaction:\n                        slot.connection.rollback()','                    if slot.connection.in_transaction:\n                        pass  # omit actual debt rollback','tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L14]'),
('M03','src/recoryn/storage/_library_db.py','_DatabaseOwner','try_borrow','                    if slot.connection.in_transaction:\n                        raise _LaneError("TRANSACTION_CLEANUP_PENDING")','                    pass  # omit post-rollback native recheck','test_review_debt_r4.py::test_cleanup_precedes_business[library-noop]'),
('M04','src/recoryn/storage/_library_db.py','_DatabaseOwner','try_borrow','            if lane != "R":\n                # No caller business SQL is exposed before prior debt is settled.\n                # Always inspect actual native state, even if a previous flag was clear.\n                slot.native_debt = True\n                try:\n                    if slot.connection.in_transaction:\n                        slot.connection.rollback()\n                    if slot.connection.in_transaction:\n                        raise _LaneError("TRANSACTION_CLEANUP_PENDING")\n                except BaseException as error:\n                    self.cleanup_errors.append(error)\n                    raise\n                slot.native_debt = False','            pass  # omit all fresh write-loan debt guard','test_review_debt_r4.py::test_cleanup_precedes_business[library-noop]')]
for label,path,cls,fn,old,new,target in sites:
    src=overlay[path].decode();tree=ast.parse(src);scope=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls);method=next(n for n in scope.body if isinstance(n,ast.FunctionDef) and n.name==fn);lines=src.splitlines(True);start=sum(map(len,lines[:method.lineno-1]));end=sum(map(len,lines[:method.end_lineno]));part=src[start:end];assert part.count(old)==1,label
    offset=start+part.index(old);mut=src[:offset]+new+src[offset+len(old):];ast.parse(mut);assert mut[:offset]+old+mut[offset+len(new):]==src
    ev=make(label,[control,target],changes={path:mut.encode()},extras=extras if label in ('M03','M04') else None)
    save(ev/'patch.json',{'label':label,'path':path,'offset':offset,'old':old,'new':new,'control':control,'target':target,'before_sha256':sha(src.encode()),'mutant_sha256':sha(mut.encode()),'reverse_equal':True})
save(R/'pipeline.json',pipeline)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PIP_NO_INDEX='1',RUFF_CACHE_DIR=str(R/'ruff-cache'),MYPY_CACHE_DIR=str(R/'mypy-fresh'),TEMP=str(R),TMP=str(R));assert not (R/'mypy-fresh').exists();stat={}
for label,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),('format',['ruff','format','--check','src','tests','scripts','packaging']),('mypy',['mypy','--cache-dir',str(R/'mypy-fresh'),'src/recoryn','scripts','packaging'])]:
    st=time.monotonic();p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=R/'lf89/tree',env=env,capture_output=True,timeout=240);(R/(label+'.stdout.log')).write_bytes(p.stdout);(R/(label+'.stderr.log')).write_bytes(p.stderr);stat[label]={'exit':p.returncode,'wall':time.monotonic()-st,'argv':args,'env':{k:env[k] for k in ('RUFF_CACHE_DIR','MYPY_CACHE_DIR','TEMP','TMP')}}
save(R/'static.json',stat);print(json.dumps({'changed':changed,'static':stat,'runner':sha((R/'runner.py').read_bytes()),'runs':len(pipeline)}));assert all(v['exit']==0 for v in stat.values())
