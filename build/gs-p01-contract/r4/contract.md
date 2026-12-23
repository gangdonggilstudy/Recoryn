# GS-P01 GUI 상태·경고·안전 선택 — 계약 r4

상태: **초안 r4(DRAFT)**, 제품·시험 코드 변경 0.
- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- 배정: r18 (1) GS-P01-CONTRACT-R4. r3(`r3/report.md` `a587f4f9…`)에 pB 비작성자 재확인 `r3-review-pb/report.md`(`6742f4d5…`, ACCEPTABLE S3 3)의 R3PB-01·02·03을 반영했다. r3 이전 경과(r2 → r3: pA 검토와 root 판정 R2)는 아래 표에 그대로 둔다.
- r1·r2·r3 파일은 고치지 않았다.
- 경우의 수는 [cases.md](cases.md), 검토·판정 발견별 대응은 [response.md](response.md)에 있다.

입력:

- root 판정 R2 `build/gs-p01-contract/decisions-r2.json` raw `cc12dc1f3413cf7eed19c9ce7ced09388c4a95f4ff4f8437b03fd3c1e4841658`(GS-P01-DECISIONS-R2, 2026-12-22T18:50:02Z: GD-23 A, MG10·MG11 필수, RV-01 대응 수락, RV-02 영수증 전제 확대, GD-11a I2 예외 명시)
- pA 비작성자 검토 `build/gs-p01-contract/r2-review-pa/report.md` raw `5e045f20056128791e3c61188ff7bb13fecc749ae7cebc593dab227a366895d8`(ACCEPTABLE, OPEN S3 2: RV-01·RV-02)
- root 판정 R1 `build/gs-p01-contract/decisions-r1.json` raw `512c4d517271464c5779d41affe0a8f98720160a129d6afc9e25f7a9a9c13495`(GD 18건 권고 채택, GD-10·11·21·22 변경, F1~F8 구현 전 수정)
- 독립 평가 `build/gs-p01-contract/root-eval/eval.md` raw `71b7e3acd6d3edace4c2746e84c148a94e82976278699348fbb13ac2def82c30`(AGREE 18 / DISAGREE 4 / 사실 오류 8, 범위 위험 R1~R9)
- OBS-1 판정 `build/gs-p01-obs1/severity-decision.json` `da070656…`(S1, 별도 단위 GS-P01-OBS1-FIX)와 p8 재현 `build/gs-p01-obs1/report.md`(판정 입력 `0e8b8803…`, 현재 `34b3802c…`, REPRODUCED). OBS1-FIX 작성자 보고 `build/gs-p01-obs1-fix/report.md` `48f9a320…`(REVIEW_READY)와 `case-space.md` `72ce1eb3…`
- r1 근거(재감사 `414ae1d9…`, 계획 P01·§5, 배정표 543행 GS APPROVED ②)와 r1 조사 3개
- OBS1-FIX r2(REVIEW_READY): `gs-p01-obs1-fix/r2/report.md` `c1cb973e…`, `case-space.md` `438d02d5…`, `response.md` `c0aed7bc…`, `runs/mutation-summary.json`. 단위 b b.0 대응표(R3PB-02)의 근거다
- pB 비작성자 재확인 `r3-review-pb/report.md` `6742f4d5…`(ACCEPTABLE S3 3)
- 같은 세션 하위 에이전트의 정적 조사: r2의 `r2/research/unit-b.md`·`unit-c.md`, r3의 `r3/research/rv02-receipt.md`(RV-02). 계약에 넣은 사실은 내가 원문 행으로 다시 확인했다(report.md "직접 확인한 것").

기준: 이 계약의 main.py·privacy.py 행 번호는 `fb6c500` 기준이다(`cf1e561..fb6c500`의 src 차이 0). 그 뒤 PRIV-QTIMER-S3가 main에 공개됐다(`fb6c500..4d7b297`, 2026-12-22T18:55:17Z, 후보 CI 51125763911 success3, fleet). 지금 main은 `4d7b297`이다. privacy.py는 QTIMER가 바꾸지 않았다. main.py 행 이동은 `git diff -U0 fb6c500 4d7b297`의 hunk(−469,2 +469,3 / −474,0 +476,2 / −1482 +1485,4 / −1487 +1493,2)로 직접 확인했다.

| fb6c500 행 | 4d7b297 행 |
| --- | --- |
| 1~468 | 같음 |
| 469~470 | 바뀜(469~471) |
| 471~474 | +1 |
| 475~1481 | +3 |
| 1482 | 바뀜(1485~1488) |
| 1483~1486 | +6 |
| 1487 | 바뀜(1493~1494) |
| 1488~ | +7 |

각 main.py 단위는 구현 때 앞 단위가 공개된 tree에서 행을 다시 고정한다(r2와 같음).

## 1. 판정 반영표

| GD | 판정 | r3 반영 |
| --- | --- | --- |
| GD-01~07 | 권고 채택 | 단위 a. GD-03 조건: key 저장 오류도 지운다(E3 행). GD-06 조건: L≥3 미검증 명시 + 고정 seed 상태열 8행 |
| GD-08 | 권고 채택(조건) | 단위 c C-O7 결과 영역 수명. 방식은 새 결정 GD-08a(권고 LT-B) |
| GD-09 | 권고 채택(조건) | 단위 c C-O4: 두 닫힌 code만 정확 일치, 나머지는 Task 규칙 유지(F5). 변형은 GD-09a(권고 α-M). `tasks.py`는 계획 R2-O1 행의 범위에 들어 있지만(F3) 바꾸지 않는다 |
| GD-10 | **변경: 제품 변경** | 단위 c C-O6: 장치 alert 중에도 삭제 결과를 결과 영역에 쓴다. 재시도 결과 포함은 GD-10a |
| GD-11 | **변경: S1** | 단위 c C-O5: 작업 결과 경로 6곳(내보내기 포함)을 결과 영역으로. 전원 알림·즉시 안내는 범위 밖(C-O8). 녹음 시작 결과는 GD-11a (b)(R2 판정, I2 명시 예외) |
| GD-12 | 권고 채택 | 단위 c C-O9 |
| GD-13 | 권고 채택 | 단위 b: GS-P01은 main.py 호출 지점 격리·패널 초기화만. read model은 main.py 안에 두고 추출은 P10(eval 근거). 근거 문구 정정(F2) |
| GD-14 | 권고 채택 | 정지 허용 방향(C-A)은 OBS1-FIX 수정 원칙(stop/pause fail-open)과 같다. 다만 r1 C-A는 재개를 비활성으로 두었고 pause_button은 일시정지·재개 토글이라 PAUSED에서 두 원칙이 갈릴 수 있다. `_update_controls` 계약은 OBS1-FIX가 정한다 |
| GD-15 | 권고 채택(조건) | 단위 b C-L: 캐시 key (session_id, epochs), L11 의미, L13. busy 중 재개 epoch 변경은 GD-15a |
| GD-16 | 권고 채택 | 단위 b C-R6·C-R9 |
| GD-17 | 권고 채택(조건) | 단위 b C-R1~C-R1d: `_inventory_pool`(직렬·shutdown 대기)·합치기, 대기 표시, 닫기·파괴 guard, 명시 상세 우선. 근거를 계획 R2-O2 행으로 고침 |
| GD-18 | 권고 채택 | 단위 b C-R8 |
| GD-19 | 권고 채택 → **OBS-1 S1 분리로 대체** | Q6 재현은 p8이 수행해 REPRODUCED. root가 S1로 판정하고 GS-P01-OBS1-FIX로 분리. 단위 b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)과 Q6 2행 제외. 귀속은 R2 판정 RV-01 대응표(단위 b b.0)를 따름 |
| GD-20 | 권고 채택 | 단위 b C16P·C16W, (b)는 `test_recovery_ui.py:432` 대응 |
| GD-21 | **변경: 3단위** | a privacy(독립), b 안전 읽기, c 경고 slot. 순서 PRIV-QTIMER-S3 → OBS1-FIX → b → c. 경우의 수 문서도 단위별 |
| GD-22 | **변경: 필수 29** | R2 판정으로 "GS-P01 26 + MG10 + MG11 = 28"(a 6, b 11, c 11)과 "OBS1-FIX 대응 3"(M1→X7, M2→X4/X5, M9→X1/X2)으로 추적한다. 남은 권고 후보 10개(b M17~M24, c MO-12·MLT-1)는 판정 대기 |
| GD-23(R2) | **A** | 단위 a C-G3b: T·D에서 명령 nonce 교체. G2B E2·E3 × ECR × T·D 6행의 oracle을 닫음 |
| GD-22a(R2) | MG10·MG11 필수 | 단위 c 변이 필수 11. 나머지 후보는 판정 대기 |
| GD-11a(R2) | (b) + I2 예외 명시 | §2 I2 예외, 단위 c C-O5·S1 STARTED 기대 |
| RV-01(R2) | 대응 수락 | 단위 b b.0 대응표(M1·M2·M9, Q5·Q6 → OBS1-FIX). r4에서 OBS1-FIX r2 기준으로 다시 썼다(R3PB-02). r3가 적은 "덮지 않는 부분" 3가지 중 Q5-P와 R1 예외 종류 축은 r2가 덮고, R1c 다른 호출처 5곳만 남는다 |
| R3PB-01(r4) | pB 재확인 S3 | 단위 c S1에 STARTED × A2 1행을 더했다(c 70, 전체 466). STARTED는 단일 helper 제외 근거에서 뺐다 |
| R3PB-02(r4) | pB 재확인 S3 | 단위 b b.0 RV-01 대응표를 OBS1-FIX r2(REVIEW_READY) 기준으로 다시 썼다. 재고정 범위를 대응표 내용·덮지 않는 부분·변이 이름 판으로 넓혔다 |
| R3PB-03(r4) | pB 재확인 S3 | 각 단위 절에 case ID 형식과 필수 변이의 한 줄 정의·검출 행을 넣었다. cases §0의 "옮길 정의" 목록을 보강했다 |
| RV-02(R2) | 영수증 전제 확대 | §2.1 영수증 전제와 단위 b·c 모듈 fixture 범위 |

## 2. 공통 불변식

r1과 같다(I1 화면 문구는 권한을 만들지 않음, I2 alert 우선과 결과 별도 표시, I3 조회 실패를 허용으로 처리하지 않음, I4 정지 요청을 막지 않음, I5 저장소 불변, I6 닫힌 code, I7 늦은 결과 미적용, I8 GUI thread 새 열거 금지). 근거 정정은 다음 두 가지다.

- I5의 근거는 `main.py:776-777` 주석과 계획 R2-O2 행의 "손상 이력을 허용으로 처리하면 안 된다"다.
- I4는 OBS1-FIX의 fail-open 정지 원칙이 구현한다.
- **I2의 명시 예외(GD-11a, R2 판정):** 녹음 시작 성공(STARTED)의 결과 문구 `AI 실패는 원본 저장을 중단시키지 않습니다.`는 결과 영역과 warning 모두에 직접 쓴다. alert 표시 중에도 warning을 덮는다. 근거는 `_alert_text`가 초기화 `main.py:162`와 `_alert` `:1457`(4d7b297 `:1460`)에서만 대입되고 지워지지 않는다는 사실이다. `_announce`로 보내면 이전 녹음의 장치 alert가 시작 결과를 무기한 가린다. 시작 성공은 그 alert 원천이 끝나는 시점이다(`_health`는 `start()`에서 비워짐, `desktop.py:124-126`). 다른 모든 결과 경로는 I2를 따른다.

### 2.1 삭제 이력 영수증 전제와 fixture 범위(RV-02, R2 판정)

근거 조사는 `r3/research/rv02-receipt.md`(하위 에이전트)이고, 아래 사실은 fb6c500 원문으로 다시 확인했다.

- **영수증을 요구하는 것.** 목록 조회(`list_sessions`→`sessions_page`→`_require_history`, `library.py:1418`·`:1370`), 대기 목록(`pending_deletions` `:3398`), 삭제(`:3831`, NOT_FOUND 판정보다 먼저), 복구·확정 같은 관리 작업(`_require_management_or_capture` `:1250`, 호출 `:1455` 등), 건강 상세(`_health_input`이 `HISTORY_UNAVAILABLE`이면 `StateConflict`)다. `get_session`·`chunks`·`capture_health`는 직접 요구하지 않는다(`:1284-1291`).
- **영수증을 만드는 것.** `Library` 생성이 fresh 감사를 끝낸다(`library.py:384-386`). 창은 영수증을 만들지 않는다. 생성자는 `deletion_history_status()`로 `_history_needs_refresh`를 정하고 `HistoryAuditCoordinator(initially_verified=…)`를 만든다(`main.py:170-172`). 그래서 공유 Library에 새 창만 열면 30 s 뒤 생성자의 목록 조회가 실패한다.
- **영수증을 무효화하는 것.** 전원 suspend·resume 사건은 coordinator를 suspended로 두고 `invalidate_deletion_history()`를 부른다(`main.py:422-427`). 실제 `.tmp-` 손상도 무효화한다.

계약 문장은 다음과 같다.

1. **전제 범위.** GS-P01b·GS-P01c에서 창을 쓰는 모든 행(b 112행, c 70행)은 삭제 이력 영수증이 유효하다는 전제에서 시작한다. 창 생성과 새로고침이 목록 조회를 하고, 삭제·재시도·복구·확정·건강 상세는 그 자체로 영수증을 요구하기 때문이다. 두 단위에 Job 전이 행은 없다. b의 C16P 8행은 순수 함수라 창이 없다. 단위 a는 Library를 부르지 않으므로(동의 패널의 deleted·checking 판정은 ConsentStore가 security DB와 journal 폴더를 직접 봄) 이 전제가 걸리지 않는다.
2. **기본 fixture는 행마다 새 창이다.** 행마다 Library를 새로 열고(또는 module template을 복제한 root에서 새로 열고) `MainWindow`를 만든 뒤 `timer.stop()`을 한다. busy·`_inventory_loading`·`_pending_loading`이 풀리고 `_history_tasks`가 빌 때까지 settle한다. 그다음 행 동작 전에 `library.deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다. 공유 Library에 새 창만 여는 방식은 쓰지 않는다.
3. **공유 창은 b의 일부에서만 허용한다.** 실행 시간 때문에 b에서 창을 공유한다면 녹음 객체가 없는(D=N) T1 주입 행(R2-N·R3·R4·R5·R6-N·R8, 28행)으로 한정한다. 이때 행 시작마다 공개된 `audit()` 구동을 쓴다. 형태는 창의 `_request_history()` → `_history_tasks`가 빌 때까지 대기 → READY 단언이며, fb6c500 `tests/ui/test_device_policy_ui.py:264-275`(`audit()` 정의는 266행부터)와 같다. 녹음·손상·닫기·파괴·절전·삭제·복구·확정 행과 GS-P01c 전체는 창을 공유하지 않는다.
4. **예외 행.** 의도적으로 손상 이력을 만들거나 제품이 영수증을 무효화하는 행은 예외다. b의 Q1·Q2·Q3·Q7(10행)과 c의 LT-07·LT-08(2행)이 여기에 든다.
   - 이 행들도 손상·절전 사건 **전에는** READY를 단언한다. 그 뒤에는 HISTORY_UNAVAILABLE 계열 관측을 기대로 둔다.
   - Q3은 손상을 없애고 ‘새로고침’ 감사가 끝난 뒤 다시 READY를 단언한다.
   - LT-07·LT-08은 suspended 동안 `audit()`으로 READY를 되찾을 수 없으므로 행마다 새 창이 필수다.
5. **주입은 예외가 아니다.** T1의 X1과 O1의 F3처럼 한 호출 지점에 넣은 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`는 예외 행이 아니다. 주입 지점 밖에서 실제 만료가 같은 code를 내면 행이 공허하게 통과하므로, 이 행들도 READY 전제를 지킨다. 주입 지점이 1회 이상 호출됐는지는 보조로 확인한다.
6. **보류 중 감사 금지.** 선택 읽기를 barrier로 보류한 동안에는 `audit()`을 부르지 않는다. 감사 task가 같은 직렬 `_inventory_pool` 뒤에 줄 서므로 대기가 끝나지 않는다. 실행 순서를 단언하는 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사와 settle을 끝내고, 시작 때 `window._history_needs_refresh is False`를 단언한다. 그리고 순서 기록 대상을 선택 읽기 task로 한정한다(단위 b b.3).

분류 집계(조사 §3.3을 r3 ID와 대조):

| 단위 | 창 사용 | 영수증 필요(예외 제외) | 그중 행 동작이 직접 요구 | 예외 | 창 없음 |
| --- | ---: | ---: | ---: | ---: | ---: |
| b | 112 | 102 | 16(R8 3, R10 6, Q4S 2, Q8 3, L12 1, Q1S 1) | 10(Q1·Q2·Q3·Q7) | 8(C16P) |
| c | 70 | 68 | 37(O1-K1 14, LT-06 1, G05 12, S1 10) | 2(LT-07·LT-08) | 0 |

b의 Q1S는 r3에서 손상 방식을 바꿔 "직접 요구"로 셌다(단위 b b.3). 조사 원문은 이 행을 "설계 확인"으로 두었다. r3 집계(c 69/67)는 독립 재계산(`r3/recount.md`, pB `recount-pb.md`)이 다시 셌고 모두 일치했다. r4의 +1행(STARTED × A2, 전제 행)은 작성자가 더했고, 이번 r4 사실 대조(`r4/factcheck.md`)가 c 70/68/37을 확인했다.

창 사용 합계(b 112·c 70)는 구현 선택과 무관하다. 그 안의 나눔(영수증 필요·직접 요구·예외)은 아직 정하지 않은 구현 선택에 따라 달라진다(재계산 A4).

- c의 "직접 요구"는 35~38 범위다. EXPORTED는 health schema 2일 때만 직접 요구이고, LT-03은 성공 경로가 아직 정해지지 않았다.
- b의 예외는 Q4·Q4S의 실패 행을 실제 이력 손상으로 만들면 최대 12다. 그때 b의 영수증 필요 행은 112 − 12 = 100이고, 직접 요구는 15다(Q4S 실패 행 1이 예외로 옮겨짐, pB 재계산).
- c의 STARTED × A2(r4 추가)는 창 생성과 시작 재조회 때문에만 영수증이 필요한 전제 행이다. 그래서 "영수증 필요"는 1 늘고 "직접 요구"는 그대로다.

구현 계약에서 이 선택을 정할 때 표를 다시 맞춘다.

## 3. 단위·파일·순서

| 단위 | 실패 계약 | 제품 | 시험·문서(새 파일) | 선행·직렬 |
| --- | --- | --- | --- | --- |
| GS-P01a 동의 패널 status | G02B-01 ①~④ | `src/recoryn/ui/privacy.py` | `tests/ui/test_gsp01a_consent_status_ui.py`, `docs/testing/gs-p01a-consent-status-cases.md` | main.py 직렬과 독립. privacy.py의 GS-P04b와 순서는 배정 때 정함(eval R6) |
| GS-P01-OBS1-FIX(별도 우선 단위, 작성 p8) | OBS-1 busy 고착(S1) | `src/recoryn/ui/main.py`(`operation()`·`_update_controls()`) | 그 단위 계약이 정함 | PRIV-QTIMER-S3 공개 뒤 |
| GS-P01b 안전 읽기 | R2-O2, G01BR-12, G01BR-16(c) | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01b_safe_reads_ui.py`, `docs/testing/gs-p01b-safe-reads-cases.md`. 기존 `tests/ui/test_track_health_ui.py` 최소 조정은 GD-27 | OBS1-FIX 공개 뒤. content 패널 API는 G-P12c와 순서 고정 또는 API 동결(eval R2) |
| GS-P01c 경고 slot | R2-O1, G05R-07, GD-10·GD-11 | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01c_warning_slot_ui.py`, `docs/testing/gs-p01c-warning-slot-cases.md` | GS-P01b 공개 뒤(삭제 실패 재조회가 OBS1-FIX의 `_update_controls` 안전화와 b의 C-R9에 기댐) |

- **공통 조건**
  - 각 main.py 단위는 앞 단위 공개 tree에서 행을 다시 고정한다.
  - 그 다음은 G-P16b → P10 순서다.
- **공개 시점**
  - 공개는 U2 뒤다. U2 공개 tree에서 X1·X2 예외 형, `.tmp-` fixture, `delete_session`·`pending_deletions` 사실을 다시 확인한다(eval R4).
  - 배정표 manifest 행도 U2 뒤에 쓴다.
- **바꾸지 않는 파일:** `ui/tasks.py`(GD-09), `ui/content.py`·`ui/ai_bridge.py`(GD-13·GD-18), `app/desktop.py`(GD-12), U2 동결 파일 전부.
- **선행 상태(F6)**
  - PRIV-QTIMER-S3는 r1 작성 때 "미배정"이었고, r2 작성 때는 공개 후보 `4d7b297`이 task 브랜치에 있었다.
  - 지금은 main에 공개됐다(`fb6c500..4d7b297`, 4파일, trailer 0, 후보 CI 51125763911 success3, fleet 2026-12-22T18:55:17Z PUSH 행). 로컬 `main`·`origin/main` = `4d7b297`.
  - 다음 선행인 GS-P01-OBS1-FIX는 다음 단계를 거쳤다.
    - 작성자 보고 `48f9a320…`가 REVIEW_READY였다.
    - 비작성자 검토 R1(pA `8b2d7229…`)은 CHANGES_REQUESTED S2 2 / S3 3이다. HEAVY `test_basis_a11y_ui`(1254)는 그 검토에서 PASS였다.
    - r2(RV1-01~05 처리)가 배정 r15로 p8에게 갔고, 지금 REVIEW_READY다(`gs-p01-obs1-fix/r2/report.md` `c1cb973e…`). r2 비작성자 재검토는 아직이다.
  - GS-P01b는 OBS1-FIX 공개 뒤에 시작한다.

## 4. 단위별 현재 사실과 계약

### 단위 a — GS-P01a 동의 패널 status(G02B-01)

제품 파일은 `src/recoryn/ui/privacy.py` 하나다. main.py 직렬과 독립이며, privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다(eval R6). 결정은 GD-01~GD-07(권고 채택)과 GD-23(root 판정 A, `decisions-r2.json` GS-P01-DECISIONS-R2)이다.

#### a.1 현재 사실(행은 fb6c500 기준. privacy.py는 cf1e561·4d7b297에서도 같음)

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`), `_retry_scope_views`(`:1052-1054`), 범위·데이터 종류 콤보(`:911-914`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾼다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)이고, pending 중 view 응답이 오면 HEAD도 이미 이 문구를 status에 쓴다(`:1543-1544`).
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 모든 동작 시작 `_action`(`:1682`)에서 지워진다. **refresh 버튼도 `_action(k, "refresh")`(`:893-895`)라서 오류를 지운다.** `_refresh`(`:1514`)는 호출처가 0이다(eval F1, 직접 확인).
- 오류를 세우는 곳은 명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다), 자원 오류(`:1584`), 동기 오류(`:1734`)다. 키 저장 오류 `VAULT_WRITE_FAILED`도 `:1555`로 들어온다(`tests/ui/test_privacy_ui.py:233-237`).
- 명령 응답은 선택 세대와 명령 nonce가 맞을 때만 적용된다(`:1546-1550`). 제안(proposal) 응답은 확인 대화상자 뒤 commit 직전에 nonce를 한 번 더 본다(`:1565-1570`). 범위·데이터 종류 콤보 변경은 세대도 nonce도 바꾸지 않는다. nonce를 바꾸는 곳은 동작 시작 `_action`(`:1681`)과 설정 변경 `_changed`(`:1175`)다.
- **④(r1 새 관찰).** 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 그래서 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다. 재감사 probe 기록 `g02b01_library_{stt,summary}.immediate`에서 확인했다.

#### a.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 지우는 대상은 선택 의존 code(CONSENT_REQUIRED)와 선택 무관 code(SETTLEMENT_CONFIRMATION_REQUIRED, key 저장 VAULT_WRITE_FAILED)를 가리지 않는다(eval GD-03 조건). 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py:237`·GS05 회귀) |
| C-G3b | **GD-23 A(root 판정).** 범위·데이터 종류 콤보 변경(T·D)에서 그 kind의 명령 nonce를 새 값으로 바꾼다(`_changed` `:1175`와 같은 형태). 다만 `_changed`·`invalidate_kind`는 부르지 않는다(C-G5). 그래서 T·D 전에 보낸 명령의 응답(오류·제안·commit 결과)은 `:1546-1550`(제안은 `:1565-1570`) 검사에서 버려진다(I7) | T·D 뒤 도착한 이전 문맥 응답의 적용 0: `_status_errors[kind]` 없음, status에 그 code 없음, 그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0. 응답 전 status는 CHECKING(C-G4)이고, view 응답 뒤에는 새 문맥의 FACT다 |
| C-G4 | 범위·데이터 종류 콤보가 바뀌면 그 kind의 캐시 view를 무효화한다(`_views.pop`) | 응답 전 status CHECKING, scope_info에 " / 만료 " 없음. 응답 뒤 새 문맥 사실 |
| C-G5 | 위 변경은 `_changed`·`invalidate_kind`를 호출하지 않는다 | grant가 철회되지 않는다(`_changed`→`invalidate_kind` `:1178`→다음 `read_view`의 `revoke_pending` `:350`) |
| C-G6 | 유지 | CHECKING에 "전송 불가" 없음(G02B-CHECKING), 이전 세대·nonce 응답 무시(I7), fixed_session 실행 준비 불변(I1), pending·응답 전 allow/revoke 비활성 |

refresh는 HEAD와 같이 오류를 지운다(기준선). r1 초안의 "refresh 뒤 오류 유지" 기대는 HEAD와 반대였으므로 고쳤다(F1). 유지로 바꾸려면 `_action`을 바꿔야 하는데, 이 단위는 그렇게 하지 않는다.

경우의 수는 cases.md의 같은 단위 절에 있다.

### 단위 b — GS-P01b 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

제품 파일은 `src/recoryn/ui/main.py`다. read model은 main.py 안에 두고 추출은 P10이 맡는다(GD-13, eval GD-13 근거). 순서는 PRIV-QTIMER-S3 → **GS-P01-OBS1-FIX** → **GS-P01b** → GS-P01c다. 결정은 GD-13~GD-20(권고 채택, GD-19는 OBS-1 분리로 대체), 새 결정 GD-15a·GD-24~GD-27이다.

#### b.0 선행 단위 GS-P01-OBS1-FIX(OBS-1, S1)

- **재현.** OBS-1은 p8 재현 `build/gs-p01-obs1/report.md`에서 REPRODUCED였다. 판정 입력 hash는 `0e8b8803…`이고, 현재 파일은 판정 뒤(03:38 KST) 사본 삭제 문구가 더해져 `34b3802c…`다. BASE·fb6c500·PRIV-QTIMER-S3 후보 사본에서 10/10이고, 주입 2행과 주입 없는 실제 `.tmp-` 잔여 2행을 포함한다.
- **판정.** root `build/gs-p01-obs1/severity-decision.json`(`da070656…`, OBS1-SEVERITY-R1, 2026-12-22T18:00:53Z)이 **S1**로 판정했다. `operation()`→`_update_controls()`의 저장소 읽기 1회 실패로 busy가 영구 True가 된다. 그러면 녹음 중 정지·창 닫기·절전 처리가 모두 막힌다.
- **단위 분리.** 별도 우선 단위 GS-P01-OBS1-FIX(작성 p8, 비작성자 검토 pB 또는 pA, base PRIV-QTIMER-S3 공개 commit `4d7b297`)로 떼었다. 작성자 보고 `build/gs-p01-obs1-fix/report.md`(`48f9a320…`)는 REVIEW_READY이고, 사례 문서는 `case-space.md`(`72ce1eb3…`)다.
- **OBS1-FIX의 수정 원칙(판정 파일):**
  - `operation()`은 Task 시작 전 예외에서도 busy를 남기지 않는다.
  - `_update_controls()`는 읽기 실패 때 정지·일시정지는 열고(fail-open), 시작·장치 변경은 닫으며(fail-closed), recorder 메모리 사실을 우선한다.
  - 녹음·저장 경로는 바꾸지 않는다.
- **GS-P01b에서 뺀 것.** GS-P01b는 r1의 C-R3(`_update_controls` guard)를 갖지 않는다. `operation()`→`_update_controls()` 경로를 지나는 아래 행과 변이도 b에서 뺐다(root 지시 "OBS-1 행과 Q6을 빼고", 판정 파일 `gs_p01_effect`).
  - T1의 R1 15행과 R1 다른 호출처 5행(R1c)
  - T2의 Q5 2행과 Q6 2행. Q5(실패 상태에서 정지 클릭)는 정지가 `operation()`→`_update_controls()`를 지나는 OBS-1 경로 그 자체라 작성자 판단으로 함께 뺐다
  - 변이 M1(guard 제거), M2(정지까지 비활성. 검출 행 R1·Q5가 모두 빠짐), M9(busy 복구 누락)
- *근거(R3PB-02(r4): 아래 대응표는 OBS1-FIX r2 기준으로 다시 썼다. 초안은 하위 에이전트 조사 `r4/research/obs1-r2-map.md`(7e478447…) §6이고, 핵심 근거(r2 `response.md:39`, `case-space.md` 87~94·106~122·211~220행, r2 후보 `main.py:505-517`)는 내가 원문으로 확인했다.)*
- **OBS1-FIX 대응(RV-01, root 판정 R2 수락. OBS1-FIX r2 기준으로 다시 씀).** 뺀 변이와 행은 OBS1-FIX의 변이·회귀 행으로 추적한다.
  - **근거 문서:**
    - OBS1-FIX r2(작성 p8, REVIEW_READY, 비작성자 재검토 전) `gs-p01-obs1-fix/r2/case-space.md`(`438d02d5…`, 후보 `docs/testing/gs-p01-obs1-cases.md`와 같은 bytes)
      - 사례 표 106~122행, 변이 표 163~176행, 변이 결과 211~220행, GS-P01 대응 87~94행
    - 변이 실행 기록 `r2/runs/mutation-summary.json`(`149a7f6c…`)
    - r2 대응표 `r2/response.md`(`c0aed7bc…`) 39행
  - **이름 구분:** r2는 변이와 예외 종류에 같은 X 이름을 쓴다(69·125행과 163~176행). 그래서 아래에서는 "변이 X7", "예외 X7(`sqlite3.Error`)"처럼 나눠 적는다.

  | GS-P01 r1 항목 | 의미 | OBS1-FIX r2 대응 | 대응 근거(r2 문서 행 / 변이 결과의 시험 단언 줄) | 판정 |
  | --- | --- | --- | --- | --- |
  | M1 | `_update_controls` 읽기 guard 제거 | 변이 X7(ValueError 계열 미처리). 보조: 변이 X9(KeyError)·X10(OSError)·X11(`sqlite3.Error`) | 정의 171행(173~175행). X7은 OB-04(`:372`)·OB-05a·05b(`:412`)·OB-09(`:545`)·RM-02a·b·RM-03a·b(`:620`)에서 KILLED(216행). X9~X11은 RM-02c~e·RM-03c~e(`:620`)에서 KILLED(218행) | 부분. X7 하나는 예외 X1·X2만 검출한다. X7~X11을 합치면 ENDED·STOPPING 읽기의 예외 5종을 덮는다. A·P는 읽기가 0이므로 호출 수 0 단언(RM-01·RM-05, 변이 X3·X12)이 대신한다. 보조 변이를 추적에 넣을지는 root 확인 |
  | M2 | 조회 실패 때 정지까지 비활성 | 변이 X4(정지를 확실히 활성일 때만 켬)·X5(알 수 없음을 비활성으로 취급) | 정의 168·169행. OB-05a·05b(`:412`)·OB-09(`:545`)·RM-02a~e·RM-03a~e(`:622`)에서 KILLED(214행) | 완전. A 출발(OB-05a·b)과 P 출발(OB-09)이 모두 검출한다 |
  | M9 | operation 시작 예외 때 busy 복구 누락 | 변이 X1(Task 생성 실패 복구 제거)·X2(연결·시작 실패 복구 제거) | 정의 165·166행. OB-06(`:475`)에서 KILLED(212행) | 완전(정의 기준). 원래 검출 경로(Q6, 시작부 갱신 예외)에 맞는 변이는 X8(OB-07 `:493`, 172·217행)이다. 보조로 넣을지는 root 확인 |
  | Q5(D=A) | 실패 상태에서 정지 클릭 → dispatch·busy 해제·닫기 가능 | OB-05a STOP-RESIDUE-HEAL-W0, OB-05b STOP-RESIDUE-HEAL-W1(writer 분기를 시험 seam으로 강제) | 112·113·93행. BASE FAIL(204행) | 완전. 닫기는 잔여를 지운 뒤에 완료된다(W1은 두 번째 닫기). 잔여 중 닫기 실패는 OBS1-FIX 범위 밖(53행)이고, 그때도 busy는 남지 않는다(OB-04, 111행) |
  | Q5(D=P) | 같음 | OB-09 PAUSE-RESIDUE-STOP-HEAL. 보조: RM-05·변이 X12 | 117·122·176·93행 | 완전(r2 신규) |
  | Q6(stop) | operation 시작 1회 실패 뒤 정지 정상 | OB-01 STOP-TRANSIENT | 108·94행. BASE FAIL(busy 고착, 204행) | 완전(BASE 판별). 수정본에서는 주입 발화를 단언하지 않는다(133행). 이 행이 잡는 변이는 0이고, 변이 검출은 M1·M2·M9 행이 맡는다 |
  | Q6(close) | operation 시작 1회 실패 뒤 닫기 정상 | OB-02 CLOSE-TRANSIENT | 109·94행. BASE FAIL(DHU 직접 전파, 205행) | 같음 |

  - **Q5·Q6 분할(root 확인).** 판정 문구 "Q5/Q6->OB-01/OB-02/OB-05"는 두 항목을 한데 적었다. r3는 OB-01을 Q5에도 넣었다. 위 표는 r2 분할을 따른다. 근거는 다음과 같다.
    - r2 대응표(39행)
    - OBS1-FIX 비작성자 검토 R1 §1(3)(`review-pa-r1/report.md` 61행)
    - r1 사례 표 BASE 열의 "Q6-STOP"·"Q6-CLOSE"
    - 판정의 "OB-05"는 OB-05a·05b로 읽는다. OB-09는 판정 문구에 없으므로 root 확인 대상이다.
  - **R1·R1c 행의 귀속(참고, GD-22 수 밖).**

    | GS-P01 r1 행 | OBS1-FIX r2 대응 | 판정 |
    | --- | --- | --- |
    | R1 15행(예외 X1·X2·X3·X6·X7 × D ∈ {A, P, E}) | D=A 5행 → RM-01, D=P 5행 → RM-05(읽기 0이라 예외 종류가 접힘), D=E 5행 → RM-02a~e(1:1). 추가로 STOPPING × 5 → RM-03a~e(87~91행) | 완전. 진입은 `_update_controls` 직접 호출이고(118행), 선택 slot 경로와 같은 결과라고 본다(추론) |
    | R1c 다른 호출처 5곳(fb6c500 `:460`·`:469`·`:479`·`:737`·`:1185`. r2 후보 `:497`·`:473`·`:485`·`:766`·`:1214`) | r2 문서에 대응 없음 | 부분. D=A에서는 `_recording_live`가 호출처와 무관하게 읽지 않으므로(r2 후보 511~512행) RM-01과 같다는 추론만 있다. `:766`·`:1214`에서 읽기 실패를 주입하거나 단언하는 행은 없다. 정지 done 경로(`refresh_sessions`→`_render_sessions`→`_update_controls` `:766`)는 OB-01·OB-08이 지나가지만, 그 호출처에서의 읽기 실패는 대상이 아니다 |

  - 판정 GD-22의 필수 29는 "GS-P01 26 + MG10 + MG11 = 28"과 "OBS1-FIX 대응 3(M1·M2·M9)"으로 추적한다. 보조 변이(M1의 X9~X11, M9의 X8)를 추적에 적을지는 root가 정한다. 그래도 대응 수는 3이다.
  - **대응이 덮지 않는 부분(r2 기준, 기록만, 추가 행 없음).**
    - R1c 다른 호출처 5곳: 위 표와 같다. OBS1-FIX 공개판 검토 때 행 추가를 요청할지, 추론 접힘을 수락할지는 root가 정한다.
    - r3가 적은 나머지 둘은 r2에서 해소됐다.
      - Q5-P: OB-09·RM-05·변이 X12가 덮는다.
      - R1 예외 종류 축: RM-02a~e·RM-03a~e와 변이 X9~X11이 덮는다. 검토 R1에서 SURVIVED였던 보조 변이 3개가 KILLED가 됐다(`r2/response.md` 30행).
  - **OBS1-FIX 비작성자 검토 R1(pA, `review-pa-r1/report.md` `8b2d7229…`)과 r2 처리.**
    - R1의 S2 2건과 S3 3건은 r2가 FIXED로 주장한다(`r2/response.md` 8~39행).
      - RV1-01: ENDED도 저장소를 읽게 했다
      - RV1-02: OB-05를 나누고 분기를 강제했다
      - RV1-03: 예외 5종으로 펼쳤다
      - RV1-04: 문서를 고쳤다
      - RV1-05: OB-09를 더했다
    - 종결은 r2 비작성자 재검토와 root가 정한다.
    - 검토 관측 "`pause_resume`의 operation 밖 직접 읽기"는 GS-P01b가 다룬다(C-R5, T1-R9 8행). 그 위치는 r2 후보에서도 `:600`이다.
  - **판 표기.**
    - r2에서 변이 X3은 ENDED를 메모리 집합에서 뺀 뜻으로 좁아졌다(167행, r1 98행).
    - 변이 X6은 r1과 반대 뜻이 됐다(170·161행, r1 101행). r1의 X6은 "ENDED를 DB 읽기로 보냄", r2의 X6은 "ENDED를 무조건 비활성으로 봄"이다.
    - 대응표의 변이 X1·X2·X4·X5는 치환 문자열이 r1과 같다. X7은 r1(2줄)과 r2(except 1줄)의 치환 문자열이 다르지만, 효과(ValueError 계열 미처리)는 같다(r1·r2 `work/mutants.py`).
    - r1 X6을 인용할 때는 판을 밝힌다.
  - **재고정.** 위 행 번호, ID, 대응 내용, 덮지 않는 부분은 OBS1-FIX r2 기준이다. OBS1-FIX 공개판에서 다시 고정하고 root 확인을 받는다.
- **GS-P01b의 전제.** GS-P01b의 행은 OBS1-FIX가 공개된 tree 위에서 `_update_controls`가 예외를 내지 않는다는 것을 전제로 한다. r2는 메모리 ENDED에서도 GUI thread가 저장소를 1회 읽는다(r2 후보 510~516행). 그래서 D=E 행에는 다음 셋을 b.3에 적는다.
  - T1 주입을 worker 선택 읽기 호출 지점으로 한정한다.
  - E의 컨트롤 기대를 적는다. T1 주입 행은 IDLE, Q1-E·Q2-E는 정지·일시정지 활성과 시작·장치 비활성, Q3-E는 IDLE이다.
  - C-R1의 "직접"을 바로 위 호출자 frame으로 정의한다.

#### b.1 현재 사실(행은 fb6c500 기준. QTIMER `4d7b297` main 공개 뒤 행 이동은 머리말 대응표)

- 494342a의 try(`:771-782`)는 `except (KeyError, ValueError, OSError)`로 선택 slot 일부만 감싼다. `:794` `capture_health`는 try 뒤이고, raw `sqlite3.Error`는 잡히지 않는다(`_observe_pending` `:1066`은 잡음).
- 선택이 inventory에서 `inspection_error`(`:758-763`)이거나 `DIRECTORY_ONLY`(`:765-770`)이면 details를 동기로 그리고 패널을 끈 뒤 return한다.
- `_tick`은 `ai_bridge.tick()`(`:1418`)을 장치 alert(`:1419-1421`)·녹음 블록(`:1422-1447`)·미터·삭제 대기보다 먼저 부른다. `:1418` 실패는 그 tick의 나머지를 모두 건너뛰고, `:1436` `chunks` 실패는 captured·미터·삭제 대기를 건너뛴다.
- `_inventory_pool`은 `QThreadPool`이고 `setMaxThreadCount(1)`이다(`:164-165`). shutdown이 `waitForDone()`으로 기다린다(`:1491`).
- 건강 상세는 요청 때 details에 `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다`(`:818`)를 쓰고 세대로 늦은 결과를 버린다.
- `content.load`는 읽기 전에 `self.session_id`를 새 id로 바꾼다(`content.py:311`). `ai_bridge.tick`은 load 전에 `_last_snapshot`을 대입한다(`ai_bridge.py:1388-1390`). 둘 다 범위 밖이다(GD-13·GD-18).
- captured: previous는 봉인 chunk의 frame/rate 합이고 busy이면 `chunks = []`(`:1436`)라 0이 된다. 녹음 객체가 없으면 갱신하지 않아 마지막 값이 남는다. capture 사실의 epoch 표현은 `tuple(sorted(recorder.epochs.items()))`다(`desktop.py:88`).

#### b.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-R1 | 선택 상세 읽기(get_session·chunks·capture_health)를 `_inventory_pool`(직렬, shutdown이 기다림)에 세대 검증 비동기로 올린다. 요청은 "진행 1개 + 최신 1개"로 합친다. 선택 읽기 세대는 `_session_selected` 호출마다(같은 선택 재렌더 포함) 올린다. 제어 pool(`self.pool`)은 쓰지 않는다 | 늦은 결과는 버린다. 선택 slot에서 main.py가 **직접** 부르는 GUI thread `Library.get_session`·`chunks`·`capture_health` 호출 0(eval F4). Library 메서드 spy의 호출 thread와 호출자 frame으로 잰다 |
| C-R1a | 남는 GUI thread 읽기를 명시한다 | G1 `_update_controls`(OBS1-FIX가 안전화), G2 `ai_bridge.selection`→`content.load`(content store 경유 간접 `get_session`, 호출 지점 guard), G3 `_render_sessions` `list_sessions`(C-R9), G4 `pause_resume`, G5 복구·확정 done, G6 `_tick` chunks, G7 `ai_bridge.tick`, G8 생성자 1회. 새 GUI 열거는 0(I8) |
| C-R1b | 응답 전 표시: 선택이 바뀐 경우에만 details를 `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다`로 바꾼다(`:818` 형식). 같은 선택 재렌더는 details를 바꾸지 않는다 | "세션: <이전 id>", "녹음 상태:", "확정 청크:", "건강 정보:" 없음 |
| C-R1c | 결과 적용은 `_closing_requested`이거나 창이 파괴됐으면 하지 않는다 | excepthook 0, 닫기 뒤 적용 0 |
| C-R1d | 명시 상세(건강 상세, 복구·확정 결과)가 그보다 먼저 요청된 선택 결과보다 우선한다. review 일치는 **적용 시점**의 `_review_details`로 판정한다 | 명시 상세 뒤 도착한 이전 선택 결과가 details를 덮지 않는다 |
| C-R2 | 선택 읽기 실패(X1~X7)는 안전 상태로 바꾼다 | details는 정확히 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`(기존 `:779-781`). "녹음 상태:" 없음. AI 패널은 GD-24·GD-25에 따른다(권고 AP-1·P-b: 패널 비활성, `panel.session_id=None`, 전사 표·요약·versions 콤보에 이전 세션 내용 없음). slot 밖 예외 0 |
| C-R4 | `_tick`은 녹음·alert·indicator·미터·삭제 대기 갱신을 `ai_bridge.tick()`보다 먼저 하고, `ai_bridge.tick()`과 `chunks` 실패를 안전 집합으로 격리한다(GD-26 권고) | 실패 tick에서도 장치·저장 alert, indicator, 미터, 삭제 대기가 갱신된다. 안전 집합 밖 예외(R6-XO)도 그 전에 녹음 표시가 갱신돼 있다 |
| C-R5 | `pause_resume`(`:571`)과 복구·확정 done(`:895`·`:967`)의 읽기 실패도 slot 밖으로 나가지 않는다 | 안전 문구, 나머지 처리 수행 |
| C-R6 | 안전 실패 집합: KeyError, ValidationError·StateConflict(ValueError 계열), OSError, `sqlite3.Error`(GD-16). 표시는 닫힌 문구. **r4: 이 집합은 모듈 상수 하나로 두고, 동기 guard 지점이 모두 그 상수를 쓴다**(M5 단일 span의 전제, b.4) | 예외 문자열 노출 0 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | DB·journal·세션 폴더 hash 전후 같음, 부활 0 |
| C-R8 | 범위 밖: `content.load` 내부 선대입, `ai_bridge.tick`의 `_last_snapshot`, `_live_tick`(R6b), `list_sessions` worker 이전(O3) | 호출 지점 격리와 패널 초기화만 맡는다 |
| C-R9 | `_render_sessions`의 동기 except에 `sqlite3.Error`를 더한다(eval F8) | 실패 문구는 기존 리터럴 그대로, 빈 목록, slot 밖 예외 0 |
| C-L | 수락 시간 label: previous 캐시를 `(recording.session_id, tuple(sorted(epochs.items())))`에 묶는다. busy·읽기 실패면 캐시 previous를 쓰고, 새 session이면 0, `recording is None`이면 `수락된 오디오: 없음`. 현재 epoch 수락 frame은 메모리 값이라 계속 갱신한다(GD-15 조건). key의 session_id는 epoch id가 시작·재개마다 새 uuid4라(`recording.py:264`) 중복 정보이며, `desktop.py:88` 형식에 맞추려고 둔다 | L06·L11·L12·L13. busy 중 재개로 epoch가 바뀌는 경우는 GD-15a |
| C-16c | PAUSED 안내 | `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`(우선순위 storage_failed > ack_pending > failure > PAUSED) |

경우의 수는 cases.md의 같은 단위 절에 있다.

### 단위 c — GS-P01c 경고 slot과 결과 영역(R2-O1, G05R-07)

제품 파일은 `src/recoryn/ui/main.py`이고 `ui/tasks.py`는 바꾸지 않는다(GD-09). 순서는 PRIV-QTIMER-S3 → GS-P01-OBS1-FIX → GS-P01b → **GS-P01c**다. 삭제 실패 재조회(`refresh_sessions`→`_render_sessions`(:614)→`list_sessions`·`_update_controls`)가 OBS1-FIX의 `_update_controls` 안전화와 GS-P01b C-R9의 `sqlite3.Error` guard에 기대기 때문이다(eval GD-21). 결정은 GD-08·GD-09·GD-12(권고 채택), GD-10·GD-11(root 변경), 새 결정 GD-08a·GD-09a·GD-10a·GD-11a다.

#### c.1 현재 사실(행은 fb6c500 기준. QTIMER `4d7b297`은 2026-12-22T18:55:17Z main에 공개됐고, 그 tree의 행은 Q로 적는다)

- `operation()`의 실패(`:472-480`)가 `:478`에서 warning을 직접 써서 alert guard(`:1187-1191`)를 우회한다. QTIMER 후보에서는 같은 문장이 `Q:481`이다. failure는 bookkeeping 뒤 `if not a11y.alive(self): return`(`Q:476-477`)을 갖고, success는 `done(result)` **뒤**의 두 줄만 guard로 감싼다(`Q:469-471`, 직접 확인).
- 장치 alert는 `_health`가 `start()`(`desktop.py:124-126`)에서만 비워지므로, 다음 녹음 시작까지 tick마다 다시 쓰인다(`main.py:1419-1421`). `_alert_text`는 초기화 `:162`(None)와 `_alert`의 `:1457`(Q:1460)에서만 대입되고 지워지지 않는다(직접 확인). `_announce`는 `_alert_text is not None and warning.text() == _alert_text`일 때만 warning을 지킨다(`:1189`, Q:1192).
- 작업 결과 경로 6곳은 모두 warning을 직접 쓴다(직접 확인. 경로 세부는 `research/unit-c.md` §1.2).

| 경로 | HEAD→Q | 사건 | 문구 |
| --- | --- | --- | --- |
| DEVICES | `:530`→`:533` | 장치 새로고침 성공 | `장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.` |
| STARTED | `:561`→`:564` | 녹음 시작 성공 | `AI 실패는 원본 저장을 중단시키지 않습니다.` |
| REFUSAL | `:807`→`:810` | 복구·확정 worker 거부, 그리고 동기 거부(`recover_selected` `:864-866`, busy 검사 없음) | `_REFUSALS[code]` |
| RECOVERED | `:899`→`:902` | 복구 검토 성공 | `복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다.` |
| FINALIZED | `:971`→`:974` | 확정 완료(3변형) | 예: `세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다.` |
| EXPORTED | `:997`→`:1000` | 오디오 내보내기 완료 | `오디오 내보내기 완료: ` + 대상 경로(warning이 유일한 표시) |

- 삭제는 `operation()`에 delete 작업과 `_delete_result` done callback을 넘긴다(`:1025`). 실패하면 공통 failure만 지나고 재조회가 0이다. 삭제 중 `recorder.close()`의 ACK 대기는 `RecordingError("CAPTURE_ACK_PENDING")`(`desktop.py:296`)이고, `tests/integration/test_desktop_independent.py:691`이 "ACK_PENDING"을 단언한다.
- `_delete_result`의 대기·행 없음(`:1044-1048`)과 NOT_FOUND(`:1049-1052`)는 `_announce`만 쓴다. 그래서 alert 표시 중이면 이 두 결과는 어디에도 남지 않는다. 재시도 결과(`_retry_done`의 `:1293`·`:1297`)도 같은 이유로 warning에는 남지 않지만, 완료 문구와 대기 문구는 `deletion_status`(`:1195`·`:1221`)에도 쓰인다.
- `Task` 실패 code 규칙(`tasks.py:68-84`)은 세 단계다. ① `code = getattr(error, "code", None)` ② `StateConflict`·`ValidationError`·`RecordingError`이고 args가 1개 str이며 그 값이 `SAFE_CODES` 안이면 `code = args[0]`(①을 덮어씀) ③ 그 뒤 `code`가 str가 아니거나 `SAFE_CODES` 밖이면 `OPERATION_FAILED_MEDIA_PRESERVED`. 따라서 ①의 `.code`도 `SAFE_CODES` 안일 때만 남는다. `SAFE_CODES`에 삭제 이력 code 2개는 없다.

#### c.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-O1 | 전용 결과 영역(새 label, 이름은 구현 계약에서 고정, 후보 `operation_status`·"작업 결과")을 둔다. 모든 `operation()` 실패의 "작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."를 결과 영역에 쓴다 | 다음 tick 뒤에도 남는다. QTIMER guard(`Q:476-477`) 뒤에 쓴다 |
| C-O2 | alert 표시 중이면 warning을 바꾸지 않는다. alert가 없으면 warning에도 쓴다(`_announce` 의미) | `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531`·`:691`, QT-S3-05/06이 그대로 통과 |
| C-O3 | 삭제 실패 뒤 `_adopt_pending`과 `refresh_sessions()`로 재조회한다(`fresh_history=True` 아님, 닫기 요청 중 아님) | 화면의 대기 목록·세션 목록·`deletion_status`·재시도 버튼이 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()` 결과(또는 예외)와 맞는다 |
| C-O4 | 삭제 worker는 예외를 잡아 결과로 돌려준다(GD-09a 권고 α-M). 두 닫힌 code만 정확히 일치할 때 매핑한다: `ValidationError("DELETION_HISTORY_UNAVAILABLE")`→DELETION_HISTORY_UNAVAILABLE, `StateConflict("DELETE_HISTORY_CONFLICT")`→DELETE_HISTORY_CONFLICT(args 1개, 형 정확). 그 밖은 `Task.SAFE_CODES` 규칙(위 ①~③, 같은 객체)을 그대로 쓴다 | `CAPTURE_ACK_PENDING` 등 SAFE code 보존(eval F5). 교차형·args 2개는 일반 code. canary 노출 0 |
| C-O4b | 삭제 실패 표시는 C-O1과 별도 조항이다. 문구 형식은 C-O1과 같고, 결과 영역에는 항상, warning에는 `_announce` 규칙으로 쓴 뒤 C-O3 재조회를 한다 | α-M은 실패를 success 신호로 보내므로 C-O1 경로를 타지 않는다(eval F5). 형식이 같아 `:691` 부분 단언이 유지된다 |
| C-O5 | 작업 결과 경로 6곳(DEVICES·STARTED·REFUSAL(비동기·동기)·RECOVERED·FINALIZED·EXPORTED)을 결과 영역에 쓴다(GD-11 S1). 결과 쓰기와 `_announce`를 묶은 단일 helper를 쓴다 | DEVICES·REFUSAL·RECOVERED·FINALIZED·EXPORTED: 결과 영역 = 문구, warning은 A0이면 문구·A1이면 alert. **STARTED는 GD-11a (b)(root 판정 R2): 결과 영역과 warning에 직접 쓴다. 이것은 I2(alert 우선)의 명시 예외다.** 근거: `_alert_text`가 `:162`·`:1457`에서만 대입되고 지워지지 않으므로, `_announce`로 보내면 이전 녹음의 장치 alert가 시작 결과를 무기한 가린다. 시작 성공은 그 alert의 원천이 끝나는 시점이다(`_health`는 `start()`에서 비워짐, `desktop.py:124-126`) |
| C-O6 | 삭제 결과도 결과 영역에 쓴다(GD-10). 단일 helper가 `_announce` 안에서 결과 영역을 먼저 쓴다 | alert 표시 중에도 NOT_FOUND·대기(행 없음) 결과가 결과 영역에 남는다. 재시도 결과도 같은 helper로 결과 영역에 간다(GD-10a 권고: 포함) |
| C-O7 | 결과 영역 수명(GD-08 조건, GD-08a 권고 LT-B): 결과 영역은 "마지막으로 완료된 operation의 결과(없으면 빈 문자열)"다. success는 `done(result)` 앞에서 두 번째 alive guard 안에서 비우고, done이 쓰면 그 문구가 남는다. failure는 실패 문구로 교체한다. 동기 거부는 교체한다 | 실패 뒤 문구 없는 성공에서 이전 실패가 남지 않는다. 같은 callback 안의 `_drain_power` 연쇄 시작이 방금 쓴 결과를 지우지 않는다(LT-A의 위험) |
| C-O8 | 범위 밖 경로 `:434`·`:436`(전원 알림), `:542`·`:1466`(즉시 안내)는 바꾸지 않고 결과 영역도 건드리지 않는다 | LT-08 |
| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 재주장)은 사실로 적고 바꾸지 않는다(GD-12) | 시험은 완료 직후와 다음 `_tick()` 뒤를 모두 관측한다 |

경우의 수는 cases.md의 같은 단위 절에 있다.

## 5. root 결정 요청(r2·r4에서 새로 생긴 것)

r1의 GD-01~GD-22는 `decisions-r1.json`으로 정해졌다. 아래는 r2 작성 중 새로 드러난 결정이다. **GD-23·GD-11a는 `decisions-r2.json`으로 정해졌고, GD-22a는 MG10·MG11만 필수로 정해졌다.** 나머지(GD-08a·09a·10a·15a·24~27, GD-22a의 남은 10개)와 r4의 GD-22b(MG9)는 판정 대기다. 표의 "권고" 열은 r2 그대로 두고, 정해진 행은 "판정"을 앞에 적었다.

| ID | 단위 | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- | --- |
| GD-23 | a | 범위·데이터 종류 변경(T·D) 뒤 도착하는 이전 문맥의 명령 응답 | A T·D에서 명령 nonce 교체로 적용 안 함 / B 현행(같은 세대·nonce라 적용) | **판정 A(R2).** G2B E2·E3 × ECR × T·D 6행의 oracle이 닫혔다(단위 a C-G3b) |
| GD-08a | c | 결과 영역 수명 방식 | LT-A 시작 때 비움 / **LT-B 완료 기준** / LT-B′ 절전 연쇄 제외 / LT-C 비우지 않음(불가) | LT-B. LT-A는 같은 callback 안의 `_drain_power` 연쇄가 방금 쓴 결과를 지운다. success 비움은 `done` 앞 두 번째 alive guard 안에서 한다(QTIMER guard는 done 뒤 두 줄만 감쌈) |
| GD-09a | c | 삭제 α의 변형 | **α-M** worker가 모두 잡고 같은 `Task.SAFE_CODES` 규칙으로 code를 정한 뒤 재조회 / α-R 두 code 밖은 재전파 | α-M. α-R은 intent 기록 뒤 F1에서 대기 목록이 오래된 채 남는다 |
| GD-10a | c | 재시도 결과(`_retry_done`)도 결과 영역에 | **포함**(단일 helper의 자연 결과, +4행) / 삭제만(호출처별 helper 필요) | 포함. g05 계약 `:454`가 사용자 삭제·재시도 결과를 같은 규칙으로 묶음 |
| GD-11a | c | 녹음 시작 결과(STARTED)의 warning(**판정 (b) + I2 명시 예외, R2**) | (a) `_announce`로 통일 / **(b) 결과 영역과 warning에 직접** / (c) `_announce` + 시작 때 `_alert_text=None` | (b). 시작 성공은 alert 원천이 끝나는 시점이고 `_alert_text`는 지워지지 않으므로, (a)는 이전 녹음의 alert를 무기한 남김 |
| GD-15a | b | busy 중 재개로 epoch가 바뀔 때 captured | (a) 마지막 표시 합계를 하한으로 이어받음 / (b) 문구 동결 / 현행(0.00으로 감소) | (a). 정해지면 L14 1행을 더함 |
| GD-24 | b | 선택 때 AI 패널 처리 | **AP-1** `ai_bridge.selection`은 slot에서 동기+호출 지점 guard, details만 비동기 / AP-2 패널도 결과까지 대기 | AP-1. AP-2는 선택 직후 패널을 쓰는 기존 시험 다수에 대기 조건이 필요함(`test_recovery_ui.py:675-703`, `test_blocked_reason_ui.py:782-799` 등) |
| GD-25 | b | 선택 실패 때 이전 AI 내용 | P-a 비활성+유지(DIRECTORY_ONLY 선례) / **P-b 비활성+초기화**(`_delete_result` 선례) | P-b. 실패한 `content.load`가 `session_id`만 새 id로 바꿔 두기 때문. 초기화 대상 위젯(전사 표, 요약, versions 콤보)을 명시. 같은 선택 재읽기 실패는 비활성+유지 |
| GD-26 | b | `_tick` 순서 보장 방식 | **순서 변경 + 안전 집합 격리 + R6-XO 1행** / ai_bridge.tick만 Exception 전체 격리 | 순서 변경. AI 실패가 녹음 표시를 가리지 않는다는 불변식을 구조로 지킴(eval 구현 참고 6) |
| GD-27 | b | `tests/ui/test_track_health_ui.py:292-300`(선택 직후 details 캡처)의 대기 조정 | GS-P01b 소유 범위에 넣음 / details 비동기를 건강 상세 경로와 분리 | 넣음(최소 대기만, 기대 의미 불변) |
| GD-22b(r4 새) | a | MG9(T·D nonce 교체 제거, C-G3b의 유일한 검출 변이)를 필수로 올릴지 | 선택 유지 / 필수(29) | GD-23 A도 GD-10·GD-11처럼 root가 정한 제품 변경이므로 GD-22a와 같은 논리로 필수를 권한다(pB 관찰). 동작은 G2B 6행으로 이미 고정된다 |
| GD-22a | b·c | 권고 추가 필수 변이 | b: M17~M24 8개, c: MG10·MG11·MO-12·MLT-1 4개 | **판정(R2): MG10·MG11 필수 → GS-P01 필수 28.** 남은 10개(M17~M24, MO-12, MLT-1)를 모두 채택하면 38이다. 단위 a의 MG9(C-G3b 검출)는 선택으로 두었다 |

## 6. 범위 밖 관찰(r1 OBS-2~7의 갱신)

| ID | 관찰 | r3 처리 |
| --- | --- | --- |
| OBS-1 | busy 고착 | **S1로 판정되어 GS-P01-OBS1-FIX로 분리**(`severity-decision.json` `da070656…`, 재현 REPRODUCED). GS-P01b는 선행으로 참조하고, 뺀 변이·행은 RV-01 대응표(단위 b b.0)로 추적 |
| OBS-2 | 장치 alert의 tick 재주장 | 단위 c C-O9 사실 기록 |
| OBS-3 | `content.load`·`ai_bridge.tick` 선대입 | decisions scope는 OBS-3·4를 ai_bridge(G11b) 관찰로 귀속했다. content 부분(`content.py:311`)을 G-P12c 범위로 넓히거나 새 관찰 행으로 두자는 것은 eval R2 권고이며 root 채택 기록은 없다(참고) |
| OBS-4 | ai_bridge의 StateConflict 한정 매핑 | decisions scope: G11b 관찰 |
| OBS-5 | G02B ⑤⑥⑦ | 별도 S3 관찰(GD-05) |
| OBS-6 | 저장 실패 INTERRUPTED 때 정지 비활성 | 미재현. OBS1-FIX의 fail-open 정지 원칙과 함께 그 단위가 판단 |
| OBS-7 | closeEvent의 `recorder.close` 예외 | decisions scope: QTIMER에 붙이지 않음. 별도 관찰 |
| OBS-8(r3 새) | 목록 조회 실패로 선택이 사라질 때 details가 이전 세션 내용으로 남음 | `_render_sessions`에서 `list_sessions`가 실패하면 목록이 비고 선택이 사라진다(fb6c500 `main.py:701-705`·`:731-734`). 그런데 `_session_selected`는 None에서 바로 return한다(`:756-757`). 그래서 details·AI 패널이 이전 선택의 내용을 그대로 보인다(정적 읽기, 실행 미확인). I3(조회 실패를 허용으로 처리하지 않음)와 C-R2의 "이전 세션 내용 없음" 취지에 닿지만, r3는 행·조항을 더하지 않고 기록만 한다. GS-P01b 범위에 넣을지는 root가 정한다 |
| (r2 새) | warning label의 접근성 이름 "경고 및 처리 결과"가 새 결과 영역과 의미 겹침 | G-P12 접근성과 조율(단위 c 구현 때) |

## 7. 미검증·한계

- 이 계약의 사실은 정적 읽기, 재감사·OBS-1 재현 기록, r2·r3 조사에 근거한다. 이 세션이 r2·r3에서 실행한 것은 분모 열거·조립 스크립트뿐이다. 제품 시험·probe·변이 실행은 0이다.
- Qt의 같은 priority FIFO, pool 소멸 대기, `_tick` 순서를 바꿔도 의미가 같은지, 같은 key 안에서 previous가 바뀌지 않는지, AP-2에서 기존 시험이 실제로 실패하는지는 실행으로 확인하지 않았다.
- QTIMER `4d7b297`은 이제 main이다. 이 계약의 행은 fb6c500 기준이고, 이동은 머리말 표를 따른다.
- RV-01 대응은 OBS1-FIX 사례 문서의 행·변이 이름과 결과 표를 읽어 맞춘 것이다. OBS1-FIX 자체를 검토하지 않았다.
- GD-23 A에서 key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다(단위 a).
- 신규 행의 실행 시간·메모리는 재지 않았다(eval R9). 모듈 60초 이하, 동시 프로세스 2개 이하를 수락 기준으로 둔다.
