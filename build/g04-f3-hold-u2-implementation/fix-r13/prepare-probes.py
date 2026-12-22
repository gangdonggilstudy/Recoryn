from pathlib import Path
import hashlib,json,subprocess,sys
s=Path(__file__).resolve().parent;kind,label=sys.argv[1:]
if kind=='active':
 source=s.parent/'fix-r12/before-active-fence-r1/tree/test_review_r12.py';payload=source.read_bytes();filename='test_review_r12.py';nodes=[filename+'::test_actual_active_health_fence_tick']
else:
 source=s.parents[1]/'g04-f3-hold-u2-product-review/recheck-r6-evidence/gs02-eight-3/tree/test_review_gs02.py';payload=source.read_bytes();filename='test_review_gs02.py';nodes=[filename+'::test_review_gs02_repeat[GS02-owned-'+str(i)+'-'+str(t)+']' for i in range(4) for t in (1,2)]
p=s/(label+'-nodes.json');assert not p.exists();p.write_text(json.dumps(nodes),'utf8')
subprocess.run([sys.executable,'-I','-B',str(s/'prepare-run.py'),label,str(p),'crlf'],check=True)
e=s/label;p=e/'tree'/filename;p.write_bytes(payload);v=json.loads((e/'input.json').read_text('utf8'));v['overlay'][filename]=hashlib.sha256(payload).hexdigest();v['timeout']=600
(e/'input.json').write_text(json.dumps(v,indent=2)+'\n','utf8');(e/'probe-source.json').write_bytes((json.dumps({'original_path':str(source),'original_raw_sha256':hashlib.sha256(payload).hexdigest(),'program_byte_identical':True,'formal_ID_delta':0},indent=2)+'\n').encode())
print(json.dumps({'prepared':label,'nodes':len(nodes),'exact_program_raw':hashlib.sha256(payload).hexdigest()}))
