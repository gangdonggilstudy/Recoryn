# GS-P01 GUI 상태·경고·안전 선택 — 계약 초안

상태: **초안(DRAFT)**. root 결정 전이며 제품·시험 코드 변경은 0이다. 배정 GS-P01-CONTRACT-DRAFT(root rcy-claude04 → rcy-claude-p9). 작성 rcy-claude-p9(w5:p9, D06 Claude 세션). 계획 `docs/implementation/s3-bundle-plan.md`는 같은 pane w5:p8의 이전 Codex 세션이, 재감사는 rcy-claude-p8이 썼다. 같은 모델(Claude) 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외). 자기 결과를 최종 승인하지 않는다.

기준은 HEAD `cf1e561`이다(작업 트리의 src·tests는 HEAD와 같음을 `git diff --stat cf1e561 -- src tests` 차이 0으로 확인). 아래 파일:행은 모두 이 기준이다. 경우의 수·분모·oracle·변이는 [cases-draft.md](cases-draft.md)에 있다.

입력:

- 재감사 `build/gs-p01-reaudit/report.md` raw `414ae1d96e1535eb6d0d87999cf5f4eb164e6c61366e0d3fc79c721b2b959962`(CLOSED 0 / PARTIAL 3 / OPEN 3)
- 계획 `docs/implementation/s3-bundle-plan.md`의 P01 행(§4)과 `ui/main.py` 직렬 행(§5)
- 배정표 `docs/collaboration/assignments.md` 543행 GS 행 APPROVED: ① 16항목·후속 10단위 ② GS-P01은 공통 실패 처리에도 장치 alert 우선·결과 별도 표시, 선택 slot 실패는 안전한 read model ④ 각 단위의 정책·API·형식은 착수 계약에서 승인 ⑤ 기존 시험 재사용, 분모·oracle·변이는 착수 계약에서
- 배정표 118행 PRIV-QTIMER-S3(OPEN_S3_OBSERVATION, 미배정)과 `build/priv-qtimer-s3/prototype-main.diff`

같은 세션의 하위 에이전트 3개가 정적 조사를 했다(`research/g02b.md`, `research/warning.md`, `research/readmodel.md`). 이 계약에 넣은 핵심 사실은 내가 원문 행을 다시 읽어 확인했다(이 폴더 `report.md`의 "직접 확인한 것" 절). 조사에만 근거한 것은 [조사]로 표시한다.

## 1. 범위

| 항목 | 재감사 판정 | 이 계약의 범위 | 제품 파일 |
| --- | --- | --- | --- |
| G02B-01 동의 패널 status 잔류 | PARTIAL | ① 선택 변경 뒤 응답 전 잔류, ② selection_pending 중 잔류, ③ 선택 변경 뒤 `_status_errors` 잔류, **④ 새 관찰: 범위·데이터 종류 콤보 변경 직후 이전 문맥의 캐시 사실 표시** | `src/recoryn/ui/privacy.py` |
| G05R-07 alert 우선 oracle 공백 | OPEN(시험 공백) | NOT_FOUND·대기(행 없음) 두 분기의 alert 우선 시험과 대조 행 | 없음(시험만) |
| G-P05b R2-O1 공통 실패가 alert를 덮음 | OPEN | `operation()` 실패 표시의 alert 우선·결과 별도 표시, 삭제 실패 뒤 재조회와 닫힌 code | `src/recoryn/ui/main.py` |
| G-P05b R2-O2 선택·tick 읽기 예외 | PARTIAL | 선택 slot·`_update_controls`·`_tick`의 동기 읽기 실패 격리, 세대 검증 읽기, 정지 가능 유지 | `src/recoryn/ui/main.py`(+ read model 위치는 결정 GD-13) |
| G01BR-12 잔여 수락 시간 label | OPEN(시험 공백) | label 정확 값·저장 확정과의 구별·저장 실패 indicator 단언, 필요한 최소 표시 조정 | 결정 GD-15에 따라 `ui/main.py` 최소 |
| G01BR-16 (b)(c) | PARTIAL((b) 충족·(c) OPEN) | (b)는 기존 `tests/ui/test_recovery_ui.py:432` 대응으로 닫기 제안. (c) PAUSED 문구 단언 | 없음(시험만) |

범위 밖(별도 관찰로 제안, §6): G02B ⑤⑥⑦, 장치 alert 수명 변경, `content.py` load·`ai_bridge` 내부 재시도, `ai_bridge` 내부 live 읽기(R6b), `list_sessions` worker 이전.

## 2. 공통 불변식

| ID | 불변식 | 근거 |
| --- | --- | --- |
| I1 | 화면 문구는 권한을 만들지 않는다. 실행 준비·동의 명령은 worker의 fresh binding으로 검사하고, fixed_session 실행 준비 결과는 화면 사건으로 바뀌지 않는다 | 계획 G02B-01 행, `test_consent_scope_ui.py` G02B-GAP |
| I2 | 녹음·장치 alert가 경고 슬롯에 표시 중이면 다른 안내와 작업 결과가 그것을 덮지 않는다. 작업 결과는 별도 영역에도 남는다 | C00 결정 ②, `main.py:1187-1191` `_announce` |
| I3 | 조회 실패를 허용으로 처리하지 않는다. 실패한 선택은 이전 세션의 상세·AI 내용으로 보이지 않고, 예외가 Qt slot 밖으로 나가지 않는다 | C00 결정 ②, 계획 R2-O2 행 |
| I4 | 조회 실패가 녹음 정지 **요청**을 막지 않는다. 정지 완료는 storage 계약이다 | 재감사 §2 R2-O2, [조사] readmodel §2.3 |
| I5 | 표시 변경은 DB·journal·미디어를 바꾸지 않고 삭제된 세션을 되살리지 않는다 | `main.py:776-777` 주석("Selection is an observation, never permission to resurrect a row"), 계획 R2-O2 행의 "손상 이력을 허용으로 처리하면 안 된다" |
| I6 | 표시 code는 닫힌 집합이다. 임의 예외 문자열·경로·비밀은 화면에 나오지 않는다 | `ui/tasks.py:68-84`, `test_desktop_ui.py:67` |
| I7 | 이전 선택 세대·nonce의 늦은 결과는 적용하지 않는다 | `privacy.py:1524-1530`, `:1546-1550`(GS05) |
| I8 | GUI thread에서 journal·DB 전체 열거를 새로 호출하지 않는다 | 계획 R2-O2·§5 |

## 3. 항목별 계약

### 3.1 G02B-01 — 동의 패널 status(`src/recoryn/ui/privacy.py`)

**현재 사실(직접 확인).**

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`)과 `_retry_scope_views`(`:1052-1054`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다. 범위·데이터 종류 콤보(`:911-914`)도 같다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾸고 status는 그대로 둔다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)다.
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 동작 시작(`:1682`)에서만 지워진다.
- **④(새 관찰).** 선택이 바뀌면 `_views.clear()`(`:1031`)가 일어나지만, 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 재감사 probe 기록 `build/gs-p01-reaudit/evidence/probe-probe-head.json`의 `g02b01_library_{stt,summary}.immediate`는 A의 SESSION grant만 있는 fixture에서 LIBRARY로 바꾼 직후 status "동의 활성 — 실행 준비 시 세션·권한을 다시 확인합니다"와 scope_info "현재 라이브러리의 현재·새 세션 / … / 만료 …"였다. probe는 응답 뒤 값만 단언해 PASS였다.

**계약(권고안, 결정 GD-01~GD-07).**

| ID | 요구 | 기대(관측은 이벤트 루프를 돌리기 전 사건 직후, 그리고 응답 뒤) |
| --- | --- | --- |
| C-G1 | 선택이 바뀌면(generation 증가) 응답 전 status는 CHECKING이다 | "동의 정보 확인 중"을 포함하고 "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다"를 포함하지 않는다. 오류 우선 규칙은 C-G3 뒤 남은 오류에만 적용 |
| C-G2 | selection_pending 중 status는 PENDING이다 | `:1076` 기존 문구 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다". 같은 선택(origin)으로 돌아오면 status를 다시 렌더한다 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 이전 문맥의 오류 code가 새 문맥의 status에 남지 않는다. 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py`·GS05 회귀) |
| C-G4 | 범위·데이터 종류 콤보가 바뀌면 그 kind의 캐시 view를 무효화한다 | 응답 전 status CHECKING, scope_info에 " / 만료 " 없음. 응답 뒤 새 문맥의 사실 |
| C-G5 | 위 변경은 `_changed`·`invalidate_kind`를 호출하지 않는다 | grant가 철회되지 않는다. `_changed`(`:1172-1180`)는 `backend.invalidate_kind`(`:1178`)로 표시를 남기고, 다음 worker `read_view`가 `revoke_pending`(`:350`)으로 이 패널이 만든 grant를 철회한다 |
| C-G6 | 유지 | CHECKING 문구에 "전송 불가"를 넣지 않음(G02B-CHECKING), 이전 generation·nonce 응답 무시(I7), fixed_session 실행 준비 불변(I1), pending·응답 전 allow/revoke 비활성 |

제외: ⑤ 설정 변경 뒤 scope_info의 이전 만료 잔류, ⑥ 확인 창 거부 뒤 "확인 중 · 아직 완료되지 않았습니다" 잔류, ⑦ 확인 창 중 선택 변경 뒤 재조회 누락은 정적 추론이며 미재현이다. 별도 S3 관찰로 분리하기를 제안한다(GD-05).

### 3.2 G05R-07 — 삭제 결과의 alert 우선 시험(시험만)

**현재 사실(직접 확인).** `_delete_result`(`main.py:1027-1060`)의 대기·행 없음 분기(`:1044-1048`)와 NOT_FOUND 분기(`:1049-1052`)가 모두 `_announce`를 쓴다. 문구는 각각 `f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."`와 `"세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다."`(`:71`)다. 기존 유일한 NOT_FOUND 행 G05-FIX2-0000(`tests/ui/test_pending_deletion_ui.py:797`)은 alert가 없어 `_announce`와 `setText`가 관측상 같다. 대기·행 없음 문구의 단언은 0건이다 [조사] warning §4.2.

**계약.** 제품은 바꾸지 않는다(GD-10). 행 3개를 더한다: alert 표시 중 × NOT_FOUND, alert 표시 중 × 대기·행 없음 → `warning == alert`; alert 없음 × 대기·행 없음 → `warning ==` 위 대기 문구(reason은 fixture가 정한 손 리터럴). 변이 R05b·R05d를 **각각 단독으로** 적용해 검출을 확인한다.

### 3.3 G-P05b R2-O1 — 공통 실패 표시(`src/recoryn/ui/main.py`)

**현재 사실(직접 확인).**

- `operation()`(`:454-484`)의 `failure`가 `:478`에서 `self.warning.setText("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")`를 직접 호출해 alert guard(`:1189`)를 우회한다.
- 장치 alert는 실제 제품에서 일회성이 아니다. `DesktopRecorder.observations()`(`app/desktop.py:357-359`)는 `_health`를 비우지 않고, `_health`는 `start()`(`:124-126`)에서만 비워진다. `_tick`(`:1420-1421`)이 마지막 health로 tick마다 `_alert`를 다시 쓴다. 그래서 실제 영향은 "작업 실패 문구가 1 tick 안에 사라짐"이 크다. 재감사·G05 시험의 일회성 alert는 fixture 모델이다.
- 삭제는 `operation()`에 delete 작업과 `_delete_result`를 부르는 done callback을 넘긴다(`:1025`, 요약 표기). 성공은 `_adopt_pending`·`refresh_sessions`로 재조회하고, 실패는 공통 `failure`만 지나 재조회가 0이다.
- `ui/tasks.py` `Task.SAFE_CODES`(`:20-60`)에 `DELETION_HISTORY_UNAVAILABLE`과 `DELETE_HISTORY_CONFLICT`가 없다.
- 기존 시험 `tests/ui/test_desktop_ui.py:67-68`은 alert 없는 실패에서 warning에 `OPERATION_FAILED_MEDIA_PRESERVED`가 있고 "secret"이 없음을 단언한다. `tests/integration/test_desktop_independent.py:531`·`:691`은 "ACK_PENDING"을 단언한다.
- PRIV-QTIMER-S3 시제품(`build/priv-qtimer-s3/prototype-main.diff`)은 같은 `failure` 안의 bookkeeping(`_tasks.discard`·`busy=False`) 직후에 `if not a11y.alive(self): return`을 넣고 success 꼬리와 `closed`를 보호한다. 그 hunk(`@@ -466,12`)는 원본 466~477행만 덮어 `:478`을 직접 바꾸지 않으므로 텍스트 충돌은 확정이 아니다. 확실한 것은 R2-O1의 새 표시 코드가 그 guard 뒤에 와야 한다는 순서 의존이다.

**계약(권고안, 결정 GD-08~GD-12).**

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-O1 | 전용 결과 영역을 둔다(새 label. 위젯 이름과 접근성 이름은 구현 계약에서 고정, 후보 `operation_status`·"작업 결과") | 모든 `operation()` 실패의 "작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."가 결과 영역에 남는다. 다음 tick 뒤에도 남는다 |
| C-O2 | alert 표시 중이면 warning을 바꾸지 않는다. alert가 없으면 warning에도 실패 문구를 쓴다(`_announce` 의미) | 기존 `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531`·`:691`이 그대로 통과한다 |
| C-O3 | 삭제 실패 뒤 `refresh_sessions()`로 재조회한다(`fresh_history=True` 아님, 닫기 요청 중 아님) | 화면의 대기 목록·`deletion_status`·재시도 버튼이 시험이 직접 부른 `library.pending_deletions()` 결과(또는 그 예외)와 맞는다 |
| C-O4 | 삭제 작업은 worker 안에서 예외를 잡아 닫힌 code로 바꾸고 결과로 돌려준다(방식 α). `operation()`의 공통 경로와 `tasks.py`는 바꾸지 않는다 | `ValidationError("DELETION_HISTORY_UNAVAILABLE")`→"DELETION_HISTORY_UNAVAILABLE", `StateConflict("DELETE_HISTORY_CONFLICT")`→"DELETE_HISTORY_CONFLICT", 그 밖은 기존 일반 code. 비밀 canary 노출 0 |
| C-O5 | 다른 직접 `warning.setText` 경로(`:434`·`:436`·`:530`·`:542`·`:561`·`:807`·`:899`·`:971`·`:997`·`:1466`)는 이번에 바꾸지 않는다 | 결정 GD-11이 S1 이상이면 경로 행을 더한다 |
| C-O6 | 장치 alert가 다음 녹음 시작까지 tick마다 다시 쓰이는 현재 수명은 계약 사실로 적고 바꾸지 않는다 | 시험은 "완료 직후"와 "다음 `_tick()` 뒤"를 모두 관측한다 |

### 3.4 G-P05b R2-O2 — 안전한 선택·tick 읽기(`src/recoryn/ui/main.py`)

**현재 사실(직접 확인).**

- 494342a의 try(`:771-782`)는 `except (KeyError, ValueError, OSError)`로 선택 slot 일부만 감싼다. `:755` `_update_controls()`(→ `:489` `get_session`)는 try 앞이고, `:794` `capture_health`는 try 뒤다. raw `sqlite3.Error`는 이 except에 잡히지 않는다. 같은 파일 `_observe_pending`(`:1066`)은 잡는다 [조사 확인].
- `_tick`의 `:1418` `ai_bridge.tick()`과 `:1436` `library.chunks(...)`는 보호가 없다. `:1418`이 실패하면 그 tick의 나머지(장치·저장 alert, indicator, captured, 미터, 삭제 대기)가 모두 건너뛰어진다. `:1436`이 실패하면 alert·indicator는 이미 갱신된 뒤이고 captured·미터·삭제 대기가 건너뛰어진다. `ai_bridge.tick`은 `_last_snapshot`을 load 전에 대입하고(`ai_bridge.py:1388-1390`), `content.load`는 읽기 전에 `self.session_id`를 바꾼다(`content.py:311`).
- `operation()`은 `:459` `busy=True` 직후 `:460` `_update_controls()`를 부른다. 여기서 예외가 나면 Task가 만들어지지 않고 busy가 True로 남는다(정적, 미재현 — §6 OBS-1).
- Library를 거치지 않는 녹음 상태 정보원 `recorder.capture_progress()`(`app/desktop.py:81`)가 있고 `main.py:1383`이 이미 쓴다.
- GS-P11b는 GS-P01이 공통 worker/read model을 먼저 만들면 그것을 재사용하기로 돼 있다(`docs/testing/gs11-deletion-history-scale-cases.md:380`).

**계약(권고안, 결정 GD-13~GD-19).**

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-R1 | 선택 상세 읽기(get_session·chunks·capture_health)는 세대 검증 비동기 읽기로 한다. 제어 pool은 쓰지 않는다(busy를 켜 정지를 막음) | 늦은 결과는 현재 선택 세대와 다르면 버린다. GUI thread 읽기 0 |
| C-R2 | 선택 읽기 실패(X1~X7)는 안전 상태로 바꾼다 | details = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."(기존 `:779-781` 문구), "세션: <이전 id>"와 "녹음 상태:" 없음, AI 패널 비활성·`panel.session_id=None`·전사/요약 비움(`_delete_result :1056-1060` 패턴), slot 밖 예외 0 |
| C-R3 | `_update_controls`는 예외를 내지 않는다. 조회가 실패하면 `capture_progress()`로 정한다: 정지 = not busy and (control_mode ∈ {ACTIVE, PAUSED, STOPPING} or ack_pending), 녹음·장치·재개 = 비활성 | 녹음 중 조회 실패에서 정지 버튼 활성·클릭 시 dispatch·완료 뒤 busy False·창 닫기 가능. busy 고착 0 |
| C-R4 | `_tick`은 `ai_bridge.tick()` 실패와 chunks 읽기 실패를 격리하고 나머지를 계속한다 | 실패 tick에서도 장치·저장 alert, indicator, 미터, 삭제 대기가 갱신된다 |
| C-R5 | `pause_resume`(`:571`)과 복구·확정 완료 callback(`:895`·`:967`)의 읽기 실패도 slot 밖으로 나가지 않는다 | 안전 문구, `_update_controls`·`_drain_power` 수행 |
| C-R6 | 안전 실패 집합은 KeyError, ValidationError·StateConflict(ValueError 계열), OSError, `sqlite3.Error`다. 표시 code·문구는 닫힌 집합 | 예외 문자열 노출 0 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | DB·journal·세션 폴더 hash 전후 같음, 부활 0 |
| C-R8 | 범위 밖 경계: `content.py` load 내부(선대입), `ai_bridge.tick`의 `_last_snapshot` 재시도, `_live_tick`(R6b)은 바꾸지 않는다 | GS-P01은 main.py 호출 지점의 격리와 패널 초기화만 맡는다(GD-13) |

### 3.5 G01BR-12 잔여 — 수락 시간 label

**현재 사실(직접 확인).** 초기 `"수락된 오디오: 없음"`(`main.py:270`). 녹음 객체가 있는 tick마다 `"수락된 오디오 (저장 확정과 별개): " + " · ".join(f"{track} {previous + frames / fmt.sample_rate:.2f}초")`(`:1438-1447`, 원문을 줄인 요약 표기). previous는 현재 epoch가 아닌 **봉인된** chunk의 frame/rate 합이고, frames는 현재 epoch의 `accepted_frames`다. busy이면 `chunks = []`(`:1436`)라 previous가 0이 된다. 저장 실패 tick에서는 `:1424` `_show_capture_status()`가 `"저장 오류 · 확정된 원본 보존 · 종료 확인 필요"`(`app/status.py:29-30`)를 쓰고 `:1430`이 indicator를 `"저장 오류 · 녹음 지속을 확인할 수 없습니다"`로 덮으며 `:1431` `_alert`가 이어진다. tests 전체에서 "수락된 오디오"·"녹음 지속을 확인할 수 없습니다"·`.captured` 단언은 0건이다 [조사 확인: 재감사 static-greps].

**계약.** 손계산 정수 산술(frames×100/rate)로 정확 문자열을 단언하는 행 L01~L12. 소수 셋째 자리가 정확히 5인 값은 fixture에서 피한다(float 표현에 따른 반올림 차이). busy 중 감소·녹음 세션 삭제 뒤 초기화·R7 실패 중 표시는 결정 GD-15에 따른다. 권고: busy 중에는 마지막으로 성공한 previous를 유지(감소 0), 녹음 객체가 사라지면 초기 문구로 되돌림, 읽기 실패 중에는 마지막 값 유지.

### 3.6 G01BR-16 — 녹음 동의 안내(b)·pause 미복원 안내(c)

**현재 사실(직접 확인).** (b) `tests/ui/test_recovery_ui.py:34` `DEFAULT_WARNING`과 `:432` `assert window.warning.text() == DEFAULT_WARNING`이 실제 창의 시작 문구를 정확히 비교한다. 제품 문구 `main.py:288`. (c) `app/status.py:37-38` `"Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"`는 `capture_status`의 PAUSED 분기이며 저장 실패·ack 대기·장치 오류보다 뒤 우선순위다. 이 문구의 단언은 0건이다.

**계약.** (b)는 기존 `:432` 대응으로 닫기를 제안한다(GD-20, root 확인). (c)는 순수 함수 우선순위 8행과 실제 창 3행(일시정지 완료 직후·다음 tick 뒤·재개 뒤 사라짐). 절전 복귀 warning(`main.py:436-439`)은 포함하지 않는다(GD-20 선택지).

## 4. 수정 파일·push 단위·선행 관계

푸시 단위 규칙상 한 단위는 하나의 실패 계약을 가진다. G02B-01은 `privacy.py`만 고치고 main.py 직렬과 독립이므로 **두 단위로 나누기를 제안한다**(GD-21).

| 제안 단위 | 제품 | 시험·문서 | 선행·직렬 |
| --- | --- | --- | --- |
| GS-P01a 동의 패널 status | `src/recoryn/ui/privacy.py` | 새 `tests/ui/test_gsp01_consent_status_ui.py`(G2A·G2B·G2C, 기존 `test_consent_scope_ui.py` helper 재사용) 또는 기존 파일에 추가(GD-06), 새 `docs/testing/gs-p01-gui-status-cases.md`의 G02B 절 | main.py와 독립. `privacy.py`를 함께 소유하는 진행 단위가 없는지 root 확인(G-P16·G-P11b·G-P12 privacy 접근성) |
| GS-P01b 경고·안전 읽기 | `src/recoryn/ui/main.py`(read model 위치는 GD-13) | `tests/ui/test_pending_deletion_ui.py`(G05R-07 3행, R2-O1 K1 행), 새 `tests/ui/test_gsp01_operation_read_ui.py`(R2-O1·R2-O2), `tests/ui/test_capture_start_ui.py`(G01BR-12 L·G01BR-16(c) 행), 같은 cases 문서의 나머지 절 | **PRIV-QTIMER-S3 → GS-P01b → G-P16b → P10**. PRIV-QTIMER-S3가 `operation()`의 `failure` bookkeeping 뒤 guard와 success 꼬리를 먼저 고치고, R2-O1 표시 코드는 그 guard 뒤에 온다. `content.py` load 경계는 G-P12c와 순서를 정한다(GD-13) |

바꾸지 않는 파일: `src/recoryn/ui/tasks.py`(GD-09), `src/recoryn/ui/content.py`·`ai_bridge.py`(GD-13), `src/recoryn/app/desktop.py`(GD-12). 계획 §5에 따라 G-P08은 이미 push됐다(재감사 §기준의 커밋 목록).

## 5. root 결정 요청

| ID | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- |
| GD-01 | G02B ① 응답 전 status | A 즉시 CHECKING / B 고정 중립 문구 / C 과도 상태로 문서화 | A(C-G1) |
| GD-02 | G02B ② pending 중 status | A(i) "선택 갱신 중 — 전송 불가" / A(ii) `:1076` 기존 문구 / B 허용 과도 상태 | A(ii)(C-G2). (i)은 fixed_session 전송이 계속되는 G02B-GAP 의미와 어긋날 수 있다 |
| GD-03 | G02B ③ `_status_errors` | A 세대 변경 시 전부 지움 / B 오류를 세대·문맥에 묶음 / C 선택 의존 code만 지움 / D 유지 | A + 범위·데이터 종류 변경 시도 지움 + 같은 선택 재선택은 유지(C-G3) |
| GD-04 | G02B ④ 포함과 방식 | A 변경 시 캐시 무효화 / B 캐시를 intent에 묶음 / C 범위 밖 | A(C-G4). B는 pending 경로까지 막지만 변경이 크다 |
| GD-05 | G02B ⑤⑥⑦ | 포함 / 별도 S3 관찰 | 별도 관찰(미재현) |
| GD-06 | G02B 분모·시험 위치 | L=2(238행) / L=3(942행) · 새 파일 / 기존 파일 | L=2 238행, 새 파일. L=3은 시간 예산이 허락하면 |
| GD-07 | 동작 대기 문구("확인 중 · 아직 완료되지 않았습니다" 등)의 범주 | ACTION_PENDING 별도 범주 / 제외 | 별도 범주(CHECKING 단어표와 구별) |
| GD-08 | R2-O1 결과 영역과 alert 없을 때 | 새 label / `deletion_status` note / statusBar · warning에도 씀 / alert 때만 결과 영역 / warning에서 제거 | 새 label + alert 없을 때 warning에도(C-O1·C-O2) |
| GD-09 | 삭제 이력 code | `tasks.py` SAFE_CODES 추가(P01 파일 목록 밖) / main.py 삭제 경로 매핑 / 일반 code + 재조회 | main.py 매핑(C-O4) |
| GD-10 | G05R-07 강도 | alert 유지 시험만 / alert 중 결과 별도 표시까지(제품 변경) | 시험만. C-O1 결과 영역에 삭제 결과도 쓸지는 GD-08과 함께 볼 수 있다 |
| GD-11 | 직접 `setText` 경로 범위 | `failure`만(S0) / 작업 결과 경로 / 전원 알림 / 즉시 피드백까지 | S0. C00 결정 ②의 "공통 실패 처리" 문언에 맞는 최소안 |
| GD-12 | 장치 alert 수명 | 현재 수명을 사실로 적고 범위 밖 / GS-P01에서 수명 규칙 | 범위 밖(C-O6) |
| GD-13 | R2-O2 `content.load` 실패의 소속과 read model 위치 | (a) GS-P01은 main.py 호출 지점 격리·패널 초기화만, 내부는 G-P12c / (b) G-P12c 선행 / (c) GS-P01이 content.py·ai_bridge.py까지 · read model을 main.py 안 / 새 app 모듈(GS-P11b 재사용, 계획 파일 목록 밖) | (a), read model 위치는 root 결정(GS-P11b 재사용 전제를 지키려면 새 모듈이 유리하나 범위 승인이 필요) |
| GD-14 | 조회 불가 시 컨트롤 | C-A 메모리 사실로 정지 허용 / C-B 직전 유지 / C-C 전부 비활성 / C-D 평소에도 메모리 우선 | C-A(C-R3). 저장 실패로 INTERRUPTED가 될 때 정지가 꺼지는 현재 동작([조사] 추론)을 바꿀지도 함께 결정 |
| GD-15 | 수락 시간 label 의미 | busy 중 감소 허용 / 마지막 previous 유지 · 녹음 객체 소멸 시 유지 / 초기화 · 읽기 실패 중 표시 | 마지막 previous 유지, 초기화, 마지막 값 유지(§3.5) |
| GD-16 | 안전 실패 집합 | `sqlite3.Error`·raw OSError 포함 / 제외 | 포함(C-R6, `_observe_pending` 선례) |
| GD-17 | 방식 | O1 동기 guard / O2 세대 검증 비동기 / O3 O2 + `list_sessions` worker 이전 | O2(GS-P11b 재사용 전제) |
| GD-18 | R6b(`ai_bridge._live_tick` 읽기) | 포함 / 범위 밖 | 범위 밖(G11b 소유 파일), 별도 관찰 |
| GD-19 | busy 고착(OBS-1) | 구현 작성자가 수정 전 재현으로 S2 여부 확인 / 정적 관찰 유지 | 수정 전 재현(T2 Q6 행). 재현되면 root가 등급 재판정 |
| GD-20 | G01BR-16 | (b)를 `test_recovery_ui.py:432` 대응으로 닫음 / 새 행 · (c)에 절전 복귀 warning 포함 / 제외 | (b) 대응으로 닫음, 절전 복귀 제외 |
| GD-21 | push 단위 | GS-P01a(privacy) + GS-P01b(main) 분할 / 한 단위 | 분할 |
| GD-22 | 변이 수 | 필수 24 / 전체 39 | 필수 24(cases-draft §7) |

## 6. 범위 밖 관찰(새로 찾았거나 이 계약에서 분리)

| ID | 관찰 | 근거 | 제안 |
| --- | --- | --- | --- |
| OBS-1 | `operation()` 시작의 `_update_controls()` 예외로 busy가 영구 True가 될 수 있다. closeEvent 안이면 정지·닫기 모두 불가 | `main.py:457-460`, `:1465-1467`, `:1469-1498`(정적, 미재현) | S2 후보. GS-P01b의 C-R3가 막지만 수정 전 재현으로 등급을 확정(GD-19) |
| OBS-2 | 장치 alert는 다음 start까지 tick마다 다시 쓰인다 | `app/desktop.py:124-126`·`:357-359`, `main.py:1420-1421` | 사실 기록, 수명 규칙은 별도 |
| OBS-3 | `content.load`의 `session_id` 선대입과 `ai_bridge.tick`의 `_last_snapshot` 선대입으로 실패 뒤 재시도 없음·이전 내용 잔류 | `content.py:311`, `ai_bridge.py:1388-1390` | G-P12c와 경계 결정(GD-13) |
| OBS-4 | `ai_bridge.operation.guarded`는 `StateConflict("DELETION_HISTORY_UNAVAILABLE")`만 매핑하는데 저장 계층은 같은 code를 `ValidationError`로 낸다 | `ai_bridge.py:389-395`, `library.py:1124-1139`([조사]) | G-P12c 경계 관찰 |
| OBS-5 | G02B ⑤⑥⑦ | [조사] g02b §3 | 별도 S3 관찰(GD-05) |
| OBS-6 | 저장 실패로 세션이 INTERRUPTED가 되면 현재 규칙에서도 정지 버튼이 꺼질 수 있다 | `main.py:486-492`, `recording.py:248-254`([조사], 추론) | GD-14와 함께 결정 |
| OBS-7 | closeEvent의 `recorder.close()`가 StateConflict만 처리한다 | 재감사 §4(그 세션 미확인) | PRIV-QTIMER-S3에서 함께 확인 |

## 7. 미검증·한계

- 이 계약의 사실은 정적 읽기와 재감사 probe 기록에 근거한다. 이 세션이 한 실행은 관련 UI 7모듈의 수집(collect-only, 957 node)과 분모 산술뿐이다. 제품 시험·probe·변이는 실행하지 않았다.
- ④는 재감사 probe 기록으로 관측됐고, ①~③도 그 기록에 있다. OBS-1·OBS-3·OBS-6과 ⑤⑥⑦은 재현하지 않았다.
- 응답 전 창의 실제 길이, 실제 장치·Narrator·실제 vault는 다루지 않았다.
- 권고는 초안 작성자의 의견이며 결정은 root가 한다.
