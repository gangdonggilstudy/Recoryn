# G-P12c r2 경우의 수 보충(코드보다 먼저)

- **상태:** 작성자 경우의 수 r2(root r46). r1 봉인 case-space(`impl/case-space.md` `a92ebc43…`)와 공개 사례 문서 절(`docs/testing/g12-basis-a11y-cases.md` §G-P12c)에 더하는 보충이다. 코드와 시험보다 먼저 썼다.
- **작성:** rcy-claude-p8(w5:p8). r1에서는 범위 작성자였고, r2에서 구현을 이어받았다(r1 구현 작성자는 pA). 검토는 pB가 한다.
- **근거:**
  - 검토 `build/g-p12c/review-pb-r1/report.md` `f1d1c867…`(ACCEPTABLE S3 2)
  - 판정 `build/g-p12c/decisions-r3.json` `52b508c3…`
- **BASE(공개 순서 stack):** main `e76cf56` + X1 r2 후보(main.py `03105b52…` → GS-P01b가 덮음, test_x1 `1871ed6f…`, 문서 `0273bf25…`) + GS-P01b r3c 후보(main.py `89feac97…`, test_gsp01b `cc50dae2…`, test_track_health `7517453b…`, 문서 `b5c14216…`).
  - e76cf56은 2b8275a와 비교해 main.py·content.py·track_health·g12 문서의 blob이 같다.
  - 조립은 `r2/work/build_trees.sh`다.
- **재현(이 세션):**
  - stack + r1 후보에서 결합 행이 977행 전제에서 2회 모두 실패한다(`r2/runs/repro-r1-lf-1·2`).
  - probe `r2/work/probe_tail.py`로 다섯 상태를 기록했다(scratchpad `gp12c-probe/`, 아래 §2.2).

## 1. 요구(decisions-r3 GP12C-PB-01)

| ID | 요구 | 관측 |
|---|---|---|
| N1 | 패널 `session_id`가 None인 채 `show_transcript(None)`이 불리면 빈 전사 권유("전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요.")를 **절대** 쓰지 않는다. 대신 중립 문구 **NEUTRAL**을 쓴다. 이 문구는 거짓을 단정하지 않고, 삭제 중이거나 목록이 바뀌었을 수 있다고 말한다(C-R2 안전 문구 계열) | `panel.status.text() == NEUTRAL`, 권유 토큰 0 |
| N2 | 권유는 살아 있는 세션에 revision이 정말 없을 때만 남는다 | `session_id`가 그 세션이고 status는 권유 그대로 |
| N3 | 결합 경우(load가 삭제 거부를 흡수한 뒤 AP-1 reset이 오거나, reset 뒤 tick load가 오는 경우)의 최종 status는 삭제 사실을 잃지 않는다. 삭제 안내(DELETED 토큰)이거나 NEUTRAL이고, 권유는 어느 순서에서도 0이다 | 최종과 중간 관측 모두 |
| N4 | 바꾸는 곳은 content.py의 `show_transcript` 한 곳이다. main.py 호출 지점(`_disable_panel`, `_delete_result` 1180)과 패널 멤버 4개(`session_id`, `show_transcript(None)`, `_show_summary(None)`, `versions`)의 호출 형태는 그대로다. 바뀌는 것은 `show_transcript(None)`의 status 문구 하나다(session None일 때) | main.py bytes 불변 |
| N5 | 새 알림 종류를 만들지 않는다. NEUTRAL은 status에만 쓰고 알리지 않는다(reset은 사용자 조작의 결과 표시이고, 삭제 안내 알림은 C2가 이미 했다) | 알림 sink 기록 |

**NEUTRAL 리터럴(작성자 결정 W1):** `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요.`
- C-R2 details 문구(`세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`)와 같은 계열이다.
- "바뀌었습니다"를 "바뀌었을 수 있습니다"로 바꿔 단정을 없앴다. 이 상태에서 정말 삭제 중인지는 패널이 알 수 없기 때문이다.

## 2. 입력 분할과 조합

### 2.1 인자

| 인자 | 값 |
|---|---|
| S 패널 session | None / 살아 있는 id |
| R revision | None / 있음(있으면 권유와 무관하므로 r1 행이 덮는다) |
| P None에 이르는 경로 | P1 AP-1 비동기 선택 읽기 실패 reset(`_apply_selection` → `_disable_panel(reset=True)`) / P2 동기 guard reset(load가 집합 밖 예외 `sqlite3.Error`를 내서 main.py `_SAFE_READ_ERRORS` guard가 잡음) / P3 삭제 완료 reset(main.py `_delete_result`, 선택이 사라진 뒤) / P4 직접(패널 단위) |
| O 결합 순서 | O1 선택 읽기 결과 먼저, tick load 나중(C2가 마지막) / O2 tick load 먼저, 선택 읽기 결과 나중(AP-1이 마지막) |

### 2.2 probe 관측(stack, 이 세션 실행)

| 상태 | r1 후보 | BASE content |
|---|---|---|
| O1 | 중간 None + 권유, 최종 t + 삭제 안내(알림 2회) | 최종 t + 권유 |
| O2 | 최종 None + 권유(검토자 관측과 같음) | 최종 t + 권유 |
| P2 sqlite | None + 권유 | t + 권유 |
| P3 삭제 완료 | None + 권유, 패널 활성, details에 삭제된 세션 문구 잔류 | 같음 |
| 살아 있는 빈 세션 | e + 권유 | 같음 |

- O1과 O2는 실제로 둘 다 생긴다. 선택 읽기 worker와 250 ms tick 중 어느 쪽이 먼저 끝나느냐로 갈린다.
- 그래서 행이 worker를 Event로 잡아 순서를 고정한다(§3).

### 2.3 분모

r1의 33행에 5행을 더해 **38행**이 된다. 문구 표 8행과 census 1은 별도이므로 수집은 47 node다.

| 가족 | 행 | 수 |
|---|---|---:|
| 결합(재작성) | `G12C-C2-INTENT-AP1-T`(O1: AP-1 reset 먼저, tick load(C2) 나중) | (r1의 1행, 전제를 stack 기준으로 다시 씀) |
| 결합(새) | `G12C-C2-INTENT-T-AP1`(O2: tick load(C2) 먼저, AP-1 reset 나중) | 1 |
| 무세션 | `G12C-N-GUARD-T`(P2), `G12C-N-DELETE-T`(P3), `G12C-N-PANEL`(P4), `G12C-N-EMPTY-T`(N2 대조) | 4 |
| **추가 합계** | | **5** |

- **위험 기반 선택:** 경로마다 실제 main.py 호출자로 1행씩 둔다(P1은 결합 2행이 덮는다). 대조는 살아 있는 빈 세션 1행이다.
- **뺀 조합과 사유:** S None × R 있음은 존재하지 않는다(reset이 전사를 None으로 함께 비운다). P2의 OSError는 sqlite3와 같은 guard 지점이라 행이 없다.

## 3. 행 명세(손 기대)

공통: 행마다 새 Library와 새 MainWindow(r1 Rig)를 쓴다. 실제 SQLite를 쓰고, timer는 멈춘 채 tick을 Qt slot으로 하나씩 전달한다. excepthook 기록은 0이다. 선택 읽기 대기는 술어로 한다(`_selection_tasks` 비어 있음, `_selection_requested is None`).

| ID | 준비·조작 | 손 기대(후보) | BASE 예상(stack + BASE content) |
|---|---|---|---|
| G12C-C2-INTENT-AP1-T | o 표시·tick·선택 읽기 완료 → t에 삭제 의도(claimed reader Job, DELETE_PENDING) → **t 선택**(load:t가 일어나 흡수, C2) → 선택 읽기 완료 대기(AP-1 reset) → tick(load:t 거부, C2) | 선택 직후 session t·삭제 안내. reset 뒤 session None·status == NEUTRAL·권유 0·패널 비활성. tick 사건열이 성립한다. 최종 session t·삭제 안내(DELETED 토큰)·권유 0. 삭제 안내 알림은 정확히 2회다(선택 때 1, reset 뒤 다른 화면 세대로 다시 들어온 tick에서 1). o 내용 0, revision None, 표·콤보·후보 0, 패널 비활성, warning 불변 | FAIL(선택 때 load-raised, reset 뒤 권유) |
| G12C-C2-INTENT-T-AP1 | 같은 준비 → 선택 읽기 worker를 Event로 잡은 채 t 선택(C2) → tick(load:t 거부, C2) → Event 해제 → 선택 읽기 완료 대기(AP-1 reset이 마지막) | tick 뒤 session t·삭제 안내. 최종 session None·status == NEUTRAL·권유 0·패널 비활성. 삭제 안내 알림 정확히 1회. o 내용 0, 표·콤보·후보 0, warning 불변 | FAIL(최종 권유) |
| G12C-N-GUARD-T | o 표시 → 패널 store의 `active_transcript`가 t에서 `sqlite3.OperationalError`(집합 밖) → t 선택 → 읽기 완료 → tick | 선택 guard reset 뒤 session None·status == NEUTRAL·권유 0·패널 비활성·details == C-R2 문구. tick의 load:t는 다시 실패한다(load-raised, X1 격리로 excepthook 0). 최종 NEUTRAL 그대로. 주입 지점 도달 1회 이상 | FAIL(권유) |
| G12C-N-DELETE-T | o·s 표시, s 선택·tick → `delete_selected()`(확인 Yes) → settle → tick | 목록 [o], 선택 None, session None, status == NEUTRAL, 권유 0. 삭제 완료 안내(warning "로컬 삭제를 완료했습니다.")는 그대로다 | FAIL(권유) |
| G12C-N-PANEL | World 패널, 세션 a 표시 → `session_id = None` → `show_transcript(None)` → `session_id = "a"` → `show_transcript(None)` | 첫 status == NEUTRAL, 둘째 status == 권유 원문. 알림 0 | FAIL(첫 status 권유) |
| G12C-N-EMPTY-T | o 표시 뒤 전사 없는 세션 e 생성·새로고침 → e 선택 → 읽기 완료 → tick | session e, status == 권유 원문(N2), 알림 0 | PASS(대조) |

- **손 리터럴:**
  - NEUTRAL `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요.`
  - 권유 `전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요.`
  - C-R2 details `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`
  - 삭제 완료 안내 `로컬 삭제를 완료했습니다.`
  - 시험은 제품 상수를 import하지 않는다.
- **N-DELETE-T의 패널 활성:** probe에서 패널이 활성인 채 남았고, details에도 삭제된 세션 문구가 남았다. 이는 GS-P01b r3 OBS-8 계열(선택이 None이 될 때 `_session_selected`가 바로 return)이고 이 단위의 쓰기 범위 밖이다. 그래서 단언하지 않고 잔여로 적는다.

## 4. 변이(새, 단일 지점)

| ID | 주입 | 기대 검출 |
|---|---|---|
| MN-1 | session None 분기 제거(권유 복귀) | AP1-T(reset 뒤 관측), T-AP1, N-GUARD-T, N-DELETE-T, N-PANEL |
| MN-2 | 분기 반전(session 있을 때 NEUTRAL) | N-EMPTY-T, N-PANEL(둘째) |
| MN-3 | NEUTRAL에서 삭제 언급 제거(`목록이 바뀌었을 수 있습니다`만 남김) | NEUTRAL 정확 일치를 단언하는 5행 |

- r1의 14개 변이(MG-*)는 content.py의 다른 지점이라 이번 변경과 겹치지 않는다. stack에서 다시 돌리는 일은 HEAVY 요청에 넣는다(r1 판례: decisions-r2가 변이 묶음을 HEAVY로 승인).

## 5. GP12C-PB-02 서술 정정(4곳)

1. 변이 표 "검출 행(예상)"을 "계약 표기 / 실측(r1, `impl/mutants/results.json`)"으로 나눈다. 문구 표 8행(`T:*`)도 실측에 포함한다.
2. T 사건열 서술을 시험이 실제로 단언하는 범위로 줄인다.
   - 단언하는 것: `load:s` 1회, `load-end`가 그 뒤, `live` 1회가 `load-end` 뒤, 마지막이 `tick-end`.
   - `ai_status`가 `load-end` 뒤라는 것은 C1-*-T 행에서만 단언한다.
   - `show_ai_status` → `_live_tick` 순서는 단언하지 않는다.
3. 공통 oracle의 적용 범위를 밝힌다. "초점 불변"과 "raw content 표 3개 동등"은 패널 행(29)에만 적용하고, T·결합·무세션 행에는 적용하지 않는다.
4. 시험 주석 3곳을 고친다. "32 rows"(7행, 686행)는 "38 rows"로, "Hand tokens per exception class"(88행)는 "per refusal code"로 바꾼다.

## 6. 제외·미검증

- 요약 영역 `_show_summary(None)`의 "요약 결과가 없습니다. 요약 제공업체와 전송 범위를 설정하세요."도 session None에서 같은 성격의 권유다. decisions-r3은 전사 status만 정했으므로 바꾸지 않고 root에 보고한다(OBS-G12C-R2-1).
- 선택 직후 reset 전까지 패널이 잠깐 활성인 것(검토 §5 영향 1)은 GS-P01b main.py의 동작이다. 이 단위 밖이다.
- 실제 GUI 클릭, 화면낭독기 출력, 창 모드, Windows 실장비.
