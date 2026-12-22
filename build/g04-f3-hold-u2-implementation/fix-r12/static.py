import json
import os
from pathlib import Path
import subprocess
import sys

stage=Path(__file__).resolve().parent
label=sys.argv[1];root=stage/sys.argv[2]
assert not (stage/(label+'.json')).exists()
env=dict(os.environ,RUFF_CACHE_DIR=str(stage/(label+'-ruff-cache')),
    MYPY_CACHE_DIR=str(stage/(label+'-mypy-cache')),MYPYPATH='src',
    TEMP=str(stage),TMP=str(stage),PYTHONDONTWRITEBYTECODE='1')
results={}
for name,args in [('ruff',['ruff','check','src','tests','scripts','packaging']),
                  ('format',['ruff','format','--check','src','tests','scripts','packaging']),
                  ('mypy',['mypy','src/recoryn','scripts','packaging'])]:
    p=subprocess.run([sys.executable,'-I','-B','-m',*args],cwd=root,env=env,capture_output=True)
    (stage/(label+'-'+name+'.log')).write_bytes(p.stdout+p.stderr);results[name]=p.returncode
(stage/(label+'.json')).write_text(json.dumps(results,indent=2)+'\n','utf8')
print(json.dumps(results));sys.exit(int(any(results.values())))
