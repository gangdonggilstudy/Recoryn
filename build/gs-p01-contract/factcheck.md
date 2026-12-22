FACTCHECK: MISMATCH 1 / NOT_FOUND 1 / OVERSTATED 6 / MATCH 77

# GS-P01 계약·경우의 수 초안 사실 대조

- 대상: `contract-draft.md` sha256 `de541de7c4c72a0bf60dffaa1fc6255eab4ba4aeaf0e4092596a132944dd3d28`, `cases-draft.md` sha256 `14e1c19bcdca216823aa31b358a6796bf65914f922d2662f725ba5e9698e3930`
- 기준: HEAD `cf1e561`. `git diff --stat cf1e561 -- src tests` 출력 없음(작업 트리 src/tests = HEAD).
- 방법: 정적 읽기, grep, sha256, JSON 읽기만 했다. pytest·probe·변이·`case_ids.py`/`enum_g02b.py`는 실행하지 않았다. 분모는 손으로 다시 셌다(아래 §3).
- 판정 기준: 행 번호는 ±2행까지 MATCH로 본다. 따옴표 안 문구는 글자 단위로 대조했다. [조사] 항목도 확인한 것은 판정에 넣었다.
- 작성: 사실 대조 하위 에이전트(이 파일만 씀). 독립 검토나 최종 승인이 아니다.

## 1. 문제 항목

| # | 초안 | 문장 일부 | 판정 | 원문 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| P1 | cases-draft.md:127, :37 | "R1 호출처 \| `:460`, `:469`, `:479`, `:737`, `:1185` \| X1 \| A \| 5" | **MISMATCH**(호출처 열거 불완전) | `main.py`의 `_update_controls()` 호출은 7곳이다: `:412`(생성자), `:460`, `:469`, `:479`, `:737`, **`:755`**(`_session_selected`), `:1185`. 초안은 `:412`와 `:755`를 뺐고 제외 사유도 적지 않았다. `:755`는 재감사가 재현한 결함 지점이다(`report.md:31` ①, `probe-probe-head.json` `r2o2_after_recording.select_excepthook` = `ui/main.py:755:_session_selected > ui/main.py:489:_update_controls`) | 두 가지 중 하나로 고친다. (a) `:755`(그리고 녹음 객체를 넣어 생성하는 `:412`)를 호출처 행에 넣고 분모를 다시 센다(5→7이면 RO2T1 96, 합계 409). (b) R1×{A,P,E} 15행이 `:755` 선택 경로로 구동된다고 명시하고, `:412`는 왜 빼는지 제외 사유를 적는다 |
| P2 | contract-draft.md:14 | "이 계약에 넣은 핵심 사실은 내가 원문 행을 다시 읽어 확인했다(report.md "직접 확인" 절)" | **NOT_FOUND** | `build/gs-p01-contract/`에는 report.md가 없다(`ls`: cases-draft.md, collect-ui.txt, contract-draft.md, research/, work/). 초안이 인용한 report.md는 `build/gs-p01-reaudit/report.md`뿐이다. 그 "직접 확인" 절(`report.md:65-77`)은 재감사 세션(rcy-claude-p8)의 확인 기록이지 이 계약 작성자의 기록이 아니다 | 작성자 보고서를 따로 낼 계획이면 경로를 적는다(예: `build/gs-p01-contract/report.md`, 작성 예정). 아니면 이 계약 안에 직접 확인한 행 목록을 둔다 |
| P3 | contract-draft.md:5 | "작업 트리의 src/tests는 HEAD와 같음을 `git diff --stat cf1e561 -- src/recoryn/ui/`로 확인" | **OVERSTATED**(근거 범위) | 사실 자체는 맞다(`git diff --stat cf1e561 -- src tests` 출력 없음). 하지만 적힌 명령은 `src/recoryn/ui/`만 보므로 "src/tests" 전체 주장을 뒷받침하지 못한다. 초안은 `app/desktop.py`·`app/status.py`·`storage/library.py`·`tests/*`도 인용한다 | 명령을 `git diff --stat cf1e561 -- src tests`로 바꾸거나, 주장을 `src/recoryn/ui/`로 좁힌다 |
| P4 | contract-draft.md:37 (I5) | "표시 변경은 DB·journal·미디어를 바꾸지 않고 삭제된 세션을 되살리지 않는다 \| 계획 R2-O2 행" | **OVERSTATED**(근거 불일치) | 계획 R2-O2 행(`s3-bundle-plan.md:33`)에는 "손상 이력을 허용으로 처리하면 안 된다", "이전 세션 편집·AI 상태 격리", "GUI에서 journal 전체 열거를 새로 호출하지 않는다"만 있다. "되살리지 않는다"와 가장 가까운 원문은 제품 주석 `main.py:776-777`("Selection is an observation, never permission to resurrect a row")이다. DB·journal·미디어 불변은 계획 문언에 없다 | 근거를 `main.py:776-777`(그리고 I3과 같은 C00 결정 ②)로 바꾼다. 또는 "이 계약에서 새로 정하는 요구"라고 표시한다 |
| P5 | contract-draft.md:62 (C-G5) | "(`_changed`는 `revoke_pending`을 부른다 [조사] g02b §5.5)" | **OVERSTATED**(호출 관계 축약) [조사] | `_changed`(`privacy.py:1172-1180`)는 `revoke_pending`을 직접 부르지 않는다. `backend.invalidate_kind`(`:1178` → `:305-310`)가 `_changes[kind]`를 표시하고 `_request_view`(`:1180`)를 부른다. 그 뒤 worker의 `read_view`(`:350`)와 `prepare_action`(`:372`)이 `revoke_pending`(`:312-330`)으로 이 패널이 만든 grant(`self.granted[kind]`)를 철회한다. 조사 원문(`research/g02b.md:350`)은 "부르면 `revoke_pending`이 grant를 철회한다"로, 간접 관계로 적었다 | "`_changed`는 `invalidate_kind`로 표시를 남겨, 다음 worker `read_view`의 `revoke_pending`(`privacy.py:350`, `:312-330`)이 이 패널의 grant를 철회하게 한다"로 바꾼다 |
| P6 | contract-draft.md:81 | "시제품은 같은 `failure` 첫머리에 `if not a11y.alive(self): return`을 넣고 … 같은 hunk라 충돌한다" | **OVERSTATED** | `prototype-main.diff`의 guard는 `failure` 첫머리가 아니다. `self._tasks.discard(task)`와 `self.busy = False` 뒤에 들어간다(조사 `warning.md:177`도 "bookkeeping 직후"로 적었다). 이 hunk(`@@ -466,12 +466,15 @@`)는 원본 466-477행만 덮는다. R2-O1의 대상인 `:478` `warning.setText`는 이 범위 밖이고, 그 사이에 바뀌지 않는 475-477행이 있다. 그래서 텍스트 충돌은 확정이 아니다. 확실한 것은 의미 의존이다. 새로 넣는 Qt 접근은 alive guard 뒤에 있어야 한다 | "같은 `failure`의 bookkeeping 직후에 guard를 넣는다. R2-O1의 새 Qt 접근(결과 영역·재조회)은 그 guard 뒤에 와야 하므로 순서에 의존한다. 텍스트 충돌 여부는 구현 diff에 따른다"로 바꾼다 |
| P7 | contract-draft.md:99 | "`:1418` `ai_bridge.tick()`과 `:1436` `library.chunks(...)`는 보호가 없다. 실패하면 그 tick의 나머지(alert·indicator·captured·미터·삭제 대기)가 건너뛰어진다" | **OVERSTATED**(경미) | `:1418`이 실패하면 괄호 안 항목이 모두 빠진다. 그러나 `:1436` 실패 때 alert와 indicator는 이미 `:1420-1435`에서 갱신된 뒤다. 빠지는 것은 captured(`:1447`), 미터(`:1448-1451`), 삭제 대기(`:1452-1454`)뿐이다. probe도 두 지점을 따로 기록했다(`r2o2_after_recording.tick_errors`) | 두 지점을 나눠 적는다: "`:1418` 실패면 장치 alert 이하 전부, `:1436` 실패면 captured·미터·삭제 대기" |
| P8 | cases-draft.md:72, :75 (contract-draft.md:57, GD-07 관련) | CHECKING = "확인 중" 포함, "동의 활성"·"동의 없음"·"전송 불가" 미포함 / ACTION_PENDING = "아직 완료되지 않았습니다" 또는 "실제 완료 확인 중" 포함. "CHECKING과 구별" | **OVERSTATED**(단어표로 구별되지 않음) | 제품 문구 `"확인 중 · 아직 완료되지 않았습니다"`(`privacy.py:1732`)와 `"키 변경 접수됨 · 실제 완료 확인 중"`(`:1716`)은 둘 다 "확인 중"을 포함한다. 금지어 셋도 없다. 그래서 cases의 CHECKING 단어표는 이 두 문구도 CHECKING으로 받아들인다. 한편 계약 C-G1은 CHECKING을 "동의 정보 확인 중" 포함으로 정해 cases와 기준이 다르다 | CHECKING 기준을 계약 C-G1과 같이 "동의 정보 확인 중" 포함으로 좁힌다(`privacy.py:1103`). 아니면 CHECKING에 "아직 완료되지 않았습니다"·"실제 완료" 미포함을 더한다 |

### 참고(판정은 MATCH, 표기만 손볼 것)

- contract-draft.md:78 `operation(delete, done=_delete_result)`(`:1025`): 원문은 `self.operation(delete, lambda value: self._delete_result(value[0], value[1], start))`다. 의미는 같지만 backtick 안 의사 코드가 원문처럼 보인다. "축약"이라고 표시하기를 권한다.
- contract-draft.md:119 `"수락된 오디오 (저장 확정과 별개): " + " · ".join(f"{track} {previous + frames / fmt.sample_rate:.2f}초")`: 원문(`:1438-1447`)은 `times` 목록을 반복문으로 만든 뒤 join한다. 문자열 리터럴은 정확하다. 축약 표기다.
- contract-draft.md:49 "status를 두다" → "status는 그대로 둔다"(오탈자).
- cases-draft.md:85 "기존 `:1176` 동작(오류 제거 + "설정 변경 — …")": 오류 pop은 `:1176`, 문구는 `:1179`다(같은 함수 `:1172-1180`). `:1176-1179`로 적으면 정확하다.
- cases-draft.md:188 `ControlledSource`(`test_desktop_independent.py:26-66`): 클래스는 `:26-77`이다. 48 kHz 고정의 근거는 `:22` `_FORMAT = AudioFormat(48_000, 1)`과 `:56` `return _FORMAT`이다.
- cases-draft.md:211 G07 실창 `:505-575`: 함수는 `:505-585`까지다(시작 행은 맞음).
- cases-draft.md:208 "GS05-G-9": 실제 ID는 `GS05-G-9-{0..5}`(`test_secret_lifetime_case_space.py:164`)다. sink 9 가족의 약칭이다. 본문 `:363-386`은 같은 문맥의 오류 유지와 이전 세대 응답 무시를 단언하므로 인용 취지에 맞는다.
- contract-draft.md:3 배정 ID `GS-P01-CONTRACT-DRAFT`는 `docs/collaboration/assignments.md`에 없다. 발송 스크립트 `build/d06-onboarding/send_assign_r3.py:51`에만 있다(초안이 배정표를 근거로 들지는 않았다).

## 2. MATCH 요약

### contract-draft.md (46건)

| 항목 | 근거 |
| --- | --- |
| 재감사 raw hash `414ae1d9…59962`, CLOSED 0 / PARTIAL 3 / OPEN 3, 항목별 판정 6개(:20-25) | sha256 일치. `report.md:1`, `:28-33` |
| 계획 §4 P01 행·§5 ui/main.py 행 | `s3-bundle-plan.md:58`, `:77` |
| 배정표 543 ①②④⑤ 문언, 118 PRIV-QTIMER-S3 `OPEN_S3_OBSERVATION`·미배정 | `assignments.md:543`, `:118` |
| 작성 이력(계획 = w5:p8 Codex, 재감사 = rcy-claude-p8) | `assignments.md:543`, `report.md:9-10` |
| (b) 대응 `test_recovery_ui.py:432`, `:34` `DEFAULT_WARNING`, 제품 `main.py:288` | 원문 일치 |
| I1(계획 G02B-01 행·G02B-GAP), I2 `main.py:1187-1191`, I3(C00 ②·계획 R2-O2), I4(재감사 §2·readmodel §2.3), I6 `tasks.py:68-84`·`test_desktop_ui.py:67`, I7 `privacy.py:1524-1530`·`:1546-1550`, I8(계획 :33·:77) | 각 행 확인 |
| grant 사실로 status를 다시 쓰는 곳은 `:1544` 하나 | 그 밖의 `status.setText`는 `:1179`(설정 변경), `:1556`·`:1585`·`:1735`(오류), `:1716`·`:1732`(동작 대기)뿐이다 |
| `select_session :1026-1039`, `_retry_scope_views :1052-1054`, `_show_scope :1510-1512 -> str`, 콤보 `:911-914` | 원문 일치 |
| `selection_pending :1041-1050`의 "선택 갱신 중 — 전송 불가"(`:1050`), `:1076` "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다" | 글자 단위 일치 |
| `_status_errors` pop은 `:1176`·`:1682`뿐 | grep 결과 pop 2곳 |
| ④ `_views.clear() :1031`. probe `g02b01_library_{stt,summary}.immediate` = "동의 활성 — 실행 준비 시 세션·권한을 다시 확인합니다" / "현재 라이브러리의 현재·새 세션 / … / 만료 …". probe는 settled만 단언하고 PASS | `probe-probe-head.json`, `test_gsp01_reaudit_probe.py:152-161`, `run-probe-head.log:399-400` |
| `_delete_result :1027-1060`, 대기·행 없음 `:1044-1048`, NOT_FOUND `:1049-1052`, 두 문구, `_REFUSALS` `:71` | 글자 단위 일치 |
| G05-FIX2-0000(`test_pending_deletion_ui.py:796-797`)이 tests/ui의 유일한 NOT_FOUND 단언이고 alert가 없다 | grep `세션을 찾을 수 없습니다\|NOT_FOUND` → `:814` 1건 |
| 대기·행 없음 문구 단언 0건 [조사] | "아직 삭제되지 않았습니다"·"목록을 다시 확인합니다"·"삭제 대기 · " grep 0건. `test_live_ui.py:334`의 "삭제 대기"는 행이 있는 분기(`_show_pending_deletions(announce=True)`, `main.py:1214`)다 |
| `operation() :454-484`, `:478` 정확 문구, guard `:1189` | 원문 일치 |
| 장치 alert 재주장: `desktop.py:357-359`(비우지 않음), `:124-126`(start에서만 clear), `main.py:1420-1421` | `_health.clear()`는 `:126` 1곳(`:232`는 256개 상한 pop) |
| 삭제 성공은 `_adopt_pending`(`:1037`)·`refresh_sessions`(`:1055`), 실패는 재조회 0 | `failure :472-480`. probe `r2o1_failed_delete.requery_calls_after_failure` 0/0 |
| `SAFE_CODES :20-60`에 `DELETION_HISTORY_UNAVAILABLE`·`DELETE_HISTORY_CONFLICT` 없음 | `tasks.py:20-61` |
| `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531`·`:691` "ACK_PENDING" | 원문 일치 |
| C-O5 직접 `warning.setText` 10곳(`:434 :436 :530 :542 :561 :807 :899 :971 :997 :1466`) | grep 결과 `:478`(failure)·`:1191`(_announce)·`:1458`(_alert)을 빼면 정확히 이 10곳 |
| try `:771-782`(blame 494342a), `except (KeyError, ValueError, OSError)`, `:755`는 try 앞, `:489`, `:794`는 try 뒤, sqlite3.Error 미포착, `_observe_pending :1066` | 원문과 `static-greps.txt` blame |
| `ai_bridge.py:1388-1390` 선대입, `content.py:311` 선대입 | 원문 일치. probe traceback `ai_bridge.py:1391`·`content.py:312` |
| `:459` busy=True → `:460` `_update_controls()` | 원문 일치 |
| `capture_progress()`(`desktop.py:81`), `main.py:1383` | 원문 일치 |
| GS-P11b 재사용 `gs11-deletion-history-scale-cases.md:380` | 원문 일치 |
| C-R2 문구 `:779-781`, `_delete_result :1056-1060` 패턴 | 원문 일치 |
| C-R5 `:571`, `:895`, `:967` | 원문 일치 |
| C-R6 ValidationError·StateConflict는 ValueError 계열 | `domain/__init__.py:25`, `:29` |
| §3.5 `:270` 초기 문구, `:1438-1447`, previous = 다른 epoch의 봉인 chunk, frames = 현재 epoch `accepted_frames`(`recording.py:264-268`에서 epoch마다 0), busy이면 `chunks=[]`(`:1436`), `:1424`, `status.py:29-30`, `:1430`, `:1431` | 원문 일치 |
| "수락된 오디오"·"녹음 지속을 확인할 수 없습니다"·창 `.captured` 단언 0건 | grep 0건. `.captured`는 `tests/property/test_publication_case_space.py`의 다른 객체에만 있다 |
| PAUSED 문구 `status.py:37-38`, 우선순위 storage_failed > ack_pending > failure > (START_FAILED) > PAUSED, 단언 0건 | `status.py:28-38`. "중단 구간은 복원되지 않습니다"·"Ⅱ" tests grep 0건 |
| 절전 복귀 `main.py:436-439` | 원문 일치 |
| GD-06 238(168+60+10)·942(872+60+10), GD-22 필수 24·전체 39 | 산술 일치 |
| OBS-1 `:457-460`·`:1465-1467`·`:1469-1498`, OBS-2, OBS-3, OBS-4 `ai_bridge.py:389-395`·`library.py:1124-1139`([조사] 확인: `ValidationError(_HISTORY_UNAVAILABLE)` `:1137`), OBS-6 `main.py:486-492`·`recording.py:248-254`, OBS-7(`report.md:63`. `desktop.py:361-372`도 StateConflict만 처리) | 원문 일치 |
| §7 UI 7모듈 collect-only 957 node | `collect-ui.txt` 끝 "957 tests collected". 모듈별 합계 일치 |
| 직렬 PRIV-QTIMER-S3 → GS-P01(b) → G-P16b → P10, G-P08 push(31bc88b) | `report.md:50`, `:8` |

### cases-draft.md (31건)

| 항목 | 근거 |
| --- | --- |
| `case-ids.json` raw `3f3a8853…` | sha256 `3f3a88532c9e97a68fc7860f6d66c324ea4c89f961b9cc0b2da94f7b9f84449d` |
| 가족별 수 G2A 168, G2B 60, G2C 10, G05 3, O1 33, C16P 8, C16W 3, RO2T1 94, RO2T2 16, L12 12, 합계 407, 재사용 1 | `case-ids.json` `counts`·`total_new`·`reused_existing` |
| 대안 872 / 942 / 64 / 108 | `case-ids.json` `alternatives`(G2A_L3_X1_X4, G02B_alt_total, O1_full, RO2_O1_variant). 108 = 94 + (16 − Q4 2) |
| 표 산식: G2A 2×2×2×21, G2B 2×2×(7+8), G2C 5×2, O1 16+12+3+2, RO2T1 행별 15·5·15·6·4·6·8·18·3·8·6 = 94, RO2T2 3+3+2+2+2+2+2 = 16 | 손계산과 `case_ids.py` 일치 |
| 사건열 L=2 21, L=3 109, L=4 566, X5 포함 19 / 92 / 444, 조사 문서 값 | 전이 계수로 손계산(T 뒤 6갈래, 나머지 5갈래, X5면 P 뒤 3갈래, 첫 사건 4갈래). `research/g02b.md` §5.3 표(282-284행)와 일치 |
| X3 origin 보존 `privacy.py:1043-1044`, 모델 "X ≠ (pend ? origin : sel)" | `privacy.py:1027-1028` |
| 관측 수 168×2 = 336 | 산술 |
| G2B 문맥 사건 목록 | `case_ids.py` `CX`와 일치 |
| E1 동기 CONSENT_REQUIRED, E2 worker SETTLEMENT_CONFIRMATION_REQUIRED | `privacy.py:1070`·`:1733-1735`, `:448`·`:287`. `test_privacy_ui.py:292` |
| G2C 응답 뒤 기대(checking·"전송 불가"·"삭제 진행 중 — 전송 불가"·LIBRARY 사실·checking) | `_render_scope :1097-1109`. `.tmp-` → "확인 중"(`test_consent_scope_ui.py:590-601`) |
| G05 표의 두 정확 문구 | `main.py:1047`, `:71` |
| probe `test_gsp01_reaudit_probe.py:384-432` | G05R-07 두 함수 |
| F2 `RecordingError("CAPTURE_ACK_PENDING")` ∈ SAFE_CODES, F3 ValidationError·F4 StateConflict 타입 | `tasks.py:38`. `library.py:1137`, `:3397` 등 |
| RO2T1 위치 `:489 :772 :773 :794 :1418 :1436 :700 :571 :895 :967`, R4 경로 | 원문 일치. `ai_bridge.py:474` `panel.load` |
| X1·X2 리터럴, X8 `ValueError("Library is closed")` | `library.py:1137`, `:1139`, `:791` |
| "삭제·확정·재시도가 먼저 recording=None" | `main.py:1021`, `:944`, `:1261` |
| STARTING은 busy라 R7을 건너뜀 | `:1436` `[] if self.busy` |
| G05-UI-0057 `:437-468`(`.tmp-g05`), G05-UIX-0001, `test_track_health_ui.py:251-300` | 원문 일치 |
| L 표 문구(L01 accessibleName `main.py:271`, L08 indicator `:1430`·warning `:1431`, L09 `status.py:30`)와 값(1440/48000 = 0.03, 882/44100 = 0.02, 0.03+0.02 = 0.05, busy 0.02, 1/48000 → 0.00, 240/48000 = 0.005) | 원문과 산술 일치 |
| `ControlledSource` 48 kHz 고정 | `test_desktop_independent.py:22`, `:56` |
| C16P 우선순위·PAUSED 문구·4종 | `status.py:28-38` |
| retry timer 50 ms, 단일 worker [조사] | `privacy.py:829`, `:237` |
| G02B-STATUS-00..19 `:897-948`, G02-UI-FIX-20/21 `:670-742`(scope_info만), G02B-CHECKING-00/01 `:1096-1120`(scope_info만), G02B-GAP-00..39 `:951-1019`, G02-UI-FIX-06~11(`:573-610`, status 단언 없음) | ID 생성 `test_consent_scope_ui.py:71-82`, 본문 grep |
| `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T | 원문 일치 |
| G05-FIX1-0006~0008, G05-FIX2-0000~0003 | `test_pending_deletion_ui.py:697-890` |
| G07-FIX1-WINDOW-01~04 `:379-466`, G07-V `:42-53` | 원문 일치 |
| `test_track_health_ui.py:214-248` | 원문 일치 |
| QT-S3-05/06 | `build/priv-qtimer-s3/case-space-draft.md:41-42` |
| collect 수 292 / 72 / 31 / 493 / 43 / 8 / 18 | `collect-ui.txt`(sha256 `16a6e8a4…`) 모듈별 node 수 |
| 변이 필수 24 + 선택 15 = 39 | 표 행 수와 괄호 목록 |
| "선택 없음 + SESSION은 NONE" | probe `g02b01_cleared_stt.settled` = "동의 없음 — …" |

## 3. 확인하지 못한 범위

- 실행 검증 없음. collect 수는 기존 `collect-ui.txt`만 읽었다. probe 관측은 재감사 JSON과 로그를 읽은 것이다. `enum_g02b.py`와 `case_ids.py`는 돌리지 않고 손으로 다시 셌다.
- blame(494342a, 5dda553)은 재감사 `static-greps.txt`에 기댔고 다시 돌리지 않았다.
- `research/*.md`의 내용은 초안이 인용한 절만 대조했다. 조사 문서 자체의 정확성은 감사하지 않았다.
- 초안의 설계 판단은 대조하지 않았다. 권고안 타당성, oracle 독립성, 분모 충분성, push 단위 분할, `docs/testing/case-space.md` 형식 준수가 여기에 든다. 위 P1·P8은 사실 오류로 보이는 부분만 적었다.
- 초안 머리의 역할·세션 표기(rcy-claude-p9, w5:p9, D06 예외)와 배정 수신 기록은 확인하지 않았다. 배정 ID 발송 스크립트 1건만 확인했다.
- 원 검토 문서(`g02b-consent-panel-review.md`, `g05-pending-deletion-review.md`)는 열지 않았다. 초안도 직접 인용하지 않았다.
