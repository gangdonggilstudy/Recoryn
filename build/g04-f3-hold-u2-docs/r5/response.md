# U2 문서 r5 대응표

- **입력.** root 배정 r69, p8의 r4·r4b 재확인 `build/g04-f3-hold-u2-docs-review/r4-d06-review-p8.md`(ee5f1d71…, CHANGES_REQUESTED S3 8), U2 FIX-R16~R22·pB recheck r8~r12·root 결정 R16·R17·R20·R21·R22, root 기록 `build/orchestrator-current.json`(updated_at 2026-12-23T08:18:08Z)
- **작성.** rcy-claude-p9. 닫힘 여부는 비작성자 검토가 판정한다.
- **생성 방식.** r4 후보 3개와 r4b 배정표 후보(hash 고정)를 입력으로 `work/make_r5.py`가 정확히 한 번 바꾸는 치환·줄 교체·삽입을 한다. 행 자료는 `work/rows-r5-replace.txt`·`rows-r5-new.txt`·`status-r5.txt`다.

## 1. p8 r4 재확인 발견(D4R-01~08)

| ID | 등급·시점 | r5 반영 |
| --- | --- | --- |
| D4R-01 | S3·N | FIX-R16을 "01:03 KST 중간 보고 BLOCKED"로 적은 다섯 곳을 모두 다시 썼다. FIX-R16은 REVIEW_READY `a886ca0a…`이고, 그 뒤 R17~R22까지 적었다. 대상은 배정표 IMPLEMENTATION 행(토큰은 §3), 경계 3행 머리말, 사례 §19 머리 문단, 사례 '현재 상태' 문단, 검토 머리말 26행이다. D08 백업은 `85a16d4`(R15)와 `1622f9c`(R16 WIP)를 함께 적었다(PUBLISH 행) |
| D4R-02 | S3·N | "main fb6c500 위"라는 기준 문장을 바꿨다. 이제 작성자 gate tree는 FIX-R17부터 `ddbb909` 위이고, 공개는 root가 그때의 main HEAD 위에 25파일을 다시 얹는다고 적었다(root 확인 2026-12-23T08:18:08Z, 겹침0). 이 판의 사실 기준은 main `8e4e533`이다. AUDIT 행의 "로컬 origin/main=fb6c500 확인"은 "공개 당시 main=fb6c500"으로 바꿨다 |
| D4R-03 | S3·N | PRIV-QTIMER-S3-PUBLISH 행을 `PUSHED_CI_SUCCESS`로 바꿨다(push fb6c500..4d7b297, 2026-12-22T18:55:17Z, CI 51125763911 success3). 관측 행 PRIV-QTIMER-S3은 `FIXED_PUSHED_MAIN`으로 바꾸고, CLOSED 표기는 root가 정한다고 적었다 |
| D4R-04 | S3·N | a~d 모두 원 기록을 다시 읽어 반영했다. a RECEIPT-02: main ddbb909로 공개, 공개 문서 p9 R1→R2, 정확3(검토 문서 포함). b OBS1-FIX: 검토는 pA R1→root R2이고, 공개 문서는 pB R1→pA R2다. main 2b8275a. c G1U: 구현·검토 완료, main 9b7ad0a, 제품 검토는 p9(판정의 pA 예정에서 바뀜). d GS-P01: pA 계약 검토 `5e045f20…`, 판정 R2·R3, 계약 r4 `aaf647ce…`, a·b 공개, c는 검토 중 |
| D4R-05 | S3·T | root 지시(배정 r69·r71)에 따라 자리표시를 두 형태로 줄였다. `[공개 대기]`는 공개 SHA와 같은 SHA CI 자리이고, `[FIX-R23 결과 대기]`는 U2 HOLD 뒤 FIX-R23과 그 재확인·gate 자리다. 공개 대기 단위의 상태 칸은 "공개 대기"로 시작한다. 그 밖의 형태는 0이다(생성기가 옛 형태 11종 0을 assert. 처음 넣었던 `[R22 gate CI 결과 대기]`는 R22 gate 결과로 채움) |
| D4R-06 | S3·T | a RECEIPT-02: "BASE에 40 ms/행 지연을 모사하고 maxfail 5로 돌린 원본 BASE와 maxfail 5로 돌린 U2가 각 5 FAIL(둘 다 maxfail 상한에서 멈춘 수)"로 고쳤다. b OBS1: "주입 2행 × 3사본 + 실제 `.tmp-` 잔여 2행 × 2사본(fb6c500·QTIMER) = 10/10"으로 고쳤다. 원 보고 첫 줄 정정은 이 단위 밖이다(p8 원 보고) |
| D4R-07 | S3·T | 근거 문서를 새로 만들었고, r4의 `sources.md`·`response.md`는 고치지 않았다. r5의 근거는 이 표, `report.md`, 생성기 증명(`work/docs-proof-r5.json`), 사실 대조와 반영 기록(`work/factcheck-r5.md`)이다. S35 D06 hash는 r5 본문에서 인용하지 않는다 |
| D4R-08 | S3·T | 경계 98행을 고쳤다. 이제 "원본 손실은 없고 fail-closed 거부·복구 지연으로 나타나며, 전제 조건이 좁아 자연 발생 재현은 관측하지 못했다"이다(`recheck-r7.md`:58의 두 문장) |

- **관찰 1(토큰 갱신 단계).** 생성기가 U2 행의 상태 토큰을 함께 바꾼다(최종 토큰은 §3). PERF-01은 `CLOSED_R8_FOLLOWUP_U2P_R_12`다.
- **관찰 2(괄호 붙음).** 검토 26행의 `[R16 결과 대기](…)` 형태는 문장 재작성으로 사라졌다.
- **관찰 4(T component 이름).** G1U 행은 AM0 봉인 사실만 적고 component 이름은 적지 않았다. 이름은 공개된 사례 문서를 따른다.

## 2. 배정 r69 항목

| 항목 | 반영 |
| --- | --- |
| (a) R16~R22 | 경계 문서에 새 절 'FIX-R16~R22: U2P-R-12 성능·3.11 CI·T1'을 넣었다. 내용은 (A) identity 비용 축소, (P) 사전 검증 재사용과 조건, depth-4 4-node 분할, 3.11 CI 분석과 T1, R22의 R-19·20·21, gate CI 표, U2P-R-12 경과다. 사례 §19에는 'FIX-R16~R22와 재확인 r8~r12' 소절(작성자 제출·재확인 표, 변이 행)을 넣고, 머리 문단과 현재 상태를 다시 썼다. 범위는 정확23에서 정확25로 바꿨다(시험14: 24번째 depth-4 분할 파일, 25번째 T1 파일) |
| (b) p8 S3 8·자리표시 | §1. 옛 자리표시 `[R16 결과 대기]`·`[r8 판정 대기]`는 모두 사실로 채웠다. R22 gate 결과는 사실로 채웠고, FIX-R23 자리만 `[FIX-R23 결과 대기]`로 남는다(§3) |
| (c) 배정표 | U2 행 6개를 정정했다(IMPLEMENTATION·PRODUCT-REVIEW·PERF-01·PUBLISH·PROGRESS 상태·G04-F3-HOLD 상태 덧붙임). r4b 행 6개와 TEST-CODEC 행은 공개 사실로 바꿨다. 새 행 17개는 GS-P01a, GS-P01-X1-TICK-FIX, GS-P01b, G-P12c·GS-P03b·G11b-LIVE-TICK-DEFENSE·G-P13b-d·G-P13b-c-i(공개 대기), GS-P03a·GS-P03c, DEF-GS01-15a·DEF-GS01-R9S·DEF-G16-GUIDE·DEF-G13B-LIVESEL·DEF-P03-1, G17-C-STAGE14, CI-TIMING-01이다. G-표에서는 G12c(공개 대기), G13b(TEMP 고아 정리를 빼고 진행 요약), G14(TEMP 고아 정리 넘겨받음)의 상태 칸을 바꿨다. TEST-G16S-AUDIT-01·PRIV-QTIMER-S3은 기존 행을 고쳤다 |
| (d) 검토 문서 수록 계획 | 머리말에 'recheck-r4~r12 원문 수록 계획' 표를 넣었다(raw SHA256, bytes, 첫 줄, 이 후보의 결속 여부). r4~r7은 이 후보에 이미 byte 그대로 결속돼 있고, r8~r12는 root가 공개 때 같은 형식으로 덧붙인다. 형식, 확인 방법, 다시 pin할 조건도 적었다 |

## 3. 배정 r71(U2 HOLD) 반영

- **반영 범위.** root 지시대로 U2 HOLD 사유와 이후 FIX-R23 자리만 남겼다. 사실은 root 기록(2026-12-23T09:06:27Z) `units["G04-F3-HOLD-U2"]`의 `state`·`hold_reason`·`next`를 직접 읽었다.
  - R22 gate `9135500`의 core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2 `_without_root` 경로에서 `_PermitExpired`를 냈고, DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 녹음 저장이 멈췄다.
  - R21 gate `18f9ca0`의 core3.11이 G17-C-076 actor ready timeout 30초와 C-077·078 FileExistsError 연쇄로 실패했다.
  - state는 HOLD이고, next는 독립 진단 → pA FIX-R23 초안 → root 결정이다.
- **반영 위치.**
  - 경계 머리말·새 절(R22 gate 문단, gate 표의 R21·R22 행)
  - 사례 §19 머리 문단·재확인 소절 끝·현재 상태
  - 검토 머리말 32·48행
  - 배정표 IMPLEMENTATION·PRODUCT-REVIEW·PUBLISH 행과 PROGRESS·G04-F3-HOLD 상태 칸
- **토큰.** IMPLEMENTATION `HOLD_R22_GATE_FIX_R23_PENDING`, PRODUCT-REVIEW `ACCEPTABLE_CONDITIONAL_R12_UNIT_HOLD`, PUBLISH `HOLD_R22_GATE_DOC_R5_DRAFT`, PROGRESS `U1_PARTIAL_INTAKEN_U2_HOLD_FIX_R23_PENDING`다.
- **R22 gate의 core3.11·optional 결과.** root 기록에 없어 "결과 미기록"으로 적었다.

## 4. 사실 대조 반영

읽기 전용 하위 에이전트의 대조 결과는 MISMATCH 6 / OVERSTATED 3이었고, 모두 반영했다. 표는 `work/factcheck-r5.md`에 있다. 반영 뒤 최종 후보는 다시 대조받지 않았다.

## 5. root가 정할 것

1. **검토 문서 수록 범위.** 배정은 "recheck r4~r12의 원문 수록 계획(root가 수록)"이다. r5 후보에는 r4 판의 결속을 그대로 두어 R1~R7(r4~r7 포함)이 이미 들어 있다. root가 r4~r12 전체를 직접 다시 조립하려면 이 후보의 R5~R7 결속을 빼면 된다. 생성기에서는 r4 입력 대신 final 판 검토 문서를 쓰면 된다.
2. **G04-F3-HOLD 행의 세션 칸.** "설계는 Codex 별도 배정"은 BASE 문장이고 D06과 맞지 않는다. r4부터 범위 밖으로 남겼다. 이번에도 상태 칸만 바꿨다.
3. **원 기록끼리의 차이.** 문서에는 원 기록을 따랐다. 차이는 `report.md` §4에 적었다. 예: R19 3.11 실패 원인의 표현, R21 gate 결과 미기록, 공개 7건의 CI run ID 미기록.
4. **공개 대기 단위의 공개 순서.** root 기록 `publish_order`는 G-P12c → GS-P03b → G11b → G-P13b-d → c-i → c-e/c-f → GS-P01c → G-P13b-a → U2다. U2 문서 commit이 마지막이면, 공개 때 이 행들의 "공개 대기"를 실제 공개 사실로 바꿔야 한다.
