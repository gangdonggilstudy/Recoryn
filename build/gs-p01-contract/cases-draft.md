# GS-P01 경우의 수 초안 — GUI 상태·경고·안전 선택

상태: **초안(DRAFT)**. [시험 경우의 수 설계](../../docs/testing/case-space.md) 형식을 따른다. 아래 행은 모두 **계획**이며 실행 집합 E=0이다. 정의·예시·생성 개수·실제 실행을 구별한다. 계약은 [contract-draft.md](contract-draft.md), 유일 case ID 열거는 `work/calc/case_ids.py` → `work/calc/case-ids.json`(raw `3f3a8853…`)이다. 기준 HEAD `cf1e561`. 작성 rcy-claude-p9(w5:p9, D06 Claude 세션), 자기 최종 승인 0.

권고안(contract-draft §5의 권고 열)을 기준으로 분모를 정했다. 결정이 바뀌면 해당 가족을 다시 계산한다. 대안 규모도 같은 스크립트가 낸다.

## 1. 요구·위험과 oracle 원칙

| 가족 | 요구(계약 ID) | 위험 | 등급 |
| --- | --- | --- | --- |
| G2A·G2B·G2C | C-G1~C-G6: status·scope_info는 현재 선택·문맥의 grant 사실과 맞고, 오류는 그 문맥에만 남는다 | 사용자가 다른 세션·범위의 "동의 활성"을 보고 전송 범위를 오해. 권한 우회는 아님(I1) | S3 |
| G05 | G05R-07: 삭제 결과 안내가 alert를 덮지 않는다 | 변이 생존(R05b·R05d)으로 회귀 미검출 | S3 |
| O1 | C-O1~C-O6: 실패 표시가 alert를 덮지 않고 결과는 별도 영역에 남으며, 삭제 실패 뒤 재조회 | 장치·저장 경고 은폐, 실패 결과 비가시, 오래된 대기 목록 | S3 |
| C16P·C16W | G01BR-16(c): PAUSED 미복원 안내 | 일시정지 구간이 복원된다고 오해 | S3 |
| RO2T1·RO2T2 | C-R1~C-R8: 읽기 실패 격리, 정지 가능 유지, 이전 세션 표시 잔류 0 | Qt slot 예외, 이전 세션 상세 오표시, busy 고착(OBS-1, S2 후보) | S3(OBS-1 재현 시 재판정) |
| L12 | G01BR-12: 수락 시간 정확 값과 저장 확정과의 구별 | 수락과 저장 확정 혼동, 저장 실패 은폐 | S3 |

공통 oracle 규약:

- 기대 문구는 이 문서와 계약 표의 **손 리터럴**이다. `_render_scope`, `_REFUSALS`, `_DELETION_REASONS`, `capture_status`, `track_health_lines`, `Task.SAFE_CODES`를 import하거나 호출해 기대값을 만들지 않는다.
- 시간·frame 기대는 정수 산술(frames×100/rate)로 손계산한다.
- 관측 시점은 사건 직후(이벤트 루프를 돌리기 전)와 settle 뒤를 구분한다. tick은 `timer.stop()` 뒤 `_tick()`을 직접 불러 결정적으로 만든다. 실제 timer 행은 대표 1행만 둔다.
- slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
- 저장 진실은 시험이 직접 부른 `library.pending_deletions()`·`get_session`·DB/journal/폴더 hash로 본다. 내부 호출 횟수 spy는 보조로만 쓴다.

## 2. 가족별 분모(Ω=F / E)

| 가족 / 계층 | 입력 분할·분모 산식 | Ω=F / E |
| --- | --- | --- |
| G2A / UI offscreen | kind{stt, summary} × fact 표{F1, F2} × 시작{N0, A1} × 사건열 L=2 21개(§3.1) | **168 / 0** |
| G2B / UI offscreen | 오류{E1, E2} × 순서{E·R·Cx·R, E·Cx·R} × 문맥 사건(stt 7 + summary 8) | **60 / 0** |
| G2C / UI offscreen | view 상태{locked, unavailable, deleted+S, deleted+L, `.tmp-` journal} × kind 2 | **10 / 0** |
| G05 / UI offscreen | alert{A0, A1} × 분기{NOT_FOUND, 대기·행 없음} = 4, 그중 A0×NOT_FOUND는 기존 G05-FIX2-0000 재사용 | **3 신규 / 0** (+재사용 1) |
| O1 / UI offscreen | 축소 33: K4×A4×F4 + K1×A4×{F1, F3, F4} + K3×{A0, A1, A2}×F2 + K2×{A0, A1}×F2 | **33 / 0** |
| C16P / unit(순수 함수) | control_mode=PAUSED × (storage_failed, ack_pending, failure) ∈ {F, T}³ | **8 / 0** |
| C16W / UI 실제 창 | 일시정지 완료 직후 / 다음 tick 뒤 / 재개 뒤 | **3 / 0** |
| RO2T1 / UI offscreen(주입) | Σ_r |X(r)|×|D(r)| + R1 다른 호출처 5 + R10 6(§3.6) | **94 / 0** |
| RO2T2 / UI 실제 손상 이력 | Q1~Q7(§3.7) | **16 / 0** |
| L12 / UI 실제 창 | L01~L12(§3.8) | **12 / 0** |
| 합계 | 신규 대표 행. 실제 pytest node 수는 구현 때 확정 | **407 / 0** (+재사용 1) |

대안(같은 스크립트): G2A를 L=3(X1~X4)으로 하면 872행, G02B 합계 942행. O1 전체 조합은 64행. RO2를 동기 guard(O1 방식)로 하면 T2의 Q4가 빠져 108행이다.

## 3. 가족별 입력 분할·경계·제외

### 3.1 G2A — 사건열(현재 선택·문맥의 사실과 표시 일치)

- **사건 alphabet** Σ = {sA, sB, sN, P, T, R}. sX = `select_session(X)`(sN = 선택 없음), P = `selection_pending()`, T = 범위 콤보 SESSION↔LIBRARY 전환, R = view 응답 적용(`settle_privacy` 1회).
- **fact 표**(fixture): F1 = SESSION(A) active만, F2 = LIBRARY active만. 선택 없음 + SESSION은 NONE.
- **시작 상태**: N0(선택 없음, settled), A1(A 선택, settled).
- **제외**(구성상 no-op 또는 실제 앱에서 같은 관측):
  - X1 첫 사건 R(시작이 settled라 no-op)
  - X2 RR(settle은 idle까지 돈다)
  - X3 PP(origin 보존, `privacy.py:1043-1044`)
  - X4 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX(generation 불변)
- **분모**: I별 N_2 = 21(전체 36에서 제외). 독립 재계산 `work/calc/enum_g02b.py`는 L=2 21, L=3 109, L=4 566(X5까지 제외하면 19, 92, 444)을 냈고, 조사 문서의 값과 같다.
- **ID**: `GSP01-G2A-{kind}-{F}-{I}-{e1.e2}`.
- **oracle**(시험 쪽 추상 모델, 구현 식 복사 금지): 상태 (sel, pend, origin, scope, fresh, err). 사건마다 아래 기대 범주를 계산하고 단어표로 단언한다.

| 사건 | 다음 상태 | 기대 status 범주 |
| --- | --- | --- |
| sX, X ≠ (pend ? origin : sel) | sel=X, pend=0, scope=S, fresh=0, err=∅ | CHECKING |
| sX, X = origin(pend=1) | pend=0 | err ? ERROR : (fresh ? FACT : CHECKING) |
| P | origin 보존, sel=N, pend=1 | PENDING |
| T | scope 반전, fresh=0, err=∅ | pend ? PENDING : CHECKING |
| R | pend면 그대로, 아니면 fresh=1 | pend ? PENDING : (err ? ERROR : FACT(F, sel, scope)) |

| 범주 | 단언(손 단어표) |
| --- | --- |
| ACTIVE | "동의 활성" 포함 |
| NONE | "동의 없음" 포함, "동의 활성" 미포함 |
| CHECKING | "동의 정보 확인 중" 포함, "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함(계약 C-G1과 같은 기준) |
| PENDING | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(GD-02 권고) |
| ERROR | 오류 code와 정확히 같음 |
| ACTION_PENDING(GD-07) | 정확히 "확인 중 · 아직 완료되지 않았습니다"(`privacy.py:1732`) 또는 "키 변경 접수됨 · 실제 완료 확인 중"(`:1716`). "동의 정보 확인 중"을 포함하지 않으므로 CHECKING과 구별된다 |

scope_info는 fresh이고 ACTIVE일 때만 " / 만료 "를 포함하고, fresh가 아니면 " / 동의 정보 확인 중"이며, pend이면 "선택 갱신 중"이다. 매 사건 뒤 관측하므로 관측 수는 168×2 = 336이다.

### 3.2 G2B — 오류 수명

- E1: 선택 없음 + SESSION에서 `_action(k, "grant")` → 동기 `CONSENT_REQUIRED`(시작 N0).
- E2: 미확인 상태 `_action(k, "settle")` → worker 응답 `SETTLEMENT_CONFIRMATION_REQUIRED`(시작 A1).
- 문맥 사건 Cx. N0 시작은 {sA, sB, sN(같음), P→origin, T, cfg, refresh}, A1 시작은 {sB, sN, sA(같음), P→origin, T, cfg, refresh}. summary는 데이터 종류 전환 D를 더한다.
- 순서 O ∈ {E·R·Cx·R, E·Cx·R}. E2의 E·Cx·R은 이전 세대 응답 무시(I7)를 다시 확인한다.
- 기대: 세대가 바뀌는 Cx와 T·D 뒤 오류 code가 status에 남지 않는다. 같은 선택 재선택·refresh 뒤에는 남는다. cfg는 기준선 행으로, 기존 `:1176` 동작(오류 제거 + "설정 변경 — 선택한 범위를 다시 허용하세요")을 그대로 단언한다.
- ID: `GSP01-G2B-{E}-{O}-{kind}-{Cx}`.

### 3.3 G2C — view 상태 범주

lock 점유(checking), unavailable, deleted+SESSION, deleted+LIBRARY, `.tmp-` journal(checking) × kind 2. 각 행은 A1(active)에서 다른 세션 C를 선택한 뒤 응답 전과 응답 뒤를 관측한다. 응답 뒤 기대는 각각 CHECKING, "전송 불가" 포함, "삭제 진행 중 — 전송 불가", LIBRARY 사실, CHECKING이다. 기존 G02-UI-FIX-06~11·G02B-CHECKING-00/01은 scope_info만 보므로 status 단언이 새로 생긴다.

### 3.4 G05 — 삭제 결과의 alert 우선

| ID | alert | 분기 | 기대 |
| --- | --- | --- | --- |
| GSP01-G05-A1-NOTFOUND | 장치 alert 표시 중(시험 리터럴 "장치 상태: GSP01_X") | NOT_FOUND(폴더만 있는 항목 삭제) | `warning == alert` |
| GSP01-G05-A1-NOROW | 같음 | 대기 + 목록 행 없음 | `warning == alert` |
| GSP01-G05-A0-NOROW | 없음 | 대기 + 목록 행 없음 | `warning == "삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."`(reason은 fixture 손 리터럴) |
| (재사용) G05-FIX2-0000 | 없음 | NOT_FOUND | `warning == "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다."` |

재감사 probe(`evidence/test_gsp01_reaudit_probe.py:384-432`)는 비정본 초안으로만 참고한다.

### 3.5 O1 — 공통 실패 표시

| 차원 | 동치류 |
| --- | --- |
| A: 완료 시 alert | A0 없음 / A1 표시 중·일회성(fixture) / A2 표시 중·tick 재주장(실제 `DesktopRecorder` health 또는 storage_failed) / A3 stale(`_alert_text`는 있으나 다른 안내가 덮어 표시 중 아님) |
| F: 실패 class | F1 임의 예외(비밀 canary 포함) / F2 SAFE code(`RecordingError("CAPTURE_ACK_PENDING")` 등) / F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` / F4 `StateConflict("DELETE_HISTORY_CONFLICT")` |
| K: 작업 class | K1 삭제(재조회 요구) / K2 종료 shutdown / K3 캡처 제어(stop·pause) / K4 기타(직접 `operation(fail)`) |

- **축소 근거**: 표시 규칙은 K와 독립이므로 K4가 A×F 전체를 덮는다. K별 고유 효과(K1 재조회·code, K3 `_capture_request` 해제·indicator, K2 tick·재조회 억제)만 K 행에서 본다. K2×A2는 구성이 무겁고 K2 다음 tick에 재주장이 없음을 기대값으로 두어 제외한다.
- **각 행의 관측 2개**: 완료 직후, 다음 `_tick()` 뒤.
- **기대**:
  - A1·A2: `warning == alert`.
  - A0·A3: warning에 실패 문구.
  - 모든 행: 결과 영역에 실패 문구.
  - F1: canary가 모든 표시 위젯에 없음.
  - K1×F3/F4: 결과 code가 닫힌 code로 나옴.
  - K1: 대기 목록·`deletion_status`·재시도 버튼 활성이 시험이 직접 부른 `library.pending_deletions()` 결과(또는 예외)와 맞음.
- ID: `GSP01-O1-{K}-{A}-{F}`.

### 3.6 RO2T1 — 단일 읽기 실패 격리(주입)

| 읽기 지점 | 위치 | 예외 X | 녹음 상태 D | 행 |
| --- | --- | --- | --- | ---: |
| R1 | `_update_controls` `:489`, 선택 slot `:755` 경로로 실행 | X1, X2, X3, X6, X7 | A, P, E | 15 |
| R1 다른 호출처 | `:460`, `:469`, `:479`, `:737`, `:1185` | X1 | A | 5 |
| R2 | 선택 `get_session` `:772` | X1, X2, X3, X6, X7 | N, A, E | 15 |
| R3 | 선택 `chunks` `:773` | X1, X2, X3, X4, X6, X7 | N | 6 |
| R4 | 선택 `ai_bridge.selection` → `content.load` | X1, X2, X5, X7 | N | 4 |
| R5 | `capture_health` `:794` | X1, X2, X3, X4, X6, X7 | N | 6 |
| R6 | `_tick` `ai_bridge.tick` `:1418` | X1, X2, X5, X7 | N, A | 8 |
| R7 | `_tick` `chunks` `:1436` | X1, X2, X3, X4, X6, X7 | A, P, E | 18 |
| R8 | `list_sessions` `:700` | X1, X6, X7 | N | 3 |
| R9 | `pause_resume` `:571` | X1, X2, X6, X7 | A, P | 8 |
| R10 | 복구·확정 callback `:895`·`:967` | X1, X2, X3 × {복구, 확정} | — | 6 |
| 합 | | | | **94** |

- X1 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`, X2 `StateConflict("Session has a deletion intent")`, X3 `KeyError`, X4 다른 ValidationError(손상 JSON·descriptor), X5 Content 전용 오류, X6 raw OSError, X7 `sqlite3.Error`. D: N 녹음 객체 없음, A 녹음 중, P 일시정지, E 끝난 뒤 session_id 유지.
- **제외와 사유**:
  - `_update_controls()` 호출처는 7곳(`:412`·`:460`·`:469`·`:479`·`:737`·`:755`·`:1185`)이다. `:755`(재감사가 재현한 선택 slot 경로)는 R1 15행이 덮고, 런타임 호출처 5곳은 R1 다른 호출처 행이 덮는다. 생성자 `:412`는 창 생성 직후 녹음 객체가 없어 `get_session`을 부르지 않으므로(`:487-488` 조건, 정적) 제외한다.
  - X8 `ValueError("Library is closed")`: 닫기 뒤에만 생기며 PRIV-QTIMER-S3 경계다.
  - R3·R4·R5 × D≠N: R1 guard와 독립이라 N 대표로 충분하다.
  - X5 × Content를 거치지 않는 지점: 발생 경로가 없다.
  - STARTING: busy라 R7을 건너뛰고 R1은 Q6이 덮는다.
  - R6b(`ai_bridge._live_tick`): GD-18로 범위 밖.
  - X2·X3 on R1·R7은 자연 발생하지 않지만(삭제·확정·재시도가 먼저 `recorder.recording=None`), guard가 타입과 무관해야 하므로 주입 행으로 남긴다.
- **기대(O-a~O-g)**:
  - slot 밖 예외 0.
  - 실패 선택의 details는 계약 C-R2 문구이고 "세션: <이전 id>"·"녹음 상태:"가 없다.
  - AI 패널은 비활성이고 `panel.session_id ∈ {None, 새 id}`이며 이전 내용이 없다.
  - 녹음 중(A·P)에는 정지 버튼이 활성이고 녹음·재개 버튼은 비활성이다(C-R3).
  - 실패 tick에서도 미터(fixture PCM 손계산값)·alert·indicator·삭제 대기가 갱신된다.
  - DB·journal·폴더 hash가 전후 같다.
- ID: `GSP01-RO2-T1-{R}-{X}-{D}`(호출처·callback 행은 `R1c`·`R10` 접두).

### 3.7 RO2T2 — 실제 손상 이력 상태열

| 행 | 내용 | 수 |
| --- | --- | ---: |
| Q1 | A 정상 → `.tmp-` 손상 → B 선택, D ∈ {N, A, E} | 3 |
| Q2 | Q1 + tick 3회 | 3 |
| Q3 | 손상 제거 → 명시 새로고침 → B 정상 표시, D ∈ {N, E} | 2 |
| Q4 | 빠른 A→B→C에서 B의 늦은 결과 폐기 {늦은 정상, 늦은 실패}. barrier로 순서 강제 | 2 |
| Q5 | 실패 상태에서 정지 클릭 → dispatch·busy 해제·닫기 가능, D ∈ {A, P} | 2 |
| Q6 | operation 시작 시 1회 일시 실패 → busy 고착 0 → 다음 조작 정상 {stop, close}. **수정 전 기준본에서 먼저 실행해 OBS-1 재현 여부를 기록** | 2 |
| Q7 | 성공 callback·inventory/pending complete 중 실패 → 요청 합치기 계속 {inventory, pending} | 2 |

손상 fixture는 기존 G05-UI-0057(`test_pending_deletion_ui.py:437-468`)의 `.tmp-` 기법을 재사용한다. 세대 검증 비동기 읽기의 형식은 `test_track_health_ui.py:251-300`과 G05-UIX-0001을 선례로 한다.

### 3.8 L12 — 수락 시간 label(48 kHz에서 480 frame = 0.01초)

| 행 | 입력 | 기대 `captured.text()` 정확 일치 |
| --- | --- | --- |
| L01 | 창만 연다 | `수락된 오디오: 없음` + accessibleName `트랙별 수락된 오디오 시간; 경과 시간과 다릅니다` |
| L02 | mic 48k 시작, 수락 0 | `수락된 오디오 (저장 확정과 별개): mic 0.00초` |
| L03 | mic 480×3 수락, 봉인 전(큰 chunk_frames) | `… mic 0.03초`, 시험이 읽은 `library.chunks` frame 합 0 |
| L04 | mic 48k 1440 + system 44.1k 882 | `… mic 0.03초 · system 0.02초`(rate·순서) |
| L05 | L03 → pause(1440 봉인) → resume → 480×2 | `… mic 0.05초` |
| L06 | L05 상태에서 busy tick | GD-15 권고: `… mic 0.05초`(감소 0). 현재 동작은 `… mic 0.02초` |
| L07 | L05 뒤 stop | `… mic 0.05초` 유지 |
| L08 | 480 수락 뒤 봉인 실패 주입 | `… mic 0.01초`, indicator `저장 오류 · 녹음 지속을 확인할 수 없습니다`, warning `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.`, "REC" 없음, 봉인 합 0 |
| L09 | L08에서 `_show_capture_status()`만 | indicator `저장 오류 · 확정된 원본 보존 · 종료 확인 필요` |
| L10 | 1 frame 수락 | `… mic 0.00초`(REC 여부와 독립) |
| L11 | R7 읽기 실패 중 tick | GD-15 권고: 마지막 값 유지 |
| L12 | 녹음 세션 삭제 뒤 | GD-15 권고: `수락된 오디오: 없음` |

- 경계: 소수 셋째 자리가 정확히 5인 값(예: 240/48000)은 float 표현에 따라 반올림이 갈리므로 fixture에서 쓰지 않는다.
- system 44.1 kHz 행은 source가 선택 포맷을 돌려줘야 한다. 기존 `ControlledSource`(`tests/integration/test_desktop_independent.py:26-66`)는 48 kHz 고정이라 fixture 확장이 필요하다.

### 3.9 C16P·C16W — PAUSED 안내

C16P 8행은 `CaptureProgress(control_mode="PAUSED", ...)`에서 (storage_failed, ack_pending, failure) 8조합의 기대를 손 우선순위 표로 둔다. 기대 우선순위는 storage_failed > ack_pending > failure > PAUSED다. 셋 다 거짓인 1행만 `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`이다. 기대 문구 4종은 손 리터럴이며 `capture_status`를 기대값 계산에 쓰지 않는다. C16W 3행은 실제 창에서 사용자 일시정지 완료 직후 indicator, 다음 tick 뒤, 재개 뒤 그 문구가 없음을 단언한다. G01BR-16(b)는 행을 만들지 않고 `test_recovery_ui.py:432`에 대응시킨다.

## 4. 상태열과 경쟁 순서

- **G02B 응답 순서**: view 조회는 단일 worker이고 응답은 queued signal이다. 이벤트 루프를 돌리기 전 관측은 결정적이다([조사] g02b §2). 경계 L=2 밖의 긴 사건열과 retry timer(50 ms)가 응답 전에 끼는 순서는 미검증으로 남긴다.
- **RO2 늦은 결과(Q4)**: 요청 B → 요청 C → 결과 B → 결과 C의 순서를 barrier로 강제한다. 결과 B가 C 요청 뒤 도착하면 버려야 한다. 두 결과의 상호 순서(B·C 중 누가 먼저 도착하는지) 2가지 중 "늦은 B"만 대표로 둔다. 다른 순서는 현재 선택과 일치하는 결과이므로 정상 행이 덮는다.
- **O1 완료 대 tick**: 실패 완료와 tick의 순서 2가지를 "완료 직후"와 "다음 tick 뒤" 두 관측으로 본다. 실제 timer 대표 1행(A2)을 따로 둔다.
- 긴 sleep을 쓰지 않는다. barrier·Event와 직접 `_tick()` 호출로 순서를 만든다.

## 5. 기존 시험과의 관계(재사용·회귀 기준)

| 기존 node | 관계 |
| --- | --- |
| `tests/ui/test_consent_scope_ui.py` G02B-STATUS-00..19(`:897-948`) | 같은 선택의 settle 뒤 status 단어표 선례. G2A의 범주 단어표와 같은 방식 |
| 같은 파일 G02-UI-FIX-20/21(`:670-742`), G02B-CHECKING-00/01(`:1096-1120`) | 응답 전 시점을 만들지만 scope_info만 본다. G2A·G2C가 status 단언을 더한다 |
| 같은 파일 G02B-GAP-00..39(`:951-1019`) | fixed_session 불변(I1) 회귀 |
| `tests/ui/test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, `tests/ui/test_secret_lifetime_ui.py` GS05-S/U/V/T, `tests/property/test_secret_lifetime_case_space.py` GS05-G-9 | 같은 문맥 오류 유지·이전 세대 무시 회귀(C-G3·I7) |
| `tests/ui/test_pending_deletion_ui.py` G05-FIX1-0006~0008, G05-FIX2-0000~0003 | alert 우선·NOT_FOUND 문구 회귀. FIX2-0000은 G05 가족 재사용 행 |
| `tests/ui/test_desktop_ui.py:67-68`, `tests/integration/test_desktop_independent.py:531`·`:691` | alert 없는 실패 문구가 warning에 남는다는 C-O2 회귀(바꾸지 않음) |
| `tests/ui/test_capture_start_ui.py` G07-FIX1-WINDOW-01~04(`:379-466`), G07 실창(`:505-575`), G07-V cube(`:42-53`) | indicator·REC 회귀. L·C16 행을 같은 파일에 둘 때 helper 재사용 |
| `tests/ui/test_track_health_ui.py:214-248`·`:251-300` | 실창 조립과 세대 검증 worker 선례 |
| `tests/ui/test_recovery_ui.py:432` | G01BR-16(b) 대응 |
| `build/priv-qtimer-s3/` 후보 QT-S3-05/06 | PRIV-QTIMER-S3가 먼저 공개되면 그 행도 회귀 기준 |

수집 기준(이 세션, cf1e561 사본, collect-only): `test_consent_scope_ui` 292, `test_pending_deletion_ui` 72, `test_recovery_ui` 31, `test_capture_start_ui` 493, `test_track_health_ui` 43, `test_desktop_ui` 8, `test_privacy_ui` 18. 신규 407행을 이 수에 합산하지 않는다.

## 6. 분모 밖·미검증 범위

- G2A는 사건열 길이 L=2까지만 전수다. L≥3은 미검증이다(대안 872행).
- O1은 축소 33행이다. K2×A2와 K별 A×F 전체 조합은 표시 규칙의 K 독립성 가정에 기댄다(대안 64행).
- RO2T1은 주입 행이다. 자연 발생 순서는 T2의 대표 행만 덮는다.
- 실제 장치 alert 재주장은 A2와 실제 timer 1행으로만 본다.
- G02B ⑤⑥⑦, R6b, `content.load` 내부, alert 수명 변경, `list_sessions` worker 이전은 분모에 없다(계약 §6).

## 7. 변이 계획(실행 0)

정상본이 통과한 뒤 소유 사본에서 한 번에 하나씩 적용한다. import·수집 오류·timeout은 INVALID로 세고 검출로 세지 않는다. **필수 24**는 아래 표이고, 나머지 15(MG5·MG8, MO-6·MO-9, R05x, MC-3, M4~M7·M9·M12·M13·M14·M16)는 선택이다(전체 39).

| ID | 변이 | 죽여야 할 가족 |
| --- | --- | --- |
| MG1 | `select_session`의 status 갱신 제거 | G2A(sX 직후) |
| MG2 | `selection_pending`의 status 갱신 제거 | G2A(P 직후) |
| MG3 | 세대 변경 때 `_status_errors`를 지우지 않음 | G2B |
| MG4 | T·D 때 캐시 무효화 생략 | G2A(T 직후 " / 만료 ") |
| MG6 | 새 status 쓰기가 오류 우선을 무시 | G2B 같은 문맥 행 + 기존 GS05 |
| MG7 | T가 `_changed`를 호출 | G2A/G2B의 "T 뒤 grant 유지" |
| R05b | `_delete_result` 대기·행 없음 `_announce` → `setText`(단독) | G05-A1-NOROW |
| R05d | NOT_FOUND `_announce` → `setText`(단독) | G05-A1-NOTFOUND |
| MO-1 | `failure`를 직접 `warning.setText`로 되돌림 | O1 A1·A2 |
| MO-2 | 결과 영역 쓰기 제거 | O1 전 행 |
| MO-3 | guard 반전 | O1 A0 |
| MO-4 | "표시 중" 비교 없이 `_alert_text is not None`만 검사 | O1 A3 |
| MO-5 | 삭제 실패 재조회 제거 | O1 K1 |
| MO-7 | 삭제 이력 code 매핑 제거 | O1 K1×F3/F4 |
| MO-8 | 매핑을 넓혀 임의 예외 문자열 통과 | O1 F1 canary |
| MC-1 | PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다" 제거 | C16P·C16W |
| MC-2 | PAUSED 분기 우선순위 이동 | C16P |
| M1 | `_update_controls` guard 제거 | RO2T1 R1, Q6 |
| M2 | 조회 실패 시 정지까지 비활성 | RO2T1 R1(A·P), Q5 |
| M3 | 실패 분기에서 details 갱신 생략 | RO2T1 R2·Q1 |
| M8 | 비동기 결과의 세대 비교 제거 | Q4 |
| M10 | 실패를 빈 chunks·정상 상세로 대체(허용 처리) | RO2T1 R2/R3, O-g |
| M11 | captured의 epoch 비교 반전 | L05 |
| M15 | `:1430` 문구 교체 또는 순서 교환 | L08·L09 |

정상/변이 명령, 소스 hash, 실패 node, case ID를 기록한다. 일부 변이의 결과를 전체 mutation coverage라고 부르지 않는다.
