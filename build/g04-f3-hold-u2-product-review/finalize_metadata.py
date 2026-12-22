"""Freeze classifications and retain small observation files; never rerun tests."""
import hashlib
import json
from pathlib import Path
import shutil

H=Path(__file__).resolve().parent
e=json.loads((H/'evidence-summary-r2.json').read_bytes())
assert e['BASE_comparison']['same_node_set'] and e['BASE_comparison']['same_final_assertions']
assert not e['BASE_comparison']['different_sites']
classification={'RM01':('KILLED','capture pending인데 관리 grant가 먼저 성공; A01:433. 이후 teardown ERROR 별도.'),'RM02':('KILLED','deadline 동일 시각 _PermitExpired 미발생; A09:505. 이후 teardown ERROR 별도.'),'RM03':('KILLED','foreign thread rollback에 원 _LaneError가 발생하지 않음; L16의 actor 오류 단언:95.'),'RM04':('KILLED','실제 known QUEUE_DROP gap frame 합이 0, 기대 4800; 기존 F4 recover:178. DEFERRED 선행 거부가 아닌 목표 gap 단언 도달.'),'RM05':('MASKED','Library close의 LOWER_LEASE_STILL_HELD/ValueError가 먼저 발생하고 Job cleanup의 COORDINATOR_CLOSED가 덮음. close 뒤 Job 정상 사용 목표 미도달.'),'RM06':('KILLED','실제 R 반환·close 뒤 closed 우선 대신 ValidationError; P11:361 exact ValueError 단언.'),'RM07':('MASKED','실제 관리 COMMIT hold/PCM cut 전 _sql_outside ROOT_SQL_REENTRY 거부. guard 검출만이며 I06 목표 미도달.'),'RM08':('KILLED','실제 RAM publication 실패 뒤 uncertainty fence 누락; P13:402.'),'RM09':('KILLED','permit-only를 code6으로 오분류; D10:418 expected code5.'),'RM10':('POLICY_AUDIT_ONLY','실행 의미가 같은 DDL 공백 변경을 독립 BASE literal 감사:7에서 검출. 동적 SQLite 기능 kill 아님.')}
rows=[]
for label,(status,why) in classification.items():
    a=e['mutants'][label]
    spec=json.loads((H/label/'spec.json').read_bytes())
    assert len(a['phase_counts'])>=3
    audit=json.loads((H/label/'audit.json').read_bytes())
    control,target=spec['selection']
    assert audit['nodes']==spec['required_nodes']==[control,target]
    c=[r for r in audit['phases'] if r['node']==control]
    assert [(r['phase'],r['outcome']) for r in c]==[('setup','passed'),('call','passed'),('teardown','passed')]
    target_call=next(r for r in audit['phases'] if r['node']==target and r['phase']=='call')
    assert target_call['outcome']=='failed'
    assert next(r for r in audit['phases'] if r['node']==target and r['phase']=='setup')['outcome']=='passed'
    patch=json.loads((H/label/'patch.json').read_bytes())
    original=(H.parents[1]/'build/g04-f3-hold-u2-implementation/stage-4-r4/candidate'/patch['path']).read_bytes()
    mutant=(H/label/'tree'/patch['path']).read_bytes()
    assert hashlib.sha256(original).hexdigest()==patch['old_source_sha256']
    assert hashlib.sha256(mutant).hexdigest()==patch['mutant_source_sha256']
    pos=patch['span_start_char'];text=mutant.decode()
    assert (text[:pos]+patch['old']+text[pos+len(patch['new']):]).encode()==original
    rows.append({'label':label,'classification':status,'reason':why,'control_all_phases_PASS':True,'target_setup_PASS':True,'target_call_FAIL':True,'target':target,'first_call_failure':next(x for x in a['failed'] if x['phase']=='call'),'XML_extra_phase_cases':a['XML_extra_phase_cases'],'teardown_failures':[x for x in a['failed'] if x['phase']=='teardown'],'single_span_reverse_equal':True,'original_sha256':patch['old_source_sha256'],'mutant_sha256':patch['mutant_source_sha256'],'XML_sha256':a['hashes']['results.xml']})
with (H/'mutation-classification.json').open('xb') as f:f.write((json.dumps({'KILLED':7,'MASKED':2,'POLICY_AUDIT_ONLY':1,'SURVIVED':0,'INVALID':0,'CONTROL_BROKEN':0,'rows':rows},ensure_ascii=True,indent=2)+'\n').encode())
retained=H/'retained-observations';retained.mkdir()
for label in ('lf-new89','lf-regression2338','cleanup-counterexample'):
    for p in (H/label/'pytest-temp').rglob('*.json'):
        if p.name not in ('profile-9.json','profile-10.json','profile-11.json','observation.json') and not p.name.endswith('.origin.json'):continue
        dest=retained/label/p.relative_to(H/label/'pytest-temp')
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
print(json.dumps({'source_single_span_reverse_equal':10,'controls_PASS':10,'goal_KILLED':7,'MASKED':2,'policy_only':1,'normal_call_failures_BASE_equal':36,'retained_observations':sum(p.is_file() for p in retained.rglob('*'))}))
