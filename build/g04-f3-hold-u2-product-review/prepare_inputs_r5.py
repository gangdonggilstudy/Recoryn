import ast,difflib,hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;repo=H.parents[1];A=repo/'build/g04-f3-hold-u2-implementation';R=H/'recheck-r5-evidence';R.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())
assert sha(A/'report.md')=='071a881b14f9e87b8db52917f5245f2a3eacf3407f68c47132e93e8a17e49a36'
assert sha(A/'seal.json').startswith('0acdd392')
final=json.loads((A/'final.json').read_bytes());exact=final['exact23'];assert len(exact)==23
for n,p in exact.items():assert sha(repo/p['source'])==p['raw_sha256']==p['lf_sha256']
pins={str(p.relative_to(repo)):sha(p) for p in [A/'report.md',A/'seal.json',A/'final.json',repo/'build/g04-f3-hold-u2-scope/amendment-am2.json',repo/'build/g04-f3-hold-u2-scope/amendment-am3.json',repo/'build/g04-f3-hold-u2-scope/amendment-am4.json',repo/'build/g04-f3-hold-u2-scope/decision-r7-dead-01.json',H/'recheck-r4.md',H/'recheck-r4-evidence/seal.json',repo/'build/g04-f3-hold-u2-qa/report-r1.md']}
save(R/'inputs.json',{'BASE':final['BASE'],'read_pins':pins,'exact23':exact,'source19':[n for n in exact if not n.startswith('docs/')]})
diff=[];changes={}
for n,pin in exact.items():
    old=A/'fix-r5/candidate'/n;new=repo/pin['source']
    if not old.exists():continue
    if old.read_bytes()==new.read_bytes():continue
    diff+=list(difflib.unified_diff(old.read_text('utf8').splitlines(True),new.read_text('utf8').splitlines(True),'FIX5/'+n,'FIX9/'+n))
    if n.startswith('src/'):
        def fns(p):
            t=ast.parse(p.read_bytes());return {('.'.join([c.name,x.name]) if c else x.name):x for c in [None]+[n for n in t.body if isinstance(n,ast.ClassDef)] for x in (t.body if c is None else c.body) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
        a=fns(old);b=fns(new);changes[n]={k:('added' if k not in a else 'deleted' if k not in b else 'changed') for k in set(a)|set(b) if k not in a or k not in b or ast.dump(a[k],include_attributes=False)!=ast.dump(b[k],include_attributes=False)}
(R/'fix5-to-final.patch').write_bytes(''.join(diff).encode());save(R/'runtime-function-delta.json',changes)
print(json.dumps(changes,indent=2))
