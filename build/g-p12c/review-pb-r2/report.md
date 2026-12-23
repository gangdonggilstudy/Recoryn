**ACCEPTABLE(r2 + r2b) — OPEN: S0 0 / S1 0 / S2 0 / S3 0. GP12C-PB-01·02 CLOSED. T 행 순서 의존(알려진 시험 결함)은 r2b에서 닫혔다.**
- 공개 순서 stack(main e76cf56 + X1 r2 + GS-P01b r3c + G-P12c)에서 다음을 독립 실행으로 확인했다.
  - 결합 2행과 무세션 4행이 통과한다.
  - r1 content로 바꾸면 그중 5행이 빈 전사 권유 때문에 FAIL한다.
  - 자연 순서 결합 관측 3회는 최종 status가 무세션 문구(삭제 가능성을 밝힘)이고 권유는 0이다.
  - BASE는 39 FAIL / 8 PASS다.
  - 내 변이 3개는 모두 KILLED다.
- r2 시험 그대로는 반복 6회 중 1회 `C1-HISTORY-T`가 FAIL했다. 이는 알려진 순서 의존이다(decisions-r4). r2b는 순서를 강제한 내 probe에서도 통과하고, tick 3행 10회 반복도 모두 통과했다.

G-P12c r2·r2b 비작성자 재확인이다(root 대기 입력, decisions-r4 "pB R2 covers r2 plus the r2b delta").
- **검토자:** rcy-claude-pb(w5:pB). r2·r2b 작성자 rcy-claude-p8도, r1 구현 작성자 rcy-claude-pa도 아니다.
- **자기 대조 부분:** GP12C-PB-01·02는 내 R1의 지적이다.
- **하위 에이전트·Workflow:** 0개다. 시험 프로세스는 한 번에 1개만 돌렸다. D06 예외이고 자기 최종 승인은 0이다.

## 고정 입력

| 입력 | sha256 / 비고 |
|---|---|
| r2 보고 | 배정 때 `b5d8b82b…`였다. 검토 중 작성자가 HEAVY 결과를 반영해 **`c452e59e…`**로 갱신했다(제품·시험 bytes 불변) |
| r2 content.py | `3cd3ef3e…`(r2b도 같음) |
| r2 시험 / r2b 시험 | `e8dc2ad4…` / **`4845e885…`**(+3/−0) |
| r2 문서 | `5b444d55…` → `e10062a0…`(HEAVY 반영) → r2b **`ef66b933…`**. 절 앞 bytes = e76cf56 파일(`ee12eee6…`) |
| r2b 보고 / r2→r2b diff | `3ef76437…` / `57feb12e…` |
| main.py | r2·r2b 모두 바꾸지 않는다. `candidate.diff`에 main.py가 없고, stack은 GS-P01b r3 `89feac97…`를 쓴다 |
| 판정 | decisions-r3 `52b508c3…`, decisions-r4(T 행 시험만 수정 승인) |
| 내 R1 | `review-pb-r1/report.md` `f1d1c867…` |

## 1. GP12C-PB-01(S3) → CLOSED

**제품 변경(r1 → r2, content.py 한 곳).** `show_transcript(None)`의 status가 `session_id is None`이면 `_NO_SESSION_TEXT`("세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요.")이고, 아니면 BASE 권유다.

**"권유는 살아 있는 세션에 revision이 없을 때만" 확인(정적, 호출 경로 전수).** stack에서 `show_transcript(None)`이 불리는 곳은 다음뿐이다.
- `content.py` `_show_unavailable`(C2·C3): `session_id`를 새 id로 둔 뒤 부른다. 권유가 잠시 쓰이지만 곧 `_unreadable`이 status를 거부 문구로 덮는다(R1 Q4 순서).
- GS-P01b `main.py` `_disable_panel(reset=True)`(실패 선택 reset, 855~863): `session_id = None` 뒤 → 무세션 문구다.
- `main.py` 삭제 완료 reset(1180~1182): `session_id = None` 뒤 → 무세션 문구다.
- load의 살아 있는 세션 표시: `session_id` = 그 세션 → 권유가 유지된다(N-EMPTY-T 대조).

선택이 없는 평범한 상태(`_session_selected`에서 `session_id is None` → return)는 패널을 건드리지 않는다. 초기 status "세션을 선택하세요."(content.py 189)가 그대로다. 정상 세션의 빈 전사 경로에 회귀는 없다.

**실행**(내 실행기. e76cf56 archive blob 대조 + 고정 LF overlay, 정확 node, 각 1회, retry 0).

| 실행 | tree | 결과 |
|---|---|---|
| stack-all LF / CRLF | stack + r2(G-P12c 47 + X1 16 + GS-P01b 137) | **200/200 / 200/200** |
| stack-base | stack + BASE content + r2 시험 | **39 FAIL / 8 PASS**(작성자와 같음) |
| stack-r1content | stack + **r1 content** + r2 시험 | 5 FAIL: 결합 AP1-T·T-AP1, N-GUARD-T, N-DELETE-T, N-PANEL. 모두 status가 권유였고 무세션 문구 기대와 달랐다. N-EMPTY-T(대조)는 PASS. 즉 r2 변경이 이 5행을 고친다 |
| soft-stack ×3(내 R1 기록형 결합 변형, 순서 강제 없음) | stack + r2 + 변형 | 3/3 같은 관측: 선택 때 `load:t`, 패널 일시 활성 → 최종 session None, 패널 비활성, status == 무세션 문구, **권유 0**, 알림 1(선택 때 C2), slot 예외 0, warning 불변 |

자연 순서 결과(T-AP1형)는 decisions-r3의 "the neutral wording that names deletion as possible"에 해당한다. 작성자의 순서별 2행(AP1-T: 최종 C2 삭제 안내, T-AP1: 최종 무세션 문구)도 두 순서 모두 권유 0과 "삭제" 포함을 단언한다.

**내 변이**(r2 content 단일 지점, stack + r2, 47 node).

| 변이 | 주입 | 결과 | 검출 행 |
|---|---|---|---|
| MQ-1 | `_show_unavailable`이 새 id 대신 None을 둠 | **KILLED** 14 | C2 결함 3(573), 문구 표 8(741), C3-T(966), 결합 2(1023) |
| MQ-2 | 무세션 문구를 패널 비활성일 때만 | **KILLED** 2 | N-DELETE-T(1121, 삭제 완료 reset은 패널 활성), N-PANEL(1166) |
| MQ-3 | 권유를 어디서도 쓰지 않음 | **KILLED** 2 | N-EMPTY-T(1138), N-PANEL(1169) |

작성자 MN-1~3(분기 제거, 반전, 삭제 언급 제거)과는 다른 지점이다.

## 2. GP12C-PB-02(S3) → CLOSED

| R1 항목 | r2 위치 | 확인 |
|---|---|---|
| 변이 기대 열 | 문서 1045~1062 | "계약 표기 / r1 실측 / r2 실측" 세 열로 나눴다. r1 실측에 문구 표 행과 B-GONE 제외가 실제대로 들어갔다 |
| T 사건열 범위 | 문서 1006·1007 | `assert_tick_completed`가 단언하는 범위로 줄였다: `load:s` 1, `load-end`, 그 뒤 `_live_tick`, `tick-end`. `show_ai_status`는 C1-*-T에서만 단언하고, `show_ai_status → _live_tick`은 단언하지 않는다고 밝혔다 |
| 공통 oracle 적용 범위 | 문서 986 | 초점 불변·raw 표 동등은 패널 29행에만 적용하고, excepthook·손 토큰·알림은 T·결합·무세션에도 적용한다 |
| 시험 주석 | 시험 7·94·700 | "32 rows"가 0회가 됐고 "38 rows"로 바뀌었다. "per refusal code"로 고쳤다 |

## 3. T 행 순서 의존(알려진 시험 결함) → r2b에서 CLOSED

**r2 그대로의 관측.** stack에서 G-P12c 47행을 LF 5회, CRLF 1회 돌렸다. 그중 1회(`stack-gp12c-lf-2`)에서 `G12C-C1-HISTORY-T`가 969행 `view(panel) == before`로 FAIL했다(rows 0, versions [], revision None). 작성자 보고의 "같은 세션의 표시가 비는" 현상과 같다. root 알림대로 알려진 결함으로 표시한다.

**r2b 차이**(`r2-to-r2b.diff` 원문):
- 시험: `test_g12c_tick_row`의 C1 경로, `rig.select("s")`·`rig.tick()` 뒤에 `assert pump(rig.app, lambda: selection_idle(rig.window))` 1줄과 주석 2줄(+3/−0)을 넣었다. `selection_idle`은 GS-P01b의 `_selection_tasks`가 비고 `_selection_requested is None`인지 본다(시험 977~979). C3 경로는 그대로다.
- 문서: 역할 줄, T oracle의 r2b 항목, 주의 문단 정정, 변이 표 재실행 기록, r2b 결과 절. 제품 0이다.

**독립 확인(내 순서 고정 probe `probes/order_probe.py` `441f3715…`, pytest plugin).**
- probe가 고정하는 순서:
  - 창마다 첫 선택 요청(GUI thread) 뒤부터 `_tick`을 센다.
  - worker의 선택 읽기는 둘째 tick(결함 tick) 시작 신호를 최대 3 s 기다린다.
  - 결함 tick은 읽기가 끝나기를 최대 3 s 기다리고, 큐에 있는 결과를 전달한 뒤 진행한다.
- 제품 함수는 감싸기만 하고 동작은 바꾸지 않는다.

| 실행 | 결과 |
|---|---|
| b-order-r2(r2 시험 + probe) | **C1-INTENT-T·C1-HISTORY-T FAIL**(둘 다 969), C3 PASS |
| b-order-r2b(r2b 시험 + probe) | **3/3 PASS** |
| b-tick-lf ×10(r2b, probe 없음) | 10회 모두 3/3 |
| b-stack-all LF / CRLF(r2b) | 200/200 / 200/200 |
| b-stack-base(BASE content + r2b 시험) | 39 FAIL / 8 PASS. FAIL 집합이 r2 BASE와 **행별로 같다**(대칭 차 0) |

- 처음 쓴 시간 지연 probe(`delay_selection.py`, 읽기 0.8 s 지연)는 r2에서도 3/3 PASS였다. 순서를 강제하지 못했다. 작성자의 "지연만으로는 가르지 못함"과 같은 경험이다. 그래서 사건 순서로 바꿨다.
- 작성자 r2b의 MG-A·B·Q4 재실행(각 2회, C1-*-T 실패 0)은 다시 돌리지 않았다. 바뀐 것이 tick 행 대기 1줄이고, 내 순서 probe와 반복이 판별을 직접 보였기 때문이다.

## 4. main.py 불변과 작성자 HEAVY(읽기만)

- **main.py:** r2·r2b 후보에 main.py가 없다(`candidate.diff`는 content·문서·시험 3파일). stack의 main.py는 GS-P01b r3 `89feac97…`다.
- **작성자 HEAVY**(`r2/runs` junit을 직접 셌다):
  - a11y LF 1254·CRLF 1254, failure·error 0
  - CONTROL 47/47
  - MG-* 14파일 모두 실패 행 있음(14/14 KILLED). 그중 MG-A·B·Q4의 C1-HISTORY-T 추가 실패는 위 순서 의존이고, r2b 재실행에서 빠졌다(작성자 보고).

## 5. 관찰(발견으로 세지 않음)

- **OBS-G12C-R2-1(요약 영역, root 결정 대기, 작성자 보고):** AP-1 reset의 `_show_summary(None)`도 "요약 결과가 없습니다. 요약 제공업체와 전송 범위를 설정하세요." 권유를 쓴다. decisions-r3은 전사 status만 정했다. 같은 성격이므로 같은 규칙을 둘지 root가 정할 일이다.
- **OBS-G12C-R2-2·3(GS-P01b 범위):**
  - 선택 직후 reset 전까지 패널이 활성이다. 내 soft 관측에서도 `select_panel_enabled True`였다.
  - 삭제 완료 뒤 패널이 활성이고 details가 남는다(MQ-2가 이 상태를 이용해 KILLED됨).
- **문구 맥락:** 삭제 완료 reset에서도 "… 새로고침하세요."가 나온다. 목록은 이미 새로고쳐진 뒤다. 무세션 문구가 사실을 단정하지 않는 중립 문구라 수용 범위로 본다.
- **메모리 gate:** r2b 실행 중 한 번 RAM이 7.2~7.97 GB로 내려가, 실행기가 gate(8 GB)에서 기다린 뒤 진행했다(`pipeline-r2b.console.log`). 다른 프로세스 부하다.

## 6. 기록

- **도구:** `prepare.py` `48aed9f4…`, `runner.py` `41f7ac8a…`, `probes/order_probe.py` `441f3715…`, `probes/delay_selection.py` `a986247f…`, `probes/combined_soft_tail.py` `87355daa…`(R1과 같음), `nodes.json` `b5864705…`
- **보존:** 실행별 `phases.jsonl`·`results.xml`·`audit.json`·`spec.json`·`overlay.json`, `retained/soft-stack-*.json`
- **정리:** 사본 tree와 TEMP(`recoryn-pb-gp12c-r2`)는 지웠다.
- **미실행:** a11y와 MG 묶음(작성자 HEAVY를 읽음), 관련 33 모듈 회귀, 실 GUI·낭독기·실장비
- **쓰기 범위:** `build/g-p12c/review-pb-r2/`와 C: TEMP뿐이다. G-P16b 일시 중지 기록은 `build/g-p16b-contract/checkpoint.md`에 있다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
