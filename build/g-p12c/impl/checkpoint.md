# CHECKPOINT — G-P12c 구현(root r28) / rcy-claude-pa(w5:pA), 구현 작성자

**갱신 1(착수).**

- **입력:**
  - 범위 `build/g-p12c/scope-draft.md`(`a18a1ef4…`, p8)
  - 판정 `decisions-r1.json`(`20793aeb…`): 8건 채택과 조건(KeyError 문구 분리, D2(`:686`) 포함, 32행·변이 11, T 축 ID, F1~F7)
  - root 평가 `root-eval/eval.md`(K1~K11, §6 결합)
- **BASE:** main `ddbb909`(content.py, ai_bridge.py, main.py는 4d7b297과 같음)
- **완료:**
  - `case-space.md` r1(32행, 변이 11)을 코드보다 먼저 썼다. `precode-seal.json` `a92ebc43…`
  - `candidate/`에 BASE content.py(`29c9978d…`)와 g12 사례 문서를 복사했다.
- **진행 중:** 하위 에이전트 1개가 X1-TICK-FIX·GS-P01b 결합을 조사하고 있다(읽기 전용, 산출 `coupling/`).
- **다음 차례:**
  1. content.py 구현: `_DELETION_ERRORS`, 3갈래 문구 helper, A·B·C(read-before-assign, C2 비움)·D·E 경계
  2. 시험 모듈 `tests/ui/test_content_deletion_slots_ui.py` 32행과 자체 census
  3. 사례 문서 G-P12c 절
  4. 게이트: BASE FAIL → 후보 PASS, LF·CRLF, 정적 3종, 관련 tests/ui 모듈(content 계열), 변이 11(HEAVY 요청)
  5. report.md
- **병행 상태:** FIX-R17은 REVIEW_READY로 갱신했다(변이 23 KILLED, MP8 동치). r9는 pB가 한다. OBS1 공개 문서 R2는 ACCEPTABLE이다.

**갱신 2(일시 중지, root 지시: FIX-R18 먼저).**

- **후보 content.py:** `tools/apply_fix.py`로 BASE에서 재생성한다. LF sha `952620c6…`, 1055줄. ruff check·format 통과. mypy는 미실행이다.
  - `_UNREADABLE_ERRORS`와 3갈래 문구 `_UNREADABLE_TEXT`
  - `_unreadable`, `_enter_session`, `_show_unavailable`
  - load의 read-before-assign(읽기 3개 뒤에 상태를 바꿈)
  - A `finally` restore, B 콤보 되돌림, D 경계, E 읽기 선행
- **시험 모듈 초안:** `candidate/tests/ui/test_content_deletion_slots_ui.py`(census 1, panel 29, tick 3). 아직 실행하지 않았다.
- **남은 일:**
  1. 시험 실행(BASE FAIL → 후보 PASS)
  2. 사례 문서 절
  3. 정적 3종, CRLF
  4. 변이 11(HEAVY 요청)
  5. report.md
- **결합 하위 에이전트:** 결과 미수신

**갱신 3: 결합 하위 에이전트 결과를 받았다(`coupling/coupling.json` `1e4bf2fd…`, 시험 실행 0, 결론은 재개 때 직접 확인).**

- **X1-TICK-FIX**(REVIEW_READY, BASE 6a69f8c): `ai_bridge.tick()`을 `_tick` 끝으로 옮기고 `_SAFE_READ_ERRORS`로 감싼다. `DesktopAI.tick`은 바꾸지 않는다.
  - 그래서 T행의 판별 oracle은 다음 셋이다: O1 같은 tick의 AI 상태 블록, O2 `_live_tick`, O3 패널 안내.
  - excepthook 0과 main 나머지는 보조로만 둔다(X1 tree에서 판별력을 잃음).
- **재개 때 반영할 것:**
  - **C2:** ValidationError 문구는 code로 나눈다. DHU만 "삭제 이력"이고, INTEGRITY·TYPE·SCHEMA에는 거짓 안내가 되므로 별도 문구가 필요하다. 이것은 root 판단 P7 후보다.
  - **C4:** 알림 1회 단언은 `CONTENT_UNREADABLE` kind로 거른다(이미 그렇게 한다).
  - **C5:** `session_id`·`show_transcript(None)`·`_show_summary(None)`·`versions`의 의미를 유지한다.
  - **P4:** tick 구동은 `timer.timeout.emit()`을 검토한다.
  - **P8·P9(GS-P01b R4 주입 지점, 표시 불가 상태 단일화):** 보고서의 의존 절에 적는다.

**갱신 4: G-P12c 재개, 후보 판별 완료(FIX-R18 REVIEW_READY 뒤).**

- **문구:** code 기준 분류로 바꿨다(결합 C2).
  - DHU → 이력. StateConflict와 ValidationError 둘 다 해당한다(library.py 421·445·729행).
  - 의도·삭제 → 삭제
  - KeyError·`CONTENT_SESSION_MISSING` → 찾을 수 없음
  - 그 밖(무결성·store closed) → 넷째 일반 문구
  - root P7 결정이 필요하다.
- **알림 kind:** `a11y.ANNOUNCEMENTS`는 공용 계약이라 범위 밖이다. 그래서 선례 `_candidate_unavailable`(content.py:486-495)의 `SELECTION_CONFLICT`를 쓴다. 새 kind를 둘지는 root 결정이 필요하다.
- **E 경로:** 세션 수준 읽기를 먼저 한다(삭제 세션이 KeyError가 아닌 삭제 문구로 나오게).
- **A 대조 행 초점 oracle:** 성공하면 선택 버튼이 비활성화되어 Qt가 초점을 패널 안으로 옮긴다(BASE 동작). 그래서 "패널 안"으로 바꿨다. 결함 행은 opener 정확 단언이다.
- **시험 모듈:** 41 node(census 1, panel 29, 문구 표 8(32행 밖), tick 3)
- **실행:**

| 실행 | 결과 |
|---|---|
| `cand-lf-3` | 41/41 PASS |
| `base-lf`(BASE 제품 + 시험) | PASS 7(census + 대조 6), FAIL 34. 의도한 사유를 확인했다: slot 예외, A-OUTSIDE restore 0, C2-OUTSIDE OBS-3 |
| `x1-base-lf`(6a69f8c + X1 후보 + 시험, BASE content) | T행 3개 FAIL. excepthook은 0이지만 `load-raised`/`tick-raised`/`live` 없음으로 판별된다. 결과는 PASS 7, FAIL 34 |
| `x1-cand-lf`(X1 tree + 수정본) | 57/57 PASS(G-P12c 41 + X1 16) |

- **관련 모듈 묶음:**
  - G1 566: content_ui, desktop_ui, live_ui, gpu_runtime_ui, recovery_ui, pending_deletion_ui, ai_independent, desktop_independent, basis_a11y_case_space, claim_basis, selection_version_cas
  - G2 692: blocked_reason_ui, resource_policy_ui, device_policy_ui
  - G3 718: manual_model_ui, basis_publication
  - HEAVY: basis_a11y_ui 1254
- **다음 차례:**
  1. 사례 문서 절
  2. CRLF
  3. 정적 검사
  4. G1~G3 LF·CRLF
  5. 변이 정의
  6. HEAVY 요청(basis_a11y_ui LF·CRLF와 변이 13)

**갱신 5: HEAVY 2건 외의 작성자 게이트 완료. report.md 첫 줄은 BLOCKED(HEAVY 승인 대기).**

- **알림:**
  - kind는 `SELECTION_CONFLICT`(선례)다.
  - version은 (문구, 세션, 세대)다. 같은 거부는 1회만 알린다(G-P12b).
  - spy는 실제 sink 기준이다.
- **C1:** 반복 거부 단언을 추가했다.
- **변이 정의:** 14개(`tools/make_mutants.py`, `mutants/MG-*.json`). 미실행이다(HEAVY).
- **최종 후보:**
  - content `c57183bb…`
  - 시험 `5fc25d06…`
  - 사례 문서 `a5df2a85…`(절 앞 `ee12eee6` 불변)
- **실행(최종 후보 기준):**

| 실행 | 결과 |
|---|---|
| cand LF·CRLF | 41 |
| BASE | PASS 7, FAIL 34 |
| X1 BASE | PASS 7, FAIL 34(T는 ai_bridge 안쪽 oracle로 판별) |
| X1 + 후보 LF·CRLF | 57 |
| 정적 | 통과 |
| rel G1·G2·G3 LF·CRLF | 566·692·718 |

- **재개 때:**
  1. root의 HEAVY 승인을 받는다.
  2. `tools/run.py`로 basis_a11y_ui LF·CRLF를 실행한다.
  3. `--mutant`로 MG-* 14개와 CONTROL을 하나씩 실행한다.
  4. 결과로 report.md를 갱신한다(REVIEW_READY 또는 BLOCKED).

**갱신 6: root HEAVY 승인과 decisions-r2(`cf3113ab…`)를 받았다.**

- **판정:**
  - P7: code 기준 + 넷째 문구 채택
  - 알림 kind: `SELECTION_CONFLICT` 재사용
  - P8: 공개 순서는 X1 → GS-P01b → G-P12c. 공개 때 BASE와 행 번호를 다시 고정한다.
  - P9: 결합 행 1개를 이번 판에 넣는다.
- **결합 행 `G12C-C2-INTENT-AP1-T` 추가(33행).**

| 실행 | 결과 |
|---|---|
| 후보 LF·CRLF | 42/42 |
| BASE | PASS 7, FAIL 35(결합 행은 slot 예외로 실패) |
| X1 BASE | PASS 7, FAIL 35(결합 행은 `load-raised`로 실패) |
| X1 + 후보 LF·CRLF | 58/58 |

- **사례 문서:** decisions-r2를 반영했다(`tools/doc_r2.py`). 절 앞 `ee12eee6`는 그대로다.
- **최종 후보:** content `c57183bb…`, 시험 `2dc8eaac…`, 문서 `bd92ef12…`
- **HEAVY 시작 직전 L34:** RAM 11.6 GB, 커밋 8.2 GB
- **HEAVY 순서:**
  1. a11y 1254 LF → CRLF
  2. 변이 14 + CONTROL(순차)
- **도구 쓰기:** 실행 시간 확인용 grep(docs·build 전체)이 120 s를 넘어 배경으로 넘어갔다. 즉시 중지했다(TaskStop). 시험이 아니고 쓰기도 없다.

**갱신 7: HEAVY 완료, REVIEW_READY.**

- **a11y 1254:** LF·CRLF 모두 통과(50.8 s / 49.4 s)
- **변이:** CONTROL 42/42. 14/14 KILLED, INVALID 0. 실패 행 집합은 손 기대와 정확히 같다(`mutants/results.json` `41bb35f0…`).
- **사례 문서:** 결과 표를 추가했다(`2504bd5d…`, 절 앞 불변).
- **report.md:** 첫 줄을 REVIEW_READY로 바꿨다.
- **TEMP:** 정리했다.
- **다음:** 비작성자 검토 배정을 기다린다(pA·p8 제외).
