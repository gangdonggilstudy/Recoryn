"""Observe the inherited CI without changing Git refs or persisting credentials."""
import json,os,subprocess,time
from pathlib import Path

repo=Path(__file__).resolve().parents[2]
out=repo/'build/hp02-evidence'
out.mkdir(exist_ok=True)
python=repo/'.venv/Scripts/python.exe'
sha='7420a4e247274f3a6ed3c67e842c3406a566df0e'
previous=None
for attempt in range(25):
    call=subprocess.run([str(python),'build/q-ci-read.py',sha,'--jobs'],cwd=repo,
        env={**os.environ,'GCM_INTERACTIVE':'never','PYTHONDONTWRITEBYTECODE':'1'},
        capture_output=True,text=True,encoding='utf-8',timeout=50)
    try:
        rows=[json.loads(line) for line in call.stdout.splitlines() if line.strip()]
        record={'observed_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
                'head':sha,'response':rows,'exit':call.returncode}
    except ValueError:
        record={'head':sha,'error':'CI reader output was not JSON','exit':call.returncode}
    (out/'g17c-ci-latest.json').write_text(json.dumps(record,indent=2)+'\n')
    fingerprint=json.dumps(record.get('response',record),sort_keys=True)
    if fingerprint!=previous:
        print(json.dumps(record),flush=True);previous=fingerprint
    runs=[run for row in record.get('response',[]) for run in row.get('runs',[])]
    if runs and all(run['status']=='completed' for run in runs):break
    time.sleep(50)
