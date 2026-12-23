"""r4 edits to the §19 additions fragment: exact single replacements, logged per finding."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
p = HERE / "fragments" / "cases-r3-additions.md"
t = p.read_text(encoding="utf-8")
assert "[r7 판정 대기]" in t, "already applied?"
R = []


def rep(old, new, why):
    global t
    assert t.count(old) == 1, (why, t.count(old), old[:60])
    t = t.replace(old, new, 1)
    R.append(dict(why=why, old=old, new=new))


rep("손 기대 정정은 root가 채택한 것뿐이다. U2-AM2에 따른",
    "기존 시험의 손 기대(원 oracle) 변경은 root가 채택한 것뿐이다. 신규 시험의 관측 가정 정정(R7OBS01, R11P01 등)은 원 oracle 변경이 아니며 root 사전 위임 아래 작성자가 정정하고 원 FAIL을 보존했다. U2-AM2에 따른",
    "p8 관찰4(SA2-11)")
rep("| pB r5 `5fbec379…` U2P-R-05 S2 | GS02가 현재 후보에서 재현됐다. 영향13모듈 CRLF 4385 중 1 FAIL, 한정8행 7 PASS/1 FAIL. 첫 오류는 capture의 `ValidationError('Cannot verify writer deletion intent')`→SEALER_FAILED→INTERRUPTED/v2/g3·chunk0·stop 거부. root는 일시적 삭제 검증 불확실이 녹음을 멈추면 안 되고 실제 target intent는 거부해야 한다고 판정(15:29Z) |",
    "| pB r5 `5fbec379…` U2P-R-05 S2 | GS02가 현재 후보에서 재현됐다. r5는 두 관찰을 따로 기록했다. (a) 영향13모듈 CRLF 4385 중 1 FAIL: 원 stop 호출이 `RecordingError('STOP_REQUIRES_ACTIVE_SESSION')`로 실패했고, 실패한 합성 DB는 INTERRUPTED/v2/g3·catalog chunk0이었다. (b) 별도 한정8행 7 PASS/1 FAIL: 투명 관찰이 첫 `ValidationError('Cannot verify writer deletion intent')`와 뒤의 `RecordingError('SEALER_FAILED')`를 기록했다. r5는 관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다. 둘을 한 사슬로 묶은 것은 root 요약(fleet 15:29Z)이며, root는 일시적 삭제 검증 불확실이 녹음을 멈추면 안 되고 실제 target intent는 거부해야 한다고 판정했다 |",
    "D3R-08")
rep("FIX-R15(report 작성 시점 raw `63b7af5f…`)는",
    "FIX-R15(report 현재 raw `bc3228b2…`. 작성 시점 판 `63b7af5f…`는 D08 백업 commit `fa4c3e0`에 있다)는",
    "D3R-06")
rep("새 ID와 분모(신규89=기능86+감사3) 변화는0이고 엄격 제어·쓰기 기대를 약화하지 않았다.",
    "새 ID와 분모(신규89=기능86+감사3) 변화는0이다. r7은 R14·R15 시험 적응이 엄격 oracle을 약화하지 않았음을 확인했다. 다만 R15 부분 경로의 판별력에는 공백이 있다고 판정했다(U2P-R-10, 아래 r7 절).",
    "D3R-04")
rep("같은 원인으로 분류했다. 비작성자 검토(pA TEST-G16S-AUDIT-01-REVIEW-R1, 2026-12-22 배정)는 별도다.",
    "같은 원인으로 분류했다.",
    "D3R-05")
rep("그래서 초기화 때 만든 30초 영수증 하나만 남고, S 구간이 30초를 넘기면 Job 전이가 HISTORY_UNAVAILABLE로 거부된다.",
    "그래서 초기화 때 만든 30초 영수증 하나만 남는다. S 구간이 영수증 시작 후 30초를 넘는 실행에서는 Job 전이 일부(claim, block_pending, 명시 계속)가 HISTORY_UNAVAILABLE로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다(AUD-R1-01에 따른 원 기록 정정).",
    "D3R-05")
rep("6초 BASE 원 시험은 26 FAIL,",
    "6초 BASE 원 시험은 26 FAIL(실행 속도에 따라 달라지는 1회 수치, pA 독립 재현은 53),",
    "D3R-05")
rep("U2가 이 경로를 약 2.5배 느리게 만들어 드러났다.",
    "작성자는 U2가 이 경로를 약 2.5배 느리게 만들어 드러났다고 보았다(r7의 S 모듈 측정은 BASE 대비 약 3.2배).",
    "D3R-02 연계")
rep("의존 단위 TEST-G16S-AUDIT-01(report 작성 시점 raw `cfaf44a9…`)은",
    "의존 단위 TEST-G16S-AUDIT-01(report 현재 raw `24039009…`. 작성 시점 판 `cfaf44a9…`는 `fa4c3e0`에 있다)은",
    "D3R-06")
rep("그 단위의 정확1 QA(tree `2239303c…`)는 31239 passed·coverage7 PASS·wheel PASS였고 보고 첫 줄은 REVIEW_READY(작성자 게이트)다.",
    "그 단위의 정확1 QA(tree `2239303c…`)는 31239 passed·coverage7 PASS·wheel PASS였다. 비작성자 검토는 pA R1 CHANGES_REQUESTED(S3 3: AUD-R1-01 fail 제외, -02 조건·1회 수치, -03 8 s 표기) → R2 ACCEPTABLE(모두 CLOSED)이고, 보고 첫 줄은 'REVIEW_READY r2'다. 공개 후보 `fb6c500`(parent `cf1e561`, 3파일: 시험·g16 사례 문서·검토 문서)은 문서 검토 p8 R1 S3 2 → R2 ACCEPTABLE 뒤 task 브랜치에 있으며 main 공개 대기다.",
    "D3R-05")
rep("U2P-PERF-01 관찰: S 구간 누적 시간은 U2 이전 exact8 QA 11회에서 7.0~11.9초,",
    "U2P-PERF-01: S 구간 누적 시간은 U2 이전 QA 11회(원 보고 표기 'exact8 QA 11회'. p8 검토에 따르면 그중 1회는 exact4)에서 7.0~11.9초,",
    "p8 관찰6(SA2-07)")
rep("최대 항목은 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인)로 30,424회·누적16.3초다. 정확성 결함으로 분류하지 않았다. 제품 수준에서 받아들일지는 비작성자 검토와 PM이 판단할 항목이며, r7의 의견은 [r7 판정 대기]다.",
    "원 보고는 최대 항목을 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인) 30,424회·누적16.3초로 적었다. p8 재집계로는 `read` 30,424회·cum 16.00초, `check` 30,415회·cum 16.32초로 두 함수의 수치가 섞여 있었다(원 기록 정정은 root 몫). 작성자 root는 정확성 문제가 아닌 관찰로 분류했다. r7은 이를 S2 OPEN 성능 회귀로 판정했고, root는 S2로 수락해 U2 공개 전에 P2(감사 `fetchall` 1회)와 P1(`sessions_page` 페이지당 한 문장)을 고치기로 했다(아래 r7 절). 구현은 [R16 결과 대기], 재확인은 [r8 판정 대기]다.",
    "D3R-02·D3R-10")
rep("### 재확인 r5·r6의 변이와 r7", "### 재확인 r5~r7의 변이", "D3R-04")
rep("| r7 / FIX-R15 | [r7 판정 대기] |",
    "| r7 M01 query-only 성공 시 fence 삭제(비page) | 작성자 L14·L21·P10·P13/P14·D08과 r7 probe(D·C·S·Q1) 단언 실패, KILLED |\n"
    "| r7 M02 query-only가 stamp 변화를 무시 | 작성자 L21·P10, r7 Q1·Q2 실패, KILLED |\n"
    "| r7 M03 엄격 discard가 현재 stamp 사용 | 작성자 P10 DID NOT RAISE, r7 S 실패, KILLED |\n"
    "| r7 M04 비page 삭제 거부 제거 | 작성자 L21 DID NOT RAISE, r7 D[db_row_only], KILLED |\n"
    "| r7 M05 capture scope에서도 경합 재시도 | 선택 범위에서 SURVIVED(U2P-R-10) |\n"
    "| r8 / FIX-R16 | [r8 판정 대기] |",
    "D3R-04")
rep("r5는 control6 PASS·target6 call FAIL로 6 KILLED, r6은 control5 PASS로 4 KILLED/1 MASKED였다. 서로 다른 source의 결과이며 앞선 r1~r4 수와 합산하지 않는다. r6 M04를 독립 보호에 가린 것으로 보존했다. r5·r6의 변이 성공은 같은 재확인의 GS02 실패를 덮지 않는다.",
    "r5는 control6 PASS·target6 call FAIL로 6 KILLED, r6은 control5 PASS로 4 KILLED/1 MASKED, r7은 control L01 모두 PASS로 4 KILLED/1 SURVIVED였다(r7은 정상본에서 실패하는 D[corrupt_row]·D[user_version2]를 kill 집계에서 뺐다). 서로 다른 source의 결과이며 앞선 r1~r4 수와 합산하지 않는다. r6 M04를 독립 보호에 가린 것으로 보존했다. 변이 성공은 같은 재확인의 GS02 실패나 새 발견을 덮지 않는다.",
    "D3R-04")
NEW_SECTION = (HERE / "fragments" / "cases-r7-section.md").read_text(encoding="utf-8")
rep("### 현재 상태와 남은 게이트\n\n", NEW_SECTION + "### 현재 상태와 남은 게이트\n\n", "r7·R16 반영(배정)")
rep("FIX-R15 작성자 보고는 PENDING이다. U2P-R-01~04는 독립 검토 이력상 CLOSED이고, U2P-R-05는 r6에서 writer 중단 원인 정정이 확인돼 r6의 OPEN 집계에 들지 않았다. U2P-R-06과 R12~R15 변경, U2P-PERF-01의 독립 판정은 [r7 판정 대기]다. 정확25 QA 결과는 [정확25 QA 결과 대기]다. 문서 r3 검토·정확 tree QA-R2·공개·CI는 별도이며,",
    "마지막 작성자 제출 FIX-R15는 r7에서 CHANGES_REQUESTED였다. U2P-R-01~04는 독립 검토 이력상 CLOSED, U2P-R-05는 r6에서 writer 중단 원인 정정이 확인돼 OPEN 집계에서 빠졌고, U2P-R-06은 r7에서 CLOSED다. U2P-R-07·U2P-PERF-01(S2)과 U2P-R-08~10(S3)은 FIX-R16 [R16 결과 대기]과 r8 [r8 판정 대기]에 달려 있다. 정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z) 다시 실행하지 않았다. FIX-R16 후보의 정확 tree QA·공개 SHA·CI는 [R16 결과 대기]다. 문서 r4 검토는 별도이며,",
    "D3R-03·관찰1")
assert "[r7 판정 대기]" not in t and "[정확25 QA 결과 대기]" not in t
p.write_bytes(t.encode("utf-8"))
(HERE / "edits-cases-additions-r4.json").write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print("applied", len(R))
