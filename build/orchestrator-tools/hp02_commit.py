"""Commit the reviewed H-P02 snapshot, preserving all shared working files."""
import hashlib,json,subprocess
from pathlib import Path

repo=Path(__file__).resolve().parents[2]
parent='7420a4e247274f3a6ed3c67e842c3406a566df0e'
tree='55a89e27c6dcf9c71568bc5bc47c404d4677d47e'
files={'docs/collaboration/assignments.md','docs/collaboration/orchestrator-handoff-h02.md',
       'docs/implementation/v1-gap-plan.md','docs/implementation/s3-bundle-plan.md'}
out=repo/'build/hp02-evidence';out.mkdir(exist_ok=True)
def git(*args,input=None):
    return subprocess.check_output(['git',*args],cwd=repo,input=input)
def digest(data):return hashlib.sha256(data).hexdigest()
assert git('rev-parse','HEAD').decode().strip()==parent
assert not git('diff','--cached','--name-only').strip()
assert set(git('diff','--name-only',parent,tree).decode().splitlines())==files
subprocess.run(['git','diff','--check',parent,tree],cwd=repo,check=True)
review=repo/'docs/reviews/gs04-provider-facts-review.md'
review_bytes=review.read_bytes()
assert tree.encode() in review_bytes
assert 'H-P02 문서 교차 확인 — 문서 수락 가능, OPEN 0' in review_bytes.decode('utf-8')
(out/'h-p02-review-snapshot.md').write_bytes(review_bytes)
before={}
for row in git('status','--porcelain=v1','-uall').decode('utf-8').splitlines():
    path=row[3:]
    if path not in files and path!=review.relative_to(repo).as_posix():
        before[path]=digest((repo/path).read_bytes())
message=(repo/'build/orchestrator-tools/hp02-message.txt').read_bytes()
assert not git('interpret-trailers','--parse',input=message).strip()
for word in [b'co-authored',b'signed-off',b'generated with',b'claude.com']:
    assert word not in message.lower()
commit=git('-c','commit.gpgsign=false','commit-tree',tree,'-p',parent,'-F',
           str(repo/'build/orchestrator-tools/hp02-message.txt')).decode().strip()
actual=git('show','-s','--format=%B',commit)
assert not git('interpret-trailers','--parse',input=actual).strip()
assert all(word not in actual.lower() for word in [b'co-authored',b'signed-off',b'generated with',b'claude.com'])
assert git('rev-parse',commit+'^{tree}').decode().strip()==tree
git('update-ref','refs/heads/main',commit,parent)
git('reset','-q')  # index only, per H02; shared working files are retained
assert not git('diff','--cached','--name-only').strip()
assert all(digest((repo/path).read_bytes())==value for path,value in before.items())
result={'unit':'H-P02','parent':parent,'tree':tree,'commit':commit,
        'files':sorted(files),'message':actual.decode('utf-8'),'trailers':[],
        'protected_working_files_unchanged':len(before),
        'independent_review':'w5:p8, H-P02 section accepted / OPEN 0',
        'review_snapshot_sha256':digest(review_bytes),
        'push':'NOT_RUN: waiting for G-P17c CI 45714605921 success'}
(out/'commit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
