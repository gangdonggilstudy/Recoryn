import ast,hashlib,json,os,shutil,subprocess,sys,tarfile,time
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
H=Path(__file__).resolve().parent;repo=H.parents[1];R=H/'recheck-r6-evidence';A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r11'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())
inputs=read(R/'inputs.json');overlay={n:(repo/p['source']).read_bytes() for n,p in inputs['exact23'].items()}
with tarfile.open(H/'base.tar') as t:base={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
old=read(H/'recheck-r3-evidence/inputs.json');assert {n:sha(b) for n,b in base.items()}==old['member_map']
shutil.copyfile(H/'recheck-r5-evidence/runner.py',R/'runner.py');normal=read(H/'recheck-r5-evidence/lf89/spec.json')
mods=['tests/unit/test_index_failure.py','tests/integration/test_index_failure.py','tests/unit/test_seal_phases.py','tests/unit/test_append_durability.py','tests/integration/test_append_durability_crash.py','tests/property/test_append_durability_model.py','tests/integration/test_append_fencing.py','tests/integration/test_commit_publish_races.py','tests/integration/test_management_commit_isolation.py','tests/unit/test_track_health.py','tests/integration/test_track_health.py','tests/property/test_track_health_case_space.py','tests/integration/test_deletion_history_authority.py','tests/unit/test_library_db_lanes.py']
xml=F/'q2/junit.xml';nodes=[];order=[];counts=Counter()
for case in ET.parse(xml).findall('.//testcase'):
    cls=case.attrib['classname'];match=[m for m in mods if cls==m[:-3].replace('/','.') or cls.startswith(m[:-3].replace('/','.')+'.')]
    if not match:continue
    assert len(match)==1;m=match[0];suffix=cls[len(m[:-3].replace('/','.')):].lstrip('.');node=m+'::'+(suffix.replace('.','::')+'::' if suffix else '')+case.attrib['name'];nodes.append(node);counts[m]+=1
    if m not in order:order.append(m)
assert len(order)==len(mods) and len(nodes)==len(set(nodes))
save(R/'selection.json',{'author_full_XML_raw_sha256':sha(xml.read_bytes()),'node_names_input_only_not_reused_PASS':True,'module_order':order,'counts':dict(counts),'required_nodes':nodes,'new89':normal['required_nodes']})
pipeline=[]
def make(label,selection,required=None,crlf=False,changes=None,extras=None,timeout=5400):
    ev=R/label;ev.mkdir();tree=ev/'tree';tree.mkdir();data={**base,**overlay,**(changes or {}),**(extras or {})};mapping={}
    for n,b in list(data.items()):
        raw=b.replace(b'\n',b'\r\n') if crlf and n.endswith('.py') else b
        if raw!=b:assert b'\r' not in b,n;mapping[n]={'LF':sha(b),'raw':sha(raw)}
        p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);data[n]=raw
    spec={'tree':str(tree),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'selection':selection,'required_nodes':required or selection,'files':{n:sha(b) for n,b in data.items()},'timeout':timeout}
    save(ev/'spec.json',spec);save(ev/'newline-map.json',mapping);pipeline.append(str(ev/'spec.json'));return ev
hand=(H/'recheck-r6-probes.py.txt').read_bytes();native=(H/'recheck-r3-evidence/native-debt/tree/test_review_native_debt.py').read_bytes();extras={'test_review_r6.py':hand,'test_review_native_debt.py':native}
hn=[f'test_review_r6.py::test_capture_target_cuts[{m}]' for m in ('clear','row','journal','tmp','corrupt','other')]+[f'test_review_r6.py::test_register_cut[{m}]' for m in ('churn','final','deadline')]+[f'test_review_r6.py::test_child_restores_real_parent[{m}]' for m in ('normal','native_error')]+['test_review_r6.py::test_library_close_waits_actual_child']
nn=read(H/'recheck-r3-evidence/native-debt/spec.json')['required_nodes'];make('independent14',hn+nn,extras=extras,timeout=240)
gs=(H/'recheck-r5-evidence/gs02-attempt8/tree/test_review_gs02.py').read_bytes();original=(H/'recheck-r5-gs02.py.txt').read_bytes();assert gs==original.replace(b'\n',b'\r\n')
gn=[f'test_review_gs02.py::test_review_gs02_repeat[GS02-owned-{r}-{t}]' for r in range(4) for t in (1,2)]
for i in (1,2,3):make(f'gs02-eight-{i}',['test_review_gs02.py'],gn,crlf=True,extras={'test_review_gs02.py':original},timeout=600)
make('lf89',normal['selection'],normal['required_nodes']);make('crlf89',normal['selection'],normal['required_nodes'],crlf=True);make('impact-crlf',order,nodes,crlf=True)
control='tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]'
sites=[
('M01','src/recoryn/storage/library.py','Library','_writer_names','                raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED")','                raise ValidationError("Cannot verify writer deletion intent")','test_review_r6.py::test_capture_target_cuts[clear]'),
('M02','src/recoryn/storage/_coordination.py',None,'write_fence','            if attempts >= 3 or _read_clock() - started >= 0.010:\n                target_only = True\n            _read_wait(0.001)','            if False:\n                target_only = True\n            _read_wait(0.001)','test_review_r6.py::test_capture_target_cuts[clear]'),
('M03','src/recoryn/storage/library.py','Library','_read_target_snapshot','        return target_exists or deleted is not None','        return deleted is not None','test_review_r6.py::test_capture_target_cuts[journal]'),
('M04','src/recoryn/storage/library.py','Library','register_chunk','            error = sqlite3.OperationalError("database is locked")\n            error.sqlite_errorcode = sqlite3.SQLITE_BUSY\n            error.sqlite_errorname = "SQLITE_BUSY"\n            error.add_note("recoryn registration origin=permit; no native BUSY observed")\n            raise error from None','            raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED") from None','test_review_r6.py::test_register_cut[deadline]'),
('M05','src/recoryn/storage/_library_db.py','_DatabaseOwner','_returned','        self._local.current = loan.parent','        self._local.current = None','test_review_r6.py::test_child_restores_real_parent[normal]')]
for label,path,cls,fn,oldspan,newspan,target in sites:
    src=overlay[path].decode();t=ast.parse(src);scope=next(n for n in t.body if isinstance(n,ast.ClassDef) and n.name==cls) if cls else t;method=next(n for n in scope.body if isinstance(n,ast.FunctionDef) and n.name==fn);lines=src.splitlines(True);start=sum(map(len,lines[:method.lineno-1]));end=sum(map(len,lines[:method.end_lineno]));part=src[start:end];assert part.count(oldspan)==1,label
    offset=start+part.index(oldspan);mut=src[:offset]+newspan+src[offset+len(oldspan):];ast.parse(mut);assert mut[:offset]+oldspan+mut[offset+len(newspan):]==src
    ev=make(label,[control,target],changes={path:mut.encode()},extras=extras,timeout=180)
    save(ev/'patch.json',{'label':label,'path':path,'offset':len(src[:offset].encode()),'old':oldspan,'new':newspan,'control':control,'target':target,'before_sha256':sha(src.encode()),'mutant_sha256':sha(mut.encode()),'reverse_equal':True})
save(R/'pipeline.json',pipeline);save(R/'execution-pins.json',{'plan_sha256':sha((H/'recheck-r6-plan.md').read_bytes()),'prepare_script_sha256':sha(Path(__file__).read_bytes()),'runner_sha256':sha((R/'runner.py').read_bytes()),'hand_sha256':sha(hand),'original_GS02_canonical_sha256':sha(original),'original_GS02_actual_CRLF_sha256':sha(gs),'repeated3_actual_CRLF_bytes_equal':True,'native_original_sha256':sha(native),'impact_count':len(nodes),'counts':dict(counts),'archive_raw_sha256':sha((H/'base.tar').read_bytes())})
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PIP_NO_INDEX='1',RUFF_CACHE_DIR=str(R/'ruff-cache'),MYPY_CACHE_DIR=str(R/'mypy-fresh'),TEMP=str(R),TMP=str(R));assert not (R/'mypy-fresh').exists();stat={}
for label,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),('format',['ruff','format','--check','src','tests','scripts','packaging']),('mypy',['mypy','--cache-dir',str(R/'mypy-fresh'),'src/recoryn','scripts','packaging'])]:
    st=time.monotonic();p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=R/'lf89/tree',env=env,capture_output=True,timeout=240);(R/(label+'.stdout.log')).write_bytes(p.stdout);(R/(label+'.stderr.log')).write_bytes(p.stderr);stat[label]={'exit':p.returncode,'wall':time.monotonic()-st,'argv':args,'env':{k:env[k] for k in ('RUFF_CACHE_DIR','MYPY_CACHE_DIR','TEMP','TMP')}}
save(R/'static.json',stat);print(json.dumps({'impact':len(nodes),'counts':dict(counts),'runs':len(pipeline),'static':stat}));assert all(v['exit']==0 for v in stat.values())
