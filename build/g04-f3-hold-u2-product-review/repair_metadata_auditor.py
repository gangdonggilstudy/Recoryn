import hashlib
import json
from pathlib import Path

h=Path(__file__).resolve().parent
raw=(h/'summarize_evidence.py').read_bytes()
text=raw.decode()
old="    assert len({(x.get('classname'),x.get('name')) for x in cases})==len(cases)"
new="    duplicates = len(cases)-len({(x.get('classname'),x.get('name')) for x in cases})\n    if not label.startswith('RM'): assert duplicates==0"
assert text.count(old)==1
text=text.replace(old,new).replace("'XML_testcases':len(cases)","'XML_testcases':len(cases),'XML_extra_phase_cases':duplicates").replace('evidence-summary.json','evidence-summary-r2.json')
with (h/'summarize_evidence_r2.py').open('xb') as f:f.write(text.encode())
value={'classification':'METADATA_AUDITOR_ASSUMPTION_INVALID','original_script_sha256':hashlib.sha256(raw).hexdigest(),'line':22,'assertion':'Unique classname/name XML for every mutant','actual':'RM01/RM02 each have a target call failure plus teardown error; pytest emits an extra testcase element for that collected node. Collected IDs remain unique. Keep raw XML/phases and count extra phase cases explicitly. Normal runs still require unique XML cases.','metadata_preparation_error2':'An inline PowerShell quoting error prevented the r2 script from being created; the following r2 invocation reported missing file. No tests/products executed in that failed metadata command.','test_or_product_reruns':0}
with (h/'metadata-audit-invalid1.json').open('xb') as f:f.write((json.dumps(value,indent=2)+'\n').encode())
