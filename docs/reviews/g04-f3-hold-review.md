# G04-F3-HOLD U2 제품 검토 기록

이 단위는 R24까지 runtime7·시험14·문서4=정확25파일이다(`fix-r24/spec-exact25-r24.json` 3aca92e7…, 경로는 R22·R23 spec과 같다). FIX-R25 뒤에는 `tests/integration/test_seal_mutex.py`·`tests/integration/test_deletion_history_races.py`가 더해져 정확27파일이 된다(결정 R29·R30). 결정 R31로 S3-3 문서 2개(`docs/testing/g15-seal-mutex-cases.md`, `docs/testing/gs11-deletion-history-scale-cases.md`)가 U2와 함께 공개되어 공개 경로가 29가 됐다. FIX-R26(결정 R35)은 OBS-AIB-01이 만든 `tests/ui/test_obs_aib_01_ui.py`를 U2 구조에 맞게 고쳐 정확 경로에 더했다(정확 28, 공개 30). FIX-R27(결정 R43)은 UI-S3-AB가 만든 `tests/ui/test_ui_s3a_ui.py`를 같은 방식으로 더해 정확 29가 되고, 공개 경로는 31이다. root 정확 tree gate는 R17~R22 `ddbb909`, R23 `49f257c`, R24 `ad4a7b1` 위에 만들었고(작성자 실행 기준은 FIX-R23·R24도 `ddbb909` + overlay), 공개 때 root가 그때의 main HEAD 위에 공개 경로 31(FIX-R27 뒤 정확 29 + S3-3 문서 2)을 얹는다(25파일 겹침 확인은 당시의 것: `ddbb909` 이후 main·공개 대기 사슬과 겹침0, 2026-12-23T08:18:08Z). 이 판(r6k)의 사실 기준은 지금 main `b4a340d`와 결정 R29~R45이며, U2 공개 시점의 main 위를 전제로 쓴다. FIX-R15까지의 U2 실행 증거는 `cf1e561` 기준 그대로다. 구현은 단계①~④·FIX-R1~R13·FIX-R16~R27이 pA, FIX-R14·R15가 root(D05 직접 작성)다. 비작성자 제품 검토는 pB(r1~r12)와 root 하위 에이전트(FIX-R23 검토 R1, FIX-R24·FIX-R25·FIX-R26·FIX-R27 재확인 R1), 문서 초안 p9/검토 p8, 최종 판정/공개는 root다. 원 r1, 재확인 r2~r12, FIX-R23 검토 R1, FIX-R24·FIX-R25·FIX-R26·FIX-R27 재확인 R1은 서로 다른 후보 hash의 기록이며 원 S1/S2 발견·실패를 후속 판정으로 덮지 않는다. G04-F3-HOLD는 종결 단위 G04-F3-HOLD-CLOSURE의 기준 대조로 CLOSED다(결정 R50).

검토 세션 기록: r1~r6은 D04 당시 w5:pB의 Codex 세션이 썼다. r7~r12는 D06(2026-12-22)에 따라 같은 pane의 다른 세션인 Claude 세션 w5:pB가 썼다. r7이 본 변경의 작성자(R12/R13 pA, R14/R15 root)와 r8~r12가 본 FIX-R16~R22의 작성자(pA)는 모두 검토 세션과 다른 세션이다. FIX-R23 검토 R1과 FIX-R24·FIX-R25·FIX-R26·FIX-R27 재확인 R1은 root(rcy-claude04)의 하위 에이전트가 맡았고, 작성자 pA와 다른 세션이다. 그러나 같은 모델(Claude) 사이의 검토는 D06 예외로 기록한다. 이 검토는 인간 전문가나 실장비 검증을 대체하지 않는다. 이 머리말의 초안 작성자도 같은 pane(w5:p9)의 다른 세션이다(final은 이전 Codex 세션, r3~r6은 D06 새 Claude 세션).

설계·선행 근거(모두 로컬 증거 경로는 inline code):

- 선택지 `build/g04-f3-hold-options/memo.md` 4cfe5f98…·root 결정 0f355ce2…: 관리 전용 connection/준비·게시 분리 방향 채택. 단순 상한 확대·내구성 완화가 아니다.
- 설계 `build/g04-f3-hold-design/design-r3.md` 7e29c700…·adopted cc33868e…: p9 작성, pB r1 7495ada8… HOLDD-01 → root 판정080c2086…/d3e2422f…의 전체 상한 표현 정정 → pB c4a16d01… RECHECKED. Δ 관리 기여와 전체 E_max 구분.
- U1 `build/g04-f3-hold-u1/report.md` 558ceddc… PARTIAL(pA), 비작성자 p8 `build/g04-f3-hold-u1-review/report.md` bd599b09… ACCEPTABLE, root 판정53a719f2…: F01/우선 grant/F02 두 순서/M9 수용·Δ1.5초, 전수 runtime/ACK/오류 입증은 후속.
- 범위 `build/g04-f3-hold-u2-scope/proposal-r2.md` 29eff15f…·adopted57c9d84e…: p9 작성, p8 r1 64f5e163… U2R-01 → fd49e2da… RECHECKED. U2-AM1은 기존 private 접점 관측 적응을 허용해 시험 파일 수를 늘린 root 결정이다.
- plan `build/g04-f3-hold-u2-plan-review/report.md`와 `recheck-r3.md` 0a0084ab…: pB 비작성자 검토, U2P-01 계획상 정정. plan r3 e00cb4f8…/r4 ed4a4f30…, U2PLAN04·U2OBS10의 BASE 손식 정정은 원 자료와 함께 보존했다.
- FIX-R5 작성자 `build/g04-f3-hold-u2-implementation/fix-r6/prior-submission/report.md` f706ed4e…·같은 폴더 `seal.json` 04a27072…·후보 `fix-r5/candidate/`15파일: LF/CRLF 신규89 PASS, CRLF 회귀2302 PASS/36 BASE 동일 FAIL, 민감4모듈CRLF1회288 PASS. 자기 최종 승인0이다. root가 r4 판정으로 제품 후보로 인수했다(`build/g04-f3-hold-u2-docs/final/root-final-intake.json`). FIX-R1~R4 제출과 각 실패·원문은 fix-r2~r5의 prior-submission 및 원 경로에 남아 있다.
- root의 두 시험 계약 결정은 `build/orchestrator-watchdog/fleet-events.log`의 `2026-12-03T02:32Z`와 `02:59Z` U2 VERDICT다. P10/P13/P14의 후속 조회는 재조정 후 진행/미확정 거부, P11 부정은 유지한다. 전역 진입은 target 단위 none/best_effort 명시 정책으로 하고 다른 target fence 때문에 전체 진입을 거부하지 않는다. 단순 관측 적응과 구별했다.
- 정확19 QA-R1 `build/g04-f3-hold-u2-qa/report-r1.md` 28788751…(p9 이전 Codex 세션): FAIL. 전체 31,328 = 24,834 PASS/6,150 FAIL/344 ERROR, coverage3종 FAIL, I10 FIFO gate FAIL. 이 실패가 FIX-R6 이후의 출발점이다.
- root 범위 개정·결정(`build/g04-f3-hold-u2-scope/`):
  - U2-AM2 `amendment-am2.json` bc49535c…(SEAL_CAPACITY 4→5)
  - U2-AM3 `amendment-am3.json` 61f38e0b…(외부 시험3 관측 적응, seal_phases 불변·정상 append 연결0 복원)
  - R7-DEAD-01 `decision-r7-dead-01.json` ecf079c4…(private dead code 삭제 채택, 적용은 FIX-R8)
  - U2-AM4 `amendment-am4.json` e6564d48…(외부 시험1 close ACK 관측 적응, R8HAND01, R8DIAG01)
  - R12-ACK01 `decision-r12-ack01.json` 460dd1b7…(비capture 조회의 query-only proof, capture 경로·GS02 계약 불변 조건)
  - R13HAND01 `decision-r13-hand01.json` 986ef0c0…(그 시험 계약 귀결, 엄격 경로 oracle 보존)
  - R16-RECHECK-R7 `decision-r16-recheck-r7.json` 75a575c6…(r7 발견 07~10·PERF-01 수락, FIX-R16 pA·r8 pB, 정확23 범위 유지)
  - R17-RECHECK-R8 `decision-r17-recheck-r8.json` 0cd21d61…(U2P-R-12 공개 차단 S2 수락: 읽기당 R 연결 비용을 줄이고 시험 timeout은 올리지 않음, R-11·13·14 S3, gate는 현재 main 위 정확 tree 원격 CI)
  - R20 `decision-r20.json` 22d25708…((A) 수락, (P) 채택, depth-4 분할 채택으로 24파일, lane 분리는 R20 CI가 그래도 3.11 한도를 넘을 때만)
  - R21 `decision-r21.json` 4030645f…(시험 oracle T1 채택으로 25파일, 제품 대안 불채택, T2는 U2 공개 뒤 G17-C-STAGE14)
  - R22 `decision-r22.json` 421990f4…(r11 S3 셋 수정 지시, U2P-R-12는 R20/R21 gate 3.11 결과까지 HOLD, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 가짐)
  - R23 `decision-r23.json` 774266e1…(U2P-R-23 S1 OPEN·공개 차단, F1·F2와 G17 하네스 B, F3~F5 범위 밖)
  - R24 `decision-r24.json` 803a0e56…(FIX-R23 구현 승인, 게시 상한 (a) REGISTRATION_PUBLICATION_STALLED·60.0초·0.5초 단위, 고리 32칸, DEF-U2-PRECOMMIT-BUDGET S2 후보 기록, 문서는 U2 문서 r6)
  - R25 `decision-r25.json` 94804c43…(FIX-R23 검토 R1 수락: U2P-R-23 CLOSED·R23 gate CI 대기, DEF-U2-PRECOMMIT-BUDGET를 U2P-R-24 S1로 재분류, FIX-R24는 (b) 기본, S3-a·S3-b)
  - R26 `decision-r26.json` fcc16948…((b)는 capture 등록에만, native 예산은 첫 BUSY부터, COMMIT 전 누적 상한 60.0초·REGISTRATION_ADMISSION_STALLED, D행 재기대와 U2-D06 capture 계약 변경 승인, 비작성자 재확인은 root 하위 에이전트)
  - R27 `decision-r27.json` 53d10107…(FIX-R24 재확인 R1 수락: U2P-R-24 CLOSED, 작성자 이탈 넷 수용, S3-1은 현행 유지·경계 문서에 정확히 기록, S3-2·S3-3은 DEF-U2-U24MC-SENSITIVITY·DEF-U2-PR12-ROWS, 남는 위험 셋 기록)
  - R28 `decision-r28.json` c9f67d84…(문서 r6 검토 ACCEPTABLE S3 3을 r6b로 반영, R23 gate CI run 51318040331의 core3.11 GS11-H-029 실패로 새 보류 항목 U2P-R-25(심각도 분석 중), U2 공개는 그 분류와 R24 gate CI까지 보류)
  - R29 `decision-r29.json` f49a3709…(R24 gate CI run 51366883333: core3.11·3.13 같은 15건 실패, optional success; U2P-R-26 S1 main CI-TIMING-01·02 배선 검사와 root 밖 SQL 설계의 충돌, `test_seal_mutex.py` 경로 추가; U2P-R-27 S2 U23-V4b oracle; FIX-R25는 pA·시험 쪽·BASE main `ad4a7b1` 위 R24 후보)
  - R30 `decision-r30.json` d18b4d97…(U2P-R-25 S1·공개 차단·분류 B: 공유 R pool과 D permit polling으로 owner thread 호출 수가 capture 타이밍에 의존, 제품 회귀 아님; FIX-R25에 넣고 `test_deletion_history_races.py` 경로 추가로 27, 정확 범주 유지와 경합 예산, M1~M3·P1·P2)
  - R31 `decision-r31.json` e1e6bf9d…(FIX-R25 재확인 R1 수락: U2P-R-25·26·27 CLOSED, R25 gate `813f35b` CI 대기; S3-1 GS11 분류 규칙·P3 선택; S3-2 'deletion-journal 디렉터리와 그 항목' 문구; S3-3 G15 배선 문구·GS11 §7.1·경계 문서를 U2 문서 r6d로 U2와 함께 공개)
  - R32 `decision-r32.json` 809222fb…(문서 r6d 비작성자 검토 ACCEPTABLE S3 5 수락, 사실 오류 0·main `4837b90`에 bytes rebase 불필요; D6D-01~05와 O1·O2·O4·O5를 r6e로, O3은 G15 §20.4에서 CI-TIMING-OBS-03을 가리킴, O7 시험 주석은 후속 단위; U2보다 먼저 공개된 단위의 배정표 행: OBS-AIB-01 `44fa342`, GS-P06b `4837b90`, UI-S3-AB·G-P16b-2는 U2보다 먼저 공개되면)
  - R33 `decision-r33.json` bab200ea…(문서 r6e root 재확인 RECHECK_PASS S3 2 수락: r6f는 네 구절만 고침, R6E-01 G15 §20.4의 run 51409050446 귀속, R6E-02 content.py +4, O-b, O-c)
  - R34 `decision-r34.json` 9265ac3a…(R25 gate CI run 51432264067: optional success, core3.13 5 failed / 32,338 passed, core3.11 6 failed / 32,337 passed; U2P-R-28 S1 OBS-AIB-01 UI 시험의 주입 경로 불일치, U2P-R-29 심각도 분석 대기)
  - R35 `decision-r35.json` 1d30660b…(분석 `65432060…` 수락: U2P-R-28 S2 시험 rig 불일치·제품 회귀 없음, `test_obs_aib_01_ui.py` 경로 집합 편입; U2P-R-29 S3 분류 A 수신증 30초 만료의 정당한 DEFERRED; DEF-FINALIZE-RECEIPT 후속 S3(main에도); FIX-R26 pA, 경로 28)
  - R36 `decision-r36.json` 8b621909…(FIX-R26 재확인 R1 ACCEPTABLE S3 0 수락: U2P-R-28·29 CLOSED, R26 gate `26dfadc` CI 대기; AUDITS 출력 유지; 문서 r6g; 공개 순서 R26 gate CI 성공 → 공개 commit(정확 28 + r6g 문서) → 그 commit CI → main)
  - R37 `decision-r37.json` 6c7b9c8b…(r6g 확인 CHANGES_REQUESTED S3 6 수락: r6h로 현재형 정리)
  - R38 `decision-r38.json` 4e2c161d…(r6h 재확인 CHANGES_REQUESTED S3 3 수락: r6i로 세 구절)
  - R39 `decision-r39.json` 5083298c…(r6i 기계 확인 수락: U2 공개 문서, 공개 commit은 정확 28 + G15·GS11 = 30경로, 원문 11개 덧붙임)
  - R40 `decision-r40.json` 04cda39b…(공개 조립: 후보 `0cf7607`, 30경로, 메시지와 수록 칸 편집)
  - R41 `decision-r41.json` 2cb7c023…(공개 문서 검토 ACCEPTABLE S3 2 수락: 메시지 수정 후보 `dcb6e5d`, 배정표 공개 행의 상태 표기는 종결 단위)
  - R42 `decision-r42.json` 46f7cbd9…(R26 gate CI run 51461380149 실패: U2P-R-30 S3A-G1-V-REAL, U2P-R-31 G17-C-076; 공개 보류)
  - R43 `decision-r43.json` 3066661c…(분석 `7e53561b…` 수락: U2P-R-30 S3 시험 rig → FIX-R27, `tests/ui/test_ui_s3a_ui.py` 경로 편입(29); U2P-R-31 S4 CI-TIMING-OBS-04; OBS-U2-M2-ABORT 후속)
  - R44 `decision-r44.json` 95926689…(FIX-R27 재확인 R1 ACCEPTABLE S3 2 수락: 단언 123 → 125, 제거 0, gate tree 37 passed; U2P-R-30은 FIX-R27로 CLOSED, R27 gate `810bec5` CI 대기; R1-S3-1은 기록만, R1-S3-2는 R27 gate의 3.11 다리가 확인)
  - R45 `decision-r45.json` 45deddad…(r6j 확인 CHANGES_REQUESTED S3 2 수락: r6k로 두 구절, 배정표 추가 행 셋 유지, U2P-R-31의 'S4'는 S0~S3 아래의 등급 없는 CI-TIMING 관찰이며 분석가 표기를 유지)
  - FIX-R18·R19의 근거는 별도 결정 파일이 아니라 root 배정(fleet r31·r42)이다
  - fleet의 각 U2 VERDICT: R6-AM3의 AM3-R01~R06(2026-12-03T09:51Z), R9HAND02(13:47Z), FIX-R10-REG01(16:40Z), r6의 try-only 경합 명확화(20:07Z)
- 작성자 제출 FIX-R6~R27(`build/g04-f3-hold-u2-implementation/`): R6 76c7bfca…, R6-CONT d384bcf5…, R6-AM3 1989d81d…, R7 8af243c4…, R8 8c68a040…, R9 b53792a0…, R9-CONT 071a881b… REVIEW_READY, R10 5f4f1093…, R11 10a74d7c… REVIEW_READY, R12 0c25954c…, R13 e2594b7b…, R14 f5351779…(root), R15 현재 bc3228b2…(root, PENDING. 작성 시점 판 63b7af5f…는 D08 백업 commit `fa4c3e0`에 있고, 차이는 AUD-R1-01 문구 정정), R16 a886ca0a… REVIEW_READY, R17 39a336b2… REVIEW_READY(r9가 인용한 판 da77bea3…는 BLOCKED), R18 caf4626f… REVIEW_READY, R19 4d4ab019… BLOCKED(결정 요청 3건), R20 678758e6… REVIEW_READY, R21 dfcf3c59… BLOCKED(분석 `fix-r21/analysis.md` d8bee15f…, root T1 채택), R22 6ee51542… REVIEW_READY, R23 f23cf4d0… REVIEW_READY, R24 735b480a… REVIEW_READY, R25 3071e66e… REVIEW_READY(시험 쪽만, 제품 변경 0), R26 2eed8eca… REVIEW_READY(시험 2개, 제품 bytes 불변), R27 717aad2f… REVIEW_READY(시험 1개, 제품 bytes 불변). 원 FAIL/INVALID와 이전 봉인은 각 fix의 prior-submission과 원 경로에 남아 있다.
- 의존 단위 TEST-G16S-AUDIT-01 `build/test-g16s-audit-01/report.md` 현재 24039009…(root 작성, 첫 줄 REVIEW_READY r2. 작성 시점 판 cfaf44a9…는 `fa4c3e0`에 있다):
  - 목적: R14/R15 전체의 UI G16-S 실패를 BASE 잠복 fixture 결함으로 분류하고 시험1파일과 사례 문서1파일을 고친다.
  - 정확1 QA: `qa-exact1-r1/qa.json` 8a56a460… 31239 passed.
  - 비작성자 검토: pA R1 `review-pa-r1/report.md` f681a052… CHANGES_REQUESTED(S3 3: AUD-R1-01 fail 제외, -02 조건·1회 수치, -03 8 s 표기) → R2 `review-pa-r2/report.md` 959f2a67… ACCEPTABLE(모두 CLOSED).
  - 공개 후보: 첫 후보 `0174143`에 대한 문서 검토 p8 R1 bb91a074…(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2 3ab5a31a…가 ACCEPTABLE로 판정했다. 그 commit이 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3).
- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`: 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록), 재실행하지 않았다. FIX-R16부터는 로컬 정확 tree QA 대신 root가 정확 tree gate를 원격 CI로 돌렸다: R16 `2e38575` run 51139185635(core3.11 FAIL depth-4 timeout, core3.13 success), R17 `fb55c83` run 51224546720(core3.11 FAIL depth-4 10분 한도·job 120분 취소, core3.13·optional success), R19 `f94c67f`(core3.11 FAIL G17-C-067~069), R20 `101b1ea`(success3), R21 `18f9ca0`(core3.11 FAIL G17-C-076 actor ready timeout·C-077·078 FileExistsError 연쇄, core3.13 success), R22 `9135500`(core3.11·optional success, core3.13 FAIL GS06-W-020: `register_chunk` commit의 `_PermitExpired`로 녹음 저장 중단, U2가 들여온 경로). 이에 따라 root는 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). 그 뒤 R23 `4998604`(parent main `49f257c`, run 51318040331: core3.11 1건 실패 GS11-H-029, core3.13·optional success → 결정 R28의 U2P-R-25, 결정 R30이 S1·분류 B로 정함), R24 `e7d0aa5`(parent main `ad4a7b1`, run 51366883333: core3.11·3.13 모두 같은 15건 실패, optional success → 결정 R29의 U2P-R-26·27)다. FIX-R25의 새 gate는 R25 `813f35b`(parent main `44fa342`, 27경로)였고, 그 CI는 실패했다(run 51432264067, 결정 R34). FIX-R26의 새 gate는 R26 `26dfadc`(parent main `a108589`, 28경로)였고, 그 CI는 실패했다(run 51461380149, 결정 R42). FIX-R27의 새 gate는 R27 gate `810bec5`(parent main `b4a340d`, 29경로)이고, 그 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). U2 공개 commit `d11b5ae`의 같은 SHA CI(run 51485765182)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R49).
- 문서 검토: final 단계에서 1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0(조립 전 후보3건·행 조각·메시지)과 2단계 `recheck-p2.md` e6daf44a… ACCEPTABLE OPEN0(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)이 있었다. r3 초안은 p8 `r3-d06-review-p8.md` b843c012… CHANGES_REQUESTED(S2 2/S3 11)였고, r4·r4b는 p8 재확인 `r4-d06-review-p8.md` ee5f1d71… CHANGES_REQUESTED(S3 8)였다. r5(`build/g04-f3-hold-u2-docs/r5/report.md` 9c3a2044…)가 그 발견을 처리했고, r5의 검토는 FIX-R23 결정 뒤로 미뤄졌다. r6은 그 위에 FIX-R23·R24 결과와 r5 뒤 공개된 단위의 배정표 행을 더했고, root 하위 에이전트 검토(`build/g04-f3-hold-u2-docs-review/r6-root/report.md` ee66f880…)에서 ACCEPTABLE S3 3이었다. r6b(`203d5b9b…`)가 그 셋을 고쳤고(결정 R28), r6c(`e31f5bf0…`)는 R24 gate CI와 결정 R29·R30을, r6d(`f58dd458…`)는 FIX-R25 결과·재확인, 결정 R31과 S3-3 문서 항목을 더했다. r6d는 root 하위 에이전트 검토(`build/g04-f3-hold-u2-docs-review/r6d-root/report.md` f078b500…)에서 ACCEPTABLE S3 5였고, r6e가 결정 R32대로 반영했다. r6f는 결정 R33의 네 구절을 고쳤고, r6g는 R25 gate CI와 결정 R34~R36, FIX-R26을 더했으며, r6h는 결정 R37대로 남은 현재형 문장을 고쳤고, r6i는 결정 R38대로 세 구절을 고쳤으며(결정 R39 수락), r6j는 R26 gate CI 실패와 결정 R40~R44, FIX-R27과 그 재확인을 더했고, 이 판(r6k)은 결정 R45대로 두 구절을 고친다. 앞선 판정들은 이 판의 검토를 대신하지 않는다.

## 제품 판정과 root 제품 후보 인수

| 원문 | 해당 시점 판정·요지 |
| --- | --- |
| r1 report `4a59a42e…` | CHANGES_REQUESTED, U2P-R-01 CRLF loader·02 native fetch primary S2 두 건. 원 K7/MASKED2/정책1·CRLF collection ERROR 보존 |
| recheck-r2 `ced07782…` | CHANGES_REQUESTED, 원01/02 CLOSED·새03 S2(ambient handled exception이 cleanup-only 오류를 삼킴). 별도 K3/정책1·원 bootstrap 반례FAIL |
| recheck-r3 `8122358f…` | CHANGES_REQUESTED, 원01~03 CLOSED·새04 S1(native transaction 잔존의 미저장 성공). 두 시험 계약 결정과 양립함을 확인했지만 전체수락은 불가. K3/MASKED2/INVALID1 보존 |
| recheck-r4 `e8a49128…` | RECHECKED_ACCEPTABLE OPEN0, 원04 CLOSED·새발견0. 원반례2·owner별6행·frame 소유/중첩·LF/CRLF89·KILLED4. 최초 frame 표본 harness INVALID1과 올바른 선행조건의 단독PASS를 구분 |
| recheck-r5 `5fbec379…` | CHANGES_REQUESTED, 원01~04 CLOSED 유지. FIX-R6~R9·AM2/AM3/AM4·R7-DEAD-01 독립 대조, 새05 S2(GS02 현재 후보 재현). r5는 4385 실행의 stop 거부(INTERRUPTED/v2/g3·chunk0)와 별도 8행의 writer 첫 오류→SEALER_FAILED를 따로 기록했다. 둘을 한 사슬로 묶은 것은 root 요약(fleet 15:29Z)이다. 6 KILLED |
| recheck-r6 `381ee677…` | CHANGES_REQUESTED, 05의 writer 중단 원인 정정 확인·REG01 상한/child/permit 확인, 새06 S2(GS02 tick `chunks('rec')`의 SESSION_OPERATION_IN_PROGRESS 1/24). 4 KILLED/1 MASKED |
| recheck-r7 `92c082d4…` | CHANGES_REQUESTED(S2 2/S3 3). 06 CLOSED(원 GS02 24행 PASS), 새07 S2(capture scope 안 최상위 조회의 재조정 상실, R11 대비 성공→거부), PERF-01 S2(사용자 관측 성능 회귀), 08 S3(두 번째 proof의 fence 소멸 창), 09 S3(fence 유무에 따른 오류 literal 차이), 10 S3(시험 충분성 공백). 4 KILLED/1 SURVIVED(M05) |
| recheck-r8 `2b84d217…` | CHANGES_REQUESTED(S2 1/S3 3). 07~10·PERF-01 CLOSED(capture probe 3/3, 독립 M05 KILLED, N=8,000 첫 목록 0.693초). 새 U2P-R-12 S2(읽기당 R 연결 비용, 공개 차단)·11·13·14 S3 |
| recheck-r9 `d7f03b69…` | CHANGES_REQUESTED(S2 1/S3 3). 11·13·14 CLOSED, 새 15(EXPLAIN과 pool 상태)·16(공허한 close 단언)·17(safety 문서) S3, 12 검증 대기 |
| recheck-r10 `7bed2446…` | HOLD(U2P-R-12 원격 CI 대기, S2 1/S3 1). 15~17 CLOSED, MP8 동치 수용, 새 18 S3(safety 문서 줄 번호) |
| recheck-r11 `4822b05f…` | HOLD(U2P-R-12: R20·R21 gate 3.11 대기, S2 1/S3 3). 18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19(safety §8 서술 정밀도: 조건 목록·근거·'범위 밖')·20((P) 조건 행 둘)·21(T1 음성 대조) S3 |
| recheck-r12 `1889e999…` | ACCEPTABLE(조건부) OPEN0. 19~21 CLOSED. U2P-R-12는 R20 gate 101b1ea success3을 근거로 조건부 CLOSED, R22 gate 9135500의 core3.11이 실패하거나 시간 한도로 취소되면 HOLD |
| FIX-R23 검토 R1(root 하위 에이전트) `1db3cb8b…` | ACCEPTABLE, OPEN S0 0/S1 1/S2 0/S3 2. FIX-R23은 결정 11항목과 일치하고 lock-order 반례 0, gate tree LF·CRLF에서 U23 6·lanes 84·fencing 176·G17 122 PASS. S1은 재분류 권고(COMMIT 전 공유 5초 기한: 관리·ContentStore COMMIT 5.5초에 녹음 중단, main은 FINALIZED), S3-a 자체 변이 MO-1 생존, S3-b `_PublicationStalled`의 recover_session 오분류 |
| FIX-R24 재확인 R1(root 하위 에이전트) `27c3dd08…` | ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 3. 정확 tree `e7d0aa5`에서 16 passed(U24 9, U23-V4b, D01·D08·D12, 검토자 probe 3: PR-1 거래 중 root 정체, PR-2 gate 정체 포함). S3-1 native 예산 문구, S3-2 U24-M·C oracle 민감도, S3-3 COMMIT 전 정체 두 경로 미고정. 작성자 이탈 넷을 모두 수용 가능으로 판정 |
| FIX-R25 재확인 R1(root 하위 에이전트) `75e2655f…` | ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 3. gate `813f35b` 27경로 bytes 일치(제품 7 = `e7d0aa5`), 재현 5 passed, 검토자 제품 측 변이 RX-1을 LATQ·HB4가 잡음. S3-1 lstat 예산의 시간 비례(분류 규칙), S3-2 `journal_meta` 문구, S3-3 문서 후속(r6d) |
| FIX-R26 재확인 R1(root 하위 에이전트) `2bf56334…` | ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 0. 제품 7경로가 `e7d0aa5`·`813f35b`·`26dfadc`에서 spec과 같음, R26 gate `26dfadc` 28경로·28 blob 일치(tree `898544f6…`, trailer 0), 지운 단언 0, obs 파일은 `-W error::ResourceWarning`으로 통과. 관찰: PERF 행은 R26 gate CI, AUDITS 진단 출력, 감사 thread `join(60)` → 결정 R36 U2P-R-28·29 CLOSED(R26 gate CI 대기) |
| FIX-R27 재확인 R1(root 하위 에이전트) `747b5b9a…` | ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 2. 단언 123 → 125(제거 0), gate `810bec5` tree에서 37 passed, 변이 M1~M5 기록 확인. R1-S3-1 `closed_store_db == [True]`만으로는 빌린 연결 경로를 구별하지 못함(기록만), R1-S3-2 3.11의 sqlite3 문구는 R27 gate의 3.11 다리가 확인 → 결정 R44 U2P-R-30 CLOSED(R27 gate CI 대기) |

root는 r4 판정과 FIX-R5 report f706ed4e…/seal04a27072…를 근거로 `fix-r5/candidate/`15파일을 제품 후보로 인수했었다. 그 뒤 정확19 QA-R1이 실패해 FIX-R6~R22가 이어졌다. r5·r6은 각각 새 S2로, r7은 새 S2 2건과 S3 3건으로 CHANGES_REQUESTED였다. root는 R16-RECHECK-R7으로 r7 발견을 수락했고, r8의 U2P-R-12를 R17-RECHECK-R8로 공개 차단 S2로 수락했다. 그 뒤 R20·R21·R22 결정으로 (A)·(P)·depth-4 분할·T1이 정해졌고, r12가 FIX-R22를 ACCEPTABLE(조건부)로 판정했다. 그러나 R22 gate의 core3.13이 GS06-W-020(U2 경로의 permit 만료로 녹음 저장 중단)에서 실패해 root가 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). 그 뒤 결정 R23·R24가 U2P-R-23(S1)과 FIX-R23의 방식을 정했고, FIX-R23의 검토 R1(root 하위 에이전트)이 ACCEPTABLE과 함께 S1 재분류를 권했다. 결정 R25가 U2P-R-23을 CLOSED(gate CI 대기)로, 재분류를 U2P-R-24(S1)로 정했고, 결정 R26이 방식을 정했다. FIX-R24의 재확인 R1(root 하위 에이전트)이 ACCEPTABLE(S3 3)로 판정했고 결정 R27이 U2P-R-24를 CLOSED로 두었다. 결정 R28은 R23 gate CI의 GS11-H-029 실패로 새 보류 항목 U2P-R-25를 열었고, 결정 R30이 이를 S1·분류 B로 정했다. 결정 R29는 R24 gate CI의 15건 실패로 U2P-R-26(S1)·U2P-R-27(S2)을 열었다. 셋 다 FIX-R25가 고쳤다. FIX-R25의 재확인 R1(root 하위 에이전트)이 ACCEPTABLE(S3 3)로 판정했고, 결정 R31이 U2P-R-25·26·27을 CLOSED로 두었다(R25 gate CI 대기). 그 CI는 실패했고(결정 R34의 U2P-R-28·29), FIX-R26과 재확인 R1(ACCEPTABLE S3 0)으로 결정 R36이 둘을 CLOSED로 두었다(R26 gate CI 대기). 그 CI도 실패했고(결정 R42의 U2P-R-30·31), 결정 R43이 FIX-R27로 고치게 했으며, 재확인 R1(ACCEPTABLE S3 2)으로 결정 R44가 U2P-R-30을 CLOSED로 두었다(R27 gate CI 대기). root의 제품 후보 인수 기록은 FIX-R5 뒤로 없다. root의 계약 결정①·②, R12-ACK01·R13HAND01·R16-RECHECK-R7·R17-RECHECK-R8·R20~R31은 원 판정대로 기록하며 그 수정을 단순 관측 정정으로 축소하지 않는다. 제품 후보 인수는 문서/공개 tree/같은 SHA CI·공개 승인이나 G04-F3-HOLD 종결을 대신하지 않는다.

일곱 원문의 raw SHA256은 순서대로 다음과 같다.
- `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e`
- `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`
- `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a`
- `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9`
- `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3`

경로는 `build/g04-f3-hold-u2-product-review/`의 `report.md`, `recheck-r2.md`~`recheck-r7.md`다. 각 원문을 byte 그대로 결속하고 build Markdown 링크를 만들지 않는다. recheck-r8~r12와 FIX-R23 검토 R1·FIX-R24 재확인 R1·U2P-R-25 분석·FIX-R25 재확인 R1·U2P-R-28·29 분석·FIX-R26 재확인 R1·U2P-R-30·31 분석·FIX-R27 재확인 R1 원문은 아래 수록 계획에 따라 root가 공개 때 같은 방식으로 덧붙인다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.

원문 수록 계획(recheck-r4~r12와 FIX-R23 검토 R1·FIX-R24 재확인 R1·U2P-R-25 분석·FIX-R25 재확인 R1·U2P-R-28·29 분석·FIX-R26 재확인 R1·U2P-R-30·31 분석·FIX-R27 재확인 R1, 수록은 root):

| 원문 | raw SHA256 | bytes | 첫 줄 판정 | 이 후보 |
| --- | --- | ---: | --- | --- |
| recheck-r4 | `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` | 11226 | RECHECKED_ACCEPTABLE OPEN0 | 결속됨(byte 확인) |
| recheck-r5 | `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a` | 15484 | CHANGES_REQUESTED S2 1 | 결속됨(byte 확인) |
| recheck-r6 | `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9` | 13168 | CHANGES_REQUESTED S2 1 | 결속됨(byte 확인) |
| recheck-r7 | `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3` | 23769 | CHANGES_REQUESTED S2 2/S3 3 | 결속됨(byte 확인) |
| recheck-r8 | `2b84d21716bdb68c4bb5589c5997f10b7cf21215c19c622b5807cf63dba90b47` | 22232 | CHANGES_REQUESTED S2 1/S3 3 | 결속됨(byte 확인) |
| recheck-r9 | `d7f03b6950ed7e2ab417ee343d9e114d2934b31bfd413ef33e65ac2525bd35e2` | 16285 | CHANGES_REQUESTED S2 1/S3 3 | 결속됨(byte 확인) |
| recheck-r10 | `7bed24460062d574ac572a7144e5759a5de06c4777b4b0858395640bf67e68e3` | 12542 | HOLD(U2P-R-12 원격 CI 대기) S2 1/S3 1 | 결속됨(byte 확인) |
| recheck-r11 | `4822b05ff8dee74d149851f8454247e75545900d4179d739e6ea73d7ef262273` | 21046 | HOLD(U2P-R-12: R20·R21 gate CI 3.11 대기) S2 1/S3 3 | 결속됨(byte 확인) |
| recheck-r12 | `1889e99935a785c20b7214019272b96b293ce0eed6dfe5765781e1dd52afdfbb` | 10303 | ACCEPTABLE(조건부) OPEN0 | 결속됨(byte 확인) |
| FIX-R23 검토 R1 `build/g04-f3-hold-u2-implementation/fix-r23/review-root-r1/report.md` | `1db3cb8bb1621c46935034e6e0954a04c480dd6188f5852721795196662e6eb3` | 22727 | ACCEPTABLE — OPEN S0 0 / S1 1 / S2 0 / S3 2 | 결속됨(byte 확인)(머리 라벨 R13) |
| FIX-R24 재확인 R1 `build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/report.md` | `27c3dd0839f4998955d1099a7b21ba40814cd494f50c8957cf60d478d1f557db` | 19046 | ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3 | 결속됨(byte 확인)(머리 라벨 R14) |
| U2P-R-25 분석(root 하위 에이전트) `build/g04-f3-hold-u2-ci-r23/analysis-root/report.md` | `13f4e88b41c6b65b1dfb5e95cc3ba1a40995420fdc65ad38a1195fda7b8cb2cb` | 15012 | CLASS B — severity S1 — publish hold yes | 결속됨(byte 확인)(머리 라벨 R15) |
| FIX-R25 재확인 R1 `build/g04-f3-hold-u2-implementation/fix-r25/review-root-r1/report.md` | `75e2655fd23374252a9fa21018570263102b3eff93052b8553dacde09a3db132` | 9053 | ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3 | 결속됨(byte 확인)(머리 라벨 R16) |
| U2P-R-28·29 분석(root 하위 에이전트) `build/g04-f3-hold-u2-ci-r25/analysis-root/report.md` | `65432060aeb75db5167a2dbf9423d6ac81667ef52055e0f1d190732721cf3009` | 6920 | U2P-R-28: 시험 rig 불일치(제품 회귀 없음) · S2, gate 차단 / U2P-R-29: (A) 시험 oracle 과엄격(느린 CI에서 정당한 비최종 결과) · S3 — publish hold yes | 결속됨(byte 확인)(머리 라벨 R17) |
| FIX-R26 재확인 R1 `build/g04-f3-hold-u2-implementation/fix-r26/review-root-r1/report.md` | `2bf56334982ce5bfe3203c44007686a90079e613eb3653aaec634fe172e77cbb` | 3749 | ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 | 결속됨(byte 확인)(머리 라벨 R18) |
| U2P-R-30·31 분석(root 하위 에이전트) `build/g04-f3-hold-u2-ci-r26/analysis-root/report.md` | `7e53561b2075863727007c9b2789a3999dfb380c0e85bd4f0a4bb04ce0cd2eab` | 8943 | A: 시험 리그 불일치(제품 회귀 아님) · S3 / B: CI-TIMING(간헐, 하네스 liveness 틈) · S4 — publish hold yes | 결속됨(byte 확인)(머리 라벨 R19) |
| FIX-R27 재확인 R1 `build/g04-f3-hold-u2-implementation/fix-r27/review-root-r1/report.md` | `747b5b9ae6aeef3294dcf687056ab1a8356a4819ed2796fd3035a7ddf7c339c6` | 7037 | ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2 | 결속됨(byte 확인)(머리 라벨 R20) |

- 형식은 위 R1~R7과 같다. 각 원문 앞에 `\n\n## Product review Rn - verbatim\n\n`을 두고 원문을 byte 그대로 붙이며, 마지막 원문 뒤는 EOF다. r8~r12 원문은 모두 LF이고 build Markdown 링크가 없다(작성자 확인). U2P-R-28·29 분석과 FIX-R26 재확인 R1 원문도 LF이고 build Markdown 링크가 없다(r6g 작성자 확인). U2P-R-30·31 분석과 FIX-R27 재확인 R1 원문도 LF이고 build Markdown 링크가 없다(r6j 작성자 확인).
- root는 덧붙인 뒤 각 원문 위치의 sha256이 표의 값과 같은지 확인하고, 아래 '마지막 결속 재확인' 줄을 마지막으로 덧붙인 원문(FIX-R27 재확인 R1)으로 바꾼다.
- 원문이 공개 전에 다시 갱신되면 그 판의 hash로 다시 pin한다. FIX-R23 검토 R1과 FIX-R24 재확인 R1(root 하위 에이전트)은 pB 재확인 번호와 섞이지 않도록 머리 라벨을 R13·R14로 잇고, U2P-R-25 분석은 R15, FIX-R25 재확인은 R16, U2P-R-28·29 분석은 R17, FIX-R26 재확인은 R18, U2P-R-30·31 분석은 R19, FIX-R27 재확인은 R20으로 잇는다. U2P-R-25 분석 원문은 `build/g04-f3-hold-u2-ci-r23/analysis-root/report.md`이고 LF이며 build Markdown 링크가 없고, 첫 줄 아래 'root 저장 메모'까지 원문이다(작성자 확인). 세 원문(FIX-R23 검토 R1, FIX-R24 재확인 R1, FIX-R25 재확인 R1)은 위 표의 `build/g04-f3-hold-u2-implementation/` 아래 경로에 있고, LF이며 build Markdown 링크가 없다(FIX-R25 재확인 R1은 9,053 bytes이고 끝 개행이 있다). 첫 줄 아래의 'root 저장 메모'(하네스가 하위 에이전트의 .md 쓰기를 막아 root가 반환 본문을 저장했다는 기록)까지 원문의 일부다(작성자 확인).
- 이 설명 줄 자체가 같은 머리 문자열을 inline code로 담고 있다. 머리 개수로 검사할 때는 inline code 밖만 센다.

마지막 결속 재확인: `build/g04-f3-hold-u2-implementation/fix-r27/review-root-r1/report.md` / raw SHA256 `747b5b9ae6aeef3294dcf687056ab1a8356a4819ed2796fd3035a7ddf7c339c6` / 첫 상태 ACCEPTABLE. recheck-r8~r12와 FIX-R23 검토 R1·FIX-R24 재확인 R1·U2P-R-25 분석·FIX-R25 재확인 R1·U2P-R-28·29 분석·FIX-R26 재확인 R1·U2P-R-30·31 분석·FIX-R27 재확인 R1은 위 원문 수록 계획에 따라 root가 공개 때 덧붙였다(머리 라벨 R8~R20).



## G04-F3-HOLD 종결 기록(G04-F3-HOLD-CLOSURE)

- **상태:** CLOSED(결정 R50). 기준 대조 원본은 `build/g04-f3-hold-closure/criteria.md`(로컬 보존)다.
- **공개:** U2 공개 commit `d11b5ae`(parent main `b4a340d`, tree `4356db19`, 31경로), main b4a340d..d11b5ae fast-forward, 2026-12-24T03:05:57Z.

| 기준 | 출처 | 대조 |
| --- | --- | --- |
| K-01 관리 transaction을 root mutex 밖으로(배정표의 'A 경계 재설계', 선택지 결정의 방향 B) | 배정표 G04-F3-HOLD 행, 선택지 결정 `0f355ce2…` (0) | 관리 전용 M lane과 소유 connection, 준비/게시 분리, capture 우선 arbiter가 runtime7에 들어갔다(경계 문서 '문제와 유지 계약'·'lane·grant·rank'). |
| K-02 축소판 금지: capture 경로가 관리 DB 작업을 기다리지 않음, 건강은 bounded, 등록은 재검사·FIFO·원 ACK | 선택지 메모 `4cfe5f98…` §2 B | readonly R lane fallback, try-only 건강 쓰기, 등록 재검사와 seal FIFO, 원 ACK. 남는 것은 U2-OBS-2(소비자 건강 fence)이며 DEF-G15-R1이 맡는다. |
| K-03 유지 계약: PER_BLOCK·synchronous FULL·원 ACK·F3 동시 관리, queue 확대·BATCHED·내구성 완화·capture 수 제한 없음 | 선택지 결정 (1), 설계 판정 `d3e2422f…` (2) | 유지했다. root가 승인한 예외는 U2-AM2(seal FIFO 4→5)와 결정 R26·R27의 U2-D06(capture 등록의 COMMIT 전 대기 기한) 둘이다. |
| K-04 관리 기여 Δ≤1.5초, E_max, 필요 F≤FIFO | U1 판정 `53a719f2…`, 설계 판정 `d3e2422f…` (1) | I09·I10이 실행마다 `PERFORMANCE_DELTA_EXCEEDS_1_5`·`PERFORMANCE_FIFO_INSUFFICIENT`로 단언한다(r 재배정·clamp 없음). 공개 commit CI가 이 행을 포함한다. |
| K-05 예산 밖 저장 지연은 정직한 거부·QUEUE_DROP 회계 | 설계 판정 `d3e2422f…` (2) | I11 4초 한계 실험: QUEUE_DROP·거부를 기록하고 수락분 보존과 drain 뒤 실제 ACK를 확인한다. 무손실 PASS로 세지 않는다. |
| K-06 원 증상의 기전 고정(원 CI 3.54초/213블록, 진단 commit 4초/153블록) | 배정표 G04-F3-HOLD 행 | I 가족 14행이 관리 BEGIN/UPDATE/COMMIT barrier 동안 PCM과 readonly 진행, 실제 worker ACK·건강 부채를 판정한다. |
| K-07 U1 격리 입증 | 설계 채택 `cc33868e…` | U1 PARTIAL(pA), p8 ACCEPTABLE, root 판정 `53a719f2…`. U1이 남긴 미입증 항목은 U2 formal 89행(기능86+감사3)과 D 가족이 다룬다. |
| K-08 독립 검토 | 배정표 G04-F3-HOLD 행 | pB r1~r12(r12 ACCEPTABLE 조건부 OPEN0)와 root 하위 에이전트의 FIX-R23 검토·FIX-R24~R27 재확인이 모두 ACCEPTABLE이고, U2P-R-01~30이 닫혔다. 같은 모델 사이 검토(D06 예외)이며 인간 전문가·실장비 검증을 대신하지 않는다. |
| K-09 B안(시험 시간 분리)이나 CI 성공만으로 종결하지 않음 | 배정표 G04-F3-HOLD 행, `docs/reviews/g04-f3-ci-fix-review.md` | 이 종결의 근거는 K-01~K-08의 제품·시험 변경과 검토다. CI는 필요조건(K-11)으로만 쓴다. |
| K-10 G15 기존 청크 seal root 축소는 근거가 아님 | 배정표 G04-F3-HOLD 행 | 근거로 쓰지 않았다. G15 계약(정상 append당 SQLite 연결 0)은 U2-AM3로 유지했다. |
| K-11 정확 tree·같은 SHA CI 성공 | 선택지 결정 (4), 설계 채택, 경계 문서 | R27 gate `810bec5` CI run 51481310133 success3, 공개 commit `d11b5ae` CI run 51485765182 success3. |
| K-12 기한: G3 성능 예산 게이트·v1 release candidate 전 | 배정표 G04-F3-HOLD 행 | 기한 안이다. |

**이 종결이 닫지 않는 것:**

- FIX5 저장 계층 한계(writer seal/fsync, 예산 밖 저장 지연)와 원 CI 3.54초의 직접 원인(I/O·선점) 판별
- 실장비·HDD·백신·전원 장애·음성·모델 검증(NOT RUN)
- 후속:
  - DEF-G15-R1: U2-OBS-2 소비자 건강 쓰기의 끈적한 fence(COMMIT 뒤 건강 root 재획득 상한)
  - DEF-G15-R3: 긴 대기 중 seal FIFO·capture queue 포화의 손실 계수와 고지
  - DEF-FINALIZE-RECEIPT: 관리 finalize 경로의 삭제 이력 수신증 갱신
  - CI-TIMING-OBS-04: G17 stage-13 actor의 하네스 신호 없음(진단·분류는 CI-TIMING-04-FIX)
  - CI-TIMING-OBS-05: isolation 시험 D08 fence-first 순서 단언의 하네스 시간 경쟁(G-P08b 공개 뒤, 담당 p8)
  - G17-C-STAGE14: stage 14 pcm·journal 사이 결정적 kill 행
  - OBS-U2-M2-ABORT: UI 변이 M2의 native abort 관찰(제품 결함 미확인)
  - DEF-U2-U24MC-SENSITIVITY: U24-M·C 단언의 느린 host 민감도
  - DEF-U2-PR12-ROWS: COMMIT 전 정체 두 경로의 행 고정
  - DEF-U2-DHR-COMMENT: deletion history races 시험의 journal_meta 주석
  - U2P-PERF-01: P3~P5 추가 성능 정리(독립 안전 검토가 붙는 별도 단위)

## Product review R1 - verbatim

**CHANGES_REQUESTED — S2 OPEN 2건(U2P-R-01/02), S0·S1·S3 OPEN 0건.**

pA 작성 최종 `stage-4-r4/candidate/`의 비작성자 검토다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`이며, 공유 파일·Git·배정표·다른 pane·제품 후보는 수정하지 않았다. root의 최종 채택과 G04-F3-HOLD 종결을 대신하지 않는다. 아래 `build/` 증거는 로컬 보존 자료이며 공개 저장소 링크가 아니다.

**U2P-R-01 / S2 OPEN — LF raw 해시를 강제해 CRLF에서 신규 모듈 수집이 중단된다.**

근거: `tests/integration/test_management_commit_isolation.py:37`. `_load_publish_hand`가 형제 `test_commit_publish_races.py`의 `read_bytes()`를 LF 해시 `d810bd64a3b9d129df4c920ee6bd7745d2ee7536b925bec384c8d21cc7364432`와 대조한다. 같은 파일의 CRLF raw는 32249B / `d8a4b7e083ef0761bc6bf2842a5ce9503928fa0cd5cf55494ba3ff3c1bbf652f`이고, CRLF→LF 뒤에는 원 31430B/해시와 정확히 같다. CRLF 신규·회귀 실행 모두 이 단언의 실제 collection ERROR였다. 기대·후보를 고치거나 수집 성공으로 처리하지 않았다.

최소 정정안: 이 텍스트 모듈의 LF canonical bytes를 해시하고 물리 raw 출처는 별도로 기록한다. 원 LF blob에 CR이 없음을 선고정하여 내용 변경 검출을 유지한다. 프로젝트 전체 줄끝 정책 변경은 필요하지 않다. 수정 뒤 CRLF 수집/실행은 별도 재배정이 필요하다. 증거: `crlf-new89/`, `crlf-regression2338/`, `crlf-hand-binding-static.json`.

**U2P-R-02 / S2 OPEN — cursor cleanup이 실제 native fetch primary를 덮는다.**

근거: `src/recoryn/storage/_library_db.py:984`의 `_SQLAccess.materialize`, 특히 `:990`의 무조건적인 `finally: cursor.close()`. 실제 stdlib SQLite memory 연결에서 둘째 행의 식 평가가 native `OperationalError("user-defined function raised exception")`, code1을 발생시키게 했다. 투명 cursor wrapper는 원 fetch를 그대로 호출하고, 실제 cursor.close 완료 뒤에만 명시적인 보조 `OSError`를 주입했다. 정상 close 대조는 원 native 객체를 전파했지만, 이중 장애에서는 보조 OSError가 전파되어 `NATIVE_FETCH_PRIMARY_MUST_SURVIVE_SECONDARY_CLOSE`가 실제 call FAIL했다. native primary가 `__context__`에 남는 것으로 같은 객체/오류 채널 보존을 대신할 수 없다. 주입한 보조 오류를 production에서 관측한 native close 오류라고 주장하지 않는다.

최소 정정안: fetch primary를 보관하여 close 오류는 primary의 보조 정보로만 남기고, primary가 없는 close-only 실패만 전파한다. 같은 모양의 `_DatabaseOwner._scalar`(`:727~732`) 등도 함께 감사하고 동일한 결정적 이중 장애 회귀를 결속한다. `_scalar`의 이중 장애는 이번에 직접 실행하지 않았다. 이는 U2-D06 및 손 CLEAN의 primary/cleanup 우선순위 위반이다. 증거: 코드 전 `cleanup-probe-plan.md`, `cleanup-counterexample/`(control PASS / target assertion FAIL, 3.821초), `retained-observations/cleanup-counterexample/`.

**실행과 BASE 대조**

독립 runner로 물리 Python3.13.1을 직접 spawn하고 PPID=parent, cwd/rootdir/pyproject/PYTHONPATH, 사본 src import와 raw 해시를 확인했다. 부모 product import0, offscreen, `-I -B`, ResourceWarning error, cacheprovider 차단, 전용 basetemp, socket audit 거부를 적용했다. BASE archive 469개는 먼저 raw 동일성을 확인했다. 후보는 기존11+신규4, 비overlay458이다. LF는 archive raw를 유지했고 별도 CRLF 조건에서만 Python 파일 줄끝을 바꿨다. fixture·LICENSE 등은 변환하지 않았다. 각 사본의 입력 raw 전후 동일, 자동 retry0이다.

| 독립 실행 | 실제 수집 | call PASS/FAIL | XML failure/error/skip | 부모 wall 초 |
|---|---:|---:|---:|---:|
| LF 신규 | 89 | 89/0 | 0/0/0 | 103.749 |
| LF 회귀 | 2338 | 2302/36 | 36/0/0 | 508.746 |
| CRLF 신규(예정89) | 62 | 실행0 | 0/1/0 | 4.032 |
| CRLF 회귀(예정2338) | 2311 | 실행0 | 0/1/0 | 5.629 |
| 순수 BASE 공통 | 2282 | 2246/36 | 36/0/0 | 241.350 |

CRLF XML은 수집 오류 testcase 하나를 담은 완결 문서이며, 예정 시험이 실행된 것이 아니다. 정상 LF·BASE는 setup/teardown 전부 PASS다. LF의 36 FAIL은 순수 BASE 및 작성자 R4와 **node 집합·최종 assertion 위치가 전부 동일**했다. 이들을 PASS/xfail/skip으로 바꾸지 않았다. 그 밖 LF 선택의 신규 실패는 없었다. 신규89와 회귀2338은 56개 중복, 고유 합2371이며 회귀에서 신규를 뺀 집합이 순수 BASE2282와 같다. 원 86기능+감사3 및 formal 분모를 늘리지 않는다. `selection-audit.json`, `evidence-summary-r2.json`에 집합·phase·XML·출처와 raw SHA를 보존했다.

**설계·시험 정적 대조**

`_WriteCoordinator.try_acquire`의 같은 mutex 안 capture 우선 선택, D 선행 H/K/C try-only와 역반납·같은 request/deadline 재대기, register adapter만의 permit-origin code5 변환을 확인했다. Job/Content는 자기 owner/연결의 close를 유지하고 공개 method signature는 유지한다. AST 비교의 `Library.register_chunk.attempt` 이동 표시는 중첩 private 함수의 이동이며 공개 signature 변경이 아니다. 별도 R transaction의 committed tuple/event 관측, closed 우선과 instance/epoch·삭제·fence stamp 재검사, 실제 drained controller의 ACK 기반 진입 재조정을 읽기 대조했다. generic H를 full-audit/capture 권위로 승격하지 않는다. unknown commit의 원 호출을 자동 성공으로 바꾸는 경로는 확인하지 못했다.

기존 runtime6의 CREATE TABLE/INDEX/TRIGGER literal multiset은 BASE와 byte 동일했고 신규 primitive에 새 DDL은 없다. PER_BLOCK payload→journal sync와 FIFO 등록·drain 뒤 ACK를 신규 I·기존 G17/F4 선택에서 확인했다. F03 318 multiset/307 고유 map·구조85·authorizer2의 정적/유한 guard 감사는 모든 interleaving의 동적 입증과 구분한다. U2S4-03의 작성자 결정적 전후 barrier 증거는 읽기로 감사했고, 같은 observer 전후 실험을 다시 실행한 것은 아니다.

새 L24/A12/D12/I14/P24와 감사3의 ID를 손 분할과 대조했다. payload·CHUNK·event/state 기대는 손 literal 및 표준 hash 식이고 제품 반환으로 expected를 생성하지 않는다. U2PLAN04의 direct FIN v3/g4→v4/g5와 U2OBS10의 health-aware FINALIZED v4/g6은 BASE `library.py:1554~1563,1994~2344,2794~2851`의 전이/health generation 증가와 맞는다. 원 plan/hand의 당시 기대를 현행 결과로 소급하지 않는다. D05는 실제 production 설정 BUSY5·code6 부재, D06은 명시 주입 extended LOCKED262의 원 identity 보존으로 분리돼 있다.

U2-AM1의 변경 기존 함수12개를 AST로 대조했다. 달라진 assertion5곳은 원 timeout 정책 3, 별도 readonly의 미래 version 관측1, 실제 초기 native BadClose 출처1이다. 나머지 원 assertion은 유지된다. native M authorizer·supplied publisher connection, 재귀 RLock의 acquire 반환/timeout, close 실패 후 재호출 등도 대조했다. 관측 적응을 입력·결과 oracle 변경으로 사용한 새 사례는 확인하지 못했다. 범위는 runtime7+시험8이며 문서4는 이번 제품 후보가 아니다.

**독립 profile 재계산**

enqueue/grant/return 원 event에서 관리 잔여 Δ, 선행 capture 서비스 Γ, 자기 서비스, seal 시작→등록 반환 E와 잔여 r을 다시 계산했다. Δ≤1.5와 FIFO는 독립 조건이며 clamp하지 않는다. 각 표본에서 선행 capture≤1, 관리 추월0이다.

| LF 신규 실행 | Δ 최대 | Γ 상한=s_cap | s_own 상한 | r 상한 | E_max | 필요 F / 실제 F |
|---|---:|---:|---:|---:|---:|---:|
| I09 | 0.672614 | 0.005887 | 0.005887 | 0.329080 | 1.840854 | 2/4 |
| I10 | 0.655121 | 0.006036 | 0.006036 | 0.341637 | 1.853709 | 4/4 |

정확 중간값은 `independent-profile-arithmetic.json`이 정본이다. 별도 LF 회귀에서도 Δ 최대 I09 .668811/I10 .673241, E_max 1.866212/1.850195, F2/4로 통과했다. 작성자 Δ 약 .61~.66·E_max 약1.85~1.90과 모순되지 않는다. I11 4초는 한계 관측이며 무손실/정상 profile 수락으로 세지 않는다. 이 컴퓨터의 유한 관측이고 임의 fsync 지연·부하·sealer 수의 상한 보장이 아니다.

**단일 변이 10건**

매번 별도 사본·단일 연속 span, 정역복구 byte 동일, 원 기대 불변이다. 모든 control은 setup/call/teardown PASS이고 target setup PASS다. 다음은 raw pytest 실패 수가 아닌 **목표 도달 기준 분류**다.

| 변이 | 목표·최초 call 실패 | 분류 |
|---|---|---|
| RM01 capture 우선 제거 | A01, lane 시험:433 `not queue.try_acquire(late)` | KILLED |
| RM02 deadline >=→> | A09, lane:505 `_PermitExpired` DID NOT RAISE | KILLED |
| RM03 foreign thread 검사 제거 | L16, lane:95 actor의 `_LaneError` 미발생 | KILLED |
| RM04 control health flush 제거 | 기존 F4 LIVE recover, unfinished:178 gap frame 합0≠4800 | KILLED |
| RM05 owner count 무시 | Library close가 먼저 실패하고 Job cleanup이 덮음, Job:205 | MASKED |
| RM06 post-R closed 우선 제거 | P11, publish:361 ValueError 대신 ValidationError | KILLED |
| RM07 COMMIT root 밖 실행 제거 | isolation I06 준비 중 library:4812 ROOT_SQL_REENTRY | MASKED |
| RM08 uncertainty fence 기록 제거 | P13, publish:402 `old in _sql_fenced` | KILLED |
| RM09 permit를 LOCKED로 오분류 | D10, isolation:418 native code6≠5 | KILLED |
| RM10 DDL 공백 하나 변경 | 독립 BASE literal 감사:7 | 정책 감사만 검출 |

KILLED7 / MASKED2 / 정책 감사1 / SURVIVED0 / INVALID0 / CONTROL_BROKEN0. RM05는 close 뒤 정상 Job 사용, RM07은 실제 held-root COMMIT/PCM 목표에 도달하지 못했다. 해당 위험의 목표 kill로 확대하지 않는다. RM01/02는 목표 call FAIL 뒤 pending request가 남아 teardown ERROR도 발생했다. pytest XML이 같은 node를 call/teardown testcase 둘로 기록하므로 중복 수집/새 ID가 아니며 원 XML/error를 보존했다. `mutation-classification.json`에 실제 node·첫 실패·모든 raw SHA가 있다.

집계기의 최초 XML 단일 testcase 가정과 후속 메타데이터 준비 인용 오류는 `metadata-audit-invalid1.json`에 남겼다. 집계기만 새 이름으로 정정했으며 시험·제품·mutant 재실행0이다. 이 집계 오류를 제품 mutation INVALID나 제품 PASS로 세지 않는다.

**고정 입력·한계**

원 작성 report `a275284c2586a032ffd4dbbb15958755ca986f39cf65b31e4c0db1cdf997881c`, seal `9de4bd59d128d483b9ce8c8e0fb240ee05e810a3f68a3e173864ba6986b13230`, scope `29eff15f77b882e584f06b207f08f1f22e302fe37f6932ac5e89e20adeefc098`, adopted `57c9d84e00d1627e3ffff3068fffea597d2463c91f1648d3004355bb18da53c7`, plan-r3 `e00cb4f893354d2ffc2288157efd12e8b348ddfdacf5fc77e8e67ce4f18ced7d`, plan-r4 `ed4a4f30a282569c21f917efc3178597b1f5f8ddb8a1fed23489e85b11e343b0`을 고정했다. adopted의 옛 BASE0c3는 당시 기록이며 현재 명시 배정의 BASE cf1e archive/member-map을 사용했다.

후보15의 full raw SHA, 독립 archive/member-map과 계획은 `inputs.json` SHA `548a01422f436145d063027bff4bde4e424f7e270b452c0ff7dc8fe50029312f`에 모두 있다. 핵심 runtime은 `_library_db.py` `4562d19df394e6f891a4ef3e030ad108d3019ea2007d2901397190ffec90e5c2`, `library.py` `53fcffb6f0bc58a4589598f50f68f67bc14e50110a8e91565aa3c72057b07de9`, `recording.py` `773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`이다. 원 후보·입력 pin을 마지막에도 다시 대조한다.

독립 정적 AST/hand 대조, LF/CRLF 시도·BASE·profile·변이는 위 범위만 수행했다. 작성자 단계별 원 FAIL/INVALID, U2OBS/U2S/U2PLAN04/U2LIFE/U2TOOLS 이력은 고치지 않았으며 중간 PASS를 최종 후보의 독립 실행으로 소급하지 않았다. CRLF 본문·수정 뒤 검증, 정확 공개 tree/full/coverage7/wheel, 실제3.11·원격 CI, 실장비·음성·모델·vault·전원 장애 검증은 NOT_RUN이다. 새로운 공학/사용자 정책을 채택하지 않는다. 두 OPEN의 수정·재검토와 이후 정확 tree QA/CI 전에는 최종 공개·S2 종결 근거로 사용할 수 없다.


## Product review R2 - verbatim

**CHANGES_REQUESTED — S2 OPEN 1건(U2P-R-03), S0·S1·S3 OPEN 0건.**

pA `fix-r1/candidate/`의 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 원 R1 보고·후보·봉인과 공유 source/시험/Git는 변경하지 않았다. 최종 채택은 root다.

| 원 항목 | 재확인 상태 |
|---|---|
| U2P-R-01 | CLOSED. LF/CRLF 신규89가 모두 수집·실행됨. 고정 hand의 CRLF→LF, 잔여 CR0·31430B·원 SHA 단언과 물리 raw 출처 분리가 내용 변경 검출을 유지함 |
| U2P-R-02 | 원 cursor 반례 CLOSED. 원 독립 반례2를 bytes 그대로 새 source에서 실행해 FAIL→PASS, native fetch primary `is` 보존. 추가 scalar 정상/이중 장애/close-only와 bootstrap body-primary/finish-only도 PASS. 다만 아래 새 bootstrap 경계 때문에 전체 cleanup 수락은 불가 |
| 원 RM05 | MASKED 유지, production 보호 재확인. 같은 span을 새 source에 적용하자 열린 Job owner가 남은 `retire()`의 무조건 owner-count guard가 먼저 거부. 정상 L18의 실제 Library close→같은 Job get/create는 신규89에서 PASS |
| 원 RM07 | MASKED 유지, production 보호 재확인. 같은 span에서 실제 loan `_check()`→bound `owner.outside()`→`ROOT_SQL_REENTRY`가 native commit 호출 전에 거부. 해당 보호는 시험 observer에만 있는 것이 아님. 정상 I06은 PASS |

위 MASKED를 원 목표 KILLED로 바꾸지 않는다. 이 **동일 span·정상 production binding 경로**의 보호를 인정하며, raw 연결을 먼저 보유한 뒤 새 root 획득을 추가하는 다른 프로그램 전체까지 차단한다고 일반화하지 않는다.

**U2P-R-03 / S2 OPEN — 바깥에서 처리 중인 예외가 bootstrap close-only 오류를 삼키게 한다.**

근거: `src/recoryn/storage/_library_db.py:969~976`, `_bootstrap_write`의 `cleanup_primary = sys.exception()`. 이 값은 해당 body에서 발생한 primary에 한정되지 않는다. 정상 bootstrap을 이미 다른 예외를 처리하는 `except ValueError` 안에서 호출하면 그 바깥 예외를 가져온다. 따라서 body 성공 뒤 finish-only 오류도 note로 삼켜 버린다.

독립 정상 대조의 동일 helper·입력·기대(`test_bootstrap_finish_cleanup(False, ...)`)를 다음 호출 맥락에서 실행했다.

```python
try:
    raise prior_value_error
except ValueError:
    exercise_finish_only_with_same_oracle()
```

실제 SQLite 연결과 실제 coordinator의 finish를 끝낸 뒤 명시 OSError를 주입했다. queue가 비고 real-finish가 한 번 완료된 것까지 확인했지만, 호출자에게 전달된 예외는 `None`이었다. `BOOTSTRAP_PRIMARY_OR_CLOSE_ONLY_IDENTITY`가 실제 call FAIL했고, 원 바깥 ValueError에는 `secondary SQL cleanup error: OSError` note가 붙었다. setup/teardown은 PASS다. native finish 장애나 production incident를 관측했다는 주장은 아니다. **정의된 close-only 오류 채널이 정상 반환으로 바뀌는 결정적 반례**다.

최소 정정안: 보호 body 진입 전에 local primary를 `None`으로 두고, 그 body의 `except BaseException`에서만 실제 객체를 저장한다. finally는 이 local 값으로 primary/close-only를 구분해야 한다. `sys.exc_info()[1]`로 단순 교체해도 바깥 handled exception을 가져오는 문제를 해결하지 못한다. 같은 호출 맥락의 반례를 보강하고 실제 body-primary·close-only·정상 성공을 재확인한다. 후보는 수정하지 않았다. 원자료는 `recheck-r2-evidence/bootstrap-handled-outer/`에 있다.

**범위·정적 대조**

R4→FIX1 변경은 `_library_db.py`, `_coordination.py`, isolation 시험 loader, lane 시험 L14/L18의 정확4파일이며 나머지11은 raw 동일하다. 제품 변경은 `_closing_cursor`, cursor 사용4곳, bootstrap의 primary 보호/변수명 정정과 필요한 import뿐이다. 기존 lane assertion·decorator와 DDL literal은 그대로다. L14/L18은 기존 ID에 named subtrace를 추가했다.

나머지 cleanup 표본은 readonly rollback/close, loan release/borrow, Library reservation, Job transaction의 primary 전달과 RAM rank 반납을 구분해 보았다. 네 cursor 지점은 새 helper로 닫히지만 bootstrap에는 위 OPEN이 있다. 원 hash 식9개의 분류와 신규 raw 출처 기록2식을 구분했다. 같은 LF 고정파일 pin 문제는 loader 한 곳이다. embedded 프로그램6개는 호스트4파일이 R4와 byte 동일함으로 원 감사를 연결했으며, 여섯 개를 새로 모두 복원·실행했다고 주장하지 않는다.

**직접 실행**

동일 archive469+후보15, 부모 product import0·물리 interpreter 직접 spawn/PPID·사본 src origin·cwd/rootdir/설정/PYTHONPATH·raw 전후 동일성을 확인했다. offline, offscreen, no-bytecode, ResourceWarning error, no:cacheprovider, 별도 basetemp를 유지했다. CRLF 조건은 별도 사본의 Python 줄끝만 바꾸었으며 fixture/라이선스는 보존했다. 자동 retry0이다.

| 실행 | PASS / FAIL | error / skip | 부모 wall 초 |
|---|---:|---:|---:|
| Ruff / format / mypy(새 cache) | 모두 exit0 | 해당 없음 | .239 / .157 / 5.267 |
| LF 신규89 | 89 / 0 | 0 / 0 | 102.383 |
| CRLF 신규89 | 89 / 0 | 0 / 0 | 105.030 |
| 원 cleanup2 + scalar3 + bootstrap2 | 7 / 0 | 0 / 0 | 3.532 |
| 독립 loader/AST 정상 대조 | 2 / 0 | 0 / 0 | 3.393 |
| bootstrap 바깥 handled-exception 반례 | 0 / 1 | 0 / 0 | 3.593 |

LF/CRLF 신규89는 수집·setup/call/teardown 각각89 PASS, XML 완결·ID 중복0이다. 추가 probe를 formal 분모에 더하지 않는다. 원 RM05/RM07 재적용은 각각 control1 PASS/target1 call FAIL, setup/teardown PASS이며 위 MASKED 보호 확인으로만 센다.

**변경 코드 단일 변이4개**

| 변이 | 첫 목표 실패 | 판정 |
|---|---|---|
| N01 primary 대신 close secondary 전파 | 원 독립 cleanup:40, native primary identity | KILLED |
| N02 secondary note 누락 | L14 lane:259, `[]`≠원 note 목록 | KILLED |
| N03 loader raw hash 경로 복귀 | CRLF 실제 loader 호출 isolation:41, CR0/길이 단언 | KILLED |
| N04 CR0 단언만 제거 | 독립 AST 계약:20 | 정책 감사만 검출 |

각 사본 단일 연속 span·정역복구, control의 세 phase PASS 및 target setup PASS를 확인했다. N03은 수집 오류를 kill로 센 것이 아니라 정상 caller 대조가 PASS한 동일 loader 호출의 실제 assertion FAIL이다. N04는 고정 SHA 자체도 CR 없는 정본을 결속하므로, 중복된 명시 CR0 조건의 제거를 동적 의미 kill로 주장하지 않는다. 신규 변이 KILLED3 / 정책감사1 / MASKED·SURVIVED·INVALID·CONTROL_BROKEN0. 원 MASKED 재확인2는 이 수와 별도다.

**고정 입력·미검증**

작성 report `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`, seal `51a2cb098fe6f0222a8f41255242c013235f6f11753f5f9b18bfd212851cb083`, 변이 제안 `13664513ddff0a4e9d44170b47ea60037b3cf73bbaeb6809763bf015101aeb15`을 고정했다. 후보 runtime pin은 `_library_db.py` `4155c7334e435941784b70a1250e6d2d4087adbb5d6460076031b9982b830718`, `_coordination.py` `9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`다. 원 보고·봉인과 후보15·전체 읽기 pin은 `recheck-r2-evidence/inputs.json` SHA `b5f3ca39c63165bf5c2f46bf97569b66c8c1e840a5a1b8d1934be902512d6085`에 있다. phase/XML/log·원 assert 및 정역 patch는 같은 폴더의 최종 evidence/seal로 결속한다.

정적 scanner가 literal 프로그램만으로 6개를 세려던 준비 가정은 보존하고, 변경 없는 호스트 byte 대조로 좁혀 정정했다. 집계의 코드 escape 정규화도 raw excerpt로 정정했다. 이 메타데이터 정정으로 제품·시험을 재실행하지 않았다. 원 R1 이력은 유지한다.

회귀2338·전체 suite·coverage/wheel·실3.11·새 원격 CI는 이번에 실행하지 않았다. 작성자의 회귀2302/36 보고를 독립 R2 결과로 소급하지 않는다. 실사용자 DB·서비스·장치·음성·모델·vault·네트워크·공유/Git 쓰기0이다. 새 OPEN 정정·재확인과 이후 정확 tree QA는 별도 gate다.


## Product review R3 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 1 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R3 비작성자 독립 재확인이다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 작성자 `fix-r4/candidate/` 정확 15파일이다. 이전 report와 recheck-r2 및 실패 이력은 변경하지 않았다. 제품 후보를 고치지 않았으며 최종 채택은 오케스트레이터 소관이다.

U2P-R-01(CRLF 해시), U2P-R-02(cursor primary 보존), U2P-R-03(외부 handled exception을 local primary로 오인)은 이번 입력에서 CLOSED다. LF·CRLF 신규 89건, 원 bootstrap 반례와 scalar/cursor/cleanup·독립 Job/Library 표본 12건이 모두 PASS했다. 원 R2의 outer-handled bootstrap FAIL은 이번 동일 반례에서 PASS다. 소유 source 전체 AST의 `sys.exc_info`·`sys.exception` 호출은 0개다. M06은 아래와 같이 검증용 recipe 자체가 무효이므로 이 종결 근거에 더하지 않았다.

U2P-R-04 · **S1 OPEN — 실패한 native rollback의 transaction이 다음 새 요청으로 넘어가 미저장 성공을 반환한다.** 근거는 후보 `src/recoryn/storage/_library_db.py:652`의 loan 반환, `:670`의 실패 rollback 처리, `:793`의 새 loan 수락과 `src/recoryn/storage/library.py:933`의 `nested = connection.in_transaction`이다. transaction 잔존과 정당한 같은 요청의 중첩을 구별하지 않는다. 오류는 notes/cleanup_errors에 남지만 M slot은 다음 요청에서 재사용된다.

독립 합성 DB 실험 `recheck-r3-evidence/native-debt/`에서 실제 native Connection의 commit·rollback을 두고, 선택한 M connection에만 두 호출의 **native effect 전 OSError**를 명시 주입했다. 정상 control은 반환한 세션과 독립 readonly R 행이 일치한다. 장애 입력의 순서는 다음과 같다.

1. `old`를 생성하고 별도 native readonly 연결에서 `CREATED/0`을 확인했다.
2. transition의 COMMIT과 뒤따르는 두 rollback 시도를 effect 전에 실패시켰다. 원 COMMIT primary 객체는 그대로 전파됐고, M의 `in_transaction=True` 및 target fence가 남았다.
3. 주입을 해제한 다음 `get_session('old')`는 별도 R의 committed `CREATED/0`으로 재조정해 fence를 해제했다. **M의 native transaction은 여전히 True였다.**
4. `create_session('later')`는 오류 없이 `Session(CREATED,0)`을 반환했으나 별도 native readonly R에는 `later` 행이 없었다. 그 뒤 M transaction은 False가 됐다. 원 작업뿐 아니라 새 작업도 rollback된다는 소스 흐름과 일치한다.

첫 실패는 독립 probe `test_review_native_debt.py:53`의 `RETURNED_SESSION_MUST_HAVE_COMMITTED_ROW`다. 후보는 정상 1 PASS / 장애 1 FAIL, ERROR·SKIP 0이다. 순수 BASE archive에 같은 전제·주입·공개 호출을 적용한 counterpart는 2 PASS다. BASE 장애 경로는 다음 쓰기를 `OperationalError`로 거부하고 행도 없으므로 거짓 성공을 내지 않았다. BASE에서 이전 조회가 미커밋 상태를 보이는 별도 한계도 관측 파일에 보존했으며 이를 후보의 장점이나 새 발견으로 바꾸어 세지 않았다. 이는 **현재 U2 후보 대 공개 BASE의 회귀**이고, FIX-R3/R4가 처음 도입했다는 bisect 결론은 아니다. 실디스크 장애·사용자 DB·실제 녹음 손실을 관측한 실험도 아니다.

최소 정정은 target의 논리 fence와 native transaction/cleanup 부채를 분리하는 것이다. 새 loan/새 request에서 이전 transaction을 중첩으로 인정하지 말고 **업무 SQL 전** 해당 쓰기 연결을 안전하게 정리·격리하거나 거부해야 한다. 정리에 실패하면 원 오류와 부채를 유지해야 한다. 동일 loan·동일 token의 정상 중첩은 보존한다. 모든 전역 진단을 다시 엄격 fence로 막는 방식은 이 소유 문제의 해법이 아니다. 기존 P12의 실제 native rollback 완료 뒤 예외 주입과 이번 effect 전 실패를 구별해, 후속 새 요청의 성공이면 독립 committed 행이 반드시 있어야 한다는 손 oracle를 고정할 것을 권고한다. 코드 수정은 하지 않았다.

계약 판단: FIX3-CONT의 “후속 명시 호출이 별도 R committed snapshot으로 확인한 뒤 진행, 미확정이면 원 거부”와 FIX-R4의 target별 fence 원칙은 채택 설계·BASE 공개 조회 의도와 양립한다. 원 실패 COMMIT의 반환을 성공으로 고치는 동작은 아니다. 다만 R이 확인한 논리 상태가 native 쓰기 연결의 정리 완료를 증명하지는 않으므로 U2P-R-04를 닫기 전 전체 수락은 불가하다.

`_reconcile_entry_target`(:1489), `_sql_section`(:5200), `_reconcile_sql_target`(:5444)을 읽었다. 재조정 R SQL은 root 밖이며 write permit을 받지 않고, R busy timeout은 0이다. root·target S는 try-only, 단조시계 1초 예산을 공유하고 자동 retry는 없다. owner/run/등록된 ACK와 capture binding, instance/epoch·삭제 우선 검사를 진입 전후에 적용하고, 마지막 `discard_when`(:5539)은 캡처한 동일 stamp와 대조한다. capture/full-history 권위를 generic loan으로 대체하지 않는다. 이 예산은 native I/O를 선점 취소하는 hard timeout 보장이 아니다. profile의 관리 기여 Δ 수락과도 별도다.

전역 정책은 9함수·16지점으로 일치했다. none 11지점은 `deletion_history_status` 1, `invalidate_deletion_history` 1, `_verify_deletion_history_impl` 7, `check_local_catalog` 1, `check_management_history` 1이다. best_effort 5지점은 `sessions_page` 1, `pending_deletions` 2, `_inventory` 1, private `_transaction` compatibility 진입 1이다. strict target 진입은 이 선택과 별개로 유지된다. `_reconcile_global_targets`는 Exception만 격리하고 BaseException은 전파한다. 목록의 durable state/version 등은 실제 SQL 결과를 사용하며 실패한 optional repair를 RAM tuple로 대체하지 않는다. live/claim과 같은 기존 transient 표시를 durable 사실로 계산하지 않았다. 기존 `_live` AST와 12호출 및 DDL literal은 fix-r1 대비 그대로다.

fix-r1 이후 변경은 15파일 중 6개(jobs, _library_db, library, publish-race 시험, isolation 시험, lane 시험)이고 나머지 9개는 raw 동일하다. 6곳 local-primary 정정, OBS01/02의 `sqlite3.Row`를 tuple로 관측하는 정정, BASE `_seal_loop`/`_mark_interrupted`에 따른 INTERRUPTED/v2 손 기대 정정, P10/P13/P14의 채택된 계약 적응, P11 read-error 부정 보존, 전역 정책 추가를 각 중간 diff와 root 판정 스냅샷에 연결했다. P10의 stamp 경쟁은 실제 peer COMMIT 후 명시 오류로 새 fence를 만드는 입력이며 단순 set 삽입으로 대신하지 않았다. 새 사용자 동작 변경을 별도로 수락하지 않았다.

독립 실행은 다음과 같다. 시간은 부모 physical child 완료까지의 wall 초이며, 각 선택은 자동 retry 없이 한 번이다. ERROR·SKIP는 모든 표 행에서 0이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|신규89 LF|89|89|0|106.744|
|신규89 CRLF|89|89|0|107.858|
|회귀2338 CRLF|2338|2302|36|536.187|
|fence 민감4모듈 CRLF 추가1회|288|288|0|381.909|
|원반례·cleanup·local 표본|12|12|0|3.997|
|독립 native-debt 후보|2|1|1|4.144|
|동일 장애 순수 BASE counterpart|2|2|0|4.172|

회귀 36 FAIL은 기존 독립 순수 BASE 2282선택의 36 FAIL과 **ID 집합·최종 실패 assertion 위치·E 문구가 전부 동일**했다. 이를 PASS로 바꾸지 않았다. BASE 기록의 2246 PASS와 후보의 2302 PASS 차이는 이 선택에 포함된 새 56건이다. 신규89와 회귀2338의 교집합56, 고유 합집합2371이며 별도 288 반복은 추가 의미행 분모가 아니다. Ruff check·format --check·mypy는 모두 exit0(0.875/0.170/7.859초), mypy는 새 cache를 썼다.

archive 고정 사본+정확15 overlay를 사용했다. LF와 CRLF raw는 각 newline-map에 따로 기록했고 실행 후 모든 선언 파일 raw가 입력과 같았다. 부모의 product import는 0, child는 physical base interpreter로 직접 spawn해 PPID를 부모 PID와 동일하게 단언했다. cwd/rootdir/pytest 설정·PYTHONPATH와 실제 recoryn import가 해당 사본 src에 속함을 확인했다. `-I -B`, `-p no:cacheprovider`, `-W error::ResourceWarning`, offscreen, owned TEMP/basetemp/cache 및 네트워크 거부 guard를 사용했다. 모든 XML은 완결, node 중복0·정확 선택 일치, 실패는 call 단계이고 setup/teardown PASS다. 실험 파일 DB는 전부 소유 build 사본 안의 합성 DB다.

I09/I10은 enqueue/grant/return 원시 event에서 interval을 다시 만들고, Δ·앞선 capture Γ·자기 서비스·잔여 r을 clamp 없이 재합산했다. 두 sealer의 앞선 미완료 등록 상한1을 사용한 `E_max=1.5+s_cap+s_own+r` 및 `b+ceil(λE_max)`를 독립 재계산했다. 모든 실행에서 capture pending 동안 관리 추월은 0이었다.

|선택|I09 Δ / E_max / 필요F|I10 Δ / E_max / 필요F|실제F|
|---|---|---|---|
|lf89|0.662114 / 1.847725 / 2|0.644011 / 1.867239 / 4|4|
|crlf89|0.667095 / 1.857256 / 2|0.653384 / 1.854481 / 4|4|
|crlf2338|0.658993 / 1.852817 / 2|0.676620 / 1.853580 / 4|4|
|crlf-sensitive288|0.671410 / 1.841538 / 2|0.675581 / 1.849635 / 4|4|

Δ는 독립 gate 1.5초 이하, FIFO는 2/4·4/4로 이전의 약0.67초·약1.85초와 일치한다. 이 컴퓨터의 유한 관측이며 native I/O 전체 최대시간이나 구현 전체의 무손실 보장이 아니다. I11의 4초 한계 실험을 정상 보장에 쓰지 않았다.

새 코드의 단일 span 변이는 최대6으로 마쳤다. 무관 control L01은 6건 모두 PASS이고 정역 patch로 원 raw 완전 복구를 확인했다. 결과에 맞추어 실행을 다시 만들지 않았다.

|변이|실제 target과 첫 실패|분류|
|---|---|---|
|M01 target 공개 입장 repair 생략|P10 call FAIL, `test_commit_publish_races.py:131`의 peer wait 실패 집계. 앞선 negative의 R 도달 barrier가 성립하지 않아 뒤의 의도한 positive assertion 미도달|MASKED(node FAIL을 목표 kill에 합산0)|
|M02 global none을 strict로|D08, `test_management_commit_isolation.py:495`, error열 index0이 StateConflict|KILLED|
|M03 best_effort repair 실패 재송출|D08, 같은 :495, error열 index2가 StateConflict|KILLED|
|M04 captured stamp를 최신stamp로 교체|P10, `test_commit_publish_races.py:573`, `DID NOT RAISE StateConflict`|KILLED(pytest의 거부 oracle 실패)|
|M05 마지막 publication deadline 비교 제거|P10 PASS. R 반환 후 시계 초과를 독립 `_reconciliation_root(deadline)` guard가 먼저 거부|MASKED(최종 비교 단독 검출 미입증)|
|M06 ambient exception으로 되돌리는 recipe|원 bootstrap 반례 PASS. 내 patch가 미사용 `primary`에 대입하고 실제 소비하는 `cleanup_primary`를 바꾸지 않았음|INVALID(검증자 recipe 오류, SURVIVED/kill 모두0)|

3 KILLED·2 MASKED·1 INVALID다. runtime은 target4 FAIL/2 PASS, control6 PASS로 분류와 node FAIL 수를 구별했다. M06은 source 실파일을 고치지 않고 무효 patch·로그·XML을 보존했다. 추가 site·정정 recipe 재실행은0이며 이 변이로 원03의 감도를 새로 주장하지 않는다. 준비 중 PowerShell 인용·불재 경로 읽기 오류도 metadata-read-errors에 남겼으며 제품 실험 INVALID에 섞지 않았다.

고정 입력(raw SHA256, LF 후보는 raw=LF)은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `9d5442bfc6cd4961c560db6fcec91efef386edf9dcdf81ac7bde41e1c0dccb86`
- `build/g04-f3-hold-u2-implementation/seal.json`: `6cddb68e1c84a4a8366d435ec01d05d931ac01b23063451f714f0b4c3e8c6167`
- `build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json`: `447d2b6c448ee90108d15e8cef13a383d7b09d8eeaaf644190d34d42a8744faf`
- `build/g04-f3-hold-u2-implementation/fix-r4/candidate.diff`: `585efc5a55e869185188f81d693bdc28805183c9a7b708e193e222ce5b6609bd`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table.json`: `5b500bfc3f92bb158d4e8a2cf790e7930f4000f9e16eb80df0900028fb1f4130`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table-BASE-alias.json`: `0f2052ec97c1f0c20a4d3d11ec47152d7933432b79b9c26bdff448533159b56e`
- `build/g04-f3-hold-u2-product-review/recheck-r2.md`: `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `build/g04-f3-hold-u2-product-review/recheck-r2-evidence/seal.json`: `8a498a1450b03ddc68cf558e8ac3a0ef7ec9d59ce6fce3bfcf54b6317a778ec3`
- `build/g04-f3-hold-u2-product-review/recheck-r3-plan.md`: `713a3a75291f37a2245c474679e790a967db1fa6559e981e9b955b57c7d4c31a`

|候補path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`138a834538a336c1afc9abc864cc9d179e71cc20a4e9d3e34fe33bfc8d7cedc6`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`1e4c716dd7005a6de5edd08b56d0358503fd5b689090933686d027a6d013f6f9`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`fdceaf5e9d12117bb2e6876e6f1eae090236d9deba5f9a350182ff6038e7bedb`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

원자료·root 판정의 읽은 시점은 `recheck-r3-evidence/inputs.json`, `root-verdict-snapshot.json`, `static-review.json`에 고정했다. 선택·출처·XML·실패 대조는 `normal-audit.json`, 변이 정역 patch와 첫 실패는 `mutation-audit.json`, profile은 `independent-profile-arithmetic.json`에 남겼다. 관측 JSON도 `retained-observations/`에 복사했다. 원 R1/R2 봉인 자료와 후보15·작성자 입력의 최종 일치는 `final-input-check.json`, 이번 신규 자료는 `seal.json`으로 결속한다.

미실시: 전체 suite, coverage/wheel, 실제 Python3.11, 원격 CI, 실장비 음성·실제 vault·외부 서비스, 비협조 OS 장애의 전수 검증, native I/O의 hard preemption, 수정 후 S1 종결. R1/R2 당시 전체 결과를 이번 성공으로 옮기지 않았다. 공유 source/unit/계약/배정표/Git 쓰기, 다른 pane 조작, 위임은 0이다. 이번 제품 판정은 U2P-R-04 때문에 CHANGES_REQUESTED이며 자기 최종 승인이 아니다.


## Product review R4 - verbatim

**RECHECKED_ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R4 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 `fix-r5/candidate/` 정확15다. U2P-R-04는 이번 입력에서 CLOSED이고 새 제품 발견은 없다. 원 R3의 S1 FAIL과 R1/R2/MASKED/INVALID를 보존한다. 이 판정은 이번 정정 범위이며 정확 tree 전체 QA·최종 통합 승인은 root의 별도 gate다.

변경은 `_library_db.py`, `library.py`, `test_library_db_lanes.py` 세 파일뿐이며 다른12는 R4 raw와 같다. Library의 기존 메서드 중 변경은 `_transaction` 하나, 추가는 `_transaction_depth` 하나이고 다른168 메서드는 AST 동일하다. lane의 변경은 `_Slot.native_debt`, 알려진 private 오류 두 값, loan/frame/borrow/release/close의 지정 경계다. unit은 L14에서 새 subtrace를 부르는 한 줄과 그 helper append를 되돌리면 R4 bytes가 완전히 복구된다. 기존 DDL literal·권위/삭제/재조정 코드·Job/Content source는 불변이다. source 전체의 ambient `sys.exc_info/sys.exception` 호출은0이다.

U2P-R-04 종결 근거: 원 독립 probe `recheck-r3-evidence/native-debt/tree/test_review_native_debt.py`를 **bytes 그대로** 새 사본에 복사했다. 원 기대 “성공 반환이면 별도 native readonly R에 CREATED/0 행 존재”와 실제 native effect 전 COMMIT/rollback 주입을 유지했다. 정상 control과 장애→R 재조정→새 create 두 행이 모두 PASS했다. R이 논리 fence를 없앤 뒤에도 M의 transaction이 남는 cut을 그대로 지나지만, 새 요청이 먼저 실제 rollback을 완료하고 새 BEGIN/COMMIT한 뒤에만 성공한다. 이전 원 FAIL을 새 결과로 덮지 않았다. 주입은 명시 합성 오류이며 실제 디스크 장애 실측이 아니다.

독립 추가 표본은 Library M / Job L / Content L × rollback 예외·정상반환/no-effect의6행이다. 실제 native Connection에 BEGIN하여 transaction을 남기고 해당 rollback만 명시 주입했다. 모두 loan body 진입0·업무 SQL0으로 거부했다. 예외는 같은 OSError 객체, no-effect는 정확 `_LaneError('TRANSACTION_CLEANUP_PENDING')`였다. 실제 `in_transaction=True`·부채True를 확인했고, 주입 해제 뒤 **실제 정리 후** 같은 slot을 정상 transaction으로 재사용했다. 이는 각 실제 owner의 공통 진입에 대한 직접 실행이다. Job/Content 공개 callback 전체를 이6행으로 대체 검증했다고 주장하지 않는다. 두 공개 경로가 같은 owner.borrow(L, request)와 loan.transaction을 사용하고 실제 native connection을 공급하는 것은 source로 별도 대조했다.

동일 loan/thread/current/request token의 frame은 깊이1→2→1→0을 유지했다. 다른 실제 thread는 SQL 전에 SQL_LOAN_OWNER_INVALID로, 다른 실제 pending request identity는 TRANSACTION_OWNER_MISMATCH로 거부했고 기존 frame/token을 복구했다. Library legacy bookkeeping은 같은 connection이면 중첩, 다른 실제 connection이면 거부, 종료 후 threadlocal None임을 확인했다. unpublished constructor의 `_bootstrap_write` 본문은 AST 불변이며 실패 연결을 caller에 공급하지 않는다. constructor의 모든 실패 조합을 새로 실행한 것은 아니다.

검증자 harness 이력은 별도다. 처음 frame 표본은 root 아래에서 coordinator.request를 만들어 기존 ROOT_SQL_REENTRY에 막혔다. 원 실행은 **9 PASS/1 call FAIL(harness INVALID1)**로 보존했다. 요청 생성·finish만 `_without_root()`로 옮긴 새 사본에서 같은 frame 소유 단언을 단독1회 실행해 PASS했다. 입력·손 기대·source를 바꾼 것이 아니며, 원 실행을10PASS로 소급하지 않는다. 자동 retry는0이고 올바른 선행조건의 새 표본1회로 구분한다.

안전성 읽기 근거는 후보 `src/recoryn/storage/_library_db.py:623`(frame), `:646`(transaction), `:676`(release), `:823`(fresh loan), `:926`(실제 close)와 `src/recoryn/storage/library.py:923`(명시 depth), `:943`(BEGIN/COMMIT)다. fresh M/W/L은 C·slot을 소유한 뒤 native 상태를 검사하고 rollback 후 다시 검사한 다음에만 `_local.current`를 공개한다. native_debt bool만을 허가 증거로 쓰지 않는다. 정리가 실패하면 slot은 부채를 유지하고 실패한 취득의 C/active를 회수한다. 다음 요청도 같은 검사를 거치므로 부채를 지운 척한 재사용이 없다. 정상 반환한 rollback의 no-effect도 재확인으로 거부한다. release는 원 primary와 cleanup-only 오류 우선순위를 유지하며 실제 close 성공 때만 해당 쓰기 slot을 해소한다. 논리 target fence 해제는 native cleanup ACK가 아니다. 전역 none/best_effort나 capture 우선·원 Δ gate를 바꾸지 않았다.

실행 수치(각 선택1회, 부모 wall 초)는 다음과 같다. 모든 XML은 완결·고유 선택 일치이며 ERROR/SKIP0, setup/teardown PASS다.

|선택|수집|PASS|call FAIL|구분|초|
|---|---:|---:|---:|---|---:|
|신규89 LF|89|89|0|제품FAIL0|106.228|
|신규89 CRLF|89|89|0|제품FAIL0|107.212|
|원반례2+추가8|10|9|1|harness INVALID1 포함|3.812|
|올바른 frame 선행조건 단독|1|1|0|제품FAIL0|3.617|

정적3은 새 cache로 Ruff check·format --check·mypy 모두 exit0이다. 시간은 0.301/0.179/5.641초다.

부모 product import0, child는 physical base interpreter 직접 spawn·PPID 단일 hop이다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 archive+overlay 사본 src이며, 모든 선언 파일의 실행 전후 raw 동일을 확인했다. LF/CRLF는 별도 raw와 LF map으로 대조했다. `-I -B`, `-p no:cacheprovider`, offscreen, `-W error::ResourceWarning`, 네트워크 거부 guard를 유지했다. cache/TEMP/basetemp는 모두 `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/` 아래다. 사본은 기존 봉인 raw BASE archive에서 만들었고 Git 쓰기0이다.

변이는 단일 연속span·한사본한site이며 control L01→target 순서다. 전4 control PASS, target은 아래 첫 실제 call assertion FAIL이다. 정역 patch로 원 raw 복구·예측 mutant SHA 일치를 직접 확인했다. 4 KILLED, MASKED/감사만 검출/SURVIVED/변이INVALID는 모두0이다. 위 harness INVALID1과 변이 분류를 섞지 않는다.

|변이|target·첫 assertion|판정|
|---|---|---|
|M01 공개 target entry repair 생략|D08 `test_management_commit_isolation.py:350`, 첫 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS|KILLED|
|M02 fresh-loan actual rollback 생략, 뒤 재확인 유지|L14 `test_library_db_lanes.py:1018`, transient fault 해제 후 repair 양성의 error None·outcome 존재 불일치|KILLED(안전한 거부지만 필요한 회복 양성을 잃음)|
|M03 rollback 뒤 native 재확인 제거|독립 library/noop `test_review_debt_r4.py:44`, CLEANUP_BEFORE_LOAN_BODY|KILLED|
|M04 fresh write-loan debt guard 전체생략|같은 독립 library/noop :44, CLEANUP_BEFORE_LOAN_BODY|KILLED|

M01은 pA 주장과 같은 source 문장 제거·D08 oracle를 독립 실행해 직접 확인했다. 내 pass 주석은 pA의 주석과 달라 mutant raw SHA를 별도로 남겼다(실행문·목표는 같다). R3 M01/P10의 앞선 barrier MASKED를 이 D08 kill로 고쳐 쓰지 않았다. M03/M04는 rollback이 정상 반환했지만 native transaction이 남는 경우를 구별하므로 단순 OSError 거부만으로 통과하지 않는다.

고정 입력 raw SHA256은 다음과 같다. 후보 LF bytes는 raw=LF다.

- `build/g04-f3-hold-u2-implementation/report.md`: `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`
- `build/g04-f3-hold-u2-implementation/seal.json`: `04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9`
- `build/g04-f3-hold-u2-implementation/fix-r5/candidate.diff`: `896253fcec9ca6b3680baff8a71ceb9d61e0a76a52c1e7a26854e99b7b5ab2b8`
- `build/g04-f3-hold-u2-implementation/fix-r5/plan.md`: `308c19b0cf555d43374fa70253b5783b7b04880501e5fd3bf2c78d7c5a60bb6f`
- `build/g04-f3-hold-u2-product-review/recheck-r3.md`: `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `build/g04-f3-hold-u2-product-review/recheck-r3-evidence/seal.json`: `4d2ceeb4450983f58daaa96f46ab108419fd05496df867c26ca48e113d43da69`
- `build/g04-f3-hold-u2-product-review/recheck-r4-plan.md`: `d113355ef7de3d96ab1b01f82dbba306dc4cba61311a33cfc45c6ccd7d389395`

|후보 path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`8d9b4879337c2ef46907d324186a24f867f610c6e38bcda382fa22709dbcaff4`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`96568f5492db410450f01220b75356715e717a818074c357515464533f92a320`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`ba37d5ba19262e5e3000ca39f0451f6450a21e3c9c44cbb3b7a2b23193280da7`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

계획은 `recheck-r4-plan.md`, 정확 입력은 `recheck-r4-evidence/inputs.json`·`probe-inputs.json`, 독립 delta·AST는 `delta.patch`·`static-review.json`, 실행·변이 첫 실패는 `result-audit.json`과 각 XML/phase/log에 있다. 원/정정 probe bytes는 `hand-probes/`, 판정에 필요한 합성 관측은 `retained-observations/`에 복사했다. 원 R1/R2/R3 봉인 자료·후보15·입력 불변 확인은 `final-check.json`, 신규 자료의 hash 결속은 `seal.json`이다.

미실행: 회귀2338·288 반복·전체 suite·coverage/wheel·실제3.11·원격CI·실장비/음성/모델/vault·native I/O hard timeout·모든 rollback/close 장애의 전수 검증. 이전2302/36을 이번 후보의 실행 수치로 옮기지 않았다. 원 R1~03 종결은 유지되지만 그 전체 증거를 새로 반복하지 않았다. 제품/시험/공유문서/배정표/Git 수정·다른 pane 조작·위임0. 본 보고는 원 결함 정정의 독립 재확인이고 최종 공개 승인이나 설계 전체 보장이 아니다.


## Product review R5 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R5 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 입력은 작성자 report `071a881b…`의 정확23(source19=runtime7+시험12, 문서4)이다. 원 U2P-R-01~04는 CLOSED를 유지한다. 특히 원 native-debt 반례2를 바이트 그대로 재실행해 PASS했고, 새89의 원 primary/cleanup·실 ACK 단언도 통과했다. 이전 보고·봉인·실패·MASKED·INVALID는 변경하지 않았다.

U2P-R-05 · **S2 OPEN — 기존 GS02의 현재 후보 재현**이다. 별도 결함을 중복해2건으로 세지 않는다. 영향 모듈 CRLF 실행의 `tests/integration/test_index_failure.py::test_external_corruption_is_read_once_during_unsettled_recording[GS02-F1-PCM-01]`이 원 `:451`의 stop 호출에서 `src/recoryn/app/recording.py:1007`의 `RecordingError('STOP_REQUIRES_ACTIVE_SESSION')`로 실패했다. setup/teardown은 PASS다. 원 R7은2트랙, 이번에는1트랙에서 같은 종료 실패 계열이 재현됐으며 원인이 같다고 단정하지 않는다.

실패한 합성 DB는 원본에 SQLite open을 하지 않고 DB 파일을 별도 복사한 뒤 readonly로 읽었다. 원 DB hash는 읽기 전후 동일했다. 상태는 **INTERRUPTED/v2/g3, catalog chunk0**, staging에는 audio PCM **192000바이트**가 있다. 파일 크기 존재만 확인했으며 accepted 전체의 byte 일치·완전 복구·전원 내구성을 입증한 것이 아니다. 원 사용자 DB나 실장비는 사용하지 않았다.

원 GS02 함수·env·입력/stop/PCM/오류 기대를 그대로 부르는 별도8행(tracks1/2×4)의 한정 재현 시도도 **7 PASS/1 FAIL**이었다. 실패한 repeat1/track1에서 투명 `_fail` 관찰은 첫 `ValidationError('Cannot verify writer deletion intent')`, 뒤의 `RecordingError('SEALER_FAILED')`를 기록했고, 저장된 첫 `_writer_error` 타입은 ValidationError였다. 마지막에는 같은 STOP_REQUIRES_ACTIVE_SESSION이었다. 이는 현재 입력에서 미재현 상태를 유지할 근거가 아니라 **재현됨/원인 미확정**으로 기록할 근거다. 관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다.

정적 연결은 `recording.py:199`의 첫 오류 보존·입력 차단, 소비자 `_loop`의 오류 처리·`_mark_interrupted`, `_seal_loop`(:794)에서 seal/등록 오류 후 중단·남은 writer abort, `stop`(:990)의 active-state 검사다. 이 경로는 INTERRUPTED·chunk0·종료 거부를 설명한다. capture의 삭제 검증에서 같은 문구로 합치는 여러 분기가 있어, 관찰된 메시지만으로 readonly SQLite 오류·names의 off-root 관측 경쟁 등 정확한 최초 분기를 확정하지 않는다. R7의 누락된 primary도 이번 것으로 발명하지 않는다.

최소 후속은 GS02를 S2 OPEN으로 두고 최초 예외의 traceback/cause와 실제 capture/receipt/version/stamp cut을 분기별로 보존하는 결정적 시험을 작성하는 것이다. 특히 `_writer_names`의 실제 off-root names 읽기 후 version/stamp 변경과 `_append_check`의 R 반환 cut을 구별할 필요가 있다. 옛 names 관측·실제 새 READY·옛 관측 반환을 barrier로 고정하고, **실제 target 삭제는 거부하되 무관 관리 검증 실패나 오래된 관측이 녹음을 중단시키지 않는** 손 oracle를 유지할 것을 권고한다. 특정 예외를 일괄 무시하거나 deadline·허용 손실·원 기대를 완화하지 않는다. 원인 정정과 같은 입력의 성공·부정 대조 전에는 전체 인수를 권고하지 않는다. 후보를 수정하지 않았다.

나머지 제품 정정에 대한 독립 의견은 다음과 같다.

|정정/결정|대조와 의견|
|---|---|
|`:memory:` 수명|JobStore가 native 연결1개를 유지하고 physical path coordinator를 만들지 않아 BASE 의미를 복원한다. 두 memory store의 독립성과 native 동작을 직접 확인했다.|
|시계·Job lock|재조정의 `_entry_clock`과 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. `_ensure_open`은 해당 진입에서 actual RLock 아래 관측됐고 본문의 재검사도 유지한다. 공개 예외/새 만료를 늘리지 않는다.|
|AM3P-01 `_stage_intent`|prepare I/O 앞 reserve와 publish 앞 D 소유를 구별한다. 생산 source의 `_publish_intent` 호출은 `_stage_intent`의1곳이고 publish 때 실제 loan/request를 확인했다. 단순 root mutex를 D 대신 쓰지 않는다.|
|names·append|names 열거를 root 밖에서 하고 version/stamp를 재검사한다. valid/current/unfenced capture index는 R0, 불명·fence·authority 무효 때 R fallback이라는 AM3 원칙은 타당하다. seal_phases는 BASE bytes 그대로이며 전체49행이 실행됐다. 다만 GS02의 실제 실패는 이 정상 계약 전체가 아직 닫히지 않았음을 보여준다.|
|오류 채널·receipt|FileNotFoundError 등 기존 ValueError/OSError 계열을 기존 ValidationError 채널로 복원하는 방향은 타당하다. capture-index stale과 관리 receipt 수명을 분리하고, 옛 cut은 version/epoch/stamp/receipt identity가 같은 경우에만 무효화한다. actual 새 READY를 만든 독립 손 대조에서 보존됐다.|
|AM2 F4→5|명시적 root 범위 변경이며 단순 시험 관측 적응이 아니다. Δ≤1.5·FIFO 식·r 무클램프는 유지한다. 추가 pending writer1, 마지막 payload≤16MiB·handle≤2는 선언/설계 상한으로 구별하며 RSS/OS peak 실측으로 세지 않는다. 정상 profile89 PASS가 모든 부하의 무손실 증명은 아니다.|
|R7-DEAD-01|미사용 private2 helper와 None arm 삭제를 확인했다. source/tests/scripts/packaging의 텍스트·AST 참조0, 남은 호출은 observation을 공급한다. BASE DDL literal은 그대로다. 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달을 구별하는 결정이 타당하다.|

AM3·AM4 외부4파일은 BASE의 test 함수·parameter decorator·ID가 모두 동일했다. blocked_reason은 private actor를 실제 D 예약에 맞추고 pending token을 관측한다. publication4행은 실제 rival D pending→grant 뒤 BEGIN을 보며 원 OLD/NEW/CAS 단언을 유지한다. track_health는 실제 health CAS 접점으로 barrier를 옮기고 Path.iterdir/os.scandir/os.listdir의 실제 outside 양성·inside0 감시를 보존한다. deletion_history_authority는 UI의 실제 비동기 close ACK를 bounded wait하고 단언하며, 입력/기능 기대/START census나 UI source를 바꾸지 않는다. source19 밖 시험을 추가 수정하지 않았다.

소유 시험의 추가 subtrace는 formal89/ID를 늘리지 않았다. 표본의 실제 post-COMMIT fence, native rollback 거부 뒤 primary·reopen row, valid health CAS8행의 저장 version/event 보존, 잘못된 receipt SQL0 등의 단언은 줄 통과만을 위한 호출보다 강하다. 모든 새 helper를 독립 완전 명세로 승인한 것은 아니다. FIX3-OBS01의 INTERRUPTED/v2는 BASE 전이 근거이고, R8HAND01은 일관되지 않은 event/track epoch의 선행 검증을 구별한다. R9HAND02는 BASE와 동일한 `domain/capture_health.py:133`의 EXACT_SOURCE 규칙에 따라 **21−10=11≠lost10**이라 CAS 전에 HEALTH_UNREADABLE이다. end와 lost를 함께 바꾼 별도 유효8행이 CAS StateConflict를 확인하므로 두 경계를 혼동하지 않는다. 제품 반환값으로 기대를 역생성하지 않았다.

직접 실행 결과는 다음과 같다. 시간은 부모 wall 초다. 모든 XML은 완결, 고유 node/선택 일치, ERROR/SKIP0이며 setup/teardown PASS다. 각 선택은 자동 retry 없이 한 번이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손6+원 native-debt2|8|8|0|4.027|
|신규89 LF|89|89|0|97.385|
|신규89 CRLF|89|89|0|97.709|
|지정 영향13모듈 CRLF|4385|4384|1|709.679|
|GS02 한정 반복8|8|7|1|63.410|

정적3은 새 cache에서 모두 exit0(Ruff/format/mypy 0.296/0.166/5.430초)였다. 영향 모듈은 다음과 같고 누락/추가0이다.

|모듈|실행수|
|---|---:|
|`tests/integration/test_blocked_reason_flow.py`|357|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_job_publication.py`|3|
|`tests/integration/test_seal_mutex.py`|102|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_job_case_space.py`|1433|
|`tests/property/test_publication_case_space.py`|637|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_jobs.py`|79|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, child는 physical base interpreter 직접 spawn으로 PPID 단일 hop을 확인했다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 BASE archive+정확23 overlay 사본 src였다. LF/CRLF raw를 따로 고정하고 사후 전 파일 raw 동일을 확인했다. `-I -B`, offscreen, no:cacheprovider, ResourceWarning error, offline guard를 유지했다. 모든 cache/TEMP/basetemp는 `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/` 아래이며 공유 Git 쓰기0이다.

변이는 최대6으로 마쳤다. 각각 새 사본·단일 연속 span, 무관 L01 control→손 target 순서, forward/reverse raw 복구·예측 SHA 일치다. control6 PASS, target6 call FAIL이다. 6 KILLED, MASKED/감사만 검출/SURVIVED/INVALID는0이다. 실제 검출 형태를 구별한다.

|변이|첫 실제 실패|분류/한계|
|---|---|---|
|M01 Job 초기 `_ensure_open` lock 밖|손 `test_review_guards.py:14`, JOB_ENSURE_OPEN_REQUIRES_LOCK|runtime lock 불변식 KILLED. 이것만으로 모든 close 경쟁을 증명하지 않음|
|M02 memory를 physical owner로 결속|memory 정상 생성 call에서 WinError123 OSError, pathlib stat|KILLED: 유효 memory 입력의 constructor 실패. setup/import/선택 오류나 assertion kill로 오표기0|
|M03 정상 append index를 R fallback으로|손 :41, NORMAL_APPEND_ZERO_SQLITE_READ_CONNECTIONS|실제 R1 대 기대0, KILLED|
|M04 capture stale에서 authority 전역무효화|손 :50, CAPTURE_STALE_IS_NOT_MANAGEMENT_REVOCATION|실제 receipt/epoch/valid 보존 불일치, KILLED|
|M05 old-cut 동일 비교 제거|손 :60, OLD_OBSERVATION_CANNOT_CANCEL_NEW_READY|실제 새 READY receipt를 취소, KILLED|
|M06 stage publish의 write 예약 생략|손 :68, INTENT_PUBLISH_REQUIRES_REAL_D_RESERVATION|actual current loan=None, KILLED|

변이의 성공은 정상 후보 GS02 실패를 덮지 않는다. 원 R3/R4의 MASKED/INVALID를 바꾸거나 같은 숫자로 합산하지 않았다.

고정 입력 raw SHA256은 다음과 같다. read-snapshots는 읽은 당시의 원문을 보존한다.

- `build/g04-f3-hold-u2-implementation/report.md`: `071a881b14f9e87b8db52917f5245f2a3eacf3407f68c47132e93e8a17e49a36`
- `build/g04-f3-hold-u2-implementation/seal.json`: `0acdd3926972b843693292a52c8b3b81251f034d0b4f62923961557a2cf8e931`
- `build/g04-f3-hold-u2-implementation/final.json`: `9045c29544e6f74d29da966c31fa52a2b9e7bb2cf1f52d4192b423f5f1110f10`
- `build/g04-f3-hold-u2-scope/amendment-am2.json`: `bc49535cecc22c84ca1ee49112f44c2113c19c69880387e0b54ed15326adcb44`
- `build/g04-f3-hold-u2-scope/amendment-am3.json`: `61f38e0b2cf706ee33b5ccd934ae32f98bc90d095ae25e12b598cfb9cf9e8886`
- `build/g04-f3-hold-u2-scope/amendment-am4.json`: `e6564d4825226cdd4d8455940ce44bc9b7c7b7512565c75cc16fd971f5b7316d`
- `build/g04-f3-hold-u2-scope/decision-r7-dead-01.json`: `ecf079c4eb05ff6179413fcf1beab4709a3c90d9d1abba99f267370fd4cf1b4a`
- `build/g04-f3-hold-u2-product-review/recheck-r4.md`: `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`
- `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/seal.json`: `56241fd7c1a3d29b19d64490f7913a64b83308f4fc5842677e8f48ee69bc6d50`
- `build/g04-f3-hold-u2-qa/report-r1.md`: `2878875155f57a3b5b91ae84f8046973e29055aec19aa06d61735be704f16f28`

|source19 상대 path|raw=LF SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`80bcf8299e435a134b44e9363ae6699a41757423a762fcf6afb2a560f6b83559`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`79914279e89fa023b3876bf5a70609b53e48ca3f9a83adaa4209e0c941dd47e3`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`884f27e5a2b2b09c1d8a3eeaafb6cb7ae243cd2b28f7618ab6970fe6caaf45b0`|
|`tests/integration/test_management_commit_isolation.py`|`48567baa2cc3760c681c37b74dd194018e2312be7947204188443776ebefc837`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`16c635bc5aad9af9972f0629cc7af61fd85b2fc813f6f7a6511ff6d930db9dd1`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|
|`tests/integration/test_blocked_reason_flow.py`|`6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3`|
|`tests/property/test_publication_case_space.py`|`ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39`|
|`tests/integration/test_track_health.py`|`37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc`|
|`tests/integration/test_deletion_history_authority.py`|`3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad`|

정확23의 문서4는 입력 hash를 고정했지만 이번 제품 검토에서 그 의미를 최종 승인하지 않는다. 작성자 전체31328/coverage7/wheel/QA tree ce7488d의 성공은 읽기 증거다. 이를 내 독립 전체 성공으로 옮기지 않았다. 내4385에서 발생한 FAIL을 작성자 전체 PASS로 소거할 수 없다.

실행/첫 실패/출처는 `recheck-r5-evidence/result-audit.json`·각 XML/phases/log, GS02 원자료는 `gs02-first-failure-forensic/result.json`·`gs02-attempt8/`·`retained-observations/`에 있다. source/계약/손 검토는 `static-review.json`, `hand-scope-audit.json`, `external4-BASE.patch`, `fix5-to-final.patch`, root 판정 snapshot에 남겼다. 입력·원1~4 봉인 보존과 신규 자료는 `final-check.json`·`seal.json`으로 결속한다.

미실시: 전체 suite 재실행, coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault/서비스, GS02 최초 내부 분기의 결정적 재현·수정 후 종결, recovery로 accepted PCM 전량 복구 입증. root/p9 QA-R2는 별도이며 이번 S2 OPEN을 먼저 다뤄야 한다. 공유 source/tests/docs/배정표/원 후보/Git 수정, 다른 pane 조작·위임0, 자기 최종 승인0이다.


## Product review R6 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R6 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, FIX-R11 정확23(source19+문서4), 작성자 report `10a74d7c…`를 고정했다. 후보·공유 source/tests/docs/배정표/Git·원 보고를 고치지 않았다. 작성자 전체 성공은 읽기 증거이며 최종 통합·공개 승인은 root 소관이다.

U2P-R-01~04는 CLOSED를 유지한다. 원 native-debt probe2도 바이트 그대로 재실행해 PASS했다. **U2P-R-05의 stale names→writer 중단 원인 정정은 확인**했다. 실제 directory mtime 경쟁을 만든 손 대조가 진행됐고, 원 GS0224회에서 `_fail` 호출·`_writer_error`가0이었다. 다만 GS02 원 프로그램 전체 수락은 아래 새 조회 실패 때문에 종결할 수 없다. 기존 실패·원본·이력·MASKED/INVALID는 그대로 보존한다.

U2P-R-06 · **S2 OPEN — GS02 tick의 비등록 조회 거부와 원 시험 계약 불일치.** 원 harness/관찰자를 CRLF bytes 그대로 새 사본3개에서 실행했다. 첫8과 둘째8은 PASS, 셋째8은7 PASS/1 FAIL이었다. 실패는 `test_review_gs02.py::test_review_gs02_repeat[GS02-owned-0-2]`(3번째 사본, repeat0,2트랙), 원 `tests/integration/test_index_failure.py:445`의 `not thread.is_alive() and errors == []`다. 실제 오류 목록은 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`1개였다. setup/teardown은 PASS다.

tick에서 `_journal_prefetch`/관리 consume 뒤 `library.chunks('rec')`를 호출한다. shared `consume`은 StateConflict를 잡아 DELETED로 반환하므로 그 지점이 원인이면 tick의 첫 비교는 AssertionError가 된다. 관측된 **StateConflict는 뒤의 chunks 호출에서 나온 것**으로 소스상 구별된다. 내부의 정확한 raise 지점/fence·gate 상태는 이 원 harness가 저장하지 않아 미확정이다. 이는 이전 writer ValidationError·SEALER_FAILED·stop 거부와 다른 cut이며, 새 RetryWriteObservation의 공개 유출로 오표기하지 않는다.

이 행의 관찰에는 `_fail`0, `_writer_error=None`, `storage_failed=False`가 남았다. stop·PCM 검증에 도달하기 전에 조회 단언이 실패했으므로 해당 행의 FINALIZED/전량 PCM/3ACK를 성공으로 계산하지 않는다. 다른23행의 성공으로1 FAIL을 소거하지 않았다. 그 뒤 별도 영향3068은 모두 PASS였지만 이 반복 실패를 재시도해 통과시킨 근거로 사용하지 않는다.

최소 후속은 chunks 진입의 동일 오류 traceback/cause·purpose·target fence stamp·실제 S/H/K/owner/ACK 상태를 한정 관찰해 원인을 고정하는 것이다. 소스 경로는 `library.py:2454`의 chunks→`_sql_section`→get_session/_live이며 target 재조정·허용된 경합 거부 등 여러 지점에서 같은 공용 code를 낼 수 있다. **정당한 일시 거부라서 원 시험의 내부 가정이 틀린 것인지, 원 GS02의 healthy lookup 계약을 깨는 제품 동작인지 root 판정이 필요**하다. 전자여도 기대 적응은 계약 결정/별도 배정 뒤 해야 한다. 조회 오류를 무조건 무시하거나 fence를 건너뛰고 성공을 주거나 deadline을 늘리는 정정은 권고하지 않는다. 이번에는 제품·입력·손 기대를 바꾸지 않았다. S2 한 건으로 추적하고 GS02 전체 인수는 보류한다.

원칙별 독립 대조는 다음과 같다.

|경계|실제 확인|
|---|---|
|capture 상한/target fallback|실제 `_list_journal` 반환 뒤 directory mtime를1ms씩 바꿨다. clear/무관 malformed body는 최대3 names 뒤 actual target R로 진행하고 continuation도 통과했다. 10ms가 먼저 끝나면 names가3보다 적을 수 있다. 새 receipt/epoch 갱신0.|
|삭제·손상·hint|실제 committed target 삭제 row, target journal entry는 거부했다. unknown `.tmp-*`, 손상 generation row는 ValidationError로 거부했다. hint는 names-only negative이고 다른 session body를 열거나 positive authority를 만들지 않는다.|
|register 단일 deadline|admission churn과 최종 guard churn 성공 시 actual chunk1/INSERT1/guard1이었다. body를 재실행하지 않았다. deadline은 실제 clock 출발값에서5초 원 예산, 첫 관측 중6초를 넘겨 permit OperationalError/code5/origin=permit, chunk0/INSERT0을 확인했다. native BUSY 실측이라고 세지 않는다.|
|최종 guard와 child|guard의 target 확인 중 실제 parent transaction·tx_depth1·같은 parent object와 native debt가 유지됐다. 별도 child는 committed7을 읽고 parent의 pending8을 보지 않았다. parent 복원 뒤8을 읽고 COMMIT 후 독립 연결에서8을 확인했다.|
|child 오류·close|실제 child의 없는 table OperationalError가 같은 객체로 전파됐고 parent/active/debt를 복원했다. 열린 child barrier에서 owner CLOSING·active1·close 미완료를 확인한 뒤 반환 후 실제 CLOSED/active0으로 끝났다. 일반 mismatched nested-lane 거부를 없애지 않았다.|
|root·권위·비등록|target SQL helper는 root 밖에서 실행된다. 관리/health/read의 처리와 register/read kind를 명시 분기하고 purpose 문자열로 추론하지 않는다. 관리의 기존 names-publication 거부 기대도 신규89에서 유지됐다. 단 위 R06 때문에 모든 비등록 조회 동작이 수락됐다고 주장하지 않는다.|

capture의 총3회/10ms budget은 fence 소유이고 read helper가 내부3배 retry를 보태지 않는다. register는 admission/final guard×각2 read cut=4 cut, cut마다≤3회/10ms이고 같은 원 deadline을 추가 상한으로 쓴다. OS/native I/O 자체나 names hint의 directory 규모 비용을 hard realtime 상한으로 세지 않는다. target proof는 provider/해당 entry/해당 RAM negative cut을 묶고 다른 session stamp/global epoch를 전체 권위로 사용하지 않는다. positive history receipt와 저장·복원 가능한 운영 권위를 발급하지 않는다.

45개 호출점의 파일·행·caller/callee가 실제 AST와 모두 일치했다. 이 대조는 해당 표의 구문 결속이며 모든 미래 callback/예외 interleaving의 완전 증명은 아니다. source는 R9 대비 runtime3(_coordination/_library_db/library)+lane 시험에 집중됐다. public register/등록 body/최종 guard·기존 transaction/debt cleanup의 핵심 메서드와 BASE DDL literal은 AST/값 동일을 확인했다. 기존 formal parameter/ID·89 분모와 src의 ambient sys.exc_info/sys.exception0도 유지됐다.

실행 결과(각 사본 선택1회, 자동 retry0, 부모 wall 초):

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손12+원 native-debt2|14|14|0|4.628|
|원 GS02 첫8|8|8|0|67.924|
|원 GS02 둘째8|8|8|0|65.249|
|원 GS02 셋째8|8|7|1|62.069|
|신규89 LF|89|89|0|98.614|
|신규89 CRLF|89|89|0|99.926|
|지정 영향14모듈 CRLF|3068|3068|0|384.103|

모든 XML은 완결·node 중복0·고정 선택 일치, setup/teardown PASS, ERROR/SKIP0이다. GS02는8개의 같은 입력을3사본에서 실행한24회이며 새로운 semantic24행 분모가 아니다. 전체 pipeline launcher exit0은 증거 생성 완료이고, 각 process/XML의 FAIL을 PASS로 바꾸지 않는다. 정적3은 새 cache에서 exit0(Ruff/format/mypy 0.280/0.172/5.450초)이다.

|영향 모듈|실행수|
|---|---:|
|`tests/integration/test_append_durability_crash.py`|120|
|`tests/integration/test_append_fencing.py`|173|
|`tests/integration/test_commit_publish_races.py`|25|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_management_commit_isolation.py`|27|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_append_durability_model.py`|860|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_append_durability.py`|52|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_library_db_lanes.py`|37|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, physical interpreter direct spawn/PPID 단일 hop, 실제 cwd/rootdir/설정/PYTHONPATH·recoryn import는 각 사본 src였다. raw BASE archive469+정확23 overlay, Python만 CRLF 변환·원 -text bytes 보존, 전체 선언 파일 raw 사후 동일을 확인했다. 원 GS02 harness의 실제 CRLF bytes는 R5 파일과3사본 모두 같다. no:cacheprovider/-I/-B/offscreen/ResourceWarning error/offline guard를 유지했고 cache/TEMP/basetemp는 `recheck-r6-evidence/` 안이다. 공유 Git/원 후보 쓰기0이다.

변이는 최대5에서 멈췄다. 단일 연속 span/새 사본/control L01→target 순서, 정역 patch의 원 raw 완전 복구·예측 mutant SHA 일치를 확인했다. control5 PASS다. **4 KILLED/1 MASKED, SURVIVED·INVALID·감사만 검출0**이며 KILLED의 구체 목표를 구별한다.

|변이|실제 결과|분류|
|---|---|---|
|M01 stale names를 ValidationError로 복귀|capture clear 진행 oracle가 actual ValidationError로 실패(`test_review_r6.py:55`)|KILLED|
|M02 stale-exception 경로의 재관측 상한 제거|names4가 실제 도달해 CAPTURE_NAMES_BOUND_MAX3 실패, 뒤의 positive 실패(:55)|KILLED, hang/timeout 검출로 세지 않음|
|M03 target verdict의 journal entry 무시|실제 target entry가 있는데 fence body가 진입, ACTUAL_TARGET_OR_CORRUPTION_MUST_REFUSE(:58)|KILLED|
|M04 외부 register permit adapter를 private Retry로 교체|control/target 모두PASS. 내부 `_register_chunk`(:2405) adapter가 먼저 OperationalError/code5/origin=permit로 정규화|MASKED, 바꾼 외부 branch 미도달. 외부 adapter 감도/kill 미입증|
|M05 child 반환 parent 복원 삭제|실제 current=None 대 원 parent 불일치, CHILD_MUST_RESTORE_EXACT_REAL_PARENT(:134)|KILLED|

M05의 test-finally는 원 assertion FAIL을 남긴 뒤 실제 원 parent object를 cleanup에만 복원해 고아 loan/timeout이 원 실패를 가리지 않게 했다. 정상 실행에 fake TLS/view/권위를 주입한 것이 아니며 mutant를 성공으로 고친 것도 아니다. M04를 독립 보호에 가린 것으로 보존하고 추가 site·수정 mutant를 실행하지 않았다.

고정 입력 raw SHA256은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `10a74d7c362483cd76650d286bf2870600103a196f5e87674af7db59513e001e`
- `build/g04-f3-hold-u2-implementation/seal.json`: `ddac1adad7efe1b880ddb6c3b45c14c86b30f99e298de89b4a4522618685024c`
- `build/g04-f3-hold-u2-implementation/final.json`: `645654813d9e55213d927e266f5d6b123e0d5b03594e30edc81ba37b3f5d638e`
- `build/g04-f3-hold-u2-implementation/fix-r11/spec-exact23-final-r2.json`: `0ee2a8a30dc8c33b067fb14ef8e1bacdbee3e15e9d451992f90e425b21b1a50e`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.md`: `7ee1e771636d2556bb294ab10bce54dd28d927cebf02e07d1a5a36f08ad287f9`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.json`: `b779983bfbc61b4eb38245516a3fbdc5be96a0f46cdd28bb9f43d5d132f70f40`
- `build/g04-f3-hold-u2-implementation/fix-r11/plan-clarifications.md`: `a646458b9f01adb331a8f2d73c06edab1a80ec3efcb6eb701a9023f139527e3e`
- `build/g04-f3-hold-u2-product-review/recheck-r5.md`: `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a`
- `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/seal.json`: `aa0c5483a5e85aabaea7c5f7cea099ad85c8081e5f60adb6b99d635bd775ffee`

|R11 핵심 변경 후보|raw=LF SHA256|
|---|---|
|`src/recoryn/storage/_coordination.py`|`cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003`|
|`src/recoryn/storage/_library_db.py`|`b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67`|
|`src/recoryn/storage/library.py`|`a6e05842c4c7f2e66b03dc630a997526507dfd721649609926d1862efdabbec3`|
|`tests/unit/test_library_db_lanes.py`|`bbaa6a4df2a8075e9f6334dc9a574f4e7ecc95978eb2767016a927ca2a7408b7`|

정확23 전체 hash/path는 `recheck-r6-evidence/inputs.json`, 실행 입력/원 GS02 bytes 결속은 `execution-pins.json`·각 spec/newline-map, 결과/첫 실패는 `result-audit.json`·각 XML/phases/log다. `residual-analysis.json`은 R06의 source상 deduction과 미확정 지점을 구별한다. 호출점/AST·원 판정은 `static-review.json`·`root-verdict-snapshot.json`, 원 자료·후보 불변과 관측 사본은 `final-check.json`·`retained-observations/`, 신규 봉인은 `seal.json`에 있다. build 경로는 버전 문서로 존재하는 링크라고 표시하지 않았다.

미실행: 전체 suite/coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault, 비협조 외부 actor의 무제한 변경·I/O hard deadline, R06의 내부 raise 지점 결정적 추적과 수정 후 종결, 모든 관리 API의 churn 중 성공. 작성자 전체31326 PASS/skip2와 coverage7/wheel은 읽기 감사 자료이며 내 전체 성공으로 옮기지 않았다. 문서4는 hash 고정만 했고 의미·최종 공개를 자기 승인하지 않는다. root/p9 QA-R2와 최종 인수 전에 R06의 제품/시험 계약을 판정해야 한다.


## Product review R7 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 2 / S3 3. U2P-R-06은 CLOSED(재확인).**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R7 비작성자 재확인이다. 검토자 rcy-claude-pb(w5:pB)는 **같은 pane, 다른 세션**이다. 이전 pB(Codex)의 산출물을 작성한 세션이 아니며 R12~R15 작성자(root rcy-claude04)와도 다른 세션이다. 작성자와 검토자가 모두 Claude이므로 이 검토는 **D06 예외**이고, 인간 전문가나 실장비 검증을 대체하지 않는다. D07에 따라 하위 에이전트 2개(perf, test-adapt)를 이 세션의 일부로 썼다. 그 결론은 내가 산출물로 확인한 것만 넣었고, 확인하지 못한 것은 추정으로 표시했다. 자기 결과를 최종 승인하지 않으며 최종 인수·공개는 root 소관이다.

## 고정 입력

BASE `cf1e561`이다. 대상은 정확 23개이고, spec은 `fix-r15/spec-exact23-r15.json`(`c154fca8…`)이다. 23개 출처 bytes는 모두 spec의 LF hash와 일치했다. `base.tar`의 469개 member는 `git ls-tree -r cf1e561`의 blob과 누락·추가·불일치 없이 같았다. 판정 R12-ACK01 `460dd1b7…`, R13HAND01 `986ef0c0…`, 작성자 보고 R12 `0c25954c…`·R13 `e2594b7b…`·R14 `f5351779…`·R15 `63b7af5f…`, 직전 `recheck-r6.md` `381ee677…`도 고정했다. 전체 hash는 `recheck-r7-evidence/inputs.json`에 있다.

R11→R15 사이 제품 변경은 직접 diff로 확인했다. 바뀐 파일은 `src/recoryn/storage/library.py` 하나뿐이고(`a6e05842…`→`c04e5ce0…`), R13→R15 제품 diff는 0이다. 다른 runtime 6개는 R11과 bytes가 같다. diff는 `recheck-r7-evidence/diffs/`에 있다.

## 판정 요약

|ID|심각도|상태|요지|
|---|---|---|---|
|U2P-R-06|S2|**CLOSED(재확인)**|원 GS02 harness를 새 CRLF 사본 3개에서 24행 실행해 모두 PASS했다. GS02 tick의 chunks가 fence 상태에서 query-only proof로 committed 값을 읽는다|
|U2P-R-07|**S2**|OPEN|capture scope 안의 최상위 get_session/chunks가 더 이상 capture 문맥으로 재조정하지 않는다. R11 대비 동작이 바뀌었고(성공→거부), ACK01의 "Capture paths unchanged"와 어긋난다|
|U2P-R-08|S3|OPEN|일반 조회가 거부된 직후 fence가 지워지면 두 번째 proof가 None을 돌려주고 원 거부를 다시 던진다. committed 상태이고 fence도 없는데 조회가 실패한다(R11 대비 회귀는 아님)|
|U2P-R-09|S3|OPEN|같은 committed 상태에서 fence 유무에 따라 공개 오류 literal이 2곳 다르다. R15 손 oracle #8·#10은 fence 쪽 literal을 기대값으로 고정했다|
|U2P-R-10|S3|OPEN|시험 충분성 공백이다. M05가 생존했고, R15 부분 경로 일부(1·5·6a·7·8)는 분기를 판별하지 못하며, #10의 복원이 불완전하다|
|U2P-PERF-01|**S2**|OPEN|정확성 결함은 아니지만 U2가 들여온 사용자 관측 성능 회귀다. 세션 수에 비례하는 GUI 목록 경로와 5 s 감사가 10~70배 느려지고, 8,000 세션에서는 영수증(30 s) 만료로 `list_sessions`가 실패해 UI에 빈 목록이 뜬다. 후속 단위가 필요하다. 지원 규모에 따라 S1로 올릴 수 있다|

U2P-R-01~05는 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## (1) R12/R13 제품 변경 검토

**구조.** R12는 `_reconcile_entry_target`에 경합 재시도를 넣었다. 재시도 대상은 root 또는 S의 try 획득 실패로 표시된 attempt뿐이고, 1 s 안에서 최대 1000회, 1 ms 간격으로 root 밖에서 한다. R13은 `_query_only_read`/`_query_only_cut`을 추가했다. get_session·chunks·sessions_page(list_sessions 포함)에 붙어서, fence가 있으면 별도 readonly R snapshot(`readonly_snapshot`)으로 committed 값을 읽는다. 이 경로는 fence를 지우거나 ACK를 만들지 않는다. 같은 세 조회의 일반 경로는 `_sql_section(query_only=True)`로 진입 재조정을 건너뛴다.

|조항|코드 근거|독립 확인|
|---|---|---|
|ACK01 값은 R committed snapshot에서만|`_query_only_read`가 반환하는 session row·descriptors·page rows는 모두 `readonly_snapshot()` loan transaction에서 읽은 값이다. 결과 타입 `_QueryOnlyResult`의 사용처는 세 공개 조회뿐이다(grep)|C probe(sanity): 외부 연결에 미commit PAUSED/v2를 열어 둔 채 fence 상태로 읽으면 RECORDING/1, stamp 유지|
|ACK01 owner/run/instance/epoch·삭제·stamp 전후 동일, 아니면 1 s 재시도 뒤 원 거부|`_QueryOnlyCut`(owner, instance, epoch, history_version, stamps, controllers=(registration, controller, run))을 R 읽기 전후로 비교한다. owner나 instance가 바뀌면 HISTORY_UNAVAILABLE로 즉시 거부하므로 조항보다 엄격하다. 그 밖의 변화는 재시도하고, 기한이 지나면 `SESSION_OPERATION_IN_PROGRESS`|Q1: 1회 stamp 변경 뒤 R cut 2번째에 성공하고 stamp는 새 값(2)을 유지(session/chunks/page). Q2: 매 cut마다 변경하면 1.002 s·116 cut 뒤 원 거부, committed RECORDING/1 불변|
|ACK01 ACK 위조·쓰기 fence 우회 없음|`_query_only_cut`은 ACK를 읽기만 하고 False도 그대로 둔다. proof가 write/control에 공급되는 경로가 없다. `_query_only_eligible`은 root, loan, bound, capture scope, sql_capture, owner local 안에서는 proof를 막는다|S probe와 M01/M03 kill(아래)|
|ACK01 capture 경로 불변|`_sql_section`은 capture scope나 sql_capture가 있으면 `retry_contention=False`로 원 단회 재조정을 유지한다. **다만 query_only 세 조회는 capture scope 안에서도 재조정을 건너뛴다** → U2P-R-07|capture-r15/capture-r11lib 차등|
|HAND01 (1) 읽기 뒤 stamp 유지|성공 경로에 `_sql_fenced` 변경이 없다|D probe 7상태×4조회 모두 stamp 전후 동일|
|HAND01 (2) stamp 0은 엄격 재조정 뒤에만|`_reconcile_sql_target` 끝의 `discard_when(session_id, fence_stamp)`만 fence를 지운다|S: 공개 `transition` 재시도 뒤 stamp 0, PAUSED/2 committed|
|HAND01 (3) 옛 snapshot은 새 fence를 지우지 못함|첫 root cut에서 `fence_stamp`를 읽고, R 읽기 뒤 두 번째 root cut에서 같은 stamp일 때만 지운다. `_TargetFences.add`는 전역 serial을 증가시키므로 새 fence의 stamp는 항상 더 크다|S: 엄격 R 읽기 직후 새 fence(2)를 발행하면 공개 `transition`은 `SESSION_OPERATION_IN_PROGRESS`로 거부되고 fence 2 유지, committed RECORDING/1 불변. M03(현재 stamp로 삭제)은 작성자 P10과 S가 모두 잡음|

S probe는 공개 쓰기 메서드를 거쳐 이 불변식을 관측한다. 작성자 P10은 사적 `_reconcile_entry_target(…, retry_contention=True)`를 직접 부르므로(TA-05), S가 공개 경로 결속을 보완한다.

**R12 재시도의 안전성.** 재시도는 경합 표시가 있는 `SESSION_OPERATION_IN_PROGRESS`에만 한다. 매 attempt마다 ACK, 권한, 삭제, stamp를 처음부터 다시 검사하므로 재시도가 엄격 판정을 완화하지 않는다. 비용은 지연뿐이다(최대 1 s). capture scope와 sql_capture에서는 재시도하지 않는다. 다만 이 분기를 지키는 시험 kill 근거가 없다(M05, U2P-R-10).

**삭제 판정 동치.** proof의 `.tmp-` 이름 검사, journal entry 존재, DB 삭제 행, reserved/known 검사는 BASE `_live`→`_writer_intent`와 같은 사실을 본다. D probe에서 db_row_only, journal_tmp, public_deleted, missing 상태의 결과가 fence 유무와 관계없이 같았다. 단 `_live`가 실패할 때 하는 `_invalidate_same_history_observation`을 proof는 하지 않는다. 이후 엄격 경로가 같은 오류를 만나 무효화하므로 안전성 영향은 찾지 못했다(관찰만 기록).

**controller 즉시 거부 조건.** `_query_only_cut`은 등록 controller가 `_live_owners`와 맞지 않거나 상태 tuple이 잘못되면 즉시 거부한다. `register_capture_controller`는 `_live_owners`를 먼저 넣고, 두 표 모두 살아 있는 객체를 지우지 않는다. `capture_control_state()[0]`은 항상 str이다(`recording.py:100, 331`). 따라서 이 조건이 정상 녹음 중에 우연히 성립할 경로는 찾지 못했다.

### U2P-R-07 · S2 OPEN — capture scope 안의 최상위 조회가 재조정을 잃음

R11의 get_session/chunks는 일반 `_sql_section` 진입에서 `_reconcile_entry_target`을 불렀다. capture scope가 있으면 그 문맥(실제 drained ACK)으로 fence를 정리한 뒤 읽었다. R15에서는 두 조건이 겹친다. `_query_only_eligible()`은 capture scope에서 False이므로(`library.py:1833`) proof를 쓰지 않는다. `_sql_section(query_only=True)`는 capture scope와 무관하게 진입 재조정을 건너뛴다(`library.py:5812–5832`). 결과적으로 이 위치의 조회는 proof도 재조정도 없이 `_live`에서 fence를 만나 거부된다.

같은 probe bytes(`probes/test_review_r7_capture.py`)를 R15 사본과 R11 library 사본(library.py만 R11 `a6e05842…`로 교체)에서 실행했다. 설정: 등록된 drained controller, capture scope 진입 뒤 새 fence 발행.

|조회|R15|R11 library|
|---|---|---|
|capture scope 안 get_session|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`, stamp 1 유지|RECORDING/1, stamp 0|
|capture scope 안 chunks|같은 거부|`[]`, stamp 0|
|`recover_session(capture_control=ctx)`, 엄격 section 직후 새 fence|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`|성공(previous RECORDING → INTERRUPTED)|

실제 호출 위치는 `_recover_session`의 엄격 section 뒤 `get_session`(4315)과 `chunks`(4334)다. `RecordingService` stop 경로는 `recover_session(capture_control=…)`의 예외를 잡아 `DEFERRED`로 처리한다. 그래서 원본 손실은 없고, fail-closed 거부와 복구 지연으로 나타난다. 전제 조건(scope 재조정 뒤 새 fence 발행)이 좁아서 자연 발생 재현은 관측하지 못했다. 그래도 R11 대비 결정적인 동작 변경이고 root 판정 조건에 어긋나므로 S2로 둔다.

수정 제안(제품은 고치지 않음): `_sql_section`이 진입 재조정을 건너뛰는 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힌다. 그러면 capture scope 안에서는 R11과 같은 원 단회 capture 재조정이 유지된다. 또는 root가 이 거부를 계약 변경으로 받아들이고 문서와 시험에 명시한다.

### U2P-R-08 · S3 OPEN — 두 번째 proof의 fence 소멸 창

get_session/chunks의 순서는 proof(None) → 일반 조회 → `StateConflict` → proof다. 두 번째 proof 시점에 fence가 이미 지워져 있으면 None이 되고, 원 거부를 그대로 다시 던진다(`library.py:2196–2199, 2807–2809`). 결정적 순서 probe(`probes/test_review_r7_race.py`)로 재현했다: 일반 조회 직전에 fence 발행 → `_live` 거부 → 같은 stamp를 `discard_when`으로 정리 → 두 번째 proof. 결정 시점의 세션은 committed RECORDING/1이고 fence가 없는데 get_session과 chunks 모두 `SESSION_OPERATION_IN_PROGRESS`였다. 같은 Library에서 바로 다시 조회하면 성공한다. R11에도 같은 순서의 거부가 있으므로 회귀는 아니다. 다만 GS02 healthy lookup 계약의 남은 틈이다. 제안: 두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회를 한 번 더 한다.

### U2P-R-09 · S3 OPEN — fence 유무에 따른 공개 오류 literal 차이

D 차등 probe(`probes/test_review_r7.py`, LF·CRLF 동일)는 같은 committed 상태의 두 Library에서 fence 없음과 명시 fence 있음을 비교했다. 7상태 중 5상태는 4조회 모두 같았다. 두 상태가 다르다.

|상태|조회|fence 없음|fence 있음|
|---|---|---|---|
|`PRAGMA user_version=2`|get_session, chunks|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported library schema`|
|deleted_sessions 손상 status|sessions_page, list_sessions|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported deletion status`|

두 경우 모두 fail-closed이고 stamp는 유지된다. 그러나 R13 보고의 "손상 행의 기존 공개 오류 literal 유지" 주장과 맞지 않는다. R15 손 oracle #8과 #10은 fence 쪽 literal을 기대값으로 고정했다. #8의 literal은 proof 내부 schema 검사(1934–1935, 기본 설정에서 도달 불가)가 아니라 R lane 열기의 `DATABASE_VERSION_INVALID`→`_raise_sql_failure` 매핑에서 나온다(TA-02. 작성자 coverage 3회 모두 1935 MISS를 직접 확인). 제안: proof의 공개 오류를 일반 경로 literal로 정규화한다. #8·#10의 기대 변경은 root 판정 뒤에만 한다.

## (2) U2P-R-06 종결 확인

원 GS02 harness는 canonical `c2cb6ee1…`를 CRLF로 바꾼 것이고, 실제 bytes는 `7f23da58…`로 r6 execution-pins와 같다. 이것을 정확 23 CRLF 새 사본 3개에서 사본마다 8행씩 1회 실행했다(자동 retry 0).

|사본|수집|PASS|FAIL|부모 wall(s)|
|---|---:|---:|---:|---:|
|gs02-eight-1|8|8|0|123.709|
|gs02-eight-2|8|8|0|97.144|
|gs02-eight-3|8|8|0|104.123|

24행 관찰 JSON 모두 `error=None`, `_fail` 0, `writer_error=None`, `storage_failed=False`였다(`retained-observations/`). r6 실패의 원인 지점은 활성 녹음 중 fence 상태에서 chunks 진입 재조정이 drained ACK를 요구한 것이었다(R12 진단). 지금은 그 지점이 query-only proof로 committed 값을 읽는다. 따라서 **U2P-R-06을 CLOSED(재확인)로 본다**. 다만 24행 통과가 경쟁 부재를 증명하지는 않는다. 남은 좁은 창은 U2P-R-08로 따로 추적한다. wall이 r6(62~68 s)보다 긴 것은 root 정확25 QA와 시간이 겹쳤기 때문으로 보이며, 시간 측정 자료로 쓰지 않는다.

## (3) R14/R15 시험 적응

test-adapt 하위 에이전트의 정적 검토 보고를 `recheck-r7-evidence/test-adapt/report.md`에 저장했다. 내가 직접 확인한 것은 다음과 같다.
- delta 4개의 본문이 실제 후보 파일 간 `diff -u` 본문과 같다.
- TA-02의 coverage 근거와 R lane 버전 검증 코드.
- TA-03의 삭제 트리거(366–370).
- TA-01 경로 1의 비판별성(코드 읽기).

결론:
- **엄격 oracle 약화 없음.** L14는 stamp 0 확인을 실제로 fence를 지우는 엄격 진입 뒤로 옮겼다. P10/13/14의 읽기 뒤 기대는 0에서 '유지'로 바뀌었다. P10은 strict/query 4분할이고, strict 분기에서 '옛 snapshot이 새 fence를 지우지 못한다'를 유지한다. D08은 `query_page_repair_attempts == [0]`과 하한 3→2(R11 증거상 page 1 + pending 1 + inventory 1의 재분배)이고, execute hook은 관측만 한다. ID·분모(89 = 기능 86 + 감사 3)와 capture·GS02 기대도 그대로다.
- **R15 손 oracle은 구현을 복제하지 않는다.** 기대값을 제품 함수나 상수로 계산하지 않는다. 다만 시험 충분성에 공백이 있다 → U2P-R-10.

### U2P-R-10 · S3 OPEN — 시험 충분성 공백

1. **M05 생존.** `_sql_section`이 capture scope에서 `retry_contention=False`로 두는 분기를 `True`로 바꿔도, 선택한 작성자 6노드와 내 probe가 모두 통과했다. 작성자 capture-default subtrace는 `_reconcile_entry_target("old")`를 직접 불러 이 분기를 지나지 않는다(`test_commit_publish_races.py:1149–1151`). 더 넓은 모듈은 실행하지 않았다.
2. **R15 부분 경로 비판별(TA-01).** 경로 1은 정수 id가 fence 집합에 없으므로, 목표 분기를 지워도 결과가 같다(코드로 확인). 경로 5·6a·7은 같은 성격이라는 하위 에이전트의 정적 추정이며, 내가 변이로 확인하지는 않았다. storage branch 여유가 2 branch(1761/1954, 필요 1759)뿐이라 coverage 수치만으로 충분성을 승인할 수 없다.
3. **경로 8 미도달(TA-02).** 의도한 1934–1935 분기에 닿지 않는다.
4. **경로 10 복원 불완전(TA-03).** INSERT 트리거가 visible·pending 행을 바꾸는데 DELETE가 되돌리지 않는다. "restored after" 주석이 사실과 다르다. 마지막 경로라 현재 결과에는 영향이 없다.
5. **문서 줄 수(TA-04).** R14 보고의 줄 수(P +77, D +32)가 실측(+80, +33)과 다르다.

## (4) U2P-PERF-01

perf 하위 에이전트의 보고를 `recheck-r7-evidence/perf/report.md`에 저장했다. 스크립트, 원시 JSON, profile은 같은 폴더에 있다. 측정은 root QA와 다른 세션이 동시에 돌던 부하 상태(CPU 약 50%)에서 순차 1프로세스로 했으므로 절대값보다 비율을 본다.

**U2P-PERF-01 · S2 OPEN — 결함이다(정확성이 아니라 성능 회귀). 받아들이기 어렵고 후속 단위가 필요하다.**

**원인.** 내가 원문으로 확인했다.
- `_DatabaseIdentity.check`(check_path + `resolve(strict=True)` + stat)는 BASE에 없다.
- 이 확인은 "lane 진입마다"가 아니라 `_ConnectionLoan._check`를 통해 **문장·fetch·커서 행(`__next__`)마다** 돈다(`_library_db.py:547–549, 586`).
- loan 없는 읽기 구간의 `_SQLAccess.execute`는 **문장마다 새 R 연결**을 빌린다(`_library_db.py:1090–1097`).
- 따라서 행마다 `_db_intent`를 부르는 `sessions_page`와 행 순회하는 삭제 이력 감사의 비용이 세션 수 N에 선형으로 커진다.
- 작성자 보고의 "lane 진입마다"와 "약 2.5배"는 실제보다 작게 기술됐고, N 확장성은 빠져 있다.

**측정.** 산출 JSON으로 직접 대조한 값이다.

|연산|N|BASE|U2|
|---|---:|---:|---:|
|`list_sessions`|1,000|0.217 s|2.93 s(identity 4,096, connect 1,024)|
|`verify_deletion_history`(감사)|20,000|0.12 s|8.9~9.2 s(identity 20,022)|
|생성자 직후 `list_sessions`|8,000|1.72 s 성공|11.2 s 뒤 `DELETION_HISTORY_UNAVAILABLE`(`_require_history`), 재감사 3.5 s 뒤 재시도 24.4 s|

- S 모듈(수정 시험 180 case)은 BASE 대비 약 3.2배이고, `_DatabaseIdentity.read` 30,509회, connect 4,579회였다. 이 호출 수는 작성자 주장(30,424/4,576)과 맞는다.
- UI는 `refresh_sessions`에서 GUI 스레드로 `list_sessions()`를 부르고, 예외가 나면 `sessions = []`와 안내 문구를 표시한다(`ui/main.py:600–616, 700–705`).

**판단.**
- **결함인가.** 원본·게시·동의에는 영향이 없다(fail-closed). 하지만 1,000 세션에서 이미 목록 갱신 1회당 수 초의 GUI 정지가 생기고, 큰 N에서는 목록 기능이 거부된다. 그래서 S2(우회 가능한 기능·품질 문제)로 둔다.
- **S1 상향 조건.** 하위 에이전트는 지원 세션 규모가 약 8,000 이상이면 S1(핵심 기능 실패)로 올릴 것을 제안했다. 이 임계는 부하 상태의 1회 재현과 추정에 기대므로, 지원 규모를 정하는 PM과 root의 판단에 맡긴다.
- **녹음 저장 경로.** `register_chunk`가 약 2.8배 느렸지만(n이 작음) 쓰기 스레드 점유가 작아 녹음 손실 위험의 근거는 찾지 못했다.
- **처리.** U2를 공개하기 전에 최소 수정을 넣을지, 후속 단위로 넘길지는 root와 PM이 결정해야 한다.

**수정 제안(제안만).** 탐지 약화가 없는 순서로 다음을 권한다. 모두 기존 DATABASE_REPLACED 시험을 통과해야 하며, 시간 측정 대신 계수 단언 회귀 시험을 권한다.
- **P2.** 감사 행 순회를 `fetchall()` 1회로 바꾼다. identity 확인이 22+N에서 상수가 된다.
- **P1.** `sessions_page`의 행별 `_db_intent`를 페이지당 1문장(JOIN/IN)으로 바꾼다. R 연결이 O(N)에서 O(N/128)로 준다.
- **P3·P4.** resolve 생략, 대출 단위 확인은 탐지 시점이나 링크 처리에 영향이 있다. 그래서 독립 안전 검토를 붙인다.
- **P5.** R 연결 재사용은 root 비보유 불변식과 충돌할 수 있어 별도 설계 단위로 한다.
- 시간창 캐시는 권하지 않는다.

**미확인.** 실제 Qt 앱에서 N=8,000 반복 실패, 느린 저장장치나 백신, 실장비는 재현하지 않았다. 원 UI 5 FAIL 재현도 하지 않았다(작성자 자료만 읽음).

## (5) 실행 결과

각 사본 선택 1회, 자동 retry 0이다. 부모 product import 0이고, physical interpreter를 직접 자식으로 띄웠다(PPID 단일 hop). cwd/rootdir/inipath/recoryn import 출처는 모두 각 사본이고, 실행 전후 선언 파일 raw는 같았다. `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단, no:cacheprovider를 썼다. TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r7\` 아래에 두었다. CRLF 사본은 `.py`만 바꿨다(library.py 6307줄 모두 CRLF).

|실행|수집|PASS|FAIL|부모 wall(s)|비고|
|---|---:|---:|---:|---:|---|
|신규89 LF|89|89|0|189.265|phase 267 PASS|
|신규89 CRLF|89|89|0|184.680|phase 267 PASS|
|원 GS02 ×3|24|24|0|위 표||
|probes r1 LF/CRLF|13/13|6/6|7/7|8.377/8.740|D 2건은 U2P-R-09. **5건은 harness 오류로 무효**(아래)|
|probes2(r7b) LF/CRLF|5/5|5/5|0/0|8.381/7.640|S·Q1×3·Q2|
|capture-r15 / capture-r11lib|3/3|0/3|3/0|5.441/5.584|U2P-R-07|
|race-r15|2|0|2|5.066|U2P-R-08|
|정적 3종(정확 23 LF 사본, 새 cache)|—|—|—|1.05/0.26/14.54|ruff check PASS, format 243 files PASS, mypy 101 files PASS|

**무효 처리.** r1 S/Q probe 5건(LF·CRLF 각각)은 내 harness 오류다. callable 인스턴스를 클래스 속성으로 넣어서 `identity`가 바인딩되지 않았고, 제품 코드 전에 TypeError가 났다. 제품 결과로 세지 않았고 원 로그는 보존했다. 오류를 고친 r7b(같은 oracle)를 새 label로 실행했다.

**변이**(최대 5, 사본 하나에 span 하나, 정역 patch 확인, control L01이 모두 PASS). import·수집 실패나 timeout은 없었다. 1차 사본의 r1 S/Q 행은 무효이므로 같은 변이를 r7b probe로 다시 실행했다(M0xb).

|변이|결과|잡은 단언|
|---|---|---|
|M01 query-only 성공 시 fence 삭제(비page)|KILLED|작성자 L14:1017, L21:4237, P10:617, P13/P14:470, D08:394. 내 D[normal/missing], C, S:108, Q1[session/chunks]:139|
|M02 query-only가 stamp 변화를 무시|KILLED|작성자 L21:4305, P10:621(R cut 1). 내 Q1×3:138, Q2:158(거부 대신 값)|
|M03 엄격 discard가 현재 stamp 사용|KILLED|작성자 P10 DID NOT RAISE. 내 S:104(공개 transition이 새 fence를 지우고 PAUSED/2 성공)|
|M04 비page 삭제 거부 제거|KILLED|작성자 L21 DID NOT RAISE. 내 D[db_row_only](fence 쪽이 값을 반환)|
|M05 capture scope에서도 경합 재시도|SURVIVED(선택 범위)|없음 → U2P-R-10|

분류 근거는 `mutation-classification.json`, 각 사본의 `patch.json`, `mutant-manifest.json`에 있다. 정상본에서 실패하는 D[corrupt_row]와 D[user_version2]는 kill 집계에서 뺐다.

## 미실행·한계

- 전체 suite, 전체 coverage, wheel은 실행하지 않았다(root 정확25 QA 완료 알림 전). M05의 넓은 모듈 실행도 하지 않았다.
- 실 3.11, 원격 CI, 실장비·음성·모델·vault는 하지 않았다.
- U2P-R-07의 자연 발생 재현과, 경쟁 부재의 증명(GS02 24행은 표본이다)은 하지 못했다.
- TA-01의 경로 5·6a·7은 정적 추정 그대로다.
- 작성자의 전체 suite 수치(R15 31323 PASS/5 FAIL)와 coverage 7종은 읽기 자료이며 내 결과로 옮기지 않았다. 문서 4는 hash 고정만 했고 의미를 재승인하지 않는다.

공유 Git, 후보, 원 보고서, 배정표, 자동 메모리에 쓴 것은 0이다. 네트워크·실음성·모델 사용도 0이다. 쓰기는 이 보고서와 `recheck-r7-evidence/`, C: TEMP뿐이다. 실행 근거는 `result-audit.json`·`result-audit-base.json`과 각 사본의 spec·launch·child-origin·audit·phases·XML·log에, 입력 결속은 `inputs.json`에, 봉인은 `seal.json`·`final-check.json`에 있다.


## Product review R8 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 3. U2P-R-07·08·09·10과 U2P-PERF-01은 CLOSED(재확인). 새 발견은 U2P-R-11~14다.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R8의 비작성자 재확인이다. 검토자는 rcy-claude-pb(w5:pB)다. FIX-R16 작성자 rcy-claude-pa(w5:pA)와는 다른 세션이다. 둘 다 Claude이므로 이 검토는 **D06 예외**이고, 인간 전문가나 실장비 검증을 대체하지 않는다. 이번 재확인에는 하위 에이전트를 쓰지 않았다. 자기 결과를 최종 승인하지 않으며, 최종 인수와 공개는 root 소관이다.

## 고정 입력

- **BASE:** `fb6c500`. 대상은 정확 23이고, spec은 `fix-r16/spec-exact23-r16-b.json`(`99b37185…`)이다.
  - 23개 출처 bytes는 모두 spec의 LF hash와 일치했다.
  - BASE blob 470개는 `git ls-tree -r fb6c500`의 blob id와 누락·추가·불일치 없이 같았다(`prepare.py`가 실행마다 대조).
- **작성자 보고:** `fix-r16/report.md`(`a886ca0a…`), `case-space.md`(`00f11870…`).
  - diff: `library.py.diff`(`c20d24b9…`), `test_library_db_lanes.py.diff`(`e4efd184…`), `test_management_commit_isolation.py.diff`(`011c2a41…`)
  - 변이: `mutants/results-m1-summary.json`(`56837e32…`)
  - 하위 보고: `prop-timeout/report.md`(`6ec3e458…`)
- **판정 입력:** root 판정 `decision-r16-recheck-r7.json`(`75a575c6…`), 직전 `recheck-r7.md`(`92c082d4…`).
- 전체 hash는 `recheck-r8-evidence/inputs.json`과 `final-inputs.json`에 있다.

R15→R16에서 바뀐 runtime은 `src/recoryn/storage/library.py` 하나다(LF `f4eb9a66…`). 다른 runtime 6개는 R15와 bytes가 같다. 아래 줄 번호는 이 후보 `library.py`와 `_library_db.py`의 LF 기준이다.

## 판정 요약

|ID|심각도|상태|요지|
|---|---|---|---|
|U2P-R-07|S2|**CLOSED**|capture scope 안의 조회가 R11처럼 단회 capture 재조정을 한다. r7 capture probe 3/3이 LF·CRLF 모두 PASS(R15에서는 0/3). 독립 M05 변이도 R16-M05-B가 잡았다|
|U2P-R-08|S3|**CLOSED**|두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회를 정확히 1회 다시 한다. r7 race probe 2/2 PASS. 재fence와 예산 소진 경계 probe 4/4 PASS|
|U2P-R-09|S3|**CLOSED**|원래 지적한 2상태(user_version2, 손상 status)를 포함해 단일 7상태 × 4조회가 fence 유무와 관계없이 같다(r7 D 7/7, r8 E 28/28). 결합 상태 잔여는 U2P-R-11로 분리했다|
|U2P-R-10|S3|**CLOSED**|작성자 변이 묶음 23/23 KILLED. M05는 독립 변이로도 KILLED다. T10-M05/M05a의 실패 형태(helper AttributeError)도 KILLED로 인정한다(아래 §5)|
|U2P-PERF-01|S2|**CLOSED**(root 판정 범위 P1·P2)|목록 비용이 page 수에 묶였다. N=8,000 생성자 직후 `list_sessions` 0.693 s 성공(R15는 11.2 s 뒤 거부). DATABASE_REPLACED 탐지 약화 없음(아래 §2)|
|**U2P-R-11**|S3|OPEN|결합 상태(journal `.tmp-` 이름 + `user_version=2`)에서 page·list의 공개 literal이 fence 유무에 따라 다르다. R15도 같아서 회귀는 아니고 R09의 잔여다|
|**U2P-R-12**|**S2**|OPEN(root CI로 확정)|원격 CI의 `G05-TRACE-depth-4` 속성 시험 시간 초과는 U2 전체의 읽기당 R 연결 비용 때문이다. R16의 P1·P2는 이 node에 영향이 0이다. 공개 gate를 막는 문제다|
|**U2P-R-13**|S3|OPEN|I10 수정은 '관측이 hold 안'이라는 전제를 강제 순서로 만들었다. 그러나 hold가 관측을 기다리며 늘어난 만큼 Δ에 들어간다. 그래서 관측이 늦으면 같은 시간 의존이 `PERFORMANCE_DELTA_EXCEEDS_1_5`로 나타난다. 여유는 늘었지만 시간 의존이 Δ 판정으로 옮겨 갔다|
|**U2P-R-14**|S3|OPEN|R16-OBS-D08: 기대값 `INTERRUPTED/2`가 sealer의 `_mark_interrupted`와 선행 fence 사이의 순서에 달려 있다. 계측 20회에서는 재현되지 않았고 원인은 확정하지 못했다|

U2P-R-01~06은 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## 1. 조항별 종결 근거

### U2P-R-07 · CLOSED

- **코드.** `_sql_section`의 진입 재조정 생략 조건이 `(not query_only or capture_scope is not None or sql_capture is not None)`로 바뀌었다(`library.py:5934–5956`). capture scope나 sql_capture가 있으면 query-only 조회도 진입 재조정을 하고, `retry_contention=capture_scope is None and sql_capture is None`(5955)이므로 capture 문맥에서는 R11처럼 단회다.
- **실행.** r7 capture probe(`test_review_r7_capture.py`)를 바이트 그대로 R16에서 실행했다. 3/3 PASS(LF·CRLF). 기대값은 R11 library 결과다(scope 안 get_session RECORDING/1, chunks `[]`, `recover_session(capture_control)` 성공). R15에서는 같은 probe가 0/3이었다.
- **변이(독립).** `retry_contention=True`(capture에서도 경합 재시도, r7 M05와 같은 의미)로 바꾼 사본에서 L21이 FAIL했다(KILLED). 같은 선택의 대조 사본(L01, L21)은 2/2 PASS다. 잡은 곳은 `_r16_m05_recover_session`(`test_library_db_lanes.py:5900`)이다.

### U2P-R-08 · CLOSED

- **코드.** get_session(`library.py:2287–2311`)과 chunks(2913–2933)는 진입 때 1 s 예산을 잡는다. 두 번째 proof가 None이면 `_query_only_retry`(2159–2170)가 참일 때만 일반 조회를 1회 다시 한다. 조건은 문자열 id, proof 적격, fence 없음, 예산 남음이다. 재시도의 결과가 그대로 답이다(2306, 2930). 반복 루프는 없다. `_sql_fenced` 조회는 `_TargetFences`의 RAM lock 안에서 한다(6329–6331).
- **실행.**
  - r7 race probe(일반 조회 직전 fence 발행 → 거부 → 같은 stamp 정리 → 두 번째 proof): 2/2 PASS. get_session RECORDING/1, chunks `[]`. R15에서는 0/2였다.
  - r8 F probe(`test_review_r8.py`, 4/4 PASS, LF·CRLF):
    - **재fence:** 재시도 직전에 새 fence(stamp 2)를 발행하면 `SESSION_OPERATION_IN_PROGRESS`로 거부된다. 일반 조회는 정확히 2회다. 새 fence(2)는 남는다.
    - **예산 소진:** 첫 거부 시점에 `_entry_clock`을 +5 s 옮기면 재시도하지 않는다(일반 조회 1회). 원 거부를 그대로 던지고 fence는 0이다.

### U2P-R-09 · CLOSED(결합 상태 잔여는 U2P-R-11)

- **코드.**
  - 비page proof의 `ValidationError`와 `_LaneError`→`ValidationError` 매핑은 `_query_only_unavailable`(2146–2157)로 간다. 이 함수는 같은 관측 cut이면 `_invalidate_same_history_observation`을 하고 `DELETION_HISTORY_UNAVAILABLE`을 던진다. 일반 경로 `_live`(1559–1577)와 같은 일이다.
  - `ValueError("Library is closed")`, `StateConflict`, `KeyError`는 이 경로를 타지 않는다. `ValidationError`와 `StateConflict`는 모두 `ValueError`의 하위 클래스이지만, except 절이 `ValidationError`만 잡는다(2124–2137).
  - page proof는 page 행만 검증하고(2006–2018), after-cut 안에서 일반 page의 필터 순서를 따른다: 권한 → 예약 → 행 검증(2066–2081).
- **실행.**
  - r7 D probe 7상태 × 4조회: 7/7 PASS(LF·CRLF). r7에서 불일치였던 user_version2와 corrupt_row가 모두 일치한다.
  - r8 E probe는 (상태, 조회)마다 새 Library 쌍을 만들어, 앞 조회의 부작용이 뒤 조회를 결정하지 못하게 했다. 단일 7상태 × 4조회 28/28 일치, stamp도 유지됐다.
  - 작성자의 R15 손 oracle #8·#10은 plain Library와의 차등으로 바뀌었다(작성자 diff 확인).

### U2P-R-10 · CLOSED

- 작성자 변이 묶음(root 승인 HEAVY 1건)의 요약 파일을 직접 대조했다. KILLED 23, SURVIVED 0, INVALID 0이고 CONTROL 5/5가 PASS(=SURVIVED)다. 각 변이의 실패 frame은 지정 R16-T*, R16-M05-* 단언 줄과 맞는다.
- M05는 위 독립 변이로 다시 확인했다.
- 경로 8(1934–1935 도달)과 경로 10(완전 복원)은 작성자 변이 T10-M-P8, T10-M-P10S/P10P의 KILLED로 확인했다. 나는 따로 재현하지 않았다.

### U2P-PERF-01 · CLOSED(P1·P2)

- **코드.**
  - P1: 일반 `sessions_page`는 `_db_intents`(1164–1190)로 page당 `IN` 1문장을 쓴다(2471–2485). 검증은 page 순서대로 하고, 첫 잘못된 행에서 거부한다. 행별 `_db_intent`(1152–1162)와 같은 검사다.
  - P2: 감사 4문장은 `fetchall()` 1회씩이다(559–604).
- **실행(독립 측정, 같은 스크립트, R16 src만 담은 사본).** `perf/list-r16.json`, `perf/listfail-r16-8000.json`에 있다.

  |측정|BASE(r7)|R15(r7)|R16(r8)|
  |---|---|---|---|
  |`list_sessions` N=1,000|0.217 s|2.93 s, identity 4,096, connect 1,024|**0.086 s**, identity 128, connect 32|
  |`list_sessions` N=8,000|—|—|0.711 s, identity 1,008, connect 252|
  |N=8,000 생성자 직후 첫 `list_sessions`|1.72 s 성공|11.2 s 뒤 `DELETION_HISTORY_UNAVAILABLE`|**0.693 s 성공**(8,000건), 감사 0.065 s, 재목록 0.664 s|

  - identity·connect가 page 수(1,000 → 8 page, 8,000 → 63 page)에 비례한다. page당 16/4로, 작성자 N01과 같다.
  - r7 측정은 부하 상태였으므로 절대값보다 비율과 호출 수를 본다.

## 2. DATABASE_REPLACED 탐지: 약화 없음

- **코드.** identity 확인은 loan의 모든 `execute`/`fetchone`/`fetchall`/행 `__next__` 앞에서 돈다(`_library_db.py:536–538, 580–590`).
  - P2 뒤 감사는 문장마다 실행 전과 fetch 전에 확인한다. 마지막 fetch 뒤에는 `connection.rollback()`(`library.py:605` → `_library_db.py:616–617`)이 다시 확인한다.
  - 행 순회 시절에 있던 'StopIteration 직전 확인'은 rollback 확인으로 대체된다. 따라서 결과를 받아들이기 전 마지막 확인은 그대로 있다.
  - page proof는 loan 뒤에 명시적 `before.owner.identity.check()`(2049)가 있다.
  - P1의 `_db_intents`는 `_SQLAccess.execute`(1090–1098)로 새 R 대출에서 실행 전에 확인한다. BASE의 행별 `_db_intent`와 같은 형태다.
- **실행(r8 G probe, LF·CRLF 5/5 PASS).**
  - 방법: 깨끗한 1회 호출의 identity 확인 수 n을 센다. 그다음 k=1..n마다 새 Library에서 k번째와 그 뒤 확인이 `_LaneError("DATABASE_REPLACED")`를 내게 한다(실제 교체처럼 지속).

    |호출|n|결과(모든 k)|
    |---|---:|---|
    |fence 없는 `list_sessions`|16|16/16 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`|
    |fence 있는 `list_sessions`(page proof)|15|15/15 같은 거부|
    |fence 있는 get_session|13|13/13 같은 거부|
    |fence 있는 chunks|15|15/15 같은 거부|
    |`verify_deletion_history(fresh=True)`|22|22/22 실패: k=1–3과 17–22는 `ValidationError` 예외, k=4–16은 `{"status":"UNAVAILABLE"}`|

  - 어느 k에서도 값이나 READY가 나오지 않았다. 모든 확인이 실제로 결과를 막는다(load-bearing).
  - 감사의 실패 형태(예외 또는 dict)는 탐지 지점에 따라 갈린다. 이것은 `verify_deletion_history`의 기존 예외 처리(442–457) 형태이고, R16이 바꾸지 않았다. 둘 다 fail-closed이므로 관찰로만 적는다.

## 3. U2P-R-13 · S3 OPEN — I10 수정의 시간 의존이 Δ 판정으로 옮겨 감

**수정의 내용.** R16 I10은 주입 M1 hold를 '요청 1.0 s 이상, 그리고 시험이 PCM 관측을 마칠 때까지'로 바꿨다(`test_management_commit_isolation.py:1237–1241`). 관측 시점에는 두 등록이 grant되지 않았음을 구조적으로 단언한다(1338–1342). 이것으로 '관측이 hold 안'이라는 전제는 강제 순서가 됐다.

**남은 의존.**
- Δ는 `leading_M[0][2] - entry["enqueue"]`, 곧 등록이 M1 뒤에서 기다린 시간이다(1385–1391). 판정 `assert independent_delta_ok`(Δ ≤ 1.5)는 그대로다(1447).
- hold가 관측을 기다리며 늘어난 만큼 Δ도 늘어난다. 관측이 늦어지면 제품이 같아도 `PERFORMANCE_DELTA_EXCEEDS_1_5`로 실패한다. 결국 시험 자신의 지연이 제품 성능 실패로 보고된다.

**실행(진단 plugin `probes/i10_delay.py`).** plugin은 시험 모듈의 `until(..., "actual PCM while capture registration is pending")` 첫 호출 앞에 지연을 넣는다. 제품과 후보 시험은 그대로다.

|사본|관측 지연|결과|hold|Δ(w0, w1)|
|---|---:|---|---:|---|
|R16|0|PASS|1.001 s|0.388, 0.368|
|R16|0.6 s|PASS|1.274 s|0.634, 0.616|
|R16|2.0 s|**FAIL** `PERFORMANCE_DELTA_EXCEEDS_1_5`(1447)|2.648 s|2.018, 2.014|
|R15 시험 + R16 제품|0.6 s|FAIL `assert "inject_end" not in injection`(1330)|—|—|
|R15 시험 + R16 제품|2.0 s|같은 FAIL(1330)|—|—|

**판단.**
- 여유는 R15의 약 0.6 s 미만에서 R16의 약 1.1 s(=1.5 − 0.39)로 늘었다.
- 시간 상한을 직접 올린 수정은 아니지만, 시간 의존을 없앤 구조적 수정도 아니다. coverage나 CI 부하로 관측이 약 1.1 s 이상 늦으면 다시 실패하고, 그때 원인이 제품 성능으로 잘못 표시된다.
- 원본 손실 위험과는 무관한 시험 신뢰도 문제이므로 S3다.

**제안(제안만).**
- Δ 판정에서 시험이 연장한 hold(`hold_seconds − requested_hold`)를 제품 몫과 분리한다. 예: 연장분을 뺀 Δ로 1.5를 판정하고, 연장분은 증거로 기록한다.
- 또는 PCM 관측을 등록 enqueue 전에 끝나도록 순서를 다시 짠다.
- 어느 쪽이든 판정을 약하게 만들지 않는지 root 확인이 필요하다.

## 4. U2P-R-14 · S3 OPEN — R16-OBS-D08

**작성자 실패 실행 대조**(`runs/b-new89-r1-crlf`와 통과 `runs/c-new89-r1-crlf`의 `D08-public-fence-subtraces.json`):
- 실패 실행은 subtrace의 첫 health fence가 stamp 1→2였다. 곧 subtrace 전에 이미 fence(stamp 1)가 있었다.
- 그 상태에서 get_session은 committed RECORDING/1을 돌려줬다. 통과 실행은 0→1이고 INTERRUPTED/2였다.

**D08 계측 반복**(`probes/test_review_r8_d08.py`, CRLF, 20회). 작성자 시험 함수를 그대로 부르고, `_TargetFences.add("capture")`의 stack과 `_mark_interrupted` 결과만 기록했다.
- 20/20 PASS다. 모든 회차에서 선행 fence는 0이었다. fence 발행 140건(회차당 7)은 모두 시험의 health fence(`publish`)에서 나왔다.
- `_mark_interrupted`는 18회에서 sealer가 2번 불렀다. 2회에서는 writer와 sealer가 겹쳐 3번 불렸다. 그중 1번은 `cannot transition INTERRUPTED to INTERRUPTED at version 1`로 거부되고 삼켜졌다(무해한 경합).
- 실패 실행의 선행 fence는 제품 경로에서 나왔다(시험 fence보다 먼저). 그러나 어느 경로인지는 재현되지 않아 확정하지 못했다.

**판단.**
- 작성자 분석의 기제는 코드와 맞는다. 선행 fence가 있으면 sealer의 `_mark_interrupted`(`recording.py:294–299`, 호출 827)가 proof로 RECORDING/1을 읽는다. 이어 엄격 `transition`이 drained ACK 부족으로 거부되고, 예외는 삼켜진다(828–829).
- 시험의 기대 `INTERRUPTED/2`는 이 순서를 강제하지 않는다. 따라서 gate 시험이 간헐 실패할 수 있다(작성자 실행 11회 중 1회).
- 제품 쪽으로는 저장 실패 뒤 INTERRUPTED 표시가 늦어질 수 있다는 뜻이다. 원본은 보존되고 녹음은 다시 시작되지 않는다. 그래서 손실 위험은 찾지 못했다.

**제안.** 선행 fence 출처를 확정하는 계측(위 harness)을 원격 CI나 부하 상태에서 돌린다. 그 뒤 시험이 순서를 강제할지, 제품이 표시를 재시도할지를 root가 정한다.

## 5. T10-M05/M05a 실패 형태

- 변이(capture scope에서 `retry_contention=True`)에서는 `recover_session(capture_control)`이 거부되지 않고 dict를 반환한다.
- `_r16t_outcome`은 반환값을 try 밖에서 `_r16t_shown`으로 그린다(`test_library_db_lanes.py:5344–5360`). dict에는 `session_id`가 없으므로 AttributeError(5352)가 난다. 내 독립 M05 사본에서도 같은 형태였다.
- 기준 코드에서 이 호출은 항상 거부로 끝나고, 바로 뒤에서 `("RAISE","StateConflict",BUSY)`를 단언한다(5903). 그래서 AttributeError는 제품이 성공을 반환할 때만 난다. 거짓 kill이 될 수 없으므로 **KILLED로 인정한다.**
- 남는 것은 진단성이다. `_r16t_shown`이 dict를 그리면 같은 회귀가 단언 diff로 보인다. 다만 이 때문에 L21과 변이를 다시 돌릴 필요는 없다(비차단, 발견 ID 없음).

## 6. U2P-R-12 · S2 OPEN — CI 속성 시험 시간 초과(root CI로 확정)

**pA `prop-timeout/` 원시 근거 대조.**
- `logs/connect-*.json`의 21 trace 계측에서 trace당 `sqlite3.connect`는 BASE 3.14(66/21), R15·R16 84.3(1,770/21)이다. 문장 수는 BASE 218, R15·R16 644다.
- `logs/count-r1{5,6}.json`(151 trace)의 SQL 문장 수는 R15와 R16이 같다(90,144).
- 로컬 node 시간(coverage 없음, worker 4)은 R15 410.0/342.9 s, R16 342.9/369.9 s, BASE 107.2 s다.
- CI(3.13.17, 자식까지 branch coverage)에서는 worker 0이 `process.wait(600)`을 넘었다.
- 따라서 원인은 U2의 읽기마다 R 연결을 새로 여는 구조(연결 설정 PRAGMA 5개 포함)다. R16의 P1·P2는 이 node에서 할 일이 없다. 작성자 결론에 동의한다.

**판단.**
- 정확성 결함은 아니다. 하지만 U2가 들여온 비용 때문에 기존 gate 시험이 CI 한도를 넘는다. CI가 빨갛게 되므로 공개를 막는다. 그래서 S2다.
- root 판정이 P5(R 연결 재사용)와 P3/P4를 별도 단위로 미뤘는데, 이 node는 그 영역이다.

**root 결정이 필요한 것.**
- 공개 전에 P5를 안전 검토와 함께 앞당길지 정해야 한다.
- 시험 예산(600 s, worker 수)을 바꾸는 쪽을 택한다면, 그것은 시간 상한을 올리는 일이므로 별도 근거가 필요하다.
- root의 원격 CI(정확 tree `2e38575`)가 이 node를 통과하면, 여유 부족 관찰(S3)로 낮출 것을 제안한다. 그 경우에도 BASE 대비 3.2~3.8배 느린 점은 남는다.
- 나는 이 node를 다시 실행하지 않았다.

## 7. U2P-R-11 · S3 OPEN — 결합 상태의 page literal(R09 잔여)

**현상.** r8 E probe의 결합 상태 `tmp_uv2`(journal에 `.tmp-` 이름 + `PRAGMA user_version=2`)에서 page와 list가 다르다. fence 없는 쪽은 `ValidationError("Unsupported library schema")`, fence 있는 쪽은 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`이다. LF·CRLF에서 같다. 같은 상태의 get_session과 chunks, 그리고 다른 결합 상태 4개(`tmp_corrupt`, `corrupt_uv2`, `touch`, `touch_corrupt`)는 일치한다.

**원인(코드).**
- 일반 page는 `_check_version()`을 맨 먼저 한다(2444). 그다음 `_require_history()`(2445)다.
- page proof는 journal 이름의 `.tmp-` 검사와 존재 확인(1956–1966)을 loan의 version 검사(1972–1975)보다 먼저 한다. 이 검사의 `ValidationError("Incomplete deletion intent")`는 같은 블록의 `except (OSError, ValueError)`에서 `DELETION_HISTORY_UNAVAILABLE`로 바뀐다.
- R16은 `_require_history`만 version 뒤로 미뤘다(1941–1946, 1976–1977). journal 이름 검사는 그대로 앞에 있다.

**회귀 여부.** R15 library로 바꾼 사본에서도 같은 2건이 불일치했다(`r15lib-tmp-uv2`, 2/4). 그래서 회귀가 아니다. R16 경우의 수 문서의 R09 분할은 단일 7상태뿐이었다(`case-space.md:89–94`).

**영향.** 두 결과 모두 fail-closed이고 stamp가 유지된다. schema 버전 손상과 미완 journal이 동시에 있어야 생기므로 드물다. root 판정 R09의 '같은 committed 상태에서 같은 literal' 조항에 남은 틈이다.

**제안.** page proof에서 journal 이름·존재 확인의 오류도 `history_error`처럼 version 검사 뒤로 미룬다. 또는 R09 분할에 결합 상태를 넣는다.

## 8. 실행 결과

**실행 방식.**
- 모든 실행이 새 사본, 선택 1회, 자동 retry 0이다.
- 부모는 product를 import하지 않고, physical interpreter를 직접 자식으로 띄웠다(PPID 단일 hop).
- cwd, rootdir, inipath, recoryn import 출처는 모두 각 사본이다. 실행 전후 선언 파일 raw는 같았다.
- `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단, no:cacheprovider를 썼다.
- TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r8\` 아래에 두었다. CRLF 사본은 `.py`만 바꿨다.
- runner는 r7 실행기에 두 가지만 더했다: 메모리 gate(RAM 8 GB 이상, 커밋 여유 3 GB 이상일 때 시작, 각 실행의 `memory-gate.json`)와 진단 plugin용 flag·env.

|실행|수집|PASS|FAIL|부모 wall(s)|비고|
|---|---:|---:|---:|---:|---|
|probes18 LF / CRLF|18 / 18|18 / 18|0 / 0|9.10 / 8.66|r7 D 7, C 1, r7b 5(S, Q1×3, Q2), capture 3, race 2|
|r8probes LF / CRLF|57 / 57|55 / 55|2 / 2|27.7 / 29.9|E 48(실패 2건 = U2P-R-11), F 4, G 5|
|r15lib-tmp-uv2|4|2|2|5.28|R15 library 대조. 같은 2건 불일치|
|gs02-eight-1/2/3(CRLF)|8 / 8 / 8|8 / 8 / 8|0|109.5 / 104.2 / 95.8|원 harness(`7f23da58…`). 24행 모두 `error=None`, `_fail` 0, `writer_error=None`(`retained/gs02/`)|
|m05-control / m05-mutant|2 / 2|2 / 1|0 / 1|28.7 / 30.7|L01 대조 PASS. 변이 L21 FAIL(KILLED)|
|i10 지연 5종|1씩|2|3|6.9~12.5|§3 표|
|d08-repeat-crlf|20|20|0|269.9|§4|
|new89 CRLF|89|89|0|167.1|phase 267 PASS. D08도 PASS(이번 표본에서 미재현)|
|perf(스크립트, pytest 아님)|—|—|—|—|§1 PERF 표|

**무효 처리.** 무효 실행은 없다.

## 미실행·한계

- 전체 suite, coverage, wheel, 속성 시험 depth-4는 실행하지 않았다(root 원격 CI 소관, 결과 대기).
- 신규 89 LF, 정적 3종, 작성자 변이 묶음의 재실행도 하지 않았다. 작성자 실행 산출을 대조했다.
- D08 실패 원인은 확정하지 못했다(20회 미재현).
- U2P-R-13 제안의 판정 동치성은 검토하지 않았다.
- 실 3.11, 원격 CI, 실장비, 음성, 모델, vault는 다루지 않았다.

**쓰기 범위.** 이 문서, `recheck-r8-evidence/`, C: TEMP뿐이다.
- 끝난 실행의 사본 tree와 pytest-temp는 지웠다. spec, 로그, results.xml, phases.jsonl, audit.json, 관측 JSON(`retained/`)은 남겼다.
- 각 사본은 `prepare.py`로 BASE와 overlay hash에서 다시 만들 수 있다.
- Git, 공유 src·tests·docs, FIX-R16 산출물, 배정표, 자동 메모리에는 쓰지 않았다.


## Product review R9 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 3.**
- U2P-R-11·13·14는 CLOSED(재확인)다.
- U2P-R-12(S2)는 설계와 안전성을 수용하되, 종결은 원격 CI의 G05-TRACE-depth-4 통과와 작성자 HEAVY(변이 묶음) 결과를 본 뒤 판정한다.
- 새 발견은 S3 3건이다: U2P-R-15 EXPLAIN 연결 상태의 pool 잔존, U2P-R-16 lane-audit close 단언 공허화, U2P-R-17 안전 논증의 handle 결속 서술.

G04-F3-HOLD-U2-PRODUCT-RECHECK-R9 비작성자 재확인이다(root 배정 r27).
- **역할과 한계:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R17 작성자 rcy-claude-pa(w5:pA)와 그 하위 에이전트가 아니다. 둘 다 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다. 자기 결과를 최종 승인하지 않는다.
- **하위 에이전트:** D07에 따라 1개를 썼다(정적 적대 안전 검토, `recheck-r9-evidence/safety-pb.md`). 그 결론은 내가 원문과 실행으로 확인한 것만 넣었다. Workflow 도구는 쓰지 않았다.

## 고정 입력

- **FIX-R17:** `fix-r17/report.md` `da77bea3…`. 첫 줄은 BLOCKED이고, 사유는 HEAVY 2건 대기(① 변이 묶음 24개, ② CRLF 사본 depth-4 node 실제 시간)다.
- **작성자 문서:** `safety.md` `72bcf736…`, `case-space.md` `509bdd73…`, spec `spec-exact23-r17.json` `0d73e5f1…`(base 4d7b297)
- **root 판정:** `decision-r17-recheck-r8.json` `0cd21d61…`
- **직전 재확인:** `recheck-r8.md` `2b84d217…`
- **diff:** 6개를 R16 후보 대비로 대조했다.
- **전체 hash:** `recheck-r9-evidence/inputs.json`. spec의 23개 출처 bytes는 모두 LF hash와 일치했다(`prepare.py`가 실행마다 대조).

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **OPEN(검증 대기)** | 요지는 아래 표와 같다 |
| U2P-R-11 | S3 | **CLOSED** | page proof의 journal 오류를 version·history 뒤로 미뤘다(`library.py` diff). r8 E probe의 결합 상태 `tmp_uv2` page·list가 LF·CRLF 모두 일치한다 |
| U2P-R-13 | S3 | **CLOSED** | Δ에서 시험이 늘린 hold 중 enqueue 뒤 부분만 뺀다. 관측 지연 2.0 s에서도 PASS다(R16은 FAIL). 1.5 s 상한은 그대로다 |
| U2P-R-14 | S3 | **CLOSED** | D08이 두 순서(mark-first INTERRUPTED/2, fence-first RECORDING/1)를 각각 강제하고 손 기대를 둔다. CRLF 5회 반복에서 순서 기록이 같았다 |
| **U2P-R-15** | S3 | OPEN | `_plain_read`가 `EXPLAIN`을 순수 읽기로 분류한다. `EXPLAIN PRAGMA x=v`가 바꾼 연결 상태가 idle reader에 남아 이후 읽기의 의미를 바꿀 수 있다(실측). 제품 호출처는 0이라 잠재 결함이다 |
| **U2P-R-16** | S3 | OPEN | lane-audit의 `connection.close > 0` 단언이 finally 뒤로 옮겨져, 시험 자신의 probe close만으로 항상 참이 된다. 운영 중 제품 R close의 양성 대조가 사라졌다 |
| **U2P-R-17** | S3 | OPEN | `safety.md` §2의 "처음 열 때 확인한 inode의 handle" 서술이 부정확하다(`_open`의 사후 확인은 경로를 본다). ABA 교체의 노출이 1회 읽기에서 handle 수명으로 늘어난다. 제품 형태에서는 도달할 수 없다 |

U2P-R-12 요지:
- 연결 재사용(P-POOL), 획득당 1회 확인(P-ACQ), identity 경량화(P-ID)의 안전성을 수용한다.
  - DATABASE_REPLACED 탐지 약화 없음(warm pool 모든 k 거부)
  - lane/root 불변식 유지
  - 시험 시간 상한 불변
- 성능 목표(CI 600 s 안 완료)는 원격 CI와 작성자 HEAVY ②로 확인할 일이다.

U2P-R-01~10과 PERF-01은 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## 1. U2P-R-12: 연결 재사용·획득당 확인·identity 경량화

### 1.1 코드와 서면 논증 대조(`_library_db.py` R17, diff `0b9cb99f…`)

| 항목 | 확인 |
|---|---|
| P-POOL retain 조건 | R loan release에서 다음을 모두 만족할 때만 `_retain_reader`를 부른다: 정리 오류 0, body 예외 0, `reusable`(모든 문장이 `_plain_read`, `_raw()` 미노출). `_retain_reader`는 `in_transaction` False, authorizer·trace 해제, `_condition` 안의 OPEN, 상한 2 미만을 요구한다. pop·push는 모두 `_condition` 안이다 |
| 재사용 설정 | `_reuse_reader`가 `_configure(readonly=True)` 전체(foreign_keys, busy_timeout, query_only, WAL 검증, user_version 검증)와 row_factory·trace를 다시 적용한다. 연결은 처음부터 `mode=ro` URI이고 `check_same_thread=False`다 |
| close 순서 | `_close_native`가 idle reader를 RW slot보다 먼저 닫는다(SR17-01). 실패하면 `failed_readers`로 넘겨 다음 close가 재시도한다 |
| P-ACQ | `_SQLAccess.execute`의 R 읽기만 `acquired_checked=True`를 세우고, 바로 다음 `_check()`가 소비한다. 다른 경로는 사용 전마다 확인한다. 하위 검토에서 누수 경로는 0이었다(CONFIRMED-SAFE) |
| P-ID | `check_path(정규 경로)` + `stat` (dev, ino) 비교다. `check_path`가 링크·reparse·hard link·특수 파일을 거부하므로 resolve 생략은 R16과 판정이 같다. 대소문자·8.3·끝 점·`\\?\`·네트워크·hard link 모두 같다(하위 검토 CONFIRMED-SAFE) |
| 시험 시간 상한 | 시험 diff 두 개에서 기존 상한(600 s, 1.5 s, 15 s, `wait(5)`, `join(10)`)을 바꾼 줄은 0이다. 새 대기는 순서 강제용 Event·barrier뿐이다 |

### 1.2 실행(비작성자, R17 정확 23 overlay + BASE 4d7b297 blob 472, 새 사본)

| 실행 | 결과 |
|---|---|
| r9 GW(warm pool G probe) LF·CRLF | 5 연산 모두 **어느 k번째 identity 확인을 실패시켜도 성공 0**이다. 확인 수는 list_plain 4, list_fenced 13, get 11, chunks 13, audit 20(R16은 16·15·13·15·22)이고, 작성자 RP-D03과 독립적으로 같다. 생성자 감사가 이미 pool을 데우므로 r8 G probe도 R17에서 같은 수였다 |
| r9 FR(외부 commit 신선도) | idle reader 재사용 뒤 get_session·sessions_page가 외부 commit PAUSED/2를 본다 |
| r9 TH(스레드 이동) | thread 3개와 main이 차례로 같은 idle reader를 재사용한다. 값은 모두 RECORDING/1이고 idle은 1~2다 |
| r7 probe 18 LF·CRLF | 18/18. D 7상태, C, r7b 5, capture 3, race 2 |
| r8 probe 57 LF·CRLF | 57/57. E 48(단일 7상태 + 결합 5상태 × 4조회), F 4, G 5 |
| 원 GS02 harness × 3(CRLF) | 24/24. `error=None`, `_fail` 0 |

**판단.**
- DATABASE_REPLACED 탐지는 약해지지 않았다. warm pool의 모든 k가 거부되고, 확인이 줄어든 만큼(R16 대비 2~12회) 남은 각 확인이 실제로 결과를 막는다.
- 작성자 OBS-1(재사용 설정 수십 µs 동안의 교체 창)은 R16의 "확인과 문장 사이" 창과 같은 종류다. 열린 handle은 기대 identity의 inode를 읽으므로 수용한다.
- 성능은 측정하지 않았다(HEAVY). 작성자 61 trace 비율(plain 1.36~1.42배, coverage 1.57~1.9배)은 원문 인용이고, CI 600 s 안 완료는 root의 원격 CI가 확인한다.
- 작성자 변이 묶음(HEAVY ①)이 아직 없어서 RP 행의 검출력은 확인하지 못했다. 이것도 종결 조건에 넣는다.

## 2. 새 발견

### U2P-R-15 · S3 OPEN — `EXPLAIN PRAGMA`가 바꾼 연결 상태가 pool에 남음

- **위치:** `_library_db.py:95-103`의 `_PLAIN_READ_HEADS`에 `EXPLAIN`이 있다. `library.py:6375`의 `_LooseSQLAccess`도 `EXPLAIN`을 readonly로 보고 R lane으로 보낸다.
- **실측**(`recheck-r9-evidence/pb01_explain_pragma.py`, 표준 sqlite3 3.45.3만 사용, 제품 import 0, 결과 `pb01-explain-pragma.json`): `mode=ro` + `query_only=ON` 연결에서도 상태가 바뀐다.
  - `EXPLAIN PRAGMA case_sensitive_like=1` 뒤 `'a' LIKE 'A'`가 1 → 0
  - `EXPLAIN PRAGMA reverse_unordered_selects=1` 뒤 그 값이 0 → 1
  - `in_transaction`은 False다.
- **결과:** `_plain_read`가 이 문장을 순수 읽기로 보므로 `_retain_reader`가 이 연결을 idle에 남긴다. `_reuse_reader`는 foreign_keys·busy_timeout·query_only만 다시 쓰므로, 이후 R 읽기의 LIKE 의미나 ORDER BY 없는 결과 순서가 바뀔 수 있다.
- **R16 대비:** 같은 문장이 1회용 R 연결에만 영향을 주고 닫혔다. 그래서 이것은 R17이 들여온 잠재 결함이다. SR17-04 처치("구조적 차단")를 이 입력이 우회한다.
- **제품 영향:** 제품 코드에 `EXPLAIN` 호출처는 0이다(grep). compat 경로로 들어오는 시험이나 향후 코드에서만 생긴다.
- **제안:**
  - `EXPLAIN`을 plain 목록에서 빼거나, 위치와 관계없이 `PRAGMA`가 들어 있으면 `=`/`(` 규칙을 적용한다.
  - RP-C05에 `EXPLAIN PRAGMA …=…` 입력 행을 더한다.

### U2P-R-16 · S3 OPEN — lane-audit의 close 단언이 공허해짐

- **위치:** `test_management_commit_isolation.py`(R17) 2080행 `assert rejections == [] and counts["connection.close"] > 0`. 이 단언이 finally 뒤로 옮겨졌다(diff 336·347행).
- **R16에서의 의미:** 같은 단언이 운영 단계(try 안)에 있었다. 제품 R 연결의 close가 ROOT·G·W·gate 밖에서 실제로 일어났다는 양성 대조였다.
- **R17에서의 의미:** finally 안에서 시험 자신이 연 probe 연결(2036행 `sqlite3.connect(...)`)이 감사가 켜진(armed) 채 닫힌다(2074행). 그래서 계수는 제품 close가 하나도 없어도 1 이상이다.
- 기능 단언이 사라진 것은 아니다. 하지만 감사 시험이 고정하던 양성 관측이 빠졌다.
- **제안:**
  - probe를 감사 밖에서 열고 닫거나, probe close 전 계수를 snapshot한다.
  - 운영 중 `_raw()` R close(store read transaction)와 close 단계의 idle R close를 각각 양성으로 단언한다.

### U2P-R-17 · S3 OPEN — 안전 논증의 handle 결속 서술과 ABA 노출

- **서술의 부정확함.** `safety.md` §2는 "재사용 연결은 처음 열 때 (2)·(3)으로 확인한 inode의 handle을 그대로 쓴다"고 쓴다. 그러나 `_open`의 사후 확인(`_library_db.py:871`)은 handle이 아니라 경로의 (dev, ino)를 본다.
- **반례 순서:** connect 시점에 경로가 B로 바뀌었다가 사후 확인 전에 A로 돌아오면(ABA), B에 결속된 handle이 확인을 통과한다. R16은 그 handle을 1회 쓰고 닫았지만, R17은 pool에 남겨 수명 동안 재사용한다.
- **도달 가능성(하위 검토, 코드 확인):** 제품 형태에서는 도달할 수 없다.
  - 세 owner(Library `library.py:400-404`, ContentStore `store.py:327-334`, JobStore `jobs:174-182`)가 모두 legacy 연결을 열어 두고, 그 연결은 `_close_native`에서만 닫힌다.
  - SQLite Windows VFS는 `FILE_SHARE_DELETE` 없이 열기 때문에, owner가 OPEN인 동안 DB나 상위 디렉터리를 rename·교체할 수 없다. [정적 지식, 실측 아님]
  - 남는 경로는 위협 모형 밖이다(같은 사용자의 DOS device 재정의, legacy 없는 시험 owner).
- **제안:**
  - 논증 문장을 "경로가 처음 열 때와 사후 확인 때 같은 (dev, ino)였던 handle"로 바로잡고, 위 도달 불가 근거를 적는다.
  - 선택: legacy 연결이 있는 owner에서만 retain하는 1줄 강화.

## 3. U2P-R-11·13·14 종결 근거

- **U2P-R-11**
  - 제품: page proof에서 journal 이름·존재 확인의 `OSError`·`ValueError`를 `journal_error`로 미루고, version 검사(`Unsupported library schema`)와 `history_error` 뒤에 던진다. 비page는 R16과 같다(즉시 거부). r8에서 제안한 방식과 같다.
  - 실행: r8 E probe 48행 LF·CRLF 일치. `tmp_uv2-sessions_page`와 `tmp_uv2-list_sessions`는 R16·R15에서 FAIL이었고 이제 PASS다.
- **U2P-R-13**
  - 시험: `requested_end`를 기록한다. `extension = inject_end − max(requested_end, enqueue)`(주입 M1이 leading M일 때)만 Δ에서 빼고, `assert 0 ≤ extension ≤ delta_raw`를 둔다. residual은 원래 Δ로 계산한다. 1.5 s 판정은 그대로다.
  - 실행(r8 진단 plugin `i10_delay.py` 재사용, R17 시험):

    |관측 지연|hold|Δ raw → 연장분 → 판정 Δ|결과|
    |---|---:|---|---|
    |0 s|1.000|0.304 → 0 → 0.304|PASS|
    |0.6 s|1.317|0.658 → 0.317 → 0.341|PASS|
    |2.0 s|2.745|2.026 → 1.745 → 0.281|PASS(R16은 `PERFORMANCE_DELTA_EXCEEDS_1_5` FAIL)|

  - 빠지는 것은 시험이 만든 hold뿐이다. 요청 hold, M1 자체 commit·반환, handoff는 Δ에 남는다. 작성자 초안 실행에서 제품 M COMMIT +1.5 s는 FAIL이었다(원문 인용, 재실행 안 함).
- **U2P-R-14**
  - 시험: `_d08_order`가 두 순서를 강제하고, `_d08_order_facts`가 순서 발생을 사실로 단언한다. root 판정의 "두 명시 행 또는 강제 순서, 손 기대"를 충족한다.
    - mark-first: writer 주기 health를 sealer 표시 뒤로 늦춤
    - fence-first: writer health COMMIT 직후 root를 시험이 잡음
  - 실행: r8 D08 계측 harness(`test_management_deadline(8)` 호출)를 CRLF로 5회 돌렸고 5/5 PASS다. 회차마다 fence 12회이고 sealer 표시 순서가 같았다(fence-first에서 마지막 sealer 표시가 `SESSION_OPERATION_IN_PROGRESS`로 거부).
  - 관찰: 제품이 거부된 marking을 재시도할지는 root 판단 사항으로 남는다(작성자 보고 §3, 하위 검토 PB-OBS-4). fence-first 순서는 global subtraces를 생략하지만, mark-first 순서가 그것을 계속 수행한다.

## 4. 관찰(발견으로 세지 않음)

- **PB-OBS-1:** R loan에서 `_check()`로 raw handle을 얻는 통로가 남아 있다. 지금 모듈 밖 R 호출은 0이다. 향후 회귀를 막으려면 AST 시험으로 "모듈 밖 R raw 사용 = `_raw()`만"을 고정하기를 권한다.
- **PB-OBS-2:** `_retain_reader`의 append와 return 사이에 비동기 예외가 나면 닫힌 연결이 idle에 남을 수 있다. 실질 위험은 낮다.
- **PB-OBS-3:** 재사용 때 `busy_timeout` 재적용은 Python 문장 cache와 flag PRAGMA의 재준비에 기댄다. 지금은 안전하지만 고정하는 행이 있으면 좋다.
- **HEAVY 대기:** 작성자 HEAVY ①(변이 24개)·②(CRLF 사본 depth-4 node 시간)과 root 원격 CI(fb55c83의 전체 suite·coverage·wheel·depth-4) 결과를 이 재확인 뒤에 받아 U2P-R-12를 판정한다.

## 5. 실행 결과

**실행 방식.** 각 사본 선택은 1회이고 자동 retry는 0이다.
- 부모는 제품을 import하지 않고, 물리 interpreter를 직접 자식으로 띄웠다. 선택 노드를 정확히 대조했고, 실행 전후 선언 파일 raw가 같았다.
- `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단을 썼다. TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r9\`다.
- 사본은 `prepare.py`(R17 spec, BASE 4d7b297 blob 472 git id 대조)로 만들었다. CRLF는 `.py`만 바꿨다.
- 메모리 gate는 RAM 8 GB·커밋 3 GB다(`memory-gate.json`).

|실행|수집|PASS|FAIL|부모 wall(s)|
|---|---:|---:|---:|---:|
|probes18 LF / CRLF|18 / 18|18 / 18|0|9.0 / 8.3|
|r8probes LF / CRLF|57 / 57|57 / 57|0|19.7 / 22.5|
|r9probes LF / CRLF|7 / 7|7 / 7|0|14.9 / 14.1|
|i10-r17-d0 / d06 / d20|1 / 1 / 1|1 / 1 / 1|0|26.5 / 29.6 / 21.9|
|d08-repeat-crlf|5|5|0|119.3|
|gs02-eight-1/2/3(CRLF)|8 / 8 / 8|8 / 8 / 8|0|95.9 / 88.4 / 110.4|

- **관측:** `recheck-r9-evidence/retained/`(GW·FR·TH, E·F·G, D·C·CAP·RACE, I10 profile, D08 회차 로그, GS02 24행)
- **PB-01 실측:** `pb01-explain-pragma.json`
- **무효 실행:** 없다.
- **도구 오류:** 입력 hash 기록 스크립트를 heredoc으로 넘길 때 백슬래시가 망가져 SyntaxError가 2번 났다(시험 전). 파일로 다시 써서 실행했다.

## 6. 미실행·한계

- 전체 suite, coverage, wheel, depth-4 node, 변이 묶음은 실행하지 않았다(HEAVY, root·작성자 소관).
- 실 3.11, 원격 CI, 실장비·음성·모델·네트워크는 다루지 않았다.
- OS 수준 파일 교체(Windows 공유 모드)와 OP_Expire 동작은 정적 지식이다. 실측은 EXPLAIN PRAGMA 1건뿐이다.
- 하위 검토는 `drafts/`·`mutants/`·`perf/`·RP 전수를 읽지 않았다. RP는 C01~C05와 helper만 읽었다.
- 쓰기 범위는 이 문서, `recheck-r9-evidence/`, C: TEMP뿐이다. Git, 공유 src/tests/docs, FIX-R17 산출, 배정표, 자동 메모리에는 쓰지 않았다.


## Product review R10 - verbatim

**HOLD(U2P-R-12 원격 CI 대기) — OPEN: S0 0 / S1 0 / S2 1 / S3 1.**
- **CLOSED:** U2P-R-15·16·17
- **MP8 생존:** 설계 동치로 수용한다.
- **새 발견 U2P-R-18(S3):** `safety.md:61`의 줄 번호가 다른 판 기준이다. 문서 1줄 정정으로 끝난다.
- **U2P-R-12(S2):** 정확 tree fb55c83 core 3.11 원격 CI 결과를 root가 알려 주면 판정한다.

G04-F3-HOLD-U2-PRODUCT-RECHECK-R10 비작성자 재확인이다(root 배정 r38 (2)).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R17·R18 작성자 rcy-claude-pa(w5:pA)가 아니다. D06 예외(같은 모델)이며 자기 최종 승인은 0이다.
- **하위 에이전트·Workflow:** 0개다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| FIX-R17 갱신 보고 `fix-r17/report.md` | `39a336b2…`(변이 24개 중 23 KILLED, MP8 SURVIVED) |
| FIX-R17 변이 결과 `fix-r17/mutants/results-r17.json` | `ac905f19…`. 집계를 다시 셌다: KILLED 23, SURVIVED 1(MP8), CONTROL-PASS 1 |
| FIX-R18 보고 `fix-r18/report.md` | `caf4626f…` |
| FIX-R18 spec `spec-exact23-r18.json` | `6d958ba3…`(base ddbb909, 23 파일) |
| FIX-R18 문서 | `safety.md` `f998b63f…`, `case-space.md` `b45d9fcc…` |
| FIX-R18 변이 결과 `mutants/results-r18.json` | `17425e9d…` |
| 직전 재확인 `recheck-r9.md` | `d7f03b69…` |

R17 → R18 제품 차이: `_library_db.py`의 `_PLAIN_READ_HEADS`에서 `"EXPLAIN"` 1개를 빼고 주석 2줄을 더한 것뿐이다(원문 diff 확인). 그 밖의 제품 파일은 byte가 같다.

## 판정 요약

| ID | 심각도 | 상태 | 근거 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **OPEN(CI 대기)** | 안전성은 r9에서 수용했다. 종결 조건은 원격 CI다(§4) |
| U2P-R-15 | S3 | **CLOSED** | 코드·행·독립 e2e·변이 모두 확인했다(§1) |
| U2P-R-16 | S3 | **CLOSED** | 단계별 양성 단언, probe 분리, 독립 변이 2개 KILLED(§2) |
| U2P-R-17 | S3 | **CLOSED** | 서술을 정정했고 도달 불가 근거를 적었다. 그 근거 중 Windows 공유 모드를 이번에 실측했다(§3) |
| MP8 | — | **동치 수용** | `_retain_reader` 호출처가 1곳이고, 그 앞에서 같은 조건이 이미 보장된다(§5) |
| **U2P-R-18** | S3 | OPEN | `safety.md:61`이 "R17 후보 `_library_db.py:862`, `:873`"이라 쓰지만, R17에서 두 확인은 860·871행이다. 862·873은 R18 번호다(§3) |

## 1. U2P-R-15: EXPLAIN 연결 상태의 pool 잔존

**코드.** R18 `_library_db.py:95-105`의 `_PLAIN_READ_HEADS`는 SELECT·WITH·VALUES·BEGIN·COMMIT·END·ROLLBACK이고 EXPLAIN이 없다. `EXPLAIN` 머리(대소문자 무관)와 앞 주석이 붙은 문장은 모두 `_plain_read`가 False를 낸다. 그래서 `_note`가 `reusable=False`를 세우고, loan은 R16처럼 닫힌다.

**우회 경로 점검(원문).**
- R loan 위의 실행 경로는 세 가지이고, 모두 실행 전에 `_note(sql)`를 부른다.
  - `_ConnectionLoan.execute`·`executemany`(:633·:639)
  - `_SQLAccess.execute`(:1207·:1211)
- `_SQLAccess.executemany`는 `self.loan`이 없으면 `WRITE_LANE_REQUIRES_PERMIT`로 거부한다. 읽기 구간의 view는 `loan=None`이다(`library.py` `_sql_section`: write가 아니면 loan을 만들지 않음).
- 모듈 밖 `_check()` 4곳은 모두 L·M·W lane이다.
  - `store.py:407`, `jobs/__init__.py:283`: L
  - `library.py:986`: write view
  - `library.py:6404`: `_native` M/L
- R raw는 `_raw()` 두 곳(store·jobs)뿐이다. R이 `_note`를 거치지 않는 경로는 0이다.
- compat `_LooseSQLAccess`(`library.py:6375`)는 여전히 EXPLAIN을 R로 보낸다. 다만 그 loan이 닫히므로 상태가 남지 않는다. 아래 e2e로 확인했다.

**독립 e2e**(`probes/test_review_r10.py`, 제품 compat 경로 `Library._db` 그대로, 손 oracle은 SQLite 기본값). 순서는 다음과 같다.
1. pool을 데운다.
2. EXPLAIN 문장을 1회 실행한다.
3. `SELECT 'a' LIKE 'A'`와 `PRAGMA reverse_unordered_selects`를 3회씩 읽는다(상한 2인 pool을 모두 지나감).

| 문장 | R17 overlay | R18 LF / CRLF |
|---|---|---|
| `EXPLAIN PRAGMA case_sensitive_like=1` | **FAIL**: 이후 LIKE `[0, 0, 0]` | PASS: `[1, 1, 1]` |
| `EXPLAIN PRAGMA reverse_unordered_selects=1` | **FAIL**: 이후 reverse `[1, 1, 1]` | PASS: `[0, 0, 0]` |
| `EXPLAIN QUERY PLAN SELECT …` | PASS(상태 변경 없음) | PASS |

- 즉 r9에서 표준 sqlite3로만 보인 결함이 R17 제품 경로에서 그대로 재현된다. R18에서는 사라진다.
- 작성자 행 RP-C05는 EXPLAIN loan 1개, view 2개, 양성 대조 SELECT, 분류 손 표 15행을 둔다. LF·CRLF PASS다(`rows-r18-*`).

**변이 M-c(EXPLAIN 복귀)** = 작성자 MR15. **KILLED**: RP-C05 7062행과 내 e2e 2행.

## 2. U2P-R-16: lane-audit close 단언

**시험**(R18 `test_management_commit_isolation.py`, diff 원문).
- **운영 단계:**
  - `content.list_revisions` 전후 close 증가를 `operational_closes > 0`과 `rejections == []`로 단언한다(store read transaction의 `_raw()` R).
  - `library.get_session` 뒤 idle reader가 1개 이상인지 단언한다.
- **close 단계:**
  - probe close 증가 == 1(시험 자신의 몫을 분리)
  - store close 동안 증가 ≥ idle 수
  - 기록한 idle 연결이 모두 닫혔는지(`execute`가 `ProgrammingError`)
- r9에서 지적한 "시험 자신의 probe close만으로 참"이 구조적으로 막혔다.

**독립 변이**(내 정의, 작성자 MR16a·b와 같은 지점, LF 1회).
- **M-a**(`_raw()`가 `reusable=False`를 세우지 않음): **KILLED**. lane-audit 2066행 `assert (0 > 0)`
- **M-b**(`_close_native`가 idle을 닫지 않고 목록만 비움): **KILLED**
  - RP-E04 7133행: WAL 파일이 남음
  - lane-audit 2098행: `5 >= 1 and False`. 계수 조건은 통과하고 닫힘 직접 확인이 잡는다. 작성자 보고와 같다.

| 실행 | 결과 |
|---|---|
| rows-r18-lf / crlf(RP-C05·RP-E04·lane-audit + e2e 3) | 6/6 / 6/6 PASS |

## 3. U2P-R-17: 안전 논증 서술

**정정 내용**(`safety.md` R17 → R18 diff 원문).
- handle을 "connect 직전(2)과 직후(3)에 경로가 기대 (dev, ino)였던 handle"로 바로잡았다.
- ABA 반례와 R16 대비 노출 증가(1회 읽기 → handle 수명)를 적었다.
- 도달 불가 근거를 적었다: 세 owner의 legacy와 Windows 공유 모드.
- 선택 강화를 적용하지 않은 이유와 root 결정 사항을 밝혔다.
- r9 제안과 맞는다. 세 owner의 legacy 인용(`library.py:402-404`, `store.py:328-334`, `jobs/__init__.py:174-182`)은 R18 원문과 맞는다.

**Windows 공유 모드 실측**(`rename_probe.py`, 표준 sqlite3 3.45.3만 사용, 제품 import 0, 결과 `rename-probe.json`). WAL 쓰기 연결과 `mode=ro` 읽기 연결이 열린 동안의 결과는 다음과 같다.

| 시도 | 결과 |
|---|---|
| DB rename | 거부(PermissionError, winerror 32) |
| 다른 파일로 replace | 거부(winerror 5) |
| 상위 폴더 rename | 거부(winerror 5) |
| unlink | 거부(winerror 32) |
| 연결을 닫은 뒤 rename | 허용 |

- 이로써 `safety.md`가 "정적 지식이고 실측이 아니다"라고 둔 전제가 이 장비에서 실측으로 뒷받침된다.
- 작성자가 다음 판에서 이 실측을 인용할 수 있다. 다른 Windows 판·파일 시스템·네트워크 드라이브는 확인하지 않았다.

**U2P-R-18(S3, 새 발견).**
- `safety.md:61`은 "`_open`의 두 확인(R17 후보 `_library_db.py:862`, `:873`)"이라고 쓴다.
- R17 후보에서 두 `identity.check()`는 860·871행이고(`grep -n`), 862·873은 R18 번호다.
- 같은 문서 머리말(3~8행)은 "줄 번호는 R17 후보 기준"이라 선언하므로 서로 어긋난다. 작성자 보고 §2의 `:862`·`:873`도 기준 판을 밝히지 않았다.
- **제안:** "R17 `:860`·`:871`(R18 `:862`·`:873`)"으로 고친다.

## 4. U2P-R-12(S2): 남은 조건

- R18은 재사용 경로에서 EXPLAIN 분류만 바꾼다(제품 호출처 0).
- **회귀 확인:** r9 probe 7행(warm pool의 모든 k번째 identity 실패 거부, 외부 commit 신선도, 스레드 이동)을 R18 위에서 다시 돌렸고 LF 7/7 PASS다.
- **종결 조건(r9와 같음):**
  - 정확 tree fb55c83 원격 CI의 core 3.11 결과(G05-TRACE depth-4 node의 600 s 안 완료, 전체 suite 통과)
  - 변이 묶음 결과: 이번에 결과 파일로 확인했다(23/24, MP8 동치)
- CI는 R17 정확 tree다. R18 정확 tree로 다시 CI를 돌릴지는 root가 정한다. 차이는 분류 1줄과 시험 2파일이라 성능 영향은 없다고 본다(추론).

## 5. MP8: retain의 트랜잭션 확인 생략

**변이:** `_retain_reader`(R18 `:917-927`)의 첫 두 줄 `if connection.in_transaction: return False`를 지운다.

**동치 논증(원문 확인).**
1. `_retain_reader` 호출처는 `_ConnectionLoan.release`(:752) 1곳뿐이다(`grep`).
2. release는 그 전에 다음을 차례로 한다(:739-745).
   - `if connection.in_transaction: connection.rollback()`
   - `native_debt = connection.in_transaction`
   - 남아 있으면 `_LaneError("TRANSACTION_CLEANUP_PENDING")`. 이 예외는 `errors`로 들어간다.
3. `_retain_reader`는 `not errors and primary is None and self.reusable`일 때만 불린다(:750). 그 사이에 실행되는 SQL이 없다.
4. loan은 그 시점까지 `slot.mutex`를 쥐고 있다(:764에서 놓기 전). R 연결은 loan 전용이라 다른 스레드가 같은 handle을 쓰지 않는다.

그러므로 호출 시점에 `connection.in_transaction`은 항상 False이고, 변이는 관측 가능한 차이를 만들 수 없다.

- **조건:** 이 동치는 "호출처 1곳"이라는 현재 구조에 의존한다. 확인을 지우지 말고 방어 코드로 두는 것이 맞다(작성자도 동치로 분류만 했다).
- **선택:** 변이 점수를 24/24로 만들려면 `_retain_reader`를 직접 부르는 단위 행(트랜잭션 중인 R 연결 → False)을 하나 둘 수 있다. 필수는 아니다.
- **관찰:** case-space r17 §4 표(79행)는 MP8의 목표 행을 "B03(rollback 실패 주입)"으로 적었다. 그런데 rollback이 실패하면 errors가 생겨 retain에 닿지 않으므로 B03은 MP8을 잡을 수 없다. 같은 문서 89행의 "동치 예상"이 맞다. 표의 목표 열은 설계 초안이 남은 것이다.

## 6. 실행 기록

**실행 방식.** 사본마다 선택한 node를 1회 실행했고, 자동 retry는 0이다.
- BASE는 `git archive ddbb909`다. blob 단위로 `git ls-tree`와 대조했고, 23개 경로의 기존 blob이 4d7b297과 같은지도 확인했다.
- 그 위에 R18(또는 비교용 R17) 정확 23 LF overlay를 얹었다. CRLF는 `.py`만 바꿨다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 전후 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 audit 차단을 썼다.
- TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r10\`다.
- 메모리 gate는 RAM 8·커밋 3이다(시작 때 RAM 11.6 GB, 커밋 8.1 GB). 동시 시험 프로세스는 1개다.
- **변이 실행의 HEAVY 분류:** 3개 × 6 node, 각 8 s 안이었다. 작성자 R18 변이와 같은 가벼운 규모로 보고 HEAVY 요청 없이 돌렸다. root가 이 분류를 받아들이지 않으면 참고로만 써 달라.

| 실행 | 결과 | wall(s) |
|---|---|---:|
| e2e-r18-lf / crlf | 3/3 / 3/3 PASS | 5.2 / 4.8 |
| e2e-r17-lf(비교) | 2 FAIL(67행, 예상) / 1 PASS | 4.6 |
| rows-r18-lf / crlf | 6/6 / 6/6 PASS | 7.6 / 7.4 |
| mut-M-a / M-b / M-c | 1 / 2 / 3 FAIL(모두 목표 단언) | 7.7 / 7.9 / 8.2 |
| r9probes-r18-lf | 7/7 PASS | 11.0 |

- **도구 hash:** `prepare.py` `e18bb748…`, `runner.py` `170edaf7…`, `probes/test_review_r10.py` `0f44741f…`, `rename_probe.py` `dca66b8b…`(결과 `rename-probe.json` `84f181ab…`)
- **보존:** 관측은 `recheck-r10-evidence/retained/`, 실행별 `phases.jsonl`·`results.xml`·`audit.json`이다. 사본 tree와 TEMP는 지웠다.

## 7. 미실행·한계

- 전체 suite, coverage, wheel, depth-4 node, 24 변이 묶음 재실행은 하지 않았다(HEAVY, root·작성자 소관). 변이 묶음은 결과 파일 집계만 다시 셌다.
- 3.11 실행, 원격 CI, 실장비는 다루지 않았다. Windows 공유 모드는 이 장비의 로컬 NTFS 1건만 실측했다.
- 쓰기 범위는 이 문서, `recheck-r10-evidence/`, C: TEMP다. 그 전에 쓴 (1)의 산출 `build/gs-p01a/publish/docs-review-pb-r2.md`도 있다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.


## Product review R11 - verbatim

**HOLD(U2P-R-12: R20·R21 gate CI 3.11 대기) — OPEN: S0 0 / S1 0 / S2 1 / S3 3.**
- **U2P-R-18:** CLOSED.
- **R19 (A):** 안전 논증은 수용한다. 독립 실측에서 R18 대비 차이는 정확히 판정이 수용한 한 가지뿐이다.
- **R19 E1·W, R20 분할:** 수용한다.
- **R20 (P):** 낡거나 교체된 index는 전체 검증을 거친다. 정적 반례 0건이고, MR20-P4 동치는 성립한다.
- **(보충) R21 T1:** 실제 손실을 덮지 않는다. 기록이 있는 writer의 journal·pcm 삭제(음성 대조 12행)는 R21 gate tree에서 모두 T1 단언으로 FAIL한다. 기록 0건 writer의 journal 결손은 받아들여지고 복구도 통과한다.
- **새 발견 S3 3건:**
  - U2P-R-19: safety §8 서술 정밀도
  - U2P-R-20: (P) 조건 2개의 행 공백(M-P9·M-P10 생존)
  - U2P-R-21: T1 단언을 고정하는 상시 음성 대조 행이 없다(단언을 지운 변이가 정규 120행을 통과할 수 있고, 내 대조 4행 중 2행에서는 그 단언이 유일한 방어)

G04-F3-HOLD-U2-PRODUCT-RECHECK-R11 비작성자 재확인이다(root 배정 r57).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R19·R20 작성자 rcy-claude-pa(w5:pA)가 아니다. D06 예외이며 자기 최종 승인은 0이다.
- **하위 에이전트:** 1개를 썼다(Agent 도구, (P) 적대적 정적 검토, `recheck-r11-evidence/p-review-sub.md` `5f6b565f…`). Workflow는 0이다. 결론은 원문과 내 변이 실행으로 확인한 것만 넣었다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 판정 `g04-f3-hold-u2-scope/decision-r20.json` | `22d25708…` |
| FIX-R19 보고 / FIX-R20 보고 | `4d4ab019…` / `678758e6…` |
| R20 spec `spec-exact24-r20.json` | `e0fa1e19…`(base ddbb909, 24파일) |
| R20 `_library_db.py` | `ca06e347…`(R19와 같음) |
| R20 `library.py` | `0c6ad96e…`(R19 `e8a381ca…` 대비 (P)) |
| R20 `safety.md` / `case-space.md` | (fix-r20) §7·§8 / §9 |
| R18 spec(비교용) | `6d958ba3…` |

## 판정 요약

| ID·항목 | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **HOLD** | 종결 근거는 R20 gate CI의 3.11 결과와 R19 gate의 G17-C-067~069(pA 분석 중)다. 로컬 근거(작성자 HEAVY: shard 47.3~48.8 s, 합계 191.3 s)는 인용만 했다 |
| U2P-R-18 | S3 | **CLOSED** | safety.md 63행이 세 판의 번호를 모두 적는다: "R17 `:860`·`:871`, R18 `:862`·`:873`, R19 `:883`·`:895`". R19 원문의 `_open` 두 `identity.check()`는 883·895행이다(grep, 882·894행은 새 `check_path`) |
| R19 (A) 결속 때만 조상 junction 거부 | — | **수용** | §1 |
| R19 E1 중복 `check_path` 제거 | — | **수용** | `safe_path`가 마지막에 `check_path(candidate)`를 부른다(`_safe.py` BASE 145행). 제거된 줄은 같은 경로를 다시 검사하던 순수 중복이다 |
| R19 W 두 번째 관측 restamp | — | **수용** | §2 |
| R20 (P) 관리 사전 검증 재사용 | — | **수용** | §3 |
| R20 depth-4 4-node 분할 | — | **수용** | §4 |
| **U2P-R-19** | S3 | OPEN | safety.md §8의 조건 목록·근거·'범위 밖' 서술이 코드보다 좁거나 부정확하다(§3.3) |
| **U2P-R-20** | S3 | OPEN | (P)에서 동작을 바꾸는 조건 2개(`memo.journal is None`, 현재 stamp stat 오류 → 재사용 안 함)에 행이 없다. 지운 변이 M-P9·M-P10이 작성자 행 14개를 모두 통과한다(§3.4) |

## 1. R19 (A): 사용 때 identity 확인 경량화

**코드**(diff 원문).
- `_DatabaseIdentity.check`는 `os.lstat(self.path)` 1회 → `_final_component(info)`(check_path의 구성요소 규칙: 링크·reparse, hard link, 특수 파일) → (dev, ino) 비교다.
- `_open`은 connect 앞(882)과 configure 뒤(894)에 `check_path(self.identity.path)`를 둔다.
- `identity.check()` 2회(883·895)는 그대로다.
- `read()`(119~123, owner 생성)는 `check_path` + `resolve(strict)` + stat으로 그대로다.

**독립 실측**(`probes/test_review_r11.py` `03896b5e…`, 실제 NTFS).
- `_DatabaseIdentity.read()` 뒤 경로를 바꾸고 사용 확인(`check`)과 결속 확인(`check_path`)을 각각 본다.
- 같은 모듈을 R18 tree와 R20 tree에서 돌렸다. 둘 다 7/7 PASS다(R18 행은 기록만 하고 use 단언은 하지 않는다).

| 사건 | R18 use | **R20 use** | 결속(`check_path`) |
|---|---|---|---|
| 그대로 | ok | ok | ok |
| 파일 교체(os.replace) | DATABASE_REPLACED | DATABASE_REPLACED | ok |
| hard link 추가 | ValidationError(Hard-linked) | ValidationError(Hard-linked) | 거부 |
| **조상 junction → 같은 파일** | ValidationError(reparse) | **ok** | 거부 |
| 조상 junction → 다른 파일 | ValidationError(reparse) | **DATABASE_REPLACED** | 거부 |
| 마지막 구성요소가 junction | ValidationError(reparse) | ValidationError(reparse) | 거부 |
| 삭제 | FileNotFoundError | FileNotFoundError | ok |

- **판단.** R18 대비 사용 시점 의미 변화는 "같은 파일을 가리키는 조상 junction"을 받아들이는 것 하나다. decision-r20 1_A가 수용한 바로 그것이다.
  - 같은 파일이므로 열린 handle과 결과가 달라질 일이 없다.
  - 결속 시점(`read`·`_open`)에서는 여전히 거부한다.
- **다른 파일을 가리키는 조상 redirection:** 오류 종류가 바뀐다(ValidationError → `_LaneError("DATABASE_REPLACED")`). 그래도 사용 시점에 거부된다. safety §7.2 "조상을 다른 파일로 돌리는 링크·reparse → (dev, ino) 변화로 거부"와 맞다.
- **도달 가능성:** 작성자 ID03(열린 동안 상위 rename이 PermissionError)과 내 r10 `rename-probe.json`(DB rename·replace·unlink·상위 폴더 rename 모두 거부)이 같은 결론이다. 제품 owner가 OPEN인 동안에는 이 표의 조상 사건을 만들 수 없다.
- **확인 횟수·위치:** r9 warm-pool GW probe를 R20에서 다시 돌렸다. k번째 확인 실패마다 fail-closed였고, 확인 수는 list_plain 4, list_fenced 13, get 11, chunks 13, audit 20으로 R17과 같다. safety §7.2 "횟수와 위치는 R18과 같다"를 독립 확인했다.
- **관찰:** connect 뒤 `check_path`(894)를 지운 내 변이 M-A6은 작성자 R19·R20 행과 내 r9·r11 probe 28개를 모두 통과했다. 이 검사가 따로 잡는 것은 "connect 창 안에 생긴 같은 파일 조상 junction"뿐이다. 다른 파일 redirection은 895의 (dev, ino)가 잡는다. 그래서 위 판단(같은 파일은 무해)과 같은 근거로 사실상 동치로 보고 발견으로 세지 않는다.

## 2. R19 E1·W

- **E1:** `_list_journal`에서 `safe_path(self.root, "deletion-journal")` 바로 뒤의 `check_path(journal)`를 뺐다. `safe_path`는 마지막에 `check_path(candidate)`를 부르므로(`_safe.py` 145행) 같은 경로를 두 번 검사하던 중복이다. 작성자 E1 행(안정 전 1회·안정 뒤 2회)과 MR19-E1 KILLED가 계수를 고정한다.
- **W:** `_writer_intent`의 두 번째 관측만 thread-local `_writer_revisit.on` 아래에서 `_journal_restamp()`(`os.stat(root / "deletion-journal")`, safe_path 없음)를 쓴다. flag는 `finally`에서 끈다.
  - 디렉터리 교체나 junction redirection은 (dev, ino, mtime)을 바꾸므로 cached-names 조건(`stamp == _intent_stamp`)이 깨진다. 그러면 목록 경로로 가고, 거기서 `safe_path`가 다시 전체를 검사한다.
  - 작성자 W1(검사 1회·표식 잔존 0)과 W2(두 관측 사이 `.tmp-` 게시를 봄)가 PASS이고, MR19-W1·W2가 KILLED다.

## 3. R20 (P): 관리 사전 검증 재사용

### 3.1 코드(R20 `library.py`, 원문 확인)

- **재사용 판단 `_verified_health_index()`(3244~3276):** 다음 중 하나라도 해당하면 None이다.
  - 기억 None
  - 닫힘
  - history 없음
  - 미안정
  - 내용 실패
  - **`memo.journal is None`**
  - `_intent_failure`
  - 세대 불일치
  - epoch 불일치
  - index 객체 불일치
  - stamp None, 또는 `_intent_stamp`와 다름
  - 현재 `_journal_stamp()`와 다름(stat 오류도 None)
- **생략 시점(3180~3184):** root(`self._mutex`) 안에서 판단한다. None이면 root 밖에서 기존 `_journal_prefetch(fresh=True)`다.
- **결정 시점(3212~3218, D/C 구간 = 같은 `self._mutex`):** `self._verified_health_index() is verified`, `verified.journal is not None`, 이 세션 세대 == `known.journal_generation`이다. 아니면 HISTORY_UNAVAILABLE이다.
- **기억 기록:** 비캡처 최상위 호출이 fresh 관측을 `_accept_observation`으로 받아들인 직후(3224)뿐이다.

### 3.2 "낡거나 교체된 index는 전체 검증을 거친다" — 성립

하위 검토가 반례 0건이라고 보고했고, 나는 다음을 원문으로 확인했다.
- **조건 필드는 단조다.** `_history_version`은 `+= 1`만 있다(5213 등). 그래서 무효가 된 기억은 되살아나지 않는다.
- **journal 쓰기는 `_publish_intent` 하나다.** 5229행 쓰기 전에 5213행 `_history_version += 1`이 있고, 메모리 index 제자리 수정(5247)도 그 뒤다. 따라서 프로토콜 안의 모든 journal 변화는 세대 조건으로 막힌다.
- **작성자 P2~P7:** stamp·세대·미안정·다른 게시·객체 교체·판단과 결정 사이 교체가 모두 전체 검증 또는 거부로 가는 것을 R20 tree에서 LF·CRLF로 다시 돌렸고 PASS다. P8은 재사용 경로의 세션 세대 비교다.
- **MR20-P4(epoch 조건 제거) 동치:** 성립한다. `_published_observation`을 쓰는 곳은 740·1104·5227·5658행이다.
  - 740·1104·5658은 index 객체를 바꾼다.
  - 5227은 같은 함수 첫머리 5213의 세대 증가가 막는다.
  - 서술 문제는 §3.3에 적었다.
- **BASE 대비:** 재사용 경로의 수락 조건은 BASE 관리 health(`job_authority`: 본문·목록 없이 stamp·authority만)보다 엄격하다(하위 §3). 본문을 읽는 빈도는 BASE(0회)와 R19(매회) 사이다. 게시 주기마다 첫 관리 health가 fresh로 1회 읽는다.

### 3.3 U2P-R-19 · S3 OPEN — safety.md §8 서술 정밀도

1. **조건 목록 누락:** §8.1 목록에 코드의 `memo.journal is None`(3262)이 없다. 이 조건은 동작을 바꾼다(§3.4).
2. **사건표 근거:**
   - §8.2 278행은 게시 경로로 `_set_index`를 든다. 그러나 R19·R20 `library.py`에는 이 함수가 없다(grep 0, BASE 937행에만 있음).
   - "새 index 객체(740, 1104, 5656행)"의 1104는 `_published_observation` 대입 줄이다. 객체 대입은 1106이다.
   - "journal 쓰기로 stamp가 바뀐다(5227행)"도 부정확하다. 5227 경로는 index를 같은 객체로 제자리 수정한다(5247). 파일 시스템과 무관하게 막는 것은 5213의 세대 증가다.
3. **'범위 밖'이 실제보다 좁다:** 문서는 "stamp를 바꾸지 않는 본문 제자리 수정"만 든다. 실제로 재사용이 받아들이는 범위는 "최종 디렉터리 (dev, ino, mtime)이 같은 모든 외부 변화"다. 항목 추가·삭제 뒤 `os.utime`으로 mtime을 되돌린 경우나, 디렉터리를 바꿨다 되돌린 경우가 포함된다.
   - 이는 BASE 관리 health의 범위와 같다. BASE 시험 GS11-A(`tests/integration/test_deletion_history_authority.py` 208·273·307행, "explicit unnotified window")가 이미 고정하고 있다.
   - `_index_current`보다 GS11-A를 기준으로 드는 편이 정확하다(BASE 관리 health는 `_index_current`를 쓰지 않는다).
- **제안:** §8.1에 3262 조건을 더하고, §8.2의 세 근거를 고치고, '범위 밖'을 위 범위와 GS11-A 인용으로 바꾼다. 코드 변경은 필요 없다.

### 3.4 U2P-R-20 · S3 OPEN — 동작을 바꾸는 조건 2개의 행 공백

| 조건 | 지웠을 때(정적) | 내 변이(R20 tree, 작성자 R19·R20 행 14개) |
|---|---|---|
| 3262 `memo.journal is None` | 본문 읽기 중 일시 OSError가 나면 1047~1049행에서 journal None·stamp S인 관측이 되어 수락된다. 이 조건이 없으면 그 기억이 재사용 쪽으로 가서 3216에서 매번 HISTORY_UNAVAILABLE이다. 다른 게시나 세대 변화가 올 때까지 일시 오류가 지속 거부로 굳는다(가용성) | **M-P9 생존**(14/14 PASS) |
| 3271~3275 현재 stamp의 stat 오류 → None | stat이 OSError·ValueError를 내면 3181(try 밖)에서 `_health_authority` 밖으로 분류 없이 나간다. 지금은 fresh 경로로 가서 HISTORY_UNAVAILABLE로 분류된다 | **M-P10 생존**(14/14 PASS) |

- 두 경우 모두 fail-open은 아니다. 각각 가용성 문제와 오류 분류 문제다. 그래도 조건이 지키는 동작을 고정하는 행이 없다.
- **제안:**
  - P9 행: 기억을 만든 fresh 관측에서 `_read_journal`이 OSError를 한 번 낸다. 다음 호출이 전체 검증으로 가서(1/1/2) 회복하는지 단언한다.
  - P10 행: 재사용 판단의 `_journal_stamp()`가 OSError를 한 번 낸다. 결과가 분류된 HISTORY_UNAVAILABLE 또는 전체 검증인지 단언한다.
  - 하위 검토가 든 나머지 7개 조건은 제품 경로상 중복이라 동치이므로 발견으로 세지 않는다.

### 3.5 관찰(발견 아님)

- 재사용 경로는 판단과 결정 사이의 **모든** 게시에서 거부한다. R19 fresh 경로는 더 이른 epoch의 게시를 허용했다(1098). 그래서 관리 health 3개 이상이 동시에 돌면 HISTORY_UNAVAILABLE이 나는 창이 조금 넓다. fail closed이고 다음 호출에서 회복한다.
- `_health_verified`는 직전 journal dict를 붙잡는다. verify가 root 밖에서 하려던 해제가 다음 기억 교체(root 안)로 미뤄진다. close는 기억을 비우지 않는다(객체 수거 때 해제). 안전과는 무관하며 측정하지 않았다.
- P4는 첫 관측이 2.5 s 안에 끝나야 의도대로 미안정이 된다. 느린 runner에서는 거짓 실패할 수 있다(거짓 통과는 아니다).

## 4. R20 depth-4 4-node 분할

- **diff 원문:** `trace_indexes(4, k) = indexes[k::4]`이고, node ID는 `G05-TRACE-depth-4-shard-{k+1}of4`다. 다음은 그대로다.
  - 모델과 행마다 하는 불변식 검사
  - worker의 `wait(600)`
  - 실행 ID 대조(`executed == sorted(TRACE_IDS[index] for index in indexes)`)
  - 분모 시험
- shard 크기 검사만 `len(indexes)`로 바뀌었다.
- **census `test_depth4_shards_partition_the_depth`:** [601, 600, 600, 600], 합집합 2,401, 중복 0, ID 순서 고정이다. 내 실행에서 LF·CRLF PASS였고, depth-0~2와 분모 시험도 PASS다.
- **판단:** decision-r20 3_split("한도 증가가 아니라 node당 작업량")과 맞다. node마다 600 s 한도를 갖는 것은 판정이 수용한 성격이다.
- depth-4 shard 본 실행은 HEAVY라 돌리지 않았다. 작성자 HEAVY 결과(4/4 PASS, 47.3~48.8 s)를 인용한다.

## 5. 실행 기록

**실행 방식.** 사본마다 1회, retry 0이다.
- BASE는 `git archive ddbb909`다(blob 대조).
- 그 위에 R20 정확 24 LF overlay(비교용은 R18 23)를 얹었다. CRLF는 `.py`만 바꿨다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 차단을 썼다.
- TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r11\`다.
- 메모리 gate는 RAM 8·커밋 3이다(시작 RAM 14.5 GB, 커밋 10.5 GB). 동시 시험 프로세스는 1개다.

| 실행 | 선택 | 결과 | wall(s) |
|---|---|---|---:|
| all-r20-lf / crlf | 작성자 R19 6 + R20 P1~P8 + property light 5 + r11 7 + r10 3 + r9 7 + r8 57 = 93 | 93/93 / 93/93 | 35.9 / 34.7 |
| r11-r18-lf | r11 7(R18 tree) | 7/7 | 4.7 |
| mut-M-A6 | 작성자 14 + r11 7 + r9 7 | 28/28(생존, §1 관찰) | 13.1 |
| mut-M-P9 / M-P10 | 작성자 14 | 14/14 / 14/14(생존, U2P-R-20) | 7.5 / 6.3 |
| gs02-r20-crlf | 원 GS02 harness 8 | 8/8 | 97.9 |

- **도구:** `prepare.py` `12c766e1…`, `runner.py` `3fb27082…`, `probes/test_review_r11.py` `03896b5e…`
- **보존:** `retained/`(identity·GW·EXPLAIN 관측), 실행별 `phases.jsonl`·`results.xml`·`audit.json`
- **정리:** 사본 tree와 TEMP는 지웠다.
- **변이 실행 분류:** 3개, 각 15 s 안이다. 작성자 R18~R20 변이와 같은 가벼운 규모로 보고 HEAVY 요청 없이 돌렸다. root가 받아들이지 않으면 참고로 써 달라.
- **도구 오류:** prepare 편집 중 heredoc이 `\n`을 실제 줄바꿈으로 바꿔 SyntaxError가 났다(실행 전). Edit 도구로 고쳤다.

## 6. 미실행·한계

- depth-4 shard 본 실행, 전체 suite, coverage는 돌리지 않았다(HEAVY, root·작성자 소관). 3.11 실행, 원격 CI, G17-C-067~069의 원인 분석 자체는 다루지 않았다(그 결론인 T1 시험 수정은 §7 보충에서 판정했다).
- (A)의 POSIX 경로, 네트워크 드라이브, 3.11의 `os.lstat` 경로는 실측하지 않았다. 실측은 Windows 11 로컬 NTFS, Python 3.13.1이다.
- (P) 반례 탐색은 하위 에이전트의 정적 검토와 내 원문 확인이다. 실제 thread 경합 행은 돌리지 않았다.
- 쓰기 범위는 이 문서, `recheck-r11-evidence/`, C: TEMP다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.

## 7. 보충 — R21 T1(root 대기 입력, decision-r21 `4030645f…`)

**대상.**
- FIX-R21 보고 `fix-r21/report.md` `dfcf3c59…`, 분석 `analysis.md` `d8bee15f…`
- 판정 T1 채택(T2는 후속 G17-C-STAGE14)
- R21 정확 25파일 gate `18f9ca0204717d00c0da17ba08d4e95248a672d6`(parent ddbb909). gate의 `tests/integration/test_append_durability_crash.py` LF `b8792d15…`는 후보와 같다.

**T1 diff(6줄, `fix-r21/g17.diff`).** writer 폴더에 `audio.pcm`이나 `blocks.jsonl`이 없으면 `assert info["records"] == []` 뒤 `continue`한다. 그 writer는 기대 sequence를 내지 않는다.
- `records`는 자식 프로세스의 계측 writer가 journal 기록을 쓸 때마다 남긴 값이다(시험 69·96행). 파일을 읽어 만든 값이 아니다.
- 따라서 "snapshot 때 journal에 기록이 있었던 writer"의 결손은 이 단언으로 FAIL한다.
- journal을 아예 만들지 못하는 제품 회귀는 그 track의 기대가 비어 뒤쪽 `assert values in ([0], [0, 1])`에서 FAIL한다.

**독립 대조**(`probes/g17_t1_tail.py` `f4fa66c1…`, `prepare_t1.py` `e85d3645…`).
- 방식: gate 시험 모듈을 바이트 그대로 복사한 변형에 행을 덧붙였다. 덧붙인 행은 `shutil.copytree` 직후 한 writer의 파일 하나를 지우고, **바꾸지 않은 원 행 함수**를 그대로 부른다.
- 사례: (1 track, stage 5, kill), (2, 10, kill), (2, 13, sync-prefix), (2, 7, tear)
- tree: R21 gate archive(blob 대조)

| 손상 | R21 gate(T1) LF·CRLF | T1의 `records == []`를 지운 변이 |
|---|---|---|
| 첫 기록 writer의 journal 삭제(4) | **4/4 FAIL**, 모두 `assert info["records"] == []` | 4/4 FAIL(뒤쪽 `values in ([0], [0, 1])`) |
| 첫 기록 writer의 pcm 삭제(4) | **4/4 FAIL**, T1 단언 | 4/4 FAIL(뒤쪽 단언) |
| **마지막 기록 writer**의 journal 삭제(4) | **4/4 FAIL**, T1 단언 | **2/4만 FAIL**(1t-s5: `values`, 2t-s13: `actual in allowed`). **2t-s10-kill·2t-s7-tear는 통과**: 손실이 다른 어느 단언에도 걸리지 않는다 |
| 기록 0건 writer의 journal 삭제(4) | 4/4 PASS(해당 writer가 있는 2사례는 staging writer 1개씩 삭제 뒤 복구 통과, 없는 2사례는 손상 0) | 4/4 PASS |
| 원 행 G17-C-067·068·069 | 3/3 PASS(로컬에서는 경쟁이 나지 않을 수 있음) | — |

- 위 표의 "FAIL"은 대조가 기대대로 실패를 냈다는 뜻이다. 대조 행 자체는 PASS로 셌다.
- 실행 기록: 대조 시험 결과 LF 19/19·CRLF 19/19, 변이 tree에서는 대조 14/16(변이를 잡은 2행이 FAIL), wall 각 11~13 s

**판단.**
- T1은 실제 손실을 덮지 않는다. 손실이 있으면 기록이 있는 writer의 파일 결손은 반드시 T1 단언으로 FAIL한다.
- 받아들이는 것은 snapshot 때 journal 기록이 0건인 writer의 결손뿐이다. 그 writer의 데이터는 snapshot 기준으로 내구 보장 대상이 아니다(기존 `records` 경계와 같은 원리).

### U2P-R-21 · S3 OPEN — T1 단언을 고정하는 상시 음성 대조 행이 없음

- T1 분기는 경쟁이 날 때만 실행된다(작성자 보고 §3-1).
- 그래서 정규 120행에서는 `assert info["records"] == []`를 지운 회귀가 검출되지 않을 수 있다. 내 대조에서 그 단언이 없으면 마지막 기록 writer의 journal 손실 2/4가 통과했다. 이 단언이 그 경우의 유일한 방어라는 뜻이다.
- **제안:** T2(G17-C-STAGE14, decision-r21 후속)에 결정적 음성 대조 행을 포함한다. 기록이 있는 writer의 journal이나 pcm을 지운 이미지가 T1 단언에서 FAIL하는지 단언하는 행이다. 또는 T1 단계에서 위 대조와 같은 상시 행을 1개 더한다. 시험만 바뀐다.

**보충 범위 밖:** R21 gate의 원격 CI 3.11 결과(U2P-R-12 판단 자료), T2 구현, 3.11에서 두 파일 생성 사이 창의 실측


## Product review R12 - verbatim

**ACCEPTABLE(조건부) — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**
- **U2P-R-19·20·21:** 모두 CLOSED. R22 gate tree에서 LF·CRLF 132/132이고, 변이 M-P9·M-P10·M-T1은 의도한 행에서만 KILLED다.
- **U2P-R-12:** root가 통지한 R20 gate CI 결과(3.11·3.13·optional 모두 success)를 근거로 **조건부 CLOSED**다. **조건:** R22 gate `9135500`의 원격 CI 3.11이 실패하거나 시간 한도로 취소되면 HOLD로 되돌린다.
- **새 발견:** 0건

# G04-F3-HOLD-U2 비작성자 재확인 r12(rcy-claude-pb)

- **배정:** root r66
- **작성자:** pA(FIX-R22). 검토자는 작성자가 아니다(같은 Claude, D06 예외).
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 고정 입력

| 항목 | 값 |
|---|---|
| 대상 보고 | `build/g04-f3-hold-u2-implementation/fix-r22/report.md` `6ee51542…` |
| 판정 기준 | `build/g04-f3-hold-u2-scope/decision-r22.json` `421990f4…` |
| R22 gate | `9135500514371eeb…`(parent ddbb909, 25파일). R21 gate `18f9ca0` 대비 시험 2파일만 다르다(`git diff --stat`: `test_append_durability_crash.py` +36/−8, `test_library_db_lanes.py` +52) |
| 제품 src | R20 gate `101b1ea`과 R22 gate 사이 차이 0(`git diff --stat 101b1ea 9135500 -- src` 빈 출력) |
| 문서(tree 밖) | `fix-r22/safety.md` `3cc0d600…`, `fix-r22/case-space.md` `5ee8fb4b…`(§10), spec `e0fd033c…` |
| 직전 재확인 | `recheck-r11.md` `4822b05f…` |

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **조건부 CLOSED** | §4 |
| U2P-R-19 | S3 | **CLOSED** | safety §8의 조건 목록·게시 지점 근거·'범위 밖'이 R22 tree 원문과 맞다(§1) |
| U2P-R-20 | S3 | **CLOSED** | R20-P9·P10 행이 r11 제안대로 들어왔다. 내 r11 변이 span으로 M-P9·M-P10이 각각 P9·P10에서만 KILLED다(§2) |
| U2P-R-21 | S3 | **CLOSED** | 상시 음성 행 2개가 T1 단언을 메시지로 고정한다. T1 단언을 지운 변이는 정규 행 2개에서 FAIL하고, 약화 변이 2개도 KILLED다(§3) |

## 1. U2P-R-19 — safety.md §8(문서)

R22 tree(`git show 9135500:src/recoryn/storage/library.py`, R20과 같음)와 줄 단위로 대조했다.

| safety 인용 | 원문 | 결과 |
|---|---|---|
| §8.1 `memo.journal is not None`(3262) | 3262 `or memo.journal is None` | 맞음 |
| 근거 1047~1049 | `except (ValueError, OSError):` → `journal, names, content_failure = None, frozenset(), False` | 맞음 |
| stamp 오류 처리 3271~3275 | `try: if memo.stamp != self._journal_stamp(): return None` / `except (ValueError, OSError): return None` | 맞음 |
| 게시 ① 740·742 | 740 `_published_observation = …`, 742 `_intent_journal = generations` | 맞음 |
| 게시 ② 1104·1106 | 1104 `_published_observation = observed.epoch`, 1106 `_intent_journal = observed.journal` | 맞음 |
| 게시 ③ 5227, 세대 5213, 제자리 수정 5247 | 5213 `_history_version += 1`, 5227 게시, 5247 `_intent_journal[session_id] = generation` | 맞음 |
| 게시 ④ 5656·5658 | 5656 `_intent_journal = None`, 5658 게시 | 맞음 |
| `_set_index` 삭제 | R22 `library.py`에 0회. BASE(ddbb909) 937행 정의 | 맞음 |
| '범위 밖' GS11-A 208·273·307 | 208 `test_full_audit_detection_and_the_explicit_unnotified_window`, 273 `os.utime(...)` 복원, 307 window 기대식 | 맞음 |

- r11 §3.3의 세 제안(조건 목록, 근거 세 곳, '범위 밖'의 넓이와 GS11-A 근거)이 모두 반영됐다.
- MR20-P4 동치 서술(epoch 조건이 네 지점 모두에서 함께 바뀜)도 원문과 맞다.

## 2. U2P-R-20 — R20-P9·P10 행

- **P9.**
  - 첫 fresh 관측의 `_read_journal`을 OSError로 1회 실패시킨다. 첫 호출은 `DELETION_HISTORY_UNAVAILABLE`(prefetch 1, 본문 1, 목록 1)이다.
  - 두 번째 호출은 재사용 없이 전체 검증(1/1/2)을 한 뒤 PASS다. r11 §3.4 제안과 같다.
  - 첫 호출의 목록 수 1은 case-space §10에 정정 경위가 있다.
- **P10.**
  - 재사용 판단 안의 `_journal_stamp()`만 OSError로 1회 실패시킨다. 호출 frame 이름 `_verified_health_index`로 범위를 좁힌다.
  - 결과는 전체 검증(1/1/2) 뒤 PASS다.
  - 행이 `hits == [1]`을 단언하므로, 호출 위치가 바뀌면 헛통과하지 않고 실패한다.
- **내 변이**(r11 `recheck-r11-evidence/prepare.py`의 span 그대로, R22 tree + 변이, R20 행 10개):

| 변이 | 결과 | FAIL 행과 이유 |
|---|---|---|
| M-P9(`or memo.journal is None` 제거) | 1 failed / 9 passed | P9만: 두 번째 호출이 `('StateConflict', ('DELETION_HISTORY_UNAVAILABLE',))` ≠ `('PASS', ())` |
| M-P10(stamp stat의 try 제거) | 1 failed / 9 passed | P10만: `('OSError', ('transient stamp stat',))` ≠ `('PASS', ())`. 분류되지 않은 OSError가 밖으로 나간다 |

## 3. U2P-R-21 — T1 상시 음성 대조

**변경(diff 18f9ca0 → 9135500).**
- C 행의 writer별 oracle을 `crash_expectations()`로 옮겼다. 가운데 본문은 diff 문맥에서 바뀌지 않았고, `return expected, optional`만 더해졌다.
- T1 단언에 `T1_REFUSAL` 메시지를 붙였다.
- 새 행 `test_t1_refuses_a_recorded_writer_without_its_files[journal|pcm]`을 더했다.
  - stage 10·2 track 이미지에서 기록이 있고 두 파일이 모두 있는 첫 writer의 파일 하나를 지운다.
  - `pytest.raises(AssertionError, match=T1_REFUSAL)`로 helper를 직접 부른다.

**내 변이**(R22 tree + 변이):

| 변이 | 정규 음성 행 2개 | 의미 |
|---|---|---|
| M-T1(T1 단언 삭제) | **2/2 FAIL** "DID NOT RAISE" | U2P-R-21이 요구한 검출. 경쟁 없이 정규 행에서 잡힌다 |
| M-T1b(내 변이: 둘 다 없을 때만 T1 허용) | **2/2 FAIL**(FileNotFoundError) | 조건을 좁히면 `stat`에서 깨진다 |
| M-T1c(내 변이: 기록 1건 이하 writer 허용) | **2/2 FAIL** "DID NOT RAISE" | 실제 손실(기록 1건)을 허용하는 약화도 잡힌다 |

**refactor 뒤 r11 대조 재실행.** r11의 대조 16행을 R22 모듈에 그대로 덧붙여 다시 돌렸다. 바꾼 것은 보고 줄을 가장 안쪽 frame으로 잡은 것 하나다(`probes/g17_t1_tail_r22.py` `0764752c…`).

| tree | 결과 |
|---|---|
| R22 gate | **16/16 PASS** |
| M-T1 | 4 FAIL |

- **R22 gate 세부:** 기록 writer의 journal·pcm 삭제 12행은 모두 `assert info["records"] == [], T1_REFUSAL`에서 FAIL했다. 기록 0건 writer 4행은 통과했다.
- **M-T1 세부:**
  - 정규 음성 2행이 FAIL했다.
  - 내 대조 2행(`2t-s10-kill`, `2t-s7-tear`의 마지막 기록 writer journal 삭제)도 FAIL했다. 이 두 경우는 r11과 같이 다른 어떤 단언에도 걸리지 않았다.
  - 즉 r11의 구멍은 C 행 단독으로는 그대로이지만, 이제 상시 행이 단언 삭제를 막는다.
- **경쟁의 비결정성:** 이번 gate 실행의 stage 10 이미지에는 기록 0건 writer가 없었다(r11에서는 있었다). 상시 음성 행은 기록 writer만 쓰므로 이 경쟁과 무관하다.

## 4. U2P-R-12(S2) — 조건부 CLOSED

- **근거(root 통지, 배정 r66):** R20 정확 tree gate `101b1ea`의 원격 CI가 core 3.11·3.13·optional 모두 success다.
- **독립 확인 못 함:** 이 세션의 `gh`가 인증되어 있지 않다(`gh auth login` 요구). 그래서 원격 실행 기록을 직접 보지 못했다.
- **판단.**
  - R19 gate 3.11의 실패(G17-C-067~069)는 FIX-R21 분석에서 시험 oracle의 경쟁 공백으로 분류됐다. T1(R21)과 이번 상시 음성 행(R22)이 시험 쪽에서 다룬다(recheck-r11 §7, 이 문서 §3).
  - R20 gate는 제품 src가 R22와 byte가 같다(고정 입력). 그 3.11 job이 시간 한도 안에 성공했다는 것은 U2의 시간 위험(safety §8.4)이 그 runner에서 드러나지 않았다는 뜻이다.
  - R20 gate에는 T1이 없다. 그러므로 R20의 3.11 성공은 경쟁이 그 실행에서 나지 않았다는 뜻이지, 경쟁이 없다는 뜻은 아니다.
- **되돌림 조건(root 지시):** R22 gate `9135500`의 원격 CI 3.11이 실패하거나(어떤 행이든) 시간 한도로 취소되면 U2P-R-12를 HOLD로 되돌린다. R21 gate `18f9ca0`은 R22와 src가 같고 시험이 R22의 부분이므로, R22 결과가 우선한다.

## 5. 실행 기록(R22 gate archive, blob 대조, 시험 프로세스 한 번에 1개)

| 실행 | 범위 | 결과 | wall |
|---|---|---|---|
| `r22-lf` | R20 행 10 + G17 모듈 전체 122 | **132 passed** | 50.0 s |
| `r22-crlf` | 같음, `.py` 전부 CRLF | **132 passed** | 53.1 s |
| `probe-r22` | r11 T1 대조 16(변형 모듈) | 16 passed | 10.0 s |
| `mut-M-P9` / `mut-M-P10` | R20 행 10 | 1 failed(P9) / 1 failed(P10) | 6.7 / 6.8 s |
| `mut-M-T1` | 음성 2 + 대조 16 | 4 failed(음성 2 + 대조 2) | 11.7 s |
| `mut-M-T1b` / `mut-M-T1c` | 음성 2 | 2 failed / 2 failed | 6.0 / 5.6 s |

- **도구:** `recheck-r12-evidence/prepare_r12.py` `1ce1fd2a…`, `runner.py` `49ed7983…`(r11 실행기에서 TEMP만 바꿈)
- **실행기 방식:** 제품을 import하지 않는 부모, 정확 node 대조, 실행 전후 파일 불변, 소켓 audit 차단
- **메모리 gate:** RAM 9.6~9.7 GB, 커밋 여유 5.3~5.6 GB
- **정리:** 사본 tree와 TEMP(`recoryn-pb-r12`)는 지웠다.

## 6. 관찰(발견 아님)

- `match=T1_REFUSAL`은 정규식이다. 메시지의 `.`이 임의 문자와 맞지만, 메시지 자체가 들어 있는지를 보는 데는 영향이 없다.
- P10의 frame 이름 한정은 호출 위치 변경에 민감하다. 바뀌면 `hits == [1]`에서 크게 실패하므로 안전한 방향이다.
- mod-B~E를 다시 돌리지 않은 작성자 판단은 타당하다: 제품 src가 R20과 같고, 바뀐 시험 2파일은 mod-A와 G17 모듈에만 있다. 나도 R20 행과 G17 모듈만 다시 돌렸다.

## 7. 미실행·한계

- R22 gate의 원격 CI(3.11·3.13·optional)는 진행 중이다. R-12의 되돌림 조건이 그 결과에 걸려 있다.
- mod-A 654 전체, depth-4 shard, 전체 suite, coverage는 돌리지 않았다(작성자 게이트와 root 소관).
- 3.11 로컬 실행은 없다.
- **쓰기 범위:** `build/g04-f3-hold-u2-product-review/recheck-r12.md`와 `recheck-r12-evidence/`, C: TEMP(정리함)뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다. 미추적 보류 4건은 그대로다.


## Product review R13 - verbatim

ACCEPTABLE — OPEN S0 0 / S1 1 / S2 0 / S3 2

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `sha256.txt` d3d800f9…(52줄), `tools/probe_precommit.py` 07921f66…다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r25.json`이다(DEF-U2-PRECOMMIT-BUDGET를 S1 U2P-R-24로 재분류).

> fix-r23(F1·F2·진단·G17 하네스) 자체는 decision-r23/r24와 맞고, fix-r23이 만든 S0~S2 결함은 0이다. 열린 S1 1건은 fix-r23 밖의 잔여 위험 **DEF-U2-PRECOMMIT-BUDGET**이다. 결정적 probe로 "main PASS / U2 FAIL"을 재현했으므로 S2 후보에서 **S1로 재분류할 것을 권고**한다(§9). 품질 체계상 열린 S1은 U2 publish를 막는다. root가 S2를 유지한다면 그 수용 근거와 기한을 기록해야 한다. S3 2건은 시험 공백 1건과 recovery 표시 오류 1건이다(§10).

# G04-F3-HOLD-U2 FIX-R23 비작성자 검토(root 요청 review-root-r1)

- **검토자:** 비작성 검토 세션(작성자 rcy-claude-pa 아님)
- **대상:**
  - gate commit `4998604199db29fb851532116574b49272fc6733` = main `49f257c` + 25파일
    - main 대비 바뀐 파일은 25개다. trailer는 0이다(`git interpret-trailers --parse` 결과 빈 값).
    - 후보 `candidate/` 21 코드 파일은 gate LF tree와 byte가 같다.
    - R22 gate `9135500`과 비교하면 25파일 중 바뀐 것은 library.py, test_library_db_lanes.py, test_append_fencing.py, test_append_durability_crash.py 4개뿐이다.
  - 판정 기준: decision-r23·r24, 진단 `build/g04-f3-hold-u2-ci-r22/analysis-root/report.md`
- **tree 구성(모두 이 폴더 안, 끝난 뒤 삭제):**
  - `git -c core.autocrlf=false archive 4998604`(LF, .py 241/241 LF)
  - `git -c core.autocrlf=true archive 4998604`(CRLF, .py 241/241 CRLF)
  - R22 제품 변형: gate tree에서 library.py만 `9135500` 판으로 교체(LF·CRLF, sha `0c6ad96e…`)
  - R22 원본 `9135500` tree, main `49f257c` tree
- **실행 환경:**
  - `.venv` Python 3.13.1, `python -I -B -m pytest -p no:cacheprovider -o "pythonpath=src ."`, basetemp와 TEMP는 이 폴더 안
  - 시험 process는 한 번에 하나만 돌렸다. 매 실행 전에 메모리를 확인했다(최저 RAM 11.74 GB / commit 5.99 GB, `logs/memory.log`). 모듈 A~E 전체는 돌리지 않았다(원격 CI 담당).
- **하지 않은 것:** 저장소 편집, git 쓰기, herdr, 네트워크, 하위 에이전트, Workflow, auto-memory 모두 0. 이 폴더 밖 쓰기 0.

## 1. 결과 요약

| 항목 | 결과 |
|---|---|
| (1) F1·F2 코드 대조 | 결정 항목 11개가 모두 일치한다. 표는 §2 |
| (2) lock-order 감사 반례 탐색 | 반례 0. 근거는 §3 |
| (3) probe V4 / A2 | V4: gate LF·CRLF PASS(8 chunks, FINALIZED, 고리 `acquired, past_deadline=True`), R22 대조는 CI와 같은 사슬로 FAIL. A2(원본): gate step1 PASS. A2 변형: gate는 BUSY origin=permit에 INVALID_* 0, R22는 INVALID_BUNDLE |
| (4) U23 / 모듈 | U23: R22 제품 LF·CRLF 6/6 의미 FAIL, gate LF·CRLF 6/6 PASS. lanes 84, fencing 176, G17 122가 LF·CRLF 모두 PASS |
| (5) 변이 | MF1-1, MF2-1, MF2-2와 자체 MO-2·3·4는 KILLED. 자체 MO-1(commit_returned → commit_attempted)은 U23과 두 모듈에서 생존(S3) |
| (6) G17 하네스 | R22 하네스: 2번째 시도가 FileExistsError로 연쇄. R23: 두 시도 모두 자기 phase·poll로 판정되고 디렉터리가 남지 않음. 분모는 122 node-id 목록 hash가 R22와 같음 |
| (7) DEF-U2-PRECOMMIT-BUDGET | 무관한 세션의 관리 COMMIT 1건이 5.5 s 걸리면 gate는 녹음 중단(INTERRUPTED), main은 FINALIZED. AI 전사 쓰기(ContentStore)로도 같다. 4.5 s면 gate도 PASS. **S1 재분류 권고** |

## 2. (1) F1·F2 코드 대조(gate library.py, 줄은 gate LF 기준)

| 결정 항목 | 코드 | 판정 |
|---|---|---|
| F1: register bound의 `_PermitExpired`는 `_sql_call`이 바꾸지 않는다 | `_sql_call` :5883-5890(`isinstance(error, _sql._PermitExpired) and bound.kind == "register"` → `raise`). 닫힘 판정 뒤, schema·history 판정 앞이다 | 일치 |
| F1: register 경계가 SQLite BUSY code 5 origin=permit로 사상한다 | 기존 adapter :2760-2765, :2905-2914를 그대로 쓴다. U23-S1·R2와 A2 변형이 code 5와 note를 확인했다 | 일치 |
| F1: recover_session INVALID_* 오보고 해소 | OperationalError는 `except (ValueError, OSError)`(:4589·:4634)에 잡히지 않는다. stop은 `except Exception`(recording.py:1043)으로 DEFERRED가 되어 main과 같다 | 일치(정체 경로는 §10 S3-b) |
| F2: register bound에만 적용 | `_acquire_sql_root` :5808 `state.kind == "register" and self._sql_commit_returned()` | 일치 |
| F2: COMMIT 뒤 판별은 commit_returned로 | `_sql_commit_returned` :5770-5773은 현재 section view의 `commit_returned`를 본다. `_SQLAccess.commit`은 native commit이 반환된 뒤, `_without_root` 본문 안에서 이 값을 켠다(_library_db.py:1265-1266). 재시도 루프는 section마다 새 view를 쓴다 | 일치(시험 고정은 §10 S3-a) |
| F2: COMMIT 전 의미 불변 | non-blocking 시도 → (COMMIT 뒤면 F2) → 기존 deadline timed acquire → defer 순서다. COMMIT 전에는 바뀐 분기가 없다. 기존 PERMIT_EXPIRED 행이 든 lanes·fencing 모듈은 R22 대비 +3·+3 행만 늘었고 모두 PASS다 | 일치(분류만 F1대로 바뀜) |
| F2: 별도 단조 시계 | `from time import monotonic as _publication_clock`(:23). 시작과 경과 판정에 쓴다 | 일치(제품에서는 `_registration_clock`과 같은 함수이고, 분리는 시험 고정·점프에 대한 것이다) |
| F2: 상한 60.0 s, 0.5 s 단위 | :159-160. 루프는 timed acquire 0.5 s가 실패할 때마다 경과를 확인한다(최대 약 60.5 s) | 일치 |
| 초과 시 닫힌 code와 기존 fence | `_PublicationStalled(StateConflict)`(:6457), args `("REGISTRATION_PUBLICATION_STALLED",)`. failed와 token을 정리해 `_sql_root`가 소유하지 않은 root를 놓지 않는다. `_sql_section`의 commit_attempted fence가 남는다(U23-L1) | 일치 |
| RAM 고리 32 | `deque(maxlen=32)`(:263). 항목은 kind, seconds, outcome, past_deadline이다. 느린 경로에서만 기록한다 | 일치 |
| warning: 5 s 이상 또는 stalled, code와 초만 | :5795-5796 `REGISTRATION_PUBLICATION_WAIT outcome=%s seconds=%.3f`. 경로·session ID·비밀은 0이다. 앱에 logging handler·formatter 설정이 없어 threadName(`recoryn-sealer-<sid>`)도 붙지 않는다. MO-3로 시험이 경로 노출을 잡는 것도 확인했다 | 일치 |

추가 확인:
- 게시 root를 얻은 뒤 등록 경로에는 다른 기한 판정이 없다. `_sql_call` 후처리, transaction 종료, loan·gate 반환, `queue.finish`, `_sql_bound_scope`의 `state.failed`(거짓)를 끝까지 추적했다.
- ruff check와 format(변경 4파일)은 통과했다.

## 3. (2) lock-order 감사 — 반례 탐색

명제: F2 지점의 sealer(D permit·H·K·W loan 보유, ChunkWriter 잠금 없음)가 root를 기다리는 동안, root 보유자가 그 자원을 직접 또는 전이적으로 기다리는 경로가 있는가.

| 확인 | 근거 | 결과 |
|---|---|---|
| D 대기자는 root를 쥐지 않는다 | `request`, `try_acquire`, `acquire`(루프 매 회), `push`, `yield_permit`, `finish`, `cancel`, `begin_close`가 첫 줄에서 `_outside()`를 부른다(= `Library._sql_outside`, 공유 root RLock 소유 시 ROOT_SQL_REENTRY). `retire()`는 `begin_close()`를 먼저 부르고, `_bootstrap_write`는 `request()`를 거친다 | 기다림 불가 |
| `_outside` 없이 `_condition`만 잡는 `committed`·`pop`·`start_transaction` | 짧은 구간이다. F2 지점의 sealer는 `_condition` 안에 있지 않다 | 무관 |
| H·K·W loan | `_RankGate.try_acquire`는 `acquire(blocking=False)`, `try_borrow`/`borrow`는 slot try-only다. 무기한 `_condition.wait()`(_library_db.py:437, 1090)는 `_outside()` 또는 `outside()` 뒤에만 있다 | 기다림 불가 |
| `_sql_gates_lock` | `_sql_gate()` 호출자는 `_sql_reservation_impl` 하나다. 첫 줄이 `_sql_outside()`이고, dict `setdefault` 동안만 쥔다 | 해당 없음 |
| ChunkWriter | `seal()`이 반환된 뒤 등록하므로 sealer는 `_operation_lock`을 쥐지 않는다. `_writers_lock`은 짧은 구간이다(chunks.py:545-556). `capture_control_state`는 잠금이 없다(recording.py:137-149) | 해당 없음 |
| 세션·intent 게시 잠금(전이 경로 후보) | `_session_operation`과 `_progress_deletion`은 root를 놓은 뒤 blocking으로 얻는다(:2649-2652, :5442-5444). root 아래에서는 try-only다(:1872-1876). 이 잠금을 쥔 채 D를 기다리는 스레드가 있어도, root 보유자가 그 잠금을 기다리지 않으므로 순환이 없다 | 순환 없음 |
| 외부 root 보유자(`app/media.py:135·146`, `ui/ai_bridge.py:1194`) | 안에서 `get_session`, `chunks`, `mkdir`만 한다. SQL은 `_without_root`로 root를 모두 놓고 R loan(try)으로 실행한다. `_query_only_*` 재시도는 `_sql_outside()` 뒤에서만 잔다 | 기다림 없음 |
| writer `write_fence` | non-blocking spin이다. 보유 중에는 RAM·stat와 `_append_target_generation`(SQL 없음)만 한다 | 해당 없음 |
| `Library.close` | root 아래에서는 `_condition`을 짧게 쥐고 closing만 표시한다. drain(`owner.close`)은 root 밖이다 | 해당 없음 |
| ContentStore(U2) | 자체 RLock을 쓰고 순서는 D → L loan → content mutex → root다. F2 동안 D는 sealer가 쥐고 있으므로 content 스레드는 D 이전 단계에 있다 | 순환 없음 |

**결론:** 반례는 없다. 감사 문서의 구조적 논증(입구 guard)은 코드와 맞는다.

한계:
- 정적 순서 규칙이 아니라 런타임 guard(`_outside`)에 기대는 논증이다.
- 이후 guard를 우회하는 코드가 생기면 60 s 상한과 `REGISTRATION_PUBLICATION_STALLED`가 드러내는 구조다.

## 4. (3) probe

| probe | tree | 결과 |
|---|---|---|
| A/V4(원본 probe, 고리 확인 wrapper `tools/v4_ring.py`) | gate LF | PASS, chunk_rows 8, FINALIZED. 고리 `[{register, 0.078 s, acquired, past_deadline True}, {register, 0.0002 s, acquired, False}]`. 두 번째 항목은 자연 경합이다 |
| 같음 | gate CRLF | PASS, 8, FINALIZED. 고리 `{register, 0.080 s, acquired, True}` |
| 같음(대조) | R22 제품 | FAIL: AssertionError ← STORAGE_FAILED ← ValidationError(DELETION_HISTORY_UNAVAILABLE) ← _PermitExpired. chunk_rows 1, INTERRUPTED(CI와 같음) |
| A2 원본 | gate LF | step1 PASS(V4가 고쳐져 staging 0). step2·3에서 INVALID_* 0. 주입 경로는 실행되지 않음 |
| A2 변형 `tools/probe_a2g.py`(step1에서 두 번째 sealer 등록을 OSError로 실패시켜 bundle 1과 staging 2를 만든 뒤 A2 step2·3을 그대로 실행) | gate LF·CRLF | step2: `OperationalError('database is locked')`, code 5, note origin=permit. DB는 바뀌지 않았다. step3: bundle ADOPTED 1, staging RECOVERED 2, quarantined 0 |
| 같음(대조) | R22 제품 | step2: adopted 0, **quarantined 1, INVALID_BUNDLE**(거짓 무결성 판정) |

## 5. (4) U23 행과 모듈

| 실행 | LF | CRLF |
|---|---|---|
| U23 6행 on R22 제품 | 6 failed(의미 실패) | 6 failed(같음) |
| U23 6행 on gate | 6 passed | 6 passed |
| test_library_db_lanes.py | 84 passed(R22 81 + U23 3) | 84 passed |
| test_append_fencing.py | 176 passed(R22 173 + U23 3) | 176 passed |
| test_append_durability_crash.py | 122 passed | 122 passed |

R22 제품에서의 실패 사유:
- V4a, S1, L1: ValidationError(DELETION_HISTORY_UNAVAILABLE) ← _PermitExpired
- V4b: STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED
- R1: `(adopted, quarantined) = (0, 1)`
- R2: `DID NOT RAISE OperationalError`(R22는 INVALID로 삼킨다)

어느 것도 import나 장치 오류가 아니다.

## 6. (5) 변이(U23 6행, 자체 MO-1은 두 모듈 전체도 실행)

| ID | 주입 | 결과 | 검출 행 |
|---|---|---|---|
| MF1-1 | F1 제거 | KILLED | S1, R2 |
| MF2-1 | F2 분기 제거 | KILLED | V4a, V4b, R1, L1 |
| MF2-2 | 상한 없음 | KILLED | L1(`DID NOT RAISE StateConflict`) |
| MO-1(자체) | 판별을 `commit_attempted`로 바꿈 | **생존**: U23 6/6, lanes 84/84, fencing 176/176 | — |
| MO-2(자체) | COMMIT 뒤 만료를 삼킴(F2 제거 + secondary 무시: 게시 대기·fence 없음) | KILLED | V4a, V4b, R1, L1 |
| MO-3(자체) | warning에 root 경로 추가 | KILLED | L1 |
| MO-4(자체) | 상한 뒤 blocking 획득으로 성공 처리(6-1 b) | KILLED | L1 |

- 첫 시도는 잘못된 pytest 옵션 때문에 exit 4(usage)였다. 옵션을 빼고 다시 실행했고, 위 표는 그 재실행 결과다. `logs/summary.log`에 두 번 모두 남아 있다.
- MO-1 평가는 §10 S3-a에 있다.

## 7. (6) G17 하네스

- **연쇄 방지 probe `tools/probe_g17.py`:** 같은 (directory, cache)로 key (2, 13)를 두 번 요청했다.
  - R22 하네스(`9135500`): 1회 AssertionError(arity 2, 로그 빔), **2회 FileExistsError**(`tracks2-C13` 잔존). 연쇄를 재현했다.
  - R23 하네스, import 직후 exit 3: 두 번 모두 AssertionError(arity 5), phase `start`, poll 3, 경과 0.4 s.
  - R23 하네스, started.json 직후 exit 3: 두 번 모두 phase `work`, poll 3.
  - R23에서는 두 경우 모두 cache가 비어 있고 디렉터리에 남은 것이 없다.
- **분모·기대 불변:**
  - collect 결과 122 node-id 목록의 hash `c1ab91df…`가 R22와 같다.
  - diff는 `checkpoint_image`, `_checkpoint_attempt`, CHILD 머리(faulthandler, started.json, cancel)와 env(`PYTHONUNBUFFERED`)만 바꿨다. `C`와 `crash_expectations`는 그대로다.
  - 성공 시 cache에 넣는 것도 유지된다.
- **기한 근거:**
  - 코드 주석이 근거를 적고 있다: 로컬 0.5~0.7 s(최대 2.4 s), CI 약 2배, 작업 기한 60 s > child `stop(timeout=30)`, 둘 다 faulthandler_timeout 600 안.
  - 기한은 liveness guard이고 oracle이 아니다.
  - faulthandler dump는 child 시작 55 s에 걸리므로 언제나 부모 작업 기한(시작 + 시작 단계 + 60 s)보다 먼저 온다. 시작 단계가 55 s를 넘으면 시작 단계 중에 dump가 나지만 exit=False라 무해하다.
- **관찰(결함 아님):**
  - 실패를 cache하지 않으므로, 결정적으로 실패하는 key는 같은 key의 3행이 각자 최대 180 s를 다시 쓴다.
  - 시도 디렉터리는 고유 이름이므로 `rmtree(ignore_errors=True)`가 일부를 남겨도 충돌하지 않는다.

## 8. 결정 대비 기타

- **문서:** 4개(boundary·사례·배정·review)는 R15 원본 그대로다. 감사 요약과 U23 행 이관은 decision-r24 §6-3에 따라 p9 r6 몫이다(이 검토 범위 밖).
- **작성자 보고와의 차이:**
  - 작성자는 base `ddbb909` + overlay로 실행했다. 이 검토는 실제 gate tree(main `49f257c` + 25)에서 실행했고 결론이 같다.
  - 작성자의 V4b 설명(chunk 8)과 실제 행(3블록 × 2트랙 = 6 chunks, frame 24)이 다르다. 판정에는 영향이 없다.

## 9. (7) DEF-U2-PRECOMMIT-BUDGET 평가

### 9.1 재현(`tools/probe_precommit.py`, 제품 hook `set_trace_callback`만 사용)

- 녹음(2트랙, 4-frame chunk)을 시작하고 2 chunk를 등록해 준비한다.
- 그다음 `mgmt` 스레드가 다른 세션을 쓰고, 그 COMMIT 직전에 N초 정지한다(fsync 정체 모형). 정지 중에 트랙마다 1블록을 넣는다(= seal + register).

| 정체 대상 | N | gate(U2) | main |
|---|---|---|---|
| `Library.create_session("other")`(관리) | 5.5 s | **녹음 중단**: t=5.27 s sealer `_fail` ← `OperationalError('database is locked')` note origin=permit ← `_PermitExpired`. 세션 INTERRUPTED, chunk 2. 이후 submit은 False | FINALIZED, chunk 6, frame 24 |
| `ContentStore.create_transcript("other", …)`(AI 출력 쓰기) | 5.5 s | **녹음 중단**(사슬 같음, t=5.32 s), INTERRUPTED | FINALIZED, chunk 6 |
| `Library.create_session("other")` | 4.5 s | FINALIZED, chunk 6 | — |

### 9.2 기전

- U2에서 capture 우선순위는 *대기 중인* 요청보다 앞설 뿐, *활성* D 보유자를 선점하지 않는다.
- sealer의 `queue.acquire` 루프는 `try_acquire`(_library_db.py:312)에서 등록 기한이 지나면 EXPIRED가 된다.
- COMMIT 전 commit guard의 `_writer_observation_deadline`(:1313-1319)은 **root 경합이 없어도** 기한이 지났으면 실패시킨다.
- 따라서 COMMIT 전 단계 전체에 걸린 시간이 5 s를 넘으면 무조건 BUSY가 되고 녹음이 멈춘다.

### 9.3 main 대비 가능성

- **main:**
  - Library 관리와 ContentStore 쓰기(main ContentStore는 `root_mutex`를 씀)는 root로 직렬화된다. sealer는 root를 기한 없이 기다리므로 실패하지 않는다.
  - 대신 writer도 막힌다. 기본 `max_blocks` 256(10 ms 패킷 2트랙이면 약 1.3 s)을 넘으면 capture queue가 drop하고 gap이 남는다.
  - main의 5 s 실패 노출은 root 밖의 native 잠금 보유자(JobStore 별도 연결, 외부 process)뿐이다.
- **U2:**
  - 모든 D 보유자(관리, health, ContentStore L lane, jobs)의 거래 1건이 약 5 s를 넘기면 등록 예산이 소진된다.
  - 기본 2 s chunk × 2트랙이면 등록이 약 1 s마다 일어나므로, 녹음 중 그런 정체가 오면 겹침은 사실상 확실하다.
- **정리:**

  | D 보유자 정체 길이 | U2 | main |
  |---|---|---|
  | 약 1.3~5 s | 손실 0 | gap |
  | 5 s 이상 | 녹음 중단 | gap(계속 녹음) |

  - 위험의 *이동*이지 순수 개선은 아니다.
  - 촉발 조건은 U2P-R-23(S1)과 비슷하다. U2P-R-23은 "등록 예산 소진 + COMMIT 직후 root 경합"이었고, 여기서는 "D 보유자 1건 5 s 정체"만으로 충분하다.
  - 근거:
    - CI 사례는 Windows runner에서 등록 국소 5 s 이상 정체가 실제로 생긴다는 것을 보였다.
    - CI 사례에서는 commit guard를 통과했으므로 COMMIT 전 단계는 5 s 미만이었다. 따라서 CI가 이 DEF를 직접 밟은 것은 아니다. 같은 부류의 정체가 다른 D 보유자의 COMMIT에 걸리면 이 DEF가 된다.

### 9.4 심각도 권고: S1(재분류)

- **영향:** 핵심 기능 실패다(녹음 중단, 이후 음성 미저장). quality-system §112 S1 정의에 들어간다.
- **재현:** 결정적이고, main은 같은 주입에서 PASS다.
- **원칙:**
  - AI 출력 쓰기가 느린 것만으로 녹음이 멈춘다. AGENTS 제품 불변식 "녹음 저장 경로는 STT 및 LLM 실행과 독립"에 닿는다.
  - root r71이 적은 불변식 "녹음 경로는 시간 만료로 실패하지 않는다"(checkpoint.md)에도 반한다.
- **완화 요인(S2 주장 근거):**
  - 실패가 드러나고 원인 분류가 정확하다(F1 이후).
  - 그때까지의 음성과 staging은 보존되고 recovery가 adopt한다.
  - 1.3~5 s 구간에서는 main보다 낫다.
- **수정 방향(F3/F5 계열, 범위 판단은 root):**
  - (a) 가장 작은 안: sealer가 BUSY origin=permit를 같은 capability로 재시도한다. COMMIT이 없었으므로 fence도 없고, 기존 descriptor 행 확인으로 멱등이다.
  - (b) capture 요청의 D 대기와 COMMIT 전 경합 root 대기를 등록 예산에서 빼고, F2처럼 긴 안전 상한과 진단을 둔다. 그러면 5 s는 main처럼 native BUSY에만 적용된다.
  - 어느 쪽이든 §9.1 probe를 회귀 행으로 고정할 것을 권고한다.

## 10. 발견 목록

| ID | 심각도 | 내용 | 권고 |
|---|---|---|---|
| R1-DEF | **S1(재분류 권고, fix-r23 범위 밖 잔여)** | §9. 무관한 D 보유자 1건이 5 s를 넘기면 U2 녹음이 중단된다(main PASS). 결정적으로 재현된다 | U2 publish 전에 F3 또는 D 대기 분리. root가 S2를 유지하면 수용 근거와 기한을 기록 |
| S3-a | S3 | MO-1(`commit_returned` → `commit_attempted`)이 U23과 lanes·fencing 전체에서 생존한다. 차이는 COMMIT이 *시도됐지만 예외로 끝난* 뒤의 경합 재획득뿐이다. 결과는 같고(native 오류가 primary로 전파) 대기 시간만 기한 대신 최대 60 s로 늘어나는, 사실상 등가 변이다. 결정이 명시한 "commit_returned로 판별"을 고정하는 행은 없다 | 선택: native COMMIT 실패 + 예산 소진 + root 경합 행을 추가해 BUSY/native 전파, 고리 빈 값, 기한 안 종료를 확인 |
| S3-b | S3 | `_PublicationStalled`는 StateConflict이고 StateConflict는 ValueError다. 그래서 recover_session adoption 중의 정체가 `except (ValueError, OSError)`에 잡혀 커밋된 chunk가 **INVALID_BUNDLE/INVALID_STAGING**으로 보고되고 닫힌 code는 사라진다. probe(`tools/probe_stall_recovery.py`, 상한 0.3 s, root 1.5 s)에서 quarantined 1, catalog_rows 1, 다음 recovery는 정상이었다. 촉발에 60 s root 정체가 필요하고 데이터 영향이 없어 표시 문제다 | recover_session에서 `_PublicationStalled`를 일반 처리 앞에서 다시 올리거나 별도 warning으로 보고(후속 단위 또는 r6 문서에 기록) |

관찰(집계 제외):
- stalled warning은 닫힌 code 이름 대신 `REGISTRATION_PUBLICATION_WAIT outcome=stalled`를 쓴다(결정 문구 "code and seconds"에 부합).
- 게시 대기 동안 D가 최대 60 s 유지되어 health는 deferred가 되고, stop join은 WRITER_ACK_PENDING이 될 수 있다. 상한이 있는 설계 결과다.
- 이후 log formatter가 `%(threadName)s`를 쓰면 sealer 스레드 이름에 든 session ID가 노출된다. 현재 설정은 없다.

## 11. 미검증·한계

- 로컬 3.13.1만 사용했다. 3.11, CI 3.13.17, coverage subprocess 조건은 원격 CI gate가 맡는다.
- 모듈 A~E 전체(management_commit_isolation, commit_publish_races, unfinished_recovery 등의 기존 origin=permit 행)는 실행하지 않았다(지시).
- §9의 실사용 빈도(5 s 이상 COMMIT 정체 확률)는 측정하지 않았다. probe는 정체를 주입한 모형이다.
- lock-order는 코드 판독에 근거한다. 동적 증거는 U23·모듈 실행뿐이다.
- 실장비 음성, 모델, 전원 장애는 범위 밖이다.

## 12. 증거(build/g04-f3-hold-u2-implementation/fix-r23/review-root-r1/, sha256 전체 목록은 `sha256.txt`, 52줄)

- `tools/`: `run.sh`, `apply_mutant.py`, `v4_ring.py`, `probe_a2g.py`, `probe_g17.py`, `probe_precommit.py`, `probe_stall_recovery.py`
- `mutants/`: MF1-1, MF2-1, MF2-2(작성자 span 복사), MO-1~4(자체)
- `logs/`: 각 실행의 pytest log, junit, `summary.log`, `memory.log`
- `probes-out/`: probe JSON 17개, stall warning stderr 1개(`REGISTRATION_PUBLICATION_WAIT outcome=stalled seconds=0.333`)
- 정리: 임시 tree(lf, crlf, r22, r22p-lf, r22p-crlf, mut, main), work/, t/를 삭제했다.


## Product review R14 - verbatim

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 전문을 저장했다. 대조한 증거는 `tools/run_review.py` 1b0c6455…, `tools/test_review_r24_probe.py` ab041ab4…, `runs/lf1/junit.xml` 531bf73b…(tests 16, failures 0), `runs/lf1/summary.json` 16354e1c…다. 아래 본문은 반환 전문 그대로다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r27.json`이다.

# G04-F3-HOLD-U2 FIX-R24 비작성자 재확인(review-root-r1)

- **역할:** root rcy-claude04의 하위 검토자(비작성자). 작성자는 rcy-claude-pa다. 이 검토는 최종 승인이 아니다.
- **대상:** `fix-r24/report.md` `735b480a…` REVIEW_READY, `response.md` `f5375fb1…`, `lock-order-audit-r24.md` `f2ee713a…`, `case-space.md` `c1db9f8e…`, `case-space-addendum-obs1.md` `3d9a2e8a…`, `diffs/*.diff`, `mutants/`, `runs/`
- **판정 기준:** decision-r25(U2P-R-24 S1, (b)안, S3-a, S3-b), decision-r26(§8-1~8-5, lock-order, gates)
- **실행 tree:** root가 만든 정확 tree gate commit `e7d0aa5a55bdf8b6f75b7b61a34b1c40887e2d93`(부모 main `ad4a7b1`). 바뀐 5파일 LF sha가 후보와 같다(`157ce777`, `6daa2f26`, `508a6996`, `dc441c38`, `dad734a9`).
- **제약 준수:** repo·git 쓰기 0, herdr 0, network 0, Workflow 0, 하위 위임 0. pytest 프로세스는 1회만 돌렸다. 실행 전 여유 RAM 10.7 GB, commit 7.7 GB였다. 임시 tree(scratchpad `rr1-lf1`)와 `/tmp`에 둔 읽기용 사본은 지웠다.

## 1. 결론

FIX-R24는 decision-r26이 정한 범위 안에서 U2P-R-24를 닫는다. 새 S0~S2 결함은 찾지 못했다.

근거는 다음과 같다.
- capture 등록의 COMMIT 전 in-process 대기 넷이 등록 기한(5 s)에서 빠졌다. 네 대기는 D permit(H/K/C 재입장 포함), root, gate dict 잠금, writer 관측 시간 검사다.
- 상한은 60 s다. 별도 시계(`_publication_clock`)에서 등록 진입부터 누적으로 잰다.
- 상한을 넘으면 닫힌 code `REGISTRATION_ADMISSION_STALLED`를 낸다. 커밋, fence, chunk 행은 모두 0이고 staging은 남는다.
- native BUSY 예산은 첫 BUSY부터 센다.
- 비capture 등록, 관리, health 경로는 바뀌지 않았다.
- 정확 tree에서 U24 9행, U23-V4b, D01·D08·D12가 PASS했다. 검토자 probe 3건도 PASS했다(§5).

남은 것은 S3 3건이다. 문서 문구 하나와 oracle 민감도·행 보강 권고이며, U2 게시를 막지 않는다.

## 2. 작성자 §3 이탈 판정

### 2.1 §3.1 I09·I10: 비교 기준을 `register_entry + 5.0`으로 바꿈

판정: **r26 §8-1 C3의 직접 결과이고, oracle 약화가 아니다.**

- 원래 비교 기준이던 capture 요청 deadline이 None이 되었다. 그대로 두면 `done <= None`이라 TypeError가 난다.
- 새 기준은 시험 쪽 손 literal이다. `register_entry`는 시험이 `original_register` 호출 직전에 잰 `time.monotonic()`이다. 등록 기한을 재는 `_registration_clock`도 같은 `time.monotonic`이고, 이 행에서는 patch하지 않는다.
- 그래서 `register_entry + 5.0 ≤` 이전 deadline(제품 진입 + `original_timeout_ms`/1000 = 5.0)이다. 기준은 같거나 더 엄격하다. 제품 값을 안 쓰므로 독립성도 더 높다.
- `request_deadline is None` 단언이 새로 들어갔다. BASE 첫 실행 뒤 이 단언을 sealer hook에서 시험 thread로 옮긴 것은 옳다. hook 안에서 단언이 깨지면 sealer 실패로 번지고 thread가 남기 때문이다.

### 2.2 §3.1 U23-V4b: 고리 비교를 phase "publication"만으로 좁힘

판정: **r26 §8-3이 승인한 고리 확장(phase·point, admission 기록)의 직접 결과다. 수용한다.**

- V4b는 capture 녹음이다. post-COMMIT holder(0.2 s)가 root를 쥔 동안 다음 chunk의 COMMIT 전 root 대기가 0.1 s 문턱을 넘으면 admission 기록이 생길 수 있다. 시점에 따라 생기기도 하고 안 생기기도 한다.
- F2 주장(publication 대기 정확히 1건, acquired, past_deadline True)은 그대로다.
- 좁힌 결과 admission 기록의 내용은 이 행에서 묶이지 않는다. 다만 stop FINALIZED·chunk 6 단언이 stalled가 없었음을 이미 함의한다. 손실은 경미하다.
- R1(비capture recovery)은 고리 전체 비교를 그대로 유지한다. 비capture에 admission이 섞이지 않음을 계속 고정한다.

### 2.3 §3.2 S3-b 재전파를 `_session_operation`까지 넓힘(제품)

판정: **decision-r25 S3-b의 취지("닫힌 code가 호출자에 닿는다") 안이고 안전하다. 수용한다.**

- **원인:** probe와 MF4-8b 로그로 원인 사슬을 확인했다.
  - 정체 code는 StateConflict 하위형이다. 그래서 `except StateConflict:` 처리로 들어간다.
  - 그 처리는 삭제 재검사 section을 연다.
  - 그 section은 root를 쥔 holder 때문에 entry 기한 1 s를 넘긴다.
  - 결국 `SESSION_OPERATION_IN_PROGRESS`가 정체 code를 덮는다. MF4-8b 로그의 실제 값이 이것이다.
- **영향 범위:** `_session_operation` 호출처는 5곳이다(write_manifest, `_finalize_session`, `_recover_session`, finalize_unfinished, `_progress_deletion`). 이 중 body에서 `register_chunk`를 부르는 곳은 `_recover_session`뿐이다(`library.py:4606,4644`). 두 정체 형은 등록 경로에서만 생긴다. 그래서 다른 호출처의 의미는 바뀌지 않는다.
- **잃는 것:** 정체와 동시에 삭제가 진행된 드문 경우에 DELETE_PENDING 대신 정체 code가 나간다. 실패이고 권위를 주지 않으므로 안전하다.
- **finally의 root 획득:** `finally`의 `with self._mutex:`(claims 정리)는 원래 무기한이다(R23 이전부터 있던 동작). 그래서 정체 code는 holder가 root를 놓은 뒤에 호출자에 닿는다(U24-B와 일치). root가 영구히 막히면 Library 전체가 멈춘 상태이므로 이 경로만의 결함은 아니다.
- **권고:** decision 문구("one row", bundle 지점) 밖의 제품 지점이므로, root가 수용을 기록하는 것이 좋다.

### 2.4 §3.3 D08 subtrace: `_ADMISSION_LIMIT` 1.0 s로 실패 경로를 유지

판정: **수용한다. 승인 문구("성공")보다 범위를 더 지키는 선택이다.**

- R17(U2P-R-14)의 mark-first·fence-first 강제 순서는 실패 경로에서만 의미가 있다. 성공으로 바꾸면 그 범위가 사라진다.
- root·gate admission 상한을 고정하는 행은 이 subtrace 하나다. MF4-5b(root·gate 상한 제거)는 D08로만 KILLED된다(로그: "the admission limit must end the wait while root is held"). 승인 문구대로 바꿨다면 MF4-5b가 살아남았을 것이다.
- 1.0 s patch는 capture 등록에만 작용한다. 뒤따르는 `_public_fence_subtraces`·`_global_fence_subtraces`는 health fence와 공개 진입만 쓰므로 영향이 없다.
- `raising=False` 때문에 상수 이름이 바뀌면 patch가 소리 없이 무효가 된다. 그래도 그때는 60 s 대기가 `wait(15)`에서 실패하므로 거짓 PASS는 나지 않는다.
- D01 subtrace(cut=1)는 승인 문구대로 성공을 확인한다.
- **권고:** r26 문구와 다르므로 root가 수용을 기록할 것.

### 2.5 §3.4 기타

모두 수용한다.

- **admission 기록 문턱 0.1 s:** stalled는 항상 기록된다. warning(≥ 5 s 또는 stalled)은 문턱과 무관하게 판단한다. F2 기록도 바뀌지 않는다. 숨겨지는 정보는 0.1 s 미만의 일상 경합뿐이다.
- **변이 분리:** MF4-5/5b와 8/8b로 지점마다 하나씩 나눠 의미가 분명해졌다.
- **작성자 추가 변이:** MF4-9와 MF4-10a~c가 각각 (ii)와 OBS-1의 세 지점을 고정한다.

## 3. 요청 점검 항목

| 항목 | 결과 | 근거 |
|---|---|---|
| 60 s 상한은 capture admission에만 적용 | 확인 | `admission = bound if kind=="register" and bound.capture`(`library.py:6096`). 관리·job·content는 `queue.acquire` 무기한, health는 try-only, 비capture 등록은 deadline 5 s 그대로다. MF4-7은 U23-S1·U23-R2·U24-A로 KILLED. probe PR-3(§5): 상한을 0.3 s로 낮춰도 관리 호출과 recovery가 1.5 s D 대기 뒤 성공하고 admission 기록 0 |
| 60 s 안의 느린 진행형 admission이 녹음을 멈추지 않음 | 확인 | capture COMMIT 전 시간 실패 지점을 전수 대조했다(아래 목록). U24-M·C 실제 5.5 s 정체: D 대기 5.36 s(작성자 4회, 검토자 5.360·5.360), FINALIZED, chunk 6 |
| BUSY 예산은 첫 BUSY부터(진입부터 아님) | 확인. 문구 차이는 S3-1 | `native_deadline`은 첫 native 5/6에서 `_registration_clock() + budget`(`:2948-2951`). D08 증거 `deadline-8-5000.json`: 진입 → 실패 6.0 s(D 지연 1.0 + 5.0). MF4-9(진입부터)는 D08 `spent >= 4.9` 실측 3.999로 KILLED |
| `REGISTRATION_ADMISSION_STALLED`가 구별되고 올바르게 매핑됨 | 확인 | `_AdmissionStalled(StateConflict)`는 `_PublicationStalled`와 형제이고 문자열도 다르다. sealer는 `_fail` → STORAGE_FAILED → stop은 `RecordingError("STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED") from error`. UI(`ui/tasks.py`)는 목록에 없는 code를 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾸므로 경로·ID 노출이 없다. stop 안의 recover_session 예외는 DEFERRED. 원인 사슬에 OperationalError·origin=permit이 없다(U24-L, PR-1, PR-2) |
| root_mutex·lane·sealer 사이 lock-order 역전 없음 | 확인 | R24는 wait-for 그래프에 새 간선을 만들지 않는다. 기존 간선(D·root·gate)의 시간 한도를 5 s에서 60 s로 늘렸을 뿐이고, writer 관측은 시간 검사만 없앴다. 그래서 fix-r23 감사의 반례 0이 그대로 성립한다. 새로 볼 점(capture가 RESERVED를 쥔 채 root 대기)은 감사 §4.2 근거를 코드로 대조했다. root 보유 경로의 native SQL은 `_sql_call`이 root를 놓고 실행하고, write_fence의 durable·intent check도 root 밖이다. H/K·W slot은 D 보유자만 쥐므로 재입장 루프가 헛돌지 않는다. probe PR-1에서 거래 중 root 정체가 rollback되고 fence 0, queue 비움으로 끝났다 |
| U2-OBS-1: delete_session의 모든 종료 경로에서 busy_timeout 복원 | 확인 | busy_timeout을 0으로 바꾸는 지점 넷(`_project_intent_retry` `:5445`, verify projection `:673·:711`, 기존 `_health_transaction` `:3096`)이 모두 직전에 읽은 값을 `finally`에서 되돌린다. `=0` 설정 전에 실패하면 바뀐 것이 없다. U24-BT의 손 literal(M 0, L 5000)이 세 지점을 고정한다(MF4-10a는 단계 2, b·c는 단계 3에서 실패) |
| 새 행 oracle의 독립성 | 대체로 확인. 민감도는 S3-2 | 손 literal: FINALIZED, frame 24, chunk 6, 닫힌 code 문자열, warning 정규식, M 0/L 5000, queue 비움, chunk 행 수. U24-M·C는 실제 5.5 s 정체(r26 §8-5), U24-O·R·G는 JUMP. 고리 읽기는 계약 C6의 진단 표면이다 |
| 변이가 의도한 행으로 KILLED | 확인 | 15/15 verdict와 로그 실패 이유를 대조했다. MF4-1: U24-M submit False(녹음 중단). MF4-2·3: origin=permit → STORAGE_FAILED. MF4-4: U24-G origin=permit. MF4-5: U24-L 정체 없음(10 s). MF4-5b·9: D08. MF4-6: U24-M 고리에 D 기록 없음. MF4-7: U24-A·U23-S1·R2. MF4-8: U24-B DID NOT RAISE. MF4-8b: U24-B가 SESSION_OPERATION_IN_PROGRESS. MF4-10a~c: U24-BT M 5000. MO-1: U24-A 2.0 s 대기 |
| 제품 불변식(녹음 저장은 STT/LLM에 독립, AI 실패가 녹음을 멈추지 않음) | 확인. 남는 한계는 §6 | ContentStore(AI 쓰기) COMMIT 5.5 s 정체가 더는 녹음을 멈추지 않는다(U24-C, MF4-1로 R23 퇴행 검출). 60 s를 넘는 디스크급 정체는 승인된 안전 상한으로 드러난다 |

**capture COMMIT 전 시간 실패 지점 전수 대조:**
- **고친 지점**
  - D: deadline None + give_up 60 s
  - root: `_admission_wait`. `_check_capture` → `_sql_capture_valid` 안의 root도 포함한다
  - gate: `_admission_wait`
  - writer 관측: capture는 검사하지 않는다
  - sealed read bound: capture는 열지 않고 자체 1 s다(main과 같음, response §3.2 승인)
- **남은 지점**
  - native BUSY 5 s(승인)
  - `retry_sealed_read` 1 s(Windows 공유 위반, main과 같음)
  - writer 관측은 3회/10 ms 뒤 target-only로 넘어간다. 시간 실패가 아니다
- **영향 없음:** entry reconciliation(1 s)은 bound가 있으면 건너뛴다(`_sql_section` 조건). `_PermitExpired`는 capture에서 `state.failed` 뒤에만 생긴다. 이미 정체가 primary이므로 adapter의 `proof` 조건은 사실상 도달할 수 없고 무해하다.

## 4. 열린 항목(S3)

### S3-1 native 예산 문구: "in-process waits never spend it"과 구현의 차이

- **r26 §8-2 문구:** "starts at its first native BUSY; in-process waits never spend it"
- **구현:** 첫 BUSY 시각 + budget의 벽시계 deadline이다(`:2948-2951`). 그래서 첫 BUSY **뒤의** in-process 대기(재시도 사이의 D 재입장, root, gate)는 남은 native 창을 쓴다.
  - 이는 response §8-2 (ii)의 정의("첫 native BUSY부터 5 s")와 맞는다. 첫 BUSY 전의 대기는 쓰지 않는다.
- **실제 영향은 작다.**
  - native BUSY는 coordinator 밖의 연결(외부 process 등)에서만 생긴다.
  - 첫 BUSY 뒤 재입장에서 capture는 우선순위를 가진다. 이를 늦출 수 있는 것은 더 앞선 다른 capture나 짧은 root 보유뿐이다.
- **조치(문서):** U2 문서 r6의 boundary에 다음을 정확히 적는다. "capture native 예산 = 연결의 원래 busy_timeout, 첫 native BUSY/LOCKED부터 벽시계, 그 뒤의 in-process 대기는 포함된다." root가 엄밀한 "never"(native 재시도 시간만 누적)를 원하면 별도 결정이 필요하다. 검토자는 현행 유지를 권한다.
- 같은 문서에 상수 이름 차이도 적는다. r26은 `_ADMISSION_ROOT_LIMIT`, 코드는 `_ADMISSION_LIMIT`이다.

### S3-2 U24-M·C oracle 민감도

- U24-M·C는 `any(w["seconds"] >= 4.0)`만 단언한다. warning 단언도 "≥ 5.0일 때만"인 조건부다.
- 그래서 행 자체는 옛 5 s 예산을 넘었음을 증명하지 않는다. R23에서도 4.5 s 정체는 FINALIZED였다(probe).
- 느린 host에서 writer·seal 지연이 0.4 s를 넘으면 D 대기가 5 s 아래로 내려간다. 그때 행은 R23 판별력을 잃은 채 조용히 PASS한다. 후보가 거짓 PASS하는 것은 아니다.
- 실측 여유: 5.36 s(작성자 4회, 검토자 2회)이므로 여유는 0.36 s다.
- **권고:** 다음에 이 파일을 고칠 때 `max(seconds) >= 5.0` 단언(또는 정체 시작 직후 submit)으로 판별력을 행 안에 고정한다.

### S3-3 COMMIT 전 정체의 두 경로가 행으로 고정되지 않음

- 다음 두 정체 경로는 U24에 행이 없다.
  - capture가 RESERVED를 쥔 채 거래 중 root를 재획득하다 정체하는 경로
  - gate dict 잠금에서 정체하는 경로
- U24-L은 D 정체만, D08 subtrace는 `_check_capture` 안의 root 정체만 본다.
- 검토자 probe PR-1·PR-2가 정확 tree에서 PASS했다(§5). 두 경로 모두 다음과 같았다.
  - 원인 사슬은 `_AdmissionStalled` 하나이고 OperationalError는 0이다
  - `_sql_fenced`에 세션 없음, chunk 행 0, queue 비움
  - 고리 마지막 기록은 (admission, root|gate, stalled)이다
  - warning 정확히 1줄, recovery adopt 1 + recovered 1, quarantined 0
- 작성자가 스스로 밝힌 미고정 지점(S3-b staging 재전파, `_without_root` 보조 묶음, adapter `proof` 조건)은 대칭 또는 도달 불가로 판단했다.
- **권고(선택):** PR-1·PR-2를 이후 단위에서 행으로 채택한다.

## 5. 검토자 실행(정확 tree `e7d0aa5`, LF, Python 3.13.1)

- **실행기:** `tools/run_review.py` `1b0c6455…`
  - `git archive`(autocrlf 끔) 결과를 scratchpad에 풀고, probe를 `tests/integration/`에 복사한다.
  - `python -I`로 실행하고 sys.path는 tree와 tree/src만 넣는다. `recoryn.__file__`이 tree 안인지 단언한다.
  - 끝나면 임시 폴더를 지운다(`temp_removed: true`). archive sha256은 `0af51d01…`이다.
- **결과:** `runs/lf1/` 16 passed, 46.15 s. junit `531bf73b…`, summary `16354e1c…`

| 행 | 결과 | 비고 |
|---|---|---|
| U24-M | PASS 6.14 s | D 대기 5.3596 s acquired |
| U24-C | PASS 6.11 s | D 대기 5.3604 s acquired |
| U24-O, R, G | PASS | — |
| U24-L | PASS | `REGISTRATION_ADMISSION_WAIT point=D outcome=stalled seconds=0.305`, recovered 2 |
| U24-B, U24-A, U24-BT | PASS | — |
| U23-V4b | PASS | — |
| D01 | PASS | — |
| D08 | PASS 11.33 s | 강제 순서 두 개와 registration_case |
| D12 | PASS | 1000/5000 |
| PR-1(probe) | PASS | 거래 중 root 정체, 0.411 s |
| PR-2(probe) | PASS | gate 정체, 0.400 s |
| PR-3(probe) | PASS | 관리 1.51 s, recovery 1.59 s 성공, admission 기록 0 |

- probe 파일은 `tools/test_review_r24_probe.py` `ab041ab4…`다.
- **작성자 증거 대조:** 게이트 실행 20개(final-rows LF×3·CRLF, G17 LF·CRLF, 모듈 A~E LF·CRLF, mut-CONTROL, static2)의 `overlay_lf_sha256`가 후보 5파일과 같고, 꼬리 수치가 보고서와 같다. BASE `base-final-r23prod`의 행별 실패 이유도 의도와 같다. U24-M·C는 submit False(녹음 중단), O·R·G는 STORAGE_FAILED, L은 정체 없음, B는 DID NOT RAISE, BT는 M 5000이고, U24-A는 PASS(고정 행)다.
- **봉인 순서(mtime):** response 20:54 → decision-r26 21:19 → 감사 21:27 → case-space 21:34 → 시험 21:42 → OBS-1 부록 22:50:10 → 제품 최종 22:50:54. 봉인이 코드보다 먼저다. 문서 sha 앞 16자리가 보고서와 같다.
- **검토자가 돌리지 않은 것:** CRLF 재실행, 모듈 A~E, G17, 변이 재실행(HEAVY 제한). 원격 CI(진행 중, 기다리지 않음). Windows 실장비.

## 6. 남는 위험(결함으로 세지 않음)

- **stop 기본 timeout과의 상호작용:** desktop stop의 기본 timeout은 5 s다. sealer가 느린 D 보유자를 5 s 넘게 기다리면 stop이 `WRITER_ACK_PENDING`을 낸다. desktop은 `_ack_pending`으로 표시하고 다시 시도할 수 있다. main도 같은 부류다. R23처럼 녹음이 중단되는 것보다 낫다.
- **back-pressure 손실:** 긴 대기 중 seal FIFO와 capture queue가 차면 블록 거부(손실 계수)가 날 수 있다. 녹음 실패는 아니지만 행으로 고정되지 않았다(작성자 §8과 같음).
- **60 s 상한:** 60 s를 넘는 디스크급 정체(AI 쓰기 포함)는 승인된 안전 상한대로 녹음을 멈춘다.
- **`_session_operation` finally의 root 획득:** 무기한 대기다(기존 동작, §2.3).
- **문서 r6 반영 사항:** U2-D06의 capture 예산 범위, S3-1 문구, 고리 phase·point·0.1 s 문턱, 닫힌 code 2개, U24 행, D08 subtrace의 1.0 s 상한, U2-OBS-1

## 7. 산출(`build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/`)

- `report.md`는 쓰기가 거부되어 이 전문으로 대신한다.
- `tools/run_review.py`, `tools/test_review_r24_probe.py`
- `runs/lf1/`: junit.xml, pytest.log, summary.json, evidence/(행 JSON. 세션 descriptor 사본은 지움)


## Product review R15 - verbatim

CLASS B — severity S1 — publish hold yes

> root 저장 메모: 하위 분석가의 .md 쓰기를 하네스가 막아 root가 반환 전문을 저장했다. 증거 hash를 root가 대조했다(`evidence/calls.jsonl` 617d64e0…, `evidence/summary.txt` b26a208d…, `evidence/forced-attribution-diff.txt` 1e923302…, `evidence/loop1.log` b24298fd…, `evidence/loop2.log` 934610ae…). 아래 본문은 반환 전문 그대로다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r30.json`이다.

# U2 R23 CI core 3.11 실패 분류: GS11-H-029 owner-thread 호출 수 불일치

- 작성: 오케스트레이터 rcy-claude04의 root측 분석가(하위 에이전트). 읽기 전용 분석이다. 저장소 편집, Git 쓰기, herdr, 네트워크, Workflow 도구는 쓰지 않았다.
- 대상: R23 gate `4998604` CI run 51318040331 core 3.11. 로그는 `build/ci-evidence/u2-r23-4998604-core311.log`(736~988행)다.
- 비교 기준: main `ad4a7b1`, 현재 U2 R24 gate `e7d0aa5`. 시험 파일은 main, R23, R24에서 같다(`git diff --quiet`로 확인).
- 자기 최종 승인이 아니다. 비작성자 검토가 필요하다.

## 0. 결론

1. **GS11-H-029는 (histories=10000, tracks=2, operation=job)이다.** oracle을 기록한 행은 GS11-H-021 (1000, 2, job)이다.
2. **CI의 차이(+22 stat, +2 lstat)는 owner thread에서 SQLite 연결을 한 번 더 연 것과 정확히 일치한다.** `_DatabaseOwner._open` 한 번은 `check_path(db)`를 두 번(11성분 경로 × 2 = os.stat 22회), `identity.check()`를 두 번(os.lstat 2회) 부르고 추적되는 SQL은 0이다.
   - 추가 open이 생긴 이유는 U2의 Library R 연결 pool(`_READ_POOL_LIMIT = 2`)이다. 이 pool은 owner thread와 RecordingService writer thread가 함께 쓴다. owner가 R을 빌리는 순간 writer thread가 idle reader를 쥐고 있으면 owner는 새 연결을 연다.
   - U2에는 같은 종류의 비결정 출처가 하나 더 있다. D permit을 polling하는 `_WriteCoordinator.acquire`는 10 ms마다 `identity.check()`를 불러 os.lstat을 1회씩 더한다.
3. **main에는 이런 출처가 없다.** main의 owner 경로는 Library `_mutex`(threading lock)와 단일 연결만 쓴다. 기다리는 동안 OS 호출이 없으므로 owner 호출 수는 capture 타이밍과 무관하다.
4. **재현 결과(로컬 Python 3.13.1, coverage branch 사용, 한 번에 한 프로세스):**

   | 조건 | 트리 | 결과 |
   |---|---|---|
   | 자연 실행 | main | 5/5쌍 전부 일정(stat 356, lstat 0) |
   | 자연 실행 | U2 | 6/6쌍 전부 일정(524, 152) |
   | writer thread health checkpoint를 강제로 겹침 | U2 | 2/2쌍 실패(lstat 152 ≠ 153, D permit polling +1) |
   | 같은 섭동 | main | 2/2쌍 PASS, 값 불변 |

5. **분류는 B다.** U2가 owner thread에 도입한 timing 의존 비용이다. 상한이 있고 history 수와 무관하므로 제품 회귀는 아니다. 실패한 1000행이 아니라 10000행이 baseline(413/152)이었다. 이 값은 1-track job 행과도 같다. 따라서 history 규모에 따른 비용 증가의 흔적은 없다.
6. **심각도는 S1을 제안한다**(오케스트레이터 정의상 "U2 publish의 신뢰 가능한 CI를 막음"). U2가 필수 core suite의 결정성을 깨뜨렸고 R23 gate가 이미 이것으로 실패했다. publish하면 main CI도 낮은 빈도로 같은 실패를 겪는다.
   - 제품 결함은 아니다. 고칠 곳은 시험 쪽 한 파일(`tests/integration/test_deletion_history_races.py`)이다.
   - **publish 보류(yes)를 권고한다.** 시험 수정을 U2 tree(경로 집합 +1)에 넣고 exact-tree CI가 green이 된 뒤 publish한다.

## 1. 매개변수 식별

`H_GLOBAL = product((0,100,1000,10000), (1,2), ("job","page","delete","compact"))`는 1부터 번호를 매긴다. `H_ROWS`는 job과 delete만 남긴다.

| ID | histories | tracks | operation | oracle 역할 |
|---|---|---|---|---|
| GS11-H-017 | 1000 | 1 | job | key (1,job) 기록 |
| GS11-H-021 | 1000 | 2 | job | **key (2,job) 기록** |
| GS11-H-025 | 10000 | 1 | job | (1,job) 비교 |
| GS11-H-029 | 10000 | 2 | job | **(2,job) 비교, 실패** |

CI 로그 741행의 oracle은 `(1,'job'): stat 413, lstat 152`이고, `(2,'job')`(H-021)은 `stat 435, lstat 154`이다. H-029의 실측은 `413/152`다. 실패한 행은 1-track 값과 같은 baseline이었고, oracle을 만든 H-021이 baseline보다 +22/+2 높았다. sql 144, open 0, fstat 0, body 0, scandir 0, names 0, full_sql 0은 모두 같았다.

## 2. 정적 분석: owner thread의 stat/lstat 출처

### 2.1 계측 방식 (시험)

`hot_calls`는 os.stat, os.lstat, os.open, os.fstat, os.scandir를 감싸 owner(test main) thread의 호출만 센다.

- Python 3.11과 3.13의 `Path.lstat()`은 `os.stat(path, follow_symlinks=False)`를 부르므로 **"stat"으로 집계된다.**
- **"lstat"은 `os.lstat`를 직접 부른 경우만 센다.** U2에서 그런 곳은 `_DatabaseIdentity.check()`(`_library_db.py:135`) 하나다. main에는 직접 호출이 0이라 lstat 0이다.

### 2.2 U2 baseline의 구성 (e7d0aa5, attribution 계측으로 확인)

owner 3회 job 연산에서 stat은 `check_path` 37회 × 경로 깊이 + `_journal_stamp`의 직접 os.stat 6회다.

- **check_path 37회의 내역:** JobStore R `_open` 6회 × 2 = 12, `_journal_stamp`→`safe_path` 6, `_check_version`의 `self._db` 6, `_job_authority_state`의 `self._db` 12, 시험 자체의 `library._db.set_trace_callback` 1
- **검산:** CI 경로 깊이 11이면 37×11+6 = **413**이다. 로컬 scratchpad basetemp 깊이 14이면 37×14+6 = **524**다. 실측과 정확히 일치한다.
- **lstat 152:** 연산마다 `identity.check()`가 실행된다. 출처는 loan `_check`, `try_borrow`, `request`, `try_acquire`, `_open` 등이다.

### 2.3 +22 stat / +2 lstat 기제

- `_DatabaseOwner._open`(`_library_db.py:882-912`)의 비용은 `check_path(identity.path)` + `identity.check()` + connect + `_configure` + `check_path` + `identity.check()`다. CI 깊이 11에서 **os.stat 22 + os.lstat 2**가 된다.
- `_configure`의 PRAGMA는 trace callback을 붙이기 전에 실행되므로 sql 수는 변하지 않는다. CI의 sql 144가 같았던 것과 맞는다.
- owner thread가 Library R을 빌리는 곳은 `_SQLAccess.execute`의 `owner.borrow("R")`다. job_authority의 `_check_version`과 `_job_authority_state`에서 연산당 6회, 행당 18회 빌린다.
- `try_borrow`는 `_idle_reader()`가 비어 있을 때만 `_open`한다(`_library_db.py:1001-1003`). pool은 owner별(Library 하나)이고 thread 사이에 공유되며 최대 2개다(`:808`, `_retain_reader :943-953`).
- writer thread `recoryn-writer-recording`도 같은 Library pool에서 R을 빌린다. 예: `_checkpoint_health` → `checkpoint_capture_health` → `_store_health` → `_health_input`의 read `_sql_section`(`library.py:3349`). 강제 실험에서 writer의 `idle_hit`을 직접 관측했다.
- 두 thread가 동시에 빌리는데 idle reader가 1개뿐이면 한쪽은 새 연결을 연다. owner가 열면 정확히 +22/+2가 된다.
- 다른 조합은 수치가 맞지 않는다: job_authority의 `for _ in range(3)` 재시도는 23 stat에 lstat 여럿을 더하므로 맞지 않고, job 연산 중 `_history_version`을 바꾸는 쪽은 삭제 intent와 compat 쓰기뿐이다. `_db` 접근 2회와 polling 2회의 조합은 SQL 실행을 동반하므로 sql 수가 변했어야 한다.
- **두 번째 출처는 D permit polling이다.** 비용은 os.lstat +1/회이고 stat은 0이다. `job_authority` → `_sql_reservation(kind="job")` → `queue.acquire(request)`(`library.py:6110`)와 JobStore `_transaction_impl`의 `queue.acquire`가 해당한다. `_WriteCoordinator.acquire`(`_library_db.py:329-338`)는 `while not try_acquire(): wait(0.01)`이고 `try_acquire`는 매번 `identity.check()`를 부른다(`:303`). writer의 health checkpoint(W lane, D permit)나 sealer의 `register_chunk`가 D를 쥐고 있으면 polling 횟수만큼 lstat이 는다. 강제 실험의 +1 lstat이 이것이다.
- **CI에서 겹침이 생긴 경로(추정, 미검증):** health checkpoint는 `service.start()` 뒤 1초 throttle(`recording.py:574`)이 지나야 writer thread에서 일어난다. 로컬 owner 구간은 0.08~0.22 s라 자연적으로 겹치지 않았다. CI 3.11+coverage에서는 구간이 길어져 1 s 경계를 넘는 경우가 있었던 것으로 보인다.
- **track 수(1/2)는 원인이 아니다.** 겹침은 확률적이다.

### 2.4 main (ad4a7b1)

- `job_authority`(`library.py:670-713`)는 `with owner._mutex`(threading.RLock)와 단일 `self._connection`을 쓴다. pool, coordinator, `identity.check`가 없다.
- 기다리는 동안 Python 수준의 OS 호출이 없다. 따라서 owner 호출 수는 capture 타이밍에 의존하지 않는다. 같은 강제 섭동에서도 값이 그대로였다(§3).

### 2.5 R23 → R24

R24의 `_library_db.py` 변경은 `acquire(give_up=...)` 인자 추가뿐이다. job 경로는 `give_up=None`이라 동작이 같다. R pool은 R17(U2P-R-12)부터 바뀌지 않았다. **R24에도 같은 잠재 flake가 있다.**

## 3. 재현 (실행한 것)

- **트리 준비:** `git -c core.autocrlf=false archive <commit> src tests pyproject.toml | tar -x`로 scratchpad에 `tree_main`(ad4a7b1)과 `tree_u2`(e7d0aa5)를 풀었다. 시험 사본에만 계측을 넣었다(`tools/patch_test.py`, `tools/temp-test-instrumentation.diff`).
- **실행 명령:** `D:/project/Recoryn/.venv/Scripts/python.exe -I -m pytest -q -p no:cacheprovider -W error::ResourceWarning --rootdir <tree> --basetemp <scratch> [--cov=recoryn --cov-branch --cov-report=] <H-021> <H-029>`. 모든 행에서 `recoryn.__file__`이 해당 tree 안인 것을 확인했다. 실행 전마다 메모리를 확인했다(최소 RAM 8.77 GB, commit 4.78 GB).
- **실행 내역:** 총 15회 실행(30행), 약 22분.

  | 실행 | 트리 | coverage | 섭동 | H-021 (1000) stat/lstat | H-029 (10000) stat/lstat | 결과 |
  |---|---|---|---|---|---|---|
  | a1 | U2 | 아니오 | 없음 | 524/152 | 524/152 | PASS |
  | c1~c5 | U2 | 예 | 없음 | 524/152 ×5 | 524/152 ×5 | 5/5 PASS |
  | c1~c5 | main | 예 | 없음 | 356/0 ×5 | 356/0 ×5 | 5/5 PASS |
  | f1 | U2 | 예 | health checkpoint 강제 | 524/152 | 524/**153** | **FAIL**(line 425 해당) |
  | f2 | U2 | 예 | health checkpoint 강제 | 524/**153** | 524/152 | **FAIL** |
  | f1, f2 | main | 예 | health checkpoint 강제 | 356/0 | 356/0 | 2/2 PASS |

  - 섭동 방법: 시험 사본에서 `RCY_FORCE_HEALTH=1`이면 producer가 매 submit 전에 `service._last_checkpoint = 0.0`으로 둔다. main과 U2의 throttle 코드는 같다.
  - 강제 실험의 attribution 차이: U2 차이 행은 정확히 `+1 lstat _library_db.py:check:135 < try_acquire:303 < acquire:331` 하나다. pool 이벤트에서는 `('idle_hit', 'recoryn-writer-recording', 'library'): 1`이 보였다. owner Library open은 모든 실행에서 0이었다.
  - 한계: CI의 "+1 `_open`" 사례(pool miss) 자체는 로컬에서 재현하지 못했다. 그 기제는 §2.3의 정확한 산술과 writer thread가 같은 pool을 쓴다는 관측으로 뒷받침된다. 증명은 아니다.

## 4. 분류 근거

- **(A)가 아니다.** main에서는 자연 5/5와 강제 2/2 모두 owner 호출 수가 일정하다.
- **(C)가 아니다.** history 규모 의존 비용이 없다(10000행이 baseline, 로컬 1000/10000 12쌍 모두 같음). 추가 비용에는 상한이 있다(pool miss는 owner R borrow당 최대 1회, polling은 D를 쥔 시간 ÷ 10 ms). scandir, names, full_sql, body, sql은 정확히 같았다.
- **(B)다.** U2 R17(U2P-R-12) 이후 shared R pool과 D permit polling이 owner thread의 stat/lstat 수를 capture 타이밍에 의존하게 만들었다. 설계상 의도된 비용이다. GS11 설계의 독립 oracle(`docs/testing/gs11-deletion-history-scale-cases.md` §7.1-4 "값이 H와 비례하면 불합격")이 겨냥한 비례성과는 무관하다. 단, 시험의 exact 동등 비교는 "호출 수가 결정적"이라는 더 강한 가정을 썼고 U2는 그 가정을 깼다.

## 5. 최소 시험측 수정 제안 (작성자 재배정 필요, 미적용)

**위치:** `tests/integration/test_deletion_history_races.py`의 `hot_calls`(약 251행)와 oracle 비교(422~427행).

1. **history를 건드리는 범주는 exact로 유지한다.** 기존 open, fstat, scandir, names, body, full_sql, sql에 신규 `journal_meta`(owner-thread os.stat/os.lstat 중 경로가 `deletion-journal` 디렉터리 아래 항목인 것)를 더한다.
2. **총 stat/lstat은 history와 무관한 경합 예산 안의 차이만 허용한다.** 예: `abs(calls[k] - oracle[k]) <= 128`(k = stat, lstat). 독립 oracle(산술): ΔH = 9000, job 행은 job_authority를 6회 부른다. per-history 비용이 호출당 1/400 이상이면 Δ ≥ 135 > 128로 검출된다. 경합 잡음 한 건은 pool miss 2·depth+2(CI 24, 로컬 30) 또는 polling 1 lstat/10 ms다. 예산 값은 작성자가 delete 행(oracle stat 1055, fstat 9)까지 강제 섭동으로 실측해 확정해야 한다.
3. **대안(덜 바람직):** 행마다 2회 측정 후 범주별 최솟값 비교, 또는 capture가 없는 정지 구간 측정을 따로 두어 exact 비교.
4. **수정의 수락 증거(제안):** mutation M1(journal 항목 일부 os.stat), M2(64 history마다 root/db os.stat 1회, Δ = 846 > 128), M3(hot 경로 전체 조회, full_sql로 검출). 비변이 섭동 P1(health checkpoint 강제, job/delete), P2(capture측이 R loan 1개를 쥐어 owner pool miss 강제)는 PASS해야 한다. 회귀 대조: main과 U2 양쪽 LF/CRLF, 3.11/3.13에서 H-017/021/025/029와 delete 4행. CRLF clone 전체 suite + coverage를 따른다.

## 6. 심각도와 publish 판단

- **S1(제안).** U2가 필수 CI(core 3.11, `--cov` 전체 suite)의 결정성을 깼고 R23 exact-tree gate가 이것으로 실패했다. R24에도 같은 기제가 남아 있다. publish하면 main과 이후 모든 작업자의 gate가 낮은 빈도로 무작위 red가 된다. 제품 결함이나 규모 회귀를 숨기지는 않는다.
- **publish 보류: yes.** 시험 한 파일을 U2 경로 집합에 추가하고 비작성자 검토와 exact-tree CI green을 거친 뒤 publish한다.

## 7. 미검증과 한계

- CI 사례의 pool miss를 로컬에서 직접 재현하지 못했다.
- 로컬은 Python 3.13.1뿐이다. 3.11이 더 잘 걸리는 이유는 추정이다.
- 자연 발생 빈도는 측정하지 않았다(로컬 0/12쌍).
- delete 행도 같은 D/pool 경로를 지나므로 같은 flake 가능성이 있다. 실행하지 않았다.
- 제안한 예산 128은 산술 설계값이며 실측으로 확정하지 않았다.

## 8. 산출물

- `evidence/`: `calls.jsonl`, `summary.txt`, `forced-attribution-diff.txt`, `loop1.log`, `loop2.log`
- `tools/`: `patch_test.py`, `run_pair.sh`, `summ.py`, `attrdiff.py`, `loop1.sh`, `loop2.sh`, `temp-test-instrumentation.diff`
- scratchpad 임시 tree와 basetemp는 삭제했다.


## Product review R16 - verbatim

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 재검토자의 .md 쓰기를 하네스가 막아 root가 반환 전문을 저장했다. 대조한 증거는 `repro/test_zz_review_r1.py` f4ad3005…, `repro/pytest.log` 5c2c5a3b…(5 passed)다. 아래 본문은 반환 전문 그대로다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r31.json`이다.

# G04-F3-HOLD-U2 FIX-R25 비작성자 재검토(review-root-r1)

- **검토자:** root(rcy-claude04)가 배정한 비작성자 재검토자. 작성자는 rcy-claude-pa다.
- **대상:**
  - FIX-R25 `build/g04-f3-hold-u2-implementation/fix-r25/`(report.md `3071e66e05bca893` REVIEW_READY)
  - 정확 tree gate `813f35b7f2a690a1dd198e41e042d3aea6e51ef2`(부모 main `44fa342`)
- **판정 근거:** decision-r29, decision-r30, 분석 `build/g04-f3-hold-u2-ci-r23/analysis-root/report.md`, pB 메모 §4
- **방식:**
  - 거의 읽기만 했다. 재현은 gate tree의 scratch 사본(`git archive 813f35b`)에서 한 프로세스로 5행만 돌렸다.
  - 실행 전 메모리: RAM 10.98 GB, commit 5.58 GB
  - 저장소 편집 0, Git 쓰기 0, herdr·네트워크·Workflow 0
  - 813f35b의 CI는 기다리지 않았다.
- 이 보고는 단독 최종 승인이 아니다. 통합 판단은 root가 한다.

## 1. 제품 bytes가 e7d0aa5와 같은가: 같다

- **gate 경로 집합:** `git diff --name-only 44fa342 813f35b`는 spec-exact27-r25.json의 27경로와 정확히 같다(대칭차 0). 그 밖에는 바뀐 것이 없다.
- **27경로의 byte 대조:** gate blob의 LF sha256, spec의 `lf_sha256`, candidate 파일의 LF sha256이 27/27 같다.
  - e7d0aa5 blob과 같은 경로는 24개다. 제품 7개 `src/recoryn/{app/recording.py, content/store.py, jobs/__init__.py, storage/_coordination.py, storage/_library_db.py, storage/chunks.py, storage/library.py}`가 모두 여기에 든다.
  - 다른 경로는 시험 3개뿐이다: `test_seal_mutex.py`, `test_append_fencing.py`, `test_deletion_history_races.py`.
- **e7d0aa5..813f35b의 src 차이:** `ui/ai_bridge.py`, `ui/content.py` 2개뿐이다. 둘 다 main ad4a7b1..44fa342에서 온 변경이다. 이 구간의 변경 5경로는 27경로와 겹치지 않는다.
- **산출물 무결성:** `sha256.txt` 154줄 전부 일치(불일치 0, 누락 0). report.md `3071e66e…`, case-space.md `d7d2dc0a…`, 부록 `c6af06fd…`, spec `5a5da027…`

## 2. test_seal_mutex.py: CI-TIMING-01·02의 뜻을 지키고 main보다 강하다

### 2.1 측정기가 U2의 실제 root 보유를 본다

- **patch 지점이 모든 root 사용처를 덮는다:** patch 지점은 `library._mutex`와 `coordination._roots[root]`다. `library.py`는 root를 `self._mutex`·`owner._mutex`로만 쓰고, `_coordination.py:262`는 `root_mutex(root)`를 호출할 때마다 조회한다. `_library_db.py`에는 root 참조가 없다.
- **보유 기록:** `acquire/release`가 RLock 깊이 0↔1 경계에서 보유를 기록한다.
- **`_is_owned` 위임:** 실제 lock에 위임하므로 U2의 동작이 그대로 유지된다.
- **lane 계측:** `_ConnectionLoan._check`를 감싼다. 감싸는 대상은 이 Library의 `_sql_owner` loan뿐이다. 등록 COMMIT은 감싼 연결에서 일어나므로(`_library_db.py:1269`, `:727`) `name == "commit"` 지연은 실제 등록 COMMIT에 걸린다.
- **root 안 SQL은 계측 밖으로 숨을 수 없다:** U2에서 `_db`가 legacy `_connection`을 돌려주는 경우는 `_sql_owner is None`일 때뿐이다(`library.py:953-960`).

### 2.2 판정의 뜻: 유지되고 강해졌다

- **HB4·IDX-UI:** 판정(attributable·CPU < `HOLD_LIMIT_SECONDS`)은 그대로다. 새 배선은 셋이다: 판정 가족의 보유 기록 ≥ 1, 그 가족의 root 밖 SQL ≥ 1, 판정·대상 가족 보유의 root 안 SQLite = 0. root 안 SQLite가 0이면 attributable은 wall clock과 같아 main의 "wall − SQLite"보다 엄격하다.
- **LATQ:** 삭제된 단언(sealer 보유 안 SQLite ≥ 0.65 s)은 세 단언으로 바뀌었다: 주입 ≥ 1회이고 모두 root 밖, root 밖 최장 SQL ≥ 0.65 s, sealer wall-clock 보유 < 0.5 s. 모든 LAT 행에 sealer 보유 기록이 있어야 한다는 배선이 더해졌다. 대체 없이 삭제된 단언은 없다(diff 전수 확인).
- **main 코드에서의 동작:** 새 파일은 main에서 실패한다(main은 root 안에서 SQL을 실행). U2 경로 집합에 들어가므로 문제없다.

### 2.3 비작성자 재현(gate tree, 한 프로세스, `review-root-r1/repro/`)

- **대조 행(gate bytes 그대로):** 3행 모두 PASS — LATQ(commit_delays 6, while_holding 0, root 밖 최장 0.7195 s, sealer 최대 보유 3.7 ms, fifo 0, 거부 0), HB4-finalize-before-register, U23-V4b.
- **RX-1(검토자 제품 측 변이, guard와 독립):** `_SQLAccess.commit`이 `run` fence 없이 COMMIT하고 그 COMMIT에 한해 `owner.outside()` guard를 건너뛴다.
  - **LATQ: KILLED**(`test_seal_mutex.py:1099`). sealer 보유 0.7025 s 중 SQLite 0.7024 s, attributable 0.0001 s였다.
  - **HB4: KILLED**(`:636`, root 안 SQLite = 0 단언).
  - main 시대 oracle이었다면 둘 다 통과했다. 작성자의 MS-1·MS-1b는 제품 guard에서 죽었고 MS-4는 시험 측 주입이어서, guard와 독립인 oracle 민감도 공백을 RX-1이 닫는다.
- **기록:** `5 passed in 20.95s`. import 출처는 scratch tree `src/recoryn/__init__.py`다.

## 3. V4b oracle: 필요한 만큼 엄격하다

- decision-r29 문구와 정확히 같다: publication 기록 중 past_deadline True는 정확히 1건이고 (register, acquired)다. 나머지는 (register, acquired, False)만 허용하고, stalled는 0이다.
- sealer thread는 하나이므로(`recording.py:344-347`) 주입된 등록 하나만 past_deadline이 된다.
- CI의 추가 기록은 `acquire(blocking=False)`가 writer의 짧은 보유와 겹친 정상 경로다. 새 oracle은 이 정상 기록만 허용한다.
- MV4b-1과 MF2-1은 둘 다 `late` 단언에서 KILLED다.

## 4. test_deletion_history_races.py

- **범주:** `hot_calls` 키 10개 중 8개(HISTORY_EXACT)는 exact, stat·lstat 2개만 예산이다. 기존 단언은 그대로다.
- **journal_meta:** P0 값은 job 12, delete 54다. 타이밍 잡음원(pool miss `_open`, D polling)은 deletion-journal 경로를 건드리지 않아 journal_meta는 타이밍과 무관하다(디렉터리 자체도 세는 점은 S3-2).
- **예산 128(P 로그 10개 재파싱):** 최대 Δ는 stat 24, lstat 4다. 128은 H3 규칙(≥ 2배, < M2 실측 846)을 만족한다.
- **변이:** M1(journal_meta 72 ≠ 18), M2(846 > 128), M3(full_sql 6 ≠ 0) 모두 KILLED.
- **민감도:** 예산 때문에 journal 밖 history 비례 비용은 "history·호출당 ≥ 약 1/422"부터 검출된다. 이 trade-off는 decision-r30이 정했고 시험 주석에 산술이 있다.
- **main 대조:** main ad4a7b1 제품 + 새 시험으로 H16 16 passed다.

## 5. oracle 독립성과 변이별 검출 행(로그 확인)

| 변이 | 검출 행·단언 |
|---|---|
| MS-2 | HB4 9·IDX-UI 4: `any(judged details)`. LATQ: `longest_detail is not None` |
| MS-3 | HB4·IDX-UI: root 밖 SQL 호출 > 0. LATQ: `delayed` 빈 값 |
| MS-4 | LATQ: attributable 0.7005 ≥ 0.5 |
| MS-1·MS-1b | 15건, 제품 guard. 의도는 RX-1로 보완 |
| MV4b-1·MF2-1 | V4b `late` |
| M1·M2·M3 | §4 |

## 6. 실제 제품 회귀를 숨길 위험

- 제품 변경은 0이다. seal 쪽 판정은 main보다 엄격해졌다(RX-1로 확인). V4b는 정상 기록만 추가로 허용한다. DHR은 history를 건드리는 범주를 전부 exact로 유지한다. 숨겨지는 회귀 경로는 찾지 못했다.

## 7. 지적(OPEN)

- **S3-1 — lstat 예산은 시간에 비례하는데 실측은 로컬 고속 디스크뿐이다.** D polling은 owner가 D를 기다리는 10 ms마다 lstat을 1회 더하므로 128은 "owner의 D 대기 누적 약 1.28 s"까지만 견딘다. CI 디스크의 꼬리는 대표하지 못한다. 권고: GS11 문서에 "HISTORY_EXACT가 모두 같고 lstat만 예산을 넘으면 경합으로 분류" 규칙을 적고, 선택으로 writer health commit 0.7 s 지연 P3 실측을 더한다.
- **S3-2 — journal_meta의 문구와 필터가 조금 다르다.** 구현은 `"deletion-journal" in path`라 디렉터리 자체도 센다. 문서와 주석 문구를 "디렉터리와 그 항목"으로 맞춘다.
- **S3-3 — 문서 후속이 gate tree에 없다.** G15 사례 문서의 CI-TIMING 배선 문구, GS11 §7.1, boundary 문서. 작성자가 p9 U2 문서로 적어 두었다.

## 8. 미검증

- Python 3.11(이 PC는 3.13.1뿐), DHR H 행 재실행(작성자 로그 재파싱으로 대신), 전체 suite·CRLF(작성자 게이트 로그 18개 통과 수만 확인), 정적 검사(작성자 로그만).

## 9. 재현 명령과 정리

- scratch에서 `git -c core.autocrlf=false archive 813f35b src tests pyproject.toml | tar -x` 뒤 `.venv/Scripts/python.exe -I -m pytest -q -rA -p no:cacheprovider --rootdir <gate> --basetemp <scratch>`로 5행을 돌렸다. scratch tree, basetemp, TEMP는 삭제했다.


## Product review R17 - verbatim

U2P-R-28: 시험 rig 불일치(제품 회귀 없음) · S2, gate 차단 / U2P-R-29: (A) 시험 oracle 과엄격(느린 CI에서 정당한 비최종 결과) · S3 — publish hold yes

> root 저장 메모: 하위 분석가의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 증거 hash를 root가 대조했다(`obs-aib-01-writer-names.diff` eade0f96…, `perf-audit-thread.diff` 122e7408…, `patch_obs.py` 3f7b91a1…, `patch_perf.py` 3827d70f…, `run_perf.py` 5bfaac36…, PERF 측정·이벤트 JSON 3쌍). 판정과 근거는 반환 본문 그대로이고 일부 표는 요지만 옮겼다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r35.json`이다.

# U2 R25 gate CI 실패 분석(root 분석자)

- 대상: gate 813f35b(parent main 44fa342, OBS-AIB-01 포함), CI run 51432264067. 로그: `build/ci-evidence/u2-r25-813f35b-core311.log`, `core313.log`.
- 표기: [실행]은 scratch 사본에서 돌린 결과, [판독]은 코드를 읽은 결과, [추론]은 둘에서 이끈 판단이다. 매 실행 전 RAM·commit을 확인했고 한 번에 한 프로세스, 모든 실행에서 `recoryn.__file__`이 사본 안임을 assert했다.

## U2P-R-28 — tests/ui/test_obs_aib_01_ui.py 5행

### (a) 주입 위치와 U2에서 대신 실행되는 경로 [판독]

- ui/ai_bridge.py, ui/content.py, 시험 파일은 44fa342와 813f35b가 같다. 바뀐 것은 content/store.py와 storage/library.py다.
- main: `ContentStore._live(self._db)` → `library.get_session` → `Library._live` → `_writer_intent`. 그래서 주입이 닿는다(OSError면 `_authority.invalidate()`와 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`, True면 `StateConflict`).
- U2: `_live`는 R loan 연결이므로 `library._content_session_fence(connection, sid)`를 부르고, 펜스는 `_reserved_intents`, `_authority.known`, `_writer_target(sid)`, `deleted_sessions`만 본다. `_writer_intent`는 불리지 않는다.
- 행별: 03 load 성공(HISTORY_REFUSED 기대), 04 거부 없이 표시(DELETED_REFUSED 기대), 05 `raised == []`, 09-bridge·09-window `DID NOT RAISE ValidationError`. 패치하지 않은 gate 사본에서 같은 5행이 실패하고 문구도 CI와 같다[실행].

### (b) 동등한 지점에 주입하면 제품 동작은 유지되는가 [실행]

- U2에서 동등한 지점은 펜스가 부르는 `_writer_target` 안의 `_writer_names()`다. 여기서 OSError가 나면 펜스가 `_invalidate_same_history_observation(cut)`과 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾼다.

| 실행 | 결과 |
|---|---|
| gate 사본 + 패치 | 10 passed |
| main 44fa342 사본 + 같은 패치 | 10 passed |
| M1: ai_bridge.py:404의 `(StateConflict, ValidationError)`를 `StateConflict`로 되돌림 | 02·05 실패(kill) |
| M2: 수신증 변화 시 다시 load하는 조건에 `and False` | 03·05·09-bridge·09-window 실패(kill) |

- 결론: U2에서도 제품 동작이 모두 유지된다. 시험 rig만 맞지 않았고 gate를 막으므로 S2다. 참고: U2 펜스는 관찰 cut이 같을 때만 수신증을 무효화한다(main은 무조건). 시험이 확인하는 UNAVAILABLE 전이는 유지된다.

### (c) 최소 시험 수정과 독립 oracle

- 주입 지점: `library._writer_names`(두 tree 모두 per-session intent 판정에서만 읽음). 03·05·09는 helper `break_journal_names()`가 `on`인 동안 OSError를 내고 `hits`를 센다. 04는 `frozenset({lone.session + ".json"})`을 반환한다.
- 독립 oracle: 기존 literal을 그대로 쓰고 도달 oracle `assert broken["hits"] >= 1`(04는 `assert hits`)을 더한다.
- 파일: `obs-aib-01-writer-names.diff`, `patch_obs.py`. 이 시험 파일은 U2 경로 집합(FIX-R26)에 들어간다.

## U2P-R-29 — test_management_never_blocks_another_recording[G04-F3-PERF-finalize-900] (core3.11)

### chunk_count가 없는 반환 [판독]

- 813f35b `finalize_unfinished`(library.py:4823)에서 chunk_count가 없는 반환은 `recover_session(...)["health_recovery"]["status"] == "DEFERRED"` 분기(4901-4909) 하나뿐이다.
- DEFERRED는 `_recover_capture_health`(3816)가 관리 health authority(3205)에서 `_authority.valid()`(수신증 수명 30 s, deletion_history.py:34)를 얻지 못할 때 나온다. 만료 수신증 갱신은 recover가 끝난 뒤(4910)와 `_finalize_session`(4355)에서만 한다. 시험은 녹음 전에 `verify_deletion_history(fresh=True)`를 한 번만 부른다.

### CI 로그 근거 [판독]

- CI finalize 50.8 s(로컬 정상 24.2 s). verify_bundle·scan_prefix 1800(정상 3600), open_file 3600(7200), os.open 5400(10800). recover 단계에 해당하는 절반만 했고 seal 단계는 실행되지 않았다(DEFERRED와 일치).
- 관리 작업 귀속 root 보유 최대 3.8 ms, `management_long_holds`·`work_inside` 비어 있음 — 관리 작업이 막힌 흔적은 없다. 이 runner는 suite 전체에 1:36:26이 걸렸다(R24 1:14:55).

### 재현 [실행]

| 실행 | 결과 |
|---|---|
| gate 사본, 수정 없음 | 통과(68.9 s), finalize 24.2 s |
| `library.verify_bundle` 호출마다 35 ms 지연 | KeyError('chunk_count') 재현, health 시작 시 `receipt_valid=False`, DEFERRED(DELETION_HISTORY_UNAVAILABLE), 카운터가 CI와 일치 |
| 같은 지연 + 5초 감사 thread | 통과(248 s), finalize 155 s, 감사 30회 READY, RECOVERED_UNCLEAN, (900, 86,400,000) 성립, rejected·dropped 0 |

### main에도 같은 노출이 있다 [판독]

- 44fa342에도 같은 DEFERRED 분기(3294), 같은 수신증 갱신 위치(2827, 3303), 같은 `sealed["chunk_count"]` oracle이 있다. 제품 바이트는 R24 이후 그대로다.

### 분류 [추론]

- (A) S3. 제품은 수신증이 만료되자 fail-closed로 문서화된 DEFERRED를 반환했고 데이터 변경은 없다. 시험은 앱의 주기 감사(HistoryAuditCoordinator, 5 s) 없이 30초 수신증 하나로 50초짜리 작업을 돌린다. runner 속도에 따라 결정되는 실패라 순수 flake(C)는 아니다.

### 최소 시험 수정

- 관리 작업이 도는 동안 5초마다 `library.verify_deletion_history()`를 부르는 thread `g04-history-audit`를 둔다(meter는 g04-management만 판정). 최종 oracle은 그대로다. 파일: `perf-audit-thread.diff`, `patch_perf.py`. DEFERRED 뒤 1회 재시도 안은 권하지 않는다.

### 후속 관찰(공개 차단 아님, main에도 있음) [추론]

- 앱 감사 없이 Library를 직접 쓰거나 감사가 멈춘 상황에서 recover 검증만으로 30초를 넘는 큰 세션이면 `finalize_unfinished`는 재시도할 때마다 DEFERRED가 된다(recover 앞에서 수신증을 갱신하지 않음). 별도 항목으로 추적하기를 권한다.

## publish 판단

- hold yes. R-28 때문에 gate가 두 Python 모두에서 결정적으로 빨갛다. 두 시험 수정을 FIX-R26(U2 경로 집합)에 넣고 새 exact-tree gate로 확인한다. 제품 바이트는 바뀌지 않는다.


## Product review R18 - verbatim

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정과 근거는 반환 본문 그대로이고 일부 서술은 요지만 옮겼다. 증거는 같은 폴더의 `gate-check.txt`, `obs-gate-run.log`, `obs-gate-run-info.json`, `tools/` 2개다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r36.json`이다.

# G04-F3-HOLD-U2 FIX-R26 비작성자 재확인(root r1)

- **검토자:** root가 띄운 비작성자 재확인 하위 에이전트. 작성자는 rcy-claude-pa다. 최종 승인이 아니다.
- **대상:** `fix-r26/report.md` `2eed8eca…`(REVIEW_READY), `spec-exact28-r26.json` `57e78e96…`, gate `26dfadcb5204d1797db1c7f02eeeb4d533b62c3f`(parent main `a108589`).
- **근거:** decision-r34·r35, 분석 `build/g04-f3-hold-u2-ci-r25/analysis-root/report.md`, root diff `obs-aib-01-writer-names.diff` `eade0f96…`, `perf-audit-thread.diff` `122e7408…`.

## 판정 요약

| 항목 | 결과 |
|---|---|
| (1) 제품 bytes 불변 | 성립 [실행]. `src/` 7경로가 `e7d0aa5`·`813f35b`·`26dfadc`에서 spec 값과 같다. R25 대비 추가 경로는 `tests/ui/test_obs_aib_01_ui.py` 하나, LF sha 변경은 `tests/integration/test_unfinished_recovery.py` 하나다. 28경로는 main `44fa342`부터 `a108589`까지 바뀌지 않았다 |
| (2) OBS-AIB-01 시험 변경 | 성립. 지운 `assert`는 0이고 literal oracle(HISTORY_REFUSED, DELETED_REFUSED, PREPARATION_BLOCKED, `(HISTORY,)`, READY/UNAVAILABLE, load·paint 횟수)이 모두 남았다. 도달 oracle(03·05 `broken["hits"] >= 1`, 04 `assert hits`)이 더해졌다. `_writer_names`는 pre-U2(`_writer_intent`)와 U2(펜스 → `_writer_target`, U2 `_writer_intent`도)가 함께 지나는 지점이다. M1·M2는 의도한 oracle 줄에서 kill됐다 [인용]. gate tree 사본에서 obs 파일만 한 프로세스(`python -I`, `-W error::ResourceWarning`, 출처 단언)로 10 passed(6.85 s) [실행] — 작성자 기준 이후 바뀐 `ui/content.py`·`ui/main.py` 위에서 처음 확인한 실행이다 |
| (3) PERF 감사 thread | 성립. +14/−0 순수 추가, 최종 oracle 불변. 판정은 thread 이름 `g04-management` 정확 일치로만 하므로 `g04-history-audit`는 판정에 들어가지 않는다. `finally`에서 stop 후 `join(60)`. 감사는 관리 보유 값과 root 안 작업 감시를 줄일 수 없어 관리 차단 회귀를 가리지 않는다. 감사가 죽으면 느린 runner에서 다시 실패하는 fail-safe 방향이다 |
| (4) gate `26dfadc` | 성립 [실행]. parent 하나, `a108589` 대비 정확히 28경로, 28 blob 모두 spec LF sha256과 같다. tree `898544f6…`, trailer 0 |

- 새 지적은 0건이다. 범위 밖 후속 DEF-FINALIZE-RECEIPT(S3, main에도 있음)는 OPEN 수에 넣지 않았다.

## 관찰(지적 아님)

1. 작성자의 두 파일 LF·CRLF 실행에는 CI의 `-W error::ResourceWarning`이 없었다. obs 파일은 이 검토에서 그 플래그로 통과했고, PERF 3행은 R26 gate CI가 확인한다.
2. `print("AUDITS", audits)` 진단 출력이 남아 있다(CI `-q`에서는 실패 때만 보임). 남길지는 root가 정한다.
3. `auditor`는 non-daemon이고 `join(60)` 뒤 `is_alive()` 단언이 없다(기존 `worker`와 같은 패턴, 누수 위험 낮음).

## 확인하지 않은 것

- R26 gate CI(실행 중). PERF 행 로컬 실행(지시와 L35). pre-U2 tree 위 obs 실행은 분석가 결과 인용. 두 파일 밖 suite, CRLF clone, mutation 재실행.

## 운영

- 쓰기는 `review-root-r1/`에만 했다. gate tree 사본과 TEMP는 지웠다. 공유 scratchpad의 기존 `lib_u2.py`를 덮어썼다(지금 내용은 U2 `library.py` `157ce777…`).


## Product review R19 - verbatim

A: 시험 리그 불일치(제품 회귀 아님) · S3 / B: CI-TIMING(간헐, 하네스 liveness 틈) · S4 — publish hold yes

> root 저장 메모: 하위 분석가가 작성 규칙상 report.md를 쓰지 않고 본문을 반환해 root가 그대로 저장했다. 증거는 같은 폴더의 39개 파일이고 해시는 `sha256.txt`다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r43.json`이다.

# U2 R26 gate CI 실패 분석(root 분석자)

- 대상: gate `26dfadc`(parent main `a108589`), CI run 51461380149. 로그: `build/ci-evidence/u2-r26-26dfadc-core311.log`(2 failed / 32494 passed), `core313.log`(1 failed / 32495 passed).

## A. S3A-G1-V-REAL (3.11·3.13 모두 실패, 결정적)

### A-1 원인
- 이 행은 6df4ce0과 함께 들어왔습니다. 게이트 트리와 main 2237acb의 `tests/ui/test_ui_s3a_ui.py`, `src/recoryn/ui/content.py`는 바이트까지 같습니다.
- U2 `content/store.py`에서 `_db`는 property입니다. 읽기 밖에서는 legacy L 연결(`_connection`)을 가리킵니다.
- 모든 읽기는 `_connection_read`를 거쳐 `_sql_owner.borrow("R")`로 새 readonly 연결을 엽니다. 이 연결은 `loan._raw()`를 거치므로 `reusable=False`가 되고, 반납할 때 닫힙니다. 그래서 ContentStore의 idle reader pool은 늘 0입니다(실측 0).
- 따라서 동작 전에 `store._db.close()`를 해도 `transcript()`는 성공합니다. 패널이 판을 바꿔 536행의 단언이 실패합니다.

### A-2 재현 (로컬 3.13.1, 행마다 별도 프로세스, `-W error::ResourceWarning`, `recoryn.__file__`가 사본 안인지 확인)
- 게이트 사본, 원 행: 1 failed (536행).
- main 사본, 원 행: 1 passed.
- 게이트 사본, 원 파일 전체: 1 failed, 36 passed. 실패는 V-REAL 하나뿐입니다.
- 주입 방식별 probe(V 자리):
  - 게이트: legacy만 닫기, idle reader 닫기, 둘 다 닫기 모두 아무 예외 없이 판이 바뀝니다.
  - 게이트와 main 모두, 공개 close: `StateConflict("CONTENT_STORE_CLOSED")`가 나고 판과 index 유지, GENERIC, slot_errors 0, raw 동일입니다.
  - main, `_db` 닫기: `sqlite3.ProgrammingError`가 나고 판 유지, GENERIC입니다.

### A-3 판정
- (a) 제품은 맞게 처리합니다.
  - 공개 close를 쓰면 위 probe처럼 제품 결과가 맞습니다.
  - 읽기가 실제로 쓰는 R 연결을 읽는 도중 닫으면 sqlite3가 직접 `ProgrammingError`를 냅니다. 이 예외는 `_connection_read`에서 `_LaneError`만 잡으므로 원형 그대로 패널까지 갑니다. 패널 guard가 판을 유지하고 GENERIC을 냅니다.
  - 죽은 연결로 loan을 정리하는 경로에서도 `_active`가 회수되어 teardown close가 멈추지 않습니다.
  - 제품 회귀는 없습니다.
- (b) 최소 시험 수정(`fix-r27-s3a-v-real.diff`, 현재 작업 트리에 `git apply --check` 통과)
  - `ClosedUnder`를 추가합니다. 기존 `store._db.close()` 줄은 주석까지 그대로 둡니다. 첫 `_load`가 넘겨받은 연결(그 읽기의 `store._db`)도 한 번 닫습니다. `store.transcript`는 바꾸지 않고 통과시키며 관찰만 합니다.
  - 기존 `assert real or (...)` 바로 뒤에 도달 oracle을 넣습니다.
    - `closed_store_db == [True]`
    - `raised == [(sqlite3.ProgrammingError, "Cannot operate on a closed database.")]`. 이 문구는 sqlite3 자체의 literal입니다.
  - 기존 literal oracle은 모두 유지합니다.
  - 결과:
    - 행 단독: 게이트, main 모두 passed.
    - 파일 전체: 게이트, main 모두 37 passed.
    - ruff check와 format --check 통과.
  - 대조 C1: 게이트에서 읽기 중 닫기만 빼면 도달 oracle에서 `raised == []`로 실패합니다. R26 상황을 이름으로 잡는다는 뜻입니다.
  - 버린 대안:
    - 공개 close: 예외가 StateConflict가 되어 M3를 잡지 못합니다.
    - idle reader 닫기: pool이 0이라 도달하지 않습니다.
- (c) 변이 (`ui/content.py`, 수정된 REAL 행)
  - 다음 5개를 게이트와 main 양쪽에서 모두 잡습니다.
    - M1: 집합을 UI-S3-AB 이전으로 되돌림
    - M2: OSError만 남김
    - M3: OperationalError만 남김
    - M4: V 자리 guard만 되돌림
    - M5: index 복원 삭제
  - 게이트에서 파일 전체를 M3로 돌리면 1 failed(V-REAL)입니다. V-OS, V-SQL, V-CLS는 M3에서 살아남습니다. 즉 R26 상태에서는 M3를 잡는 시험이 하나도 없습니다.
- 분류: 시험 리그 불일치 · S3. CI를 막지만 시험만의 문제입니다. 다만 고치기 전까지 M3 탐지가 비어 있습니다.
- 권고: R27에서 `tests/ui/test_ui_s3a_ui.py`를 U2 경로 집합에 넣습니다(29경로). `docs/testing/ui-s3-ab-cases.md`의 행 정의("저장소 연결을 밑에서 닫아 실제 ProgrammingError")는 그대로 맞으므로 문서를 바꿀 필요는 없습니다. 바꾸면 30경로가 됩니다.

### A-4 OBS (변이 전용, 부수 관측)
- 게이트 파일 전체를 M2로 돌렸을 때 3회 중 2회 native abort가 났습니다.
  - 증상: 0xC0000005, "Fatal Python error: Aborted"
  - 위치: S3A-G1-N-OS의 Rig 생성 중 `pump`의 GC 시점. 그때 privacy worker가 `security/ledger.py` `_state`에 있었습니다.
- 대조:
  - 게이트 나머지 1회: 13 failed로 정상 종료.
  - 게이트 창 슬롯 4행만: 2회 모두 crash 없음.
  - main 파일 전체 M2: 3회 모두 crash 없음.
  - 변이 없는 코드: 한 번도 crash 없음.
- U2는 security/와 ui/를 바꾸지 않았습니다. 시험 실패가 쌓아 둔 객체를 GC할 때의 수명 문제로 보이며, publish를 막을 사안은 아닙니다. 후속 확인을 권합니다.

## B. G17-C-076 (3.11만, tracks=2, stage=13, kill)

### B-1 CI 증거
- phase work, 60.4초, poll None.
- actor.log에는 "Timeout (0:00:55)"만 있고, 스레드 하나가 actor.py 149행(stop() 뒤의 무한 루프)에 있습니다.
- 즉 `service.stop(timeout=30)`은 이미 반환했고, 서비스 스레드는 모두 끝났습니다. 예외 traceback도, storage_failed도 없습니다. stage-13 checkpoint(`finish_capture_health` hook)만 끝내 발동하지 않았습니다.
- R22 분석이 상정한 "느린 actor" 신호와는 다릅니다.

### B-2 기제
- `_drain`은 `_writer_error is None and not _health_deferred`일 때만 `finish_capture_health`를 부릅니다.
- U2는 건강 쓰기를 try-only로 만듭니다. `_sql_bound_scope("health")`는 바쁜 RAM guard를 즉시 거부하고, `_HealthDeferred`는 recorder의 debt 경로가 소비합니다. main에는 try-only 경로가 없습니다.
- probe(`probe_b_defer.py`, 게이트 트리 자신의 `_checkpoint_attempt`, stop 전에 `_defer_health()` 1회):
  - 결과가 CI 서명과 같습니다: GUARD work, poll None, MainThread 하나가 루프 줄에 있음, ready.json 없음.
  - stop()은 `FINALIZED`, chunk_count 4, 스레드 [MainThread]로 반환했습니다.
  - control은 0.65초에 READY였습니다.

### B-3 재현과 이력
- 게이트 사본 5회 모두 통과했습니다: 0.81, 0.74, 0.77초, coverage를 켠 1.14, 1.13초.
- CI 이력:
  - 같은 job에서 같은 key를 새로 시도한 077/078은 통과했습니다.
  - R26 3.13, R25 3.11과 3.13도 통과했습니다.
  - 다른 ci-evidence 로그에는 이 파일의 실패가 없습니다.
  - R21 3.11에서 같은 행이 빈 로그로 실패한 적이 있습니다(FIX-R23 진단 추가 전).

### B-4 판정
- U2 경로 위에 있습니다. 시험 파일, recording.py, library.py가 모두 U2 경로 집합에 들어 있습니다.
- 그래도 제품 회귀는 아닙니다. 유예는 설계된 보수적 경로이고, 유예 뒤 stop은 정상 FINALIZED합니다.
- 실제 결함은 하네스의 stage-13 trigger가 한 곳뿐이라는 liveness 틈입니다. 2배 느린 3.11과 coverage 조건에서 간헐적으로 드러납니다.
- 분류: CI-TIMING · S4. 수정 없이 관측으로 기록합니다.
- 후속 선택지: stop()이 checkpoint 없이 반환되면 actor가 진단을 쓰고 비0으로 종료하게 하는 것입니다. 이번 R27 범위 밖입니다.

## 미검증과 한계
- 로컬에는 3.13.1만 있어 3.11.9는 직접 확인하지 못했습니다. sqlite3 문구는 3.11에서도 같은 것으로 압니다.
- CI에서 어느 건강 쓰기가 유예됐는지는 계측이 없어 추론입니다. 서명 일치와 코드 판독에 근거합니다.
- M2 crash의 원인은 규명하지 않았습니다.
- 전체 suite, 실장비, 네트워크 시험은 하지 않았습니다.

## 파일 (`build/g04-f3-hold-u2-ci-r26/analysis-root/`)
- 수정 제안과 증거: `fix-r27-s3a-v-real.diff`(sha256 ec3bd2a3…), `evidence.json`, `sha256.txt`
- 스크립트: `run_tree.py`, `patch_a.py`, `mutate_a.py`, `with_mutant.py`, `probe_real_injection.py`, `probe_b_defer.py`
- 결과 JSON: `mutants-*.json`, `probe-*.json(l)`
- 실행 로그: `run-A0..A3`, `run-C1`, `run-B1..B5`, `run-M2-*`, `run-probe-*`


## Product review R20 - verbatim

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 그대로 저장했다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r44.json`이다.

# G04-F3-HOLD-U2 FIX-R27 비작성자 재확인(root r1)

- **검토자:** root가 띄운 비작성자 재확인 하위 에이전트. 작성자는 rcy-claude-pa, diff 제안은 root 분석이다.
- **대상:**

  | 문서 | sha256(앞 16) |
  |---|---|
  | 보고 `fix-r27/report.md` | `717aad2fa4c3dae2` |
  | spec `spec-exact29-r27.json` | `e2900b0fd85f87f5` |
  | 판정 `decision-r43.json` | `3066661cfc8d8510` |
  | 분석 `analysis-root/report.md` | `7e53561b20758637` |
  | diff `fix-r27-s3a-v-real.diff` | `ec3bd2a3f58643ba` |
  | 후보 `candidate/tests/ui/test_ui_s3a_ui.py` | `520d777a7a00ed32`(LF, CR 0) |

- **gate:** `810bec5`(parent main `b4a340d`, tree `af92614`)

## 1. 약화 없음 — 통과

- main `b4a340d`의 파일과 후보를 diff로 비교했다.
  - 없어진 줄은 `store._db.close()  # the real store raises sqlite3.ProgrammingError` 하나뿐이다.
  - 그 줄은 같은 글자 그대로 `ClosedUnder.__init__`으로 옮겨졌다.
  - 나머지는 모두 더한 줄이다. 더한 것은 세 가지다.
    - `ClosedUnder` 주입 helper
    - `closed` 변수
    - `if real:` 도달 oracle 2개
- AST로 assert 문을 세었다.
  - main은 123개, 후보는 125개다.
  - 빠진 것은 0이고, 더한 것은 2개다.
  - 비교는 `ast.dump`의 다중집합으로 했다. 그래서 기존 assert는 글자 하나 바뀌지 않았다.
- 앞 bytes도 확인했다.
  - main `b4a340d`과 R26 gate `26dfadc`의 blob이 같다(`409bc22`).
  - 그 LF sha256 `e2ab8726…`는 `apply-r27.json`의 pre-image와 같다.

## 2. 도달 oracle — 독립이고 주입 성공을 입증한다

- **왜 실패했나:** U2에서 `ContentStore._db`의 성격이 바뀌었다.
  - 이제 `_db`는 property다. 읽는 동안에는 thread-local로 빌린 R-lane 연결을 가리킨다.
  - 읽지 않을 때는 대체 연결 `self._connection`을 가리킨다(`810bec5` `store.py` 1145–1165행).
  - 그래서 읽기 밖에서 `store._db.close()`를 부르면 대체 연결만 닫힌다. 읽기는 성공한다.
  - BASE 실행(`r27-basefail`, 1 failed V-REAL)이 이 사실과 맞는다.
- **어떻게 고쳤나:** `closing_load`가 첫 `_load`에서 받은 연결을 닫는다. 그 연결이 바로 그 읽기에서 빌린 연결이다.
- **`raised == [(sqlite3.ProgrammingError, "Cannot operate on a closed database.")]`:**
  - 이 문구는 sqlite3 C 모듈이 직접 만드는 literal이다. 제품 코드나 fixture가 만드는 값이 아니다.
  - 이 PC의 3.13.1에서 따로 재현해 문구가 같음을 확인했다.
  - `observed`는 실제 `transcript`를 감싸서 관찰만 한다. 바꾸지 않는다.
  - 주입이 다시 효과를 잃으면 `raised`가 `[]`가 된다. 그러면 이 oracle이 실패한다.
  - 따라서 이 oracle은 주입이 실제로 읽기를 실패시켰다는 독립 증거다.
- **`closed_store_db == [True]`:**
  - 기록하는 조건은 `if not self.closed_store_db`다. 그래서 목록의 길이는 늘 1 이하다.
  - 이 oracle은 두 가지를 입증한다. 읽기 중에 `_load`가 적어도 한 번 불렸다. 그리고 닫은 연결이 store가 그때 읽는 연결이었다.
  - 한계는 R1-S3-1에 적었다.

## 3. 다른 행 — 영향 없음

- `real=True`는 `S3A-G1-V-REAL` 한 행에만 쓰인다. 위치는 `test_s3a_store_failures_on_panel_slots`의 `kind == "REAL"` 분기다.
- `ClosedUnder`를 만드는 곳은 `site == "V" and real` 분기뿐이다.
- 다른 행에서는 `closed = None` 대입이 한 번 더 일어날 뿐이다. 새 `if real:` 블록은 건너뛴다.
- census 시험(`(6, 6, 24)`, 36행)은 바뀌지 않았다.

## 4. 변이 M1–M5 — 통과(pA 기록 확인)

- 판정은 `runs/r27-mut-M*/pytest.log`와 `summary.json`으로 확인했다. 모두 error 0이다.

  | 변이 | 결과 | V-REAL |
  |---|---|---|
  | M1 | 24 failed / 13 passed | 포함 |
  | M2 | 13 failed / 24 passed | 포함 |
  | **M3** | **1 failed / 36 passed** | **V-REAL 하나만** |
  | M4 | 4 failed / 33 passed | V 4행에 포함 |
  | M5 | 4 failed / 33 passed | V 4행에 포함 |

- **M3:** 실패 지점은 `assert world.slot_errors[errors:] == []`다.
  - 뜻은 이렇다. `ProgrammingError`가 `OperationalError`만 받는 guard를 지나쳐 slot 오류로 새어 나왔다.
  - 즉 의도한 행이 의도한 oracle로 잡았다.
  - V-OS·V-SQL·V-CLS는 산다. 분석이 예측한 대로다.
- **기준 tree:** 변이 실행의 기준은 R26 gate `26dfadc` + 후보였다.
  - `26dfadc..810bec5` 사이의 차이는 둘뿐이다. main `a108589..b4a340d`의 변경 9경로와 이 시험 파일이다.
  - 그 안에 `src/recoryn/ui/content.py`와 `src/recoryn/content/store.py`는 없다.
  - 그래서 변이 결과는 `810bec5`에도 그대로 옮겨진다.

## 5. gate `810bec5` — 통과

- `git diff --name-status --no-renames b4a340d 810bec5`는 29경로다(A/M만).
  - spec 29경로와 차집합이 양쪽 모두 0이다.
- 29개 blob의 LF sha256을 spec의 `lf_sha256`과 맞췄다. 어긋난 것은 0이고, CR을 가진 blob도 0이다.
- 시험 파일 blob은 `520d777a…`다.
- commit 메시지에는 trailer가 없다.

## 6. 가벼운 재현

- **메모리:** RAM 10.54 GB, 커밋 여유 6.18 GB였다. 기준(6 GB / 2 GB)을 넘었다.
- **tree:** `git -c core.autocrlf=false archive 810bec5 | tar -x`로 scratch에 풀었다.
- **실행:** `python -I` bootstrap으로 그 tree의 `src`와 root를 sys.path 앞에 넣었다.
  - `recoryn.__file__`가 scratch tree 안에 있음을 단언했다.
  - 시험 파일의 sha256은 `520d777a…`였고, CR은 False였다.
- **결과:** `tests/ui/test_ui_s3a_ui.py`만, 한 프로세스, `-W error::ResourceWarning`로 돌렸다. **37 passed in 6.98s.**
- **정리:** 내가 만든 scratch 경로(`tree810/`, `tools/`, `tmp/`와 보조 스크립트 3개)를 지웠다.

## 7. 열린 항목(차단 아님)

- **R1-S3-1:** `closed_store_db == [True]`만으로는 U2의 빌린 연결 경로를 구별하지 못한다.
  - `_load(self._db, …)` 경로라면 대체 연결 경로에서도 True가 된다.
  - 도달은 `raised` oracle이 맡는다. 그리고 BASE 실패는 대체 연결만 닫으면 읽기가 성공한다는 것을 보여 준다. 둘을 합치면 도달이 입증된다.
  - 기록만 하고 고치지 않는다.
- **R1-S3-2:** 3.11에서의 sqlite3 문구는 로컬에서 확인하지 않았다(3.11 없음). pA와 분석도 같은 한계를 적었다.
  - CPython `pysqlite_check_connection`의 literal은 3.11과 3.13이 같다고 알고 있다.
  - 확정은 gate `810bec5`의 CI 3.11 leg 결과로 한다.

## 8. 운영

- repo 편집, Git 쓰기, herdr, 네트워크, 자동 메모리, Workflow는 0이다.
- review-root-r1/ 쓰기는 하위 에이전트 정책으로 거부되어 이 전문으로 반환한다.
