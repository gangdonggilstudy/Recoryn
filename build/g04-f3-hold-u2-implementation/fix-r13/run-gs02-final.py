from pathlib import Path
import hashlib,json,subprocess,sys,time
s=Path(__file__).resolve().parent;labels=['gs02-final-1','gs02-final-2','gs02-final-3']
for label in labels:
 subprocess.run([sys.executable,'-I','-B',str(s/'prepare-probes.py'),'gs02',label],check=True)
pin=json.loads((s/'candidate-pin-final.json').read_text('utf8'))['candidate19']
assert all(json.loads((s/n/'input.json').read_text('utf8'))['canonical_LF_candidate19']==pin for n in labels)
(s/'gs02-final-plan.json').write_bytes((json.dumps({'labels':labels,'copies':3,'nodes_each':8,'no_retry':True,'source19':pin,'before_all_three_imports':True,'formal_ID_delta':0},indent=2)+'\n').encode())
results={}
for label in labels:
 start=time.monotonic();p=subprocess.run([sys.executable,'-I','-B',str(s/label/'run.py'),str(s/label/'input.json')],cwd=s,capture_output=True)
 (s/(label+'-parent.stdout.log')).write_bytes(p.stdout);(s/(label+'-parent.stderr.log')).write_bytes(p.stderr)
 results[label]={'returncode':p.returncode,'wall':time.monotonic()-start};(s/'gs02-final-results.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
 print(json.dumps({label:results[label]}),flush=True)
 if p.returncode:sys.exit(p.returncode)
assert all(hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest()==v for n,v in pin.items())
print('final current19 three raw-identical eight-node copies complete')
