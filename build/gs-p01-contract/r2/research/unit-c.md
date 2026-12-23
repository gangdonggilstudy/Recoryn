RESEARCH_UNIT_C: DONE

# GS-P01c 경고 slot·결과 영역 조사 (r2 단위 c: R2-O1, G05R-07, GD-08~GD-11)

- 기준: main `fb6c500`(src는 `cf1e561`과 같음. `git diff --stat cf1e561 fb6c500 -- src tests`는 `tests/ui/test_device_policy_ui.py` +14만). 선행 후보 PRIV-QTIMER-S3 공개 커밋 `4d7b297`(branch `task/priv-qtimer-s3-publish`, parent `fb6c500`)의 `main.py`는 `build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py`와 같다(`diff --strip-trailing-cr` 차이 0).
- 방법: 정적 읽기만 했다. 시험·변이·probe 실행 0, Git 쓰기 0, 쓰기는 이 파일 하나다. scratchpad에 `git show 4d7b297:src/recoryn/ui/main.py` 사본 1개를 행 번호 대조용으로 만들었다(저장소 밖).
- 표기: **[확인]** 이 세션이 원문 행을 직접 읽음. **[추론]** 정적 추론, 미실행. **[제안]** 계약 후보. 행 번호는 `H:`=HEAD(fb6c500), `Q:`=QTIMER 공개 tree(4d7b297). 접두가 없으면 HEAD다.
- r2 작업 초안 `build/gs-p01-contract/r2/work/case_ids_r2.py`(unit c: O1 35, LT 3, G05 8, S1 12 = 58)를 읽기만 했고 §5에서 대조한다.

---

## 0. 핵심 결론

1. **QTIMER 이동량 [확인]:** `H:475`~`H:1481`은 `+3`, `H:1488` 이후는 `+7`이다. S1 경로는 `Q:533`·`Q:564`·`Q:810`·`Q:902`·`Q:974`·`Q:1000`, 실패 표시는 `Q:481`, `_delete_result`는 `Q:1030-1063`, `_announce`는 `Q:1190-1194`다. 범위 밖 `:434`·`:436`은 그대로, `:542`→`Q:545`, `:1466`→`Q:1469`다.
2. **QTIMER success 꼬리는 `done(result)`를 보호하지 않는다 [확인].** guard(`Q:469`)는 done 뒤의 `_update_controls`·`_drain_power`만 감싼다. `failure`는 `Q:476-477`에서 bookkeeping 직후 return한다. 따라서 결과 영역을 success에서 비우려면 `done(result)` **앞**에 **별도 alive guard**가 필요하다. guard가 없으면 파괴된 창의 종료 완료(QT-S3-03/04)에서 excepthook이 난다 [추론].
3. **`:561`(녹음 시작 완료)은 다른 S1 경로와 성격이 다르다 [확인 + 추론].**
   - 근거: `DesktopRecorder.start`는 `_health`를 비우고(`app/desktop.py:124-126`) `recording`을 교체한다(`:129-130`). 즉 장치·저장·유실 세 alert의 원천이 모두 끝난다.
   - 문제: `_alert_text`는 `H:1457` 한 곳에서만 쓰이고 지워지는 곳이 없다. 그런데 `:561`을 `_announce`로 바꾸면, 이전 녹음의 alert 문구가 다음 직접 쓰기(`:434`·`:436`·`:542`·`:1466`)가 올 때까지 warning에 계속 남는다. 그동안 이후 모든 결과의 warning 쓰기도 막힌다. 이는 GD-12(alert 수명 범위 밖)와 충돌한다.
   - 할 일: **root 결정(GD-11a)이 필요하다.** 권고는 "`:561`은 결과 영역과 warning에 **직접** 쓴다"이다. HEAD의 alert 종료 시점이 유지된다.
4. **GD-10의 가장 작은 구현은 `_announce` 안에서 결과 영역에 쓰는 것이다 [확인 + 추론].**
   - `_announce` 호출 5곳(`H:1034`, `:1046`, `:1052`, `:1220`, `:1293`)은 모두 삭제·재시도 결과다.
   - 그래서 재시도 결과(`_retry_done`)도 자동으로 결과 영역에 간다. 재시도 행을 넣을지 root가 정해야 한다(GD-10a).
   - G05 8칸 중 alert가 있을 때 결과 문구가 **어디에도 남지 않는** 칸은 A1×대기·행 없음, A1×NOT_FOUND 두 칸이다.
5. **결과 영역 수명 권고는 LT-B(완료 기준)다 [제안].**
   - 규칙: success는 `done` 앞에서 결과 영역을 비우고(alive guard 안), failure는 실패 문구로 교체한다. tick·백그라운드 갱신·범위 밖 직접 쓰기는 결과 영역을 건드리지 않는다.
   - LT-A(시작 때 비움)는 위험하다. `failure`/`success` 꼬리의 `_drain_power()`가 같은 callback 안에서 절전 operation을 시작하면, 방금 쓴 실패 문구가 즉시 지워진다(`H:480`, `:442-452`).
6. **K1×F2 [확인]:** 삭제 worker의 `recorder.close()` → `_close_sources`가 source stop 실패 시 `RecordingError("CAPTURE_ACK_PENDING")`를 낸다(`app/desktop.py:284-296`). 이것은 SAFE code다(`tasks.py:38`). 선례 node는 `test_desktop_independent.py::test_b21_delete_keeps_pending_capture_handle_then_clears_stale_polling[True]`의 `:691` 부분 문자열 단언이다.
   - α의 정확 일치 두 code 밖은 Task 규칙(`tasks.py:74-83`)을 그대로 따라야 한다. 아래 F5 대안 중 하나를 골라야 한다(§4.4):
     - α-M: worker에서 같은 규칙으로 매핑하고 재조회까지 한다.
     - α-R: 재전파한다. 공통 failure를 타고, 재조회는 없다.
7. **행 수 제안:** O1 35 + LT 8 + G05 8 + S1 14 = **65**(r2 초안 58 대비 +7). 선택 항목을 더하면 최대 72다(재시도 4, 정확 일치 경계 2, 대기·행 없음 자연 경쟁 1).
8. **변이:**
   - 필수 9개(R05b, R05d, MO-1~MO-5, MO-7, MO-8)는 새 구조에서도 모두 의미가 있다. 단 MO-5는 K1×F3/F4 주입 지점과 단언 대상을 계약에 고정해야 한다.
   - 새 필수 후보는 4개다. MG10(GD-10), MG11(GD-11), MO-12(F5: ACK_PENDING 보존), MLT-1(GD-08 수명).

---

## 1. S1 경로 6곳 (GD-11)

### 1.1 HEAD → QTIMER 행 이동표 [확인]

`git diff fb6c500 4d7b297 -- src/recoryn/ui/main.py`의 hunk는 `@@ -466,12 +466,15 @@`(+3)과 `@@ -1479,12 +1482,16 @@`(+4)다. 아래는 `grep -n` 양쪽 대조 결과다.

| 대상 | HEAD | QTIMER | 이동 |
|---|---|---|---|
| `operation()` 정의 / `success` | 454 / 464-470 | 454 / 464-471 | 0 / done 뒤 +1 |
| success 꼬리 guard | — | 469 `if a11y.alive(self):` | 신규 |
| `failure` 정의 / 신규 guard | 472 / — | 473 / 476-477 | +1 / 신규 |
| 실패 표시 `warning.setText("작업 실패: …")` | 478 | 481 | +3 |
| `_power_event` `:434`·`:436` | 434·436 | 434·436 | 0 |
| P1 `refresh_devices.show` | 530 | 533 | +3 |
| `start_recording` 즉시 안내 | 542 | 545 | +3 |
| P2 `started` | 561 | 564 | +3 |
| P3 `_show_refusal` 정의(쓰기 행) | 806(807) | 809(810) | +3 |
| P3 진입: 동기 `recover_selected` / recover done / finalize done | 865 / 886 / 960 | 868 / 889 / 963 | +3 |
| P4 `recover_selected.done` 쓰기 | 899 | 902 | +3 |
| P5 `finalize_selected.done` 쓰기 | 971 | 974 | +3 |
| P6 `export_selected` lambda | 997 | 1000 | +3 |
| `delete_selected` worker / `operation(delete, …)` | 1015-1023 / 1025 | 1018-1026 / 1028 | +3 |
| `_delete_result` | 1027-1060 | 1030-1063 | +3 |
| `_observe_pending` | 1062-1070 | 1065-1073 | +3 |
| `_announce` | 1187-1191 | 1190-1194 | +3 |
| `_show_pending_deletions` / announce 쓰기 | 1193-1221 / 1220 | 1196-1224 / 1223 | +3 |
| `_retry_done` / `_announce(note)` / `announce=True` | 1271-1298 / 1293 / 1297 | 1274-1301 / 1296 / 1300 | +3 |
| `_tick` / `_alert` | 1411-1454 / 1456-1458 | 1414-1457 / 1459-1461 | +3 |
| `closeEvent` / busy 안내 / `closed` | 1460 / 1466 / 1481-1487 | 1463 / 1469 / 1484-1494 | +3, closed 안 +3~+7 |
| `shutdown` / `operation(shutdown, closed)` | 1489 / 1498 | 1496 / 1505 | +7 |

### 1.2 경로 표 [확인, 도달 방법의 "제안" 칸만 추론]

공통 사실:
- 여섯 경로 모두 `self.warning.setText(...)`를 직접 호출한다. 그래서 alert guard(`H:1189`)를 **무시**한다.
- 결과 영역이 없으므로 alert가 tick마다 다시 쓰이면(A2) 다음 tick에 문구가 사라진다.
- 여섯 경로의 실패는 모두 공통 `failure`(`H:478`/`Q:481`)로 간다. 예외는 P3뿐이다. P3에서는 `StateConflict`·`KeyError`가 `_refusal`(`H:798-804`)에서 dict가 되어 **성공 경로**로 간다.

| ID 후보 | 행 H→Q | 사용자 동작·callback | 시점 | 현재 문구(정확) | 분류 | alert 존중 | 실패 시 다른 경로 | 결정적 도달(선례 node) |
|---|---|---|---|---|---|---|---|---|
| P1 DEVICES | 530→533 | "장치 새로고침" 버튼 → `refresh_devices` → `operation(enumerate_devices, show)`(`H:532`) | operation done(성공) | `장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.` | 성공(정보) | 무시 | `list_devices` 예외 → W3 | UI 선례 0. 제안: `sys.modules["recoryn.capture.devices"]`에 가짜 module을 넣는다(`list_devices`가 `.flow/.name/.default/.device_id` 항목 반환). 가짜 module 방식은 `tests/ui/test_desktop_ui.py::test_end_to_end_record_pause_resume_stop_ui`(`:92-95`)에서 가져온다. 녹음 중에는 버튼이 비활성이다(`H:498`) |
| P2 STARTED | 561→564 | 녹음 시작(Ctrl+R/버튼) → `operation(start, started)`(`H:566`) | operation done | `AI 실패는 원본 저장을 중단시키지 않습니다.` | 성공(시작 안내) | 무시 | `recorder.start`·`probe_device` 예외 → W3, 그리고 `_capture_request` 해제와 indicator 갱신(`H:475-477`) | `test_desktop_ui.py::test_end_to_end_record_pause_resume_stop_ui`(`:74-103`), `tests/integration/test_desktop_independent.py::test_normal_native_status_is_not_presented_as_capture_failure`(`:365-389`, 가짜 `probe_device`와 `ControlledSource`) |
| P3 REFUSAL(비동기) | 807→810 | 복구 검토/세션 확정 → worker가 `StateConflict`·`KeyError`를 `{"refused": code}`로 반환 → done `H:886`/`:960` | operation done | `_REFUSALS[code]` 6종(`H:65-72`). 예: `녹음 중인 세션은 정지 후 복구하거나 확정할 수 있습니다.` | 거부 | 무시. 직후 `refresh_sessions()`(`H:808`) | 매핑 밖 예외 → W3 | `tests/ui/test_recovery_ui.py::test_u7_live_recording_refuses_recovery_review`(G04-U7, `:600`, `:613` 정확 비교) |
| P3s REFUSAL-SYNC | 807→810 | 복구 검토 클릭 때 `_inventory[sid]["inspection_error"]`가 있음(`H:864-866`) | **즉시**(operation 없음) | `_REFUSALS["INSPECTION_UNSAFE"\|"INSPECTION_UNAVAILABLE"]` | 거부 | 무시 | — | `test_recovery_ui.py::test_bad_session_is_actionable_without_disabling_safe_session_finalize[G04-FIX2-UI-0\|1]`(`:711`, `:742` 부분, **win32 NTFS 전용**). 비NTFS 제안: `Library._inspect_media_path`가 `OSError`를 내게 한다 → `INSPECTION_UNAVAILABLE`(`storage/library.py:3148-3151`) |
| P4 RECOVERED | 899→902 | 복구 검토 성공 → done `H:884-901` | operation done | `복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다.` | 성공(주의) | 무시. details에도 결과가 있다(`H:898`) | 비거부 예외 → W3 | `test_recovery_ui.py::test_u2_recovery_review_is_structured_not_a_dict`(G04-U2, `:441`, `:470` 부분) |
| P5 FINALIZED | 971→974 | 세션 확정(대화상자 승인) → done `H:958-978` | operation done | 3변형. ① `이미 확정됨 · 건강 판정 보류 · 기존 확정 상태를 유지합니다.`(already_finalized 그리고 finalized False) ② `건강 판정 보류 · 확정하지 않았습니다. 원본을 보존합니다.`(finalized False) ③ `세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다.` | 성공 / 보류(정보) | 무시. details에도 있다 | 현재 세션이면 worker의 `recorder.close()` ACK 실패 → W3(SAFE code) | ③ `test_recovery_ui.py::test_u5_finalize_then_export_from_the_list`(G04-U5, `:549`, `:566` 부분). ① `tests/ui/test_track_health_ui.py::test_reviewer_presentation_and_late_diagnostics[G08-FIX1-20]`(`:81` 부분). ② 단언 0 |
| P6 EXPORTED | 997→1000 | 내보내기 → 폴더 대화상자 → `operation(export, lambda)` | operation done | `오디오 내보내기 완료: ` + `str(destination)`. destination은 `Path(base)/("Recoryn-"+sid[:12]+"-"+str(time.time_ns()))`(`H:989`) | 성공 | 무시. **warning이 유일한 표시다** | `_export` 예외 → W3 | G04-U5(`:568-576` startswith, `QFileDialog.getExistingDirectory` monkeypatch). 독립 oracle 제안: `base`의 유일한 자식 폴더 `child`로 `"오디오 내보내기 완료: " + str(child)`를 정확히 비교한다 |

- `recover_selected`에는 `busy` 검사가 없다. 그래서 P3s 동기 거부는 다른 operation이 진행 중이어도 쓰인다 [확인 `H:859-866`].
- 범위 밖 직접 쓰기(GD-11)는 `:434`, `:436`(전원 알림), `:542`, `:1466`(즉시 안내)다. 이 경로들은 결과 영역을 건드리지 않는다. 그래도 계약에 "건드리지 않음"을 행 하나로 고정하기를 권한다(§3.4 LT-08) [제안].

### 1.3 `:561`의 alert 수명 문제 (GD-11a, root 결정 필요)

| 안 | 내용 | A1/A2에서 시작 성공 뒤 warning | 영향 |
|---|---|---|---|
| (a) `_announce`로 통일 | 다른 S1과 같다 | 이전 녹음의 alert가 남는다. tick이 다시 쓰지 않는데도(원천이 지워졌으므로) **무기한** 남는다 | `_alert_text`가 지워지지 않아(`H:1457`이 유일한 쓰기) 이후 모든 `_announce`가 warning을 건너뛴다. GD-12(alert 수명 범위 밖)를 사실상 바꾼다 [추론] |
| (b) 결과 영역 + warning 직접 쓰기 **(권고)** | 시작 성공은 alert 원천 종료 시점과 같다(`desktop.py:124-130`) | W6 | HEAD의 alert 종료 시점을 유지한다. 시작 중 새 장치 경고가 나면 다음 tick(≤250 ms)에 alert가 다시 쓰인다 [추론] |
| (c) `_announce` + 시작 성공 때 `_alert_text=None` | alert 수명 규칙을 명시적으로 바꾼다 | W6 | GD-12 범위를 넓힌다 |

(b)를 고르면 S1-STARTED-A1의 기대는 `warning == W6`이고 결과 영역도 W6다. 다른 다섯 경로의 A1 기대(`warning == alert`)와 다르다. 이를 계약에 명시한다.

---

## 2. G05 확장: alert{A0, A1} × 삭제 결과 4

### 2.1 현재 경로(HEAD, QTIMER는 +3) [확인]

- 공통:
  - `_delete_result` 맨 앞에서 `_completion_note`를 정한다(`H:1030-1032`). 완료일 때만 문구가 있다.
  - `_adopt_pending(start, snapshot)`(`H:1037`)는 삭제 시작 때의 `_pending_generation`과 같을 때만 snapshot을 적용한다(`H:1105`).
  - 이어서 `refresh_sessions()`(`H:1055`)가 백그라운드 재조회를 한다.
  - tick은 `_show_pending_deletions()`를 announce 없이 부른다(`H:1452-1454`).
- 아래 reason은 fixture가 만든 `MEDIA_REMOVAL_FAILED`(Blocker 잠금)이고, 이것이 `원본 파일 제거 실패`가 된다(`H:81`). 따옴표 `‘ ’`는 U+2018/U+2019다(`od` 확인).

| 칸 | 분기(H행) | warning(A0) | warning(A1) | deletion_status(settle 후) | alert 중 결과가 남는 곳 |
|---|---|---|---|---|---|
| DONE 완료 | `:1033-1034` `_announce("로컬 삭제를 완료했습니다.")` | `로컬 삭제를 완료했습니다.` | alert | `로컬 원본·기록 삭제 완료 · 내보낸 사본은 남습니다.` | deletion_status(다른 문구) |
| PENDING-ROW 대기·행 있음 | `:1040-1043` → `_show_pending_deletions(announce=True)` → `:1220` `_announce(pending)` | `삭제 대기 1건 · 원본 제거 보류 · 원본 파일 제거 실패. 원본 제거나 기록 정리가 끝나지 않아 아직 삭제되지 않았습니다. 종료 확인 후 ‘삭제 대기 재시도’를 선택하세요.` | alert | warning(A0)과 같은 문구 | deletion_status(같은 문구) |
| PENDING-NOROW 대기·행 없음 | `:1044-1048` | `삭제 대기 · 원본 파일 제거 실패 · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다.` | alert | (오류 주입이 지속되는 fixture) `삭제 이력 확인 불가 · 삭제 대기 목록을 확인하지 못해 재시도를 막았습니다. ‘새로고침’으로 다시 확인하세요.` | **없음**. deletion_status는 원인만 보이고 결과("대기")는 없다 |
| NOTFOUND | `:1049-1052` `_announce(_REFUSALS["NOT_FOUND"])` | `세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다.` | alert | `""` | **없음** |

- PENDING-NOROW로 가는 원인은 두 가지다 [확인 + 추론].
  - ① snapshot이 error다. `_apply_pending`이 목록을 유지하고 unconfirmed로 둔다(`H:1124-1126`).
  - ② 삭제 중 `refresh_sessions()`가 `_pending_generation`을 올렸다. 그러면 `_adopt_pending`이 건너뛰고(`H:1105-1106`), 옛 dict에 행이 없다. 문구의 "목록을 다시 확인합니다"는 원인 ②의 의미에 가깝다.
- fixture 후보:
  - ①-a: `window._observe_pending`을 monkeypatch한다. 재감사 probe `build/gs-p01-reaudit/evidence/test_gsp01_reaudit_probe.py:405-432`의 방식이며 private 결합이다.
  - ①-b: `window.library.pending_deletions`가 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 내게 한다. `_observe_pending`의 `except ValueError`가 error로 닫는다(`H:1066-1070`). library 경계라 덜 결합되므로 권고한다.
  - ②: `library.delete_session` wrapper에 barrier를 두고, 대기 중 GUI thread에서 `refresh_sessions()`와 settle을 한 뒤 해제한다. 자연 경로이며 선택 행 후보다.

### 2.2 GD-10 적용 후 기대 후보 [제안]

구현 H1(권고): `_announce(text)`가 **먼저 결과 영역에 text를 쓰고**, 그다음 기존 guard로 warning을 쓰거나 건너뛴다. 결과 영역의 이름은 r1 C-O1 후보 `operation_status`, 접근성 이름 "작업 결과"다.

| 칸 | 결과 영역(A0·A1 공통) | warning A0 | warning A1 | 다음 `_tick()` 뒤 |
|---|---|---|---|---|
| DONE | `로컬 삭제를 완료했습니다.` | 같은 문구 | alert | 둘 다 불변(A1은 일회성 fixture라 재주장이 없다) |
| PENDING-ROW | 위 대기 1건 문구 | 같은 문구 | alert | 불변. deletion_status는 tick이 다시 써도 같은 문구다 |
| PENDING-NOROW | 위 대기·행 없음 문구 | 같은 문구 | alert | 불변 |
| NOTFOUND | `세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다.` | 같은 문구 | alert | 불변 |

- 공통 추가 단언(기존 G05와 같은 저장 진실):
  - NOTFOUND: journal 비어 있음, `deleted_row is None`, 폴더 보존(FIX2-0000의 `:815-819` 방식)
  - DONE: `deleted_row == (gen, "DELETED_LOCAL")`
  - PENDING-*: `library.pending_deletions()`를 직접 불러 SID 행 존재(①-b라면 해제 뒤)
- 구현 H2(대안): `_announce`는 그대로 두고 새 helper `_report(text)`(결과 영역 + `_announce`)를 만든다. 삭제 호출 5곳을 `_report`로 바꾼다. 관측 결과는 H1과 같고, 변이 정의만 달라진다(§6).

### 2.3 재시도 결과 (GD-10a, root 결정)

H1을 쓰면 `_retry_done`의 `_announce(completion_note)`(`H:1293`)와 `_show_pending_deletions(announce=True)`(`H:1297`)도 결과 영역에 쓴다. g05 계약 `docs/testing/g05-pending-deletion-cases.md:454`는 "사용자 삭제·재시도 결과"를 같은 규칙으로 묶는다.

| 선택 | 행 |
|---|---|
| 재시도도 범위에 넣음(권고, H1의 자연 결과) | A{0,1} × RT{DONE: `로컬 원본·기록 삭제 완료 1건 · 내보낸 사본·외부 백업은 남습니다.`, FAIL: 대기 1건 문구} = **+4** |
| 삭제만 | `_announce`를 쓸 수 없고 H2(호출처 선택)가 필요하다. 재시도 결과가 결과 영역에 없음을 행으로 고정한다(+2) |

### 2.4 기존 시험 대응 [확인]

| 칸 | 기존 node | 단언 | GD-10 뒤 |
|---|---|---|---|
| A0×DONE | 없음(`로컬 삭제를 완료했습니다` tests grep 0) | — | 신규 |
| A1×DONE | `test_pending_deletion_ui.py::test_a_first_delete_completion_does_not_replace_an_active_alert[G05-FIX2-0003]`(`:890-910`) | `warning == alert`, deletion_status "로컬 원본·기록 삭제 완료" | 회귀 기준으로 유지. 결과 영역 단언은 신규 행 |
| A0×PENDING-ROW | `test_desktop_independent.py::test_b21_delete_pending_reader_is_visible_as_pending_not_silent_disappearance`(`:849-853`, tick 3회 뒤 "삭제"·"대기" 포함), `tests/ui/test_live_ui.py:334`("삭제 대기" 포함) | 부분 문자열 | 신규 정확 행 |
| A1×PENDING-ROW | 없음. FIX1-0008(`:768-788`)과 FIX2-0002(`:847-886`)는 **재시도**다 | — | 신규 |
| A0×/A1×PENDING-NOROW | 없음(문구 grep 0). probe 초안만 있음 | — | 신규 2 |
| A0×NOTFOUND | `…::test_deleting_a_folder_only_entry_never_reports_a_pending_deletion[G05-FIX2-0000]`(`:797-819`, `:814` 정확) | warning 정확 | 회귀 기준 유지 |
| A1×NOTFOUND | 없음(probe `:384-402`만) | — | 신규 |
| 공통 | FIX1-0006(실제 timer, AL3 재주장, `:697-728`), FIX1-0007(tick 3회와 새로고침, `:744-765`), FIX2-0001(alert 없는 tick이 다른 안내를 다시 쓰지 않음, `:822-844`) | warning 수명 | 회귀 기준. 결과 영역이 tick에 불변인지는 LT-05에서 본다 |

- A1 fixture는 `device_alert`(`test_pending_deletion_ui.py:731-741`)다. `recorder.observations`가 사건 1개를 pop한 뒤 원본에 위임한다. 즉 **일회성**이다 [확인].
- G05 8칸을 모두 신규로 두면 FIX2-0000·0003은 바꾸지 않는다. 최소안은 6칸이다. 기존 두 node에 결과 영역 단언을 더하면 되지만, G05 소유 시험을 수정해야 해서 권하지 않는다.

---

## 3. 결과 영역 수명 (GD-08 조건)

### 3.1 새 구조에서 결과 영역을 쓰는 곳 전수 [추론, 쓰기 지점은 확인]

| 쓰기 지점 | 계기 | 결과 영역 동작 |
|---|---|---|
| `operation.failure`(`Q:481` 자리, QTIMER guard `Q:476-477` 뒤) | 모든 MainWindow operation 실패 | 실패 문구로 교체 |
| `_announce` 호출 5곳(H1) | 삭제·재시도 done | 결과 문구로 교체 |
| S1 6경로(P1~P6, P3s) | done 또는 동기 거부 | 결과 문구로 교체 |
| (수명안에 따라) `operation()` 시작 또는 `success`의 `done` 앞 | 다음 operation | 비움 |
| 쓰지 않는 곳 | `_tick`(`H:1411-1454`), `_apply_pending`/`_render_pending`/`_show_pending_deletions(announce=False)`, inventory·history·policy worker, `ai_bridge.operation`(`ai_bridge.py:371`, 자체 `job_status`), `_power_event`, `:542`, `:1466` | 불변 |

### 3.2 수명 규칙 후보

| 안 | 규칙 | 장점 | 위험 [추론] |
|---|---|---|---|
| LT-A 시작 비움 | `operation()`이 busy 검사를 통과하면(`H:459` 뒤) 비운다. 완료 때 쓴다 | 진행 중에 이전 결과가 남지 않는다. 시작은 항상 살아 있는 창이라 guard가 필요 없다 | `failure`·`success` 꼬리의 `_drain_power()`(`H:470`·`:480`)가 `_pending_suspend`이면 같은 callback 안에서 `operation(power.suspend)`(`:452`)를 시작한다. 그러면 **방금 쓴 결과가 0 ms 만에 지워진다**. 종료 operation 시작 때도 비워진다 |
| **LT-B 완료 기준(권고)** | success는 `done(result)` **앞**에서 비우고(`a11y.alive(self)` guard 필요), done이 쓰면 그 문구가 남는다. failure는 실패 문구로 교체한다 | "결과 영역 = 마지막으로 완료된 operation의 결과(없으면 빈 문자열)"라는 단순한 oracle. 같은 callback 안의 연쇄 시작과 무관하다 | 다음 operation이 진행되는 동안 이전 결과가 남는다. 절전 연쇄에서는 power operation **완료** 때 비워진다 |
| LT-B′ | LT-B와 같되 `_drain_power` operation은 비우지 않는다 | 절전 연쇄에서도 사용자 결과가 남는다 | `operation()`에 인자가 생기거나 `_drain_power` 전용 경로가 필요하다. 변경이 커진다 |
| LT-C 비우지 않음 | 교체만 한다 | 가장 작다 | GD-08이 경고한 오표시(실패 뒤 문구 없는 성공에서 이전 실패가 남음). **불가** |

### 3.3 QTIMER guard와의 맞물림 [확인 + 추론]

- QTIMER success(`Q:464-471`)의 구조는 `discard` → `busy=False` → `done(result)`(**guard 없음**) → `if a11y.alive(self): _update_controls(); _drain_power()`다.
  - `done`에 guard를 두지 않은 데는 이유가 있다. 종료 `closed`가 파괴된 창에서도 filter 제거와 `_closing=True`를 해야 하기 때문이다(QTIMER R3).
- LT-B의 비움은 기존 guard 안(`Q:469-471`)에 넣을 수 없다. done 뒤라서 방금 쓴 결과를 지우기 때문이다. 그래서 `Q:466`과 `Q:467` 사이에 **두 번째 alive guard**를 두고 비워야 한다.
  - guard가 없으면 QT-S3-03/04(성공·파괴된 창)에서 삭제된 QLabel 접근 → `RuntimeError` → excepthook이 된다. 이때 회귀가 검출된다(변이 MLT-3).
- failure 쪽 새 쓰기(결과 영역·`_announce`)는 QTIMER의 `Q:476-477` return 뒤에 온다. 파괴된 창에서는 실행되지 않는다(QT-S3-07/08 회귀).
- 살아 있는 창의 종료 실패(QT-S3-05/06, `test_desktop_independent.py:531`)는 A0이다. 그래서 warning에 code가 남는 기대는 바뀌지 않는다. 결과 영역에도 같은 실패 문구가 들어간다.
  - `central.setEnabled(False)`(`H:1479`)는 텍스트 갱신을 막지 않는다 [추론].
- LT-A를 고르면 비움이 `operation()` 시작(`H:459-460`)에 있다. 이 경우 QTIMER와 겹치지 않고, OBS-1(`H:460` `_update_controls` 예외)보다 앞에 두면 P01b와도 독립이다.

### 3.4 수명 행 후보 (LT-B 기준 기대, LT-A 차이는 괄호)

| ID 후보 | 사건열 | 결과 영역 기대 | warning 기대 | 결정적 구성 |
|---|---|---|---|---|
| GSP01C-LT-01 fail-then-next-op-running | K4 실패(F2) → 다음 `operation(held)` 시작, 미완료 | 이전 실패 문구 유지(LT-A: `""`) | 불변 | `threading.Event` barrier. 선례: `test_desktop_independent.py::test_b21_power_notice_serializes_capture_ack_and_requires_new_epoch`의 `held_control`(`:633-638`) |
| GSP01C-LT-02 fail-then-silent-success | 실패 → 다음 `operation(lambda: None)` 성공(done 없음) | `""` | 불변(실패 문구가 warning에 남는 것은 현 동작) | 직접 `window.operation` |
| GSP01C-LT-03 fail-then-result-success | 실패 → 다음 성공이 결과를 씀(예: K1×F2 뒤 ACK 해소 후 재삭제 DONE) | `로컬 삭제를 완료했습니다.` | A0 같은 문구 | `test_b21_delete_keeps…[True]` 구성(`:688-695`) 연장 |
| GSP01C-LT-04 fail-then-fail | 실패(code X) → 실패(code Y) | Y 문구 | A0 Y 문구 | 직접 operation 2회 |
| GSP01C-LT-05 result-survives-ticks | S1 결과(예: P6) → A2 재주장 alert에서 `_tick()`×3 + `refresh_sessions()` settle | 결과 문구 유지 | 매 tick alert | A2: `window.recorder._on_health("mic", {"event": "error", "code": "GSP01_X"})`. recording이 None이어도 추가된다(`desktop.py:186-233`) [추론] |
| GSP01C-LT-06 sync-refusal-replaces | 결과 → P3s 동기 거부(operation 없음) | 거부 문구로 교체(LT-A·B 같음) | A0 거부 문구 | §1.2 P3s |
| GSP01C-LT-07 power-chain | 진행 중 operation이 있는데 `_power_event("suspend")` → operation 실패 → 꼬리 `_drain_power`가 절전 operation 시작 → 완료 | 실패 직후 실패 문구. 절전 완료 뒤 `""`(LT-A: 실패 직후 이미 `""`. LT-B′: 유지) | W1 → 실패(A0) | `test_b21_power_notice…`(`:616-659`) 구성. **LT 결정에 따라 기대가 갈리는 판별 행** |
| GSP01C-LT-08 out-of-scope-untouched | 결과 → `start_recording` 장치 미선택 즉시 안내(`:542`) → `_power_event("resume")`(`:436`) | 불변 | 각 즉시 문구 | `test_desktop_ui.py:50-51` 방식 |

- 회귀로만 매핑하고 세지 않는 것: QT-S3-03/04/07/08(파괴된 창 × 완료)이다. QTIMER 공개 뒤 GS-P01c 변이를 돌릴 때 `tests/ui/test_desktop_ui.py`를 함께 실행해야 MLT-3이 검출된다.

---

## 4. K1×F2와 α 매핑 규칙 (GD-09 조건, eval F5)

### 4.1 삭제 중 SAFE code가 나는 실제 경로 [확인]

| 단계(`H:1015-1023`) | 예외 | SAFE 여부(`tasks.py:20-60`) | 결정적 구성 |
|---|---|---|---|
| `ai_bridge.before_delete`(`ai_bridge.py:1240-1249`): consent revoke, `service.cancel_session` | 저장·DB 예외(일반) | 대개 아님 | — |
| `recorder.close()` → `_close_sources`(`desktop.py:284-296`): source.stop 실패를 모은다 | `RecordingError("CAPTURE_ACK_PENDING")` | **있음**(`:38`) | `ControlledSource.stop_pending=True` → `stop`이 `RecordingError("STOP_TIMEOUT")`(`test_desktop_independent.py:73-77`) |
| `recorder.close()` → `stop()` → `recording.stop` → `_join_workers` | `RecordingError("WRITER_ACK_PENDING")`(`app/recording.py:780`) | 있음(`:39`) | writer join timeout 구성은 무겁다. 대표에서 뺀다 |
| `library.delete_session` → `_progress_deletion` | `StateConflict("DELETE_HISTORY_CONFLICT")`(`library.py:3829-3830`), `ValidationError("DELETION_HISTORY_UNAVAILABLE")`(`_require_history` `:3831`, `:1331-1343`), 둘 다 **intent 기록 전** | 없음(α 대상) | 자연 F3: `library.invalidate_deletion_history()` 뒤 삭제한다(`library.py:406-408`). 주입 F3/F4: wrapper가 원본 호출(intent 기록) 뒤 raise한다 |
| `_observe_pending()` | 잡아서 `("error", code)`를 반환(`H:1062-1070`) | — | 예외로 나가지 않는다 |

### 4.2 기존 시험 `test_desktop_independent.py:662-705` 구성과 단언 [확인]

- param은 `ack_pending ∈ {False, True}` 두 개이고, node ID는 `…[False]`, `…[True]`다.
- 구성(`:671-686`):
  - `ControlledSource`, `DesktopRecorder`, 실제 `MainWindow`를 쓴다. `timer.stop()`.
  - `recorder.start(choices("mic"))`와 `source.emit()`.
  - `refresh_sessions()` 뒤 0번 행을 선택하고, `QMessageBox.question`은 Yes로 둔다.
  - `source.stop_pending = ack_pending`으로 두고 `delete_selected()`, 이어서 `wait_ui(not busy)`.
- `[True]` 단언:
  - `:689`: `recorder.recording is old and source.running`
  - `:690`: 세션 상태 RECORDING
  - `:691`: `not window._closing and "ACK_PENDING" in window.warning.text()` ← **부분 문자열이고 alert 없음(A0)**
  - `:692-695`: `_tick()` 뒤 ACK를 해소하고 재삭제
- 공통(`:696-701`): `recording is None`, `not source.running`, `list_sessions()==[]`, tick·컨트롤 3회 뒤 `record_button` 활성.
- 결론: α가 F2를 일반 code로 바꾸면 `:691`이 깨진다(F5). α가 재조회하더라도 F2는 intent 전이라 저장 진실은 바뀌지 않는다.

### 4.3 Task 규칙 손 표 (`tasks.py:68-84`, QTIMER에서 불변) [확인]

규칙은 세 단계다.

1. `code = getattr(error, "code", None)`
2. `isinstance(error, (StateConflict, ValidationError, RecordingError))`이고 `len(error.args) == 1`이고 `args[0]`이 str이며 `SAFE_CODES` 안에 있으면 `code = args[0]`
3. `code`가 str가 아니거나 `SAFE_CODES` 밖이면 `"OPERATION_FAILED_MEDIA_PRESERVED"`

`ValidationError`와 `StateConflict`는 모두 `ValueError`의 **형제** 하위 클래스다(`domain/__init__.py:25`, `:29`). `RecordingError`는 `RuntimeError` 하위다(`app/recording.py:45`). 그래서 형 판정에 포함 관계가 없다.

| 예외(대표) | Task 표시 code | α(정확 일치) 뒤 삭제 경로 표시 |
|---|---|---|
| `RecordingError("CAPTURE_ACK_PENDING")` | CAPTURE_ACK_PENDING | **CAPTURE_ACK_PENDING(보존 필수)** |
| `RecordingError("WRITER_ACK_PENDING")` | WRITER_ACK_PENDING | 같음 |
| `StateConflict("MODEL_DOWNLOAD_ACK_PENDING")` | 같음 | 같음 |
| `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | OPERATION_FAILED_MEDIA_PRESERVED | **DELETION_HISTORY_UNAVAILABLE** |
| `StateConflict("DELETE_HISTORY_CONFLICT")` | OPERATION_FAILED_MEDIA_PRESERVED | **DELETE_HISTORY_CONFLICT** |
| `StateConflict("DELETION_HISTORY_UNAVAILABLE")`(교차형, OBS-4가 다룬 형) | OPERATION_FAILED_MEDIA_PRESERVED | OPERATION_FAILED_MEDIA_PRESERVED(정확 일치 아님) |
| `ValidationError("DELETE_HISTORY_CONFLICT")`(교차형) | 일반 | 일반 |
| `ValidationError("DELETION_HISTORY_UNAVAILABLE", "x")`(args 2) | 일반 | 일반 |
| `RecordingError("CAPTURE_ACK_PENDING", "x")`(args 2) | 일반 | 일반 |
| `RuntimeError("CAPTURE_ACK_PENDING")`(형 밖) | 일반 | 일반 |
| `.code == "CAPTURE_ACK_PENDING"` 속성을 가진 임의 예외 | CAPTURE_ACK_PENDING(1단계) | 같음 |
| `.code == "NOT_SAFE"` | 일반 | 일반 |
| `ValidationError("DELETION_METADATA_PENDING")`(`_DELETION_REASONS`에 있음, SAFE 아님) | 일반 | 일반 |
| `RuntimeError("Authorization: Bearer sk-secret-canary")` | 일반, canary 노출 0 | 같음 |
| `KeyError(...)` | 일반 | 일반 |

### 4.4 α의 두 변형 (root 결정 GD-09a) [제안]

| 변형 | worker 동작 | 그 밖 예외의 표시 경로 | 삭제 실패 뒤 재조회(C-O3) | 위험 |
|---|---|---|---|---|
| **α-M(권고)** | 모든 `Exception`을 잡는다. 정확 일치 두 경우만 닫힌 code로 바꾸고, 나머지는 §4.3 규칙과 **같은 `Task.SAFE_CODES` 객체**로 계산한다. `(failed, code, self._observe_pending())`를 반환하고, 삭제 전용 결과 처리(`_delete_result`의 실패 분기 또는 새 `_delete_failed`)로 보낸다 | 삭제 실패 표시 **별도 조항**(아래). 공통 `failure`(C-O1)는 삭제에 쓰이지 않는다 | 모든 F에서 수행한다. `_adopt_pending(start, snapshot)`와 `refresh_sessions()`를 함께 쓴다 | 규칙이 두 곳에 생겨 drift가 날 수 있다. K1×F1·F2와 MO-12가 이를 막는다 |
| α-R | 정확 일치 두 경우만 잡아 반환하고 나머지는 **재전파**한다 | 공통 `failure`(C-O1). Task가 규칙을 그대로 적용한다 | F3/F4만 수행한다. F1이 intent 기록 **뒤**에 나면 대기 목록이 오래된 채 남는다(`library.py:3333` "Storage exceptions propagate") [추론] | 잔여 위험. K1×F1 주입은 "intent 전"으로 한정해야 하고, 그러면 MO-5를 F1로는 검출하지 못한다 |

삭제 실패 표시 별도 조항(C-O1b 후보):

- 문구 형식은 C-O1과 같다. `작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요.` 이렇게 해야 `:691` 부분 단언과 QT-S3-05/06 형식을 유지한다.
- 결과 영역에는 항상 쓴다. warning에는 `_announce` 규칙(alert 우선)으로 쓴다.
- 이어서 재조회한다. 재조회 결과가 오류면 기존 경로로 `_pending_unconfirmed=True`가 되어 deletion_status에 `삭제 이력 확인 불가 · …`가 나오고 재시도가 비활성이 된다(`H:1124-1126`, `:1197-1203`, `:499-501`).
- 이 경로는 성공 신호를 타므로 LT-B의 "success 비움 → done 쓰기" 순서와 맞다.
- 주의(GD-21 순서 근거): 자연 F3(`invalidate_deletion_history`)은 재조회의 `refresh_sessions` → `_update_controls`·선택 갱신에서 `get_session`이 같은 예외를 낼 수 있다. 이것은 P01b의 guard를 전제로 한다 [추론].

### 4.5 K1 행 기대 후보 (O1의 K1 부분, α-M 기준)

| 행 | 주입 | 결과 영역 | warning | 저장 진실과 UI |
|---|---|---|---|---|
| K1×A0×F2 | `stop_pending=True`(intent 전) | `작업 실패: CAPTURE_ACK_PENDING · 보존된 원본과 복구 정보를 확인하세요.` | 같은 문구(정확) | 세션 RECORDING, `recording is old`, `source.running`, `library.pending_deletions()==[]`이고 UI 대기 목록이 비어 있음, `not _closing`. `_tick()` 뒤 불변 |
| K1×A1×F2 | 같음 + `device_alert` | 같음 | `== alert`(완료 직후와 tick 뒤) | 같음 |
| K1×A*×F3 | wrapper: Blocker 잠금 상태로 원본 `delete_session`(intent 기록, DELETE_PENDING) 뒤 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | `작업 실패: DELETION_HISTORY_UNAVAILABLE · …` | A0/A3 같은 문구, A1/A2 alert | settle 뒤 UI 대기 목록 == 시험이 직접 부른 `pending_deletions()`(SID 행). 세션 목록에서 SID가 사라짐(`list_sessions()`와 대조). 재시도 활성 |
| K1×A*×F4 | 같은 wrapper, `StateConflict("DELETE_HISTORY_CONFLICT")` | `… DELETE_HISTORY_CONFLICT …` | 같은 규칙 | 같음 |
| K1×A*×F1 | 같은 wrapper, `RuntimeError(canary)` | `… OPERATION_FAILED_MEDIA_PRESERVED …`, canary 0 | 같은 규칙 | α-M: 같음(재조회). α-R: 주입을 intent 전으로 바꾸고 목록 불변 |
| (선택) K1×A0×F5 교차형 | `StateConflict("DELETION_HISTORY_UNAVAILABLE")` | 일반 code | 일반 code | 정확 일치 경계 |
| (선택) K1×A0×F6 args 2개 | `ValidationError("DELETION_HISTORY_UNAVAILABLE", "x")` | 일반 code | 일반 code | 정확 일치 경계 |
| (선택) K1×A0×F3n 자연 | `library.invalidate_deletion_history()` 뒤 삭제(intent 전) | `… DELETION_HISTORY_UNAVAILABLE …` | 같음 | deletion_status `삭제 이력 확인 불가 · …`, 재시도 비활성. 주입 형이 실제 형과 같은지 고정한다. P01b 선행이 필요하다 |

- K4×F3/F4(공통 경로의 직접 `operation(raise …)`)는 **일반 code**를 기대한다. 매핑이 삭제 경로에만 있고 `tasks.py`는 바뀌지 않았음을 고정하는 행이다. SAFE_CODES에 두 code를 추가하는 변이(D4-a)를 검출한다.
- 삭제 행의 이력 영수증 위험(eval R5): 행마다 새 창을 쓰고, 삭제 전에 `window._request_history()`를 부른 뒤 `_history_tasks`가 빌 때까지 기다린다. 그다음 `deletion_history_status()=={"status": "READY", "code": ""}`를 단언한다(fb6c500 `SEnv.audit()` 방식, `tests/ui/test_device_policy_ui.py:264-275`).

---

## 5. 단위 c 행 수 산식과 ID

| 가족 | 산식 | 행 | r2 초안 대비 | ID 형식(초안 `GSP01C-` 유지) |
|---|---|---|---|---|
| O1 | K4×A4×F4 16 + K1×A4×{F1,F3,F4} 12 + K1×{A0,A1}×F2 2 + K3×{A0,A1,A2}×F2 3 + K2×{A0,A1}×F2 2 | **35** | 같음 | `GSP01C-O1-{K}-{A}-{F}` |
| LT | §3.4 LT-01~LT-08 | **8**(필수 01~06 + 판별 07 + 범위 밖 08) | +5(초안 3) | `GSP01C-LT-01-fail-then-next-op-running` 형식. 번호와 서술을 함께 써서 정렬과 의미를 모두 살린다 |
| G05 | A{0,1} × R{DONE, PENDING-ROW, PENDING-NOROW, NOTFOUND} | **8** | 같음 | `GSP01C-G05-{A}-{R}` |
| S1 | P{DEVICES, STARTED, REFUSAL, RECOVERED, FINALIZED, EXPORTED} 6 × A{0,1} + REFUSAL-SYNC × A{0,1} | **14** | +2 | `GSP01C-S1-{P}-{A}`. 초안의 `devices530` 같은 **HEAD 행 번호 ID는 권하지 않는다**. 단위 c는 QTIMER tree(+3)에서 다시 고정하므로 번호가 곧 어긋난다. 의미 이름을 쓴다 |
| 합계(필수) | | **65** | +7 | |
| 선택 | G05 재시도 A{0,1}×RT{DONE,FAIL} 4(GD-10a), O1 K1×A0×{F5,F6} 2, K1×A0×F3n 1, G05 PENDING-NOROW 자연 경쟁 1 | +8 | | `GSP01C-G05-{A}-RT-{DONE\|FAIL}`, `GSP01C-O1-K1-A0-{F5\|F6\|F3n}`, `GSP01C-G05-A0-PENDING-NOROW-RACE` |

각 행의 관측 시점은 둘이고 분모에는 넣지 않는다. ① 완료 직후(settle, 이벤트 루프 진행 후 첫 관측) ② `timer.stop()` 뒤 직접 `_tick()`을 부른 다음이다.

제외 사유:

| 제외 | 근거 |
|---|---|
| S1×{A2, A3}, G05×{A2, A3} | 계약에서 결과 쓰기를 **단일 helper**(H1 `_announce`)로 강제한다. 그러면 A2(재주장)와 A3(stale) 분기는 O1 K4×{A2,A3}와 K1×{A2,A3}가 같은 함수로 덮는다(MO-4는 A3 행으로 검출). 구현이 경로별 인라인 코드면 이 제외는 무효다. 그때는 S1×A3 6행을 더한다 |
| P5의 나머지 2변형 | 변형 선택은 바뀌지 않은 done 논리다. 표시 규칙은 변형과 독립이다. ①은 G08-FIX1-20, ③은 G04-U5가 부분 단언한다. ②는 기존 단언이 0이므로 A0 1행을 선택으로 권할 수 있다 |
| P3 거부 code 6종 중 대표 외 | 표시 규칙은 code와 독립이다. 비동기는 SESSION_LIVE, 동기는 INSPECTION_UNAVAILABLE을 대표로 둔다 |
| `:434`·`:436`·`:542`·`:1466` | GD-11 범위 밖. LT-08 한 행으로 "결과 영역 불변"만 고정한다 |
| K2×A2 | r1 사유를 유지한다(shutdown이 녹음 객체를 정지해 구성이 무겁다. 종료 뒤 tick이 return한다 `H:1413-1414`) |
| 파괴된 창 × 결과 영역 | QT-S3-03/04/07/08 회귀로 대응한다(§3.3) |
| `WRITER_ACK_PENDING` 삭제 경로 | F2 동치류의 대표는 CAPTURE_ACK_PENDING이다. Task 규칙상 두 code의 처리는 같다 |

---

## 6. 변이 (새 구조에서의 의미와 검출 행)

### 6.1 기존 필수 9개 재평가 [추론]

| ID | 새 구조에서의 변이 정의 | 의미 | 죽일 행 |
|---|---|---|---|
| R05b | 대기·행 없음 분기(`Q:1049`)의 결과 호출을 `self.warning.setText(text)`로 바꾼다(단독) | 유지. H1에서는 결과 영역 쓰기도 함께 빠진다 | G05-A1-PENDING-NOROW(warning≠alert, 결과 영역 빔), G05-A0-PENDING-NOROW(결과 영역 빔) |
| R05d | NOT_FOUND 분기(`Q:1055`)를 같은 방식으로 바꾼다(단독) | 유지 | G05-A1-NOTFOUND, G05-A0-NOTFOUND |
| MO-1 | `failure`의 결과 호출을 HEAD식 직접 `warning.setText`로 되돌린다 | 유지 | O1 A1·A2 행(warning), H1이면 O1 전 행(결과 영역) |
| MO-2 | 결과 영역 쓰기를 제거한다(H1: `_announce`에서, H2: `_report`에서) | 유지. 가장 넓다 | O1·G05·S1 전 행 |
| MO-3 | `_announce` guard를 반전한다 | 유지 | 모든 A0 행(warning 빔)과 A1 행(alert 덮임) |
| MO-4 | guard를 `_alert_text is not None`만으로 줄인다 | 유지. `_alert_text`가 지워지지 않으므로 이 변이는 alert를 영구화한다 | O1 K4×A3×F 4행, K1×A3×{F1,F3,F4} 3행. A3 구성 권고: alert 뒤 `start_recording` 장치 미선택 즉시 안내(`Q:545`)로 자연스럽게 덮는다 |
| MO-5 | 삭제 실패 분기에서 `_adopt_pending`과 `refresh_sessions` **둘 다** 제거한다 | **조건부 유지.** 하나만 지우면 다른 하나가 목록을 맞춘다. K1×F3/F4 행이 대기 목록**과** 세션 목록을 모두 저장 진실과 대조해야 한다. 주입은 intent 기록 뒤여야 한다(§4.5) | K1×{A0..A3}×{F3,F4}(α-M이면 F1 포함) |
| MO-7 | 정확 일치 매핑을 제거한다 | 유지 | K1×F3/F4 code 단언 |
| MO-8 | 매핑을 넓혀 임의 예외의 `args[0]` 문자열을 통과시킨다 | 유지(α-M에서는 그 밖 규칙 쪽 변이) | K1×F1 canary 행, `test_desktop_independent.py::test_arbitrary_uppercase_exception_text_is_not_a_trusted_ui_code`(`:456-469`, Task 단위라 α-M 사본 규칙은 검출하지 못함) |

- MO-6(`fresh_history=True` 또는 종료 실패 뒤 재조회)은 선택으로 남긴다. 종료 실패 뒤 재조회 변이는 `refresh_sessions`가 `_closing_requested`에서 즉시 return하므로(`H:602-603`) **동등 변이일 가능성이 크다** [추론].
- MO-9는 R-B(`deletion_status` note) 전용이라 GD-08에서 새 label을 채택했으므로 해당 없음.

### 6.2 새 변이 후보

| ID | 결정 | 변이 | 필수 권고 | 죽일 행 |
|---|---|---|---|---|
| MG10 | GD-10 | `_announce`가 alert 표시 중이면 결과 영역 쓰기 **전에** return한다(결과 쓰기를 guard 뒤로 옮김) | 필수 | G05-A1-* 4행(결과 영역 빔). 같은 helper를 쓰면 S1-*-A1, O1 A1/A2도 |
| MG11 | GD-11 | P6 export lambda(`Q:1000`)를 `self.warning.setText(...)`로 되돌린다 | 필수 | S1-EXPORTED-A1(warning≠alert), S1-EXPORTED-A0(결과 영역 빔) |
| MG11-{P} | GD-11 | 나머지 5경로를 하나씩 되돌린다 | 선택(경로별 1개) | 각 S1-{P}-A0/A1 |
| MG11a | GD-11a(b안 채택 시) | `:561`을 `_announce`로 바꾼다 | (b)면 필수 | S1-STARTED-A1(기대 `warning == W6`) |
| MO-12 | GD-09 조건 | α의 정확 일치 밖 예외를 모두 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾼다(SAFE 규칙 상실) | 필수 | K1×{A0,A1}×F2, 회귀 `test_b21_delete_keeps…[True]`(`:691`) |
| MO-13 | GD-09 조건 | 형을 보지 않고 매핑한다(`args[0] in {두 code}`) | 선택(경계 행 채택 시 필수) | K1×A0×F5 |
| MO-14 | GD-09 | `Task.SAFE_CODES`에 두 code를 추가한다(D4-a) | 선택 | K4×F3, K4×F4(일반 code 기대) |
| MLT-1 | GD-08 | success의 결과 영역 비움을 제거한다 | 필수 | LT-02(이전 실패 잔류) |
| MLT-2 | GD-08 | 비움을 `done(result)` **뒤**로 옮긴다 | 선택 | S1 전 행, G05 전 행(결과 영역 빔) |
| MLT-3 | GD-08 × QTIMER | 비움의 `a11y.alive(self)` guard를 제거한다 | 선택(QTIMER 공개 뒤 권장) | QT-S3-03/04(excepthook) |
| MLT-4 | GD-08 | `_tick` 또는 `_show_pending_deletions(announce=False)`가 결과 영역을 비운다 | 선택 | LT-05, G05 각 행의 tick 뒤 관측 |

- 단위 c 필수 = 기존 9 + MG10 + MG11 + MO-12 + MLT-1 = **13**. 전체 필수(GD-22의 29)는 **33**이 된다. eval 추정 "29+GD-10·GD-11 각 1 = 31"에 F5용 MO-12와 GD-08용 MLT-1을 더한 수다. GD-11a에서 (b)를 고르면 MG11a를 더해 34다.

---

## 7. 직접 확인한 것, 추론, 한계

- **직접 확인한 원문:**
  - 판정·초안:
    - `build/gs-p01-contract/decisions-r1.json`
    - `build/gs-p01-contract/root-eval/eval.md`
    - `build/gs-p01-contract/contract-draft.md` §1·§2·§3.2·§3.3·§4~§7
    - `build/gs-p01-contract/cases-draft.md` §1·§2·§3.4·§3.5·§4~§7
    - `build/gs-p01-contract/research/warning.md` 전체
    - `build/gs-p01-contract/r2/work/case_ids_r2.py`
  - 제품 코드:
    - `src/recoryn/ui/main.py` 40-310, 410-610, 780-1509(HEAD)
    - `git diff fb6c500 4d7b297 -- src/recoryn/ui/main.py`와 4d7b297 사본 `grep -n` 대조
    - `src/recoryn/ui/tasks.py` 전체, `src/recoryn/ui/a11y.py:41-43`
    - `app/desktop.py` 100-140, 177-236, 284-300, 336-375
    - `app/recording.py` 45, 770-785, 921-927
    - `domain/__init__.py:25-29`
    - `storage/library.py` 147, 398-408, 1331-1343, 3120-3175, 3326-3420, 3808-3847(grep)
    - `ui/ai_bridge.py:1240-1249`
  - 시험·QTIMER:
    - `tests/ui/test_pending_deletion_ui.py` 1-340, 530-917
    - `tests/integration/test_desktop_independent.py` 26-80, 300-335, 365-395, 440-540, 600-706, 820-870
    - `tests/ui/test_desktop_ui.py` 30-131
    - `tests/ui/test_recovery_ui.py` 440-480, 530-625, 700-760
    - `tests/ui/test_track_health_ui.py` 40-90
    - `tests/ui/test_live_ui.py` 320-340
    - 재감사 probe `:370-435`
    - QTIMER: `4d7b297`의 `docs/testing/priv-qtimer-s3-cases.md` §1~§5, `tests/ui/test_desktop_ui.py` diff
    - fb6c500의 `SEnv.audit` diff
- **추론(미실행):**
  - §1.3 stale alert의 지속
  - §3.2 LT-A 연쇄 소거
  - §3.3 guard 없는 비움의 excepthook
  - §4.4 α-R의 F1 잔여 위험
  - A2 `_on_health` 직접 주입의 tick 재주장
  - 자연 F3의 P01b 의존
  - MO-6 동등성
  - 각 변이의 검출 예측. 실행으로 확인한 검출은 0이다
- **한계:**
  - 시험, 변이, probe를 하나도 실행하지 않았다.
  - QTIMER는 공개 후보 커밋 기준이며 main에 통합되지 않았다.
  - U2 공개 뒤 `storage/library.py`의 예외 형·raise 위치(§4.1)를 다시 확인해야 한다(eval R4).
  - PySide6에서 queued slot 예외 뒤 같은 신호의 다른 slot이 계속 불리는지는 확인하지 않았다.
  - 관찰(범위 밖): warning label의 접근성 이름이 `경고 및 처리 결과`(`H:291`)다. 결과가 새 영역으로 옮겨지면 이름의 "처리 결과"가 중복되거나 오해를 낳을 수 있다. G-P12 접근성과 조율할 사항이며 이 단위에서는 결정하지 않는다.
