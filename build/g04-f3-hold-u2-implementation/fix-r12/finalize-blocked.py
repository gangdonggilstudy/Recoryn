"""Readback and freeze of partial R12; known public query counterexample stays OPEN."""
from pathlib import Path
import ast,difflib,hashlib,json,os,shutil,xml.etree.ElementTree as ET
s=Path(__file__).resolve().parent;own=s.parent;repo=s.parents[2]
read=lambda p:json.loads(p.read_text('utf8'))
def rec(p):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'lf_bytes':len(lf),'lf_sha256':hashlib.sha256(lf).hexdigest()}
def dump(p,v):p.write_bytes((json.dumps(v,indent=2)+'\n').encode())
assert not (s/'final.json').exists() and not (s/'seal.json').exists()
prior=read(s/'prior-submission/seal.json');relocation={}
for n,v in prior['inventory'].items():
 p=s/'prior-submission'/n if n in ('report.md','final.json') else own/n
 assert rec(p)==v,n
 if n in ('report.md','final.json'):
  assert rec(own/n)==v;relocation[n]={'preserved_path':p.relative_to(own).as_posix(),**v}
assert len(prior['inventory'])==1379
pin=read(s/'candidate-final-pin-r2.json')['candidate19'];spec=read(s/'exact23-input.json')
assert len(pin)==19 and len(spec['files'])==23
source={n:{'source':v['source'],**rec(repo/v['source'])} for n,v in spec['files'].items()}
assert all(v['raw_sha256']==v['lf_sha256']==spec['files'][n]['lf_sha256'] for n,v in source.items())
changes={}
for n,h in read(s/'start-pin.json')['candidate19'].items():
 p=s/'candidate'/n;assert rec(p)['lf_sha256']==pin[n]
 if pin[n]!=h:
  changes[n]={'old':h,'new':pin[n]}
  before=(own/'fix-r11/candidate'/n).read_text('utf8');after=p.read_text('utf8')
  (s/('final-delta-'+p.name+'.diff')).write_bytes(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'R11','R12')).encode())
assert set(changes)=={'src/recoryn/storage/library.py','tests/integration/test_commit_publish_races.py','tests/integration/test_management_commit_isolation.py'}
# No public Library signature change; actual ACK implementation is unchanged.
def public_signature(p):
 c=next(n for n in ast.parse(p.read_bytes()).body if isinstance(n,ast.ClassDef) and n.name=='Library')
 return {n.name:ast.dump(n.args) for n in c.body if isinstance(n,ast.FunctionDef) and (not n.name.startswith('_') or n.name=='__init__')}
library=s/'candidate/src/recoryn/storage/library.py';old=own/'fix-r11/candidate/src/recoryn/storage/library.py'
assert public_signature(library)==public_signature(old)
runs={};observations={}
labels=['before-active-fence-r1','before-contention-r1','after-contention-r1','after-active-fence-r1','new89-lf-r2','new89-crlf-r1']
for label in labels:
 e=s/label;inp=read(e/'input.json');process=read(e/'process.json');audit=read(e/'audit.json');phases=read(e/'phases.json')
 assert read(e/'collection-errors.json')==[]
 assert read(e/'nodes.json')==inp['required_nodes'] and len(read(e/'nodes.json'))==len(set(inp['required_nodes']))
 assert audit['nonoverlay_equal'] and audit['overlay_equal'] and audit['nonoverlay_count']==454
 assert audit['config']['rootpath']==str(e/'tree') and audit['config']['inipath']==str(e/'tree/pyproject.toml')
 assert all(Path(v).resolve().is_relative_to((e/'tree').resolve()) for v in audit['origins'].values())
 parent=read(e/'process-input.json');assert parent['parent_product_imports']==[] and parent['parent_pid']==audit['ppid']
 cases=ET.parse(e/'results.xml').getroot().findall('.//testcase');issues=[]
 for c in cases:
  for k in ('failure','error','skipped'):
   v=c.find(k)
   if v is not None:issues.append({'node':c.get('name'),'kind':k,'message':v.get('message'),'trace':v.text})
 counts={k:sum(i['kind']==k for i in issues) for k in ('failure','error','skipped')};counts.update(collected=len(cases),passed=len(cases)-sum(counts.values()))
 runs[label]={**counts,'process':process,'XML':rec(e/'results.xml'),'issues':issues,'all_actual_source_unchanged':True,'phase_count':len(phases),'final_candidate19':inp['canonical_LF_candidate19']==pin,'parent':parent,'config':audit['config']}
 for directory,dirs,files in os.walk(e/'pytest-temp',followlinks=False):
  base=Path(directory);dirs[:]=[n for n in dirs if not (base/n).is_symlink() and not ((base/n).is_junction() if hasattr(base/n,'is_junction') else False)]
  for name in files:
   p=base/name
   if p.suffix!='.json' or p.is_symlink():continue
   target=s/'observations'/label/p.relative_to(e/'pytest-temp');target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();target.write_bytes(p.read_bytes());observations[target.relative_to(s).as_posix()]={'original':p.relative_to(s).as_posix(),**rec(p)}
assert runs['before-active-fence-r1']['failure']==runs['after-active-fence-r1']['failure']==1
assert runs['after-contention-r1']['passed']==6 and runs['before-contention-r1']['failure']==4
assert all(runs[k]['passed']==89 and runs[k]['failure']==runs[k]['error']==runs[k]['skipped']==0 and runs[k]['final_candidate19'] for k in ('new89-lf-r2','new89-crlf-r1'))
native=next((s/'after-active-fence-r1/pytest-temp').rglob('r12-actual-tick.json'));counter=read(native)
tick=next(v for v in counter['events'] if v['event']=='TICK_ACTUAL_ERROR');facts=next(v['facts'] for v in counter['events'] if v['event']=='INDEPENDENT_COMMITTED_R_DIAGNOSTIC_ONLY')
assert tick['args']==['SESSION_OPERATION_IN_PROGRESS'] and tick['R_reconcile_calls']==0 and tick['stamp']==1 and tick['ACK'][1:]==[False]*3
assert tick['S']=='None' and tick['H']=={'writer':'None','readers':0} and all(v=={'writer':'None','readers':0} for v in tick['K'].values())
assert tick['owner']['active']==0 and tick['coordinator']=='None' and tick['writer_error']=='None'
assert facts['version']==[1] and facts['session']==['RECORDING',1,2,None] and facts['deleted'] is None and not facts['root_owned']
assert counter['cleanup']==[] and counter['ACK_after_cleanup'][1:]==[True]*3 and not counter['actual_worker_alive_after_cleanup']
assert read(s/'static-final-r2.json')=={'ruff':0,'format':0,'mypy':0}
normal={k:read(s/k/'result-audit.json') for k in ('new89-lf-r2','new89-crlf-r1')}
data={'status':'BLOCKED','role':'AUTHOR_NOT_FINAL_APPROVAL','open':'R12-ACK01 / U2P-R-06','decision_required':rec(s/'decision-required.md'),'BASE':spec['base'],'exact23':source,'changes3':changes,'other16_unchanged':True,'docs4_hash_only_unchanged':True,'public_signature_unchanged':True,'actual_ACK_unchanged':True,'runs':runs,'normal89':{k:{'XML':v['XML'],'family_seconds':v['family_all_phases_seconds'],'profiles':v['profiles'],'child_wall':v['child_wall']} for k,v in normal.items()},'actual_counterexample':counter,'contention_retry':{'extra_attempts_max':1000,'wait_seconds_max':0.001,'original_total_budget_seconds':1.0,'root_held_wait':False,'capture_default_retry':False,'actual_uncertainty_retried':False},'whole_current_full':'NOT_RUN','coverage7_current':'NOT_RUN','offline_wheel_current':'NOT_RUN','GS02_natural_3x8_current':'NOT_RUN','original_natural_failure_internal_identity':'NOT_PROVEN; separate sufficient deterministic counterexample','prior_R11_1379_preserved':True,'history_relocation':relocation,'formal_ID_delta':0,'actual_mutation_executions':0,'shared_Git_writes':0,'self_final_approval':False}
dump(s/'result-audit.json',data);dump(s/'observations-manifest.json',observations)
rows=['**BLOCKED — G04-F3-HOLD-U2-FIX-R12 / R12-ACK01 추가 판정 필요**','',
'작성자 w5:pA, 제품 검토 w5:pB, 최종 인수 rcy-claude04. R11 원1379 봉인·원 보고/실패는 보존했다. 공유/Git/배정표/다른 pane/위임/네트워크 쓰기0. 정확23(runtime7+시험12+p9 문서4)·기능86+감사3=89·formal ID/분모 불변이다. 제품 자기 최종 승인0.','',
'## 확인한 원인과 판정 지점','',
'원 R11 bytes의 실제 health COMMIT 반환 뒤 peer root 경합이 실제 _HealthDeferred를 만들고 fence stamp1을 남겼다. peer 반납·join 뒤 chunks의 root 획득은 성공하지만 활성 controller ACK가 False3이므로 R 조회 전 기존 ACK 검사에서 거부됐다. 정정 전 library.py:1739, 현재 _reconcile_entry_attempt:1786의 StateConflict(SESSION_OPERATION_IN_PROGRESS), context=StateConflict(SESSION_LIVE)다. writer_error=None, S 미생성, H/K writer=None·readers0, D active=None, owner active0이다.','',
'동일 공개 조회의 충분 반례이지, traceback이 없던 pB 자연 발생 GS02의 내부 raise와 동일하다고 소급 확정하지 않는다. 실제 동일성은 미검증이다. 상세 요구는 decision-required.md, 실제 원 trace·cause·purpose·stamp·ACK는 observations/와 두 진단 XML/log에 있다.','',
'현재 후보에서 별도 실제 readonly R transaction으로 관측한 facts는 version1 / committed RECORDING,v1,g2 / 삭제 행 없음이다. 원 공개 조회의 거부는 여전히 FAIL이며 fence·ACK는 바꾸지 않았다. 이 사실은 제품 출력에서 손 기대를 만든 것이 아니라 R 자체가 읽지 못한 경우와 drain 권한 선행 거부를 구분한 진단이다. 실제 cleanup은 stop/join·close로 끝났고 worker0·ACK True3·보조 오류0이다.','',
'최소 후속: 비capture의 committed 조회 확인과 drain을 요구하는 제어/쓰기 재조정을 분리할지 root가 판정해야 한다. 같은 owner/run/instance/epoch·target 삭제·동일 stamp는 보존하며, query-only proof일지 fence 자체를 정리할지 결정이 필요하다. ACK 위조·검사 삭제·fence 우회·시험 기대 적응은 구현하지 않았다.','',
'## 독립적으로 완료한 승인 범위','',
'noncapture target entry에만 실제 root/S try 획득 실패를 표시하는 attempt-local marker를 전달한다. 그 실패만 root 밖에서 최대1ms 간격·추가1000회, 원 단일1초 안에서 재시도한다. actual R 오류·권위·동시 stamp 등은 marker가 없으므로 재시도로 바꾸지 않는다. root 반환 뒤에도 S를 반납한 뒤 기다리며 capture default는 원 단회 그대로다. 메시지/purpose 문자열만 보고 경합을 추론하지 않고 새 공개 예외·새 deadline을 만들지 않는다.','',
'기존 P10 안에 root 전·R 반환 뒤 root·S 경합, 예산 소진, 실제 R execute 뒤 명시 read fault, capture default 단회를 named subtrace로 추가했다. 기존 P10의 예산 초과/동시 stamp 부정 경로도 유지하고 통과했다. P11 등 기존 손 기대·입력·ID는 그대로다. P 파일이 바뀌어 isolation loader의 LF canonical 길이·SHA와 설명만 재결속했고 CR0·실제 raw 출처 기록을 유지했다.','',
'before-contention-r1의4 FAIL은 root/S/root-after-R의 실제 StateConflict3과, 예산 행이 기존 즉시 거부여서 wait0인 관측 단언1이다. 이4건을 같은 제품 결함4개나 mutation kill로 세지 않는다. after-contention-r1은6 PASS이며 부분 revision이다. 최종 정확 후보의 P10 안6 subtrace는 LF/CRLF 89 실행에 다시 결속해 모두 통과했다.','',
'|실행|수집|PASS|FAIL|ERROR|SKIP|parent wall(s)|','|---|---:|---:|---:|---:|---:|---:|']
for n,v in runs.items():rows.append(f"|{n}|{v['collected']}|{v['passed']}|{v['failure']}|{v['error']}|{v['skipped']}|{v['process']['wall']:.3f}|")
rows+=['','정적3종 ruff check·format check·mypy(src/recoryn scripts packaging)는 현재 후보에서 PASS다. 첫 import I001은 별칭 import 순서만 정정했고 원 FAIL 로그를 보존했다. strict 전사 도구가 길이39200의 comment/assert2회를 만나 거부한 준비 오류도 보존했으며, 각 전체 span을 정확1회씩 결속했다. 이 둘은 제품 import 전 준비/정적 오류다.','',
'신규89 LF/CRLF는 각각89 PASS·phase267 PASS·error/skip/xfail0, exact selection·rootpath/inipath·부모/실spawn·각 사본 source473/비overlay454 raw 불변을 대조했다. family별60초는 각 result-audit.json에 기록했다. 이 성공은 활성 controller 조회 반례의 성공이나 전체 제품 승인으로 확대하지 않는다.','',
'## 현재 후보23 raw=LF SHA256','', '|파일|LF bytes|LF SHA256|','|---|---:|---|']
for n,v in source.items():rows.append(f"|`{n}`|{v['lf_bytes']}|`{v['lf_sha256']}`|")
rows+=['','R11 대비 변경은 library.py·test_commit_publish_races.py·isolation loader3이다. 다른16 후보와 p9 문서4는 bytes 불변이며 문서 의미를 재승인하지 않는다. current exact23-input.json과 candidate-final-pin-r2.json 및 각 run input이 실제 입력이다.','',
'## 미실행과 다음 gate','',
'수정 뒤 원 GS02 3사본×8행, 현재 CRLF 전체 suite·coverage7·offline wheel은 NOT_RUN이다. 알려진 결정적 공개 조회 실패와 ACK 정책 판정이 남아 있어, 현재 후보를 REVIEW_READY로 내거나 R11의 전체31326 PASS/coverage7/wheel을 소급하지 않는다. 실3.11·새 CI·실장비/음성·운영 권위·전원차단·무제한 외부 actor·I/O hard deadline·RSS/handle peak도 미검증이다. 원 GS02 기대와 기존 ID/분모·deadline은 유지했다.','',
'원 R11 inventory1379는 root report/final2개만 prior-submission 사본으로 매핑하고 나머지1377은 원 경로에서 끝에도 대조한다. 원 FAIL/입력/로그는 그대로다. 다음 root 명시 판정을 기다린다.']
report='\n'.join(rows)+'\n';(s/'report.md').write_bytes(report.encode());data['report']=rec(s/'report.md');dump(s/'final.json',data)
shutil.copyfile(s/'report.md',own/'report.md');shutil.copyfile(s/'final.json',own/'final.json')
inventory={};skip={'tree','clone','__pycache__','pytest-temp','t','.git'};suffixes={'.py','.md','.json','.jsonl','.log','.xml','.diff','.patch','.txt'}
for directory,dirs,files in os.walk(s,followlinks=False):
 base=Path(directory);dirs[:]=[n for n in sorted(dirs) if n not in skip and 'cache' not in n.lower() and not n.startswith('format-') and not (base/n).is_symlink() and not ((base/n).is_junction() if hasattr(base/n,'is_junction') else False)]
 for name in sorted(files):
  p=base/name
  if p==s/'seal.json' or p.is_symlink() or p.suffix not in suffixes:continue
  inventory[p.relative_to(own).as_posix()]=rec(p)
for n in ('report.md','final.json','start-r12.py'):inventory[n]=rec(own/n)
seal={'status':'BLOCKED','role':'AUTHOR_NOT_FINAL_APPROVAL','inventory':inventory,'prior_R11_seal':rec(s/'prior-submission/seal.json'),'history_relocation':relocation,'excluded':'tree duplicates/caches/native DB and media; judgement JSON copied separately','self_final_approval':False}
dump(s/'seal.json',seal);shutil.copyfile(s/'seal.json',own/'seal.json')
for n,v in inventory.items():assert rec(own/n)==v,n
for n,v in prior['inventory'].items():
 p=s/'prior-submission'/n if n in ('report.md','final.json') else own/n
 assert rec(p)==v,n
print(json.dumps({'status':'BLOCKED','open':'R12-ACK01','report':rec(own/'report.md')['raw_sha256'],'final':rec(own/'final.json')['raw_sha256'],'seal':rec(own/'seal.json')['raw_sha256'],'prior_R11_preserved':1379,'inventory':len(inventory)}))
