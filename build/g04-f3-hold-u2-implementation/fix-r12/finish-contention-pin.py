from pathlib import Path
import hashlib,json
s=Path(__file__).resolve().parent;name='tests/integration/test_commit_publish_races.py';p=s/'candidate'/name
b=p.read_text('utf8');a='''    """Existing P10: actual native fence plus real try root/S contention."""
    from contextlib import contextmanager

''';assert b.count(a)==1
p.write_bytes(b.replace(a,'    """Existing P10: actual native fence plus real try root/S contention."""\n').encode())
old=(s.parent/'fix-r11/candidate'/name).read_bytes();new=p.read_bytes();load=s/'candidate/tests/integration/test_management_commit_isolation.py';text=load.read_text('utf8')
pairs=[(f'The pinned original LF blob is {len(old)} bytes',f'The pinned original LF blob is {len(new)} bytes'),(f'len(literal) == {len(old)}',f'len(literal) == {len(new)}'),(hashlib.sha256(old).hexdigest(),hashlib.sha256(new).hexdigest())]
for a,b in pairs:assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b)
load.write_bytes(text.encode())
(s/'contention-final-pin.json').write_bytes((json.dumps({n:hashlib.sha256((s/'candidate'/n).read_bytes()).hexdigest() for n in ['src/recoryn/storage/library.py',name,'tests/integration/test_management_commit_isolation.py']},indent=2)+'\n').encode())
(s/'R12TOOLS01.json').write_text(json.dumps({'original_preparation_error':'strict scalar length match found2: same comment and assertion; import/test0','original_script_sha256':hashlib.sha256((s/'apply-contention-hand.py').read_bytes()).hexdigest(),'correction':'each intended full span strict1; no input/oracle change','unused_local_import_removed':True},indent=2)+'\n','utf8')
print('canonical pin complete, strict full span x3; original failed prep preserved')
