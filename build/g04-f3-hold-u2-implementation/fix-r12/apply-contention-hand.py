from pathlib import Path
import ast,difflib,hashlib,json,os,subprocess,sys,tarfile
s=Path(__file__).resolve().parent;name='tests/integration/test_commit_publish_races.py'
p=s/'candidate'/name;before=p.read_bytes();code=before.decode()
hook='''        assert_new(library, pending=0)
    assert library._sql_owner.coordinator.snapshot() == ()
'''
assert code.count(hook)==1
code=code.replace(hook,'''        assert_new(library, pending=0)
        for mode in ("root", "S", "root-after-R", "budget", "uncertain", "capture-default"):
            _r12_entry_wait_case(library.root.parent, patch, mode)
    assert library._sql_owner.coordinator.snapshot() == ()
''')
code+='\n\n'+(s/'contention-hand.py.txt').read_text('utf8')
ast.parse(code);p.write_bytes(code.encode())
(s/'hand-forward.diff').write_bytes(''.join(difflib.unified_diff(before.decode().splitlines(True),code.splitlines(True),'R11','R12-P10')).encode())
# Format only owned changed files; preserve AST and old raw inputs.
with tarfile.open(s.parent/'stage-4-r3/base-cf1e561-lf.tar') as tar:config=tar.extractfile('pyproject.toml').read()
scratch=s/'format-contention';scratch.mkdir();(scratch/'pyproject.toml').write_bytes(config)
names=['src/recoryn/storage/library.py',name]
original={n:(s/'candidate'/n).read_bytes() for n in names}
for n,b in original.items():q=scratch/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
env=dict(os.environ,RUFF_CACHE_DIR=str(s/'format-cache'),TEMP=str(s),TMP=str(s),PYTHONDONTWRITEBYTECODE='1')
r=subprocess.run([sys.executable,'-I','-B','-m','ruff','format',*names],cwd=scratch,env=env,capture_output=True)
(s/'format-contention.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
for n,b in original.items():
 out=(scratch/n).read_bytes();assert ast.dump(ast.parse(b))==ast.dump(ast.parse(out));(s/'candidate'/n).write_bytes(out)
# Existing isolation hand pin is canonical LF. Rebind only its declared length/hash.
load=s/'candidate/tests/integration/test_management_commit_isolation.py'
text=load.read_text('utf8');oldhand=(s.parent/'fix-r11/candidate'/name).read_bytes();newhand=(s/'candidate'/name).read_bytes()
for a,b in [(str(len(oldhand)),str(len(newhand))),(hashlib.sha256(oldhand).hexdigest(),hashlib.sha256(newhand).hexdigest())]:
 assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b)
load.write_bytes(text.encode())
(s/'contention-final-pin.json').write_bytes((json.dumps({n:hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest() for n in names+['tests/integration/test_management_commit_isolation.py']},indent=2)+'\n').encode())
print('P10 six named subtraces and canonical loader pin frozen')
