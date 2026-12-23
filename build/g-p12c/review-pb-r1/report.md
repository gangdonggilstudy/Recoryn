**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 2.**
- 현재 tree(ddbb909, main 9b7ad0a, X1 결합)에서 다섯 탈출 경로는 닫혔다. 거짓 삭제 안내는 0이고, 33행 재현·결정성·변이도 확인했다.
- 다만 공개 순서대로 쌓은 tree(9b7ad0a → X1 → GS-P01b r3 → G-P12c)에서는 결합 행 `G12C-C2-INTENT-AP1-T`가 전제부터 실패한다(GP12C-PB-01).
  - 실제 결합 상태: 최종 status가 "전체 전사를 실행하세요" 권유이고 삭제 안내가 사라진다.
  - P8의 재고정 범위("정확 단언")보다 넓다. G-P12c 공개 전에 root가 어느 상태가 이기는지 정해야 한다.
- S3 2건은 공개 전 정정하거나, root가 보류 사유·담당·기한을 기록해 수락한다(`docs/quality-system.md:112`).

G-P12c 비작성자 검토 R1이다(root 배정 r42).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)다. 구현 작성자 rcy-claude-pa(w5:pA)도, 범위 작성자 rcy-claude-p8(w5:p8)도 아니다. D06 예외(같은 모델)이고 자기 최종 승인은 0이다.
- **하위 에이전트:** 1개를 썼다(Agent 도구, Workflow 0). 사례 문서 산술·ID·손 oracle·문구 바이트를 정적으로 대조했고, 산출은 `doc-check-sub.md` `c6cd219b…`다. 그 결론은 내가 원문·실행으로 확인한 것만 넣었다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 작성자 보고 `impl/report.md` | `939b41f9…`(REVIEW_READY) |
| 후보 `src/recoryn/ui/content.py` | `c57183bb…` |
| 후보 `tests/ui/test_content_deletion_slots_ui.py` | `2dc8eaac…`(42 node) |
| 후보 `docs/testing/g12-basis-a11y-cases.md` | `2504bd5d…` |
| 봉인 case-space r1 `impl/case-space.md` | `a92ebc43…`(= precode seal) |
| 범위 / 판정 r1 / r2 / root 평가 | `a18a1ef4…` / `20793aeb…` / `cf3113ab…` / `1ce32260…` |
| 결합 대상 | X1 후보 main.py `03105b52…`(검토 `build/gs-p01-x1-tick-fix/review-pb-r1/report.md`), GS-P01b r3(`r3/report.md` `63653b76…`, main.py `89feac97…`, 시험 `cc50dae2…`·`7517453b…`, 문서 `07117f9c…`) |

- content.py blob은 4d7b297·ddbb909·9b7ad0a에서 같다(`17e6f7ac…`).
- 새 시험 파일은 BASE에 없다.
- 사례 문서 BASE blob은 `26dfc2c3…`이다. 절 앞 bytes는 BASE와 같다(하위 대조, `ee12eee6…`).

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| GP12C-PB-01 | S3 | OPEN | 공개 순서 stack에서 결합 행이 trigger-1 전제(977행)에서 실패한다. 실제 결합 상태는 사례 문서·행의 서술과 다르다(§5) |
| GP12C-PB-02 | S3 | OPEN | 사례 문서·시험 주석의 서술 정밀도 4곳(§6): 변이 기대 열, T 사건열 범위, 공통 oracle 적용 범위, "32 rows"·"per exception class" 주석 |

배정 질문 (1)~(6) 답:
- (1) KeyError 문구는 분리됐고 거짓 삭제 안내는 0이다.
- (2) select_version 완료 경로는 load 경계로 닫혔다.
- (3) 다섯 경로 모두 slot 밖 예외 0이다. 분류는 code 정확 일치다.
- (4) BASE 35 FAIL / 7 PASS, 후보 LF 3회·CRLF 42/42. 변이 표본 5개 중 4개 KILLED, 1개는 동치다.
- (5) X1 결합은 양립한다. GS-P01b 결합은 GP12C-PB-01이다.
- (6) 산술·ID·손 oracle은 일치하고, 서술 정밀도 문제는 GP12C-PB-02다.

## 1. (1) KeyError 문구 분리와 거짓 삭제 안내 0

**문구 표**(후보 `content.py:45-50`):

| 키 | 문구 |
|---|---|
| deleted | "이 세션은 삭제됐거나 삭제가 진행 중이라 …" |
| history | "삭제 이력을 확인할 수 없어 …" |
| missing | "이 세션이나 버전을 찾을 수 없습니다 · 목록이 바뀌었을 수 있습니다. 새로고침하세요." |
| unreadable | "지금 이 내용을 읽을 수 없어 …" |

missing 문구에는 "삭제"가 0회다(하위 대조와 같음). 갈래 사이에 토큰이 겹치지 않는다.

**분류**(`_unreadable_reason`, :58-68):
- KeyError는 항상 missing이다.
- 그 밖에는 `args[0]`의 정확 일치로 나눈다.
  - `"DELETION_HISTORY_UNAVAILABLE"`은 클래스와 무관하게 history다.
  - `StateConflict`이면서 `{"Session has a deletion intent", "CONTENT_SESSION_DELETED"}`이면 deleted다.
  - `StateConflict("CONTENT_SESSION_MISSING")`은 missing이다.
  - 나머지는 unreadable이다.
- 메시지를 부분 문자열로 파싱하지 않는다.

**제품 raise 대조(ddbb909 `git grep`).**
- `CONTENT_SESSION_DELETED`·`MISSING`: `content/store.py:375·382` `StateConflict(…)`
- 의도: `storage/library.py:1139·1604` `StateConflict("Session has a deletion intent")`
- DHU: `deletion_history.py` 8곳이 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`이고, Library 일부 경로는 `StateConflict`다(문서 922행, 하위 대조로 `library.py:421·445·729` 확인).
- 모두 인자가 1개다. 그래서 `args[0]` 비교와 "args 정확 일치"는 실제 입력에서 같다.

**행:** 문구 표 8행(`test_g12c_text_follows_code`, 33행 밖)이 code 기준 분류를 고정한다. B-GONE·C3-MISSING-T는 missing 문구와 "삭제" 부재를 단언한다. 내 변이 PM-1(DHU를 ValidationError 클래스로만 한정)은 `StateConflict('DELETION_HISTORY_UNAVAILABLE')` 문구 표 행이 KILLED했다(721행). "두 클래스 모두"가 고정돼 있다는 뜻이다.

## 2. (2) select_version 완료 경로(decisions-r1 F7, BASE `content.py:686`)

- 후보 `select_version`(:779-792)은 사전 읽기 `active_transcript`를 경계 안에 둔다(D). 실패하면 operation을 시작하지 않는다.
- 완료 콜백은 `lambda value: self.load(session_id)`(BASE와 같음)이다. load가 세 읽기를 상태 변경 전에 경계 안에서 끝내므로(:369-382) 완료 경로도 닫힌다(D2).
- D2 행은 "완료 콜백의 load가 실패해도 C1처럼 유지, 선택 commit은 raw로 확인"을 단언한다. 후보 LF·CRLF PASS, BASE FAIL이다.

## 3. (3) 탈출 경로 봉쇄, slot 밖 예외 0, 삭제 신호 분류

| 경로 | 후보 위치 | 처리 |
|---|---|---|
| A 요약 선택 완료 | `done` :668-695 | 안내·갱신을 try 안에 두고, `_refresh_candidates()`를 경계로 감싼다(selected면 "요약 선택은 저장됐습니다 · " 접두). `focus.restore`는 `finally`다 |
| B 버전 콤보 | `_version_changed` :765-777 | 읽기 실패 때 `_loading` guard 아래 표시 중 revision index로 되돌린 뒤 안내한다 |
| C load | :369-382 | 세 읽기를 지역 변수로 먼저 끝낸다(read-before-assign). 같은 세션이면 유지하고, 다른 세션이면 `_show_unavailable`(새 id, 비움) 뒤 안내한다 |
| D 이 버전 선택 | :782-786 | 사전 읽기 경계. operation 0 |
| E 편집 완료 | `saved` :805-822 | 세션 수준 읽기를 먼저 경계 안에서 하고("편집은 저장됐습니다 · " 접두), 그 뒤 load(경계)를 부른다 |

- **경계 밖 잔여 GUI thread store 읽기(전수, `self.store.` grep):**
  - `_candidate_changed` :546·551, `select_candidate` :630, `_note_active` :507, `_show_summary` :917, 근거 이동 :1029: BASE부터 `(KeyError, StateConflict, ValidationError)` guard가 있다.
  - `_refresh_candidates`의 :430은 selection_state API가 없는 최소 store 전용이다. :436·:439는 load가 `state`·`candidates`를 넘기므로 load 경로에서는 실행되지 않는다(`_confirming`이면 `_note_active`가 guard).
  - worker lambda(:703·:790·:831·:1067)는 operation failure 경로다(범위 밖).
- 그러므로 G12R-11 범위의 GUI thread 읽기에서 집합 안 예외가 slot 밖으로 나가는 경로는 찾지 못했다.
- **집합 밖 예외:** `OSError`·`sqlite3.Error`는 그대로 나간다(OBS-G12C-1, decisions-r2가 S3로 기록했고 P10 소유).

## 4. (4) 독립 재현, 변이, 결정성

**실행 방식(내 실행기).**
- `git archive`에 blob 단위 `git ls-tree` 대조를 거친 BASE를 쓰고, 고정 sha의 LF overlay를 얹었다. CRLF는 `.py`만 바꿨다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 전후 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 audit 차단을 썼다.
- 각 1회, retry 0이다. TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-gp12c\`다.
- 메모리 gate는 RAM 8·커밋 3이다(시작 RAM 13.8 GB, 커밋 10.2 GB). 동시 시험 프로세스는 1개다.

| 실행 | tree | 결과 | wall(s) |
|---|---|---|---:|
| base-lf | ddbb909 + 새 시험만 | **35 FAIL / 7 PASS**(작성자 base-lf-3과 같음) | 9.7 |
| cand-lf-1·2·3 | ddbb909 + 후보 3 | 42/42 × 3(결정성) | 8.1 / 8.6 / 8.8 |
| cand-crlf-1 | 같은 tree CRLF | 42/42 | 8.6 |
| main-lf | **9b7ad0a**(현재 main) + 후보 3 | 42/42 | 8.1 |
| x1-lf | 9b7ad0a + X1 후보 3 + 후보 3 | 58/58(G-P12c 42 + X1 16) | 43.3 |
| x1-base-lf | 9b7ad0a + X1 후보 3 + 새 시험만 | 35 FAIL / 23 PASS. X1 tree에서도 G-P12c 결함 행이 판별된다(K6) | 44.4 |
| stack-lf | 9b7ad0a + X1 시험·문서 + GS-P01b r3 4 + 후보 3 | **1 FAIL**(`G12C-C2-INTENT-AP1-T` 977행) / 194 PASS(GS-P01b 137·X1 16 포함) | 69.4 |
| stack-base-lf | 같은 stack + 새 시험만 | 35 FAIL / 160 PASS. GS-P01b 137행은 BASE content로도 PASS다(P8의 R4 호출 지점 이동 효과) | 71.0 |

- 33행 분모와 BASE FAIL 수는 하위 대조와 같다: 결함 25 + 대조 등, 42 = 1 + 33 + 8.
- **작성자 HEAVY(읽기만 함):** `impl/runs/heavy-a11y-lf`·`-crlf` junit을 직접 셌고 각 1254, failure·error 0이다. `mut-CONTROL` 42/0이고, 14 변이 결과(`mutants/results.json`)는 하위 대조에서 모두 KILLED, INVALID 0이다.

**내 변이 표본 5개**(후보 content.py 단일 지점, `prepare.py` MUTANTS, ddbb909 + 후보, LF 1회).

| ID | 주입 | 결과 | 검출 |
|---|---|---|---|
| PM-1 | DHU history 문구를 ValidationError 클래스에만 | **KILLED** | 문구 표 `StateConflict('DELETION_HISTORY_UNAVAILABLE')`(721행) |
| PM-2 | B 되돌림을 index −1로 | **KILLED** | B-INTENT·HISTORY·GONE(492행, `-1 == 1`) |
| PM-3 | 알림 version에서 `view_generation` 제거 | 생존 → **동치** | `view_generation`은 `_enter_session`(:336)에서만 오르고, 같은 곳에서 `announcer.advance("content")`가 그 scope의 seen을 비운다(`a11y.py:84-87`, key에 announcer generation 포함). 관측 차이가 없다 |
| PM-4 | E의 commit 접두 제거 | **KILLED** | E-INTENT·HISTORY·GONE(360행) |
| PM-5 | `_show_unavailable`에서 versions 비우기 제거 | **KILLED** | C2-INTENT·HISTORY·GONE, C3-MISSING-T, 결합(568·953·985행) |

결정성: 후보 LF 3회와 CRLF 1회가 모두 같았다(42/42). wall 차이는 1 s 안이다.

정적: 최종 두 코드 파일(content `c57183bb`, 시험 `2dc8eaac`)에 ruff check와 format --check를 직접 돌렸고 PASS다. 작성자 static·rel은 결합 행 추가 전 시험(`5fc25d06`)이었다. 그 사실은 작성자 보고 §3에 적혀 있다.

## 5. (5) 공개 tree 9b7ad0a 이후와의 결합

- **파일 겹침:** 없다.
  - G-P12c: content.py, 새 시험, g12 사례 문서
  - X1: main.py, 새 시험, 문서
  - GS-P01b: main.py, 새 시험, test_track_health_ui, 문서
- **9b7ad0a 직접:** 42/42다.
- **X1:** 양립한다(58/58). X1 tree에서 G-P12c 결함 행이 여전히 FAIL하므로(x1-base 35 FAIL), X1의 tick 격리가 G-P12c 시험을 공허하게 만들지 않는다. 내 X1 검토 §1.5의 K6 결론과 같다.

### GP12C-PB-01 · S3 OPEN — 공개 순서 stack에서 결합 행의 전제와 결합 상태가 다름

**현상.** stack-lf(9b7ad0a → X1 → GS-P01b r3 → G-P12c)에서 결합 행이 977행 `assert not any(e.startswith("load:") …)`에서 실패한다. 이 행은 "trigger 1: 선택 읽기가 load 전에 거부된다"는 전제다. 작성자가 GS-P01b 뒤 다시 고정한다고 한 "이 tree의 정확 단언"(988~993행)보다 앞에 있다.

**기록형 변형으로 본 실제 상태**(`probes/combined_soft_tail.py`, 같은 단계를 단언 없이 기록, `retained/*-combined-soft.json`).

| 관측 | ddbb909 / X1 tree | 공개 순서 stack | 참고: stack + BASE content |
|---|---|---|---|
| t 선택 때 `load:t` | 없음 | **있음**(`load:t → ai_status → load-end`) | 있음(`load-raised`) |
| 선택 직후 패널 | 비활성, session o | **활성, session t, 삭제 안내** | 비활성, session None |
| tick 뒤 session_id | t | **None** | t |
| 최종 status | 삭제 안내 | **"전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."** | 같은 권유 문구 |
| 전사 실행 권유 / 삭제 토큰 | 없음 / 있음 | **있음 / 없음** | 있음 / 없음 |
| 삭제 안내 알림 | 1회 | 1회(선택 때) | 0회 |
| slot 예외, o 내용, 패널 최종, warning | 0, 없음, 비활성, 불변 | 0, 없음, 비활성, 불변 | 같음 |

**해석.**
- GS-P01b r3b는 R4 guard를 `ai_bridge.selection` 호출 지점에 둔다. G-P12c의 load는 삭제 계열 거부를 안에서 흡수하므로 그 guard가 발동하지 않는다.
- 그래서 선택 순간에는 C2(t, 삭제 안내, 패널 활성)가 되고, 다음 tick에서 다른 경로의 AP-1 처리가 session None·비활성·빈 전사 권유로 덮는다.
- 사례 문서 1001~1003행의 "GS-P01b에서는 AP-1이다. load 0, slot 예외 0, 패널 비활성"과 행 주석의 "C2 has the last word"가 이 stack에서는 둘 다 맞지 않는다.
- 순서와 무관하다고 한 단언(o 내용 0, 패널 최종 비활성, warning 불변, slot 예외 0, session ∈ {None, t})은 stack에서도 성립한다.

**영향.**
- 데이터 피해는 없다. 최종 패널은 비활성이다.
- 그러나 삭제 진행 중인 세션을 고른 사용자는 다음 두 가지를 본다.
  1. 다음 tick 전(≤250 ms)까지 활성 패널
  2. 그 뒤 "전체 전사를 실행하세요" 권유와 삭제 안내 소실
- 둘째는 eval K11이 C2에 금지한 상태다. AP-1 상태의 문구 규칙은 GS-P01b 계약 소관이다.

**제안.** G-P12c 공개 전(GS-P01b 재고정 때, P8) root가 결합 상태에서 어느 상태가 이기는지와 그때의 status 문구를 정한다. 그 결정에 맞춰 결합 행의 trigger 전제(977~978행)와 사례 문서 1001~1003행을 다시 쓴다. 이 행만의 정확 단언(988~993행) 교체로는 부족하다.
- (a) AP-1을 최종으로 두되, 빈 전사 권유 대신 AP-1 고유 문구를 쓴다(GS-P01b 쪽 변경).
- (b) C2를 유지하도록 GS-P01b의 tick 경로가 패널의 C2 상태를 존중한다.

## 6. (6) 사례 문서 산술, ID, 손 oracle

**하위 대조 결과 중 내가 확인한 일치 항목.**
- 분모 33 = 12+6+4+2+2+1+2+2+1+1이다. panel 29 + T 3 + 결합 1이고, 문구 표 8행은 별도다. 42 node와 맞는다.
- 변이 14의 실패 수가 보고 §3 표와 `results.json`에서 같다. 5개를 직접 다시 셌다: MG-SC 19, MG-VE 11, MG-AN 33, MG-KE 3, MG-KM 3.
- 문서 33 ID = 시험 FAMILIES(집합·개수·순서)이고 중복은 0이다. T 접미가 C1-INTENT·HISTORY 충돌을 분리한다.
- 시험 기대는 손 리터럴이다. 제품 `_UNREADABLE_*`·`_unreadable_reason`·`_DELETED_CODES`·`_MISSING_CODES`를 참조하는 곳이 0이다.
- 문구 4종이 시험 토큰·문서 표·후보 :46-49에서 바이트로 같다.

### GP12C-PB-02 · S3 OPEN — 서술 정밀도 4곳

1. **변이 기대 열**(문서 1025~1040행 "검출 행(예상)")이 실제 결과와 다르다.
   - MG-SC: "INTENT·GONE 행, 결합"이지만 B-GONE(KeyError)은 실패하지 않고, 문구 표 행이 빠졌다.
   - MG-VE: 문구 표 2행이 빠졌다.
   - MG-AN: "모든 결함 행"이지만 실제 33에는 문구 표 8행이 포함된다.
   - 보고 §3의 "손 기대와 정확히 같다"는 `tools/summarize_mutants.py`의 EXPECT 기준이며, 이 문서 열 기준이 아니다.
2. **T 사건열**(995~999행)은 `load → load-end → show_ai_status → _live_tick → tick-end`를 T 행 전반의 oracle로 쓴다. 그러나 `assert_tick_completed`(시험 905~912행)는 `live`가 `load-end` 뒤인지와 `tick-end`만 단언한다. `ai_status`가 `load-end` 뒤인지는 C1-*-T 행(957행)에서만 단언하고, `show_ai_status → _live_tick` 순서는 어디서도 단언하지 않는다.
3. **공통 oracle**(975~980행)의 "초점 불변"과 "raw content 표 3개 동등"이 T 3행·결합 행에는 적용되지 않는다(하위 대조). 문서가 공통이라 하므로 적용 범위를 밝히거나 행에 더한다.
4. **시험 주석이 낡았다.** 7행 "32 rows"와 686행 "outside the 32 rows"는 실제 33행이다. 88행 "Hand tokens per exception class"는 실제로는 code 기준이다(P7).

## 7. 관찰(발견으로 세지 않음)

- **O-1, E의 좁은 경쟁:** `saved`의 두 읽기가 성공한 뒤, 같은 GUI thread 안의 다음 `load` 읽기 사이에 다른 thread가 삭제 의도를 commit하면 다음 순서가 된다.
  - load가 안내를 쓴다.
  - 이어서 `show_transcript(edited)`가 화면을 덮는다.
  - CAS 손실이면 "편집본을 후보로 보존했습니다" 문구가 안내를 덮는다(:818-822).
  - 창이 매우 좁고 데이터 피해는 없다.
- **O-2, 문서 hash 차이:** 작성자 실행의 문서 overlay는 `a5df2a85`(cand·x1)와 `bd92ef12`(HEAVY·변이)이고, 최종은 `2504bd5d`다. 이 문서를 읽는 시험은 저장소에 없다(`git grep` 0). 그래서 결과에는 영향이 없다.
- **O-3, 반영 안 된 eval 권고:** eval K5의 선택 변이("같은 세션 실패 시 비움")와 K7의 `state_version` 보강이 반영되지 않았고 사유 기록도 없다(하위 대조). 권장 수준이다.
- **O-4, 배정표:** `docs/collaboration/assignments.md`의 G12c 행은 아직 PLANNED다(하위 대조). root 관리 사항이다.

## 8. 산출과 운영

- **이 폴더:**
  - `report.md`, `checkpoint.md`, `doc-check-sub.md`(하위)
  - 도구: `prepare.py` `a5386b2d…`, `runner.py` `758049d5…`, `nodes.json` `c1a0e6ca…`, `probes/combined_soft_tail.py` `87355daa…`
  - 실행별 `phases.jsonl`·`results.xml`·`audit.json`, `retained/`(결합 기록 4개)
- **정리:** 사본 tree와 TEMP는 지웠다.
- **도구 오류:** prepare 수정 중 heredoc이 `\r`을 실제 CR 바이트로 바꿔 SyntaxError가 났다(실행 전). 바이트 치환으로 고쳤다.
- **미실행:** a11y 1254와 작성자 변이 14는 다시 돌리지 않았다(작성자 HEAVY 결과를 읽음). 그 밖에 전체 suite, coverage, 실 GUI·화면낭독기, Windows 실장비, U2 R17·R18 tree 결합도 다루지 않았다.
- **쓰기 범위:** `build/g-p12c/review-pb-r1/`과 C: TEMP뿐이다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
