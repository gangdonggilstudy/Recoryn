# GS-P01a 동의 패널 status — 경우의 수(코드 전 작성)

- **단위:** GS-P01a(G02B-01). 제품 파일은 `src/recoryn/ui/privacy.py` 하나다.
- **작성자:**
  - 조사·설계(앞부분): rcy-claude-pa(w5:pA). 근거는 `build/gs-p01a/checkpoint.md`(12075 B)다.
  - 이어받은 뒤 전부: rcy-claude-p9(w5:p9, root 배정 r18 (2)). 이어받은 지점과 범위는 `p9/takeover-notes.md`에 있다.
- **이 문서의 위치:** 후보 코드(`candidate/`)를 만들기 전에 쓴다. 작성 시점은 report.md에 hash와 함께 기록한다.
- **기준:**
  - 계약 r4(`build/gs-p01-contract/r4/`): 단위 a a.1~a.4(C-G1~C-G6, C-G3b), case ID 형식, 필수 변이 정의
  - root 판정 `decisions-r1.json`(GD-01~07)과 `decisions-r2.json`(GD-23 A)
- **BASE:** main `4d7b297`. privacy.py LF sha256 `186e3cf7…`, 1752줄. fb6c500·cf1e561과 같다.

## 1. 요구(계약 r4 단위 a)

| ID | 요구 |
| --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 |
| C-G2 | selection_pending 중 status는 PENDING 정확 문구다. 같은 선택(origin)으로 돌아오면 status를 다시 렌더한다 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 모두 지운다. T·D에서도 그 kind의 오류를 지운다. 같은 선택 재선택(pending→origin)은 유지한다. code 종류와 무관하다(E1·E2·E3) |
| C-G3b | GD-23 A: T·D에서 그 kind의 명령 nonce를 교체한다. `_changed`·`invalidate_kind`는 부르지 않는다. 이전 문맥 응답은 적용 0이다 |
| C-G4 | T·D에서 그 kind의 캐시 view를 무효화한다(`_views.pop`). 응답 전 status CHECKING, scope_info에 " / 만료 " 없음 |
| C-G5 | T·D는 `_changed`·`invalidate_kind`를 부르지 않는다. grant가 철회되지 않는다 |
| C-G6 | 유지: CHECKING에 "전송 불가" 없음, 이전 세대·nonce 응답 무시, fixed_session 실행 준비 불변, pending·응답 전 allow/revoke 비활성 |

## 2. 분모와 유일 ID

- **열거:** `work/case_ids_a.py`가 열거한다(계약 r4 `case_ids_r4.py`의 단위 a 블록을 그대로 옮긴 것). 결과 `work/case-ids-a.json`이 계약 r4와 같음을 assert한다.
- **분모:** G2A 168 + G2B 90 + G2C 10 + G2S 8 = **276**. Ω=F이고 E는 실행 뒤 report에 적는다.
- **ID 형식:** 계약 r4 a.4 표와 같다. `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}`, `GSP01A-G2B-{err}-{order}-{kind}-{cx}`, `GSP01A-G2C-{view}-{kind}`, `GSP01A-G2S-{kind}-{fact}-{start}-s{seed}-{e1}.….{e8}`.
- **제외(계약 그대로):**
  - G2A의 사건 알파벳은 Σ = {sA, sB, sN, P, T, R}이다.
  - X1: 첫 사건 R
  - X2: RR
  - X3: PP
  - X4: 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX
  - X4는 문자 그대로 적용한다(첫 사건이 아닌 현재 선택 재선택은 남는다. §3의 sX 규칙 참고).
  - L≥3은 G2S 8행만 둔다. 그 밖은 미검증이다.

## 3. 시험 쪽 추상 모델(oracle)

시험에 독립적으로 작성한다. `_render_scope`를 호출하거나 그 식을 복사하지 않는다. 제품 상수·문구는 import하지 않고 손 리터럴로 적는다.

**kind별 상태:** sel∈{A, B, N}, pend, origin, scope∈{S, L}, cache(문맥 또는 None), desired(요청된 문맥), err(code 또는 None).

| 사건 | 상태 변화 | 사건 직후 status |
| --- | --- | --- |
| sX | prev = (pend ? origin : sel). changed = (X ≠ prev). changed이면 cache=None, scope=S, err=None, 이전 세대 응답 무시. 그 뒤 sel=X, pend=0, desired=(X, scope) | changed이면 CHECKING. 아니면 pend였을 때만 다시 렌더한다: err ? ERROR : (cache ? FACT(cache) : CHECKING). pend가 아니었고 changed도 아니면 status는 그대로다(BASE와 같음) |
| P | pend가 아니면 origin=sel. sel=N, pend=1. 요청 없음 | PENDING |
| T(그 kind) | scope 반전, cache=None, err=None, nonce 교체, desired=현재 문맥(pend면 pending 문맥) | pend ? PENDING : CHECKING |
| D(summary만, G2B) | 데이터 종류 전환. 나머지는 T와 같다(scope는 그대로) | T와 같다 |
| R(settle 1회) | desired가 있으면 cache=desired | err ? ERROR : (pend ? PENDING : FACT(cache)) |

**FACT(문맥):**
- F1(SESSION(A) active만): 문맥이 (A, S)일 때만 ACTIVE다.
- F2(LIBRARY active만): scope가 L이면 ACTIVE다(sel N 포함).
- 그 밖과 pending 문맥은 NONE이다.

**잔여 경로(GD-04 B 기각에 따른 알려진 동작):**
- 경로: pending 중 T 뒤 R이 오면 pending 문맥 view가 cache된다. 그 뒤 같은 선택(origin)으로 돌아오면 다음 R까지 FACT(cache) = NONE이 보인다.
- 모델은 cache의 문맥을 따로 추적하므로 이 경로의 기대를 그대로 낸다.
- G2S 8행에 이 경로가 있는지는 시험이 모델로 계산해 report에 적는다.

**단어표(손 리터럴):**
- CHECKING: "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함.
- PENDING: 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다".
- ACTIVE: "동의 활성" 포함.
- NONE: "동의 없음" 포함, "동의 활성" 미포함.
- ERROR: code 정확 일치.

**scope_info(G2A·G2S):**
- pend이면 "선택 갱신 중"을 포함한다.
- 아니고 cache가 없으면 " / 동의 정보 확인 중"으로 끝난다.
- cache가 있고 FACT가 ACTIVE이면 " / 만료 "를 포함한다.

**allow 활성:** not pend이고, cache가 있고, (scope L 또는 sel≠N)일 때다.

**관측 시점:** 시작 상태를 settle한 뒤, 매 사건 직후(이벤트 루프 없이), 마지막에 settle한 뒤. 사건에는 `privacy_click`을 쓰지 않는다(클릭 전 settle이 응답 전 관측을 없애기 때문이다).

## 4. 가족별 입력과 기대

- **G2A(168):** kind{stt, summary} × fact{F1, F2} × 시작{N0, A1} × 사건열 21. 시작 N0은 panel 그대로(선택 없음)이고, A1은 `select_session("A")` 뒤 settle한 상태다. fact는 `seed()`로 만든다(F1 = SESSION(A), F2 = LIBRARY). 매 사건 뒤 status·scope_info·allow를 모델과 대조한다.
- **G2B(90):** 오류{E1, E2, E3} × 순서{ERCR, ECR} × 문맥 사건(stt 7, summary 8).
  - **오류**
    - E1: N0·S에서 `_action(k, "grant")`를 부르면 동기 CONSENT_REQUIRED가 난다.
    - E2: A1에서 `_action(k, "settle")`이면 worker 응답 SETTLEMENT_CONFIRMATION_REQUIRED가 온다.
    - E3: A1에서 key save를 하면 VAULT_WRITE_FAILED가 key lane으로 온다(쓰기 실패 backend).
  - **순서**
    - ERCR: 오류가 status에 선 뒤 R, Cx, R 순서다.
    - ECR: 동작 직후(응답 전) Cx, 그다음 R 순서다.
  - **기대(계약 r4 a.3 G2B 표)**

    | 문맥 사건 Cx | 기대 |
    | --- | --- |
    | 세대 변경(sA·sB·sN) | 오류가 지워지고 CHECKING, 응답 뒤 FACT |
    | T·D | 오류가 지워지고 응답 전 CHECKING. ECR의 E2·E3는 늦은 응답이 버려진다(GD-23 A, 6행) |
    | 같은 선택 재선택·P→origin | 유지 |
    | cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
    | refresh | 기준선: `_action`이 지움. 응답 뒤 FACT |

  - **ECR의 E2·E3 × sB·sN:** 세대 변경 뒤 응답이 버려진다. 이 행들은 C-G3 검출에는 약하다(계약 r4 MG3 주의).
- **G2C(10):** view 상태{locked, unavailable, deletedS, deletedL, tmpjournal} × kind. A1에서 다른 세션 C를 선택한 뒤 응답 전과 응답 뒤를 관측한다. 응답 뒤 기대는 순서대로 다음과 같다.
  - locked: CHECKING
  - unavailable: "전송 불가" 포함
  - deletedS: "삭제 진행 중 — 전송 불가"
  - deletedL: LIBRARY 사실
  - tmpjournal: CHECKING
- **G2S(8):** kind 2 × seed{101, 202, 303, 404}. 길이 8이고, G2A와 같은 모델·관측이다.

## 5. fixture와 영수증 전제

- **fixture:** 행마다 새 panel을 쓴다. `tests/ui/test_consent_scope_ui.py`의 `panel()` contextmanager와 `seed()`를 import한다.
- **helper:** `tests/ui/test_secret_lifetime_ui.py`의 `settle_privacy`·`privacy_action`·`close_privacy`를 import한다. 기존 시험 파일은 고치지 않는다.
- **영수증 전제(RV-02):** 단위 a는 Library를 부르지 않는다. 동의 패널의 deleted·checking 판정은 ConsentStore가 security DB와 journal 폴더를 직접 본다. 그래서 삭제 이력 영수증 전제는 걸리지 않는다(계약 r4 §2.1 1항).

## 6. 변이(계약 r4 a.4)

- **필수 6**
  - MG1: `select_session`의 status 갱신 제거
  - MG2: `selection_pending`의 status 갱신 제거
  - MG3: 세대 변경 때 `_status_errors`를 지우지 않음
  - MG4: T·D 때 `_views.pop` 생략
  - MG6: 새 status 쓰기가 오류 우선을 무시
  - MG7: T가 `_changed`를 호출
- **선택**
  - MG5: 동일 재선택(P→origin)에서도 오류를 지움
  - MG8: CHECKING 문구에 "전송 불가"를 붙임
  - MG9: T·D nonce 교체 제거(GD-22b 판정 대기, 검출 행은 G2B E2·E3 × ECR × T·D 6행)
- **방법:** 소유 사본에서 단일 span으로 한 번에 하나씩 적용한다. 정상 대조 PASS를 먼저 확인한다. import·수집 오류·timeout은 INVALID다. 기록은 소스 hash, 실패 node, case ID다.

## 7. 작성자 게이트

1. 신규 276행을 BASE와 후보에서 실행한다(LF·CRLF). BASE FAIL인 행은 후보에서 PASS여야 한다. BASE에서도 PASS인 행은 회귀 방지 행으로 따로 센다.
2. 필수 변이 6(+선택)을 돌린다.
3. 정적 3종: ruff check, ruff format --check, mypy(`src/recoryn scripts packaging`).
4. PrivacyPanel을 쓰는 관련 tests/ui 모듈을 LF·CRLF로 돌린다. 1000개 이상 모듈은 HEAVY 요청이다.
5. 새 모듈은 60초 이하를 목표로 한다. 동시 시험 프로세스는 2개 이하다.

## 8. 미검증·한계

- L≥3 사건열 전수, 실제 GUI 클릭, Windows 실장비는 다루지 않는다.
- `_on_work_ready` view 분기(오류 우선)는 BASE 그대로 둔다. pending 중 오류가 있는 상태에서 view 응답이 오면 오류 code가 보인다. 이 경로는 분모 밖이다.
