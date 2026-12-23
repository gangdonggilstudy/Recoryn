"""Apply FACTCHECK_R4 F1~F7 as exact single replacements (logged)."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
F = HERE / "fragments"
R16_NOTE = ("작성 기준 시각(2026-12-23 01:03 KST)의 작성자 중간 보고 `fix-r16/report.md`(raw `6e7e133b…`, 갱신 중일 수 있음)는 BLOCKED다. "
            "제품·시험 수정은 끝났고, 변이 묶음 23개는 HEAVY라 root 승인 대기, 신규89 3회차는 LF·CRLF 모두 88/89(I10 시간 의존 단언, 원인 미확정), "
            "전체 suite·coverage는 root QA 대기다.")
edits = {
    "boundary-u2.md": [
        ("마지막 작성자 제출은 FIX-R15(`fix-r15/candidate/` runtime7+시험12)이고, 비작성자 재확인 r7이",
         "재확인을 받은 마지막 작성자 제출은 FIX-R15(`fix-r15/candidate/` runtime7+시험12)이고, 비작성자 재확인 r7이", "F7"),
        ("FIX-R16 결과는 [R16 결과 대기], r8 판정은 [r8 판정 대기]다.",
         "FIX-R16 최종 결과는 [R16 결과 대기], r8 판정은 [r8 판정 대기]다. " + R16_NOTE, "F7"),
        ("final 조립에 대한 문서 1단계(`04362291…`)와 2단계(`e6daf44a…`, fleet 2026-12-03T05:38Z) ACCEPTABLE OPEN0은 그 판에 한정하며",
         "final 단계의 문서 1단계(`04362291…`, 조립 전 후보3·행 조각·메시지)와 2단계(`e6daf44a…`, 최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z) ACCEPTABLE OPEN0은 그 판에 한정하며", "F3"),
        ("기존 시험의 손 기대(원 oracle) 가운데 FIX-R6~R15에서 root가 채택한 변경은 U2-AM2의 F 의존 손 값 재유도(free=5−qsize, I11 warm 조건), R8HAND01, R9HAND02와 R8/R9 새 coverage subtrace의 첫 오류 정정 사전 승인(변경 없는 BASE가 먼저 검사하는 경우, 입력 불변·BASE 행 인용, fleet 2026-12-03T13:47Z), R13HAND01이다. 그 이전의 계약 결정①·FIX3-OBS01 등은 §19 이력에 있다. 신규 시험의 관측 가정 정정(R7OBS01, R11P01 등)은 원 oracle 변경이 아니며, root 사전 위임 아래 작성자가 정정하고 원 FAIL을 보존했다.",
         "FIX-R6~R15에서 root가 채택한 손 기대 변경은 두 종류다. 기존 시험의 손 기대(원 oracle) 변경은 U2-AM2의 F 의존 손 값 재유도(free=5−qsize, I11 warm 조건)와 R13HAND01이다. 새 subtrace·행의 첫 기대 정정은 R8HAND01, R9HAND02, 그리고 R8/R9 새 coverage subtrace의 첫 오류 정정 사전 승인(변경 없는 BASE가 먼저 검사하는 경우, 입력 불변·BASE 행 인용, fleet 2026-12-03T13:47Z)이다. 그 이전의 계약 결정①·FIX3-OBS01 등은 §19 이력에 있다. 신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)은 원 oracle 변경이 아니며, 작성자가 정정하고 원 FAIL을 보존했다.", "F1·F2"),
        ("정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z) 다시 실행하지 않았다.",
         "정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다.", "F5"),
    ],
    "cases-r3-additions.md": [
        ("기존 시험의 손 기대(원 oracle) 변경은 root가 채택한 것뿐이다. 신규 시험의 관측 가정 정정(R7OBS01, R11P01 등)은 원 oracle 변경이 아니며 root 사전 위임 아래 작성자가 정정하고 원 FAIL을 보존했다.",
         "손 기대 변경은 root가 채택한 것뿐이다. 기존 시험의 원 oracle 변경은 U2-AM2의 F 의존 손 값과 R13HAND01이고, 새 subtrace·행의 첫 기대 정정은 R8HAND01·R9HAND02와 R8/R9 사전 승인이다. 신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)은 원 oracle 변경이 아니며, 작성자가 정정하고 원 FAIL을 보존했다.", "F1·F2"),
        ("공개 후보 `fb6c500`(parent `cf1e561`, 3파일: 시험·g16 사례 문서·검토 문서)은 문서 검토 p8 R1 S3 2 → R2 ACCEPTABLE 뒤 task 브랜치에 있으며 main 공개 대기다.",
         "첫 공개 후보 `0174143`에 대한 문서 검토 p8 R1(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일: 시험·g16 사례 문서·검토 문서)을 R2가 ACCEPTABLE로 판정했다. 그 후보는 task 브랜치에 있으며 main 공개 대기다.", "F4"),
        ("정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z) 다시 실행하지 않았다.",
         "정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다.", "F5"),
        ("마지막 작성자 제출 FIX-R15는 r7에서 CHANGES_REQUESTED였다.",
         "재확인을 받은 마지막 작성자 제출 FIX-R15는 r7에서 CHANGES_REQUESTED였다. " + R16_NOTE, "F7"),
    ],
    "review-preface.md": [
        ("- 문서 검토: final 조립에 대해 1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0(당시 후보3건·행·메시지)과 2단계 e6daf44a… ACCEPTABLE OPEN0(fleet 2026-12-03T05:38Z)이 있었다.",
         "- 문서 검토: final 단계에서 1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0(조립 전 후보3건·행 조각·메시지)과 2단계 `recheck-p2.md` e6daf44a… ACCEPTABLE OPEN0(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)이 있었다.", "F3"),
        ("  - 공개 후보: `fb6c500`(parent `cf1e561`, 3파일). 문서 검토 p8 R1 bb91a074…(S3 2) → R2 3ab5a31a… ACCEPTABLE 뒤 task 브랜치에 있으며 main 공개 대기다.",
         "  - 공개 후보: 첫 후보 `0174143`에 대한 문서 검토 p8 R1 bb91a074…(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2 3ab5a31a…가 ACCEPTABLE로 판정했다. task 브랜치에 있으며 main 공개 대기다.", "F4"),
        ("- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`: 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z), 재실행하지 않았다.",
         "- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`: 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록), 재실행하지 않았다.", "F5"),
        ("R16 [R16 결과 대기]. 원 FAIL/INVALID와 이전 봉인은",
         "R16 최종 [R16 결과 대기](" + R16_NOTE + "). 원 FAIL/INVALID와 이전 봉인은", "F7"),
    ],
    "rows-r4-new.txt": [
        ("| FIX_R16_ASSIGNED — R15는 r7 CHANGES_REQUESTED(S2 07·PERF-01, S3 08~10). R16(pA)은 R16-RECHECK-R7 75a575c6에 따라 정확23 안에서 07·08·09·10·PERF-01(P2·P1) 수정, 결과 [R16 결과 대기].",
         "| FIX_R16_AUTHOR_BLOCKED — R15는 r7 CHANGES_REQUESTED(S2 07·PERF-01, S3 08~10). R16(pA)은 R16-RECHECK-R7 75a575c6에 따라 정확23 안에서 07·08·09·10·PERF-01(P2·P1) 수정. 작성 기준 01:03 KST 중간 보고 fix-r16/report.md 6e7e133b BLOCKED(수정 완료, 변이 묶음23 HEAVY 승인 대기, 신규89 3회차 LF·CRLF 88/89 I10 시간 의존 단언 원인 미확정, 전체 suite·coverage 대기), 최종 [R16 결과 대기].", "F7"),
        ("R6~R15 BLOCKED/REVIEW_READY 이력·원 FAIL 보존, 자기 최종 승인0 |",
         "R6~R14 BLOCKED/REVIEW_READY·R15 PENDING 이력·원 FAIL 보존, 자기 최종 승인0 |", "F6"),
    ],
}
log = []
for name, pairs in edits.items():
    p = F / name
    t = p.read_text(encoding="utf-8")
    for old, new, why in pairs:
        assert t.count(old) == 1, (name, why, t.count(old), old[:60])
        t = t.replace(old, new, 1)
        log.append(dict(file=name, why=why, old=old, new=new))
    p.write_bytes(t.encode("utf-8"))
(HERE / "factcheck-fixes-r4.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print("applied", len(log))
