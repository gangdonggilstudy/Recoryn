"""Normal push of the reviewed H-P02 commit, strictly gated on inherited CI."""
import json,os,re,subprocess
from pathlib import Path

repo=Path(__file__).resolve().parents[2]
out=repo/'build/hp02-evidence'
record=json.loads((out/'commit.json').read_text(encoding='utf-8'))
commit,parent,tree=record['commit'],record['parent'],record['tree']
url='https://github.com/gangdonggilstudy/Recoryn.git'
env={**os.environ,'GCM_INTERACTIVE':'never'}
def git(*args,input=None):
    return subprocess.check_output(['git',*args],cwd=repo,env=env,input=input)
assert git('rev-parse','HEAD').decode().strip()==commit
assert git('rev-parse',commit+'^{tree}').decode().strip()==tree
assert not git('diff','--cached','--name-only').strip()
read=subprocess.run([str(repo/'.venv/Scripts/python.exe'),'build/q-ci-read.py',parent,'--jobs'],
    cwd=repo,env=env,capture_output=True,text=True,encoding='utf-8',check=True,timeout=50)
rows=[json.loads(line) for line in read.stdout.splitlines() if line.strip()]
runs=[item for row in rows for item in row.get('runs',[])]
jobs=[item for row in rows for item in row.get('jobs',[])]
assert len(runs)==1 and runs[0]['url'].endswith('/45714605921'),rows
assert runs[0]['head_sha']==parent and runs[0]['status']=='completed' and runs[0]['conclusion']=='success',rows
assert {job['name'] for job in jobs}=={'core (3.11)','core (3.13)','optional-runtime'},jobs
assert all(job['status']=='completed' and job['conclusion']=='success' for job in jobs),jobs
(out/'g17c-ci-before-push.json').write_text(json.dumps(rows,indent=2)+'\n')
remote=git('-c','credential.interactive=false','ls-remote',url,'refs/heads/main').decode().split()[0]
assert remote==parent,(remote,parent)
message=git('show','-s','--format=%B',commit)
assert not git('interpret-trailers','--parse',input=message).strip()
assert not re.search(rb'co-authored|signed-off|generated with|claude\.com',message,re.I)
print('ACTUAL_COMMIT_MESSAGE\n'+message.decode('utf-8'),flush=True)
push=subprocess.run(['git','-c','credential.interactive=false','push',url,commit+':refs/heads/main'],
    cwd=repo,env=env,capture_output=True,text=True,encoding='utf-8',timeout=50)
(out/'push.log').write_text(push.stdout+'\n'+push.stderr,encoding='utf-8')
print(push.stdout+push.stderr,flush=True)
assert push.returncode==0,push.returncode
remote=git('-c','credential.interactive=false','ls-remote',url,'refs/heads/main').decode().split()[0]
assert remote==commit,(remote,commit)
subprocess.run(['git','-c','credential.interactive=false','fetch',url,'main:refs/remotes/origin/main'],
    cwd=repo,env=env,check=True,timeout=50)
assert git('rev-parse','refs/remotes/origin/main').decode().strip()==commit
record.update({'push':'PUSHED','remote_main':remote,'origin_main':commit,
               'preceding_ci':'45714605921 all three jobs success','trailers_before_push':[],
               'unit_ci':'PENDING: query exact new head'})
(out/'push.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,ensure_ascii=False,indent=2))
