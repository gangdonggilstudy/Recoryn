"""Only the separately authorized noncapture root/S contention retry."""
from pathlib import Path
import ast,difflib,hashlib,json
s=Path(__file__).resolve().parent;p=s/'candidate/src/recoryn/storage/library.py';old=p.read_text('utf8');b=old
def strict(a,z):
 global b
 assert b.count(a)==1,(a[:120],b.count(a))
 b=b.replace(a,z)
strict('from time import monotonic as _entry_clock\n','from time import monotonic as _entry_clock\nfrom time import sleep as _entry_wait\n')
strict('def _reconciliation_root(self, deadline: float | None) -> Iterator[None]:','def _reconciliation_root(\n        self, deadline: float | None, *, _contention: list[bool] | None = None\n    ) -> Iterator[None]:')
strict('''        if _entry_clock() >= deadline or not self._mutex.acquire(blocking=False):
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
''','''        if _entry_clock() >= deadline:
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
        if not self._mutex.acquire(blocking=False):
            if _contention is not None:
                _contention[0] = True
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
''')
start=b.index('    def _reconcile_entry_target(');end=b.index('    def _reconcile_global_targets(',start)
original=b[start:end];attempt=original.replace('def _reconcile_entry_target(','def _reconcile_entry_attempt(',1)
needle='        deadline: float | None = None,\n'
assert attempt.count(needle)==1
attempt=attempt.replace(needle,needle+'        _contention: list[bool] | None = None,\n')
attempt=attempt.replace('with self._reconciliation_root(deadline):','with self._reconciliation_root(deadline, _contention=_contention):')
needle='''        if not lock.acquire(blocking=False):
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
'''
assert attempt.count(needle)==1
attempt=attempt.replace(needle,'''        if not lock.acquire(blocking=False):
            if _contention is not None:
                _contention[0] = True
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
''')
needle='                deadline=deadline,\n';assert attempt.count(needle)==1
attempt=attempt.replace(needle,needle+'                _contention=_contention,\n')
wrapper='''    def _reconcile_entry_target(
        self,
        session_id: str,
        *,
        context: CaptureControlContext | None = None,
        control_owner: _sql._DatabaseOwner | None = None,
        control_binding: tuple[str, int] | None = None,
        deadline: float | None = None,
        retry_contention: bool = False,
    ) -> None:
        """Public entry retries only failed try root/S; actual uncertainty is unchanged."""
        if deadline is None:
            deadline = _entry_clock() + 1.0
        for attempt in range(1001 if retry_contention else 1):
            contention = [False]
            try:
                return self._reconcile_entry_attempt(
                    session_id,
                    context=context,
                    control_owner=control_owner,
                    control_binding=control_binding,
                    deadline=deadline,
                    _contention=contention,
                )
            except StateConflict as error:
                remaining = deadline - _entry_clock()
                if (
                    not retry_contention
                    or not contention[0]
                    or error.args != ("SESSION_OPERATION_IN_PROGRESS",)
                    or remaining <= 0
                    or attempt == 1000
                ):
                    raise
                self._sql_outside()
                _entry_wait(min(0.001, remaining))

'''
b=b[:start]+wrapper+attempt+b[end:]
start=b.index('    def _reconcile_sql_target(');end=b.index('\n\n@dataclass\nclass _SQLSectionState:',start)
part=b[start:end];assert part.count('        deadline: float | None = None,\n')==1
part=part.replace('        deadline: float | None = None,\n','        deadline: float | None = None,\n        _contention: list[bool] | None = None,\n')
assert part.count('with self._reconciliation_root(deadline):')==2
part=part.replace('with self._reconciliation_root(deadline):','with self._reconciliation_root(deadline, _contention=_contention):')
b=b[:start]+part+b[end:]
strict('''                self._reconcile_entry_target(session_id, deadline=deadline)
''','''                self._reconcile_entry_target(
                    session_id,
                    deadline=deadline,
                    retry_contention=getattr(self._capture_scopes, "current", None) is None
                    and getattr(self._sql_capture, "value", None) is None,
                )
''')
ast.parse(b)
(s/'contention-before.py.txt').write_bytes(old.encode())
(s/'contention-forward.diff').write_bytes(''.join(difflib.unified_diff(old.splitlines(True),b.splitlines(True),'R11','R12-contention-only')).encode())
p.write_bytes(b.encode())
(s/'contention-source-pin.json').write_text(json.dumps({'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'candidate_unformatted_sha256':hashlib.sha256(b.encode()).hexdigest(),'scope':'only try root/S retry; active ACK rejection retained and decision-required','extra_attempts_max':1000,'wait_seconds':0.001,'original_budget_seconds':1.0,'private_signal_public':0},indent=2)+'\n','utf8')
print('authorized contention correction only; ACK policy unchanged')
