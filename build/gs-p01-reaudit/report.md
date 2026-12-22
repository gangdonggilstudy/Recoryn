판정 요약(HEAD cf1e561): CLOSED 0 / PARTIAL 3 / OPEN 3. G02B-01, G-P05b R2-O2, G01BR-16은 PARTIAL이고 G01BR-16은 (b) 충족·(c) OPEN이다. G05R-07, G-P05b R2-O1, G01BR-12 잔여는 OPEN이다. GS-P01은 아직 필요하다. R2-O1이 PRIV-QTIMER-S3와 같은 `operation()`을 고치므로 직렬로 진행해야 한다.

# GS-P01-REAUDIT — GUI 상태·경고·안전 선택 묶음 재감사(읽기 전용)

## 기준·독립성·방법

- 배정: r2(B). 영수증 `build/d06-onboarding/assign-r2-p8-sent.jsonl`, 2026-12-22T14:13:55Z.
- 기준: HEAD `cf1e561`(= 로컬 origin/main). 계획 `docs/implementation/s3-bundle-plan.md`는 b925520(2026-11-24, G-P11a) 기준으로 쓰였다(계획 7행). 그 뒤 `ui/main.py`나 `ui/privacy.py`를 바꾼 commit은 31bc88b(G-P08), b6da7e0(G-P12), 47530a2(G-P16), b30b3a7(GS-P04a), 494342a(GS-P11a 삭제 이력), 5dda553(GS-P05)이다(`git log b925520..cf1e561`, 직접 확인).
- 작성: rcy-claude-p8(w5:p8, Claude).
- **같은 pane, 다른 세션.** 계획 `s3-bundle-plan.md`는 이전 w5:p8 Codex 세션이 썼다(`assignments.md:543`). 이 재감사 세션은 그 대화가 아니다.
- 같은 모델(Claude) 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- **하위 에이전트 1개가 재감사 초안을 만들었다.** 산출물은 `agent-draft.md`(24247 B), 반례 probe, 변이 plugin, 실행 로그다. D07 규칙상 이 세션의 일부다. 이 세션은 아래 판정의 근거가 되는 소스 행, blame, 시험 grep, 실행 로그, probe 관측값을 직접 다시 확인했다. 직접 확인하지 못한 것은 §5에 적었다.
- **실행(하위 에이전트, 순차 1개씩).** `git archive cf1e561` 사본(`work/tree`)에서 `PYTHONPATH=사본 src`, `QT_QPA_PLATFORM=offscreen`, TEMP와 basetemp를 C: scratchpad에 두고 모듈 또는 노드 단위로 4회 실행했다(`evidence/run.sh`). probe `test_00`이 `recoryn.__file__` = `…/build/gs-p01-reaudit/work/tree/src/recoryn/__init__.py`임을 기록했다(직접 확인). 전체 suite와 coverage는 돌리지 않았다.

| 실행 | 대상 | 결과(로그 직접 확인) |
|---|---|---|
| R1 | `evidence/test_gsp01_reaudit_probe.py` 전체(HEAD) | **9 PASS / 10 FAIL**, 8.34 s(`run-probe-head.log`). 각 FAIL은 원 oracle 단언 실패, 즉 결함 재현이다 |
| R2 | G05R-07 probe 2행 + 변이 R05b+R05d | **2 FAIL**(변이 검출, `run-mut-g05r07-probe.log`) |
| R3 | 기존 `tests/ui/test_pending_deletion_ui.py` + 같은 변이 | **72 PASS**(변이 생존, `run-mut-g05r07-module.log`) |
| R4 | `tests/ui/test_recovery_ui.py::test_u1_startup_detects_unfinished_sessions_without_changing_them` | **1 PASS**(`run-g01br16b-node.log`) |

변이 plugin `evidence/gsp01_mut_g05r07.py`는 파일을 바꾸지 않는다. 메모리에서 `MainWindow._delete_result`의 두 `_announce` 분기만 `warning.setText`로 바꾸고, 각 치환이 정확히 1회인지 assert한다(직접 확인).

## 1. 항목별 판정

| 항목(계획 행) | 판정 | 핵심 근거 |
|---|---|---|
| **G02B-01** 세션 전환 뒤 '동의 활성' 잔류(계획 30행) | **PARTIAL** | **부수 해소:** 5dda553이 view 응답 때 상태를 다시 쓴다. `privacy.py:1543-1544` `status.setText(self._status_errors.get(kind) or status)`, blame 5dda5534. 그래서 **응답 뒤**에는 A→B, 선택 없음, LIBRARY 모두 "동의 없음"이다(probe 3종 × stt/summary PASS). **남음:** ① `select_session`(`privacy.py:1026-1039`)과 `_retry_scope_views`(`:1052-1054`)가 `_show_scope`(`:1510`, `-> str`)의 반환값을 여전히 버린다. 응답 전 관측값: scope_info "이 세션만: B / 기능 stt / 동의 정보 확인 중", status "동의 활성 — 실행 준비 시 세션·권한을 다시 확인합니다"(R1 FAIL). ② `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾸고 status는 "동의 활성"으로 둔다(R1 FAIL). ③ **새 관찰:** `_status_errors`는 `:1176`과 `:1682`에서만 pop된다. 선택이 없을 때 생긴 "CONSENT_REQUIRED"가, 활성 grant가 있는 A를 선택하고 응답이 온 뒤에도 남는다(R1 FAIL). 권한은 fresh binding으로 검사하므로 표시 결함이다(계획 30행) |
| **G05R-07** NOT_FOUND·대기(행 없음) alert 우선 oracle 공백(31행) | **OPEN**(시험 공백) | 제품 분기는 정상이다. `main.py:1044-1048`(대기·행 없음)과 `:1049-1052`(NOT_FOUND)가 모두 `_announce`를 쓴다. `test_pending_deletion_ui.py`와 `tasks.py`는 b925520 뒤 변경 commit이 0이다. 두 분기 변이(R05b+R05d)에서 **기존 모듈은 72/72 생존**했고(R3), probe 2행은 검출했으며(R2), HEAD에서는 PASS다(R1). 즉 probe 2행이 빠진 oracle이다 |
| **G-P05b R2-O1** 공통 operation 실패가 일회성 장치 alert를 덮음(32행) | **OPEN** | `main.py:454-484`의 `operation.failure`가 `:478`에서 `self.warning.setText("작업 실패: " + code + …)`를 직접 호출한다. `tasks.py:20` `SAFE_CODES`에 `DELETION_HISTORY_UNAVAILABLE`이 없다(grep 0). 재현(R1 FAIL): alert "장치 상태: GSP01_DEVICE_LOST"가 "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED · …"로 덮였다. 삭제 실패 뒤 `refresh_sessions`와 `_refresh_pending` 호출은 0/0이다 |
| **G-P05b R2-O2** 선택 slot의 get_session/chunks 예외 미처리(33행) | **PARTIAL** | **부수 해소:** 494342a가 `main.py:771-782`(blame 12행 모두 494342a0)에 `except (KeyError, ValueError, OSError)`를 넣었다. `ValidationError(ValueError)`(`domain/__init__.py:25`)도 잡힌다. 녹음 객체가 없는 창의 선택은 안전 문구를 띄우고 AI 패널을 끄며 excepthook은 0이다. **남음(R1 FAIL):** ① 녹음이 한 번 끝난 창(recorder.session_id 유지)에서 선택하면 try 밖 `:755` `_update_controls`에서 `:489` `get_session`이 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`를 slot 밖으로 던진다. 상세 창에는 이전 세션 "세션: s / 녹음 상태: FINALIZED …"가 남는다. ② `_tick`의 `:1418` `ai_bridge.tick` → `ui/content.py:312` load 경로가 같은 예외를 던진다. 녹음 객체가 없는 창에서도 같다. 녹음 객체가 있으면 `:1436` `chunks`도 위험하다(초안 근거). 계획이 정한 "세대 검증 있는 비동기 읽기/안전 실패 표시"가 아니라 동기 try/except다. `:794` `capture_health`는 try 밖이다 |
| **G01BR-12 잔여** 수락 시간 label 값·저장 확정 구별 단언(24행) | **OPEN**(시험 공백) | 표시: `main.py:270`(초기 "수락된 오디오: 없음"), `:1447` "수락된 오디오 (저장 확정과 별개): …", 저장 실패 indicator `:1430`. tests 전체에서 "수락된 오디오"와 "녹음 지속을 확인할 수 없습니다" 문자열 단언은 0건이다. `test_track_health_ui.py:231`은 track_health의 "수락 96 frame"만 본다 |
| **G01BR-16** (b) 녹음 동의 안내·(c) pause 미복원 안내 시험(28행) | **PARTIAL** | **(b) 충족:** `test_recovery_ui.py:34` `DEFAULT_WARNING = "녹음 전 참여자 동의와 적용 규정을 확인하세요. 외부 전송은 기본 차단됩니다."`, `:432` `assert window.warning.text() == DEFAULT_WARNING`(실제 창, R4 PASS). 제품 문구는 `main.py:288`에 있다. 이 시험은 8e09b62(G-P04, b925520의 조상)에서 왔으므로, **계획 작성 때 이미 있었는데 계획이 놓친 것으로 보인다.** (b)를 닫을지는 root가 확인한다. **(c) OPEN:** `app/status.py:37-38` "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"의 단언이 tests에 0건이다(grep). `test_recovery_ui.py:468`의 "중단·누락 구간은 복원되지 않습니다."는 복구 문구라 다른 표시다 |

심각도는 모두 원 판정 S3를 유지한다. G02B-01 ③은 새 관찰이며 S3 후보다. 원 검토가 정한 "상태 = 현재 선택의 grant 사실"에 비춰 결함으로 볼지는 root가 판단한다.

## 2. 남은 범위 제안(최소)

| 항목 | 수정 파일 | 경우의 수 문서 | 메모 |
|---|---|---|---|
| G02B-01 ①② | `src/recoryn/ui/privacy.py`, `tests/ui/test_consent_scope_ui.py` | 필요. 사건 alphabet {select A/B/None, selection_pending, scope 변경, view 응답, action 오류} × 응답 전/후 | `select_session`, `selection_pending`, `_retry_scope_views`가 status를 "확인 중"이나 "전송 불가" 계열로 함께 렌더한다. 제품 변경은 작다(초안 추정 10행 안팎) |
| G02B-01 ③ | 같음 | 같은 문서 | 선택이 바뀌면 `_status_errors`를 지울지 root가 먼저 정한다 |
| G05R-07 | `tests/ui/test_pending_deletion_ui.py`만 | 필요(2행 + 변이 R05b/R05d의 대조) | probe 2함수(`evidence/test_gsp01_reaudit_probe.py:384-432`)가 그대로 초안이 된다. 제품은 고치지 않는다 |
| R2-O1 | `src/recoryn/ui/main.py`(`operation.failure` `:472-480`), 필요 시 `src/recoryn/ui/tasks.py` SAFE_CODES, tests/ui 실패 행 | 필요 | 결정 ②: alert 우선 + 작업 결과 별도 표시 + 삭제 실패 뒤 재조회. `tasks.py`는 계획 R2-O1 행("필요 시 Task 안전 코드 목록")에는 있지만 P01 파일 목록(58행)에는 없다. 범위를 root가 확정한다. `warning.setText`를 직접 쓰는 다른 경로(초안: `main.py:434·436·530·542·561·807·899·971·997`)를 "공통 실패 처리"에 넣을지도 결정이 필요하다 |
| R2-O2 | `src/recoryn/ui/main.py`(`_session_selected` `:755`·`:794`, `_update_controls` `:489`, `_tick` `:1418`·`:1436`), 필요 시 app read model | 필요 | 계획대로 세대 검증 있는 안전 read model로 간다. `ui/content.py:312` load 경로는 G-P12c(content.py StateConflict)와 경계가 겹치니 어느 단위가 맡을지 정한다. 조회가 안 될 때 녹음 중 정지·일시정지 컨트롤 상태 계약을 먼저 정한다(정지를 막으면 안 된다) |
| G01BR-12 잔여 | tests/ui(실제 MainWindow 수락 시간 값과 "(저장 확정과 별개)", 저장 실패 indicator) | 필요(손계산 frame/rate 값) | `main.py:1436` chunks 읽기가 R2-O2와 겹치므로 같은 단위에서 고정한다 |
| G01BR-16(c) | tests/ui(PAUSED 표시 문구) | 같은 문서에 1행 | 절전 복귀 warning(`main.py:436-439`) 단언 공백은 초안의 정적 관찰이다 |

- **문서:** 새 경우의 수 문서 하나(`docs/testing/gs-p01-*-cases.md`)로 모으기를 권한다. G05R-07은 g05 문서에 절을 덧붙여도 된다.
- **선행과 직렬:** `ui/main.py`는 **PRIV-QTIMER-S3 → GS-P01 → G-P16b → P10** 순서를 권한다. PRIV-QTIMER-S3는 Task success(`operation` `:464-470`) 뒤 close callback을 다루고, R2-O1은 같은 함수의 `failure`(`:472-480`)를 다룬다. R2-O2의 `ui/content.py` 부분은 G-P12c와 순서를 정해야 한다. G02B-01은 `privacy.py`만 고치므로 main.py 직렬과 독립적으로 먼저 할 수 있다.
- **역할:** next-wave-survey §3-7은 p8 재감사 → p9 계약 → 비작성자 검토 → pA 구현 → pB 검토 순서를 제안한다. 이 재감사의 probe와 변이는 계약 작성자가 참고할 수 있는 비정본 초안이다. 정본 시험은 계약이 독립 oracle로 다시 정한다.

## 3. root 결정이 필요한 사항

1. 응답 전이나 선택 갱신 중의 "동의 활성" 표시를 결함으로 고칠지, 허용되는 과도 상태로 문서화할지(G02B-01 ①②).
2. 선택이 바뀔 때 `_status_errors`를 지울지(G02B-01 ③).
3. R2-O1 범위: `tasks.py` 포함 여부, 직접 `warning.setText`를 쓰는 다른 경로 포함 여부.
4. R2-O2의 `content.py` load 경로를 GS-P01과 G-P12c 중 어디서 맡을지. 조회가 안 될 때의 컨트롤 계약.
5. G01BR-16(b)를 기존 `test_recovery_ui.py:432`로 닫을지.

## 4. 범위 밖 관찰(미재현, 정적)

- closeEvent → `recorder.close()`(초안: `app/desktop.py:363-371`)가 StateConflict만 처리한다. 이력이 손상되면 ValidationError로 창 닫기 callback이 불리지 않을 수 있다. PRIV-QTIMER-S3 재현 때 함께 볼 만하다. 이 세션은 행을 확인하지 않았다.

## 5. 직접 확인한 것과 초안에만 근거한 것

**직접 확인(이 세션):**
- 계획 24·28·30~33·58행 원문, 기준 b925520(계획 7행), 그 뒤 ui commit 6개
- `privacy.py:1026-1054`, `:1510`, `:1543-1544`(blame 5dda5534), `_status_errors` pop 위치 `:1176`·`:1682`
- `main.py:268-272`, `:288`, `:454-490`, `:750-795`, 771~782 blame 494342a(12행), `:1040-1053`, `:1414-1447`
- `ValidationError(ValueError)`
- `tasks.py` SAFE_CODES에 해당 코드 0건, b925520 뒤 `tasks.py`와 `test_pending_deletion_ui.py` 변경 0
- `status.py:35-39`와 그 문구 시험 0건, "수락된 오디오"·저장 오류 indicator 시험 0건
- `test_recovery_ui.py:32-35`·`:430-434`·`:466-470`, `test_track_health_ui.py:229-233`
- 8e09b62가 b925520의 조상
- R1~R4 로그 결과, 변이 plugin 원문, probe 원문(oracle 단언 내용), `probe-probe-head.json` 관측값
- `git status --short`(미추적 4건만, 변화 없음)

**초안에만 근거(이 세션 미확인):**
- 원 검토 문서(`g02b-consent-panel-review.md:102-109`, `g05-pending-deletion-review.md:400-410`)의 원문
- `privacy.py:237` `max_workers=1`, `test_consent_scope_ui.py`의 status 단언 위치(`:493`·`:942`·`:944`), `test_desktop_ui.py:68`
- `desktop.py:106-107`·`:363-371`, `ui/content.py:312`(호출 사슬은 probe 관측 traceback으로 간접 확인)
- `main.py:436-439`와 다른 직접 쓰기 경로 목록

**한계:**
- 응답 전 창의 실제 길이는 측정하지 않았다.
- R2-O2 ①의 녹음은 `RecordingService.start/stop`을 직접 불러 만들었고, 실제 GUI 조작 순서로 재현하지 않았다. 손상은 `deletion-journal/.tmp-gsp01`에 `{`를 써서 합성했다.
- `_tick`은 직접 호출했다. 250 ms 타이머에서 매 tick 반복될 것이라는 것은 추론이다.
- 변이는 R05b+R05d 동시 1쌍만 돌렸다.

## 6. 산출물과 자기 점검

모두 `build/gs-p01-reaudit/` 아래에 있다.
- 이 보고서(이 세션 작성)
- `agent-draft.md`(하위 에이전트 초안)
- `evidence/`: probe, 변이 plugin, `run.sh`, 실행 로그 4개, probe JSON 2개, `static-greps.txt`, commit 목록과 diff 2개
- `work/tree`(cf1e561 archive 사본)는 root 운영 공지(끝난 사본 tree 삭제)에 따라 나중에 **삭제했다.** 다시 만드는 방법은 `git archive cf1e561`이다. 실행 log·probe·변이 plugin은 `evidence/`에 남아 있다

공유 src/tests/docs, 배정표, Git, Claude 메모리는 수정하지 않았다. 동시 시험 프로세스는 1개였고 전체 suite는 0회다. 이 재감사는 최종 승인이 아니며 판정 채택은 root가 한다.
