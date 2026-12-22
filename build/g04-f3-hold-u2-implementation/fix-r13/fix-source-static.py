from pathlib import Path
import hashlib,json
s=Path(__file__).resolve().parent;p=s/'candidate/src/recoryn/storage/library.py';b=p.read_text('utf8');before=p.read_bytes()
a='''        deadline = _entry_clock() + 1.0
        for attempt in range(1001):
            targets = (
                tuple(sorted(self._sql_fenced.snapshot()))
                if kind == "page"
                else (session_id,)
                if session_id in self._sql_fenced
                else ()
            )
''';assert b.count(a)==1
b=b.replace(a,'''        if kind == "page":
            if not self._sql_fenced.snapshot():
                return None
        elif session_id is None or session_id not in self._sql_fenced:
            return None
        deadline = _entry_clock() + 1.0
        for attempt in range(1001):
            targets: tuple[str, ...]
            if kind == "page":
                targets = tuple(sorted(self._sql_fenced.snapshot()))
            else:
                assert session_id is not None
                targets = (session_id,) if session_id in self._sql_fenced else ()
''')
a='                    names = self._list_journal(self._journal_stamp())\n';assert b.count(a)==1;b=b.replace(a,'                    names, _settled = self._list_journal(self._journal_stamp())\n')
b=b.replace('@dataclass(frozen=True, slots=True)\nclass _QueryOnly','@dataclass(frozen=True, slots=True, repr=False)\nclass _QueryOnly')
(s/'source-static-r1.py.txt').write_bytes(before);p.write_bytes(b.encode())
(s/'R13STATIC01.json').write_text(json.dumps({'kind':'before-product-import static failure','original_source_sha256':hashlib.sha256(before).hexdigest(),'typing':'explicit str target narrowing','real_private_contract':'_list_journal returns (frozenset names, settled bool); unpack it, do not require global settled state','oracle_input_change':False},indent=2)+'\n','utf8')
print('static typing and actual names API fixed; old source/log preserved')
