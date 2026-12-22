from pathlib import Path
import ast,difflib,hashlib,json
s=Path(__file__).resolve().parent;p=s/'candidate/src/recoryn/storage/library.py';old=p.read_text('utf8');b=old
def strict(a,z):
 global b
 assert b.count(a)==1,(a[:100],b.count(a));b=b.replace(a,z)
at=b.index('    def get_session(self, session_id: str) -> Session:')
end=b.index('    def check_local_catalog(',at);original=b[at:end]
private=original.replace('def get_session(','def _get_session_query(',1).replace('            purpose="get_session",','            query_only=True,\n            purpose="get_session",')
wrapper='''    def get_session(self, session_id: str) -> Session:
        proof = self._query_only_read(session_id, "session")
        if proof is not None:
            assert proof.session is not None
            return proof.session
        try:
            value = self._get_session_query(session_id)
        except StateConflict as error:
            if error.args != ("SESSION_OPERATION_IN_PROGRESS",):
                raise
            proof = self._query_only_read(session_id, "session")
            if proof is None:
                raise
            assert proof.session is not None
            return proof.session
        proof = self._query_only_read(session_id, "session")
        if proof is not None:
            assert proof.session is not None
            return proof.session
        return value

'''
b=b[:at]+wrapper+private+b[end:]
at=b.index('    def chunks(self, session_id: str) -> list[ChunkDescriptor]:');end=b.index('    def _chunk_rows(',at);original=b[at:end]
private=original.replace('def chunks(','def _chunks_query(',1).replace('            purpose="chunks",','            query_only=True,\n            purpose="chunks",')
wrapper='''    def chunks(self, session_id: str) -> list[ChunkDescriptor]:
        proof = self._query_only_read(session_id, "chunks")
        if proof is not None:
            return self._decode_chunks(list(proof.descriptors))
        try:
            value = self._chunks_query(session_id)
        except StateConflict as error:
            if error.args != ("SESSION_OPERATION_IN_PROGRESS",):
                raise
            proof = self._query_only_read(session_id, "chunks")
            if proof is None:
                raise
            return self._decode_chunks(list(proof.descriptors))
        proof = self._query_only_read(session_id, "chunks")
        return self._decode_chunks(list(proof.descriptors)) if proof is not None else value

'''
b=b[:at]+wrapper+private+b[end:]
# Keep public page argument validation verbatim; invoke query-only before and after old read.
at=b.index('    def sessions_page(');end=b.index('    def list_sessions(',at);part=b[at:end]
needle='        with self._sql_section(\n';assert part.count(needle)==1
hook='''        proof = self._query_only_read(
            None, "page", position=position, limit=limit,
            expected_catalog_version=expected_catalog_version,
        )
        if proof is not None:
            return {"sessions": list(proof.sessions), "next": proof.next_cursor, "catalog_version": proof.catalog_version}
'''
part=part.replace(needle,hook+needle).replace('            global_reconciliation="best_effort",','            query_only=True,')
needle='            return {"sessions": result, "next": following, "catalog_version": version}\n';assert part.count(needle)==1
part=part.replace(needle,'''            answer = {"sessions": result, "next": following, "catalog_version": version}
'''+hook+'''        return answer
''')
b=b[:at]+part+b[end:]
strict('        global_reconciliation: Literal["none", "best_effort"] = "none",\n','        global_reconciliation: Literal["none", "best_effort"] = "none",\n        query_only: bool = False,\n')
strict('''            current is None
            and getattr(self._sql_bounds, "current", None) is None
''','''            not query_only
            and current is None
            and getattr(self._sql_bounds, "current", None) is None
''')
at=b.index('    def _reconcile_global_targets(');b=b[:at]+(s/'query-helper.py.txt').read_text('utf8')+'\n'+b[at:]
at=b.index('\n\n@dataclass\nclass _SQLSectionState:')
types='''

@dataclass(frozen=True, slots=True)
class _QueryOnlyCut:
    owner: _sql._DatabaseOwner
    instance: str
    epoch: int
    history_version: int
    stamps: tuple[tuple[str, int], ...]
    controllers: tuple[tuple[object, object, str], ...]


@dataclass(frozen=True, slots=True)
class _QueryOnlyResult:
    session: Session | None = None
    descriptors: tuple[str, ...] = ()
    sessions: tuple[Session, ...] = ()
    next_cursor: str | None = None
    catalog_version: int | None = None
'''
b=b[:at]+types+b[at:];ast.parse(b)
(s/'query-forward-unformatted.diff').write_bytes(''.join(difflib.unified_diff(old.splitlines(True),b.splitlines(True),'R12','R13-query')).encode());p.write_bytes(b.encode())
(s/'query-source-before-format.json').write_bytes((json.dumps({'old':hashlib.sha256(old.encode()).hexdigest(),'new':hashlib.sha256(b.encode()).hexdigest(),'private_signal_or_fence_clear_in_new_helper':False,'P_expectations_changed':False},indent=2)+'\n').encode())
print('query-only source prepared; strict control/write code and original P expectations retained')
