"""GS-P03 cases r4: apply the r3 root recheck (S2-N1, S3-N1..N5) to a copy of r3 cases.md."""

from __future__ import annotations

import hashlib
from pathlib import Path

R4 = Path(__file__).resolve().parent.parent
DOC = R4 / "cases.md"
R3_SHA = "bf75a29cc188825fc21b053d3d0464f570df6a8c0c9101b4dfff38da6269a1cc"

EDITS: list[tuple[str, str]] = [
    ("상태: **초안 r3(DRAFT)**.", "상태: **초안 r4(DRAFT)**."),
    ("- r2 대비 바뀐 곳은 [response.md](response.md)에 있다.\n",
     "- r3 대비 바뀐 곳은 [response.md](response.md)에 있다(r2 대비는 `../r3/response.md`).\n"
     "- root 판정 decisions-r4: a 59 / b 52 / c 10 = 121을 받았다.\n"),
    ("| GS-P03a | TF 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3 | unit 31(TP·TL·TA) / UI 26(TF·TR·TU·TD·TW) | **57** |",
     "| GS-P03a | TF 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3, TV 2 | unit 31(TP·TL·TA) / UI 28(TF·TR·TU·TD·TW·TV) | **59** |"),
    ("| 합계 | | | **119** |", "| 합계 | | | **121** |"),
    ("| c +2 | LISTD-TYPE, RETRY-TYPE | S2-6, root 판정 c 10 |\n",
     "| c +2 | LISTD-TYPE, RETRY-TYPE | S2-6, root 판정 c 10 |\n"
     "| a +2(r4) | TV-01·02. TP-14·16의 표시 문구를 보는 UI 행 | r3 재검토 S3-N3, decisions-r4 |\n"),
    ("여기에 S2-3의 UI 행 3, S3-5의 행 1, S2-1 규칙 2의 행 1을 더하면 119다.",
     "여기에 S2-3의 UI 행 3, S3-5의 행 1, S2-1 규칙 2의 행 1을 더하면 119다(decisions-r3 수용). r4는 S3-N3의 UI 행 2를 더해 121이다(decisions-r4 수용)."),
    ("**표시(content `status`)는 UI에서 TP-14·16만 관측한다**(S2-3) | **20 / 0** |",
     "**표시(content `status`)는 TV 가족이 TP-14·16에 대해 관측한다**(S3-N3) | **20 / 0** |"),
    ("| UI(**실제 `DesktopAI.operation`**, fake 아님. MainWindow의 ai_bridge 패널) | **3 / 0** |\n| 합계 | | | **57 / 0** |",
     "| UI(**실제 `DesktopAI.operation`**, fake 아님. MainWindow의 ai_bridge 패널) | **3 / 0** |\n"
     "| TV 거부 표시 | TP-14(라이브러리 안), TP-16(기존 파일)의 UI 대응 | UI(실제 `ContentPanel.export`, `getSaveFileName` monkeypatch) | **2 / 0** |\n"
     "| 합계 | | | **59 / 0** |"),
    ("| GSP03A-TW-03 | 실제 operation + 게시 경쟁(TA-05와 같은 barrier) |\n",
     "| GSP03A-TW-03 | 실제 operation + 게시 경쟁(TA-05와 같은 barrier) |\n"
     "| GSP03A-TV-01 | UI에서 라이브러리 안 대상(TP-14와 같은 입력) |\n"
     "| GSP03A-TV-02 | UI에서 기존 일반 파일 대상(TP-16과 같은 입력) |\n"),
    ("- **표시 문구는 UI에서 TP-14·16만 본다**(S2-3). 나머지는 unit에서 `ExportTargetError.code`를 본다.\n",
     "- **표시 문구는 TV-01·02가 본다**(S3-N3). TP 행은 unit에서 `ExportTargetError.code`를 본다.\n"),
    ("**TA**(unit: 결과 code와 파일 시스템만 본다. 표시는 TW가 본다).\n"
     "- 최종 이름은 0이다. 이 export가 만든 임시 파일은 정리된다.\n"
     "- 결과 code:\n"
     "  - TA-05: `EXPORT_TARGET_EXISTS`\n"
     "  - TA-01~04·06~09: `EXPORT_FAILED`\n",
     "**TA**(unit: worker가 돌려준 **닫힌 실패 종류**와 파일 시스템만 본다, S3-N2. code·표시는 content.py 매핑이고 TW·TV가 본다).\n"
     "- 최종 이름은 0이다. 이 export가 만든 임시 파일은 정리된다.\n"
     "- 실패 종류(계약 §4.3):\n"
     "  - TA-01: `READ_REFUSED`(주입한 무결성 예외 객체를 그대로 담음)\n"
     "  - TA-05: `PUBLISH_EXISTS`\n"
     "  - TA-09: `PLATFORM_UNSUPPORTED`\n"
     "  - TA-02~04·06~08: `IO_FAILED`\n"
     "- worker는 unit에서 PySide6 없이 import된다(read·recheck callable은 시험이 넘긴다).\n"),
    ("- TR-03:\n  - 임시 쓰기 뒤·⑦ 재확인 전 barrier에서 삭제 의도를 만든다.\n",
     "- **TR-03·04 fixture(S3-N1).** 삭제 의도는 **대기 상태로 유지한다.** 예를 들어 같은 세션의 ChunkWriter를 열어 둔 채 `delete_session`을 부르면 `deleted`가 False로 남는다(선례 `tests/unit/test_content.py:170-175`). 소유자 없는 세션에서 부르면 즉시 완료되어 `KeyError` → `EXPORT_FAILED`가 되고 행 기대가 깨진다.\n"
     "- TR-03:\n  - 임시 쓰기 뒤·⑦ 재확인 전 barrier에서 삭제 의도를 만든다(대기 유지).\n"),
    ("- TR-04: dialog 중 삭제 의도를 만든다.", "- TR-04: dialog 중 삭제 의도를 만든다(대기 유지)."),
    ("`EXPORT_HISTORY_UNAVAILABLE` 문구(G-P12c와 같은 문구)다.",
     "`EXPORT_HISTORY_UNAVAILABLE` 문구(G-P12c와 같은 체계·같은 사실을 export에 맞춘 손 문구, S3-N5)다."),
    ("  - ③에서 `KeyError`가 나고 `EXPORT_FAILED` 문구다. **삭제 문구가 아니다**(분류 규칙 3).\n",
     "  - ③에서 `KeyError`가 나고 `EXPORT_FAILED` 문구다. **삭제 문구가 아니고, 원본 보존을 단정하는 말도 없다**(분류 규칙 3, S3-N1).\n"),
    ("| MA-28 | worker 순서에서 임시 생성을 store 읽기 앞으로 | TR-04, TR-05(임시 생성 0) |\n",
     "| MA-28 | worker 순서에서 임시 생성을 store 읽기 앞으로 | TR-04, TR-05(임시 생성 0) |\n"
     "| MA-29 | `EXPORT_FAILED` 문구가 원본 보존을 단정 | TW-01(S3-N1) |\n"
     "| MA-30 | 거부 code → 문구 표에서 INSIDE_LIBRARY·EXISTS 문구 뒤바뀜 | TV-01, TV-02(S3-N3) |\n"),
    ("| MB-11 | catch-all이 삭제 계열 분기를 빠뜨림(삭제 계열에 `code` 없음 또는 `_error_code` 사용) | CE-LISTD·RETRY-TYPE 2행(S2-6) |\n",
     "| MB-11 | **삭제 계열 catch-all에서 `code` 키 누락**(S2-N1로 좁힘) | CE-LISTD·RETRY-TYPE 2행(S2-6) |\n"
     "\n**등가(정적 검토, S2-N1).** 삭제 계열에 `_error_code`를 쓰거나 finalize 계열에 `_deletion_error_code`를 쓰는 함수 바꿔치기는 c의 `TypeError(canary)` 입력 아래에서 두 함수 모두 `STORAGE_ERROR`라 등가다(`cli.py:108-117`, `:130-137`). 비작성자 검토에서 코드로 확인한다(계약 C-C2 관측 조건).\n"),
    ("  - UI 26행(TF 15, TR 5, TU 2, TD 1, TW 3)은", "  - UI 28행(TF 15, TR 5, TU 2, TD 1, TW 3, TV 2)은"),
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
