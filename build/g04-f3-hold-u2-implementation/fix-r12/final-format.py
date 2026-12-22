from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,tarfile
s=Path(__file__).resolve().parent;p=s/'candidate/src/recoryn/storage/library.py';text=p.read_text('utf8')
a='''        """Public entry retries only failed try root/S; actual uncertainty is unchanged."""
        if deadline is None:
''';assert text.count(a)==1
text=text.replace(a,'''        """Public entry retries only failed try root/S; actual uncertainty is unchanged."""
        if session_id not in self._sql_fenced:
            return
        if deadline is None:
''');p.write_bytes(text.encode())
name='tests/integration/test_commit_publish_races.py';prior=(s/'candidate'/name).read_bytes()
with tarfile.open(s.parent/'stage-4-r3/base-cf1e561-lf.tar') as tar:config=tar.extractfile('pyproject.toml').read()
root=s/'format-final';root.mkdir();(root/'pyproject.toml').write_bytes(config)
names=['src/recoryn/storage/library.py',name]
before={n:(s/'candidate'/n).read_bytes() for n in names}
for n,b in before.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
env=dict(os.environ,RUFF_CACHE_DIR=str(s/'format-cache-final'),TEMP=str(s),TMP=str(s),PYTHONDONTWRITEBYTECODE='1')
r=subprocess.run([sys.executable,'-I','-B','-m','ruff','format',*names],cwd=root,env=env,capture_output=True)
(s/'format-final.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
for n,b in before.items():
 out=(root/n).read_bytes();assert ast.dump(ast.parse(b))==ast.dump(ast.parse(out));(s/'candidate'/n).write_bytes(out)
new=(s/'candidate'/name).read_bytes();p=s/'candidate/tests/integration/test_management_commit_isolation.py';text=p.read_text('utf8')
if new!=prior:
 for a,b in [(f'LF blob is {len(prior)} bytes',f'LF blob is {len(new)} bytes'),(f'len(literal) == {len(prior)}',f'len(literal) == {len(new)}'),(hashlib.sha256(prior).hexdigest(),hashlib.sha256(new).hexdigest())]:
  assert text.count(a)==1;text=text.replace(a,b)
 p.write_bytes(text.encode())
pins={n:hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest() for n in json.loads((s/'start-pin.json').read_text('utf8'))['candidate19']}
(s/'candidate-final-pin.json').write_bytes((json.dumps({'candidate19':pins,'actual_hand_oracle_source':'contention-hand.py.txt','formal89_delta':0,'R12_ACK01':'OPEN_NOT_CHANGED','before_product_import':True},indent=2)+'\n').encode())
print('current19/hand/loader frozen before normal89 imports; ACK OPEN remains')
