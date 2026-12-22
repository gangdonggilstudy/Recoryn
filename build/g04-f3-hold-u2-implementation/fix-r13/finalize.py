"""Freeze R13 implementation and precise old-contract failures, without approving it."""
from pathlib import Path
import ast,difflib,hashlib,json,os,shutil,xml.etree.ElementTree as ET
s=Path(__file__).resolve().parent;own=s.parent;repo=s.parents[2]
read=lambda p:json.loads(p.read_text('utf8'))
def rec(p):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'lf_bytes':len(lf),'lf_sha256':hashlib.sha256(lf).hexdigest()}
def dump(p,v):p.write_bytes((json.dumps(v,indent=2)+'\n').encode())
def safe_jsons(base):
 for directory,dirs,files in os.walk(base,followlinks=False):
  folder=Path(directory);dirs[:]=[n for n in dirs if not (folder/n).is_symlink() and not ((folder/n).is_junction() if hasattr(folder/n,'is_junction') else False)]
  for name in files:
   p=folder/name
   if p.suffix=='.json' and not p.is_symlink():yield p
assert not (s/'final.json').exists() and not (s/'seal.json').exists()
prior=read(s/'prior-submission/seal.json');relocation={}
for n,v in prior['inventory'].items():
 p=s/'prior-submission'/n if n in ('report.md','final.json') else own/n
 assert rec(p)==v,n
 if n in ('report.md','final.json'):
  assert rec(own/n)==v;relocation[n]={'preserved_path':p.relative_to(own).as_posix(),**v}
assert len(prior['inventory'])==713
pin=read(s/'candidate-pin-final.json')['candidate19'];spec=read(own/'fix-r12/exact23-input.json')
for n,h in pin.items():
 p=s/'candidate'/n;assert rec(p)['raw_sha256']==rec(p)['lf_sha256']==h
 spec['files'][n]={'source':p.relative_to(repo).as_posix(),'lf_sha256':h}
assert len(pin)==19 and len(spec['files'])==23
dump(s/'exact23-input.json',spec)
source={n:{'source':v['source'],**rec(repo/v['source'])} for n,v in spec['files'].items()}
assert all(v['lf_sha256']==spec['files'][n]['lf_sha256'] for n,v in source.items())
changes={}
for n,h in read(s/'start-pin.json')['candidate19'].items():
 if pin[n]!=h:
  changes[n]={'old':h,'new':pin[n]};before=(own/'fix-r12/candidate'/n).read_text('utf8');after=(s/'candidate'/n).read_text('utf8')
  (s/('final-delta-'+Path(n).name+'.diff')).write_bytes(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'R12','R13')).encode())
assert set(changes)=={'src/recoryn/storage/library.py','tests/unit/test_library_db_lanes.py'}
def signatures(path):
 cls=next(n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.ClassDef) and n.name=='Library')
 return {n.name:ast.dump(n.args) for n in cls.body if isinstance(n,ast.FunctionDef) and (not n.name.startswith('_') or n.name=='__init__')}
lib=s/'candidate/src/recoryn/storage/library.py';old=own/'fix-r12/candidate/src/recoryn/storage/library.py'
assert signatures(lib)==signatures(old)
def ddl(path):return sorted(n.value for n in ast.walk(ast.parse(path.read_bytes())) if isinstance(n,ast.Constant) and isinstance(n.value,str) and any(x in n.value for x in ('CREATE TABLE','CREATE INDEX','CREATE TRIGGER')))
assert ddl(lib)==ddl(old)
runs={};observations={};gs02=[];proofs={}
labels=['after-active-r1','query-hand-r1','query-hand-r2','gs02-eight-1','gs02-eight-2','gs02-eight-3','new89-lf-r1','new89-crlf-r1','gs02-final-1','gs02-final-2','gs02-final-3','after-active-final']
policy_ids={'G04-HU2-L14','G04-HU2-P10','G04-HU2-P13','G04-HU2-P14','G04-HU2-D08'}
for label in labels:
 e=s/label;inp=read(e/'input.json');audit=read(e/'audit.json');phases=read(e/'phases.json');parent=read(e/'process-input.json')
 assert audit['nonoverlay_equal'] and audit['overlay_equal'] and audit['nonoverlay_count']==454
 assert audit['config']['rootpath']==str(e/'tree') and audit['config']['inipath']==str(e/'tree/pyproject.toml')
 assert parent['parent_product_imports']==[] and parent['parent_pid']==audit['ppid']
 assert all(Path(v).resolve().is_relative_to((e/'tree').resolve()) for v in audit['origins'].values())
 assert read(e/'collection-errors.json')==[] and read(e/'nodes.json')==inp['required_nodes']
 assert len(set(inp['required_nodes']))==len(inp['required_nodes']) and not any(v.get('wasxfail') for v in phases)
 cases=ET.parse(e/'results.xml').getroot().findall('.//testcase');issues=[]
 for c in cases:
  for kind in ('failure','error','skipped'):
   item=c.find(kind)
   if item is not None:issues.append({'node':c.get('name'),'kind':kind,'message':item.get('message'),'trace':item.text})
 counts={k:sum(v['kind']==k for v in issues) for k in ('failure','error','skipped')};counts.update(collected=len(cases),passed=len(cases)-sum(counts.values()))
 assert counts['error']==counts['skipped']==0
 if label.startswith('new89'):
  assert counts['collected']==89 and counts['passed']==84 and counts['failure']==5
  assert {v['node'].split('[')[1].rstrip(']') for v in issues}==policy_ids
  assert len(phases)==267 and all(v['outcome']=='passed' for v in phases if v['when']!='call')
  assert inp['canonical_LF_candidate19']==pin
 else:assert counts['failure']==0 and read(e/'process.json')['returncode']==0
 runs[label]={**counts,'issues':issues,'XML':rec(e/'results.xml'),'process':read(e/'process.json'),'phase_count':len(phases),'config':audit['config'],'parent':parent,'final_candidate19':inp['canonical_LF_candidate19']==pin,'all_declared_source_unchanged':True}
 for p in safe_jsons(e/'pytest-temp'):
  target=s/'observations'/label/p.relative_to(e/'pytest-temp');target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();target.write_bytes(p.read_bytes());observations[target.relative_to(s).as_posix()]={'original':p.relative_to(s).as_posix(),**rec(p)}
  if label.startswith('gs02-final') and p.name=='independent-gs02.json':
   v=read(p);assert v['error'] is None and v['events']==[] and all(x['writer_error'] is None for x in v['snapshots']);gs02.append(v)
  if label=='query-hand-r2' and p.name=='query-only.json':
   v=read(p);assert v['error'] is None and v['ACK_after_cleanup'][1:]==[True]*3 and not v['worker_alive_after_cleanup'];proofs[v['mode']]=v
assert len(gs02)==24 and set(proofs)=={'read','stamp-once','stamp-budget','deleted','tmp','bad-row'}
assert all(runs[k]['final_candidate19'] and runs[k]['passed']==8 for k in ('gs02-final-1','gs02-final-2','gs02-final-3'))
active=read(next((s/'after-active-final/pytest-temp').rglob('r12-actual-tick.json')))
assert active['primary'] is None and active['cleanup']==[] and not active['actual_worker_alive_after_cleanup']
tick=next(v for v in active['events'] if v['event']=='TICK_RETURN');assert tick['chunks']==0 and tick['stamp']==1 and tick['R_reconcile_calls']==0
assert runs['after-active-final']['final_candidate19']
assert read(s/'static-candidate-r2.json')=={'ruff':0,'format':0,'mypy':0}
# The query-only helper cannot discard a fence or construct a drained context.
tree=ast.parse(lib.read_bytes());cls=next(v for v in tree.body if isinstance(v,ast.ClassDef) and v.name=='Library')
query=next(v for v in cls.body if isinstance(v,ast.FunctionDef) and v.name=='_query_only_read')
calls=[ast.unparse(v.func) for v in ast.walk(query) if isinstance(v,ast.Call)]
assert not any('discard' in v or v=='CaptureControlContext' for v in calls)
data={'status':'BLOCKED','role':'AUTHOR_NOT_FINAL_APPROVAL','open':'R13HAND01','decision_required':rec(s/'decision-required.md'),'root_decision':read(repo/'build/g04-f3-hold-u2-scope/decision-r12-ack01.json'),'BASE':spec['base'],'exact23':source,'changes2':changes,'other17_unchanged':True,'docs4_hash_only_unchanged':True,'P_and_D08_expectations_unchanged':True,'public_signatures_unchanged':True,'constructor_DDL_literal_bytes_unchanged':True,'normal89_current_LF_CRLF':'84PASS_5_OLD_CONTRACT_FAIL_EACH','runs':runs,'GS02_final_actual24_PASS':True,'GS02_actual_fail_writer_error0':True,'active_counterexample_exact_program_PASS':active,'query_only_six_named_subtraces':proofs,'query_proof_owns_no_write_permission':True,'actual_mutant_executions':0,'formal_ID_delta':0,'full_current':'NOT_RUN','coverage7_current':'NOT_RUN','wheel_current':'NOT_RUN','prior_R12_713_preserved':True,'history_relocation':relocation,'shared_Git_writes':0,'self_final_approval':False}
dump(s/'result-audit.json',data);dump(s/'observations-manifest.json',observations)
rows=['**BLOCKED — G04-F3-HOLD-U2-FIX-R13 / R13HAND01 기존 시험 계약 결속 판정 필요**','',
'작성 pA / 비작성자 제품 검토 pB / 최종 인수 rcy-claude04. root decision-r12-ack01.json(460dd1b7…)을 구현했다. BASE cf1e561, 정확23(runtime7+시험12+p9 문서4), 기능86+감사3=89·formal ID/분모 불변. R12 원713 봉인·보고·실패는 보존하며 공유/Git/배정표/다른 pane/위임/네트워크 쓰기0이다. 자기 최종 승인0.','',
'## 완료된 query-only 구현','',
'outer 비capture get_session/chunks/sessions_page와 이를 쓰는 list_sessions에 query-only read를 결속했다. 실제 owner/run registration/instance/epoch·fence stamp를 전후 대조하고, 같은 readonly R transaction의 session/chunk/page·삭제 rows에서 반환한다. 미commit 값이나 fenced RAM-only 값을 반환하지 않는다. 실제 target journal/DB 삭제와 RAM negative는 거부/제외하며 page의 기존 history·cursor 계약을 유지한다.','',
'query-only proof는 fence를 삭제하지 않고 drain ACK를 만들지 않는다. 별도 immutable private cut/result는 write/control API에 공급하지 않는다. 기존 _live, 엄격 제어/쓰기의 owner/run/실 ACK·instance/epoch·삭제·동일 stamp 규칙은 유지한다. nested SQL/capture bound/control/registration에는 이 proof가 진입하지 않는다. 초기 fast check 뒤 fence가 생긴 경우도 별도 R proof로 재검증한다.','',
'경합·변경은 원1초 안, 최대1000회 추가·1ms 간격으로 root 밖에서 재관측한다. 실제 R 오류와 공개 원 오류 채널을 임의로 무시하지 않는다. 이미 시작된 OS/native I/O를 강제 중단하는 hard realtime 보장은 하지 않는다. BASE의 unidentified .tmp negative hint는 비권위로만 보존하며 전체 names 안정성을 positive authority로 사용하지 않는다.','',
'기존 L21에6 named subtrace를 추가했다: 실제 active health COMMIT 뒤 root 경합 fence에서 committed RECORDING/v1 읽기 대 미commit PAUSED/v2 배제(get/chunks/page/list), fence 유지와 drain 전 쓰기/제어2거부, stamp 한 번 변경 뒤 새 stable R cut, 지속 stamp 변경/결정적1초 소진 거부, 실제 DB target 삭제 거부, incomplete publication/손상 행의 기존 공개 오류 literal 유지다. stamp 입력은 실제 negative add의 명시 주입이며 native COMMIT/ACK 주입이라고 주장하지 않는다. 각 서비스는 실제 stop/join·close 뒤 True3 ACK·worker0으로 끝났다.','',
'## 판정이 필요한 원 기대 5곳','',
'신규89 LF/CRLF 각각84 PASS/5 FAIL/error·skip0이다. 첫 실패 위치도 같다. 기존 P/D08 기대를 한 글자도 바꾸지 않았다. 원 GS02 기대·input·raw bytes 역시 그대로다.','',
'|ID|실제 첫 실패|기존 계약과 새 판정의 충돌|','|---|---|---|',
'|L14|unit test_library_db_lanes.py:1013, stamp1 != 0|committed CREATED/v0은 맞지만 읽기 뒤 논리 fence 삭제를 요구함. 그 뒤 native-debt 쓰기 oracle는 이 실행에서 미도달|',
'|P10|test_commit_publish_races.py:575, DID NOT RAISE|원 budget 초과 분기는 모든 단언 통과. 단일 새 stamp 뒤 새 stable R cut으로 성공하는 현재 후보와 옛 즉시 거부 기대가 다름|',
'|P13/P14|같은 파일:458, stamp1 != 0|실제 R FINALIZED/v4 반환·native 분리 단언은 통과했지만 read 후 fence0을 요구함. 뒤 restart/control 일부는 미도달|',
'|D08|test_management_commit_isolation.py:388, all stamp0 false|모든 조회/쓰기 entry의 결과·오류는 원 기대와 맞고 마지막 stamp 관측만 read/write 미분리|','',
'최소 요청: 위 읽기 stamp 관측을 유지로 결속하고, 엄격 제어/쓰기의 stamp0은 보존할 명시 승인이 필요하다. P10의 단일 stamp 변경은 새 stable cut 성공을 허용할지, 원 거부를 유지할지 별도 명확화가 필요하다. R12의 strict-entry 경합6 subtrace도 query-only와 제어 경로를 구분해 결속해야 하며 아직 원 프로그램을 적응하지 않았다. 범위·입력·ID·분모·GS02를 바꾸는 제안이 아니다. 상세는 decision-required.md이다.','',
'## 실제 검증','', '|실행|수집|PASS|FAIL|ERROR|SKIP|parent wall(s)|','|---|---:|---:|---:|---:|---:|---:|']
for n,v in runs.items():rows.append(f"|{n}|{v['collected']}|{v['passed']}|{v['failure']}|{v['error']}|{v['skipped']}|{v['process']['wall']:.3f}|")
rows+=['','현재 후보 정적3종 Ruff check·format check·mypy(src/recoryn scripts packaging) PASS다. 초기 source typing/실제 _list_journal tuple API 오류는 제품 import 전에 정정했고 원 static FAIL/source를 보존했다. R13SOURCE02는 새 query 검증의 ValueError/OS 오류를 BASE _live의 원 공개 DELETION_HISTORY_UNAVAILABLE로 좁게 정규화한 사전 감사 정정이다. native session/chunk fetch primary는 접지 않았다.','',
'원 before-active-fence 프로그램은 동일 raw af7d3e0e…로 현재 exact19에서 PASS다. 실제 health COMMIT·fence1 뒤 active 읽기가 성공하고 stamp1이 유지됐으며, 이후 실제 stop 제어만 ACK 뒤 fence를 정리했다. 원 R12의 FAIL은 그대로 보존한다.','',
'원 pB GS02 raw 7f23da58…를 현재 exact19의 독립3사본에서8행씩24회 실행해 모두 PASS/error·skip0, _fail0·writer_error0을 확인했다. 앞선 보정 전24회도 별도 이력이며 최종 결과로 소급하지 않는다. 실제 source/구성·부모/child 출처·exact node·phase/XML·비overlay454 raw는 각 audit/input에 있다.','',
'신규89 두 실행은267 phase가 완결됐고 setup/teardown은 모두 PASS다. call만84 PASS/5 FAIL이며 추가 xfail/skip0이다. 정상 I09/I10 profile은 함수 자체로 PASS지만 89 전체 성공으로 확대하지 않는다. P10 노드 전체를 PASS라 부르지 않으며, 원 budget 분기 통과는 다음 stamp 분기에 도달한 실제 제어 흐름 근거다.','',
'## 후보23 raw=LF SHA256','', '|파일|LF bytes|LF SHA256|','|---|---:|---|']
for n,v in source.items():rows.append(f"|`{n}`|{v['lf_bytes']}|`{v['lf_sha256']}`|")
rows+=['','R12 대비 library.py와 L21 시험2개만 바뀌었다. 다른17 후보·P/loader·p9 문서4는 bytes 그대로이며 문서 의미를 재승인하지 않는다. public Library 서명·생성자 DDL literal bytes도 보존했다. exact23-input.json과 candidate-pin-final.json 및 각 실제 run input이 입력이다.','',
'## 미검증·동결','',
'현재 전체 CRLF suite·coverage7·offline wheel은 NOT_RUN이다. 89의 원 계약 충돌이 열린 상태에서 대규모 실행이나 REVIEW_READY를 주장하지 않는다. R11 전체/coverage/wheel, R12 89 성공을 현재 후보로 소급하지 않는다. 제품 독립 재확인·root 최종 인수/통합·정확 tree·새 CI·실3.11·실장비/음성/모델/vault/전원차단·운영 권위·RSS/OS handle peak·무제한 외부 actor와 hard I/O deadline은 별도다. mutation 실행0이다.','',
'원 R12 inventory713은 root report/final2개만 prior-submission 사본에 매핑해 나머지711 원 경로와 끝에도 대조한다. 이전 R11 inventory1379도 원 history map으로 재대조한다. 원 실패·부분 revision·자료를 지우지 않고, 판정용 JSON/XML/log를 같은 build에 봉인한 뒤 다음 명시 판정을 기다린다.']
(s/'report.md').write_bytes(('\n'.join(rows)+'\n').encode());data['report']=rec(s/'report.md');dump(s/'final.json',data)
shutil.copyfile(s/'report.md',own/'report.md');shutil.copyfile(s/'final.json',own/'final.json')
inventory={};skip={'tree','clone','__pycache__','pytest-temp','t','.git'};suffixes={'.py','.md','.json','.jsonl','.log','.xml','.diff','.patch','.txt'}
for directory,dirs,files in os.walk(s,followlinks=False):
 base=Path(directory);dirs[:]=[n for n in sorted(dirs) if n not in skip and 'cache' not in n.lower() and not n.startswith('format-') and not (base/n).is_symlink() and not ((base/n).is_junction() if hasattr(base/n,'is_junction') else False)]
 for name in sorted(files):
  p=base/name
  if p==s/'seal.json' or p.is_symlink() or p.suffix not in suffixes:continue
  inventory[p.relative_to(own).as_posix()]=rec(p)
for n in ('report.md','final.json','start-r13.py'):inventory[n]=rec(own/n)
seal={'status':'BLOCKED','role':'AUTHOR_NOT_FINAL_APPROVAL','inventory':inventory,'prior_R12_seal':rec(s/'prior-submission/seal.json'),'history_relocation':relocation,'excluded':'tree duplicates/caches/native DB/media, judgement JSON copied separately','self_final_approval':False}
dump(s/'seal.json',seal);shutil.copyfile(s/'seal.json',own/'seal.json')
for n,v in inventory.items():assert rec(own/n)==v,n
for n,v in prior['inventory'].items():
 p=s/'prior-submission'/n if n in ('report.md','final.json') else own/n
 assert rec(p)==v,n
prior11=read(own/'fix-r11/seal.json')
for n,v in prior11['inventory'].items():
 p=own/'fix-r12/prior-submission'/n if n in ('report.md','final.json') else own/n
 assert rec(p)==v,n
print(json.dumps({'status':'BLOCKED','open':'R13HAND01','report':rec(own/'report.md')['raw_sha256'],'final':rec(own/'final.json')['raw_sha256'],'seal':rec(own/'seal.json')['raw_sha256'],'GS02_current':24,'normal89_each':'84 PASS / 5 FAIL','prior_R12_preserved':713,'prior_R11_preserved':1379,'inventory':len(inventory)}))
