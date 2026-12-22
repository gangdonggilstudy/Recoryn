"""Read-only run audits/XML; no product imports or new tests."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

H=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def site(text):
    text=text.replace('\\','/')
    matches=re.findall(r'((?:tests/|src/|test_review_)[^\n]*?\.py:\d+: [^\n]+)',text)
    return matches[-1] if matches else text.splitlines()[-1] if text else ''
def summary(label):
    ev=H/label;a=read(ev/'audit.json');nodes=a['nodes']
    phases=Counter((r['phase'],r['outcome']) for r in a['phases'])
    failed=[r for r in a['phases'] if r['outcome']=='failed']
    cases=list(ET.parse(ev/'results.xml').getroot().iter('testcase'))
    children=Counter(x.tag for case in cases for x in case if x.tag in ('failure','error','skipped'))
    duplicates = len(cases)-len({(x.get('classname'),x.get('name')) for x in cases})
    if not label.startswith('RM'): assert duplicates==0
    assert len(nodes)==len(set(nodes))
    launch=read(ev/'launch.json');origin=read(ev/'child-origin.json')
    assert origin['ppid']==launch['parent_pid']
    assert all(Path(p).resolve().is_relative_to(Path(read(ev/'spec.json')['tree'])/'src') for p in a['origins'].values())
    return {'collected':len(nodes),'phase_counts':{k+'/'+v:c for (k,v),c in phases.items()},'XML_testcases':len(cases),'XML_extra_phase_cases':duplicates,'XML_failure':children['failure'],'XML_error':children['error'],'XML_skip':children['skipped'],'child_wall':a['child_wall'],'parent_wall':read(ev/'process.json')['wall'],'exit':a['exit'],'complete_XML':True,'unique_IDs':True,'direct_child':True,'copy_imports_only':True,'files_unchanged':a['files_unchanged'],'files_count':a['file_count'],'failed':[{'node':r['node'],'phase':r['phase'],'site':site(r['longrepr']),'assertion':[x for x in r['longrepr'].splitlines() if x.startswith('>')][-1:] ,'error_lines':[x for x in r['longrepr'].splitlines() if x.startswith('E ')][-6:]} for r in failed],'hashes':{n:sha(ev/n) for n in ('audit.json','results.xml','stdout.log','stderr.log','spec.json','launch.json')}}

labels=['lf-new89','lf-regression2338','crlf-new89','crlf-regression2338','base-common2282','cleanup-counterexample']
all_runs={label:summary(label) for label in labels}
lfbad={x['node']:x for x in all_runs['lf-regression2338']['failed'] if x['phase']=='call'}
basebad={x['node']:x for x in all_runs['base-common2282']['failed'] if x['phase']=='call'}
author=read(H.parents[1]/'build/g04-f3-hold-u2-implementation/stage-4-r4/final2338-r1/phases.json')
authorbad={r['node']:site(r['longrepr']) for r in author if r['when']=='call' and r['outcome']=='failed'}
comparison={'LF_failed':len(lfbad),'BASE_failed':len(basebad),'same_node_set':set(lfbad)==set(basebad)==set(authorbad),'different_sites':[n for n in set(lfbad)&set(basebad)&set(authorbad) if not(lfbad[n]['site']==basebad[n]['site']==authorbad[n])],'same_final_assertions':all(lfbad[n]['site']==basebad[n]['site']==authorbad[n] for n in set(lfbad)&set(basebad)&set(authorbad)),'rows':[{'node':n,'candidate':lfbad[n]['site'],'BASE':basebad.get(n,{}).get('site'),'author':authorbad.get(n)} for n in sorted(lfbad)]}
mutants={}
for i in range(1,11):
    label=f'RM{i:02}'
    if (H/label/'audit.json').exists():mutants[label]=summary(label)
value={'runs':all_runs,'BASE_comparison':comparison,'mutants':mutants}
with (H/'evidence-summary-r2.json').open('xb') as f:f.write((json.dumps(value,indent=2)+'\n').encode())
print(json.dumps({'runs':{n:{k:v for k,v in a.items() if k in ('collected','XML_testcases','XML_failure','XML_error','XML_skip','parent_wall','phase_counts')} for n,a in all_runs.items()},'BASE_comparison':{k:v for k,v in comparison.items() if k!='rows'},'mutants':{n:a['failed'] for n,a in mutants.items()}},indent=2))
