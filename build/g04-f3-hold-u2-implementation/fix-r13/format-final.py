from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,tarfile
s=Path(__file__).resolve().parent;root=s/'format-final';assert not root.exists();root.mkdir()
with tarfile.open(s.parent/'stage-4-r3/base-cf1e561-lf.tar') as tar:(root/'pyproject.toml').write_bytes(tar.extractfile('pyproject.toml').read())
names=['src/recoryn/storage/library.py','tests/unit/test_library_db_lanes.py'];before={n:(s/'candidate'/n).read_bytes() for n in names}
for n,b in before.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
env=dict(os.environ,RUFF_CACHE_DIR=str(s/'format-final-cache'),TEMP=str(s),TMP=str(s),PYTHONDONTWRITEBYTECODE='1')
r=subprocess.run([sys.executable,'-I','-B','-m','ruff','format',*names],cwd=root,env=env,capture_output=True);(s/'format-final.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
for n,b in before.items():
 out=(root/n).read_bytes();assert ast.dump(ast.parse(b))==ast.dump(ast.parse(out));(s/'candidate'/n).write_bytes(out)
pin={n:hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest() for n in json.loads((s/'start-pin.json').read_text('utf8'))['candidate19']}
(s/'candidate-pin-final.json').write_bytes((json.dumps({'candidate19':pin,'P_expectations_unchanged':True,'formal_ID_delta':0,'before_next_product_import':True},indent=2)+'\n').encode())
print('final current19 fixed; named negative expectations are BASE literals')
