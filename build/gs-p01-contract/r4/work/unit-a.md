## 단위 a — GS-P01a 동의 패널 status(G02B-01)

제품 파일은 `src/recoryn/ui/privacy.py` 하나다. main.py 직렬과 독립이며, privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다(eval R6). 결정은 GD-01~GD-07(권고 채택)과 GD-23(root 판정 A, `decisions-r2.json` GS-P01-DECISIONS-R2)이다.

### a.1 현재 사실(행은 fb6c500 기준. privacy.py는 cf1e561·4d7b297에서도 같음)

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`), `_retry_scope_views`(`:1052-1054`), 범위·데이터 종류 콤보(`:911-914`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾼다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)이고, pending 중 view 응답이 오면 HEAD도 이미 이 문구를 status에 쓴다(`:1543-1544`).
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 모든 동작 시작 `_action`(`:1682`)에서 지워진다. **refresh 버튼도 `_action(k, "refresh")`(`:893-895`)라서 오류를 지운다.** `_refresh`(`:1514`)는 호출처가 0이다(eval F1, 직접 확인).
- 오류를 세우는 곳은 명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다), 자원 오류(`:1584`), 동기 오류(`:1734`)다. 키 저장 오류 `VAULT_WRITE_FAILED`도 `:1555`로 들어온다(`tests/ui/test_privacy_ui.py:233-237`).
- 명령 응답은 선택 세대와 명령 nonce가 맞을 때만 적용된다(`:1546-1550`). 제안(proposal) 응답은 확인 대화상자 뒤 commit 직전에 nonce를 한 번 더 본다(`:1565-1570`). 범위·데이터 종류 콤보 변경은 세대도 nonce도 바꾸지 않는다. nonce를 바꾸는 곳은 동작 시작 `_action`(`:1681`)과 설정 변경 `_changed`(`:1175`)다.
- **④(r1 새 관찰).** 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 그래서 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다. 재감사 probe 기록 `g02b01_library_{stt,summary}.immediate`에서 확인했다.

### a.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 지우는 대상은 선택 의존 code(CONSENT_REQUIRED)와 선택 무관 code(SETTLEMENT_CONFIRMATION_REQUIRED, key 저장 VAULT_WRITE_FAILED)를 가리지 않는다(eval GD-03 조건). 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py:237`·GS05 회귀) |
| C-G3b | **GD-23 A(root 판정).** 범위·데이터 종류 콤보 변경(T·D)에서 그 kind의 명령 nonce를 새 값으로 바꾼다(`_changed` `:1175`와 같은 형태). 다만 `_changed`·`invalidate_kind`는 부르지 않는다(C-G5). 그래서 T·D 전에 보낸 명령의 응답(오류·제안·commit 결과)은 `:1546-1550`(제안은 `:1565-1570`) 검사에서 버려진다(I7) | T·D 뒤 도착한 이전 문맥 응답의 적용 0: `_status_errors[kind]` 없음, status에 그 code 없음, 그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0. 응답 전 status는 CHECKING(C-G4)이고, view 응답 뒤에는 새 문맥의 FACT다 |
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

- **사건열 경계.** G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(eval GD-06 조건). 대안 L=3 전수(길이가 정확히 3)는 872행이고, 이를 G2A로 쓰면 단위 a는 980행, 전체는 1170행이다(r4 기준). 길이 2와 3을 모두 넣으면 1040행(단위 a 1148, 전체 1338)이다(`r3/recount.md`, `r3/factcheck-r2.md` P8·P9).
- **제외 X4와 현재 선택 재선택(재계산 A2).** X4(r1 `cases-draft.md:55`: 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX)는 문자 그대로 적용한다.
  - 그래서 첫 사건이 아닌 자리에서 현재 선택을 다시 고르는 전이가 남는다(N0의 `T.sN`, A1의 `T.sA` 등, G2A 8행·G2S seed 303의 2행).
  - 이 전이는 세대를 바꾸지 않는다(`privacy.py:1026-1039`, `changed`가 거짓이면 세대·캐시 불변, `_show_scope`만 다시 부름).
  - 추상 모델에서는 sel·pend·origin·err를 바꾸지 않고, status를 그 시점 캐시 사실로 다시 쓰는 전이로 둔다. T 뒤라면 캐시가 비어 있으므로(C-G4) CHECKING이다.
  - 현재 선택 재선택 전이만 제외하는 정의로 바꾸면 G2A는 160행, L=3 대안은 784행이 된다. P→origin까지 제외하면 152행·704행이다(pB 재계산). 문서 값은 168을 유지한다.
- **G2B 기대.**

| 문맥 사건 Cx | 기대 |
| --- | --- |
| 세대 변경(sA·sB·sN 변경) | 오류 지워짐 → CHECKING → 응답 뒤 FACT |
| T·D | 오류 지워짐, 응답 전 CHECKING. E·Cx·R 순서에서 T·D 뒤 도착하는 E2·E3 응답은 **버려진다(GD-23 A)**: 그 응답 뒤에도 status에 `SETTLEMENT_CONFIRMATION_REQUIRED`·`VAULT_WRITE_FAILED`가 없고 `_status_errors[kind]`가 비어 있으며, view 응답 뒤 새 문맥 FACT다. 해당 6행: E2·E3 × ECR × {stt-T, summary-T, summary-D} |
| 같은 선택 재선택, P→origin | 유지 |
| cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
| refresh | 기준선: `_action`이 지움(F1). 응답 뒤 FACT |

- **GD-23 A의 부수 결과(기록, 행 추가 없음).**
  - T·D 뒤에는 이전 문맥의 commit 결과 응답도 버려진다. 그래서 그 사이에 저장된 철회의 알림(`REVOCATION_PERSISTED` announce, `:1587-1603`)이 나오지 않는다. 저장된 사실은 다음 view 응답으로 보인다. 같은 일이 지금도 설정 변경(`_changed`)과 선택 세대 변경 때 일어나므로 새 위험은 아니다.
  - E3 key 저장은 provider·endpoint 단위라 T·D와 무관한 사실이다. A에서는 T·D 뒤 도착한 key 결과(`VAULT_WRITE_FAILED` 포함)가 status에 오르지 않는다. 이는 GD-03 조건(T·D 때 key 저장 오류도 지움)과 같은 방향이다. key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다 [미검증].
- **oracle.** r1 cases §3.1의 추상 모델(상태 sel·pend·origin·scope·fresh·err)과 손 단어표를 쓴다. `_render_scope`를 호출하거나 식을 복사하지 않는다. CHECKING은 "동의 정보 확인 중" 포함·"아직 완료되지 않았습니다" 미포함, ACTION_PENDING은 정확히 `:1732` 또는 `:1716` 문구다.
- **관측.** 사건 직후(이벤트 루프 전)와 settle 뒤를 관측한다. 응답 전 관측이 필요한 행은 `privacy_click`(클릭 전 settle)을 쓰지 않는다.
- **기존 시험 대응.** G02B-STATUS-00..19, G02-UI-FIX-20/21, G02B-CHECKING-00/01, G02B-GAP-00..39, `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T·GS05-G-9(r1 cases §5와 같음).
- **변이(필수 6):** MG1, MG2, MG3, MG4, MG6, MG7. 선택: MG5, MG8, **MG9(T·D 때 nonce 교체 제거 → G2B E2·E3 × ECR × T·D 6행이 검출)**. MG9는 C-G3b의 유일한 검출 변이지만 root 판정 GD-22a가 필수로 올린 것은 MG10·MG11뿐이므로 선택으로 둔다.
- **시험 파일.** 새 `tests/ui/test_gsp01a_consent_status_ui.py`에 `test_consent_scope_ui.py` helper를 import해 쓴다. 기존 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 하고, 실제 시간은 구현 때 잰다(eval R9). 동시 시험 프로세스는 2개 이하다.

### a.4 case ID 형식과 필수 변이 정의·검출 행(R3PB-03, r4)

아래 두 표는 하위 에이전트가 원 정의 문서에서 모은 것(`r4/research/mutant-defs.md` `2e428b72…`)이다. 내가 표본을 원 출처와 대조했고, "r4 고정"·"r4 주의" 표시는 내가 정한 것이다. 단위 절을 `docs/testing` 문서로 옮길 때 이 절도 함께 옮긴다. 행 번호(예: `:1546`)는 출처 문서의 인용이며 fb6c500 기준이다.

**case ID 형식.** 접두는 `GSP01{A,B,C}-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고·출처 |
| --- | --- | --- | ---: | --- | --- |
| G2A | `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}` | kind {stt, summary}, fact {F1, F2}, start {N0, A1}, e1 {sA, sB, sN, P, T}, e2 {sA, sB, sN, P, T, R} | 168 | `GSP01A-G2A-stt-F1-N0-sA.sB`, `GSP01A-G2A-summary-F2-A1-T.R` | (kind, fact, start)마다 21개다. 알파벳 Σ와 제외 X1~X4는 `cases-draft.md:48-55`에 있다. X4는 문자 그대로 적용한다(`r3/cases.md:69-73`) |
| G2B | `GSP01A-G2B-{err}-{order}-{kind}-{cx}` | err {E1, E2, E3}, order {ERCR, ECR}, kind {stt, summary}. cx는 E1이면 {sA, sB, sN-same, P-origin, T, cfg, refresh}, E2·E3이면 {sB, sN, sA-same, P-origin, T, cfg, refresh}이고, summary는 D를 더한다 | 90 | `GSP01A-G2B-E1-ERCR-stt-sA`, `GSP01A-G2B-E3-ECR-summary-D` | 3 × 2 × (7 + 8) = 90 |
| G2C | `GSP01A-G2C-{view}-{kind}` | view {locked, unavailable, deletedS, deletedL, tmpjournal}, kind {stt, summary} | 10 | `GSP01A-G2C-locked-stt`, `GSP01A-G2C-tmpjournal-summary` | |
| G2S | `GSP01A-G2S-{kind}-{fact}-{start}-s{seed}-{e1}.….{e8}` | kind {stt, summary}, seed {101, 202, 303, 404}. fact와 start는 seed로 정해진다(seed < 300 → F1, 홀수 seed → N0). 사건열은 seed별로 고정이다 | 8 | 아래 목록 | 생성은 `random.Random(seed)`로 Σ에서 길이 8을 뽑고, G2A 제외 규칙을 통과할 때까지 다시 뽑는다(`case_ids_r3.py`). 같은 seed는 두 kind에서 같은 사건열이다 |

G2S 8개 전체 목록:

- `GSP01A-G2S-stt-F1-N0-s101-T.sB.T.sN.P.sA.R.T`
- `GSP01A-G2S-stt-F1-A1-s202-sB.P.R.T.R.T.sB.P`
- `GSP01A-G2S-stt-F2-N0-s303-sA.sB.R.sB.sA.T.T.sN`
- `GSP01A-G2S-stt-F2-A1-s404-T.sB.T.P.sA.T.sB.R`
- `GSP01A-G2S-summary-…`: 위 4개에서 kind만 `summary`로 바꾼 것

**필수 변이 정의·검출 행.**

| 변이 | 한 줄 정의(무엇을 어떻게 바꾸나) | 검출 행 원문 | r3 검출 ID(후보 행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MG1 | `select_session`에 새로 넣는 status 갱신(선택 세대 변경 시 CHECKING 쓰기)을 지운다. 그러면 status가 이전 문맥 사실로 남는다 | G2A(sX 직후) / Tier A의 sX 직후 | 첫 사건이 sX인 G2A `GSP01A-G2A-*-*-{N0,A1}-s{A,B,N}.*` 80행. X4 때문에 첫 sX는 늘 선택 변경이다. 대표 `GSP01A-G2A-stt-F1-A1-sB.R` | C-G1(`r3/contract.md:148`) | `cases-draft.md:233`, `research/g02b.md:323` |
| MG2 | `selection_pending`에 새로 넣는 status 갱신(PENDING 정확 문구 쓰기)을 지운다 | G2A(P 직후) | P를 포함한 G2A 64행. 대표 `GSP01A-G2A-stt-F1-A1-P.R` | C-G2(`r3/contract.md:149`) | `cases-draft.md:234`, `research/g02b.md:324` |
| MG3 | 선택 세대가 바뀔 때 `_status_errors[kind]`를 지우는 문장을 지운다 | G2B / Tier B의 sA·sB·sN(변경) | `GSP01A-G2B-*-*-*-{sA,sB,sN}` 24행(E1: sA·sB, E2·E3: sB·sN). 대표 `GSP01A-G2B-E1-ERCR-stt-sA`. **r4 주의:** E2·E3의 ECR 순서 8행(`GSP01A-G2B-{E2,E3}-ECR-*-{sB,sN}`)은 세대 변경 뒤 도착한 worker 응답이 `:1546-1550`에서 버려져 오류가 처음부터 서지 않으므로 판별하지 못할 수 있다 [추론]. 판별 행은 E1의 두 순서와 E2·E3의 ERCR 순서다 | C-G3(`r3/contract.md:150`) | `cases-draft.md:235`, `research/g02b.md:325` |
| MG4 | 범위·데이터 종류 콤보(T·D) 변경 때 하는 캐시 view 무효화(`_views.pop`)를 지운다 | G2A(T 직후 " / 만료 ") | T를 포함한 G2A 72행. 대표는 fresh ACTIVE에서 T가 오는 `GSP01A-G2A-stt-F1-A1-T.R`(T 직후 scope_info에 " / 만료 " 없음, status CHECKING) | C-G4(`r3/contract.md:152`) | `cases-draft.md:236`, `research/g02b.md:326` |
| MG6 | 새 status 쓰기(선택·pending·T 경로)가 오류 우선을 무시한다. `_status_errors`가 있어도 사실·범주 문구를 쓴다 | G2B 같은 문맥 행 + 기존 GS05 | `GSP01A-G2B-*-*-*-{sN-same,sA-same,P-origin}` 24행(기대는 "유지"). 대표 `GSP01A-G2B-E2-ERCR-stt-sA-same`. 회귀: `test_privacy_ui.py:237-239`, GS05-S/U/V/T | C-G3·C-G6(`r3/contract.md:150`·`:154`) | `cases-draft.md:237`, `research/g02b.md:328` |
| MG7 | T 처리에서 `_changed`를 호출한다. 그러면 `invalidate_kind`에 이어 다음 `read_view`의 `revoke_pending`이 grant를 철회한다 | G2A/G2B의 "T 뒤 grant 유지" | T를 포함한 G2A 72행 + G2B Cx=T 12행. 대표 `GSP01A-G2A-stt-F2-A1-T.R`(LIBRARY active가 응답 뒤에도 ACTIVE여야 함) | C-G5(`r3/contract.md:153`) | `cases-draft.md:238`, `research/g02b.md:329` |

선택: MG5(동일 재선택 P→origin에서도 오류를 지움, `research/g02b.md:327`), MG8, MG9(T·D nonce 교체 제거 → `GSP01A-G2B-{E2,E3}-ECR-{stt-T,summary-T,summary-D}` 6행, GD-22b 판정 대기).
