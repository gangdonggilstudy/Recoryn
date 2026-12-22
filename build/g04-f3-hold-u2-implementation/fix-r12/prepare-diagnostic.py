from pathlib import Path
import hashlib,json,subprocess,sys
s=Path(__file__).resolve().parent;label='before-active-fence-r1'
node='test_review_r12.py::test_actual_active_health_fence_tick'
p=s/'diagnostic-nodes.json';assert not p.exists();p.write_text(json.dumps([node]),'utf8')
subprocess.run([sys.executable,'-I','-B',str(s/'prepare-run.py'),label,str(p),'crlf'],check=True)
e=s/label;b=(s/'diagnostic-hand.py.txt').read_bytes();assert b'\r' not in b
target=e/'tree/test_review_r12.py';target.write_bytes(b.replace(b'\n',b'\r\n'))
inp=json.loads((e/'input.json').read_text('utf8'));inp['overlay']['test_review_r12.py']=hashlib.sha256(target.read_bytes()).hexdigest()
(e/'input.json').write_text(json.dumps(inp,indent=2)+'\n','utf8')
print(json.dumps({'diagnostic1_before_source_change':True,'input_sha256':hashlib.sha256((e/'input.json').read_bytes()).hexdigest()}))
