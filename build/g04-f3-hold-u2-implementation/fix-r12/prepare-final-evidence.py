from pathlib import Path
import hashlib,json
s=Path(__file__).resolve().parent;repo=s.parents[2]
read=lambda p:json.loads(p.read_text('utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=read(s.parent/'fix-r11/spec-exact23-final-r2.json')
for n in read(s/'start-pin.json')['candidate19']:
 p=s/'candidate'/n;spec['files'][n]={'source':p.relative_to(repo).as_posix(),'lf_sha256':sha(p)}
assert len(spec['files'])==23
(s/'exact23-input.json').write_bytes((json.dumps(spec,indent=2)+'\n').encode())
pin={'candidate23':{n:v['lf_sha256'] for n,v in spec['files'].items()},'spec_sha256':sha(s/'exact23-input.json'),'status':'PARTIAL_CONTENTION_ONLY_ACK_OPEN','self_final_approval':False}
(s/'full-preparation-pin.json').write_bytes((json.dumps(pin,indent=2)+'\n').encode())
audit=(s.parent/'fix-r11/audit-new89-r3.py').read_text('utf8').replace('full-preparation-pin-r3.json','full-preparation-pin.json')
(s/'audit-new89.py').write_bytes(audit.encode())
print('exact23 read-only documentation pins and current19 fixed; full NOT_RUN')
