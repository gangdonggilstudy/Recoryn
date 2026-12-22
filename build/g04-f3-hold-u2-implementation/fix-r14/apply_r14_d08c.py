"""FIX-R14 step 3: D08 'lists' also observes query-only R reads made through the loan."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "tests/integration/test_management_commit_isolation.py"
t = p.read_bytes().decode("utf8")
pairs = [
 ('        original_materialize = lanes._SQLAccess.materialize\n',
  '        original_materialize = lanes._SQLAccess.materialize\n'
  '        original_loan_execute = lanes._ConnectionLoan.execute\n'),
 ('        result, failure = {}, None\n        other = _actor(peer)\n',
  '        def loan_read(\n'
  '            loan,\n'
  '            sql,\n'
  '            parameters=(),\n'
  '            original_loan_execute=original_loan_execute,\n'
  '            sql_reads=sql_reads,\n'
  '        ):\n'
  '            result = original_loan_execute(loan, sql, parameters)\n'
  '            if loan.owner is library._sql_owner and loan.lane == "R":\n'
  '                # R13HAND01(1): the query-only page proof reads R through the loan.\n'
  '                assert loan.request is None and not library._sql_root_owned()\n'
  '                sql_reads.append(sql)\n'
  '            return result\n'
  '\n'
  '        result, failure = {}, None\n        other = _actor(peer)\n'),
 ('                    local.setattr(lanes._SQLAccess, "materialize", staticmethod(read))\n',
  '                    local.setattr(lanes._SQLAccess, "materialize", staticmethod(read))\n'
  '                    local.setattr(lanes._ConnectionLoan, "execute", loan_read)\n'),
]
for a, b in pairs:
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
p.write_bytes(t.encode("utf8"))
print("ok")
