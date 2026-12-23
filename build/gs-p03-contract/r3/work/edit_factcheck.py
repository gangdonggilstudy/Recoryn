"""GS-P03 r3: apply the factcheck (work/factcheck.md) findings to contract.md, cases.md, response.md."""

from __future__ import annotations

import hashlib
from pathlib import Path

R3 = Path(__file__).resolve().parent.parent

BASIS_OLD = (
    "**기준.** 행 번호는 main `ddbb909` 기준이다(r3 작성 때 HEAD와 같고, r1 이후 src·tests 변경은 0이다)."
)
BASIS_NEW = (
    "**기준.** 행 번호는 main `ddbb909` 기준이다. r3 작성 중(2026-12-23 12:23 KST) main이 `9b7ad0a`로 "
    "fast-forward됐다(`2b8275a` OBS1-FIX, `9b7ad0a` G1U). 바뀐 11파일 가운데 이 계약 인용에 걸리는 것은 "
    "`ui/main.py`뿐이고, 인용한 함수는 모두 +26행 밀렸다(`export_selected` `:985`→`:1011`, `run` `:1508`→`:1534`). "
    "`ai_bridge.py`·`content.py`·`content/store.py`·`cli.py`·`storage/`는 bytes가 같다. "
    "g09 문서의 인용 행(`:356`·`:388`)은 그대로다. 구현 계약에서 그때의 HEAD로 다시 고정한다."
)

CONTRACT: list[tuple[str, str]] = [
    (BASIS_OLD, BASIS_NEW),
    (
        "  - GUI 경로의 store 연결 `self._db`는 Library와 같은 `db_path`다(`store.py:286-288`). "
        "그래서 `_live`는 먼저 `self.library.get_session`을 부른다(`:370-371`).\n",
        "  - GUI 경로의 `transcript`는 store 연결 `self._db`를 넘긴다(`store.py:608`). `_live`는 넘겨받은 연결이 "
        "`self._db`일 때 먼저 `self.library.get_session`을 부른다(`:370-371`). `self._db`는 Library와 같은 "
        "`db_path`에 연결된다(`:286-288`).\n",
    ),
    (
        "세션이나 revision이 없으면 `KeyError`다(`:450`).",
        "revision이 없으면 `KeyError`(`store.py:450`), 세션이 없으면 `get_session`의 `KeyError`(`library.py:1290-1291`)다.",
    ),
    (
        "집합은 하나로 정한다(I5, S3-4): `_safe.identifier`의 집합(`_safe.py:27-35`: `CON`·`PRN`·`AUX`·`NUL`·`COM0`~`COM9`·`LPT0`~`LPT9`)에 "
        "Windows 예약 이름 `CONIN$`·`CONOUT$`와 위첨자 숫자 `COM¹`~`COM³`·`LPT¹`~`LPT³`를 더한 상위 집합이다. "
        "`export_target` 안에 이 상수 하나를 두고, 출처 두 곳을 주석으로 적는다\n",
        "집합은 하나로 정한다(I5, S3-4). 저장소에 이미 있는 세 집합의 합집합이다.\n"
        "   - `_safe.identifier`(`_safe.py:27-35`): `CON`·`PRN`·`AUX`·`NUL`·`COM0`~`COM9`·`LPT0`~`LPT9`\n"
        "   - `schema._mb_name`(`schema.py:922-926`): `CLOCK$`·`CONIN$`·`CONOUT$`와 `COM`·`LPT` × `1`~`9`·`¹`~`³`\n"
        "   - `domain` 식별자 검사(`domain/__init__.py:45-46`): `CON`·`PRN`·`AUX`·`NUL`·`COM1`~`9`·`LPT1`~`9`\n"
        "   - `export_target` 안에 이 합집합 상수 하나를 두고, 출처 세 곳을 주석으로 적는다\n",
    ),
    ("**판정 순서 1과 2의 겹침(S2-2).** 순서 1의", "**판정 순서 1 안의 두 검사 겹침(S2-2).** 순서 1의"),
    (
        "**store 예외의 분류 규칙(S2-1).** 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다.\n",
        "**store 예외의 분류 규칙(S2-1).** 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다"
        "(인자 1개이고 그 값이 일치). G-P12c 후보는 `args[0]`만 비교한다(후보 `content.py:61`). 재사용할 때는 `len(error.args) == 1` 조건을 함께 둔다.\n",
    ),
    (
        "집합 밖 예외는 두 함수 모두 `STORAGE_ERROR`를 낸다. 새 code 값은 0이다 / B",
        "집합 밖 예외는, 첫 인자가 닫힌 code 집합이나 identifier 문구(`_deletion_error_code`의 `Unsafe identifier`·`Reserved identifier`)와 맞지 않으면 두 함수 모두 `STORAGE_ERROR`를 낸다. 새 code 값은 0이다 / B",
    ),
    (
        "집합 밖 예외는 두 함수 모두 `STORAGE_ERROR`다. 그 밖의 명령은 `code` 키가 없다.",
        "집합 밖 예외는, 첫 인자가 닫힌 code 집합이나 identifier 문구와 맞지 않으면 두 함수 모두 `STORAGE_ERROR`다(`_deletion_error_code`는 예외 형을 보지 않고 첫 인자만 본다, `cli.py:130-137`). 그 밖의 명령은 `code` 키가 없다.",
    ),
]

CASES: list[tuple[str, str]] = [
    (
        "- `StateConflict(\"CONTENT_SESSION_DELETED\")`: GUI 경로에서 도달하지 않는다(계약 §1.1).",
        "- `StateConflict(\"CONTENT_SESSION_DELETED\")`: GUI 경로에서 사실상 도달하지 않는다(계약 §1.1). 같은 root mutex 안에서 "
        "`Library._writer_intent`가 같은 `deleted_sessions` 행을 먼저 본다. 다른 프로세스의 경쟁은 남는다.",
    ),
    (
        "  - 클릭 뒤 dialog monkeypatch 안에서 그 revision을 store에서 지운다(세션은 남김, 삭제 의도 없음).\n",
        "  - 클릭 뒤 dialog monkeypatch 안에서 그 revision 행을 지운다(세션은 남김, 삭제 의도 없음). "
        "ContentStore에는 revision을 지우는 공개 API가 없으므로 fixture가 같은 DB에 직접 SQL로 지운다.\n",
    ),
]

RESPONSE: list[tuple[str, str]] = [
    (
        "- **행 번호 기준:** main `ddbb909`(r3 작성 때 HEAD와 같다).\n",
        "- **행 번호 기준:** main `ddbb909`. r3 작성 중 main이 `9b7ad0a`로 움직였다. 인용에 걸리는 것은 `ui/main.py` +26행뿐이다(contract 머리 기준 문단).\n",
    ),
    (
        "contract §4.2에 \"판정 순서 1과 2의 겹침\" 문단을 더했다",
        "contract §4.2에 \"판정 순서 1 안의 두 검사 겹침\" 문단을 더했다",
    ),
    (
        "| S3-4 장치 이름 집합 | contract C-A1 순서 5: `_safe.identifier` 집합(COM0·LPT0 포함)에 `CONIN$`·`CONOUT$`·위첨자 숫자를 더한 상위 집합 하나를 `export_target` 상수로 둔다 | `_safe.py:27-35` |",
        "| S3-4 장치 이름 집합 | contract C-A1 순서 5: 저장소의 세 집합(`_safe.identifier`, `schema._mb_name`, `domain` 식별자 검사)의 합집합 하나를 `export_target` 상수로 둔다(`CLOCK$` 포함) | `_safe.py:27-35`, `schema.py:922-926`, `domain/__init__.py:45-46` |",
    ),
]


def apply(path: Path, edits: list[tuple[str, str]]) -> str:
    text = path.read_bytes().decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (path.name, old[:80], text.count(old))
        text = text.replace(old, new)
    data = text.encode("utf-8")
    assert b"\r" not in data
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    for name, edits in (("contract.md", CONTRACT), ("cases.md", CASES), ("response.md", RESPONSE)):
        print(name, len(edits), apply(R3 / name, edits))


if __name__ == "__main__":
    main()
