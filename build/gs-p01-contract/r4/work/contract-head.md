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
