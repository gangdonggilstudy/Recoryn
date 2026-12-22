"""Independent AST and literal comparison; no product imports."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import tarfile

H=Path(__file__).resolve().parent
A=H.parents[1]/'build/g04-f3-hold-u2-implementation'
candidate=A/'stage-4-r4/candidate'
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda n,v:(H/n).write_bytes((json.dumps(v,ensure_ascii=True,indent=2)+'\n').encode())
with tarfile.open(H/'base.tar') as tar:
    base={m.name:tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}

def funcs(t):
    out={}
    def walk(n,scope=()):
        for v in ast.iter_child_nodes(n):
            if isinstance(v,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                key=scope+(v.name,)
                if not isinstance(v,ast.ClassDef):out['.'.join(key)]=v
                walk(v,key)
            else:walk(v,scope)
    walk(t)
    return out
def assertions(fn):
    return Counter(ast.dump(n,include_attributes=False) for n in ast.walk(fn) if isinstance(n,ast.Assert))
results={}; ddl={}; api={}; tests={}
for path in sorted(candidate.rglob('*.py')):
    name=path.relative_to(candidate).as_posix();raw=path.read_bytes();t=ast.parse(raw)
    assert b'\r' not in raw
    if name not in base:
        results[name]={'new_file':True,'bytes':len(raw),'sha256':sha(raw)};continue
    bt=ast.parse(base[name]);old,new=funcs(bt),funcs(t)
    if name.startswith('src/'):
        sql=lambda tree:[n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) and ('CREATE TABLE' in n.value.upper() or 'CREATE INDEX' in n.value.upper() or 'CREATE TRIGGER' in n.value.upper())]
        before,after=Counter(sql(bt)),Counter(sql(t))
        ddl[name]={'before_count':sum(before.values()),'after_count':sum(after.values()),'removed_literals':list((before-after).elements()),'new_literals':list((after-before).elements()),'all_ddl_bytes_equal':before==after}
        changed=[]
        for k,f in old.items():
            if k.split('.')[-1].startswith('_'):continue
            if k not in new or ast.dump(f.args)!=ast.dump(new[k].args) or ast.dump(f.returns or ast.Constant(None))!=ast.dump(new[k].returns or ast.Constant(None)):
                changed.append(k)
        api[name]={'public_signature_changes':changed}
    else:
        changed=[]
        for k,f in old.items():
            if k not in new:
                changed.append({'function':k,'removed':True});continue
            nf=new[k]
            if ast.dump(f,include_attributes=False)!=ast.dump(nf,include_attributes=False):
                a,b=assertions(f),assertions(nf)
                changed.append({'function':k,'old_line':f.lineno,'new_line':nf.lineno,'old_asserts':sum(a.values()),'new_asserts':sum(b.values()),'removed_assertions':list((a-b).elements()),'added_assertions':list((b-a).elements()),'old_decorators':[ast.dump(d) for d in f.decorator_list],'new_decorators':[ast.dump(d) for d in nf.decorator_list]})
        tests[name]={'modified_existing_functions':changed,'new_functions':sorted(set(new)-set(old))}
dump('static-ast-audit.json',{'new_files':results,'DDL':ddl,'public_signatures':api,'existing_tests':tests})
print(json.dumps({'all_existing_DDL_equal':all(v['all_ddl_bytes_equal'] for v in ddl.values()),'public_signature_changes':{n:v for n,v in api.items() if v['public_signature_changes']},'old_test_modified':{n:len(v['modified_existing_functions']) for n,v in tests.items()},'removed_assertions':[(n,x['function'],len(x.get('removed_assertions',[]))) for n,v in tests.items() for x in v['modified_existing_functions'] if x.get('removed_assertions')]}))
