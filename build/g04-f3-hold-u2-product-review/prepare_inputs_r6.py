import ast,difflib,hashlib,json,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;repo=H.parents[1];A=repo/'build/g04-f3-hold-u2-implementation';F=A/'fix-r11';R=H/'recheck-r6-evidence';R.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode())
assert sha(A/'report.md')=='10a74d7c362483cd76650d286bf2870600103a196f5e87674af7db59513e001e'
assert sha(A/'seal.json').startswith('ddac1ada')
spec=json.loads((F/'spec-exact23-final-r2.json').read_bytes());exact=spec['files'];assert len(exact)==23
for n,pin in exact.items():assert sha(repo/pin['source'])==pin['lf_sha256']
paths=[A/'report.md',A/'seal.json',A/'final.json',F/'spec-exact23-final-r2.json',F/'retry-call-audit.md',F/'retry-call-audit.json',F/'plan-clarifications.md',H/'recheck-r5.md',H/'recheck-r5-evidence/seal.json']
pins={str(p.relative_to(repo)):sha(p) for p in paths};snap=R/'read-snapshots';snap.mkdir()
for i,p in enumerate(paths):shutil.copyfile(p,snap/f'{i:02d}-{p.name}')
save(R/'inputs.json',{'BASE':spec['base'],'read_pins':pins,'exact23':exact,'source19':[n for n in exact if not n.startswith('docs/')]})
diff=[];functions={}
for n,pin in exact.items():
    old=A/'fix-r9-cont/candidate'/n;new=repo/pin['source']
    if not old.exists() or old.read_bytes()==new.read_bytes():continue
    diff+=list(difflib.unified_diff(old.read_text('utf8').splitlines(True),new.read_text('utf8').splitlines(True),'FIX9/'+n,'FIX11/'+n))
    if n.startswith('src/'):
        def fns(p):
            t=ast.parse(p.read_bytes());return {('.'.join([c.name,x.name]) if c else x.name):x for c in [None]+[v for v in t.body if isinstance(v,ast.ClassDef)] for x in (t.body if c is None else c.body) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
        a=fns(old);b=fns(new);functions[n]={k:('added' if k not in a else 'deleted' if k not in b else 'changed') for k in set(a)|set(b) if k not in a or k not in b or ast.dump(a[k],include_attributes=False)!=ast.dump(b[k],include_attributes=False)}
(R/'fix9-to-final.patch').write_bytes(''.join(diff).encode());save(R/'function-delta.json',functions);print(json.dumps(functions,indent=2))
