from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,tarfile
s=Path(__file__).resolve().parent;name='tests/unit/test_library_db_lanes.py';p=s/'candidate'/name;b=p.read_text('utf8')
needle='            _r11_subtraces(tmp_path, monkeypatch)\n';assert b.count(needle)==1
b=b.replace(needle,needle+'            for mode in ("read", "stamp-once", "stamp-budget", "deleted"):\n                _r13_query_only_case(tmp_path, monkeypatch, mode)\n')
b+='\n\n'+(s/'query-hand.py.txt').read_text('utf8');ast.parse(b);p.write_bytes(b.encode())
root=s/'format-hand-r1';root.mkdir()
with tarfile.open(s.parent/'stage-4-r3/base-cf1e561-lf.tar') as tar:(root/'pyproject.toml').write_bytes(tar.extractfile('pyproject.toml').read())
q=root/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
env=dict(os.environ,RUFF_CACHE_DIR=str(s/'format-hand-cache'),TEMP=str(s),TMP=str(s),PYTHONDONTWRITEBYTECODE='1')
r=subprocess.run([sys.executable,'-I','-B','-m','ruff','format',name],cwd=root,env=env,capture_output=True);(s/'format-hand-r1.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
assert ast.dump(ast.parse(p.read_bytes()))==ast.dump(ast.parse(q.read_bytes()));p.write_bytes(q.read_bytes())
pin={n:hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest() for n in json.loads((s/'start-pin.json').read_text('utf8'))['candidate19']}
(s/'candidate-pin-r1.json').write_bytes((json.dumps({'candidate19':pin,'P_expectations_unchanged':True,'query_hand_sha256':hashlib.sha256((s/'query-hand.py.txt').read_bytes()).hexdigest(),'formal_ID_delta':0,'before_next_product_import':True},indent=2)+'\n').encode())
(s/'l21-nodes.json').write_text(json.dumps(['tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L21]']),'utf8')
print('L21 four named subtraces frozen; existing P expectations unchanged')
