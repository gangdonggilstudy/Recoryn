"""G-P12c r2 (decisions-r3 GP12C-PB-01): r1 candidate content.py -> r2 candidate.
Every replacement must match exactly once."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SRC = ROOT / "impl/candidate/src/recoryn/ui/content.py"
OUT = ROOT / "r2/candidate/src/recoryn/ui/content.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("c57183bb0aa30d87"), "r1 candidate"
E = [
    ('_MISSING_CODES = frozenset({"CONTENT_SESSION_MISSING"})\n',
     '''_MISSING_CODES = frozenset({"CONTENT_SESSION_MISSING"})
# decisions-r3 (GP12C-PB-01): with no session (a failed selection's or a finished deletion's
# reset) the panel never offers to run a transcription; like the C-R2 safe wording it says
# only what may be the case, deletion included.
_NO_SESSION_TEXT = (
    "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."
)
'''),
    ('''            if revision
            else "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
        )
''', '''            if revision
            else _NO_SESSION_TEXT
            if self.session_id is None
            else "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
        )
'''),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
