from pathlib import Path
import hashlib,json,subprocess,sys
s=Path(__file__).resolve().parent;label='after-active-fence-r1'
node='test_review_r12.py::test_actual_active_health_fence_tick';path=s/'after-active-nodes.json';path.write_text(json.dumps([node]),'utf8')
subprocess.run([sys.executable,'-I','-B',str(s/'prepare-run.py'),label,str(path),'crlf'],check=True)
text=(s/'diagnostic-hand.py.txt').read_text('utf8')
a='''            except BaseException as actual:
                events.append({'event':'TICK_ACTUAL_ERROR','''
assert text.count(a)==1
text=text.replace(a,'''            except BaseException as actual:
                with library._sql_owner.borrow("R") as loan, loan.transaction():
                    independent = {
                        "version": tuple(loan.execute("PRAGMA user_version").fetchone()),
                        "session": tuple(loan.execute("SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?", ("rec",)).fetchone()),
                        "deleted": loan.execute("SELECT generation,status FROM deleted_sessions WHERE session_id=?", ("rec",)).fetchone(),
                        "root_owned": library._sql_root_owned(),
                    }
                events.append({"event":"INDEPENDENT_COMMITTED_R_DIAGNOSTIC_ONLY", "facts":independent, "does_not_repair_fence_or_ACK":True})
                events.append({'event':'TICK_ACTUAL_ERROR',''')
a="'H_K':{k:repr(v) for k,v in library._sql_gates.items()},'coordinator':repr(library._sql_owner.coordinator._active)"
assert text.count(a)==1
text=text.replace(a,"'H':{'writer':repr(library._sql_h._writer),'readers':len(library._sql_h._readers)},'K':{k:{'writer':repr(v._writer),'readers':len(v._readers)} for k,v in library._sql_gates.items()},'owner':{'id':id(library._sql_owner),'active':library._sql_owner._active,'instance':library._authority.instance,'epoch':library._authority.epoch},'coordinator':repr(library._sql_owner.coordinator._active)")
e=s/label;p=e/'tree/test_review_r12.py';p.write_bytes(text.encode().replace(b'\n',b'\r\n'));inp=json.loads((e/'input.json').read_text('utf8'));inp['overlay']['test_review_r12.py']=hashlib.sha256(p.read_bytes()).hexdigest()
(e/'input.json').write_text(json.dumps(inp,indent=2)+'\n','utf8');(s/'diagnostic-hand-r2.py.txt').write_bytes(text.encode())
print('after-source diagnostic pinned: actual same cut + separate real R facts; not a fake repair')
