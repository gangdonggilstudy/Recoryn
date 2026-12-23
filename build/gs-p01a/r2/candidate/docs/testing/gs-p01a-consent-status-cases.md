# GS-P01a 동의 패널 status의 경우의 수

상태: **r2, 작성자 게이트 통과·root 비작성자 검토 R1 반영**. 2026-12-23, 작성 rcy-claude-p9(w5:p9, root 배정 r18 (2)·r30). 초안은 같은 세션의 하위 에이전트가 입력을 옮겨 정리했다. 입력끼리 다른 곳과 그 처리는 §10.1에 있다. 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 검토는 인간 전문가나 실장비 검증을 대체하지 않는다(D06). 276행은 모두 실행했다(실행 집합 E = Ω = 276, 결과는 §9).

- **단위:** GS-P01a(G02B-01 ①~④).
- **BASE:** main `4d7b297`. `src/recoryn/ui/privacy.py` LF sha256 `186e3cf71c84031a35c959224dc5e0d162b2a6ab0b1c8a5b0c0ae5eae3e07e02`, 1752줄. privacy.py는 `fb6c500`·`cf1e561`에서도 같다(PRIV-QTIMER-S3는 privacy.py를 바꾸지 않았다).
- **변경 파일(계약 r4 §3 + root 판정):** `src/recoryn/ui/privacy.py`, 새 `tests/ui/test_gsp01a_consent_status_ui.py`, `tests/ui/test_secret_lifetime_ui.py`(869행 한 줄 + node 하나, §1 범위), 이 문서.
- **작성 경과:** 조사·설계 앞부분은 rcy-claude-pa(w5:pA)가 했다(`build/gs-p01a/checkpoint.md`). 그 뒤 case-space, 후보, 시험, 이 문서, 게이트는 p9가 이어받았다(`build/gs-p01a/p9/takeover-notes.md`).

입력(sha256 앞 8자리):

| 입력 | 경로 | sha256 | 쓴 곳 |
| --- | --- | --- | --- |
| 코드 전 경우의 수 | `build/gs-p01a/case-space.md` | `cf128cc1…`(봉인 `work/case-space-seal.txt`, 2026-12-23T00:47:01Z와 같음) | §4~§8 본문 |
| 계약 r4 | `build/gs-p01-contract/r4/contract.md` | `cc36dc48…` | 단위 a a.1(§3.1), a.2(§2.1) |
| 경우의 수 r4 | `build/gs-p01-contract/r4/cases.md` | `4df90e70…` | 단위 a a.3(§4·§6), a.4(§4.5·§8) |
| r1 경우의 수 초안 | `build/gs-p01-contract/cases-draft.md` | `9db1d73a…` | §3.1의 사건 알파벳과 X1~X4 근거(계약 r4 cases §0이 함께 옮기라고 한 정의) |
| r1 계약 초안 | `build/gs-p01-contract/contract-draft.md` | `2cf88689…` | GD-01~GD-07의 선택지와 권고(§2.2) |
| root 판정 R1 | `build/gs-p01-contract/decisions-r1.json` | `512c4d51…` | GD-01~GD-07 권고 채택, F1 |
| root 판정 R2 | `build/gs-p01-contract/decisions-r2.json` | `cc12dc1f…` | GD-23 A |
| 후보 diff | `build/gs-p01a/work/privacy.diff` | `60da3d3f…` | §3.2 |
| 이어받기 메모 | `build/gs-p01a/p9/takeover-notes.md` | `dda65c1f…` | §3.1 정적 확인 (a)~(d) |
| root 비작성자 검토 R1 | `build/gs-p01a/review-root-r1/report.md` | `38cc4cee…` | §1 범위, §2.1 C-G2 명시 예외, §6.2, §7, §9, §10.1 (3) |
| root 판정(GS-P01a R2) | `build/gs-p01a/decisions-r2.json` | (판정 원문) | GPA-R1-01~04, RM-5 |

## 1. 목적·범위·비목표

**목적.** 동의 패널(`PrivacyPanel`)의 status가 현재 선택·범위 문맥의 사실과 어긋나는 G02B-01의 네 경우를 닫는다. 근거 사실은 §3.1(계약 a.1)이다.

| 번호 | BASE의 결함 | 결정 | 계약 |
| --- | --- | --- | --- |
| ① | 선택이 바뀌어도 view 응답 전까지 status가 이전 문맥의 문구로 남는다(`select_session`이 `_show_scope` 반환값을 버림) | GD-01 | C-G1 |
| ② | selection_pending 중 status가 바뀌지 않는다(scope_info만 바뀜) | GD-02 | C-G2 |
| ③ | `_status_errors`가 선택·범위가 바뀌어도 남는다(`_changed`·`_action`에서만 지워짐) | GD-03 | C-G3 |
| ④ | 범위·데이터 종류 콤보 변경이 캐시를 지우지 않아, 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다 | GD-04 | C-G4 |

GD-23 A(C-G3b)는 ③·④의 같은 문맥 전환에서 이전 문맥의 늦은 명령 응답까지 버리게 한다.

**범위.**

- 제품 파일은 `src/recoryn/ui/privacy.py` 하나다.
- `src/recoryn/ui/main.py`는 바꾸지 않는다. main.py 직렬(OBS1-FIX → GS-P01b → GS-P01c)과 독립이다(GD-21).
- privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다(eval R6).
- 시험은 새 파일 하나와 기존 시험 파일 `tests/ui/test_secret_lifetime_ui.py`의 두 곳이다. 869행 단언 한 줄을 바꾸고(root 판정 ①, 2026-12-23), node 하나를 더한다(root 판정 GPA-R1-01 (a)).
  - 바뀐 내용: `assert panel._views["stt"] is previous_view` → `assert "stt" not in panel._views`
  - 이유: 원래 단언은 "범위 콤보를 바꿔도 캐시 view가 그대로"라는 BASE 동작을 고정했다. 이 동작은 GD-04 A(C-G4, T·D 때 캐시 무효화)가 의도적으로 바꾸는 것이다.
  - **판별력 손실과 보완(GPA-R1-01).**
    - 그 시험의 목적은 다음과 같다. 다른 kind가 CHECKING인 동안 다시 요청이 거부된 view를 settle helper가 완료로 세지 못하게 하는 것이다.
    - 이 목적은 낡은 캐시 view가 남아 있는 모양에서만 판별된다. PRIVR-01 계열 helper는 "캐시 있음 + 보낸 intent = 원하는 intent"를 완료로 센다.
    - GD-04 A는 범위 변경 때 캐시를 지운다. 그래서 바뀐 줄 아래에서는 이 모양이 사라진다. 후보판의 그 node는 attempt1b를 놓친다(root 검토 R1 §1 표, §9).
    - 869 node는 범위 변경 뒤 캐시 무효화(C-G4)의 회귀로 그대로 둔다.
    - 판별은 새 node `test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view`가 맡는다. 같은 준비에서 구동만 같은 intent 재요청(`_action("stt", "refresh")`)으로 바꿔 낡은 캐시 모양을 남긴다(검토 변형 `test_rv869_refresh.py` `121c1c2c…`와 같은 구동).
    - 새 node는 BASE판·후보판 모두에서 attempt1·attempt1b를 고정 단언 `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW`로 잡는다(§9).
  - 바뀐 줄은 BASE에서 FAIL하고 후보에서 PASS한다(§9).

**비목표.**

- G02B ⑤⑥⑦: 설정 변경 뒤 scope_info의 이전 만료 잔류, 확인 창 거부 뒤 "확인 중 · 아직 완료되지 않았습니다" 잔류, 확인 창 중 선택 변경 뒤 재조회 누락. GD-05에 따라 별도 S3 관찰(OBS-5)이며 미재현이다.
- refresh가 오류를 지우는 동작은 기준선으로 둔다(F1). 유지로 바꾸려면 `_action`을 바꿔야 하는데 이 단위는 그렇게 하지 않는다.
- `_on_work_ready`의 view 분기(오류 우선)는 BASE 그대로 둔다(§10.2).
- 캐시를 intent에 묶는 방식(GD-04 B)은 택하지 않았다. 남는 경로는 §5.4에 적었다.
- L≥3 사건열 전수는 하지 않는다(§4.6).

## 2. 요구와 root 판정 근거

### 2.1 계약 r4 a.2(문구 그대로)

행 번호는 계약 인용 그대로이며 fb6c500 기준이다. privacy.py는 4d7b297과 같으므로 BASE 행과 같다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 지우는 대상은 선택 의존 code(CONSENT_REQUIRED)와 선택 무관 code(SETTLEMENT_CONFIRMATION_REQUIRED, key 저장 VAULT_WRITE_FAILED)를 가리지 않는다(eval GD-03 조건). 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py:237`·GS05 회귀) |
| C-G3b | **GD-23 A(root 판정).** 범위·데이터 종류 콤보 변경(T·D)에서 그 kind의 명령 nonce를 새 값으로 바꾼다(`_changed` `:1175`와 같은 형태). 다만 `_changed`·`invalidate_kind`는 부르지 않는다(C-G5). 그래서 T·D 전에 보낸 명령의 응답(오류·제안·commit 결과)은 `:1546-1550`(제안은 `:1565-1570`) 검사에서 버려진다(I7) | T·D 뒤 도착한 이전 문맥 응답의 적용 0: `_status_errors[kind]` 없음, status에 그 code 없음, 그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0. 응답 전 status는 CHECKING(C-G4)이고, view 응답 뒤에는 새 문맥의 FACT다 |
| C-G4 | 범위·데이터 종류 콤보가 바뀌면 그 kind의 캐시 view를 무효화한다(`_views.pop`) | 응답 전 status CHECKING, scope_info에 " / 만료 " 없음. 응답 뒤 새 문맥 사실 |
| C-G5 | 위 변경은 `_changed`·`invalidate_kind`를 호출하지 않는다 | grant가 철회되지 않는다(`_changed`→`invalidate_kind` `:1178`→다음 `read_view`의 `revoke_pending` `:350`) |
| C-G6 | 유지 | CHECKING에 "전송 불가" 없음(G02B-CHECKING), 이전 세대·nonce 응답 무시(I7), fixed_session 실행 준비 불변(I1), pending·응답 전 allow/revoke 비활성 |

계약 a.2의 덧붙임도 그대로 옮긴다. refresh는 HEAD와 같이 오류를 지운다(기준선). r1 초안의 "refresh 뒤 오류 유지" 기대는 HEAD와 반대였으므로 고쳤다(F1). 유지로 바꾸려면 `_action`을 바꿔야 하는데, 이 단위는 그렇게 하지 않는다.

**C-G2의 명시 예외(root 판정 GPA-R1-02).** 위 표는 계약 문구 그대로라 예외를 이 문단에 따로 적는다. 계약 문구는 다음 계약 판에서 고친다.
- pending 중 같은 문맥 오류(`_status_errors[kind]`)가 남아 있을 때 view 응답이 도착하면, status는 PENDING이 아니라 그 오류 code다.
- 이는 `_on_work_ready` view 분기의 오류 우선(후보 `privacy.py:1570`, BASE와 같음)이다. C-G3의 "같은 문맥 오류는 응답 뒤에도 유지"와 같은 규칙이다.
- pending 중 allow·revoke는 비활성이므로 권한 영향은 0이다. 제품 변경은 없다.

### 2.2 root 판정

`decisions-r1.json`은 GD-01~GD-07을 `adopt_draft_recommendation`에 넣었다. 권고 내용은 r1 계약 초안 §3.1 결정 표이고, 조건은 계약 r4 §1 판정 반영표다. GD-23은 `decisions-r2.json`이 A로 정했다.

| 판정 | 기록 | 채택한 선택 | 이 단위의 반영 |
| --- | --- | --- | --- |
| GD-01 | R1 권고 채택 | A: 선택이 바뀌면 응답 전 즉시 CHECKING | C-G1 |
| GD-02 | R1 권고 채택 | A(ii): `:1076` 기존 문구. A(i) "선택 갱신 중 — 전송 불가"는 fixed_session 전송이 계속되는 G02B-GAP 의미와 어긋날 수 있어 택하지 않았다 | C-G2 |
| GD-03 | R1 권고 채택(조건) | A(세대 변경 때 전부 지움) + 범위·데이터 종류 변경 때도 지움 + 같은 선택 재선택은 유지. 조건: key 저장 오류도 지운다 | C-G3, G2B의 E3 30행 |
| GD-04 | R1 권고 채택 | A: 범위·데이터 종류 변경 때 캐시 무효화. B(캐시를 intent에 묶음)는 pending 경로까지 막지만 변경이 크다 | C-G4, 잔여 경로 §5.4 |
| GD-05 | R1 권고 채택 | ⑤⑥⑦은 별도 S3 관찰(미재현) | §1 비목표 |
| GD-06 | R1 권고 채택(조건) | L=2, 새 시험 파일. 조건: L≥3 미검증 명시 + 고정 seed 상태열 8행 | G2A 168, G2S 8, §4.6 |
| GD-07 | R1 권고 채택 | 동작 대기 문구("확인 중 · 아직 완료되지 않았습니다" 등)를 ACTION_PENDING 별도 범주로 둔다(CHECKING 단어표와 구별) | §5.5, §10.1 (2) |
| GD-23 | R2 판정 A | 범위·데이터 종류 변경 때 요청 nonce를 바꿔 이전 문맥의 응답을 무시한다(I7과 일관). G2B E2·E3 × E/Cx/R × T/D oracle을 닫는다 | C-G3b, G2B 6행(§6.2) |
| GD-22b | 판정 대기(r4 새) | MG9(T·D nonce 교체 제거)를 필수로 올릴지 | §8.2 |
| F1 | R1 구현 전 수정 | r1 G2B의 refresh 뒤 오류 유지 기대가 `privacy.py:1682`와 반대였다 | refresh는 기준선(지움) |

분모 변화: r1 권고 238행에서 GD-03 조건(E3 30행)과 GD-06 조건(G2S 8행)을 더해 276행이다(계약 r4 cases §0, "a(+38)").

## 3. 현재 사실과 후보 변경

### 3.1 BASE 사실

**계약 a.1(행은 fb6c500 기준. privacy.py는 cf1e561·4d7b297에서도 같음).**

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`), `_retry_scope_views`(`:1052-1054`), 범위·데이터 종류 콤보(`:911-914`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾼다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)이고, pending 중 view 응답이 오면 HEAD도 이미 이 문구를 status에 쓴다(`:1543-1544`).
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 모든 동작 시작 `_action`(`:1682`)에서 지워진다. refresh 버튼도 `_action(k, "refresh")`(`:893-895`)라서 오류를 지운다. `_refresh`(`:1514`)는 호출처가 0이다(eval F1).
- 오류를 세우는 곳은 명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다), 자원 오류(`:1584`), 동기 오류(`:1734`)다. 키 저장 오류 `VAULT_WRITE_FAILED`도 `:1555`로 들어온다(`tests/ui/test_privacy_ui.py:233-237`).
- 명령 응답은 선택 세대와 명령 nonce가 맞을 때만 적용된다(`:1546-1550`). 제안(proposal) 응답은 확인 대화상자 뒤 commit 직전에 nonce를 한 번 더 본다(`:1565-1570`). 범위·데이터 종류 콤보 변경은 세대도 nonce도 바꾸지 않는다. nonce를 바꾸는 곳은 동작 시작 `_action`(`:1681`)과 설정 변경 `_changed`(`:1175`)다.
- **④(r1 새 관찰).** 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 그래서 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다. 재감사 probe 기록 `g02b01_library_{stt,summary}.immediate`에서 확인했다.

**정적 확인 (a)~(d)(이어받기 메모, BASE 행).**

- **(a) 생성자와 콤보 index.** 생성자는 콤보를 연결한 뒤 `_show_scope(kind)`를 직접 부른다(922행). 콤보 index는 바꾸지 않는다. 다만 `select_session`이 changed일 때 `control.scope.setCurrentIndex(0)`을 부른다(1037행).
  - scope 콤보에 새 `_scope_changed`를 연결하면, 범위가 L에서 S로 돌아갈 때 그것도 호출된다(index가 실제로 바뀔 때만).
  - 그 경우에도 세대가 이미 바뀌었으므로 nonce 교체·오류·캐시 제거는 무해하다.
  - 다만 `select_session`이 쓰는 status와 순서가 겹친다. 설계에서 status는 `select_session`이 마지막에 쓰게 한다.
- **(b) 철회 범위.** `invalidate_kind`(305~310행)는 plan 무효화와 revision 증가만 한다. `revoke_pending`(312~330행)은 패널이 만든 grant(`self.granted[kind]`)만 철회한다. 그래서 seed grant로는 MG7(T가 `_changed` 호출)을 grant 유무로 검출할 수 없다. MG7은 T 직후 status("설정 변경 — …" ≠ CHECKING)로 검출한다(§8.1, §10.1 (3)).
- **(c) 데이터 종류 콤보.** 항목(684~700행 부근)은 stt가 audio 하나, summary가 transcript·context 둘이다. 그래서 D 사건은 summary에만 있다(case ID와 같음).
- **(d) E2 경로.** `SETTLEMENT_CONFIRMATION_REQUIRED`는 287행과 448행 두 곳이다. E2 경로의 hop 수는 시험 작성 때 확인한다.

### 3.2 후보가 바꾼 것

최종 후보는 `build/gs-p01a/candidate/src/recoryn/ui/privacy.py`(LF 73949 B, 1778줄, sha256 `ba778379…`)이고, `work/privacy.diff`와 같다. hunk는 6개이고, 추가 27줄·삭제 5줄이다. 판 이력은 다음과 같다.

- `cd62970d…`: 첫 판
- `80fc6e40…`: ruff format에 맞춰 범위 콤보 연결을 한 줄로 합침
- `ba778379…`: `select_session`의 범위 되돌리기 동안 콤보 신호를 막음

마지막 수정은 게이트(a11y G12-F 12행)에서 드러난 부작용을 고친 것이다. 사정은 §9에 있다.

- **`_PENDING_STATUS` 모듈 상수.** "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"를 상수로 뺐다. `_render_scope`의 pending 반환과 `selection_pending`이 같이 쓴다.
- **`select_session`.**
  - 호출 시점의 `_selection_pending`을 `was_pending`으로 기억한다.
  - changed일 때 범위 콤보를 세션 범위로 되돌리는 `setCurrentIndex(0)` 동안만 콤보 신호를 막는다(`blockSignals`).
    - 이유: 세션 변경은 사용자의 T·D가 아니다(GD-23 A는 T·D에만 해당).
    - 그래서 확인된 명령의 nonce는 바뀌지 않고, 대화상자에서 Yes로 확인한 동작이 그대로 수행된다. 이는 BASE와 같고 G12-F가 기대하는 동작이다.
    - BASE에서 이 신호가 하던 `_show_scope`는 바로 뒤 루프가 다시 부른다.
  - changed이면 세대 증가·`_views.clear()` 뒤에 `_status_errors.clear()`를 한다(모든 kind).
  - kind마다 `rendered = self._show_scope(kind)`를 받는다. `changed or was_pending`일 때만 `status.setText(self._status_errors.get(kind) or rendered)`를 쓴다.
  - pending이 아니고 같은 선택을 다시 부르면 status를 건드리지 않는다(BASE와 같음).
- **`selection_pending`.** 각 kind의 status에 `_PENDING_STATUS`를 쓴다. scope_info "선택 갱신 중 — 전송 불가"는 그대로다.
- **새 `_scope_changed(kind)`.** 그 kind의 `_command_nonces`를 새 `uuid.uuid4().hex`로 바꾼다. 그다음 `_status_errors.pop(kind)`, `_views.pop(kind)`를 하고 `status.setText(self._show_scope(kind))`를 쓴다. `_changed`·`invalidate_kind`는 부르지 않는다.
- **콤보 연결.** 범위 콤보와 데이터 종류 콤보의 `currentIndexChanged` 연결을 `_show_scope`에서 `_scope_changed`로 바꿨다.
- **diff에 없는 것.** `_on_work_ready`, `_retry_scope_views`, `_action`, `_changed`, `_refresh`는 바뀌지 않았다.

| 계약 | 후보의 대응 |
| --- | --- |
| C-G1 | `select_session` changed 경로의 status 쓰기(오류는 이미 지워졌으므로 렌더 결과) |
| C-G2 | `selection_pending`의 PENDING 쓰기, `select_session`의 `was_pending` 다시 렌더 |
| C-G3 | `select_session`의 `_status_errors.clear()`, `_scope_changed`의 `_status_errors.pop(kind)`. pending→origin은 changed가 아니라 지우지 않는다 |
| C-G3b | `_scope_changed`의 nonce 교체 |
| C-G4 | `_scope_changed`의 `_views.pop(kind)`와 status 쓰기 |
| C-G5 | `_scope_changed`가 `_changed`·`invalidate_kind`를 부르지 않음 |
| C-G6 | 응답 적용 검사(`:1546-1550`, `:1565-1570`)와 allow/revoke 비활성 경로는 바뀌지 않음 |

## 4. 입력 분할과 분모

### 4.1 가족별 분모

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| G2A 사건열 | kind{stt, summary} × fact 표{F1 SESSION(A) active만, F2 LIBRARY active만} × 시작{N0, A1} × L=2 사건열 21개(Σ={sA, sB, sN, P, T, R}, 제외 X1~X4) | **168 / 168** |
| G2B 오류 수명 | 오류{E1 CONSENT_REQUIRED(동기, N0), E2 SETTLEMENT_CONFIRMATION_REQUIRED(worker, A1), E3 VAULT_WRITE_FAILED(key 저장, A1)} × 순서{E·R·Cx·R, E·Cx·R} × 문맥 사건(stt 7 + summary 8) | **90 / 90** |
| G2C view 상태 | {lock 점유, unavailable, deleted+S, deleted+L, `.tmp-` journal} × kind 2 | **10 / 10** |
| G2S 고정 seed 상태열 | kind 2 × seed{101, 202, 303, 404}, 길이 8, 같은 제외 규칙, 시작과 fact 표는 seed로 고정 | **8 / 8** |
| 합계 | | **276 / 276** |

Ω=F이고, 실행 집합 E = Ω다(§9).

### 4.2 사건 알파벳과 G2A 축

r1 경우의 수 초안 §3.1의 정의다.

- **사건 알파벳** Σ = {sA, sB, sN, P, T, R}.
  - sX = `select_session(X)`(sN = 선택 없음).
  - P = `selection_pending()`.
  - T = 범위 콤보 SESSION↔LIBRARY 전환.
  - R = view 응답 적용(`settle_privacy` 1회).
  - D(데이터 종류 전환)는 summary에만 있고 G2B의 문맥 사건으로만 쓴다(§3.1 (c)).
- **fact 표(fixture).** F1 = SESSION(A) active만, F2 = LIBRARY active만. 선택 없음 + SESSION은 NONE이다.
- **시작 상태.** N0 = 선택 없음(settled), A1 = A 선택(settled).

### 4.3 제외 X1~X4와 근거

근거 문구는 r1 초안 §3.1 그대로다(구성상 no-op 또는 실제 앱에서 같은 관측).

| 제외 | 내용 | 근거 |
| --- | --- | --- |
| X1 | 첫 사건 R | 시작이 settled라 no-op |
| X2 | RR | settle은 idle까지 돈다 |
| X3 | PP | origin 보존(`privacy.py:1043-1044`) |
| X4 | 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX | generation 불변 |

- (kind, fact, start)마다 L=2 전체 36개에서 제외를 빼면 21개다.
- **X4는 문자 그대로 적용한다.** 그래서 첫 사건이 아닌 자리에서 현재 선택을 다시 고르는 전이가 남는다(N0의 `T.sN`, A1의 `T.sA` 등, G2A 8행·G2S seed 303의 2행).
  - 이 전이는 세대를 바꾸지 않는다(`privacy.py:1026-1039`, `changed`가 거짓이면 세대·캐시 불변).
  - 모델에서 이 전이의 status 규칙은 §5.3의 sX 행을 따른다. 계약 a.3의 문구와 다른 점은 §10.1 (1)에 적었다.
  - 현재 선택 재선택 전이만 제외하는 정의로 바꾸면 G2A는 160행, L=3 대안은 784행이 된다. P→origin까지 제외하면 152행·704행이다(pB 재계산). 문서 값은 168을 유지한다.
- 제품이 거부해야 하는 입력·전이는 F에서 빼지 않았다. 위 네 제외는 독립 검토 대상이다.

### 4.4 G2B·G2C·G2S 축

- **G2B.** 오류 3 × 순서 2 × (stt 7 + summary 8) = 90.
  - 오류 E1은 N0에서, E2·E3은 A1에서 시작한다.
  - 순서 ERCR = E·R·Cx·R, ECR = E·Cx·R.
  - 문맥 사건 Cx는 E1이면 {sA, sB, sN-same, P-origin, T, cfg, refresh}, E2·E3이면 {sB, sN, sA-same, P-origin, T, cfg, refresh}이다. summary는 D를 더한다.
  - `-same`은 시작 선택의 재선택, `P-origin`은 P 뒤 origin 재선택, cfg는 설정 변경(`_changed`), refresh는 `_action(k, "refresh")`다.
- **G2C.** view 상태 5 × kind 2 = 10.
- **G2S.** kind 2 × seed 4 = 8. fact와 start는 seed로 정해진다(seed < 300 → F1, 홀수 seed → N0). 생성은 `random.Random(seed)`로 Σ에서 길이 8을 뽑고, G2A 제외 규칙을 통과할 때까지 다시 뽑는다. 같은 seed는 두 kind에서 같은 사건열이다.

### 4.5 case ID 형식(계약 r4 a.4)

접두는 `GSP01A-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 |
| --- | --- | --- | ---: | --- |
| G2A | `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}` | kind {stt, summary}, fact {F1, F2}, start {N0, A1}, e1 {sA, sB, sN, P, T}, e2 {sA, sB, sN, P, T, R} | 168 | `GSP01A-G2A-stt-F1-N0-sA.sB`, `GSP01A-G2A-summary-F2-A1-T.R` |
| G2B | `GSP01A-G2B-{err}-{order}-{kind}-{cx}` | err {E1, E2, E3}, order {ERCR, ECR}, kind {stt, summary}. cx는 §4.4 | 90 | `GSP01A-G2B-E1-ERCR-stt-sA`, `GSP01A-G2B-E3-ECR-summary-D` |
| G2C | `GSP01A-G2C-{view}-{kind}` | view {locked, unavailable, deletedS, deletedL, tmpjournal}, kind {stt, summary} | 10 | `GSP01A-G2C-locked-stt`, `GSP01A-G2C-tmpjournal-summary` |
| G2S | `GSP01A-G2S-{kind}-{fact}-{start}-s{seed}-{e1}.….{e8}` | kind {stt, summary}, seed {101, 202, 303, 404} | 8 | 아래 목록 |

G2S 8개 전체 목록:

- `GSP01A-G2S-stt-F1-N0-s101-T.sB.T.sN.P.sA.R.T`
- `GSP01A-G2S-stt-F1-A1-s202-sB.P.R.T.R.T.sB.P`
- `GSP01A-G2S-stt-F2-N0-s303-sA.sB.R.sB.sA.T.T.sN`
- `GSP01A-G2S-stt-F2-A1-s404-T.sB.T.P.sA.T.sB.R`
- `GSP01A-G2S-summary-…`: 위 4개에서 kind만 `summary`로 바꾼 것

### 4.6 L≥3 경계

- G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(GD-06 조건).
- 대안 L=3 전수(길이가 정확히 3)는 872행이다. 이를 G2A로 쓰면 단위 a는 980행, 전체(GS-P01 a·b·c)는 1170행이다(r4 기준). 길이 2와 3을 모두 넣으면 1040행(단위 a 1148, 전체 1338)이다.

### 4.7 열거와 대조

- `build/gs-p01a/work/case_ids_a.py`(`4a690fe6…`)가 276개를 열거한다. 계약 r4 `work/case_ids_r4.py`의 단위 a 블록을 그대로 옮긴 것이고, 제품을 import하지 않는 산술이다.
- 결과 `work/case-ids-a.json`(`1df3296a…`)은 가족별 개수 {168, 90, 10, 8}, 합계 276, 유일함을 assert하고, 계약 r4 `case-ids-r4.json`의 단위 a와 같음을 assert한다.
- 시험의 매개변수 ID와 이 목록의 대조(누락·중복·구성 불가)는 §9에 적는다.

## 5. 독립 oracle

case-space §3을 옮긴다.

### 5.1 원칙

- 시험에 독립적으로 작성한다. `_render_scope`를 호출하거나 그 식을 복사하지 않는다.
- 제품 상수·문구는 import하지 않고 손 리터럴로 적는다(후보의 `_PENDING_STATUS`도 import하지 않는다).

### 5.2 kind별 상태

sel∈{A, B, N}, pend, origin, scope∈{S, L}, cache(문맥 또는 None), desired(요청된 문맥), err(code 또는 None).

### 5.3 사건 전이

| 사건 | 상태 변화 | 사건 직후 status |
| --- | --- | --- |
| sX | prev = (pend ? origin : sel). changed = (X ≠ prev). changed이면 cache=None, scope=S, err=None, 이전 세대 응답 무시. 그 뒤 sel=X, pend=0, desired=(X, scope) | changed이면 CHECKING. 아니면 pend였을 때만 다시 렌더한다: err ? ERROR : (cache ? FACT(cache) : CHECKING). pend가 아니었고 changed도 아니면 status는 그대로다(BASE와 같음) |
| P | pend가 아니면 origin=sel. sel=N, pend=1. 요청 없음 | PENDING |
| T(그 kind) | scope 반전, cache=None, err=None, nonce 교체, desired=현재 문맥(pend면 pending 문맥) | pend ? PENDING : CHECKING |
| D(summary만, G2B) | 데이터 종류 전환. 나머지는 T와 같다(scope는 그대로) | T와 같다 |
| R(settle 1회) | desired가 있으면 cache=desired | err ? ERROR : (pend ? PENDING : FACT(cache)) |

### 5.4 FACT와 잔여 경로

**FACT(문맥).**

- F1(SESSION(A) active만): 문맥이 (A, S)일 때만 ACTIVE다.
- F2(LIBRARY active만): scope가 L이면 ACTIVE다(sel N 포함).
- 그 밖과 pending 문맥은 NONE이다.

**잔여 경로(GD-04 B를 택하지 않아 남는 알려진 동작).**

- 경로: pending 중 T 뒤 R이 오면 pending 문맥 view가 cache된다. 그 뒤 같은 선택(origin)으로 돌아오면 다음 R까지 FACT(cache) = NONE이 보인다.
- 모델은 cache의 문맥을 따로 추적하므로 이 경로의 기대를 그대로 낸다.
- G2S 8행에 이 경로가 있는지는 시험이 모델로 계산해 §9에 적는다.

### 5.5 단어표(손 리터럴)

| 범주 | 단언 |
| --- | --- |
| CHECKING | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| PENDING | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다" |
| ACTIVE | "동의 활성" 포함 |
| NONE | "동의 없음" 포함, "동의 활성" 미포함 |
| ERROR | code 정확 일치 |

GD-07의 ACTION_PENDING 범주(계약 a.3 oracle: 정확히 `:1732` "확인 중 · 아직 완료되지 않았습니다" 또는 `:1716` "키 변경 접수됨 · 실제 완료 확인 중")는 case-space §3의 단어표에 없다. §10.1 (2)에 적었다.

### 5.6 scope_info와 allow(G2A·G2S)

- **scope_info.**
  - pend이면 "선택 갱신 중"을 포함한다.
  - 아니고 cache가 없으면 " / 동의 정보 확인 중"으로 끝난다.
  - cache가 있고 FACT가 ACTIVE이면 " / 만료 "를 포함한다.
- **allow 활성.** not pend이고, cache가 있고, (scope L 또는 sel≠N)일 때다.

### 5.7 관측 시점

- 시작 상태를 settle한 뒤, 매 사건 직후(이벤트 루프 없이), 마지막에 settle한 뒤에 관측한다.
- 사건에는 `privacy_click`을 쓰지 않는다. 클릭 전 settle이 응답 전 관측을 없애기 때문이다.

## 6. 가족별 입력과 기대

### 6.1 G2A(168)

- kind{stt, summary} × fact{F1, F2} × 시작{N0, A1} × 사건열 21.
- 시작 N0은 panel 그대로(선택 없음)이고, A1은 `select_session("A")` 뒤 settle한 상태다.
- fact는 `seed()`로 만든다(F1 = SESSION(A), F2 = LIBRARY).
- 매 사건 뒤 status·scope_info·allow를 모델(§5)과 대조한다.

### 6.2 G2B(90)

**오류.**

- E1: N0·S에서 `_action(k, "grant")`를 부르면 동기 CONSENT_REQUIRED가 난다.
- E2: A1에서 `_action(k, "settle")`이면 worker 응답 SETTLEMENT_CONFIRMATION_REQUIRED가 온다.
- E3: A1에서 key save를 하면 VAULT_WRITE_FAILED가 key lane으로 온다(쓰기 실패 backend).

**순서.**

- ERCR: 오류가 status에 선 뒤 R, Cx, R 순서다.
- ECR: 동작 직후(응답 전) Cx, 그다음 R 순서다.

**기대(계약 r4 a.3 G2B 표).**

| 문맥 사건 Cx | 기대 |
| --- | --- |
| 세대 변경(sA·sB·sN 변경) | 오류 지워짐 → CHECKING → 응답 뒤 FACT |
| T·D | 오류 지워짐, 응답 전 CHECKING. E·Cx·R 순서에서 T·D 뒤 도착하는 E2·E3 응답은 **버려진다(GD-23 A)**: 그 응답 뒤에도 status에 `SETTLEMENT_CONFIRMATION_REQUIRED`·`VAULT_WRITE_FAILED`가 없고 `_status_errors[kind]`가 비어 있으며, view 응답 뒤 새 문맥 FACT다 |
| 같은 선택 재선택, P→origin | 유지 |
| cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
| refresh | 기준선: `_action`이 지움(F1). 응답 뒤 FACT |

**GD-23 A 6행.** E2·E3 × ECR × {stt-T, summary-T, summary-D}.

- `GSP01A-G2B-E2-ECR-stt-T`
- `GSP01A-G2B-E2-ECR-summary-T`
- `GSP01A-G2B-E2-ECR-summary-D`
- `GSP01A-G2B-E3-ECR-stt-T`
- `GSP01A-G2B-E3-ECR-summary-T`
- `GSP01A-G2B-E3-ECR-summary-D`

이 6행의 기대는 위 표의 T·D 칸과 C-G3b 기대 칸이다. C-G3b가 함께 적은 "그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0"의 관측 방법은 §10.2에 적었다.

**ECR의 E2·E3 × sB·sN(8행).** 세대 변경 뒤 응답이 버려진다. 오류가 처음부터 서지 않으므로 이 행들은 C-G3 검출에는 약하다(§8.1 MG3).

**GD-23 A의 부수 결과(계약 a.3 기록, 행 추가 없음).**

- T·D 뒤에는 이전 문맥의 commit 결과 응답도 버려진다. 그래서 그 사이에 저장된 철회의 알림(`REVOCATION_PERSISTED` announce, `:1587-1603`)이 나오지 않는다. 저장된 사실은 다음 view 응답으로 보인다. 같은 일이 지금도 설정 변경(`_changed`)과 선택 세대 변경 때 일어나므로 새 위험은 아니다.
- E3 key 저장은 provider·endpoint 단위라 T·D와 무관한 사실이다. A에서는 T·D 뒤 도착한 key 결과(`VAULT_WRITE_FAILED` 포함)가 status에 오르지 않는다. 이는 GD-03 조건(T·D 때 key 저장 오류도 지움)과 같은 방향이다. key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다 [미검증].
- **reset_clock(root 판정 GPA-R1-04).** T·D 뒤 도착한 이전 문맥의 `reset_clock` commit 결과도 버려진다. 그러면 `_on_work_ready`의 두 후속 처리(후보 `:1631-1635`)가 생략된다.
  - 모든 kind의 balance에 "시계 기준 재설정 완료"를 표시하는 것
  - 모든 kind의 view를 다시 요청하는 것
  - 그래서 T·D가 없었던 다른 kind에는 다음 재조회까지 이전 표시가 남을 수 있다.
  - 저장된 재설정 사실은 실행 준비 때 다시 읽으므로 권한·전송 영향은 없다(정적 추론, 행 추가 없음).

### 6.3 G2C(10)

view 상태{locked, unavailable, deletedS, deletedL, tmpjournal} × kind. A1에서 다른 세션 C를 선택한 뒤 응답 전과 응답 뒤를 관측한다. 응답 전은 세대 변경이므로 C-G1(CHECKING)이다. 응답 뒤 기대는 다음과 같다.

| view 상태 | 응답 뒤 기대 |
| --- | --- |
| locked(lock 점유) | CHECKING |
| unavailable | "전송 불가" 포함 |
| deletedS(deleted + SESSION) | "삭제 진행 중 — 전송 불가" |
| deletedL(deleted + LIBRARY) | LIBRARY 사실 |
| tmpjournal(`.tmp-` journal) | CHECKING |

기존 G02-UI-FIX-06~11·G02B-CHECKING-00/01은 scope_info만 보므로 status 단언은 새로 생긴다(r1 초안 §3.3).

### 6.4 G2S(8)

kind 2 × seed{101, 202, 303, 404}. 길이 8이고, G2A와 같은 모델(§5)·관측(§5.7)이다. 사건열은 §4.5 목록이다. 잔여 경로(§5.4)의 포함 여부는 §9에 적는다.

### 6.5 기존 시험 대응과 추가 시험

- **기존 시험 대응(계약 a.3, r1 cases §5와 같음).** G02B-STATUS-00..19, G02-UI-FIX-20/21, G02B-CHECKING-00/01, G02B-GAP-00..39, `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T·GS05-G-9. 이 node들은 회귀로 본다. 기존 시험 파일 수정은 §1 범위의 두 곳(869행 한 줄, 새 node 하나)뿐이다.
- **추가 시험.** 새 `tests/ui/test_gsp01a_consent_status_ui.py`. 276행을 위 case ID로 매개변수화한다. 계층은 상태 모델(G2A·G2S), 매개변수화 결정표(G2B·G2C), mutation(§8)이다. node 이름과 수집 수는 §9에 적는다.

## 7. fixture와 영수증 전제

- **fixture.** 행마다 새 panel을 쓴다. `tests/ui/test_consent_scope_ui.py`의 `panel()` contextmanager와 `seed()`를 import한다.
- **helper.** `tests/ui/test_secret_lifetime_ui.py`의 `settle_privacy`·`spin_privacy`를 import한다(신규 모듈 27행, 실제 import와 같음). `privacy_action`·`close_privacy`는 쓰지 않는다. 이 helper들은 바꾸지 않는다. 그 파일에서 바꾸는 것은 §1 범위의 두 곳(869행 단언 한 줄, 새 node 하나)뿐이다.
- **시작 상태.** N0은 panel 그대로(선택 없음)이고, A1은 `select_session("A")` 뒤 settle한 상태다(§6.1).
- **사건 구동.** 사건은 시험이 직접 부른다. `privacy_click`은 쓰지 않는다(§5.7).
- **영수증 전제(RV-02) 미적용.** 단위 a는 Library를 부르지 않는다. 동의 패널의 deleted·checking 판정은 ConsentStore가 security DB와 journal 폴더를 직접 본다. 그래서 삭제 이력 영수증 전제는 걸리지 않는다(계약 r4 §2.1 1항). GS-P01b·GS-P01c의 행마다 READY 단언과 `audit()` 구동 규칙은 이 단위에 적용하지 않는다.

## 8. 변이와 실행 규칙

### 8.1 필수 6(계약 r4 a.4)

| 변이 | 한 줄 정의(무엇을 어떻게 바꾸나) | 검출 행(수 · 대표) | 계약 조항 |
| --- | --- | --- | --- |
| MG1 | `select_session`에 새로 넣는 status 갱신(선택 세대 변경 시 CHECKING 쓰기)을 지운다. 그러면 status가 이전 문맥 사실로 남는다 | 첫 사건이 sX인 G2A `GSP01A-G2A-*-*-{N0,A1}-s{A,B,N}.*` 80행. X4 때문에 첫 sX는 늘 선택 변경이다. 대표 `GSP01A-G2A-stt-F1-A1-sB.R` | C-G1 |
| MG2 | `selection_pending`에 새로 넣는 status 갱신(PENDING 정확 문구 쓰기)을 지운다 | P를 포함한 G2A 64행. 대표 `GSP01A-G2A-stt-F1-A1-P.R` | C-G2 |
| MG3 | 선택 세대가 바뀔 때 `_status_errors[kind]`를 지우는 문장을 지운다 | `GSP01A-G2B-*-*-*-{sA,sB,sN}` 24행(E1: sA·sB, E2·E3: sB·sN). 대표 `GSP01A-G2B-E1-ERCR-stt-sA`. **r4 주의:** E2·E3의 ECR 순서 8행(`GSP01A-G2B-{E2,E3}-ECR-*-{sB,sN}`)은 세대 변경 뒤 도착한 worker 응답이 `:1546-1550`에서 버려져 오류가 처음부터 서지 않으므로 판별하지 못할 수 있다 [추론]. 판별 행은 E1의 두 순서와 E2·E3의 ERCR 순서다 | C-G3 |
| MG4 | 범위·데이터 종류 콤보(T·D) 변경 때 하는 캐시 view 무효화(`_views.pop`)를 지운다 | T를 포함한 G2A 72행. 대표는 fresh ACTIVE에서 T가 오는 `GSP01A-G2A-stt-F1-A1-T.R`(T 직후 scope_info에 " / 만료 " 없음, status CHECKING) | C-G4 |
| MG6 | 새 status 쓰기(선택·pending·T 경로)가 오류 우선을 무시한다. `_status_errors`가 있어도 사실·범주 문구를 쓴다 | `GSP01A-G2B-*-*-*-{sN-same,sA-same,P-origin}` 24행(기대는 "유지"). 대표 `GSP01A-G2B-E2-ERCR-stt-sA-same`. 회귀: `test_privacy_ui.py:237-239`, GS05-S/U/V/T | C-G3·C-G6 |
| MG7 | T 처리에서 `_changed`를 호출한다. 그러면 `invalidate_kind`에 이어 다음 `read_view`의 `revoke_pending`이 grant를 철회한다 | T를 포함한 G2A 72행 + G2B Cx=T 12행. 대표 `GSP01A-G2A-stt-F2-A1-T.R`(LIBRARY active가 응답 뒤에도 ACTIVE여야 함). 검출 근거는 정적 확인 (b)에 따라 T 직후 status다(§10.1 (3)) | C-G5 |

### 8.2 선택

- MG5: 동일 재선택(P→origin)에서도 오류를 지운다.
- MG8: CHECKING 문구에 "전송 불가"를 붙인다.
- MG9: T·D nonce 교체를 제거한다(C-G3b의 유일한 검출 변이). 검출 행은 `GSP01A-G2B-{E2,E3}-ECR-{stt-T,summary-T,summary-D}` 6행이다. root 판정 GD-22a가 필수로 올린 것은 단위 c의 MG10·MG11뿐이므로 선택으로 둔다. 필수로 올릴지는 GD-22b 판정 대기다(계약 r4 §5는 필수를 권함).
- MSB(게이트 뒤 추가): `select_session`이 범위 콤보를 되돌리는 동안의 신호 차단을 지워 BASE의 `setCurrentIndex(0)` 한 줄로 되돌린다.
  - 신규 모듈이 아니라 기존 `tests/ui/test_basis_a11y_ui.py`의 G12-F 행으로 검출한다(대화상자 중 세션 변경 뒤 확인된 동작 수행).
  - 기대 검출 행은 G12-F-045~048·237~240·285~288의 12행이다(§9).

### 8.3 실행 규칙

- 정상본(후보) 대조 PASS를 먼저 확인한다.
- 소유 사본에서 단일 span으로 한 번에 하나씩 적용한다. 실제 workspace·인덱스는 바꾸지 않는다.
- import·수집 오류·timeout은 INVALID로 세고 검출로 세지 않는다.
- 정상·변이 실행 명령, 소스 hash, 실패 node, case ID를 기록한다.
- 변이 묶음 실행은 무거운 실행이라 root 승인 1건씩만 한다(계약 r4 cases §2).
- 새 모듈은 60초 이하를 목표로 한다. 동시 시험 프로세스는 2개 이하다. 1000개 이상 모듈은 HEAVY 요청이다.
- 일부 mutant의 결과를 전체 mutation coverage라고 부르지 않는다.

## 9. 작성자 게이트 결과

모든 실행은 소유 사본 tree에서 했다.
- **tree 구성:** `git archive 4d7b297`의 472파일을 git blob id로 대조한 뒤, 후보 시험 두 파일(신규 모듈과 869행을 바꾼 `test_secret_lifetime_ui.py`)을 BASE·후보 tree 모두에 덮었다. 후보 tree에는 후보 privacy.py도 덮었다.
- **CRLF:** `.py`만 바꿨다.
- **실행:** 각 실행은 1회이고 자동 retry는 0이다.
  - r1 실행기는 `build/gs-p01a/work/run_tests.py`이고, 기록은 `build/gs-p01a/runs/<label>/`다.
  - r2 실행기는 `build/gs-p01a/r2/work/run_tests.py`다. r1과 같고, 후보 위치와 helper 변형 덮어쓰기(`--edit`)만 다르다. 기록은 `build/gs-p01a/r2/runs/<label>/`다.
- **tree 기준:** 두 실행기 모두 `4d7b297`로 tree를 만든다. 현재 main `ddbb909`와 다른 파일은 3개뿐이고, 모두 이 절에서 돌린 모듈 밖이다.
  - `docs/reviews/test-ui-receipt-02-review.md`
  - `docs/testing/g11-resource-policy-cases.md`
  - `tests/ui/test_resource_policy_ui.py`(PrivacyPanel을 쓰지 않음)

**후보 고정(단위 파일 집합 4)**

| 파일 | 값 |
| --- | --- |
| `src/recoryn/ui/privacy.py` | LF 73949 B, 1778줄, sha256 `ba778379825af75b…` |
| `tests/ui/test_gsp01a_consent_status_ui.py`(신규) | LF 16640 B, 453줄, sha256 `ac83599c4dbd3416…` |
| `tests/ui/test_secret_lifetime_ui.py`(869행 한 줄 + 새 node 하나, root 판정 ①·GPA-R1-01) | LF 42803 B, 993줄, sha256 `89007a6931c1b2ce…`(r1 `29e3282c…`에 새 node만 더함) |
| 이 문서 | 공개 묶음 때 고정한다 |

**신규 276행 + ID 시험 1(= 277 node)**

| 항목 | LF | CRLF |
| --- | --- | --- |
| 수집 수 | 277 | 277 |
| ID 대조 | 계약 r4와 같은 276개, 중복 0, hand pin `eb2c98bf…` | 같음 |
| BASE(4d7b297 제품 + 후보 시험) | 220 FAIL / 57 PASS(`g-base-lf`) | 220 FAIL / 57 PASS(`g-base-crlf`) |
| BASE FAIL 가족별 | G2A 168, G2S 8, G2C 10, G2B 34 | 같음 |
| BASE PASS(회귀 방지) | ID 시험 1, G2B 56 | 같음 |
| 후보 | 277 PASS(`v2-cand-lf`, HEAVY 대조 `h-control`, r2 `g-new-lf`) | 277 PASS(`v2-cand-crlf`, r2 `g-new-crlf`) |
| 실행 시간 | 74.0초(r2 76.6초) | 72.9초(r2 78.5초) |
| G2S 8행 중 잔여 경로가 드러나는 행 | 0 | — |

- **BASE PASS인 G2B 56행:** 같은 문맥 재선택·P→origin(오류 유지), cfg·refresh 기준선, 그리고 E2·E3 × ECR × 세대 변경(sB·sN)이다. 마지막 묶음은 BASE에서도 세대 검사로 늦은 응답이 버려지는 행이다.
- **GD-23 A 6행:** E2·E3 × ECR × T·D 6행은 BASE에서 FAIL하고 후보에서 PASS한다.
- **G2S 잔여 경로 0:** s202에 pending 중 T·R이 있다. 그러나 뒤이은 T가 캐시를 지워, 같은 선택으로 돌아갈 때 잔여 NONE이 드러나지 않는다.
- **실행 시간:** 60초 목표를 약 20% 넘는다. 행마다 새 panel을 만드는 비용(276회)이 대부분이다. root 판정 ③으로 수용했고, 후속 관측으로 둔다(§10.2).

**정적 3종**(후보 tree LF, `runs/static-lf/`)
- `ruff check` PASS
- `ruff format --check` PASS(대상 3 files: privacy.py, 신규 시험, `test_secret_lifetime_ui.py`)
- `mypy src/recoryn scripts packaging` 100 files PASS

CRLF 사본 정적 검사는 하지 않았다(선례대로 LF).

**바꾼 기존 시험 한 줄**(`test_secret_lifetime_ui.py::test_settle_privacy_checking_other_kind_cannot_mask_rejected_scope`)

| tree | LF | CRLF |
| --- | --- | --- |
| BASE 제품 + 바꾼 줄 | FAIL(`v3-edit-base-lf`) | FAIL(`v3-edit-base-crlf`) |
| BASE 제품 + 원래 줄 | PASS(`c-base-node`) | — |
| 후보 + 원래 줄 | FAIL, KeyError(`c-cand-node`) | — |
| 후보 + 바꾼 줄 | PASS(아래 관련 모듈) | PASS |

- 원래 단언 `assert panel._views["stt"] is previous_view`는 "범위 콤보를 바꿔도 캐시 view가 그대로"라는 BASE 동작을 고정했다. 이 동작은 GD-04 A(C-G4)가 의도적으로 바꾼다.
- root 판정 ①로 그 줄을 `assert "stt" not in panel._views`로 바꾸었다. 나머지 단언은 그대로다.
- **바뀐 줄 아래에서 그 node는 PRIVR-01 계열 helper를 판별하지 못한다**(GPA-R1-01). 범위 변경이 낡은 캐시를 지우기 때문이다. 보완으로 새 node를 더했다(§1 범위, 아래 표).

**새 node와 PRIVR-01 계열 helper 검출(r2, LF, 각 1회, `r2/runs/h-*`)**

helper 변형은 `r2/work/make_helper_variants.py`가 r2 시험 파일에서 만든다.
- attempt1: `build/priv-flaky-01/candidate-attempt1.py`(`70601593…`)의 helper
- attempt1b: attempt1 + 첫 대기 전 명시 retry. helper 부분은 root 검토 변형과 bytes가 같다.

| 제품 | helper | 869 node | 새 node |
| --- | --- | --- | --- |
| BASE판(`186e3cf7…`) | 정상 | FAIL(채택 줄, C-G4 단언) | PASS |
| BASE판 | attempt1 | FAIL(채택 줄) | FAIL `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW` |
| BASE판 | attempt1b | FAIL(채택 줄) | FAIL 같은 단언 |
| 후보판(`ba778379…`) | 정상 | PASS | PASS |
| 후보판 | attempt1 | FAIL(bounded fixture gate) | FAIL 같은 단언 |
| 후보판 | attempt1b | **PASS(놓침, root 검토 R1 재현)** | FAIL 같은 단언 |

- **결정성:** 후보판에서 새 node를 정상 helper로 5회(5 PASS), attempt1b로 5회(5 FAIL, 모두 같은 단언) 돌렸다(`r2/runs/rep-*`).

**관련 모듈**(PrivacyPanel을 쓰는 12모듈, 2517 node)

| 결과 | LF | CRLF |
| --- | --- | --- |
| 바꾼 줄 채택 뒤(`v3-related-*`) | 2517 PASS | 2517 PASS |
| 실행 시간 | 212.2초 | 246.0초 |
| 채택 전(`v2-related-*`, 참고) | 2516 PASS / 1 FAIL(위 시험) | 같음 |
| r2, 새 node 포함(`r2/runs/g-related-*`) | 2518 PASS(243.3초) | 2518 PASS(226.3초) |
| r2, 빠졌던 13번째 모듈 `tests/ui/test_local_server_notice_ui.py`(`r2/runs/g-notice-*`) | 72 PASS | 72 PASS |

- **12모듈:** `tests/ui/`의 test_consent_scope_ui, test_cost_cap_ui, test_privacy_ui, test_provider_facts_ui, test_secret_lifetime_ui, test_blocked_reason_ui, `tests/integration/`의 test_ai_independent, test_cost_cap, test_egress_independent, test_resource_policy, `tests/property/test_secret_lifetime_case_space`, `tests/unit/test_secret_lifetime`.
- **목록 정정(r2):** PrivacyPanel을 쓰는 시험 모듈을 다시 세니 14개였다(`grep PrivacyPanel|recoryn.ui.privacy|settle_privacy`).
  - `tests/ui/test_basis_a11y_ui.py`는 HEAVY에서 따로 돌렸다.
  - `tests/ui/test_local_server_notice_ui.py`는 r1 목록에서 빠져 있었다. r2에서 LF·CRLF로 돌렸다(위 표).

**변이와 a11y(HEAVY v2, root 승인, 2026-12-23T01:58:08Z~02:13:36Z, 후보 `ba778379…`)**

시작 직전 메모리는 RAM 13.7 GB, 커밋 여유 7.1 GB였다. 시험 프로세스는 1개씩 돌렸고, 실행 중 다른 시험은 0이었다. 기록은 `runs/heavy-summary.json`과 `runs/h-*`다.

| 변이 | 구분 | 정의 | 대상 | 결과(실패 행) |
| --- | --- | --- | --- | --- |
| 대조 | — | 후보 그대로 | 신규 277 | 0 FAIL |
| MG1 | 필수 | `select_session`의 새 status 갱신 제거 | 신규 277 | KILLED 140(G2A 104, G2B 18, G2C 10, G2S 8) |
| MG2 | 필수 | `selection_pending`의 status 갱신 제거 | 신규 277 | KILLED 70(G2A 64, G2S 6) |
| MG3 | 필수 | 세대 변경 때 `_status_errors`를 지우지 않음 | 신규 277 | KILLED 16(G2B) |
| MG4 | 필수 | T·D 때 캐시 view 무효화 생략 | 신규 277 | KILLED 63(G2A 48, G2B 9, G2S 6) |
| MG6 | 필수 | `select_session`의 status 쓰기가 오류 우선을 무시 | 신규 277 | KILLED 6(G2B) |
| MG7 | 필수 | 범위 콤보 handler가 `_changed` | 신규 277 | KILLED 88(G2A 72, G2B 6, G2C 2, G2S 8) |
| MG5 | 선택 | 같은 선택 재선택(P→origin)에서도 오류를 지움 | 신규 277 | KILLED 8(G2B) |
| MG8 | 선택 | CHECKING 문구에 "전송 불가"를 붙임 | 신규 277 | KILLED 183(G2A 144, G2B 21, G2C 10, G2S 8) |
| MG9 | 선택 | T·D 때 명령 nonce 교체 제거(GD-23 A) | 신규 277 | KILLED 6(G2B, GD-23 A 6행) |
| MSB | 선택 | `select_session`의 범위 되돌리기 신호 차단 제거 | `test_basis_a11y_ui -k test_f_modals` 288 | KILLED 12(G12-F-045~048·237~240·285~288) |

| `tests/ui/test_basis_a11y_ui.py`(`-q -s`) | LF | CRLF |
| --- | --- | --- |
| 수집 / FAIL | 1254 / 0 | 1254 / 0 |
| `Internal C++ object`(stdout+stderr) | 0 | 0 |
| 실행 시간 | 65.8초 | 99.6초 |

**HEAVY v1과 G12-F 회귀**

v1(root 승인, 2026-12-23T01:16:10Z~01:29:56Z, 이전 후보 `80fc6e40…`, 기록은 `runs/heavy-v1/`)은 증거로 쓰지 않는다.
- **v1 결과:** 변이 9개는 모두 KILLED였다. 그러나 a11y 1254는 LF·CRLF 각 12 FAIL이었다(G12-F 위 12행: modal library_consent·clock_reset·legacy_adoption × Yes × 대화상자 중 세션 변경).
- **원인:** `select_session`의 programmatic 범위 되돌리기(`setCurrentIndex(0)`)가 새 `_scope_changed`를 불러 명령 nonce를 바꿨다. 그래서 대화상자에서 Yes로 확인한 동작이 버려졌다.
- **수정:** 세션 변경은 사용자의 T·D가 아니므로(GD-23 A는 T·D에만 해당), 되돌리는 동안만 콤보 신호를 막았다(`ba778379…`).
- **v2 확인:** 위 MSB가 그 수정을 되돌리면 같은 12행이 FAIL함을 보였다.

## 10. 미검증·한계

### 10.1 입력 사이 차이와 처리

1. **현재 선택 재선택(pend 아님, changed 아님)의 status 규칙.**
   - 계약 r4 a.3의 X4 문단은 이 전이를 "status를 그 시점 캐시 사실로 다시 쓴다"고 적었다. 후보와 이 문서(§5.3)는 "status는 그대로(BASE와 같음)"다.
   - 그대로 두는 이유는 같은 선택 재호출이 동작 대기 문구(`:1732`·`:1716`)를 캐시 사실로 덮지 않게 하기 위해서다(pA 설계 §3-2).
   - 분모 안에서 이 전이가 나오는 G2A 8행과 G2S 2행은 두 규칙의 기대가 같다. 실행으로 확인했다(모델 "그대로"로 277 PASS).
   - root 판정 ④: 다음 계약 판에서 X4 문구를 "그대로"로 고친다. 이 단위에서는 기록만 한다.
2. **ACTION_PENDING 범주.** 시험은 동작 직후(응답 전)의 status를 단언하지 않는다. G2B는 문맥 사건 직후와 settle 뒤만 본다. 그래서 이 범주는 쓰지 않았다. 후보는 `_action`을 바꾸지 않았다.
3. **MG7 검출 근거.** seed grant는 `revoke_pending`이 철회하지 않으므로 grant 유무로는 검출하지 않는다. RM-5(root 검토 R1 변이: T·D에 `invalidate_kind` 추가)는 신규 모듈에서는 살아남는다. 그러나 기존 관련 모듈 6개(정상본 1335 PASS)에서 55건 KILLED다. 즉 C-G5의 "`invalidate_kind`를 부르지 않음"은 suite 수준에서 검출된다(신규 모듈만으로는 아님). MG7(범위 콤보 handler가 `_changed`)은 T 직후 status("설정 변경 — …" ≠ CHECKING)로 검출됐다. v1 기준 88행이다.

### 10.2 미검증·한계

- L≥3 사건열 전수, 실제 GUI 클릭, Windows 실장비는 다루지 않는다. G2S 8행은 L≥3의 표본일 뿐이다.
- `_on_work_ready` view 분기(오류 우선)는 BASE 그대로 둔다. pending 중 오류가 있는 상태에서 view 응답이 오면 오류 code가 보인다. 이 경로는 분모 밖이다.
- 잔여 경로(§5.4)는 GD-04 B를 택하지 않아 남는 알려진 동작이다. 모델이 그대로 기대하므로 시험은 이 동작을 고정한다.
- C-G3b의 "그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0"은 직접 세지 않는다. 시험은 늦은 응답 뒤 `_status_errors[kind]`가 비어 있고 status가 FACT임을 단언한다. E2(settle)에는 확인 대화상자가 원래 없다.
- C-G6의 "pending·응답 전 revoke 비활성"은 모델(§5.6)이 allow만 계산한다. revoke 활성은 모델 관측 대상이 아니다.
- GD-23 A에서 key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다(§6.2).
- E2 경로는 제안(proposal) 응답 → commit 응답의 두 hop이다. settle에는 확인 대화상자가 없다(`_confirm_proposal`은 library grant·clock reset·adopt만 묻는다). 시험은 제안 응답이 전달됐는지를 `work_ready` tag로 기다린다.
- MG3는 24행 가운데 16행에서 검출됐다. 검출되지 않은 8행은 정확히 ECR E2·E3 × sB·sN이고, §8.1의 추론과 같다. 이 8행은 BASE에서도 PASS하는 회귀 방지 행이다(§9).
- MG9는 선택이며 필수 여부는 GD-22b 판정 대기다.
- 신규 모듈 실행 시간은 LF 74.0초, CRLF 72.9초로 60초 목표를 넘는다(§9). root 판정 ③으로 수용했다. **후속 관측:** fixture 비용(행마다 새 panel)을 줄이는 방법은 다음 단위에서 본다. 동시 시험 프로세스는 2개 이하로 지켰다.
- privacy.py의 GS-P04b와의 순서는 배정 때 정한다. 순서에 따라 행 번호를 다시 고정해야 할 수 있다.
- 같은 모델 사이의 작성·검토다(D06). 인간 전문가나 실장비 검증을 대체하지 않는다.
