"""Final readback and evidence seal. No product or pytest execution."""
import datetime
import hashlib
import json
from pathlib import Path

H=Path(__file__).resolve().parent
REPO=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=json.loads((H/'inputs.json').read_bytes())
for name,pin in inputs['fixed_inputs'].items():assert sha(REPO/name)==pin,name
candidate=REPO/'build/g04-f3-hold-u2-implementation/stage-4-r4/candidate'
for name,pin in inputs['candidate'].items():assert sha(candidate/name)==pin,name
assert sha(H/'base.tar')==inputs['archive_sha256']
assert sha(H/'plan.md')==inputs['plan_sha256']
supplement_paths=[
    'build/g04-f3-hold-design/design-r3.md',
    'build/g04-f3-hold-u1/root-verdict.json',
    'build/g04-f3-hold-u2-implementation/root-verdict-plan-r1.json',
    'build/g04-f3-hold-u2-implementation/stage-2-report-r9.md',
    'build/g04-f3-hold-u2-implementation/stage-3-report-r7.md',
    'build/g04-f3-hold-u2-implementation/stage-4-r3-cont/plan.md',
    'build/g04-f3-hold-u2-implementation/stage-4-r4/plan.md',
    'build/g04-f3-hold-u2-implementation/stage-4-r4/entry-boundary-final-audit.json',
    'build/g04-f3-hold-u2-implementation/stage-4-r4/entry-proof.json',
]
supplement={n:{'raw_sha256':sha(REPO/n),'bytes':(REPO/n).stat().st_size} for n in supplement_paths}
with (H/'reading-evidence.json').open('xb') as f:f.write((json.dumps(supplement,indent=2)+'\n').encode())
summary=json.loads((H/'evidence-summary-r2.json').read_bytes())
assert summary['BASE_comparison']['same_node_set'] and summary['BASE_comparison']['same_final_assertions']
mutants=json.loads((H/'mutation-classification.json').read_bytes())
assert [mutants[k] for k in ('KILLED','MASKED','POLICY_AUDIT_ONLY','INVALID')]==[7,2,1,0]
report=(H/'report.md').read_text('utf8')
assert report.startswith('**CHANGES_REQUESTED') and '](' not in report
profiles=json.loads((H/'independent-profile-arithmetic.json').read_bytes())['lf-new89']
for p in profiles:
    assert f"{p['Gamma_bound']:.6f}" in report and f"{p['r_bound']:.6f}" in report
for label,r in summary['runs'].items():
    assert sha(H/label/'results.xml')==r['hashes']['results.xml']
artifacts={}
for p in sorted(H.rglob('*')):
    if not p.is_file():continue
    rel=p.relative_to(H)
    if any(x in ('tree','pytest-temp','temp','__pycache__') for x in rel.parts):continue
    if rel.as_posix() in ('seal.json','final.json'):continue
    assert not p.is_symlink()
    artifacts[rel.as_posix()]={'bytes':p.stat().st_size,'raw_sha256':sha(p)}
value={'assignment':'G04-F3-HOLD-U2-PRODUCT-REVIEW-R1','verdict':'CHANGES_REQUESTED','OPEN':{'S0':0,'S1':0,'S2':2,'S3':0},'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'BASE':inputs['BASE'],'original_inputs_and_candidate15_unchanged':True,'report_sha256':sha(H/'report.md'),'artifact_count':len(artifacts),'artifacts':artifacts,'excluded':'Execution tree, pytest-temp and temp contents are retained in place but not recursively sealed. Raw input maps, post-run equality audits, XML/phases/logs and selected copied observations are sealed. seal/final self-excluded.','self_final_product_approval':False}
with (H/'seal.json').open('xb') as f:f.write((json.dumps(value,indent=2)+'\n').encode())
final={'verdict':'CHANGES_REQUESTED','OPEN_S2':2,'report_sha256':sha(H/'report.md'),'inputs_sha256':sha(H/'inputs.json'),'seal_sha256':sha(H/'seal.json'),'evidence_sha256':sha(H/'evidence-summary-r2.json'),'artifact_count':len(artifacts)}
with (H/'final.json').open('xb') as f:f.write((json.dumps(final,indent=2)+'\n').encode())
print(json.dumps(final))
