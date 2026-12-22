"""Prepare one new immutable finite run; never overwrite/retry an existing run."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import tarfile

stage=Path(__file__).resolve().parent
own=stage.parent
read=lambda p:json.loads(p.read_text('utf8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
label,nodes_path,eol=sys.argv[1:]
ev=stage/label
assert not ev.exists(), 'new name required'
files={n:(stage/'candidate'/n).read_bytes() for n in read(stage/'inputs.json')['candidate19_initial']}
assert len(files)==19 and all(b'\r' not in b for b in files.values())
for b in files.values():ast.parse(b)
with tarfile.open(own/'stage-4-r3/base-cf1e561-lf.tar') as tar:
    base={m.name:tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
assert len(base)==469
nodes=read(Path(nodes_path));assert len(nodes)==len(set(nodes))
def physical(n,b):return b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if eol=='crlf' and n.endswith('.py') else b
ev.mkdir();root=ev/'tree';root.mkdir()
for n,b in {**base,**files}.items():
    p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(physical(n,b))
spec=read(own/'fix-r6-am3/focused-r2/input.json')
spec.update(root=str(root),evidence=str(ev),eol=eol,
    base_files={n:sha(physical(n,b)) for n,b in base.items()},
    overlay={n:sha(physical(n,b)) for n,b in files.items()},
    canonical_LF_candidate19={n:sha(b) for n,b in files.items()},
    canonical_LF_candidate15={n:sha(b) for n,b in files.items()},
    selection=nodes,required_nodes=nodes,timeout=450,purpose='R13 '+label,
    plan_sha256=sha((stage/'plan.md').read_bytes()))
spec['prior_R12_seal_sha256']=sha((stage/'prior-submission/seal.json').read_bytes())
(ev/'input.json').write_text(json.dumps(spec,indent=2)+'\n','utf8')
(ev/'run.py').write_bytes((own/'fix-r6-am3/focused-r2/run.py').read_bytes())
print(json.dumps({'prepared':label,'nodes':len(nodes),'input_sha256':sha((ev/'input.json').read_bytes())}))
