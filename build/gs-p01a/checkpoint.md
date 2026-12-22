# CHECKPOINT — GS-P01a 동의 패널 status(root r15) / rcy-claude-pa(w5:pA), 작성자

- **멈춘 시각:** 2026-12-23. root 긴급 지시(공유 계정 주간 한도 97%, 12-25 15:00 KST 초기화)로 안전한 지점에서 멈췄다.
- **현재 단계:** 조사와 설계까지 끝났고, 산출물 작성 전이다.
  - `build/gs-p01a/`에는 이 파일만 있다. case-space, candidate, 시험, report는 아직 없다.
- **실행 상태:**
  - 실행 중인 하위 에이전트, 시험, 무거운 실행은 0이다.
  - 이 배정에서 시험 실행은 0이다.
  - 공유 src/tests/docs, Git, 메모리 쓰기는 0이다.
- **직전 배정(완료):** GS-P01-OBS1-FIX-REVIEW-R1. `build/gs-p01-obs1-fix/review-pa-r1/report.md`(`8b2d7229…`, CHANGES_REQUESTED S2 2 / S3 3). 작성자 p8의 r2가 오면 root가 재확인을 다시 맡긴다.

## 1. 입력(읽은 것, hash)

| 입력 | sha256 |
|---|---|
| 계약 r2 `build/gs-p01-contract/r2/contract.md` | `597cc36d…` |
| 계약 r2 `r2/cases.md` | `ece0b701…` |
| 계약 r3 초안(p9 작성 중, 보고 전) `r3/contract.md` | `4b689173…` |
| 계약 r3 초안 `r3/cases.md` | `a5528e8b…` |
| `decisions-r1.json` | `512c4d51…` |
| `decisions-r2.json` | `cc12dc1f…` |
| 조사 `build/gs-p01-contract/research/g02b.md`(MG1~MG8 정의 원문, 324-339행) | `e709bdc6…` |
| BASE `git show 4d7b297:src/recoryn/ui/privacy.py`(LF) | `186e3cf71c84031a35c959224dc5e0d162b2a6ab0b1c8a5b0c0ae5eae3e07e02` |

- **BASE 동일성:** privacy.py는 4d7b297·fb6c500·cf1e561에서 같다. QTIMER는 privacy.py를 바꾸지 않았다.
- **작업 트리:** 작업 트리 파일은 CRLF만 다르다. 후보는 반드시 `git show`로 받은 LF에서 만든다.
- **줄 번호:** 계약에 적힌 privacy.py 줄 번호는 BASE와 맞는다.

## 2. 해석 차이(보고서에 적을 것, root 확인 필요)

1. **분모.** 배정문은 "L=2, 238행 권고"라고 했다. 그러나 238은 r1 수치다. r2와 r3 초안은 **276**(G2A 168, G2B 90, G2C 10, G2S 8)이다. 차이 +38은 root 판정 GD-03 조건(E3 30행)과 GD-06 조건(G2S 8행)에서 나왔다. 그래서 276으로 진행한다.
2. **파일 이름.**
   - 배정문의 이름: `tests/ui/test_gsp01_consent_status_ui.py`(이 이름은 "또는 계약이 정한 위치"를 허용했다), `docs/testing/gs-p01-gui-status-cases.md`의 G02B 절.
   - 계약 r2·r3의 이름: `tests/ui/test_gsp01a_consent_status_ui.py`, `docs/testing/gs-p01a-consent-status-cases.md`. 단위별 문서는 root 판정 GD-21의 결과다.
   - 계약 이름으로 진행하고, 보고서에 적어 root 확인을 받는다.
3. **RV-02 영수증 전제.** r3 초안 78행은 단위 a가 Library를 부르지 않으므로 전제가 걸리지 않는다고 적었다. 동의 패널의 deleted·checking 판정은 ConsentStore가 security DB와 journal을 직접 보기 때문이다. 직접 확인했다(`consent.py:515-575`, `scope_view`). fixture 범위는 "행마다 새 panel(`panel()` contextmanager)"로 문서에 적는다.
4. **GD-23 A.** r3 초안 C-G3b에 따른다. T·D에서 그 kind의 `_command_nonces`를 새 uuid로 바꾸고, `_changed`·`invalidate_kind`는 부르지 않는다. 제안 응답의 commit 직전 nonce 재검사(`:1565-1570`)도 이 교체로 이전 문맥을 버린다. 변이 MG9(T·D nonce 교체 제거)는 선택이고, G2B E2·E3 × ECR × T·D 6행이 검출해야 한다.

## 3. 설계(구현 계획, privacy.py만)

1. **pending 문구 상수.** `_render_scope`의 pending 문구 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)를 모듈 상수로 빼고, `selection_pending`과 같이 쓴다.
2. **`select_session`(`:1026-1039`).** `was_pending = self._selection_pending`를 기억한다.
   - `changed`이면 `self._status_errors.clear()`(모든 kind, C-G3·GD-03 조건)를 한다.
   - loop 안에서 `rendered = self._show_scope(kind)`를 받는다.
   - `changed or was_pending`일 때만 `control.status.setText(self._status_errors.get(kind) or rendered)`를 쓴다.
   - pending이 아닌 같은 선택 재호출은 status를 건드리지 않는다(BASE와 같음). 동작 대기 문구가 cached FACT로 덮이지 않게 하려는 것이다.
3. **`selection_pending`(`:1041-1050`).** 각 kind status에 pending 문구를 쓴다(C-G2). scope_info "선택 갱신 중 — 전송 불가"는 유지한다.
4. **새 `_scope_changed(kind)`.** 범위 콤보(`:911`)와 데이터 종류 콤보(`:912-914`)의 연결을 `_show_scope`에서 이것으로 바꾼다.
   - nonce를 교체한다(GD-23 A).
   - `_status_errors.pop(kind)`(C-G3), `_views.pop(kind)`(C-G4·GD-04 A)을 한다.
   - `status.setText(self._show_scope(kind))`를 쓴다. pending이면 pending 문구, 아니면 CHECKING이 된다.
   - `_changed`·`invalidate_kind`·`_fact_epochs`는 건드리지 않는다(C-G5).
5. **바꾸지 않는 것.**
   - `_on_work_ready` view 분기(`:1544`, errors 우선)는 BASE 그대로 둔다. 그래서 pending 중 오류가 있는 상태에서 view 응답이 오면 오류 code가 보인다. 이 경로는 분모 밖이고 보고서에 적는다.
   - `_retry_scope_views`와 `_action`(refresh가 오류를 지우는 기준선)도 그대로 둔다.
6. **구현 전 확인할 것.**
   - (a) `__init__`에서 콤보를 연결한 뒤 index를 바꾸는지 확인한다. 바꾼다면 init 때 `_scope_changed`가 돌아 status 초기 문구(`:736` "기본 거부 — 아직 전송을 허용하지 않았습니다")가 바뀐다. 기존 시험 영향을 본다.
   - (b) `invalidate_kind`(`:305`)와 `revoke_pending`(`:312`)이 철회하는 범위를 확인한다. 패널이 만든 grant(`backend.granted`)만인지 본다. seed grant로 MG7을 검출할 수 있는지가 여기에 달렸다. 안 되면 MG7은 T 직후 status("설정 변경 — …" ≠ CHECKING)로 죽인다.
   - (c) 데이터 종류 콤보 항목(`:688-694`)을 확인한다. stt는 audio 하나라 D가 summary만인지 본다.
   - (d) settle 오류 경로를 확인한다. `SETTLEMENT_CONFIRMATION_REQUIRED`는 `:448`(commit)과 `:287`에 있다. E2가 proposal → commit의 두 hop인지 본다.

## 4. 시험 추상 모델(oracle, 시험 쪽에 독립 작성. `_render_scope`를 호출하거나 식을 복사하지 않는다)

- **kind별 상태:** sel∈{A,B,N}, pend, origin, scope∈{S,L}, cache(문맥 또는 None), desired(요청된 문맥 또는 None), err.
- **sX.** prev = pend ? origin : sel이고, changed = X≠prev다.
  - changed이면 cache=None, scope=S, err=∅, 이전 세대 응답은 버린다.
  - sel=X, pend=0, desired=(X, scope)이다.
  - status: changed이면 CHECKING, 아니면(pend→origin) err ? ERROR : (cache ? FACT(cache) : CHECKING)이다.
- **P.** pend가 아니면 origin=sel로 둔다. sel=None, pend=1이고 status는 PENDING이다. 요청은 없다.
- **T(그 kind).** scope를 반전하고 cache=None, err=∅, nonce를 교체하고 desired=현재 문맥으로 둔다. pending이면 desired는 pending 문맥(scope None)이다. status는 pend ? PENDING : CHECKING이다.
- **R(settle_privacy 1회).** desired가 있으면 cache=desired가 된다. status는 view 응답 규칙(err 우선, pend면 PENDING 문구)을 따른다.
- **FACT.**
  - F1(SESSION(A) active만): ACTIVE iff scope=S이고 sel=A다.
  - F2(LIBRARY active만): ACTIVE iff scope=L이다(sel N 포함).
  - 그 밖과 pending 문맥 cache는 NONE이다.
- **잔여 경로(GD-04 B 기각에 따른 알려진 한계).** pending 중 T 뒤 R이 오면 pending 문맥 view가 cache된다. 그 뒤 origin으로 돌아오면 다음 R까지 NONE이 보인다.
  - L=2 G2A에서는 생기지 않는다.
  - **G2S 8개 seed 사건열에 이 경로가 있는지 먼저 계산한다**(r2/r3 `work/case_ids_r*.py`의 seed 규칙 그대로).
  - 있으면 모델은 cache 문맥 기준으로 기대하고, 해당 행을 문서에 명시한다.
- **단어표.**
  - CHECKING: "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함.
  - PENDING: 정확 일치.
  - ACTIVE: "동의 활성" 포함.
  - NONE: "동의 없음" 포함.
  - ERROR: code 정확 일치.
  - ACTION_PENDING: `:1732` 또는 `:1716` 문구 정확 일치.
- **scope_info.**
  - pend이면 "선택 갱신 중" 포함.
  - cache None이면 " / 동의 정보 확인 중"으로 끝난다.
  - cache 있고 FACT ACTIVE이면 " / 만료 " 포함.
- **allow 활성.** not pend이고 cache가 있고 (scope L 또는 sel≠N)일 때다.
- **관측 시점.** 매 사건 직후, 이벤트 루프 없이 관측한다. 사건에는 `privacy_click`을 쓰지 않는다.

## 5. fixture 방법(기존 helper)

- **panel.** `tests/ui/test_consent_scope_ui.py`의 `panel(tmp_path, kind, clock=…)`, `seed()`, `linked_selection()`을 쓴다.
- **helper.** `tests/ui/test_secret_lifetime_ui.py`의 `settle_privacy`, `spin_privacy`, `privacy_action`, `close_privacy`를 쓴다.
- **시작 상태.** N0은 panel 그대로(선택 없음, settled)다. A1은 `select_session("A")` 뒤 settle이다.
- **G2B 오류.**
  - E1: N0·S에서 `_action(k, "grant")`를 부르면 동기 CONSENT_REQUIRED가 난다.
  - E2: A1에서 `_action(k, "settle")`. 미확인 상태라 worker 응답 SETTLEMENT_CONFIRMATION_REQUIRED가 온다.
  - E3: A1에서 key save. `tests/ui/test_privacy_ui.py:233-237` 방식으로 backend write를 실패시키면 VAULT_WRITE_FAILED가 key lane으로 온다. panel()의 Backend.write는 AssertionError를 내므로 별도 backend가 필요하다.
  - cfg: 실제 signal(예: `max_output.setValue`)로 `_changed`를 부른다. refresh: `_action(k, "refresh")`.
- **G2C.** A1에서 다른 세션 C를 선택한 뒤 응답 전과 응답 뒤를 본다.
  - locked: `consents.coordinator.lock`을 thread가 쥔다(G02B-CHECKING 선례 `:1096-1120`). 응답 뒤 CHECKING.
  - unavailable: 시계를 생성 시각보다 뒤로 돌린다(`consent.py:541`, `_last_clock`). "전송 불가" 포함.
  - deletedS: `consents.revoke_session("C")`. "삭제 진행 중 — 전송 불가".
  - deletedL: 위 + T(L)와 LIBRARY grant. LIBRARY 사실.
  - tmpjournal: `tmp_path/"deletion-journal/.tmp-x"`. CHECKING.

## 6. 재개 순서

1. 메모리를 확인한다(RAM 8 GB 이상, 커밋 여유 3 GB 이상). r3가 나왔는지 확인하고, 나왔으면 §2와 대조한다.
2. §3-6의 (a)~(d)를 정적으로 확인한다. G2S 8 사건열과 잔여 경로 여부를 계산한다(산술만, `work/`).
3. `build/gs-p01a/case-space.md`를 **코드보다 먼저** 쓴다. 276행 유일 ID(r2/r3 규칙 그대로 `GSP01A-G2A-…`), 분모 assert, 모델, 제외, 변이 계획(필수 MG1·2·3·4·6·7, 선택 MG5·8·9)을 넣는다.
4. `build/gs-p01a/candidate/src/recoryn/ui/privacy.py`를 BASE LF에서 만들고 §3을 적용한다.
5. `candidate/tests/ui/test_gsp01a_consent_status_ui.py`와 `candidate/docs/testing/gs-p01a-consent-status-cases.md`를 쓴다.
6. 게이트:
   - 신규 행 BASE FAIL → 후보 PASS(LF·CRLF)
   - 변이 필수 6(+선택)
   - ruff·format·mypy(`src/recoryn scripts packaging`)
   - 관련 tests/ui 모듈 LF·CRLF. PrivacyPanel을 쓰는 모듈은 grep으로 정한다(consent_scope 292, privacy 18, secret_lifetime 등). 1000개 이상 모듈(`test_basis_a11y_ui` 1254)은 HEAVY 요청이다.
   - 모듈 60초 예산
7. `report.md`의 첫 줄은 REVIEW_READY 또는 BLOCKED다.

## 7. 주의

- **도구 함정:** `Path.write_text`는 Windows에서 CRLF를 쓰므로 `write_bytes`를 쓴다. CR 검사는 Python으로 한다. heredoc의 역슬래시를 조심한다.
- **실행 운영:** 백그라운드 셸로 시험을 돌리지 않는다. 동시 시험 프로세스는 2개, 하위 에이전트는 2개 이하다. 끝난 사본 tree와 pytest-temp는 지우고 증거만 남긴다.
- **사본 TEMP:** `C:/Users/gangd/AppData/Local/Temp/rcy-pa-gsp01a/<label>`. 실행기는 `build/gs-p01-obs1-fix/review-pa-r1/extra-mutants/run_extra.py` 형식을 고쳐 쓸 수 있다.
- **미추적 보류 4건**(docs/reviews 2, docs/testing 2)은 건드리지 않는다.
