"""R9 selected/full; transparent observations, never a fault or business oracle."""
import functools,hashlib,json,os,platform,subprocess,sys,threading,time,traceback,weakref
from pathlib import Path

clock=time.monotonic
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):Path(p).write_bytes((json.dumps(v,indent=2,default=repr)+'\n').encode())

def child(spec):
 root=Path(spec['root']);out=Path(spec['evidence']);os.chdir(root)
 sys.path[:0]=[str(root/'src'),str(root)]
 for n,h in spec['raw_source_files'].items():assert sha(root/n)==h,n
 platform.uname()
 import pytest
 from _pytest.junitxml import mangle_test_address
 import concurrent.futures
 emit_lock=threading.Lock();active=['collection'];serial=[0];restores=[];services=weakref.WeakSet()
 def emit(kind,**fields):
  row={'kind':kind,'node':active[0],'mono':clock(),'thread':threading.current_thread().name,'ident':threading.get_ident(),**fields}
  with emit_lock:
   serial[0]+=1;row['ordinal']=serial[0]
   with (out/'events.jsonl').open('ab') as stream:stream.write((json.dumps(row,default=repr)+'\n').encode())
 def err(error):return {'id':id(error),'type':type(error).__name__,'args':error.args,'code':getattr(error,'sqlite_errorcode',None),'notes':getattr(error,'__notes__',[]),'trace':traceback.format_exception(error)}
 def census():
  frames=sys._current_frames()
  return [{'name':t.name,'ident':t.ident,'native_id':t.native_id,
           'target':getattr(getattr(t,'_target',None),'__qualname__',None),
           'stack':traceback.format_stack(frames[t.ident]) if t.ident in frames else []}
          for t in threading.enumerate() if t.name.startswith('recoryn-')]
 def bind(cls,name,make):
  original=getattr(cls,name);setattr(cls,name,functools.wraps(original)(make(original)))
  restores.append((cls,name,original))
 def start_observer(original):
  def call(thread,*a,**kw):
   watched=thread.name.startswith('recoryn-')
   if watched:emit('THREAD_START',name=thread.name,object_id=id(thread),stack=traceback.format_stack(limit=14))
   try:result=original(thread,*a,**kw)
   except BaseException as error:
    if watched:emit('THREAD_START_ERROR',name=thread.name,error=err(error))
    raise
   if watched:emit('THREAD_STARTED',name=thread.name,object_id=id(thread),native_id=thread.native_id)
   return result
  return call
 bind(threading.Thread,'start',start_observer)
 def pool_init(original):
  def call(pool,*a,**kw):
   result=original(pool,*a,**kw)
   if pool._thread_name_prefix.startswith('recoryn-'):emit('POOL_CREATED',pool_id=id(pool),prefix=pool._thread_name_prefix,stack=traceback.format_stack(limit=14))
   return result
  return call
 def pool_shutdown(original):
  def call(pool,*a,**kw):
   watched=pool._thread_name_prefix.startswith('recoryn-')
   if watched:emit('POOL_SHUTDOWN_BEGIN',pool_id=id(pool),prefix=pool._thread_name_prefix,stack=traceback.format_stack(limit=10))
   try:result=original(pool,*a,**kw)
   except BaseException as error:
    if watched:emit('POOL_SHUTDOWN_ERROR',pool_id=id(pool),error=err(error))
    raise
   if watched:emit('POOL_SHUTDOWN_RETURN',pool_id=id(pool),threads=[{'name':t.name,'alive':t.is_alive()} for t in pool._threads])
   return result
  return call
 bind(concurrent.futures.ThreadPoolExecutor,'__init__',pool_init)
 bind(concurrent.futures.ThreadPoolExecutor,'shutdown',pool_shutdown)
 target=spec['target'];product_installed=[False];last_threads=[None];phases=[];nodes=[];collection_errors=[]
 def targeted():return active[0]==target or ('::test_external_corruption_is_read_once_during_unsettled_recording[GS02-F1-PCM-' in active[0])
 def library_snapshot(lib):
  bound=getattr(lib._sql_bounds,'current',None);section=getattr(lib._sql_current,'value',None)
  return {'root':str(lib.root),'library_id':id(lib),'purpose':getattr(section,'purpose',None),
    'bound_kind':getattr(bound,'kind',None),'deadline':getattr(bound,'deadline',None),
    'fences':dict(lib._sql_fenced._values),'authority_epoch':lib._authority.epoch,'history_version':lib._history_version,'receipt_id':id(lib._authority.receipt),'intent_stamp':lib._intent_stamp,'published_observation':lib._published_observation,
    'sql_closing':lib._sql_closing,'registration_clock_is_real':getattr(sys.modules['recoryn.storage.library'],'_registration_clock') is clock}
 def service_snapshot(service):
  return {'session_id':service.session_id,'service_id':id(service),'ACK':service.capture_control_state(),
    'writer_error':None if service._writer_error is None else {'id':id(service._writer_error),'type':type(service._writer_error).__name__,'args':service._writer_error.args},
    'library':library_snapshot(service.library)}
 def install_product():
  module=sys.modules.get('recoryn.app.recording');lm=sys.modules.get('recoryn.storage.library');db=sys.modules.get('recoryn.storage._library_db')
  if module is None or lm is None or db is None or product_installed[0]:return
  product_installed[0]=True
  def fail(original):
   def call(service,error):
    if targeted():services.add(service);emit('WRITER_FAIL_PRIMARY',error=err(error),state=service_snapshot(service))
    return original(service,error)
   return call
  bind(module.RecordingService,'_fail',fail)
  def stopped(original):
   def call(service,*a,**kw):
    if targeted():services.add(service);emit('ACTUAL_STOP_BEGIN',state=service_snapshot(service))
    try:result=original(service,*a,**kw)
    except BaseException as error:
     if targeted():emit('ACTUAL_STOP_ERROR',error=err(error),state=service_snapshot(service))
     raise
    if targeted():emit('ACTUAL_STOP_RETURN',result=result,state=service_snapshot(service))
    return result
   return call
  bind(module.RecordingService,'stop',stopped)
  def observation(name):
   def make(original):
    def call(lib,*a,**kw):
     try:return original(lib,*a,**kw)
     except BaseException as error:
      if targeted():
       chain=[];current=error;seen=set()
       while current is not None and id(current) not in seen and len(chain)<8:
        seen.add(id(current));chain.append(err(current));current=current.__context__
       emit('CAPTURE_OBSERVATION_ERROR',method=name,errors=chain,state=library_snapshot(lib))
      raise
    return call
   return make
  for name in ('_writer_names','_append_check','_writer_intent'):
   bind(lm.Library,name,observation(name))
  def registration(original):
   def call(lib,descriptor,deadline):
    if targeted():emit('REGISTER_BODY_BEGIN',deadline=deadline,real_remaining=deadline-clock() if lm._registration_clock is clock else None,state=library_snapshot(lib))
    try:result=original(lib,descriptor,deadline)
    except BaseException as error:
     if targeted():emit('REGISTER_BODY_ERROR',deadline=deadline,error=err(error),state=library_snapshot(lib))
     raise
    if targeted():emit('REGISTER_BODY_RETURN',deadline=deadline,state=library_snapshot(lib))
    return result
   return call
  bind(lm.Library,'_register_chunk',registration)
  def commit(original):
   def call(view):
    lib=getattr(view.owner.outside,'__self__',None)
    watched=targeted() and isinstance(lib,lm.Library)
    if watched:emit('COMMIT_BEGIN',state=library_snapshot(lib))
    try:result=original(view)
    except BaseException as error:
     if watched:emit('COMMIT_ERROR',error=err(error),commit_returned=view.commit_returned,state=library_snapshot(lib))
     raise
    if watched:emit('COMMIT_RETURN',commit_returned=view.commit_returned,state=library_snapshot(lib))
    return result
   return call
  bind(db._SQLAccess,'commit',commit)
  def fence(original):
   def call(fences,key):
    result=original(fences,key)
    if targeted():emit('FENCE_PUBLISHED',session_id=key,stamp=fences._values.get(key),stack=traceback.format_stack(limit=10))
    return result
   return call
  bind(lm._TargetFences,'add',fence)
  def seal(original):
   def call(writer,*a,**kw):
    if targeted():emit('SEAL_BEGIN',writer_id=id(writer))
    try:result=original(writer,*a,**kw)
    except BaseException as error:
     if targeted():emit('SEAL_ERROR',writer_id=id(writer),error=err(error))
     raise
    if targeted():emit('SEAL_RETURN',writer_id=id(writer))
    return result
   return call
  bind(sys.modules['recoryn.storage.chunks'].ChunkWriter,'seal',seal)
 class Plugin:
  def pytest_sessionstart(self,session):
   dump(out/'config.json',{'rootpath':str(session.config.rootpath),'inipath':str(session.config.inipath),'pid':os.getpid(),'ppid':os.getppid()})
   assert session.config.rootpath==root
  def pytest_collectreport(self,report):
   if report.failed:collection_errors.append({'node':report.nodeid,'trace':str(report.longrepr)})
  def pytest_collection_modifyitems(self,session,config,items):
   if collection_errors:return
   def xml_id(item):
    parts=mangle_test_address(item.nodeid);return '.'.join(parts[:-1])+'::'+parts[-1]
   actual=[xml_id(i) for i in items]
   if spec['mode']=='full':
    assert actual==spec['full_XML_order'],'full order changed'
    assert len(actual)==31328 and len(set(actual))==31328
   else:
    assert [i.nodeid for i in items]==spec['required_nodes'],'focused exact order changed'
   nodes.extend(i.nodeid for i in items)
   dump(out/'selection.json',{'collected':len(actual),'actual_nodes':nodes,'exact_order':True,'missing':0,'added':0,'duplicates':len(nodes)-len(set(nodes))})
   install_product()
  def pytest_runtest_setup(self,item):
   active[0]=item.nodeid;install_product()
   threads=census();identities=[(r['name'],r['ident']) for r in threads]
   if identities!=last_threads[0] or targeted():emit('THREAD_CENSUS_BEFORE',threads=threads);last_threads[0]=identities
   if targeted():emit('TARGET_BEGIN',threads=threads)
  def pytest_runtest_logreport(self,report):
   row={'node':report.nodeid,'when':report.when,'outcome':report.outcome,'duration':report.duration,'wasxfail':getattr(report,'wasxfail',None),'longrepr':str(report.longrepr) if report.failed else None}
   phases.append(row)
   with (out/'phases.jsonl').open('ab') as f:f.write((json.dumps(row)+'\n').encode())
   if report.when=='teardown' and targeted():emit('TARGET_END',threads=census(),services=[service_snapshot(x) for x in services])
   if report.when=='teardown' and report.nodeid.startswith('tests/integration/test_deletion_history_authority.py::'):emit('UI_MODULE_TEARDOWN_THREADS',threads=census())
  def pytest_sessionfinish(self,session,exitstatus):
   emit('SESSION_END',exitstatus=int(exitstatus),threads=census())
   for cls,name,original in reversed(restores):setattr(cls,name,original)
   dump(out/'observations-final.json',{'restored':len(restores),'product_observers_installed':product_installed[0],'records':serial[0],'self_final_approval':False})
 start=clock();code=pytest.main(spec['flags'],plugins=[Plugin()])
 after={n:sha(root/n) for n in spec['raw_source_files']}
 assert after==spec['raw_source_files']
 origins={n:str(m.__file__) for n,m in sys.modules.items() if (n=='recoryn' or n.startswith('recoryn.')) and getattr(m,'__file__',None)}
 assert all(Path(p).resolve().is_relative_to(root.resolve()) for p in origins.values())
 dump(out/'phases.json',phases);dump(out/'collection-errors.json',collection_errors)
 dump(out/'audit.json',{'exit':int(code),'wall':clock()-start,'actual_python':sys.executable,'pid':os.getpid(),'ppid':os.getppid(),
  'source_raw_unchanged':True,'origins':origins,'nodes':nodes,'self_final_approval':False})
 return int(code)

if __name__=='__main__':
 spec=json.loads(Path(sys.argv[1]).read_text('utf8'))
 if len(sys.argv)>2 and sys.argv[2]=='child':sys.exit(child(spec))
 out=Path(spec['evidence']);assert not (out/'process.json').exists()
 env=dict(os.environ,QT_QPA_PLATFORM='offscreen',HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
  PYTHONPATH=str(Path(spec['root'])/'src'),MYPYPATH='src',PYTHONDONTWRITEBYTECODE='1',
  TEMP=str(out/'t'),TMP=str(out/'t'),RUFF_CACHE_DIR=str(out/'ruff-cache'),MYPY_CACHE_DIR=str(out/'mypy-cache'),PIP_CACHE_DIR=str(out/'pip-cache'))
 argv=[sys.executable,'-I','-B',str(Path(__file__).resolve()),str(Path(sys.argv[1]).resolve()),'child']
 start=clock()
 with (out/'stdout.log').open('wb') as so,(out/'stderr.log').open('wb') as se:
  process=subprocess.Popen(argv,cwd=spec['root'],env=env,stdout=so,stderr=se)
  dump(out/'process-input.json',{'argv':argv,'pid':process.pid,'parent_pid':os.getpid(),'cwd':spec['root'],'runner_sha256':sha(__file__),'input_sha256':sha(sys.argv[1])})
  result=process.wait()
 dump(out/'process.json',{'exit':result,'wall':clock()-start});print(json.dumps({'exit':result,'wall':clock()-start}))
 sys.exit(result)
