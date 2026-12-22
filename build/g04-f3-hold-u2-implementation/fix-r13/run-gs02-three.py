from pathlib import Path
import json,subprocess,sys,time
s=Path(__file__).resolve().parent;labels=['gs02-eight-1','gs02-eight-2','gs02-eight-3']
for label in labels:
 subprocess.run([sys.executable,'-I','-B',str(s/'prepare-probes.py'),'gs02',label],check=True)
(s/'gs02-three-plan.json').write_bytes((json.dumps({'labels':labels,'copies':3,'nodes_each':8,'no_retry':True,'before_all_three_imports':True,'formal_ID_delta':0},indent=2)+'\n').encode())
results={}
for label in labels:
 start=time.monotonic()
 p=subprocess.run([sys.executable,'-I','-B',str(s/label/'run.py'),str(s/label/'input.json')],cwd=s,capture_output=True)
 (s/(label+'-parent.stdout.log')).write_bytes(p.stdout);(s/(label+'-parent.stderr.log')).write_bytes(p.stderr)
 results[label]={'returncode':p.returncode,'wall':time.monotonic()-start}
 (s/'gs02-three-results.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
 print(json.dumps({label:results[label]}),flush=True)
 if p.returncode:sys.exit(p.returncode)
print('three exact original eight-node copies complete; not product approval')
