"""G-P12c r2 mutants (case-space section 4) against the r2 candidate content.py.
usage: python mutants_r2.py <MN-1|MN-2|MN-3|CHECK|RESTORE> [tree]"""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c/r2")
SOURCE = ROOT / "candidate/src/recoryn/ui/content.py"
REL = "src/recoryn/ui/content.py"
PINNED = "3cd3ef3e8126e0a81b186e69b0bbe62a1da30a61ed6c0be4482c80d9c7c90422"
REFUSED = [ROOT / "candidate", ROOT / "run/r1-lf", ROOT / "run/base-test"]
BRANCH = """            else _NO_SESSION_TEXT
            if self.session_id is None
            else "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
"""
TEXT = '    "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."\n'
MUTANTS = {
    "MN-1": [(BRANCH, '            else "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."\n')],
    "MN-2": [(BRANCH, BRANCH.replace("if self.session_id is None", "if self.session_id is not None"))],
    "MN-3": [(TEXT, '    "세션 상태 확인 필요 · 목록이 바뀌었을 수 있습니다. 새로고침하세요."\n')],
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def original() -> str:
    data = SOURCE.read_bytes()
    assert sha(data) == PINNED, ("original", sha(data))
    return data.decode("utf-8")


def mutate(ident: str, source: str) -> str:
    text = source
    for old, new in MUTANTS[ident]:
        assert old != new and source.count(old) == 1, (ident, source.count(old))
        text = text.replace(old, new, 1)
    return text


def main(argv: list[str]) -> int:
    ident = argv[1]
    source = original()
    if ident == "CHECK":
        hashes = {sha(source.encode())}
        for name in MUTANTS:
            text = mutate(name, source)
            compile(text, REL, "exec")
            hashes.add(sha(text.encode()))
            print(name, "count=1 compile=ok", sha(text.encode())[:16])
        assert len(hashes) == len(MUTANTS) + 1
        return 0
    tree = pathlib.Path(argv[2]).resolve()
    assert all(tree != refused.resolve() for refused in REFUSED), ("refused tree", tree)
    target = tree / REL
    current = target.read_bytes()
    known = {sha(source.encode())} | {sha(mutate(name, source).encode()) for name in MUTANTS}
    assert sha(current) in known, ("unknown target content", sha(current))
    text = source if ident == "RESTORE" else mutate(ident, source)
    target.write_bytes(text.encode("utf-8"))
    for pyc in (tree / "src/recoryn/ui/__pycache__").glob("content.*.pyc"):
        pyc.unlink()
    print(ident, sha(text.encode())[:16])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
