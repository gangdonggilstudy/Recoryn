판정 요약(HEAD cf1e561): G02B-01 **PARTIAL** · G05R-07 **OPEN** · G-P05b R2-O1 **OPEN** · G-P05b R2-O2 **PARTIAL** · G01BR-12 잔여 **OPEN** · G01BR-16(b)(c) **PARTIAL**((b) CLOSED, (c) OPEN)

# GS-P01 재감사 초안 (하위 에이전트 작성, 최종 보고서 아님)

- 기준: HEAD = origin/main = `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 작업 트리는 미추적 보류 4건뿐이다(시작·종료 시 `git status --short` 동일).
- 계획 문서 `docs/implementation/s3-bundle-plan.md`는 `b77cc10`(2026-11-26)에 들어갔다. 다만 계획의 제품·시험 줄 번호 기준은 `b925520`(G-P11a)이다(계획 7행). 그래서 `b925520..cf1e561` 구간에서 대상 파일을 바꾼 commit을 대조했다.
  - `31bc88b` G-P08, `dffb730` G-P11c, `b6da7e0` G-P12, `47530a2` G-P16, `b30b3a7` GS-P04a, `494342a` GS-P11a, `5dda553` GS-P05.
  - 목록: `build/gs-p01-reaudit/evidence/commits-ui-since-b925520.txt`
  - 전체 diff: `evidence/main-py-b925520..cf1e561.diff`, `evidence/privacy-py-b925520..cf1e561.diff`
- 실행 환경: `git archive cf1e561` 사본(`build/gs-p01-reaudit/work/tree`)에서 실행했다. 모듈·노드 단위로만, 한 번에 시험 프로세스 1개씩 돌렸다.
  - `recoryn.__file__`가 사본 src임을 probe `test_00`으로 확인했다(`evidence/probe-probe-head.json`의 `recoryn_file`).
  - 실행기: `evidence/run.sh`. PYTHONPATH는 사본 src와 evidence, `QT_QPA_PLATFORM=offscreen`이다. TEMP·TMP·basetemp는 scratchpad의 `gsp01` 아래에 두었다.
- 반례 probe: `evidence/test_gsp01_reaudit_probe.py`(sha256 c3ccef5c…1ce2).
  - 각 시험은 원 검토 문서의 oracle을 단언한다. 그래서 **FAIL이 곧 결함 재현**이다.
  - 관측값은 `evidence/probe-*.json`에 남겼다.
- 변이 plugin: `evidence/gsp01_mut_g05r07.py`(sha256 d0b3b3d0…cd837). 파일은 바꾸지 않고 메모리에서만 함수를 바꿔 끼운다.

## 실행 기록

| 실행 | 명령(사본 cwd, `run.sh <label> …`) | 결과 | 로그 |
| --- | --- | --- | --- |
| R1 probe 전체(HEAD) | `pytest evidence/test_gsp01_reaudit_probe.py -rA -q` | 9 PASS / 10 FAIL, 8.34초 | `evidence/run-probe-head.log`, `evidence/probe-probe-head.json` |
| R2 G05R-07 probe + 변이 | `-p gsp01_mut_g05r07 … -k g05r07` | 2 FAIL(변이 검출) | `evidence/run-mut-g05r07-probe.log`, `probe-mut-g05r07-probe.json` |
| R3 기존 모듈 + 같은 변이 | `-p gsp01_mut_g05r07 tests/ui/test_pending_deletion_ui.py -q` | **72 PASS(변이 생존)**, 25.46초 | `evidence/run-mut-g05r07-module.log` |
| R4 (b) 기존 노드 | `tests/ui/test_recovery_ui.py::test_u1_startup_detects_unfinished_sessions_without_changing_them` | 1 PASS | `evidence/run-g01br16b-node.log` |

정적 grep·blame 원문은 `evidence/static-greps.txt`에 있다.

## 1. G02B-01 — 세션 전환 뒤 '동의 활성' 문구 잔류 → **PARTIAL**

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g02b-consent-panel-review.md:102-109`. A 허용 → B 선택 뒤 상태 문구가 현재 선택(B)의 grant 사실("동의 없음")과 일치해야 한다. 원인은 `select_session`과 `_retry_scope_views`가 `_show_scope` 반환값을 버리는 것이다. 계획 P01(`s3-bundle-plan.md:30`)은 A 허용→B 미허용, LIBRARY, checking 뒤 응답, 선택 없는 상태를 실제 status·scope_info와 대조하라고 했다. |
| 부수 해소(확인) | `5dda553`(GS-P05)이 view 조회를 단일 worker 비동기로 바꿨다(`privacy.py:237` `max_workers=1`). view 응답 처리 `privacy.py:1543-1544`가 `status.setText(self._status_errors.get(kind) or status)`로 상태 문구를 갱신한다(blame 5dda5534). 그래서 **응답이 도착한 뒤에는** B·선택 없음·LIBRARY 모두 "동의 없음"이 된다. 확인 node(사본, R1 PASS): `test_g02b01_settled_status_follows_switch[stt/summary]`, `test_g02b01_selection_cleared[*]`, `test_g02b01_library_scope_toggle[*]`. |
| 남은 결함 ① 응답 전 구간 | `select_session`(`privacy.py:1026-1039`)과 `_retry_scope_views`(`:1052-1054`)는 여전히 `_show_scope` 반환값을 버린다. 선택 직후 scope_info는 `이 세션만: B / 기능 stt / 동의 정보 확인 중`인데 status는 A의 `동의 활성 — 실행 준비 시 세션·권한을 다시 확인합니다`로 남는다. 재현 node `test_g02b01_no_stale_active_status_before_view_reply[stt/summary]` FAIL(`probe-probe-head.json` `g02b01_before_reply_*`). 이 창은 단일 privacy worker에 앞선 작업이 있으면 그만큼 길어진다. 길이는 측정하지 않았다. |
| 남은 결함 ② 선택 갱신 구간 | `selection_pending`(`privacy.py:1041-1050`)은 scope_info만 `선택 갱신 중 — 전송 불가`로 바꾸고 status는 손대지 않는다. 그래서 "동의 활성"이 유지된다. 재현 `test_g02b01_selection_pending_gap[*]` FAIL. |
| 남은 결함 ③ 오류 문구 이월(새 관찰) | `_status_errors`는 선택이 바뀌어도 지워지지 않는다. `select_session`에는 pop이 없고, pop은 `:1176`·`:1682`에만 있다. `:1544`가 오류를 우선한다. 선택 없음에서 생긴 `CONSENT_REQUIRED`가, 활성 grant가 있는 A를 선택하고 응답까지 받은 뒤에도 남는다. 이때 scope_info는 `…/ 만료 …`(활성)를 보여 준다. 재현 `test_g02b01_error_status_does_not_survive_selection_change[*]` FAIL. 원 결함과 방향은 반대(더 보수적 표시)지만, "상태 문구가 현재 선택의 grant 사실과 일치"라는 같은 oracle을 위반한다. |
| 저장소 시험 | 전환 뒤 status를 단언하는 행이 없다. `tests/ui/test_consent_scope_ui.py`의 status 단언은 `:493`(CONSENT_REQUIRED)과 `:942·944`(같은 세션의 refresh/budget 동작)뿐이다. `tests/ui/test_local_server_notice_ui.py:168`은 grant 직후 단언이다. 검토자 probe(`test_new_status_follows_session_switch`)는 저장소에 없다. |
| 권한 영향 | 표시 결함이다. 실행 준비는 fresh binding을 쓰므로 우회 근거는 찾지 못했다. 이 감사에서 따로 재검증하지는 않았다. |
| 남은 최소 범위 | 제품: `src/recoryn/ui/privacy.py`만. ① `select_session`·`selection_pending`·`_retry_scope_views`에서 상태 문구를 렌더 결과(확인 중·선택 갱신 중)로 즉시 맞춘다. ② 선택 세대가 바뀌면 `_status_errors`를 비우거나 오류를 세대에 묶는다. 예상 변경은 10행 안팎(추정). 시험: `tests/ui/test_consent_scope_ui.py`에 행을 추가한다. 분모 후보는 (stt, summary) × {응답 전, 응답 후} × {A→B, A→None, SESSION→LIBRARY, pending 구간, 오류 이월, 옛 세대 응답 무시}이다. 경우의 수 문서는 **필요**하다(신규 GS-P01 문서). 선행: privacy.py는 PRIV-QTIMER·G-P16b와 겹치지 않는다. GS-P04b가 착수되면 같은 파일이므로 직렬로 한다. fixed_session·fresh binding 판정은 바꾸지 않는다. |

## 2. G05R-07 — NOT_FOUND·대기(행 없음) 분기의 alert 우선 oracle 공백 → **OPEN**

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g05-pending-deletion-review.md:400-405`. 장치 alert가 표시 중일 때 NOT_FOUND 1행과 대기(목록 반영 전) 1행이 경고 slot을 덮지 않아야 한다. 검토 당시 제품은 정상이었고, R05b·R05d 변이가 82 node에서 생존했다. |
| HEAD 제품 | 정상 유지. `src/recoryn/ui/main.py:1044-1048`(대기·행 없음 `_announce`)과 `:1049-1052`(NOT_FOUND `_announce`)다. `_announce`는 `:1187-1191`. `_delete_result`·`_announce` 본문은 b925520과 diff 0이다(blame 133b010c·6072ef1d). |
| HEAD 시험 | `tests/ui/test_pending_deletion_ui.py`는 b925520 뒤 변경 commit이 없다(`git log b925520..HEAD` 빈 출력). 기존 행: `G05-FIX2-0000`(`:797`, alert 없는 NOT_FOUND), `G05-FIX1-0008`(`:768`, 대기·행 있음), `G05-FIX2-0003`(`:890`, 완료). 두 대상 행은 여전히 없다. |
| 재현 | **R3: 두 분기를 `warning.setText`로 바꾼 변이(R05b+R05d)에서 기존 모듈 72 node가 모두 PASS다(생존).** R1: 대상 두 행의 probe(`test_g05r07_not_found_under_alert`, `test_g05r07_pending_without_row_under_alert`)는 HEAD에서 PASS다(제품 정상, oracle 실행 가능). R2: 같은 변이에서 두 행 모두 FAIL이다(검출). 행 없음 분기의 전제(`row_present: false`)는 `_observe_pending`을 error로 대체해 만들었다. |
| 남은 최소 범위 | 시험만: `tests/ui/test_pending_deletion_ui.py`에 2행을 추가한다. evidence probe 두 함수가 그대로 초안이 된다. 수락 조건은 R05b·R05d 각각의 단독 변이 검출이다. 제품 수정은 없다. 경우의 수 문서는 **필요**하다(GS-P01 문서에 행 추가, 또는 g05 문서에 절 추가 — 결정 필요). 선행 없음. 다만 이 시험 파일은 R2-O1 시험과 같은 파일이 될 수 있다. |

## 3. G-P05b 관찰 R2-O1 — 공통 operation 실패가 일회성 장치 alert를 덮음 → **OPEN**

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g05-pending-deletion-review.md:409`. 공통 `operation` 실패 처리가 경고 slot에 직접 쓴다. 그래서 일회성 장치 alert를 대체한다. 삭제 이력 코드는 `Task.SAFE_CODES`에 없어 일반 코드로 나온다. 실패한 삭제 뒤 대기 목록을 다시 조회하지 않는다. C00 결정 ②(`assignments.md:543`, 계획 `:86`)는 공통 실패 처리에도 장치 alert 우선과 결과 별도 표시를 요구한다. |
| HEAD 근거 | `src/recoryn/ui/main.py:472-480`의 `failure`가 `:478`에서 `self.warning.setText("작업 실패: " + code + …)`를 직접 호출한다. alert 우선 guard가 없다. blame은 30703fee·a57a5177이고 b925520과 diff 0이다. `src/recoryn/ui/tasks.py:20-61` SAFE_CODES에 `DELETION_HISTORY_UNAVAILABLE`·`DELETE_HISTORY_CONFLICT`가 없다. b925520 뒤 tasks.py 변경도 없다. 실패 처리에는 `refresh_sessions`·`_refresh_pending` 호출이 없다. |
| 재현 | R1 `test_r2o1_operation_failure_keeps_one_off_device_alert` FAIL: `ValidationError("DELETION_HISTORY_UNAVAILABLE")` 하나로 `장치 상태: GSP01_DEVICE_LOST`가 `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED · …`로 바뀐다. R1 `test_r2o1_failed_delete_under_alert_code_and_requery` FAIL: 삭제 실패는 `library.delete_session`을 raise로 대체해 합성했다. alert가 덮이고 일반 코드로 표시되며, 실패 뒤 재조회 호출은 `refresh_sessions` 0회, `_refresh_pending` 0회다(`probe-probe-head.json` `r2o1_*`). |
| 저장소 시험 | `tests/ui/test_desktop_ui.py:68`은 alert 없는 일반 실패 문구만 확인한다. alert가 있을 때의 실패 행은 없다. |
| 남은 최소 범위 | 제품: `src/recoryn/ui/main.py` `operation`의 `failure`(`:472-480`)에서 alert 우선, 작업 결과 별도 영역(어느 label인지 계약에서 결정), 삭제 실패 뒤 `_refresh_pending` 재조회. SAFE_CODES에 삭제 이력 코드를 넣으려면 `src/recoryn/ui/tasks.py`가 필요하다. tasks.py는 계획 P01 파일 목록에 **없으므로 범위 승인이 필요**하다. 결정 필요: 같은 slot에 직접 쓰는 다른 경로를 "공통 실패 처리"에 포함할지. 해당 경로는 `main.py:434·436`(절전), `:530·542`(장치), `:561`(AI), `:807` `_show_refusal`, `:899·971`(복구·확정 결과), `:997`(export 완료)이다. 시험: alert × {일반 실패, 삭제 이력 실패, 실패 뒤 재조회} 행과 alert 없는 실패 표시 유지 행. 경우의 수 문서 **필요**. 선행: **PRIV-QTIMER-S3와 같은 `operation()`을 고친다.** 그쪽은 success 경로 `:464-470`과 closeEvent의 `closed` 콜백 `:1481-1486`이다. 그래서 직렬이 필수다. G-P16b·GS-P10과도 ui/main.py 직렬이다. |

## 4. G-P05b 관찰 R2-O2 — 선택 slot의 get_session/chunks 예외 미처리 → **PARTIAL**

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g05-pending-deletion-review.md:410`. 창이 열린 상태에서 삭제 이력이 손상되면(`.tmp-`) `_session_selected`의 `get_session`이 Qt slot 안에서 처리되지 않은 `ValidationError`를 낸다. 계획 P01(`s3-bundle-plan.md:33`)은 손상 이력을 허용으로 처리하지 말 것, 세대 검증 있는 비동기 읽기와 안전 실패 표시, 이전 세션 편집·AI 상태 격리, 손상→선택→정상 세션 전환 시험을 요구한다. C00 결정 ②는 선택 slot 실패를 안전한 read model로 처리하라고 했다. |
| 부수 해소(확인) | `494342a`(GS-P11a)가 `main.py:771-782`에 try/except `(KeyError, ValueError, OSError)`를 넣었다. 범위는 `get_session`·`chunks`·`ai_bridge.selection`이다. 실패하면 AI 패널을 비활성화하고 "세션 상태 확인 필요 · …"를 표시한다. `ValidationError`·`StateConflict`는 ValueError 하위다(`domain/__init__.py:25·29`). 녹음 객체가 없는 창에서는 원 경로가 닫혔다: excepthook 0, 안전 문구, AI 패널 비활성(R1 `r2o2_no_recording`). |
| 남은 결함 ① 같은 slot의 선행 호출 | `_session_selected`는 try 앞 `main.py:755`에서 `_update_controls()`를 부른다. 그 안의 `:489` `self.library.get_session(self.recorder.session_id)`에는 보호가 없다. 녹음이 한 번 끝난 창에서는 `recorder.recording`이 남아 `session_id`가 계속 있다(`app/desktop.py:106-107`, stop 뒤에도 None이 되지 않음). 그 상태에서 이력이 손상되면 선택 slot이 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`를 낸다. 경로: `main.py:755 > :489 > library.py:1286 > :1137`. 상세 창은 **이전 세션 `세션: s …` 내용을 그대로 남긴다**(새로 선택한 세션은 other). 재현 `test_r2o2_selection_and_tick_after_a_recording_with_corrupt_history` FAIL(`r2o2_after_recording`). `_update_controls` 호출처는 7곳이다(`:412,460,469,479,737,755,1185`). operation의 success·failure slot도 같은 예외를 낸다(정적 판단). |
| 남은 결함 ② 250ms tick slot | `_tick`에서 두 경로가 예외를 낸다. 첫째, `main.py:1418` `ai_bridge.tick()`이 `ai_bridge.py:1391`, `ui/content.py:312` `load`, `content/store.py:612`·`:371`을 거쳐 `get_session`에서 실패한다. 녹음이 없어도 선택한 세션이 있으면 선택 key가 바뀔 때 1회 발생한다(R1 `r2o2_no_recording.tick_error`). 둘째, 녹음 객체가 남아 있으면 `main.py:1436` `self.library.chunks(recording.session_id)`가 매 tick 예외를 낸다(R1 `r2o2_after_recording.tick_errors[1]`). 첫째 경로는 G-P12c(G12R-11 "poll의 load", `assignments.md:532`)와 같은 `ui/content.py` 경계다. 예외 종류는 StateConflict가 아니라 ValidationError다. |
| 남은 공백 ③ | 계획·결정 ②의 "세대 검증 있는 비동기/안전한 read model"은 아니다. GUI 스레드의 동기 조회와 try/except만 있다. `main.py:794` `capture_health(session_id)`는 try 밖이라 경쟁 창이 남는다(정적 판단, 미재현). 저장소 시험에 손상→선택 행이 없다: `세션 상태 확인 필요`가 tests에서 0건이다. 관련 기존 시험 `test_pending_deletion_ui.py:438`(U4)은 대기 목록만 확인한다. |
| 남은 최소 범위 | 제품: `src/recoryn/ui/main.py`의 `_update_controls`(`:486-492`), `_session_selected`의 실패 표시(이전 세션 상세 제거, `:794` 포함), `_tick`의 `:1436` 수락 시간 계산. 주의: 녹음 중 조회 실패가 정지·일시정지 버튼을 막으면 안 된다. 녹음 독립성 불변식에 따라 "조회 불가 시 컨트롤 상태" 계약이 먼저 필요하다. `ai_bridge.tick`→`content.load` 경로는 계획상 ai_bridge를 건드리지 않는 원칙이 있다. 그래서 G-P12c의 load 경계에 `DELETION_HISTORY_UNAVAILABLE`을 포함할지, GS-P01이 `main._tick`에서 막을지 C00이 경계를 정해야 한다. 동기 guard로 충분한지, 비동기 read model인지도 결정이 필요하다(결정 ② 해석). 시험: 손상 × {녹음 객체 없음, 남음} × {선택, tick, 정상 세션 복귀(.tmp 제거 → 새로고침)} 행. 단언은 excepthook 0, 이전 세션 상세 비노출, AI 패널 비활성, 녹음 정지 가능이다. 경우의 수 문서 **필요**. 선행: PRIV-QTIMER-S3·G-P16b(ui/main.py 직렬), G-P12c(ui/content.py 경계), GS-P10 앞. GUI에서 journal 전체 열거를 새로 부르지 않는다. |

## 5. G01BR-12 잔여 — 수락 시간 label 정확값·저장 확정과의 구별 → **OPEN**

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g01-gap-ai-security-ui-review.md:65`(G01B-060)와 `docs/reviews/g01-gap-ai-security-ui.md:107`. 저장 경고 우선과 수락 오디오 표시가 구현만 있고 시험이 없다. 계획 잔여(`s3-bundle-plan.md:24`): 저장 실패 alert 우선(G-P05b)과 첫 수락 뒤 REC(G-P07)는 근거가 생겼다. 수락 시간 label의 정확한 값과 저장 확정과의 구별을 직접 단언하는 행은 아직 없다. G-P08 push 뒤 최종 label을 기준으로 본다. |
| HEAD 근거 | label 정의는 `main.py:270-271`(`수락된 오디오: 없음`, 접근성 이름 "트랙별 수락된 오디오 시간; 경과 시간과 다릅니다")이다. 계산·표시는 `:1436-1447`(`수락된 오디오 (저장 확정과 별개): mic X.XX초`)이고 b925520과 같은 식이다. tests 전체에서 `window.captured`, `captured.text`, `수락된 오디오`, `트랙별 수락된 오디오`는 **0건**이다(`static-greps.txt`). 기존 근거는 유지된다: `test_pending_deletion_ui.py:848`(FIX2-0002, 저장 실패 alert의 warning 문구)과 `test_capture_start_ui.py:505-575`(실제 창 첫 수락 뒤 REC). |
| 인접 근거(해소 아님) | G-P08이 track_health label을 추가했다. 표시는 `app/status.py:81`의 `수락 N frame(저장 확정과 별개)`이다. `tests/ui/test_track_health_ui.py:231`은 `"수락 96 frame"` 부분 문자열만 단언한다. 시간 label 값과 "(저장 확정과 별개)" 구별 문구는 단언하지 않는다. 저장 실패 때 indicator `저장 오류 · 녹음 지속을 확인할 수 없습니다`(`main.py:1430`)를 단언하는 시험도 0건이다. FIX2-0002는 warning만 본다. |
| 재현 | 정적 판정(전 tests grep 0건). |
| 남은 최소 범위 | 시험 중심: 실제 MainWindow에서 `_tick` 뒤 `captured` 전체 문자열을 손계산 기대값과 비교한다. 행은 첫 수락 0→N frame, 이전 epoch 봉인분+현재 epoch 수락분, 저장 실패 시 indicator 우선이다. 파일은 `tests/ui/test_capture_start_ui.py` 또는 `test_track_health_ui.py`. 제품 수정은 기본 없음. 단 R2-O2 수정이 같은 `:1436`을 바꾸므로 같은 단위에서 함께 고정한다. 경우의 수 문서 **필요**. |

## 6. G01BR-16(b)(c) 시험 → **PARTIAL** ((b) CLOSED, (c) OPEN)

| 구분 | 내용 |
| --- | --- |
| 원 정의·oracle | `docs/reviews/g01-gap-ai-security-ui-review.md:74`와 architecture-v1 `:247`. (b) 녹음 동의와 적용 규정 확인 안내. (c) 일시정지가 중단 구간을 되돌리지 않음을 표시한다. 원문 근거 줄의 `3f4ee9f`/`0305306` 시점 문구는 `"Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"`였다. 계획 `s3-bundle-plan.md:28`은 "(b)(c)의 필수 표시 단언은 P01"이다. |
| (b) CLOSED | 제품은 `main.py:287-289` 경고 slot의 초기 문구다. **기존 시험 `tests/ui/test_recovery_ui.py:34`(DEFAULT_WARNING 정확 문자열)과 `:432` `assert window.warning.text() == DEFAULT_WARNING`**이 실제 MainWindow 시작 화면의 정확한 문구를 단언한다. 이 행은 8e09b62(G-P04, 2026-11-23)에서 들어왔고 계획 기준 b925520에도 이미 있었다. 계획이 이 시험을 놓쳤거나, 전용 행을 의도했을 수 있다. R4: 사본에서 1 PASS. 문구를 빼거나 바꾸면 정확 비교가 실패하므로 검출된다(추론, 변이 미실행). |
| (c) OPEN | 제품은 `app/status.py:37-38`이다. `capture_status`가 PAUSED이면 `"Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"`를 반환하고, `main._show_capture_status`가 이를 indicator로 쓴다. tests 전체에서 `중단 구간`·`복원되지` 단언은 복구·확정 문구 두 곳뿐이다(`test_recovery_ui.py:468`, `tests/unit/test_unfinished_sessions.py:602`, `"중단·누락 구간은 복원되지 않습니다."`). 일시정지 표시 단언은 **0건**이다. `test_capture_start_ui.py:40-53`(G07-V cube)은 `"REC" in` 여부만 본다. 실제 창 시험(`:564-569`)도 일시정지 전후 `"REC" not in`만 본다. 절전 복귀 warning(`main.py:436-439`, "중단 구간은 복원되지 않습니다.")도 단언이 없다. `test_capture_start_ui.py:436-437`은 indicator의 "절전 일시정지"·"사용자 동작"만 본다. 정적 판정이다. |
| 남은 최소 범위 | 시험만: 실제 창 일시정지 뒤 indicator 정확 문구 1행, `capture_status(PAUSED…)` 문구 행, 필요하면 절전 복귀 warning 1행. 파일은 `tests/ui/test_capture_start_ui.py`. (b)는 기존 node를 경우의 수 문서에 매핑만 한다. 경우의 수 문서 **필요**(GS-P01 문서 행). 제품 수정 없음. |

## 7. 선행·직렬 정리(제안)

- ui/main.py: PRIV-QTIMER-S3 → GS-P01 → G-P16b → (GS-P10). 서로 바꿔도 되지만 R2-O1이 PRIV-QTIMER와 같은 `operation()`(`main.py:454-484`)을 고치므로 둘은 반드시 직렬로 한다. `next-wave-survey.md:35,199`와 같다.
- ui/content.py: R2-O2 ②의 load 경로는 G-P12c 경계와 겹친다. 예외 종류 추가 여부를 G-P12c 계약에서 같이 정하기를 권한다.
- ui/privacy.py: G02B-01만 해당하고 PRIV-QTIMER와는 겹치지 않는다. 묶음으로 가면 GS-P01 전체 순서를 따른다.
- tasks.py: R2-O1 SAFE_CODES 보강 시 범위 추가 승인이 필요하다.
- 경우의 수 문서: G02B-01·G05R-07·R2-O1·R2-O2·G01BR-12·16(c) 모두 시험을 추가하므로 신규 GS-P01 문서 하나가 필요하다(AGENTS 7항). G05R-07은 g05 문서 절 추가도 가능하다.

## 8. 확인하지 못한 것·불확실한 판단

1. G02B-01 ① 응답 전 구간이 실제 앱에서 얼마나 길게 보이는지 측정하지 않았다. probe는 이벤트 처리 전 시점을 결정적으로 본 것이다. 이를 결함(PARTIAL)으로 볼지, 짧은 과도 상태로 허용할지는 C00 판단이다. 원 oracle의 문언은 "상태 문구가 현재 선택과 일치"다.
2. G02B-01 ③(오류 문구 이월)은 원 검토에 없던 새 관찰이다. 더 보수적인 표시라 S3 이하로 본다. GS-P01 범위에 넣을지는 결정이 필요하다.
3. R2-O2 ①의 전제("녹음이 끝난 창에서 `recorder.recording` 유지")는 코드(`desktop.py:106-145`, main의 삭제 경로에서만 None)와 probe로 확인했다. 실제 GUI 조작 순서로는 재현하지 않았다. probe는 `RecordingService.start/stop`을 직접 불렀다.
4. R2-O2의 녹음 **중** 손상 시나리오(capture 경로의 I1 정지와 GUI 예외의 상호작용)는 실행하지 않았다.
5. 범위 밖 정적 관찰(미재현): closeEvent의 shutdown은 `recorder.close()`를 거쳐 `desktop.py:363-371`에 이른다. 여기서는 `StateConflict`("Session has a deletion intent")만 처리한다. 이력 손상 시 `ValidationError`가 operation 실패로 가서 `closed` 콜백이 불리지 않을 가능성이 있다. 확인하지 않았다.
6. R2-O1의 삭제 실패는 `delete_session`을 raise로 대체한 합성 재현이다. 실제 손상 이력에서 `delete_session`이 raise하는지, 거부 dict를 반환하는지는 따로 확인하지 않았다. 공통 처리 경로의 판정에는 영향이 없다.
7. (b) CLOSED 판정은 test_u1의 단언이 "감지가 경고 slot을 바꾸지 않음"이라는 다른 목적의 부수 단언이라는 점을 전제로 한다. 안내가 다른 경고로 덮인 뒤 다시 보이는지는 요구 해석상 열려 있다(계획·설계 모두 명시 없음).
8. 변이는 G05R-07 한 쌍(R05b+R05d 동시)만 돌렸다. 단독 변이 각각과 다른 항목의 변이는 실행하지 않았다.
9. 판정과 줄 번호는 모두 HEAD cf1e561 기준이다. PRIV-QTIMER-S3나 G-P16b가 먼저 공개되면 줄 번호가 바뀐다.
