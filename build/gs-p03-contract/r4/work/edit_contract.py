"""GS-P03 contract r4: apply the r3 root recheck (S2-N1, S3-N1..N5) and decisions-r3/r4 to a copy of r3."""

from __future__ import annotations

import hashlib
from pathlib import Path

R4 = Path(__file__).resolve().parent.parent
DOC = R4 / "contract.md"
R3_SHA = "9dc46af5a9bd49dce0b0d6b1e923c965520346dd3618a322a94cb58b49f1996b"

EDITS: list[tuple[str, str]] = [
    # header
    ("— 계약 r3\n\n상태: **계약 초안 r3(DRAFT)**.", "— 계약 r4\n\n상태: **계약 초안 r4(DRAFT)**."),
    ("  - r3: rcy-claude-p9(w5:p9, root 대기 입력 \"G11b 다음\")\n",
     "  - r3: rcy-claude-p9(w5:p9, root 대기 입력 \"G11b 다음\")\n  - r4: rcy-claude-p9(w5:p9, root 배정 r40)\n"),
    ("  - root 판정 `../decisions-r2.json`(GS-P03-DECISIONS-R2)\n- **경우의 수:**",
     "  - root 판정 `../decisions-r2.json`(GS-P03-DECISIONS-R2), `../decisions-r3.json`(GS-P03-DECISIONS-R3)\n"
     "  - r3 `../r3/contract.md`(`9dc46af5…`), root 비작성자 재검토 `../r3-review-root/report.md`(`43bcd764…`, S2 1 / S3 5)\n"
     "  - root 판정 `../decisions-r4.json`(GS-P03-DECISIONS-R4)\n- **경우의 수:**"),
    ("- **r2 대비 바뀐 점과 그 근거:** [response.md](response.md)에 항목별로 있다. r1 대비는 `../r2/response.md`다.\n",
     "- **r3 대비 바뀐 점과 그 근거:** [response.md](response.md)에 항목별로 있다. 그 전 판 대비는 `../r3/response.md`·`../r2/response.md`다.\n"),
    # S3-N4: c separate, before G-P09b
    ("| **b 다음.** G-P09b 착수 전에 공개하거나 G-P09b에 병합(root 결정) |",
     "| **b 다음, 별도 단위로 G-P09b 착수 전에 공개**(decisions-r3). G-P09b의 승인된 15파일은 바꾸지 않는다 |"),
    ("순서(root 판정 decisions-r2): **b → c**. b는 G-P09b 전, a는 G-P12c 공개 뒤·GS-P09 전이다.\n",
     "순서(root 판정 decisions-r2·r3): **b → c → G-P09b**. a는 G-P12c 공개 뒤·GS-P09 전이다(확정).\n"),
    # S3-N5 + S3-N1 (1.1)
    ("`_DELETED_CODES = {\"Session has a deletion intent\", \"CONTENT_SESSION_DELETED\"}`로 정확히 일치하는 args만 분류한다(`build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`).",
     "`_DELETED_CODES = {\"Session has a deletion intent\", \"CONTENT_SESSION_DELETED\"}`를 두고 `args[0]`만 비교한다(`build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`, `:61`)."),
    ("  - 읽은 뒤 쓰기 전에 생긴 의도는 지금 막지 않는다.\n",
     "  - **삭제 완료 갈래(S3-N1).** 삭제가 끝나면 `DELETE FROM sessions`(`library.py:3921`)가 실행되고, FK·`ON DELETE CASCADE`(`schema.py:57`)로 revision 행도 지워진다. 그래서 `_load`는 `_live`(`store.py:454`)보다 먼저 `KeyError(revision_id)`(`:449-450`)를 낸다(기존 시험 `tests/unit/test_content.py:178-183`, G-P12c 범위 초안 `build/g-p12c/scope-draft.md:50`). `StateConflict(\"Session has a deletion intent\")`는 의도가 **아직 대기 중일 때만** 나온다(선례 `tests/unit/test_content.py:170-175`, 열린 ChunkWriter 때문에 `deleted`가 False).\n"
     "  - 읽은 뒤 쓰기 전에 생긴 의도는 지금 막지 않는다.\n"),
    ("판정은 GD-P03-10a A, GD-P03-10b A, GD-P03-13 A(`transcript-<session12>-<revision8>.<ext>`)다. R-08(a 행 수)은 수용됐다. DEF-P03-1은 보류(나중 배정)다.",
     "판정은 GD-P03-10a A, GD-P03-10b A, GD-P03-13 A(`transcript-<session12>-<revision8>.<ext>`)다. R-08(a 행 수)은 수용됐다. "
     "decisions-r3는 119행 수용, c는 별도 단위로 G-P09b 전, DEF-P03-1은 owner root로 GS-P03b 뒤 자기 단위다. "
     "decisions-r4는 MB-11 좁힘, worker 계층(S3-N2), a 59·합 121이다."),
    # S3-N2: module boundary
    ("  - 신규 `src/recoryn/app/export_target.py`\n  - `src/recoryn/ui/content.py`(`export()`와 그 결과 표시만)\n",
     "  - 신규 `src/recoryn/app/export_target.py`: **PySide6를 import하지 않는다**(S3-N2). 대상 판정, worker, no-replace 게시 primitive를 둔다\n"
     "  - `src/recoryn/ui/content.py`(`export()`와 그 결과 표시만): worker에 read·recheck callable을 넘기고, 돌아온 실패 종류와 삭제 예외를 `EXPORT_*` code·문구로 바꾼다\n"),
    ("- **검토.** 계획 G01BR-15에 따라",
     "- **계층(S3-N2, decisions-r4).** `ui/content.py`는 import 때 PySide6를 읽는다(`content.py:16-18`). PySide6는 선택 의존 `desktop`이다(`pyproject.toml:15`). 그래서 분류(`_DELETED_CODES` 재사용)는 `content.py`에 두고, `export_target`은 ui를 import하지 않는다. G-P14b는 CLI에서 PySide6 없이 `export_target`을 import할 수 있다.\n"
     "- **검토.** 계획 G01BR-15에 따라"),
    ("→ ③ store 읽기(`export_transcript`) →", "→ ③ 넘겨받은 read callable 호출(content.py가 `store.export_transcript`를 감싸 넘긴다) →"),
    ("→ ⑦ C-A7 재확인(store 재읽기 + 대상·임시의 `check_path` + 라이브러리 포함 검사, `atomic_json` 선례 `:205-206`) →",
     "→ ⑦ C-A7 재확인(넘겨받은 recheck callable + 대상·임시의 `check_path` + 라이브러리 포함 검사, `atomic_json` 선례 `:205-206`) →"),
    ("새 쓰기 primitive를 만들지 않는다 |", "새 쓰기 primitive를 만들지 않는다. worker는 결과로 **닫힌 실패 종류**(§4.3)를 돌려주고, read·recheck에서 난 예외는 그 객체를 실패 종류 `READ_REFUSED`·`RECHECK_REFUSED`에 담아 그대로 넘긴다(분류는 content.py) |"),
    ("rename 직전에 **`self.store.transcript(revision_id)`를 다시 부른다**(공개 API, `_load` → `_live` → `library.get_session`, 읽기와 같은 권위). 예외가 나면 §4.3 분류 규칙으로 code를 정하고, 게시하지 않고 임시 파일을 지운다",
     "rename 직전에 worker가 recheck callable을 부른다. content.py가 넘기는 callable은 **`self.store.transcript(revision_id)`**다(공개 API, `_load` → `_live` → `library.get_session`, 읽기와 같은 권위). 예외가 나면 worker는 게시하지 않고 임시 파일을 지운 뒤 `RECHECK_REFUSED`(예외 객체 포함)를 돌려준다. content.py가 §4.3 분류 규칙으로 code를 정한다"),
    # S3-N5: name set
    ("   - `schema._mb_name`(`schema.py:922-926`): `CLOCK$`·`CONIN$`·`CONOUT$`와 `COM`·`LPT` × `1`~`9`·`¹`~`³`\n",
     "   - `schema._mb_name`(`schema.py:922-926`): `CON`·`PRN`·`AUX`·`NUL`·`CLOCK$`·`CONIN$`·`CONOUT$`와 `COM`·`LPT` × `1`~`9`·`¹`~`³`(base, 첫 `.` 앞에서 끝 공백을 뺀 이름을 비교, `:924`)\n"),
    # S3-N5 / S3-N1c: wording
    ("| `EXPORT_HISTORY_UNAVAILABLE` | 삭제 이력을 검증할 수 없음(분류 규칙 2) | G-P12c의 삭제 이력 확인 불가 문구와 같은 문구 |",
     "| `EXPORT_HISTORY_UNAVAILABLE` | 삭제 이력을 검증할 수 없음(분류 규칙 2) | G-P12c와 같은 체계·같은 사실을 export에 맞춘 손 문구(G-P12c 문구 \"…내용을 다시 표시하지 못했습니다\", 후보 `content.py:47`은 export 결과로는 사실이 아니므로 그대로 쓰지 않는다) |"),
    ("| 실패와 원본 보존 안내. 남은 임시 이름이 있으면",
     "| 내보내지 못했다는 안내. **원본 보존을 단정하지 않는다**(S3-N1: `KeyError`는 삭제 완료일 수 있다, G-P12c의 넷째 일반 문구 체계와 같은 방식). 남은 임시 이름이 있으면"),
    ("**store 예외의 분류 규칙(S2-1).** 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다(인자 1개이고 그 값이 일치). G-P12c 후보는 `args[0]`만 비교한다(후보 `content.py:61`). 재사용할 때는 `len(error.args) == 1` 조건을 함께 둔다.\n",
     "**worker의 닫힌 실패 종류(S3-N2).** `DONE`, `TARGET_REFUSED`(`ExportTargetError` code를 담음), `READ_REFUSED`·`RECHECK_REFUSED`(원 예외 객체를 담음, 문자열 아님), `IO_FAILED`, `PUBLISH_EXISTS`, `PLATFORM_UNSUPPORTED`. 남은 임시 이름은 결과의 별도 필드다. 이름은 구현 계약에서 고정한다. content.py는 `TARGET_REFUSED`→ 그 code, `PUBLISH_EXISTS`→`EXPORT_TARGET_EXISTS`, `IO_FAILED`·`PLATFORM_UNSUPPORTED`→`EXPORT_FAILED`, `READ_REFUSED`·`RECHECK_REFUSED`→ 아래 분류 규칙으로 바꾼다.\n\n"
     "**store 예외의 분류 규칙(S2-1).** content.py에서 한다. 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다(인자 1개이고 그 값이 일치). G-P12c 후보는 `args[0]`만 비교한다(후보 `content.py:61`). 재사용할 때는 `len(error.args) == 1` 조건을 함께 둔다.\n"),
    ("- GS-P03a는 G-P12c 공개 뒤에 같은 `content.py`에서 G-P12c의 분류(`_DELETED_CODES`)를 재사용한다.",
     "- GS-P03a는 G-P12c 공개 뒤에 같은 `content.py`에서 G-P12c의 **상수** `_DELETED_CODES`만 재사용한다. G-P12c의 분류 함수(`_unreadable_reason`, 후보 `:58-`)는 쓰지 않는다. 그 함수는 DHU를 예외 형과 무관하게 보고(후보 `:62`) KeyError 문구도 다르다(S3-N5)."),
    # S3-N4: c section
    ("`cli.py` 사슬(G-P09b → G-P10 → G-P14b) 안의 자리는 root가 정한다. G-P09b 착수 전에 공개하거나 G-P09b에 병합한다(병합하면 G-P09b의 승인된 15파일 집합을 개정해야 한다).",
     "**별도 단위로 G-P09b 착수 전에 공개한다**(decisions-r3, 순서 b → c → G-P09b). G-P09b의 승인된 15파일 집합은 바꾸지 않는다."),
    # S2-N1: C-C2
    ("새 code 값은 0이다. 세 payload 분기 모두 행이 있다(삭제 계열 2행 포함, S2-6) |",
     "새 code 값은 0이다. 세 payload 분기 모두 **키 집합**에 대해 행이 있다(삭제 계열 2행 포함, S2-6). **관측 조건(S2-N1):** 두 함수 중 어느 것을 쓰는지는 첫 인자가 닫힌 code나 identifier 문구일 때만 관측된다. c 행은 `TypeError(canary)`만 주입하므로 키 집합과 `STORAGE_ERROR`만 본다. 함수 바꿔치기는 이 입력 아래 등가이므로 정적 검토로 확인한다 |"),
    # S3-N4: section 7
    ("| GS-P03a → GS-P09 순서를 권한다.", "| GS-P03a → GS-P09 순서는 확정이다(decisions-r2 order)."),
    ("GS-P03a가 먼저 공개되면 import 재사용이고, 아니면 primitive 소유를 다시 정한다 |",
     "GS-P03a가 먼저 공개되면 import 재사용이고, 아니면 primitive 소유를 다시 정한다. `export_target`은 PySide6를 import하지 않으므로 CLI에서 import해도 desktop 의존이 생기지 않는다(S3-N2) |"),
    ("| **G-P09a/G-P09b** | GS-P03c hunk는 G-P09b 착수 전 공개 또는 G-P09b 병합이다(root 결정).",
     "| **G-P09a/G-P09b** | GS-P03c는 별도 단위로 G-P09b 착수 전에 공개한다(decisions-r3)."),
    ("GS-P03b의 CE-EXPORT seam·RE 행·RE-02(`export_selected`)가 G-P09b의 회귀가 된다.",
     "GS-P03b의 CE-EXPORT seam·RE 행·RE-02(`export_selected`)가 G-P09b의 회귀가 된다. c도 G-P09b보다 먼저 공개되므로 **GS-P03c 10행**(특히 CE-EXPORT-TYPE의 `_export` seam, `cli.py:216`)도 G-P09b의 회귀다(S3-N4)."),
    # S3-N4: DEF-P03-1
    ("- **DEF-P03-1(S3 결함, `ui/main.py` 소유 단위로 인계).**", "- **DEF-P03-1(S3 결함, 보류 기록, owner root).**"),
    ("  - 다음 `ui/main.py` 단위(GS-P01 사슬 뒤)에 원인 수정과 원 반례를 함께 배정할 것을 root에 요청한다.\n",
     "  - root 판정(decisions-r3): owner는 root이고, GS-P03b 뒤 자기 단위로 잡는다. 그 단위가 원인 수정과 원 반례를 함께 갖는다.\n"),
    ("- 이 r2도 정적 읽기만 했다.", "- 이 r4도 정적 읽기만 했다."),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest() == R3_SHA, "run once, on the r3 copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:90], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
