# G-P12c 내용 패널 삭제 계열 읽기 실패(G12R-11) 검토

내용 패널(`ContentPanel`)의 slot이 삭제 계열 읽기 거부를 밖으로 내던 다섯 경로를 닫는다.
- 삭제 의도(`StateConflict`의 정확한 args)와 삭제 이력 확인 불가(`DELETION_HISTORY_UNAVAILABLE`)는 각자의 code 기준 문구로 보인다. 메시지 문자열은 파싱하지 않는다.
- 폴더만 남은 세션의 `KeyError`는 삭제 문구와 분리한 별도 문구로 보인다. 거짓 삭제 안내는 0이다.
- 그 밖의 읽기 실패는 넷째 일반 문구로 보인다.
- 버전 선택 완료 경로도 같은 규칙을 따른다.
- 알림은 기존 `SELECTION_CONFLICT`를 다시 쓴다.
- 세션이 없는 상태에서는 빈 전사 권유("…전체 전사를 실행하세요") 대신 무세션 문구를 쓴다. 권유는 살아 있는 세션에 revision이 정말 없을 때만 나온다. 이로써 GS-P01b의 알려진 잔여 DEF-GS01-AP1W를 닫는다.
- 결합 상태에서도 삭제 사실을 잃지 않는다. 결합 상태는 load가 삭제 거부를 흡수한 뒤 GS-P01b가 reset하는 경우다.
- 전송, 녹음, 저장 경로는 바뀌지 않았다.

변경 파일은 3개다.
- `src/recoryn/ui/content.py`
- 새 `tests/ui/test_content_deletion_slots_ui.py`: 38행, 수집 47이다.
  - 공개 순서 stack(main → X1 → GS-P01b → G-P12c)에서 LF·CRLF 47/47이다.
  - BASE content에서는 39 FAIL / 8 PASS다.
  - T 행은 GS-P01b의 비동기 선택 읽기가 끝난 뒤 결함을 넣는다(r2b).
- `docs/testing/g12-basis-a11y-cases.md`의 G-P12c 절: 경우의 수, 변이 실측, 알려진 잔여 OBS-G12C-1(content 내부 slot의 `OSError`·`sqlite3.Error`, 담당 P10)을 적었다.

이 문서는 비작성자 검토 R1·R2(rcy-claude-pb)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.
- 범위 작성자는 rcy-claude-p8이다.
- 구현 작성자는 r1이 rcy-claude-pa, r2·r2b가 rcy-claude-p8이다.
- 검토자는 어느 작성자와도 다른 세션이다.
- 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p12c/review-pb-r1/report.md`, raw SHA256 `f1d1c867f4074dd6d73e62511356f7f5adf035ef4281e4e77be2004d315246be`. ACCEPTABLE, S3 2.
  - GP12C-PB-01: 공개 순서 stack의 결합 상태
  - GP12C-PB-02: 서술 정밀도
- R2 원문: 원 파일 `build/g-p12c/review-pb-r2/report.md`, raw SHA256 `b2696ac5125e81b769991242fbb30063a0d8c67349896d96f892a72d5c37c2da`. ACCEPTABLE(r2 + r2b), 남은 발견 0.
- 오케스트레이터 판정(raw SHA256):
  - decisions-r1 `20793aeb5e958180ac180e458e3d06f56099c10b4d253d1c61007207c41ff47b`
  - decisions-r2 `cf3113abf7d2aafaed3e3083483ecf08d2f49474019395dcdc4db0ac3a3ddd06`
  - decisions-r3 `52b508c388f034ea01da910a283da89448a948d758ed1fceea616dca9bb042f6`
  - decisions-r4 `85487a3d01878af83d55ddb8774b2ab6f837a7a33848fd73bdc2c5a221940c7a`
- 작성자 증거(raw SHA256):
  - `build/g-p12c/impl/report.md` `939b41f950194af374133fbcdd8e2a9c0ba443e78b4c1436fea9293556ac6e4e`
  - `build/g-p12c/r2/report.md` `c452e59e51038d8943061a8e2dde3589f9d13c6cdb73a3651d67632032c7c47e`
    - HEAVY: stack에서 a11y 1254 LF·CRLF PASS
    - r1 변이 MG-* 14/14 KILLED, 새 변이 3/3 KILLED
    - 관련 33 모듈 LF·CRLF 각 4,293 PASS
  - `build/g-p12c/r2b/report.md` `5068bfed9e4eef4449d65386a6f668b5eecb05cb852db158dd045a653d2e8212`
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/content.py `3cd3ef3e8126e0a81b186e69b0bbe62a1da30a61ed6c0be4482c80d9c7c90422`
  - tests/ui/test_content_deletion_slots_ui.py `4845e885e12f5d27ee6870d08307ccd49e6e881754b86b7d2f760775921c20e6`
  - docs/testing/g12-basis-a11y-cases.md `ef66b9339888ed573a5b5b5793e9e3a321ad392ddbfa9dcfe7061efd7634f90c`

## 검토 R1 원문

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

## 검토 R2 원문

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
