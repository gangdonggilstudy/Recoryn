"""FIX-R14 step 2: D08 global 'lists' repair-attempt count after sessions_page became query-only."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "tests/integration/test_management_commit_isolation.py"
t = p.read_bytes().decode("utf8")
pairs = [
 ('        writer_rows, attempts, sql_reads = [], [], []\n',
  '        writer_rows, attempts, sql_reads = [], [], []\n        query_page_attempts = []\n'),
 ('                        page = library.sessions_page()\n                        result["sessions"] = [',
  '                        page = library.sessions_page()\n                        query_page_attempts.append(len(attempts))\n                        result["sessions"] = ['),
 ('            "repair_attempts": attempts,\n',
  '            "repair_attempts": attempts,\n            "query_page_repair_attempts": query_page_attempts,\n'),
 ('    assert len(listed["repair_attempts"]) >= 3\n',
  '    # R13HAND01(1): sessions_page is query-only and makes no strict repair attempt;\n'
  '    # pending_deletions and unfinished_inventory still attempt and refuse.\n'
  '    assert listed["query_page_repair_attempts"] == [0]\n'
  '    assert len(listed["repair_attempts"]) >= 2\n'),
]
for a, b in pairs:
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
p.write_bytes(t.encode("utf8"))
print("ok")
