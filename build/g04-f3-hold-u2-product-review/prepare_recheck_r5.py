import ast,hashlib,json,os,shutil,subprocess,sys,tarfile,time
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
H=Path(__file__).resolve().parent;repo=H.parents[1];R=H/'recheck-r5-evidence';A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r9-cont'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())
inputs=read(R/'inputs.json');overlay={n:(repo/p['source']).read_bytes() for n,p in inputs['exact23'].items()}
with tarfile.open(H/'base.tar') as t:base={m.name:t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
old=read(H/'recheck-r3-evidence/inputs.json');assert {n:sha(b) for n,b in base.items()}==old['member_map']
shutil.copyfile(H/'recheck-r4-evidence/runner.py',R/'runner.py')
normal=read(H/'recheck-r4-evidence/lf89/spec.json');mods=['tests/unit/test_seal_phases.py','tests/integration/test_blocked_reason_flow.py','tests/property/test_publication_case_space.py','tests/unit/test_track_health.py','tests/integration/test_track_health.py','tests/property/test_track_health_case_space.py','tests/integration/test_deletion_history_authority.py','tests/unit/test_index_failure.py','tests/integration/test_index_failure.py','tests/unit/test_jobs.py','tests/property/test_job_case_space.py','tests/integration/test_job_publication.py','tests/integration/test_seal_mutex.py']
xml=F/'q/junit.xml';cases=ET.parse(xml).findall('.//testcase');nodes=[];module_order=[];counts=Counter()
for case in cases:
    cls=case.attrib['classname']
    matches=[m for m in mods if cls==m[:-3].replace('/','.') or cls.startswith(m[:-3].replace('/','.')+'.')]
    if not matches:continue
    assert len(matches)==1;m=matches[0];suffix=cls[len(m[:-3].replace('/','.')):].lstrip('.')
    node=m+'::'+(suffix.replace('.','::')+'::' if suffix else '')+case.attrib['name'];nodes.append(node);counts[m]+=1
    if m not in module_order:module_order.append(m)
assert len(module_order)==len(mods) and len(nodes)==len(set(nodes))
save(R/'selection.json',{'input_only_not_reused_PASS':True,'author_full_XML_raw_sha256':sha(xml.read_bytes()),'module_order':module_order,'counts':dict(counts),'required_nodes':nodes,'new89':normal['required_nodes'],'scope_note':'All specified names incl unit/integration/property track health and unit/integration index failure, Job3; excludes entire suite.'})
pipeline=[]
def make(label,selection,required=None,crlf=False,changes=None,extras=None,timeout=5400):
    ev=R/label;ev.mkdir();tree=ev/'tree';tree.mkdir();data={**base,**overlay,**(changes or {}),**(extras or {})};mapping={}
    for n,b in list(data.items()):
        raw=b.replace(b'\n',b'\r\n') if crlf and n.endswith('.py') else b
        if raw!=b:assert b'\r' not in b,n;mapping[n]={'LF':sha(b),'raw':sha(raw)}
        p=tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);data[n]=raw
    spec={'tree':str(tree),'evidence':str(ev),'site_packages':str(repo/'.venv/Lib/site-packages'),'selection':selection,'required_nodes':required or selection,'files':{n:sha(b) for n,b in data.items()},'timeout':timeout}
    save(ev/'spec.json',spec);save(ev/'newline-map.json',mapping);pipeline.append(str(ev/'spec.json'));return ev
hand=(H/'recheck-r5-probes.py.txt').read_bytes();native=(H/'recheck-r3-evidence/native-debt/tree/test_review_native_debt.py').read_bytes();extras={'test_review_guards.py':hand,'test_review_native_debt.py':native}
handnodes=['test_review_guards.py::'+n for n in ('test_job_open_check_under_lock','test_native_memory_lifetime','test_append_valid_index_opens_no_R','test_capture_stale_does_not_revoke_receipt','test_old_cut_keeps_new_ready','test_stage_publish_owns_real_D')]
native_nodes=read(H/'recheck-r3-evidence/native-debt/spec.json')['required_nodes']
make('independent8',handnodes+native_nodes,extras=extras,timeout=180)
make('lf89',normal['selection'],normal['required_nodes']);make('crlf89',normal['selection'],normal['required_nodes'],crlf=True)
make('impact-crlf',module_order,nodes,crlf=True)
gs=(H/'recheck-r5-gs02.py.txt').read_bytes();gsnodes=[f'test_review_gs02.py::test_review_gs02_repeat[GS02-owned-{r}-{t}]' for r in range(4) for t in (1,2)]
make('gs02-attempt8',['test_review_gs02.py'],gsnodes,crlf=True,extras={'test_review_gs02.py':gs},timeout=600)
control='tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L01]'
sites=[
('M01','src/recoryn/jobs/__init__.py','JobStore','_transaction_impl','        with self._lock:\n            self._ensure_open()','        self._ensure_open()','test_review_guards.py::test_job_open_check_under_lock'),
('M02','src/recoryn/jobs/__init__.py','JobStore','__init__','                if not self._memory:','                if True:','test_review_guards.py::test_native_memory_lifetime'),
('M03','src/recoryn/storage/library.py','Library','_append_check','                if index_current:','                if False:','test_review_guards.py::test_append_valid_index_opens_no_R'),
('M04','src/recoryn/storage/library.py','_LooseSQLAccess','execute','                self.library._capture_index_stale = True','                self.library._capture_index_stale = True\n                self.library._authority.invalidate()','test_review_guards.py::test_capture_stale_does_not_revoke_receipt'),
('M05','src/recoryn/storage/library.py','Library','_invalidate_same_history_observation',None,'True','test_review_guards.py::test_old_cut_keeps_new_ready'),
('M06','src/recoryn/storage/library.py','Library','_stage_intent','                write=True,\n                exclusive=True,\n                epoch_write=False,','                write=False,\n                exclusive=True,\n                epoch_write=False,','test_review_guards.py::test_stage_publish_owns_real_D')]
for label,path,cls,fn,oldspan,newspan,target in sites:
    src=overlay[path].decode();tree=ast.parse(src);scope=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls);method=next(n for n in scope.body if isinstance(n,ast.FunctionDef) and n.name==fn);lines=src.splitlines(True);start=sum(map(len,lines[:method.lineno-1]));end=sum(map(len,lines[:method.end_lineno]));part=src[start:end]
    if oldspan is None:oldspan=ast.get_source_segment(src,next(n for n in method.body if isinstance(n,ast.If)).test)
    assert part.count(oldspan)==1,label
    offset=start+part.index(oldspan);mut=src[:offset]+newspan+src[offset+len(oldspan):];ast.parse(mut);assert mut[:offset]+oldspan+mut[offset+len(newspan):]==src
    ev=make(label,[control,target],changes={path:mut.encode()},extras=extras,timeout=180)
    save(ev/'patch.json',{'label':label,'path':path,'offset':len(src[:offset].encode()),'old':oldspan,'new':newspan,'control':control,'target':target,'before_sha256':sha(src.encode()),'mutant_sha256':sha(mut.encode()),'reverse_equal':True})
save(R/'pipeline.json',pipeline)
save(R/'execution-pins.json',{'plan_sha256':sha((H/'recheck-r5-plan.md').read_bytes()),'prepare_script_sha256':sha(Path(__file__).read_bytes()),'runner_sha256':sha((R/'runner.py').read_bytes()),'hand_sha256':sha(hand),'native_probe_original_sha256':sha(native),'gs02_probe_sha256':sha(gs),'counts':dict(counts),'impact_count':len(nodes),'archive_raw_sha256':sha((H/'base.tar').read_bytes())})
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PIP_NO_INDEX='1',RUFF_CACHE_DIR=str(R/'ruff-cache'),MYPY_CACHE_DIR=str(R/'mypy-fresh'),TEMP=str(R),TMP=str(R));assert not (R/'mypy-fresh').exists();stat={}
for label,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),('format',['ruff','format','--check','src','tests','scripts','packaging']),('mypy',['mypy','--cache-dir',str(R/'mypy-fresh'),'src/recoryn','scripts','packaging'])]:
    st=time.monotonic();p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=R/'lf89/tree',env=env,capture_output=True,timeout=240);(R/(label+'.stdout.log')).write_bytes(p.stdout);(R/(label+'.stderr.log')).write_bytes(p.stderr);stat[label]={'exit':p.returncode,'wall':time.monotonic()-st,'argv':args,'env':{k:env[k] for k in ('RUFF_CACHE_DIR','MYPY_CACHE_DIR','TEMP','TMP')}}
save(R/'static.json',stat);print(json.dumps({'impact_count':len(nodes),'counts':dict(counts),'runs':len(pipeline),'static':stat}));assert all(v['exit']==0 for v in stat.values())
