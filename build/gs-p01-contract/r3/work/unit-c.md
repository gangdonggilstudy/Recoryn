## 단위 c — GS-P01c 경고 slot과 결과 영역(R2-O1, G05R-07)

제품 파일은 `src/recoryn/ui/main.py`이고 `ui/tasks.py`는 바꾸지 않는다(GD-09). 순서는 PRIV-QTIMER-S3 → GS-P01-OBS1-FIX → GS-P01b → **GS-P01c**다. 삭제 실패 재조회(`refresh_sessions`→`_render_sessions`(:614)→`list_sessions`·`_update_controls`)가 OBS1-FIX의 `_update_controls` 안전화와 GS-P01b C-R9의 `sqlite3.Error` guard에 기대기 때문이다(eval GD-21). 결정은 GD-08·GD-09·GD-12(권고 채택), GD-10·GD-11(root 변경), 새 결정 GD-08a·GD-09a·GD-10a·GD-11a다.

### c.1 현재 사실(행은 fb6c500 기준. QTIMER `4d7b297`은 2026-12-22T18:55:17Z main에 공개됐고, 그 tree의 행은 Q로 적는다)

- `operation()`의 실패(`:472-480`)가 `:478`에서 warning을 직접 써서 alert guard(`:1187-1191`)를 우회한다. QTIMER 후보에서는 같은 문장이 `Q:481`이다. failure는 bookkeeping 뒤 `if not a11y.alive(self): return`(`Q:476-477`)을 갖고, success는 `done(result)` **뒤**의 두 줄만 guard로 감싼다(`Q:469-471`, 직접 확인).
- 장치 alert는 `_health`가 `start()`(`desktop.py:124-126`)에서만 비워지므로, 다음 녹음 시작까지 tick마다 다시 쓰인다(`main.py:1419-1421`). `_alert_text`는 초기화 `:162`(None)와 `_alert`의 `:1457`(Q:1460)에서만 대입되고 지워지지 않는다(직접 확인). `_announce`는 `_alert_text is not None and warning.text() == _alert_text`일 때만 warning을 지킨다(`:1189`, Q:1192).
- 작업 결과 경로 6곳은 모두 warning을 직접 쓴다(직접 확인. 경로 세부는 `research/unit-c.md` §1.2).

| 경로 | HEAD→Q | 사건 | 문구 |
| --- | --- | --- | --- |
| DEVICES | `:530`→`:533` | 장치 새로고침 성공 | `장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.` |
| STARTED | `:561`→`:564` | 녹음 시작 성공 | `AI 실패는 원본 저장을 중단시키지 않습니다.` |
| REFUSAL | `:807`→`:810` | 복구·확정 worker 거부, 그리고 동기 거부(`recover_selected` `:864-866`, busy 검사 없음) | `_REFUSALS[code]` |
| RECOVERED | `:899`→`:902` | 복구 검토 성공 | `복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다.` |
| FINALIZED | `:971`→`:974` | 확정 완료(3변형) | 예: `세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다.` |
| EXPORTED | `:997`→`:1000` | 오디오 내보내기 완료 | `오디오 내보내기 완료: ` + 대상 경로(warning이 유일한 표시) |

- 삭제는 `operation()`에 delete 작업과 `_delete_result` done callback을 넘긴다(`:1025`). 실패하면 공통 failure만 지나고 재조회가 0이다. 삭제 중 `recorder.close()`의 ACK 대기는 `RecordingError("CAPTURE_ACK_PENDING")`(`desktop.py:296`)이고, `tests/integration/test_desktop_independent.py:691`이 "ACK_PENDING"을 단언한다.
- `_delete_result`의 대기·행 없음(`:1044-1048`)과 NOT_FOUND(`:1049-1052`)는 `_announce`만 쓴다. 그래서 alert 표시 중이면 이 두 결과는 어디에도 남지 않는다. 재시도 결과(`_retry_done`의 `:1293`·`:1297`)도 같은 이유로 warning에는 남지 않지만, 완료 문구와 대기 문구는 `deletion_status`(`:1195`·`:1221`)에도 쓰인다.
- `Task` 실패 code 규칙(`tasks.py:68-84`)은 세 단계다. ① `code = getattr(error, "code", None)` ② `StateConflict`·`ValidationError`·`RecordingError`이고 args가 1개 str이며 그 값이 `SAFE_CODES` 안이면 `code = args[0]`(①을 덮어씀) ③ 그 뒤 `code`가 str가 아니거나 `SAFE_CODES` 밖이면 `OPERATION_FAILED_MEDIA_PRESERVED`. 따라서 ①의 `.code`도 `SAFE_CODES` 안일 때만 남는다. `SAFE_CODES`에 삭제 이력 code 2개는 없다.

### c.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-O1 | 전용 결과 영역(새 label, 이름은 구현 계약에서 고정, 후보 `operation_status`·"작업 결과")을 둔다. 모든 `operation()` 실패의 "작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."를 결과 영역에 쓴다 | 다음 tick 뒤에도 남는다. QTIMER guard(`Q:476-477`) 뒤에 쓴다 |
| C-O2 | alert 표시 중이면 warning을 바꾸지 않는다. alert가 없으면 warning에도 쓴다(`_announce` 의미) | `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531`·`:691`, QT-S3-05/06이 그대로 통과 |
| C-O3 | 삭제 실패 뒤 `_adopt_pending`과 `refresh_sessions()`로 재조회한다(`fresh_history=True` 아님, 닫기 요청 중 아님) | 화면의 대기 목록·세션 목록·`deletion_status`·재시도 버튼이 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()` 결과(또는 예외)와 맞는다 |
| C-O4 | 삭제 worker는 예외를 잡아 결과로 돌려준다(GD-09a 권고 α-M). 두 닫힌 code만 정확히 일치할 때 매핑한다: `ValidationError("DELETION_HISTORY_UNAVAILABLE")`→DELETION_HISTORY_UNAVAILABLE, `StateConflict("DELETE_HISTORY_CONFLICT")`→DELETE_HISTORY_CONFLICT(args 1개, 형 정확). 그 밖은 `Task.SAFE_CODES` 규칙(위 ①~③, 같은 객체)을 그대로 쓴다 | `CAPTURE_ACK_PENDING` 등 SAFE code 보존(eval F5). 교차형·args 2개는 일반 code. canary 노출 0 |
| C-O4b | 삭제 실패 표시는 C-O1과 별도 조항이다. 문구 형식은 C-O1과 같고, 결과 영역에는 항상, warning에는 `_announce` 규칙으로 쓴 뒤 C-O3 재조회를 한다 | α-M은 실패를 success 신호로 보내므로 C-O1 경로를 타지 않는다(eval F5). 형식이 같아 `:691` 부분 단언이 유지된다 |
| C-O5 | 작업 결과 경로 6곳(DEVICES·STARTED·REFUSAL(비동기·동기)·RECOVERED·FINALIZED·EXPORTED)을 결과 영역에 쓴다(GD-11 S1). 결과 쓰기와 `_announce`를 묶은 단일 helper를 쓴다 | DEVICES·REFUSAL·RECOVERED·FINALIZED·EXPORTED: 결과 영역 = 문구, warning은 A0이면 문구·A1이면 alert. **STARTED는 GD-11a (b)(root 판정 R2): 결과 영역과 warning에 직접 쓴다. 이것은 I2(alert 우선)의 명시 예외다.** 근거: `_alert_text`가 `:162`·`:1457`에서만 대입되고 지워지지 않으므로, `_announce`로 보내면 이전 녹음의 장치 alert가 시작 결과를 무기한 가린다. 시작 성공은 그 alert의 원천이 끝나는 시점이다(`_health`는 `start()`에서 비워짐, `desktop.py:124-126`) |
| C-O6 | 삭제 결과도 결과 영역에 쓴다(GD-10). 단일 helper가 `_announce` 안에서 결과 영역을 먼저 쓴다 | alert 표시 중에도 NOT_FOUND·대기(행 없음) 결과가 결과 영역에 남는다. 재시도 결과도 같은 helper로 결과 영역에 간다(GD-10a 권고: 포함) |
| C-O7 | 결과 영역 수명(GD-08 조건, GD-08a 권고 LT-B): 결과 영역은 "마지막으로 완료된 operation의 결과(없으면 빈 문자열)"다. success는 `done(result)` 앞에서 두 번째 alive guard 안에서 비우고, done이 쓰면 그 문구가 남는다. failure는 실패 문구로 교체한다. 동기 거부는 교체한다 | 실패 뒤 문구 없는 성공에서 이전 실패가 남지 않는다. 같은 callback 안의 `_drain_power` 연쇄 시작이 방금 쓴 결과를 지우지 않는다(LT-A의 위험) |
| C-O8 | 범위 밖 경로 `:434`·`:436`(전원 알림), `:542`·`:1466`(즉시 안내)는 바꾸지 않고 결과 영역도 건드리지 않는다 | LT-08 |
| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 재주장)은 사실로 적고 바꾸지 않는다(GD-12) | 시험은 완료 직후와 다음 `_tick()` 뒤를 모두 관측한다 |

### c.3 경우의 수(목표 문서 `docs/testing/gs-p01c-warning-slot-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| O1 공통 실패 | K4×A4×F4 16 + K1×A4×{F1, F3, F4} 12 + **K1×{A0, A1}×F2 2(eval F5)** + K3×{A0, A1, A2}×F2 3 + K2×{A0, A1}×F2 2 | **35 / 0** |
| LT 수명 | LT-01 실패→다음 operation 진행 중, 02 실패→결과 없는 성공, 03 실패→결과 있는 성공, 04 실패→실패, 05 결과가 재주장 alert·tick 3회 뒤 유지, 06 동기 거부가 교체, 07 절전 연쇄(수명 안 판별 행), 08 범위 밖 경로가 결과 영역 불변 | **8 / 0** |
| G05 삭제 결과 | alert{A0, A1} × {완료, 대기·행 있음, 대기·행 없음, NOT_FOUND} 8 + 재시도 alert{A0, A1} × {완료, 실패} 4(GD-10a) | **12 / 0** |
| S1 작업 결과 | 경로{DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED} × alert{A0, A1} | **14 / 0** |
| 합계 | | **69 / 0** |

- **동치류.**
  - A는 A0 없음, A1 표시 중·일회성(fixture), A2 표시 중·tick 재주장(실제 `DesktopRecorder` health), A3 stale이다.
  - F는 F1 임의 예외(canary), F2 SAFE code(`RecordingError("CAPTURE_ACK_PENDING")`), F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`, F4 `StateConflict("DELETE_HISTORY_CONFLICT")`다.
  - K는 K1 삭제, K2 종료, K3 캡처 제어, K4 기타다.
- **S1 STARTED 기대(GD-11a (b), I2 예외).** STARTED×A0과 STARTED×A1 모두 완료 직후 결과 영역과 warning이 정확히 `AI 실패는 원본 저장을 중단시키지 않습니다.`다. A1에서도 alert를 지키지 않는다. 이 행은 I2 예외를 고정하는 유일한 행이며, 다른 S1 경로의 A1 행(warning = alert)과 기대가 반대다. A1에서 `_alert_text`는 그대로 남지만 warning 문구가 달라져 `:1189` 조건이 거짓이 되므로, 이후 `_announce` 결과는 warning에도 쓰인다. 다음 `_tick()`에서 새 health 관측이 있으면 `_alert`가 다시 쓴다(C-O9).
- **제외와 사유.**
  - S1·G05 × {A2, A3}: 결과 쓰기를 단일 helper로 강제하므로 O1 K4×{A2, A3}이 같은 함수를 덮는다. 구현이 경로별 인라인이면 이 제외는 무효다.
  - K2×A2: 구성이 무겁고 종료 뒤 tick이 return한다.
  - FINALIZED 3변형 중 대표 외, REFUSAL code 6종 중 대표 외: 표시 규칙이 변형·code와 독립이다.
  - 파괴된 창 × 결과 영역: QTIMER 회귀 QT-S3-03/04/07/08로 대응한다.
  - 선택 행(정확 일치 경계 교차형·args 2개, 자연 F3): 분모 밖 선택으로 둔다.
- **oracle.**
  - 문구는 계약 표의 손 리터럴이다. alert는 시험 리터럴로 만든다(`"장치 상태: " + "GSP01_X"`).
  - `_REFUSALS`·`_DELETION_REASONS`·`SAFE_CODES`를 import해 기대를 만들지 않는다. code 매핑은 c.1의 손 표를 쓴다.
  - 재조회는 시험이 직접 부른 저장 진실과 대조한다.
  - EXPORTED는 `base`의 유일한 자식 폴더로 `"오디오 내보내기 완료: " + str(child)`를 정확히 비교한다.
  - 관측은 완료 직후와 `timer.stop()` 뒤 직접 `_tick()`의 두 시점이다.
- **이력 영수증 전제(RV-02, contract §2.1).** GS-P01c는 69행 모두 행마다 새 창 + 새 Library를 쓰고, 행 동작 전에 READY를 단언한다. 창을 공유하지 않는다. LT-07·LT-08은 예외 행이다(절전 사건이 영수증을 무효화). 절전 전에는 READY를 단언하고, 그 뒤의 결과 영역·warning 기대는 그대로다. O1-K1의 F3 주입 행은 예외가 아니다.
- **기존 시험 대응(회귀).**
  - G05-FIX1-0006~0008, G05-FIX2-0000~0003(FIX2-0000은 G05-A0-NOTFOUND의 warning 문구와 같은 사실)
  - `test_desktop_ui.py:57-71`
  - `test_desktop_independent.py:500-531`·`:662-695`
  - `test_recovery_ui.py` G04-U2·U5·U7
  - QTIMER 공개 뒤 QT-S3-01~08
- **변이(필수 11):** R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8, **MG10**(`_announce`가 alert 중 결과 영역 쓰기 전에 return → G05-A1 검출, C-O6/GD-10), **MG11**(EXPORTED를 직접 setText로 되돌림 → S1-EXPORTED 검출, C-O5/GD-11). MG10·MG11은 root 판정 GD-22a(R2)로 필수가 됐다.
  - MO-5는 주입이 intent 기록 뒤여야 하고, 대기·세션 목록을 모두 저장 진실과 대조해야 검출된다.
  - 권고 추가 후보(root 판정 대기): MO-12(두 code 밖을 모두 일반 code로 → K1×F2와 `:691` 검출), MLT-1(success 비움 제거 → LT-02 검출).
  - 선택: MO-6, MO-9, R05x, MLT-3(success 비움 guard 제거 → QT-S3-03/04 검출).
- **시험 파일.** 새 `tests/ui/test_gsp01c_warning_slot_ui.py`에 둔다. 기존 시험 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 QTIMER 공개 tree(+3/+7)에서 다시 고정한다.
