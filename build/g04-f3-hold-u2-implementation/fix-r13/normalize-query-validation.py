from pathlib import Path
import hashlib,json
s=Path(__file__).resolve().parent;p=s/'candidate/src/recoryn/storage/library.py';before=p.read_bytes();b=before.decode();start=b.index('    def _query_only_read(');end=b.index('    def _reconcile_global_targets(',start);part=b[start:end]
a='''                except OSError:
                    raise ValidationError(_HISTORY_UNAVAILABLE) from None
''';assert part.count(a)==2
part=part.replace(a,'''                except (OSError, ValueError):
                    raise ValidationError(_HISTORY_UNAVAILABLE) from None
''')
a='''                            integer(value[0], minimum=1)
                            if value[1] not in _DELETION_STATUSES:
                                raise ValidationError("Unsupported deletion status")
                            deleted.add(sid)
''';assert part.count(a)==1
part=part.replace(a,'''                            try:
                                integer(value[0], minimum=1)
                                if value[1] not in _DELETION_STATUSES:
                                    raise ValidationError("Unsupported deletion status")
                            except ValueError:
                                if kind == "page":
                                    raise
                                raise ValidationError(_HISTORY_UNAVAILABLE) from None
                            deleted.add(sid)
''')
p.write_bytes((b[:start]+part+b[end:]).encode());(s/'query-source-before-normalization.py.txt').write_bytes(before)
(s/'R13SOURCE02.json').write_bytes((json.dumps({'kind':'preflight existing public error literal audit','before':hashlib.sha256(before).hexdigest(),'basis':'BASE _live catches ValueError/OSError from target deletion verification -> DELETION_HISTORY_UNAVAILABLE; page preserves original _db_intent validation','scope':'only new query-only verification; native session/chunk fetch errors not folded','oracle_change':False},indent=2)+'\n').encode())
p=s/'candidate/tests/unit/test_library_db_lanes.py';b=p.read_text('utf8')
a='for mode in ("read", "stamp-once", "stamp-budget", "deleted"):';assert b.count(a)==1;b=b.replace(a,'for mode in ("read", "stamp-once", "stamp-budget", "deleted", "tmp", "bad-row"):')
a='''        else:
            assert mode == "deleted"
            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
''';assert b.count(a)==1
replacement='''        elif mode in ("tmp", "bad-row"):
            from recoryn.domain import ValidationError

            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
            path = library.root / "deletion-journal/.tmp-r13-explicit-incomplete"
            try:
                if mode == "tmp":
                    path.write_bytes(b"explicit incomplete publication")
                else:
                    native.execute("PRAGMA ignore_check_constraints=ON").close()
                    native.execute("INSERT INTO deleted_sessions VALUES('rec',0,'DELETE_PENDING')").close()
                for operation in (lambda: library.get_session("rec"), lambda: library.chunks("rec")):
                    with pytest.raises(ValidationError) as refused:
                        operation()
                    assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
                assert library._sql_fenced.version("rec") == stamp
                facts.append({"explicit_verification_fault": mode, "original_public_literal": "DELETION_HISTORY_UNAVAILABLE", "stamp": stamp})
            finally:
                if path.exists():
                    path.unlink()
                native.execute("DELETE FROM deleted_sessions WHERE session_id='rec'").close()
                native.close()
                assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        else:
            assert mode == "deleted"
            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
'''
b=b.replace(a,replacement);p.write_bytes(b.encode())
print('existing public verification errors preserved; two additional L21 negative subtraces')
