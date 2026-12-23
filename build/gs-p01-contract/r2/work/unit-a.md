## 단위 a — GS-P01a 동의 패널 status(G02B-01)

제품 파일은 `src/recoryn/ui/privacy.py` 하나다. main.py 직렬과 독립이며, privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다(eval R6). 결정은 GD-01~GD-07(권고 채택)과 GD-23(새, root 결정 요청)이다.

### a.1 현재 사실(HEAD = fb6c500, privacy.py는 cf1e561과 같음)

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`), `_retry_scope_views`(`:1052-1054`), 범위·데이터 종류 콤보(`:911-914`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾼다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)이고, pending 중 view 응답이 오면 HEAD도 이미 이 문구를 status에 쓴다(`:1543-1544`).
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 모든 동작 시작 `_action`(`:1682`)에서 지워진다. **refresh 버튼도 `_action(k, "refresh")`(`:893-895`)라서 오류를 지운다.** `_refresh`(`:1514`)는 호출처가 0이다(eval F1, 직접 확인).
- 오류를 세우는 곳은 명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다), 자원 오류(`:1584`), 동기 오류(`:1734`)다. 키 저장 오류 `VAULT_WRITE_FAILED`도 `:1555`로 들어온다(`tests/ui/test_privacy_ui.py:233-237`).
- 명령 응답은 선택 세대와 명령 nonce가 맞을 때만 적용된다(`:1546-1550`). 범위·데이터 종류 콤보 변경은 세대도 nonce도 바꾸지 않는다.
- **④(r1 새 관찰).** 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 그래서 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다. 재감사 probe 기록 `g02b01_library_{stt,summary}.immediate`에서 확인했다.

### a.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 지우는 대상은 선택 의존 code(CONSENT_REQUIRED)와 선택 무관 code(SETTLEMENT_CONFIRMATION_REQUIRED, key 저장 VAULT_WRITE_FAILED)를 가리지 않는다(eval GD-03 조건). 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py:237`·GS05 회귀) |
| C-G3b | 범위·데이터 종류 변경 뒤 도착하는 이전 문맥의 명령 응답 처리 | **GD-23 결정 대기.** 권고 A: T·D에서 명령 nonce를 교체해 이전 문맥 응답을 적용하지 않는다(I7과 일관). B: 현행(같은 세대·nonce이므로 적용) |
| C-G4 | 범위·데이터 종류 콤보가 바뀌면 그 kind의 캐시 view를 무효화한다(`_views.pop`) | 응답 전 status CHECKING, scope_info에 " / 만료 " 없음. 응답 뒤 새 문맥 사실 |
| C-G5 | 위 변경은 `_changed`·`invalidate_kind`를 호출하지 않는다 | grant가 철회되지 않는다(`_changed`→`invalidate_kind` `:1178`→다음 `read_view`의 `revoke_pending` `:350`) |
| C-G6 | 유지 | CHECKING에 "전송 불가" 없음(G02B-CHECKING), 이전 세대·nonce 응답 무시(I7), fixed_session 실행 준비 불변(I1), pending·응답 전 allow/revoke 비활성 |

refresh는 HEAD와 같이 오류를 지운다(기준선). r1 초안의 "refresh 뒤 오류 유지" 기대는 HEAD와 반대였으므로 고쳤다(F1). 유지로 바꾸려면 `_action`을 바꿔야 하는데, 이 단위는 그렇게 하지 않는다.

### a.3 경우의 수(목표 문서 `docs/testing/gs-p01a-consent-status-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| G2A 사건열 | kind{stt, summary} × fact 표{F1 SESSION(A) active만, F2 LIBRARY active만} × 시작{N0, A1} × L=2 사건열 21개(Σ={sA, sB, sN, P, T, R}, 제외 X1~X4) | **168 / 0** |
| G2B 오류 수명 | 오류{E1 CONSENT_REQUIRED(동기, N0), E2 SETTLEMENT_CONFIRMATION_REQUIRED(worker, A1), E3 VAULT_WRITE_FAILED(key 저장, A1)} × 순서{E·R·Cx·R, E·Cx·R} × 문맥 사건(stt 7 + summary 8) | **90 / 0** |
| G2C view 상태 | {lock 점유, unavailable, deleted+S, deleted+L, `.tmp-` journal} × kind 2 | **10 / 0** |
| G2S 고정 seed 상태열 | kind 2 × seed{101, 202, 303, 404}, 길이 8, 같은 제외 규칙, 시작과 fact 표는 seed로 고정 | **8 / 0** |
| 합계 | | **276 / 0** |

- **사건열 경계.** G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(eval GD-06 조건). 대안 L=3 전수는 872행이다.
- **G2B 기대.**

| 문맥 사건 Cx | 기대 |
| --- | --- |
| 세대 변경(sA·sB·sN 변경) | 오류 지워짐 → CHECKING → 응답 뒤 FACT |
| T·D | 오류 지워짐, 응답 전 CHECKING. E·Cx·R 순서에서 T·D 뒤 도착하는 E2·E3 응답은 GD-23에 따름 |
| 같은 선택 재선택, P→origin | 유지 |
| cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
| refresh | 기준선: `_action`이 지움(F1). 응답 뒤 FACT |

- **oracle.** r1 cases §3.1의 추상 모델(상태 sel·pend·origin·scope·fresh·err)과 손 단어표를 쓴다. `_render_scope`를 호출하거나 식을 복사하지 않는다. CHECKING은 "동의 정보 확인 중" 포함·"아직 완료되지 않았습니다" 미포함, ACTION_PENDING은 정확히 `:1732` 또는 `:1716` 문구다.
- **관측.** 사건 직후(이벤트 루프 전)와 settle 뒤를 관측한다. 응답 전 관측이 필요한 행은 `privacy_click`(클릭 전 settle)을 쓰지 않는다.
- **기존 시험 대응.** G02B-STATUS-00..19, G02-UI-FIX-20/21, G02B-CHECKING-00/01, G02B-GAP-00..39, `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T·GS05-G-9(r1 cases §5와 같음).
- **변이(필수 6):** MG1, MG2, MG3, MG4, MG6, MG7. 선택: MG5, MG8. GD-23이 A면 "T 뒤 nonce 교체 제거" 변이를 선택에 더한다.
- **시험 파일.** 새 `tests/ui/test_gsp01a_consent_status_ui.py`에 `test_consent_scope_ui.py` helper를 import해 쓴다. 기존 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 하고, 실제 시간은 구현 때 잰다(eval R9). 동시 시험 프로세스는 2개 이하다.
