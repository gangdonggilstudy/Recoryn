# DEF-DESKTOP-PAUSE-ACK 사용자 일시정지의 writer ACK 재시도 검토

이 문서는 비작성자 검토 여섯 개를 바이트 그대로 싣는다(여섯 원문 모두 LF). 넷은 검토자가 자기 검토 폴더에 직접 쓴 파일이다. 설계 제안의 비작성자 검토자 rcy-claude-p9가 쓴 제안 r1 검토(`build/def-desktop-pause-ack/review-p9-r1/report.md`)와 r2·r3·r4 재확인(`build/def-desktop-pause-ack/review-p9-r2/report.md`, `build/def-desktop-pause-ack/review-p9-r3/report.md`, `build/def-desktop-pause-ack/review-p9-r4/report.md`)이다. 나머지 둘은 root가 띄운 하위 검토자의 반환 본문을 root가 저장한 사본이다. 구현 코드 검토 r1(`build/def-desktop-pause-ack/review-root-impl-r1/report.md`)과 같은 검토자의 r2 재확인(`build/def-desktop-pause-ack/review-root-impl-r2/report.md`)이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 두 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 서술은 요지만 옮긴 곳이 있다(범위는 각 메모가 적는다). 이 단위의 설계 작성자는 rcy-claude-p8, 구현 작성자는 rcy-claude-pa다. p9와 하위 검토자는 이 단위의 작성자가 아니다. 실린 bytes는 판정 r1·r3·r4·r5·r6·r7이 입력으로 적은 sha(`c2bfa2d17222ddb7`, `3417f774bde8be3b`, `42bcc0fd3b5c3679`, `44db688600649696`, `a3b5fdc27a19fdf1`, `e75d2ae52a37198e`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`impl/…`, `runs/…`, `tools/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 같은 모델의 비작성자 검토를 쓴다(D06). 어느 검토도 최종 승인이 아니다.

결함(제안 r1 §1): `DesktopRecorder.pause()`는 source를 닫은 뒤 `RecordingService.pause()`를 기본 5초 worker join으로 한 번만 불렀다. writer·sealer가 5초 안에 끝나지 않으면 `WRITER_ACK_PENDING`이 UI까지 올라와 결과 칸에 '작업 실패: WRITER_ACK_PENDING · 보존된 원본과 복구 정보를 확인하세요.', 상태 줄에 '종료 확인 대기 · 일부 원본 보존'이 보였고, 세션은 RECORDING, 제어 모드는 `STOPPING`, `ack_pending`은 참으로 남았다. 이 실패로 새로 잃는 녹음은 없다. source는 시도 전에 닫혔고, writer는 큐를 끝까지 쓰며, cutoff와 PAUSE gap은 첫 시도의 것이다. 같은 상황의 정지는 DEF-G15-R3 이래 등록 진전을 보며 65초·120초까지 스스로 다시 시도한다. 그래서 느린 디스크에서 일시정지만 손실처럼 읽히는 실패로 보였다.

고침(안 A1, 판정 r1, 제안 r4 §2): 정지의 재시도 고리(DEF-DESKTOP-RETRY-SPIN 판, 시도 사이 0.5초 포함)를 공용 helper `DesktopRecorder._retry_writer_ack(call, *, window, cap, on_start=None)`로 옮겼다. helper는 시작 때 남은 취소를 지우고, args가 정확히 `("WRITER_ACK_PENDING",)`인 `RecordingError`만 다시 시도하며, 다른 오류는 몇 번째 시도든 곧바로 다시 던진다. 등록 진전(`storage_backlog.registered` 증가)이 창 안에 있으면 계속하고, 취소·창·상한 가운데 하나에 닿으면 마지막 오류를 다시 던진다. 시도가 `STOP_RETRY_MIN_INTERVAL`(0.5초)보다 짧으면 남은 시간만 취소 Event에서 기다린다. `pause(reason="PAUSE")`만 이 helper로 `recording.pause(reason="PAUSE")` 한 호출을 감싼다. 창·상한은 새 상수 `PAUSE_RETRY_WINDOW = 65.0`, `PAUSE_RETRY_CAP = 120.0`(정지와 같은 값, 따로 patch)이고, `pause()` 호출 때 모듈 전역에서 읽는다. `_close_sources()`는 재시도 밖에서 한 번, `_persist_backend_health()`는 성공 뒤 한 번이다. 절전 pause(`reason="SUSPEND"`)와 시작·재개 실패의 `_open_sources()` 정리 pause는 단발로 남는다(판정 r1: 장치 실패를 빨리 알리고, 절전 뒤 monotonic 시계에 기대지 않는다). `stop()`은 같은 helper를 `on_start=recording.note_stop_retry`로 써서 순서를 지키고, `note_stop_retry(None)`은 stop 쪽에 남는다. `_stop_cancel`과 `cancel_stop_retry()`는 이름을 두고 docstring만 사용자 일시정지까지 넓혔다. `recording.py`·`status.py`·`power.py`·`ui/main.py`는 바꾸지 않았고 새 사용자 문구도 없다. 제품 변경은 부모 대비 `src/recoryn/app/desktop.py` +66/−28줄이다. AST로는(docstring 제외) `typing` import에 `TypeVar`, 모듈 상수 `PAUSE_RETRY_WINDOW`·`PAUSE_RETRY_CAP`·`_T`, `DesktopRecorder`의 `_retry_writer_ack`(새)·`pause`·`stop`만 바뀌었고, 더한 줄에 SQL·네트워크·파일 쓰기·로그·print·`time.sleep`·잠금·비ASCII 글자는 없다(이 생성기가 확인).

제어 lane과 화면(제안 r4 §3, 판정 r2~r4): 재시도 동안 UI 작업은 `busy`라 시작·일시정지·정지 버튼이 꺼지고, indicator는 '일시정지 요청 · 정지 중 · 종료 확인 대기'다(L1). 재시도 중 절전 알림은 `_pending_suspend`로 미뤄졌다가 재시도가 끝난 뒤 돈다. 재시도가 PAUSED로 끝나면 미뤄진 `power.suspend()`는 `False`이고 `resume_required`는 False로 남는다(L2, 판정 r2 확정). 포기(RECORDING)로 끝나면 `resume_required=True`와 단발 SUSPEND pause가 온다(L3). 재시도 중 복귀 알림은 미뤄진 절전을 지우지 않아 그 절전은 깨어난 뒤 돈다(L6-P·L6-G, 지금 `ui/main.py` 동작을 행으로 고정). 재시도 중 창 닫기는 거절되고 기억되지 않는다(L7). 그래서 창이 닫히지 않는 시간이 지금의 약 5초에서 최대 약 130초(재시도 120초, 마지막 join 5초, 미뤄진 단발 SUSPEND pause 5초)로 는다. 끝 화면 값(indicator·결과 칸·warning·상태)은 제안 r4 §3.3 표의 손 literal이다. 뒤 작업이 성공해도 앞 warning(실패·절전 알림·닫기 거절 문구)이 남는 섞인 표시는 지금 warning 동작이라 이 단위에서 받아들였다(판정 r4).

판정: r1(`10f34f89`)은 p9의 제안 r1 검토(CHANGES_REQUESTED S3 2) 뒤 사용자 pause만 A1, 시작 실패 정리 pause와 SUSPEND는 단발, 남은 시간 안내(A2)는 후속으로 정하고, 영향 행 WINDOW-02와 제어 lane 축을 제안 r2에 넣게 했다. r2(`7a268755`)는 L2 정책을 제안대로 확정했다. r3(`29625a24`)은 p9 재확인 r2(S3 1) 뒤 L6(재시도 중 복귀 알림)과 L7(재시도 중 창 닫기)을 더하게 했다. r4(`bd3d8b07`)는 재확인 r3(S3 1) 뒤 최종 화면 값의 손 literal, 섞인 표시의 수락, 후속 UI-STALE-WARNING을 정했다. r5(`8a90dcc0`)는 제안 r4와 p9 재확인 r4(ACCEPTABLE S3 0)로 설계를 받고, 구현을 설계 비작성자 pA에게 맡기며 경우의 수를 코드보다 먼저 봉인하게 했다. r6(`c594a82a`)은 root 비작성자 코드 검토 r1(ACCEPTABLE S3 2)로 구현을 받되, 공개 전 r2(S3-1 기본 상수 고정, S3-2 추록)와 r2 뒤 설계 작성자 p8의 짧은 설계 정합 확인을 정했다. r7(`9ce518e6`)은 같은 검토자의 r2 재확인(ACCEPTABLE S3 0)으로 구현 r2를 코드 검토로 받고, 남은 관문을 p8의 정합 확인으로 두었으며, 사슬 맨 위 `c71281ec`(CI-TIMING-07B)에서 이 꾸러미를 만들게 했다(N-r2는 이 문서에 적는다).

구현 r2(판정 r6, 보고 `787febbd`): 제품과 UI 시험 bytes는 r1과 같다. 새 행 DPA-C01이 `(PAUSE_RETRY_WINDOW, PAUSE_RETRY_CAP, STOP_RETRY_MIN_INTERVAL, STOP_RETRY_WINDOW, STOP_RETRY_CAP) == (65.0, 120.0, 0.5, 65.0, 120.0)`을 patch 없이 손 literal로 고정해, r1에서 살아남은 검토 변이 RR-M1(65/120 → 15/30)과 R3 이래의 stop 창·상한 공백을 닫았다. 새 행 DPA-V17은 앞 재시도가 남긴 취소를 시작 때 지우는지 본다(검토 기록 N-1, r1에서 살아남은 RR-M4). 사례 문서 §8이 L4·L5·L6-G 실패·X3 '진전 뒤 정체'를 기대 변경 없이 추록했다(AD-8~AD-11).

시험: 새 `tests/integration/test_desktop_pause_retry.py`(node 24)는 V 17행(가상 시계 `_stop_clock`과 `FakeEvent`로 실제 `DesktopRecorder.pause()`의 시도 시작·대기 인자·끝 시각·결과·끝 상태를 손 literal로 비교), C01(기본 상수), S01~S03(SUSPEND, 시작 실패, 재개 실패 정리 pause의 단발), B01·B02(source ACK 실패는 재시도 0, backend health 저장은 마지막 시도 뒤 한 번), L1(실제 `Library`·`RecordingService`의 두 트랙 녹음에서 첫 `register_chunk`가 7초 늦어 첫 시도가 5초 join 뒤 ACK로 실패하고 둘째 시도에 PAUSED, 저장 bytes는 트랙마다 받은 블록, pause 뒤 입력 거절, 재개 뒤 새 epoch)이다. 새 `tests/ui/test_pause_retry_ui.py`(node 8)는 실제 `MainWindow`·`Library`·`RecordingService`와 가짜 source로 L1·L2·L3 성공·L3 실패·L6-P·L6-G 성공·L7-S·L7-F를 돌려 최종 화면 값을 제안 r4 §3.3의 손 literal로 단언한다. `tests/ui/test_capture_start_ui.py`는 즉시 `WRITER_ACK_PENDING`을 기대하는 두 행 G07-FIX1-ACK-02·WINDOW-02에 `if action == "pause":` 갈래(조건, 주석, `PAUSE_RETRY_WINDOW = 0.0` patch의 3줄씩, 추록 AD-4)를 더했을 뿐이다. 두 갈래를 빼면 부모와 AST가 같다(이 생성기가 확인).

경우의 수: pA가 코드 편집 전인 2026-12-25T11:17:27Z(판정 r5 11:12:38Z 뒤)에 `docs/testing/desktop-pause-ack-cases.md`를 봉인했다(`impl/case-space-seal.txt`, sha256 `125c0a42`). 공개 문서의 앞 14,241 bytes(§1~§6)는 봉인 bytes와 같고(이 생성기가 확인), §7(r1 결과)과 §8(r2)은 봉인 뒤 끝에 덧붙였다. 봉인 뒤 하네스·판독 기록은 추록 `impl/case-space-addenda.md`(AD-1~AD-5)와 `impl/r2/case-space-addenda-r2.md`(AD-6~AD-11)에 있고, 행 기대는 바뀌지 않았다. 이 사례 문서는 g15 문서의 절이 아니라 새 문서다(제안 r4 §8 권고, g15의 DEF-G15-R1 §22·DEF-DESKTOP-RETRY-SPIN §23과 겹치지 않음). 그래서 절 번호를 바꾸지 않고 r2 후보 bytes 그대로 싣는다. 문서 머리의 기준 줄('`0014f646` + DEF-DESKTOP-RETRY-SPIN r2 후보 … 공개 commit이 생기면 그 위로 맞춘다')과 §7의 정확 tree는 봉인·작성 때의 기록이다. RETRY-SPIN 공개 `5bf2dd2b`는 그 후보와 같은 bytes(`desktop.py` `03f946a8`, `test_desktop_stop_retry.py` `c9095f56`)를 담고, r2 실행과 두 코드 검토는 `5bf2dd2b` 위에서 했다.

작성자 실행(pA, 이 PC, Python 3.13.1, `-W error::ResourceWarning`): r1은 `0014f646` + RETRY-SPIN r2 후보 두 파일 + 이 단위 후보에서 새 시험 둘 LF 30 passed, `test_capture_start_ui.py`(493)와 stop 시험(40) LF 533 passed, 네 파일 CRLF 563 passed, BASE 열 PASS 11 / FAIL 19(봉인 §5와 같음), 변이 16/16 KILLED, ruff·format·mypy 통과였다. r2는 `git archive 5bf2dd2b`(sha256 `0ad067c0`, 이 생성기가 다시 만들어 대조) + 후보 다섯 파일에서 네 모듈(새 시험 둘, `test_capture_start_ui.py`, `test_desktop_stop_retry.py`) LF·CRLF 각 565 passed, BASE 열 21 failed · 11 passed(봉인 열에 BASE에서 실패하는 새 행 C01·V17이 더해짐), 변이 18/18 KILLED(봉인 16 + 검토 RR-M1·RR-M4, 그 가운데 DPA-MUI는 `ui/main.py` 사본에 건 시험 민감도 확인), ruff·format·mypy 통과였다. 검토자 실행(모두 `5bf2dd2b` 위): 코드 검토 r1은 r1 후보에서 새 시험 둘·stop 시험·`test_desktop_independent.py`·`test_capture_start_ui.py`·R3F-3b 행 LF 593 passed, `test_blocked_reason_*`의 G07-FIX1 60 passed, CRLF 70 passed, BASE 19 failed · 11 passed를 보았고, 검토 변이 RR-M2·RR-M3은 죽고 RR-M1·RR-M4는 살아 S3-1과 기록 N-1이 되었다. r2 재확인은 r2 후보에서 통합 시험 24, UI 시험 8, stop 시험 40 passed와 변이 RR-M1·RR-M4·RR-S1·RR-S2 4/4 KILLED를 보았다. 이 생성기는 r2 변이 18개 가운데 `desktop.py` 변이의 편집 앵커가 공개 `desktop.py`에서 각각 정확히 한 번 맞음을 확인했다. 변이를 다시 돌리지는 않았다.

기록 N-r2(코드 재확인 r2, 판정 r7, 심각도 없음): 사례 문서 §8의 L4 줄은 '끝 상태는 포기면 L3 실패, 성공이면 PAUSED와 같다'고 적는다. 이 '같다'는 세션·제어 상태(RECORDING, `ack_pending` 참)에만 맞는다. L4에는 절전 알림이 없어 `power.suspend()`가 돌지 않으므로 `resume_required`는 False로 남는다. L3 실패에서는 미뤄진 `power.suspend()`가 pause 전에 `resume_required=True`를 세우므로 True다(제안 r4 §3.3). L4는 실장비 확인 대상이라 행이 없고 기대 영향도 없다. 사례 문서는 봉인·작성 bytes 그대로 두고 이 단락으로 기록한다.

- 부모 대조: 부모 `c71281ec`는 main `204a880f`(DEF-G15-R3 -r2) 위 사슬 CI-TIMING-06-FIX -r2 `f04acb9d` → DEF-G15-R1 `39a50dee` → TEST-QT-LIFETIME-02 `1822c692` → GC-P03 `0014f646` → DEF-DESKTOP-RETRY-SPIN `5bf2dd2b` → GS-P11b `24bde6da` → CI-TIMING-07 `c661d6b7` → CI-TIMING-07B `c71281ec`의 맨 위다. 그 사이에 merge는 없다. `5bf2dd2b..c71281ec`에서 이 단위의 여섯 경로를 바꾼 commit은 없다. `src/recoryn/app/desktop.py`의 부모 blob `1866438b`(sha256 `03f946a8`)는 DEF-DESKTOP-RETRY-SPIN 공개 `5bf2dd2b`의 blob과 같고, `tests/ui/test_capture_start_ui.py`의 부모 blob `dc4d6bcc`(sha256 `c33ffd9f`)는 후보의 기준과 같다(`5bf2dd2b`에서도 같음). `impl/candidate.diff`(`204412a5`)는 이 두 부모 파일과 빈 새 파일 위에 엄격히 적용되어 r1 후보 다섯 파일을 내고, `impl/r2/r1-to-r2.diff`(`734e0039`)가 그 위에서 r2의 통합 시험과 사례 문서를 낸다. 그래서 다섯 파일은 3-way 병합 없이 r2 bytes 그대로 놓인다(`impl/r2/sha256.txt`와 같음). 새 시험 둘, 사례 문서와 이 검토 문서는 부모에 없다.
- 부모 대비 줄 수(`git diff --no-index --numstat`, LF로 나눈 difflib 셈과 같음): `src/recoryn/app/desktop.py` +66/−28, `tests/ui/test_capture_start_ui.py` +6/−0, `tests/integration/test_desktop_pause_retry.py` +630/−0, `tests/ui/test_pause_retry_ui.py` +253/−0, `docs/testing/desktop-pause-ack-cases.md` +189/−0. 이 검토 문서는 새 파일이다. 공개 경로는 이 여섯이다.
- 실행 tree와 부모: r2 작성자 실행과 두 코드 검토는 `git archive 5bf2dd2b` + 후보 위였고, r1 작성자 실행은 `0014f646` + RETRY-SPIN r2 후보 두 파일(공개 `5bf2dd2b`와 같은 bytes) 위였다. `5bf2dd2b`와 공개 부모 사이에 `src`와 `tests/conftest.py`의 3경로가 다르다(경로 뒤는 그 경로를 바꾼 단위: `src/recoryn/app/library_view.py` GS-P11b, `src/recoryn/cli.py` GS-P11b, `src/recoryn/ui/main.py` GS-P11b). 그 가운데 `src/recoryn/ui/main.py`는 UI 행이 쓰는 실제 `MainWindow`이고, GS-P11b는 전원 알림 처리(`_power_event`)에 세션 페이지 무효화를, 창 닫기 경로에 페이지 읽기 닫기를 더했다. 시험 쪽에서는 22파일이 다르다(이 단위의 검토 실행에 든 `tests/integration/test_desktop_independent.py` 포함). CI-TIMING-07·07B는 integration·e2e 시험의 `RecordingService.stop()`·`pause()` 호출에 60초 join을 주었고 `DesktopRecorder.pause()` 호출은 그대로 두었다. 이 정확 tree 위의 첫 실행은 이 commit의 CI다.
- 공개 순서: 제안 r4 §8은 RETRY-SPIN → 이 단위 → 07 → 07B 순서를 적었으나, 판정 r7대로 이 단위는 사슬 맨 위 CI-TIMING-07B `c71281ec` 뒤에 놓인다. 그 사이 단위(GS-P11b, 07, 07B)는 이 단위의 경로를 바꾸지 않는다.
- 검토자와 작성자: 설계 작성자는 p8, 구현 작성자는 pA다. 설계 검토 넷은 p9(작성자 아님)의 것이고, 코드 검토 둘은 root 하위 검토자(작성자 아님)의 것이다. 모두 같은 모델의 비작성자 검토(D06)이고, 어느 검토도 최종 승인이 아니다.
- 설계 작성자 rcy-claude-p8의 짧은 설계 정합 확인(판정 r6·r7, `build/def-desktop-pause-ack/conformance-p8/report.md` `547bea566192231c`)은 CONFORMS였고, 기록 1건은 N-r2와 같은 지점(L4 포기는 RECORDING·`ack_pending`이되 절전 알림이 없어 `resume_required`는 False, SUSPEND pause 0)이며 기대 변경과 시험 변경은 0이다.
- 미검증: 실장비에서 알림 없는 절전(L4)과 재시도 중 Windows 종료·로그오프의 순서(제안 r4 §7-1b)는 확인하지 않았다. Python 3.11에서의 두 새 모듈과 이 정확 tree의 전체 suite·coverage는 이 commit의 CI가 처음 돌린다(이 PC는 3.13.1). 이 정확 tree(GS-P11b의 `ui/main.py` 포함) 위의 새 UI 행과 `test_capture_start_ui.py`, 공개 bytes 위의 변이 재실행(DPA-MUI의 편집 앵커는 부모 `ui/main.py`에서도 한 번 맞는다), desktop을 쓰는 다른 모듈 전체도 확인하지 않았다. L1은 7초 늦은 등록을 5초 join에 대어 맞춘 실시간 행이라 여유가 2초다(검토 기록 N-3). Windows 실장비 검증은 하지 않았다.
- 후속: UI-STATUS-WORDING은 뒤 작업이 성공해도 남는 앞 warning(판정 r4의 UI-STALE-WARNING)과, 포기 뒤 손실처럼 읽히는 '일부 원본 보존' 문구(판정 r1, stop과 공용)를 함께 다룬다. 정지가 진행 중인 pause 재시도를 이어받는 안(판정 r1, 제안 r4 §7-1, 재시도 중 창 닫기가 재시도를 끊는 안 포함)은 lane·UI·취소를 함께 바꾸므로 별도 단위다. 그 밖의 제안 r4 §7 후보(복귀 알림이 미뤄진 절전을 버릴지, OS 종료·로그오프, A2 남은 시간 안내, 취소 이름 정리)는 기록만 있다. 이 commit에는 그 변경이 없다.
- 설계 제안 r1 비작성자 검토(rcy-claude-p9, root 배정 r273, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일): `build/def-desktop-pause-ack/review-p9-r1/report.md` SHA256 `c2bfa2d17222ddb70b5df251cdef7ae8cfa532f076e31dcc1bec4d0419bdedc8`.
- 설계 제안 r2 재확인(rcy-claude-p9, root 배정 r282, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일): `build/def-desktop-pause-ack/review-p9-r2/report.md` SHA256 `3417f774bde8be3b41e140fd940d05d6c1109311b37de8558f1f799be495ba05`.
- 설계 제안 r3 재확인(rcy-claude-p9, root 배정 r290, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일): `build/def-desktop-pause-ack/review-p9-r3/report.md` SHA256 `42bcc0fd3b5c3679cae94e1b92d5745b0b8375d8e9f6367c80c151341bcc769b`.
- 설계 제안 r4 재확인(rcy-claude-p9, root 배정 r296, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/def-desktop-pause-ack/review-p9-r4/report.md` SHA256 `44db6886006496967606ef24f20751687785e099a2d95c3996d08e046dff8d73`.
- 구현 비작성자 코드 검토 r1(root 하위 검토자, ACCEPTABLE S3 2, root가 저장한 사본): `build/def-desktop-pause-ack/review-root-impl-r1/report.md` SHA256 `a3b5fdc27a19fdf1db5520add44ebe3377f21f289e4e387305fc43e1c8758647`.
- 구현 r2 비작성자 재확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본): `build/def-desktop-pause-ack/review-root-impl-r2/report.md` SHA256 `e75d2ae52a37198e1b042c4c738a81f08cc07149b05034fe0a6d1b932035c0a4`.
- 제안, 판정, 작성자 기록, 검토자 도구와 변이: `build/def-desktop-pause-ack/proposal.md` `ae7352636e189fd8024d452b59d3cfe2a915bb041a7e25b3131ebf5594458191`, `build/def-desktop-pause-ack/proposal-r2.md` `ed6a8920695bdd6c25900fa3127c8315fbae9c748fafc4693b96307f67dc1e7f`, `build/def-desktop-pause-ack/proposal-r3.md` `dd426b7be0dbf7f4267f593c77ff3f5a887e3f8f6bf236cf3dbc588a0abaee52`, `build/def-desktop-pause-ack/proposal-r4.md` `590dacfb9c468df948dae33b337a375a77c36d9adcfc954042694af4349f82b1`, `build/def-desktop-pause-ack/decisions-r1.json` `10f34f896827c11967175b75cf2d31b2c2817ccfa5342d9719f64cb27226e50f`, `build/def-desktop-pause-ack/decisions-r2.json` `7a2687553246c8e41f2affe73c5412295f2a3ddfd587c171a8da1486d4e8981a`, `build/def-desktop-pause-ack/decisions-r3.json` `29625a249c31a5515cef83ab7a7398dd64da2d22b87640e7a7e6ba07f5193fe1`, `build/def-desktop-pause-ack/decisions-r4.json` `bd3d8b07d103981c04beec0b9bf3a29ef9e5c21171538cdee8ab082bc8497d80`, `build/def-desktop-pause-ack/decisions-r5.json` `8a90dcc05b299588eeac434cb9cf4e6a38d992b18ccf4fb3534ab011f90093b0`, `build/def-desktop-pause-ack/decisions-r6.json` `c594a82ab6186f6fb08b6aabc14d885247c625f3e00dbade1b7704701247ea79`, `build/def-desktop-pause-ack/decisions-r7.json` `9ce518e62b56ef1ce5368f48a699c6b5fe48152564626e2bbb336a7940047fa8`, `build/def-desktop-pause-ack/impl/report.md` `be48545242689254b438a6787d36becddc351e584d27e6dcb1f3c3b9a9844aae`, `build/def-desktop-pause-ack/impl/case-space-seal.txt` `8f3283555d4d7ea7978d7a03f3e5299f2a80b6a36f1ab4709abfaa858d9e3f9f`, `build/def-desktop-pause-ack/impl/case-space-addenda.md` `3391c5ab7dc20c30c76d28a2ecb204a01ee314b97adef90c238f94b4d369692a`, `build/def-desktop-pause-ack/impl/candidate.diff` `204412a5384a42b9e5f3c6ab32a78f7b920d57c3eddd2bdb6821ec2bd815bd46`, `build/def-desktop-pause-ack/impl/sha256.txt` `8f933be45d85d3374a5f29b60f45270be8d527ae862a83db1fe7056887e68a99`, `build/def-desktop-pause-ack/impl/runs/mut1-summary.json` `8e85858354e002ae781724ac29418faf6d1506eb758dc3a4098d386d91babab4`, `build/def-desktop-pause-ack/impl/tools/run.py` `f46511f027ce271fdb4224c4a83cbc1e7e459073e87d50d00ee646716a209e96`, `build/def-desktop-pause-ack/impl/tools/mutants.py` `f262901383e610cc1365c79f8b4c235cc7c858f341fa33088e576df910c1d6fd`, `build/def-desktop-pause-ack/impl/tools/make_mutants.py` `be1a678f0efc3fd47c8fc4ffee8f53d44678bd02a937199a8199b4948988adce`, `build/def-desktop-pause-ack/impl/mutants/DPA-M01.json` `1a64c7d5658afb159113646ab35a478fe79c858b9f8c0451f3ec72a0115f9088`, `build/def-desktop-pause-ack/impl/mutants/DPA-M02.json` `364397203341f5f6918e36b42ac4a35b933fcce70753d55c5b5a57f6370e58bf`, `build/def-desktop-pause-ack/impl/mutants/DPA-M03.json` `2b7589de34d725691b33540afcecda91ee583303d536f2adda2c5ac40736292c`, `build/def-desktop-pause-ack/impl/mutants/DPA-M04.json` `0afb30199dac326741e685aef8ae09c1e130c95fccf4ca2ba04f4b6cb71fed62`, `build/def-desktop-pause-ack/impl/mutants/DPA-M05.json` `57c97bd70f2d2a8b026383e817e33f094cf7c75948e481771d76644a352e59a0`, `build/def-desktop-pause-ack/impl/mutants/DPA-M06.json` `9612eaedf78582944f8b6272523de794f7c34fac53f62bdb11eed92a3b49dd67`, `build/def-desktop-pause-ack/impl/mutants/DPA-M07.json` `79e3009473c9cf6b1cf1d8ed5b34ab8972f30145b2bb432d73ba5ba766710084`, `build/def-desktop-pause-ack/impl/mutants/DPA-M08.json` `6b66bf5cc3d59f75f87cc1689f9ff6c811bb6e578b803841b7a40f26c48cdd80`, `build/def-desktop-pause-ack/impl/mutants/DPA-M09.json` `c2a65427e3e25bcf2aa9736e5bbe25525a5e3615b2e37be1b292a137a3bbb173`, `build/def-desktop-pause-ack/impl/mutants/DPA-M10.json` `56e443e2407c49e0c6453c5f10934ab87706c119146e66c0aff934d8e1581dc0`, `build/def-desktop-pause-ack/impl/mutants/DPA-M11.json` `2edf0a1e3f9f6cdeaba1c84bc37d44cff6ee2f7fd65682b38133ade90a8b9250`, `build/def-desktop-pause-ack/impl/mutants/DPA-M12.json` `c6b6d9e865e37fb76ee83ef06d9db43a6b713a656d1b3a12ea831002d112a45d`, `build/def-desktop-pause-ack/impl/mutants/DPA-M13.json` `c88b9627f2e9ef8b4899cb9f04a9931e66b534dd05b89c82e1f3d75ea1340412`, `build/def-desktop-pause-ack/impl/mutants/DPA-M14.json` `29923178be6ef4b668a69bda84cf4a4a305015fdb13a3adf87635fcf9c1774bc`, `build/def-desktop-pause-ack/impl/mutants/DPA-M15.json` `3bdff712cf54710443f2091f5bed15f3396a72954d33a37cbaba4f8127108bc2`, `build/def-desktop-pause-ack/impl/mutants/DPA-MUI.json` `31c735d7ba5b37940b18fdc777dde7f3b20ef4e25d8c019fa7b70fec9c2b3022`, `build/def-desktop-pause-ack/impl/r2/report.md` `787febbde49e770c83466dd25d3b42a5f5b068904c337b9f0c669c00c02e4246`, `build/def-desktop-pause-ack/impl/r2/case-space-addenda-r2.md` `9e3e68d3ff7d253d4785d75f3584feec2a274a74d3a1126d024a8de9c063b0de`, `build/def-desktop-pause-ack/impl/r2/r1-to-r2.diff` `734e00395452d322e425748489f6dac4041891eb5aa6797424e571e53feb88b4`, `build/def-desktop-pause-ack/impl/r2/sha256.txt` `dadc435a393979bd213ec336374f5b8881cd96caa5068f7ac4825083d5939bc2`, `build/def-desktop-pause-ack/impl/r2/runs/mut2-summary.json` `f445fa02939ace9f668944b1d7472e3ab1ac662511fa69d396153275d41f09de`, `build/def-desktop-pause-ack/impl/r2/tools/run.py` `535f5a8069cb81f2d207710d083962520a40cdea1850aa902ed3b4f7b781f9b4`, `build/def-desktop-pause-ack/impl/r2/tools/mutants.py` `9c1bb41ddc400f8aed0ef73f652148d5f06591da9c21b56c5ca2fa27b208dbfb`, `build/def-desktop-pause-ack/impl/r2/mutants/RR-M1.json` `d92516cfff10c375b4e892f283c74c1b1f35d9c1b2d1dcd63ccf58f468c0437a`, `build/def-desktop-pause-ack/impl/r2/mutants/RR-M4.json` `53c1220b044bed160af038274f7ae107c2af3a6cc16f91ac296013c5f9665fb9`, `build/def-desktop-pause-ack/review-root-impl-r1/tools/rr.py` `31843d097d6ae8a82ad96fb40caadd644d46b96615c4336d9b89ce87ea8987a9`, `build/def-desktop-pause-ack/review-root-impl-r1/tools/ast_cmp.py` `983496fc916a29299f3303b67b6bd72732d9272a7906d30eb2ffd83a09126033`, `build/def-desktop-pause-ack/review-root-impl-r1/mutants/RR-M1.json` `8dc536901bf142b6666ab80942137a3930d0d7cdad89235e74351609a77b943f`, `build/def-desktop-pause-ack/review-root-impl-r1/mutants/RR-M2.json` `a1feb28a90f45bac2a791049bb97941ac2ab07070918a3b2693dd5f1b742cb33`, `build/def-desktop-pause-ack/review-root-impl-r1/mutants/RR-M3.json` `3e66d355e25d9ef56d0cb660c6d13751ff3eb27f3a04e9895137631b1c7b0133`, `build/def-desktop-pause-ack/review-root-impl-r1/mutants/RR-M4.json` `4bc5309ef1630d7b9cd7368524c2997a7406fd3561c63a52cd63ac6a5fbe953f`, `build/def-desktop-pause-ack/review-root-impl-r2/tools/rr2.py` `1afa34472d76e25f2c9725c0348836d59805f5b793ae82bc8b11e700259f5be0`, `build/def-desktop-pause-ack/review-root-impl-r2/tools/ast_r1_r2.py` `56e28278ecbeb4252d5dcee8f2827537f3bfcf5e6c7e3baeb4d9f40ea520c7f9`, `build/def-desktop-pause-ack/review-root-impl-r2/tools/commit_gate.py` `1fc4de3b77b24b1338ba4f64ec5f1f332231921bbaab5ad5448a5c3975c6fdaf`, `build/def-desktop-pause-ack/review-root-impl-r2/mutants/RR-M1.json` `8dc536901bf142b6666ab80942137a3930d0d7cdad89235e74351609a77b943f`, `build/def-desktop-pause-ack/review-root-impl-r2/mutants/RR-M4.json` `4bc5309ef1630d7b9cd7368524c2997a7406fd3561c63a52cd63ac6a5fbe953f`, `build/def-desktop-pause-ack/review-root-impl-r2/mutants/RR-S1.json` `b9d17444a5688e7ee0f546e99ac33e657f67fb511037e4bb7be60d20345da89d`, `build/def-desktop-pause-ack/review-root-impl-r2/mutants/RR-S2.json` `face336d74c800851d70503b9326ab9259baf6e38d7a002702660c2af58866ee`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/desktop.py `76d4e01e5267dc807ea2e7aff5df93b0afba295fcf648af1394a6b808a1e6fc1`
  - tests/ui/test_capture_start_ui.py `29bc00f8fe68f2916ca0f2d3808de50f64ae0476679042e596ff9646ba399df7`
  - tests/integration/test_desktop_pause_retry.py `2c247f585a05e85d3f80ab7159960f02d7b193849aff85f7d545541f5856feed`
  - tests/ui/test_pause_retry_ui.py `f709cf6244c4307e32653a79f6090ca80d59b641160cf573664d7aa9f5d5015d`
  - docs/testing/desktop-pause-ack-cases.md `352a00613423ddbb19314a847d00fd8e62a79fa870589c72984fdfd343101f62`

## 설계 제안 r1 비작성자 검토(rcy-claude-p9, root 배정 r273, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2 — DEF-DESKTOP-PAUSE-ACK 제안 비작성자 검토(rcy-claude-p9, root 배정 r273). 작성은 rcy-claude-p8, 대상은 `proposal.md` `ae7352636e189fd8`(설계만). 검토자 판정이며 최종 승인이 아니다.
- **판독:** 정확하다.
  - `DesktopRecorder.pause()`는 source를 닫은 뒤 `RecordingService.pause(reason=…)`를 기본 5 s join으로 한 번만 부르고, 실패하면 `ack_pending`을 세우고 다시 던진다(R3 r4 `desktop.py:335-348`, RETRY-SPIN 후보 `340-353`).
  - `_open_sources()`의 정리 pause(`:294`/`:299`)도 단발이다.
  - stop만 진전 기반 재시도(65 s / 120 s, 후보는 시도 간 0.5 s)를 한다.
- **녹음 저장 경로·손실:** 동의한다. 새 손실은 없다.
  - source는 pause 전에 닫힌다.
  - `_drain`은 큐를 닫되 writer가 남은 블록을 끝까지 쓰고 seal·등록한다.
  - cutoff·gap은 첫 시도에서만 잡힌다(`first_cutoff`).
  - 다시 부른 `RecordingService.pause()`는 join만 다시 하고 PAUSED로 간다. e2e `test_pause_timeout_keeps_gate_closed_until_actual_writer_ack`가 이 성질을 고정한다.
- **권고 A1:** 방향에 동의한다. 다만 두 가지를 고쳐야 한다.
  - **S3-1:** 영향 받는 기존 행 목록에서 `G07-FIX1-WINDOW-02`가 빠졌다. 실제 창으로 pause를 눌러 즉시 `WRITER_ACK_PENDING`을 기대하고, `_spin` 한도는 15 s다. A1이면 진전 없는 가짜 pause가 65 s 창까지 재시도해 이 행이 15 s에 실패한다. R3 WINDOW-03과 같은 모양이다.
  - **S3-2:** 제어 lane과의 얽힘이 경우의 수에 없다. A1 재시도(최대 120 s) 동안 UI `busy`가 참이라 정지가 막히고, 절전 알림은 `_pending_suspend`로 미뤄졌다가 재시도가 끝난 뒤 `power.suspend()`로 다시 돈다. 그 뒤의 `resume_required`·두 번째 재시도 정책을 정해야 한다.
- **p8의 질문 넷에 대한 의견:** §3

# DEF-DESKTOP-PAUSE-ACK 제안 검토 r1(p9)

## 0. 입력과 방법

| 항목 | 값 |
| --- | --- |
| 대상 | `build/def-desktop-pause-ack/proposal.md` `ae7352636e189fd8`, `checkpoint.md` |
| 대조한 코드 | R3 r4 `desktop.py` `d1a4ffa085a2c73c`, RETRY-SPIN 후보 `desktop.py` `03f946a8044580b7`(diff: `STOP_RETRY_MIN_INTERVAL`과 시도 간 `wait`, 10줄), R3 r4 `recording.py`(`pause`·`_drain`·`_join_workers`), main `42e23f41`의 `app/power.py`, `ui/main.py`(`pause_resume`·`operation`·`_power_event`·`_drain_power`·`_show_capture_status`), `app/status.py`, `ui/tasks.py` |
| 대조한 시험 | `tests/ui/test_capture_start_ui.py`(R3 r4), `tests/ui/test_blocked_reason_ui.py::_spin`, `tests/e2e/test_recording_control.py`, `DesktopRecorder.pause`를 부르는 모든 시험(`git grep`) |
| 실행 | 0(판독만) |

## 1. 판독 대조

| 제안의 진술 | 판단 | 근거 |
| --- | --- | --- |
| `pause()` 단발, 기본 5 s, 실패 때 `ack_pending=True` | 맞음 | `desktop.py:335-348`. `recording.pause(reason=reason)`에 timeout을 주지 않아 `RecordingService.pause(timeout=5.0)` 기본값이다 |
| `_open_sources` 정리도 단발이고 `CAPTURE_START_FAILED_ACK_PENDING` | 맞음 | `:287-303` |
| stop의 진전 기반 고리 | 맞음 | `:357-399`. 진전은 `_registered()` = `health_snapshot()["storage_backlog"]["registered"]`. 후보에서 시도 간 0.5 s, 취소 Event |
| 실패 뒤 세션 RECORDING, `STOPPING`, `ack_pending` | 맞음 | `RecordingService.pause`가 `_drain`에서 던져 `_transition(PAUSED)`에 닿지 않는다(`recording.py:1404-1423`) |
| 다시 부르면 PAUSED가 된다 | 맞음 | `_capture_session(quiesce=…)` → `_drain`(멱등) → `_join_workers`. e2e `tests/e2e/test_recording_control.py:114` |
| UI 문구 | 맞음 | 실패: `ui/main.py:587` "작업 실패: … · 보존된 원본과 복구 정보를 확인하세요." 상태 줄: `status.py` "종료 확인 대기 · 일부 원본 보존". 대기 중: `main.py:1676-1677` "일시정지 요청 · " + "정지 중 · 종료 확인 대기" |
| 줄 번호(dd16430 / 후보) | 맞음 | pause 335/340, 정리 294/299, stop 357/362 |
| 절전 경로 | 맞음 | `power.py:19-30`. `resume_required=True`를 먼저 두고 `pause(reason="SUSPEND")` |
| 저장 경로 독립·손실 없음 | 맞음 | 위 요약 |

## 2. 발견

### S3-1 — A1이 깨뜨릴 기존 행 `G07-FIX1-WINDOW-02`가 목록에 없다

- **사실:**
  - 제안 §4는 `test_capture_start_ui.py`에서 `G07-FIX1-ACK-02`(pause) 한 행만 "재시도 창 0 한 줄"이 필요하다고 적었다.
  - 그러나 같은 파일의 `test_control_failure_and_suspend_indicators_survive_real_window_ticks[G07-FIX1-WINDOW-02]`는 `controller.recording.pause`를 즉시 `WRITER_ACK_PENDING`을 내는 함수로 바꾸고 `window.pause_resume()`을 누른다. 이어 `_spin(app, lambda: not window.busy)`로 기다린다.
  - `_spin`의 한도는 15 s다(`test_blocked_reason_ui.py:31`).
  - A1이면 가짜 pause는 진전(등록)이 없어 65 s 창까지 재시도한다(후보는 0.5 s 간격, 약 130회). 그래서 이 행은 15 s에 `assert condition()`으로 실패한다.
  - 지금 stop 갈래만 `STOP_RETRY_WINDOW=0`을 둔다(R3 판정 r6·r8, WINDOW-03·ACK-03과 같은 교훈).
- **나머지 목록은 맞다:** `DesktopRecorder.pause`를 부르는 다른 시험(`test_desktop_independent`, `test_blocked_reason_flow`, `test_track_health`, `test_ai_independent`, `test_gsp09b_*`, `test_live_scope_follow`, e2e)은 모두 성공 경로다. 즉시 실패를 기대하는 행은 ACK-02와 WINDOW-02 둘이다.
- **고칠 것(제안):**
  - §4와 §5의 UI 행에 WINDOW-02를 더한다(창 0, 또는 helper 상수 patch).
  - 목록을 만든 방법(위의 `git grep` 범위)을 적는다.
  - helper 상수를 stop과 공용으로 둘지(같은 `STOP_RETRY_WINDOW`) 따로 둘지도 정한다. 공용이면 stop 행의 patch가 pause에도 걸린다.

### S3-2 — 직렬 제어 lane과 절전의 얽힘이 경우의 수에 없다

- **사실(main `ui/main.py` 판독):**
  - pause·절전·정지는 모두 `operation()`(한 pool, `busy`가 참이면 새 작업을 받지 않음)으로 돈다.
  - `_power_event("suspend")`는 `_pending_suspend = True`만 두고 `_drain_power()`를 부른다. `busy`면 아무것도 하지 않는다. 미뤄진 절전은 작업이 끝날 때(`success`·`failure`의 `_drain_power`) `power.suspend()`로 돈다.
- **A1에서 생기는 경우:**
  1. **사용자 pause 재시도 중 절전 알림:** 절전 처리가 재시도가 끝날 때까지 미뤄진다(최대 120 s). 그 사이 OS는 잠들 수 있다(`power.py` 머리말: 알림은 best effort).
     - 재시도가 PAUSED로 끝나면, 미뤄진 `power.suspend()`는 PAUSED를 보고 `False`를 돌려준다. 그래서 `resume_required`가 서지 않고 "절전 일시정지" 표시도 없다.
     - 재시도가 포기로 끝나면(RECORDING), `power.suspend()`가 `resume_required=True`로 두고 SUSPEND 재시도를 또 한다(최대 120 s 더).
  2. **재시도 중 정지:** `busy`라 정지가 들어가지 않는다. 제안 §6-3이 적었다. 그러나 경우의 수 X축에 없고 oracle도 없다.
  3. **재시도가 절전을 가로지름:** 제안 §6-2가 monotonic만 적었다. 끝 상태가 "지금과 같다"는 주장은 위 1과 겹치면 성립하지 않는다(미뤄진 절전이 두 번째 재시도를 연다).
- **고칠 것(제안):**
  - X축에 "lane 사건"(재시도 중 절전 알림, 재시도 중 정지 누름, 재시도 중 깨어남)을 더하고 oracle을 손 literal로 둔다(`resume_required`, 표시, 두 번째 재시도 여부, 총 대기 상한).
  - 미뤄진 절전이 PAUSED를 만났을 때의 정책(그대로 `False`인지, `resume_required`를 세울지)은 root 결정으로 올린다.

## 3. p8의 질문 넷에 대한 의견

1. **A1/A2와 시작 실패 경로:**
   - 사용자 pause에는 A1에 찬성한다. A2(남은 시간 안내)는 `recording.py`·`status.py`와 문구 검토가 필요해 후속으로 둔다는 데 동의한다.
   - `_open_sources` 정리 pause는 A1-narrow(단발 유지)를 권한다.
     - 시작 실패는 장치 문제라 빠른 보고가 중요하다.
     - 시작 직후라 backlog가 작아 재시도 이득이 작다.
     - 재시도하면 UI가 최대 120 s `busy`로 시작 실패를 늦게 알린다.
     - `resume()`도 같은 `_open_sources`를 거친다는 점을 함께 적으면 좋다.
2. **절전 뒤 monotonic:** 설계가 이 성질에 기대지 않기를 권한다.
   - Python 3.13 Windows의 `time.monotonic`이 절전 동안 흐르는지는 장비·OS에 따라 다를 수 있다. 실장비 확인 대상이라는 판단에 동의한다.
   - 어느 쪽이든 포기 끝 상태가 지금과 같게 하려면 S3-2의 lane 얽힘을 먼저 정해야 한다.
   - 대안: 재시도 고리가 power resume 알림을 받으면 창 시계를 다시 시작한다. 또는 SUSPEND 이유의 재시도는 단발로 둔다. root 결정에 올리기를 권한다.
3. **재시도 중 120 s 정지 버튼:** stop과 같은 성질이라는 데 동의한다. 다만 pause에서는 사용자가 "멈추고 싶은데 버튼이 안 먹는" 상황이 새로 생긴다.
   - 후속 후보로, 정지가 pause 재시도를 끊고 이어받게(같은 worker ACK를 기다리는 stop으로) 하는 안을 기록하기를 권한다.
   - 이번 단위에서는 대기 중 표시("일시정지 요청 · 정지 중 · 종료 확인 대기")가 유지됨을 UI 행으로 고정하면 충분하다.
4. **"일부 원본 보존" 문구:** 포기 뒤 큐가 아직 쓰이는 중일 수 있어 손실을 암시한다는 판단에 동의한다.
   - stop 포기에도 같은 문구가 쓰이므로 별도 문구 단위가 맞다.
   - A1이면 이 문구에 닿는 빈도가 준다.

## 4. 기록(심각도 없음)

- **R-1(공용 취소):** helper가 `_stop_cancel`·`cancel_stop_retry`를 pause에도 쓰면 이름과 뜻이 어긋난다. 이름을 고치거나 문서에 적으면 좋다. 지금 UI 호출자는 0이다.
- **R-2(경우의 수 X2):** "첫 시도 결과"만 축이다. 두 번째 이후 시도에서 다른 오류(`STORAGE_FAILED`, `PAUSE_REQUIRES_RECORDING`)가 나면 곧바로 다시 던지는지 볼 행을 더하면 좋다.
- **R-3(재시도 범위):** helper는 `recording.pause(reason=…)`만 감싸야 한다. `_close_sources()`(`CAPTURE_ACK_PENDING`, 재시도 0)와 `_persist_backend_health()`(성공 뒤 1회, 실패는 안에서 미룸)는 밖에 둔다는 것을 명세에 적으면 좋다.
- **R-4(시험 수 주장):** §5.3의 "`test_desktop_stop_retry.py` 40 node"는 맞다. RETRY-SPIN 보고 `impl/report.md`에 `cab4444c`(시험 함수 9, parametrize 40), CAND 40 passed가 있다. 출처를 적으면 좋다.

## 5. 운영

- **쓰기:** `build/def-desktop-pause-ack/review-p9-r1/` 안에만 썼다(이 보고).
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, 실행 0

## 설계 제안 r2 재확인(rcy-claude-p9, root 배정 r282, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1 — DEF-DESKTOP-PAUSE-ACK 제안 r2 재확인(rcy-claude-p9, root 배정 r282). 작성은 rcy-claude-p8, 대상은 `proposal-r2.md` `ed6a8920695bdd6c`, 판정 `decisions-r1.json`·`decisions-r2.json`(L2 확정). 검토자 판정이며 최종 승인이 아니다. 실행 0, 코드·시험 판독만 했다.
- **r1 지적 닫힘:**
  - **S3-1 닫힘:** 영향 행이 `G07-FIX1-ACK-02`와 `G07-FIX1-WINDOW-02` 둘이다. 내 독립 grep도 같은 둘을 찾았다. 두 행 모두 pause 창 상수를 0으로 두면 한 번 시도 뒤 곧바로 포기한다(stop 고리 판독). 기대 단언은 그대로다.
  - **R-1~R-4 반영:** 취소 뜻 넓힘, 이후 시도 오류(X8), helper 범위(§2.1), 40 node 출처(`cab4444c19f717d7`, CAND 40 passed)
- **S3-2 대부분 반영:** 제어 lane 축 L1~L5와 상한이 들어왔다. 내가 main 코드로 맞춘 사실은 셋이다.
  - L1 표시 "일시정지 요청 · 정지 중 · 종료 확인 대기"
  - `busy`로 버튼 셋 꺼짐
  - L2 끝 상태(`False`, 절전 표시 없음, 두 번째 pause 0) — root L2 확정과 같다
- **남은 것(S3-1):** lane 축에 실제로 잘 일어나는 경우 둘이 빠졌다.
  - **(a) 복귀 알림이 재시도 중에 오는 경우:**
    - `_power_event("resume")`는 `_pending_suspend`를 지우지 않는다. 그리고 `busy`라 `_drain_power()`는 아무것도 하지 않는다.
    - 그래서 미뤄진 `power.suspend()`는 **깨어난 뒤에** 돈다.
    - Windows는 절전 알림 뒤 곧 잠들 수 있다(`power.py` 머리 주석). 그래서 120 s 재시도에서 L2·L3는 대개 이 순서다.
  - **(b) 재시도 중 창 닫기:** `busy`라 거절된다. A1에서는 닫기 거절이 최대 약 5 s에서 약 125 s로 는다.
  - 둘의 끝 상태를 경우의 수에 적고, UI 행을 더해야 한다.

# DEF-DESKTOP-PAUSE-ACK 제안 r2 재확인(p9)

## 0. 입력과 대조 기준

| 항목 | 값 |
| --- | --- |
| 제안 r2 | `proposal-r2.md` `ed6a8920695bdd6c`(p8, 설계만) |
| 판정 | `decisions-r1.json`(A1은 사용자 pause만, 정리·SUSPEND pause는 단발), `decisions-r2.json`(L2 확정: 미뤄진 절전이 PAUSED를 만나면 `resume_required` 그대로 False) |
| 내 r1 | `review-p9-r1/report.md` `c2bfa2d17222ddb7`(S3 2, R-1~R-4) |
| 코드 | main `42e23f4`의 `ui/main.py`·`app/power.py`·`app/status.py`, R3 r4 `4eea3ec`의 `desktop.py`(sha256 `d1a4ffa085a2c73c`, 제안의 `d1a4ffa0`와 같음)와 `tests/ui/test_capture_start_ui.py`, RETRY-SPIN 후보 `desktop.py` `03f946a8`(pause 340, stop 362) |

## 1. r1 지적별 확인

### 1.1 S3-1(WINDOW-02) — 닫힘

- **WINDOW-02(`4eea3ec`):**
  - 실제 `Library`·`RecordingService`이고 `controller.recording.pause`만 `WRITER_ACK_PENDING`을 던지게 바꾼다(453-460).
  - 그 뒤 `_spin(app, lambda: not window.busy)`이고, `_spin` 한도는 15 s다(`test_blocked_reason_ui.py:31`).
  - A1이면 진전 없는 실제 recording이 65 s 창까지 재시도한다. 그래서 15 s에 `assert condition()`이 실패한다. 제안의 설명이 맞다.
- **ACK-02:**
  - 가짜 recording이라 `_registered()`가 예외를 삼켜 0을 돌려준다(RETRY-SPIN 후보 92-96).
  - 그래서 0.5 s 간격으로 65 s 동안 재시도하고, 행은 통과하지만 느려진다. 제안의 설명이 맞다.
- **창 0이면 한 번 시도:** stop 고리는 `last_progress = started`에서 시작해 `now - last_progress >= WINDOW`를 본다. 그래서 창이 0이면 첫 `WRITER_ACK_PENDING` 뒤 곧바로 다시 던진다.
  - 두 행의 뒤 단언(`ack_pending`, "종료 확인 대기 · 일부 원본 보존")은 그대로 성립한다.
  - 재시도 자체는 새 V행의 몫이다. 이 한 줄은 약화가 아니다(stop 행 ACK-03·WINDOW-03과 같은 모양).
- **독립 탐색:**
  - `git grep WRITER_ACK_PENDING 42e23f4 -- tests`는 8파일이다. 그 가운데 `DesktopRecorder.pause`나 창의 pause 버튼으로 즉시 ACK 실패를 기대하는 행은 ACK-02와 WINDOW-02뿐이다.
  - `test_append_fencing`의 pause·restart·suspend 행은 writer join을 막았다가 5 s 안에 풀어 첫 시도가 성공한다(413-438). 그래서 바뀌지 않는다.
  - `test_management_commit_isolation`·`test_track_health`·e2e의 `pause(timeout=…)`는 `RecordingService` 호출이다.

### 1.2 S3-2(제어 lane) — 대부분 반영, 둘 남음(→ S3-1)

| 제안 사실 | main `42e23f4` 대조 |
| --- | --- |
| 버튼 셋이 `busy`로 꺼짐 | `_update_controls` 622-627 맞음 |
| L1 표시 | `_show_capture_status`가 `PAUSING`을 `STOPPING`으로 바꾸고(1665-1666) 앞에 "일시정지 요청 · "를 붙인다(1676-1677). 재시도 중 `ack_pending`은 아직 False(desktop은 포기 뒤에만 세움)라 `capture_status`는 "정지 중 · 종료 확인 대기"(status.py 39-40)다. 그래서 문구가 맞다 |
| 절전 알림 미룸 | `_power_event("suspend")` 531-534, `_drain_power` 542-552 맞음 |
| `power.suspend` | RECORDING이면 `resume_required=True`를 먼저 두고 SUSPEND pause, 아니면 False(power.py 19-30) 맞음 |
| L2 끝 | `paused(False)`는 표시를 두지 않는다. `_show_capture_status`의 절전 문구는 `resume_required`가 참일 때만이다(1668-1675). 그래서 "절전 일시정지" 없음과 두 번째 pause 0이 맞다. root L2 확정과 같다 |
| L5 | `_power_event`가 `busy`가 아니면 곧바로 `_drain_power()`를 돌리고, 그동안 `pause_resume`은 `busy`로 막힌다(703). 맞음 |

### 1.3 R-1~R-4 — 반영

- **R-1:** 이름은 유지하고 docstring을 넓혔다(§2.4). 재시도 시작마다 `clear()`하는 것은 stop(372)과 같다.
- **R-2:** X8과 V행 "둘째 시도 다른 오류 ×2"가 있다. 값 셋과 행 둘의 차이는 기록 R-2다.
- **R-3:** §2.1 의사 코드가 `_close_sources()`를 재시도 밖·앞에, `_persist_backend_health()`를 성공 뒤 1회로 둔다. V-경계 2행과 변이 "`_close_sources`를 helper 안에"가 있다.
- **R-4:** RETRY-SPIN `impl/report.md`에 `cab4444c19f717d7`(40 node)와 "다섯 번 모두 40 passed"가 있다.

## 2. 발견

### S3-1 — 제어 lane 축에 빠진 두 경우: 재시도 중 복귀 알림, 재시도 중 창 닫기

**(a) 복귀 알림이 재시도 중에 옴(L6 제안)**

- **사실(main `42e23f4`):**
  - `_power_event("resume")`(528-540)는 이력 보류를 풀고 warning을 "절전 복귀 · 자동 녹음 재개 없음…"으로 바꾼 뒤 `_drain_power()`를 부른다.
  - `_pending_suspend`는 지우지 않는다. 그리고 `busy`라 `_drain_power()`는 곧바로 돌아온다(543).
  - 그래서 재시도 중 "절전 알림 → (OS 잠듦) → 복귀 알림" 순서면, 미뤄진 `power.suspend()`는 **깨어난 뒤** 재시도가 끝날 때 돈다.
  - `power.py` 머리 주석대로 Windows는 알림 뒤 ACK를 기다리지 않고 잠들 수 있다. 그래서 최대 120 s 재시도에서 L2·L3가 "잠들기 전 drain" 순서로 일어나는 일은 드물다.
- **영향(손실 없음):**
  - L2'(재시도가 PAUSED로 끝남): `False`, 표시 없음. L2와 같다.
  - L3'(포기 끝, RECORDING·`ack_pending`): 깨어난 뒤 `resume_required=True`와 단발 SUSPEND pause가 돈다.
    - 성공하면 시스템이 깨어 있는데 "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"가 보이고, warning은 "절전 복귀 …"다.
    - 자동 재개는 없다. 정책상 안전하지만 끝 상태가 L3와 달라 경우의 수에 없다.
- **고칠 것(제안):** X7에 L6을 더한다.
  - "재시도 중 절전 알림 → 재시도 중 복귀 알림 → 재시도 끝(PAUSED/포기) → 복귀 뒤 단발 SUSPEND"
  - 끝 상태(`resume_required`, indicator·warning 문구, 두 번째 pause 수)를 손 literal로 적는다.
  - UI 행(실제 창, `busy` 동안 `_power_event("suspend")`·`_power_event("resume")`)을 더한다.
  - 복귀 뒤 drain을 버릴지(예: 복귀 알림이 `_pending_suspend`를 지움)는 정책이다. `ui/main.py`를 바꾸지 않는 범위라면 지금 동작을 적고 고정하면 된다.

**(b) 재시도 중 창 닫기(L7 제안)**

- **사실:** `closeEvent`는 `busy`면 "현재 작업의 확인을 기다린 뒤 닫아주세요."를 두고 닫기를 거절한다(1772-1774).
  - 사용자 pause가 단발일 때는 이 거절이 최대 약 5 s였다. A1이면 재시도 상한(120 s + 마지막 시도)까지 는다.
  - `cancel_stop_retry()`의 UI 호출자가 0이라 사용자가 끊을 길도 없다.
- **고칠 것(제안):** X7에 L7(재시도 중 닫기 → 거절 문구, 재시도 끝난 뒤 닫기 성공)을 더한다.
  - 끝 상태를 적고, 필요하면 UI 행을 더한다.
  - 닫기가 재시도를 끊는 안은 §7-1("정지가 이어받는 안")과 같은 후속으로 적으면 된다.

## 3. 기록(심각도 없음)

- **R-1(상한 문구):** 첫 요약 16행은 "120초 + 5초"이고, §3.2는 "120초(+ 마지막 시도 5초 join) + 미뤄진 단발 SUSPEND pause 5초"(= 130초)다. 한쪽으로 맞추면 좋다.
- **R-2(X8·X2 값과 행):**
  - X8 값은 셋(`STORAGE_FAILED…`, `PAUSE_REQUIRES_RECORDING`, 다른 예외)인데 V행은 ×2다.
  - X2의 "다른 `RecordingError` / 다른 예외"도 V행 "첫 시도 다른 오류" 하나다.
  - 어느 값이 어느 행인지 적거나 행 수를 맞추면 좋다.
- **R-3(구현 주의):** 창·상한은 stop 고리처럼 **호출 때 모듈 전역으로** 읽어야 한다. 기본 인자 값(`def …(window=PAUSE_RETRY_WINDOW)`)으로 묶으면 ACK-02·WINDOW-02의 `monkeypatch.setattr(desktop, "PAUSE_RETRY_WINDOW", 0.0)`이 효과가 없다. 이를 지키는 변이(예: 기본 인자로 묶기)를 두면 좋다.
- **R-4("한 줄"):** ACK-02는 기존 `if action == "stop":` 옆에 `if action == "pause":` 갈래가 필요하다(2줄 안팎). WINDOW-02도 같은 모양이다. 뜻은 같고 표현만이다.
- **R-5(기존 동작, A1과 무관):** L3에서 단발 SUSPEND pause가 실패하면 `resume_required=True`가 RECORDING과 함께 남는다(power.py가 시도 전에 세움).
  - 그 뒤 사용자가 일시정지하면 `_show_capture_status`가 "Ⅱ 절전 일시정지"를 보인다.
  - 지금도 단발 SUSPEND 실패에서 같다. L3 실패 끝 상태에 `resume_required=True`를 손 literal로 적어 두면 좋다.

## 4. 운영

- **쓰기:** `build/def-desktop-pause-ack/review-p9-r2/report.md` 하나만 썼다. 제안·판정은 읽기만 했다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 판독용 임시 파일(main 사본 둘)은 지웠다.

## 설계 제안 r3 재확인(rcy-claude-p9, root 배정 r290, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1 — DEF-DESKTOP-PAUSE-ACK 제안 r3 재확인(rcy-claude-p9, root 배정 r290). 작성은 rcy-claude-p8, 대상은 `proposal-r3.md` `dd426b7be0dbf7f4`, 판정 `decisions-r3.json`. 검토자 판정이며 최종 승인이 아니다. 실행 0, main `1872e6c6` 코드 판독만 했다.
- **r2 지적 닫힘:**
  - **S3-1 (a) L6:** 흐름이 코드와 맞는다. `_power_event("resume")`이 `_pending_suspend`를 남기고, `busy`라 drain이 no-op이며, 미뤄진 `power.suspend()`는 깨어난 뒤에 돈다. 끝을 L6-P·L6-G로 나눴다. 지금 동작을 고정하는지 보는 민감도 확인 행도 있다.
  - **S3-1 (b) L7:** 닫기 거절 문구와 최대 약 130 s, 끊을 UI 없음, 후속 안이 들어왔다.
  - **R-1~R-5 반영:** 상한 130 s 통일, V행 13 = 값 1:1, 호출 때 전역으로 읽음과 그 변이, 2줄 안팎, L3 실패의 `resume_required=True`
- **남은 것(S3-1):** L3 성공·L6-G·L7 행의 "끝 상태"가 마지막 화면 값이 아니라 중간 값을 적는다. 손 literal로 고정할 최종 값은 다음과 같다.
  - **결과 칸:** 미뤄진 SUSPEND 작업의 `success`가 결과 칸(`operation_status`)을 `""`로 지운다. 그래서 "작업 실패: WRITER_ACK_PENDING …"은 끝에 남지 않는다.
  - **warning:** warning은 그 실패 문구로 남는다. 그래서 PAUSED·"Ⅱ 절전 일시정지"와 함께 보인다.
  - **L7:** 재시도가 성공으로 끝나면 warning에 "현재 작업의 확인을 기다린 뒤 닫아주세요."가 남는다.
  - 최종 값을 적고, 이 섞인 표시를 받을지 한 줄로 정해야 한다.

# DEF-DESKTOP-PAUSE-ACK 제안 r3 재확인(p9)

## 0. 입력과 기준

| 항목 | 값 |
| --- | --- |
| 제안 r3 | `proposal-r3.md` `dd426b7be0dbf7f4`(p8, 설계만) |
| 판정 | `decisions-r3.json`(L6·L7 행과 끝 상태) |
| 내 r2 | `review-p9-r2/report.md` `3417f774bde8be3b`(S3 1: (a)·(b), R-1~R-5) |
| 코드 | main `1872e6c6`. `ui/main.py`·`app/power.py`·`app/status.py`·`ui/tasks.py`는 `42e23f4`와 같다(그 사이 main 변경은 `schema.py` 등 4파일뿐) |

## 1. r2 지적별 확인

### 1.1 (a) L6 재시도 중 복귀 알림 — 닫힘

| 제안 서술 | 코드 대조 |
| --- | --- |
| 절전 알림: `_pending_suspend=True`, live STT 끔, warning "절전 알림 · 캡처와 저장 종료 확인 중입니다." | `ui/main.py` 531-534 맞음 |
| 복귀 알림: warning "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. 중단 구간은 복원되지 않습니다." | 535-539 맞음 |
| `_pending_suspend`를 지우지 않고, `busy`라 drain no-op | 528-545 맞음 |
| 끝에 미뤄진 `power.suspend()`가 돈다 | `success`·`failure` 끝의 `_drain_power()`(576·589) 맞음 |
| L6-P: `False`, 두 번째 pause 0, warning "절전 복귀 …" 그대로 | `power.py` 24-30, `paused(False)`는 표시를 바꾸지 않음(547-550) 맞음 |
| 민감도 확인: 복귀 알림이 `_pending_suspend`를 지우는 사본에서 L6-G가 실패 | 행이 지금 동작을 고정하는지 보는 장치로 적절하다 |

### 1.2 (b) L7 재시도 중 창 닫기 — 닫힘

- `closeEvent`(1767-1774)는 `busy`면 `event.ignore()`와 warning "현재 작업의 확인을 기다린 뒤 닫아주세요."다. 제안과 같다.
- 닫기 요청은 기억되지 않는다. 그래서 "재시도 뒤 다시 닫으면 정상 종료"가 맞다.
- 그동안 indicator는 "일시정지 요청 · 정지 중 · 종료 확인 대기"다(1665-1677, `status.py` 39-40).
- 최대 약 130 s, 끊을 UI 없음(`cancel_stop_retry` 호출자 0), 후속 §7-1과 함께 둔다는 서술이 맞다.

### 1.3 R-1~R-5 — 반영

- **R-1:** 요약·§3.2가 모두 약 130 s(120 + 5 + 5)다.
- **R-2:** V행 13이 X2 둘·X8 셋을 값마다 하나씩 가진다. 셈이 맞다.
- **R-3:** §2.3 "호출 때 모듈 전역으로 읽음"과 변이 "창·상한을 기본 인자로 묶음"(11번째)이 있다.
- **R-4:** §4 표가 `if action == "pause":` 갈래 2줄 안팎이다. §8·§5.2의 옛 표현은 기록 R-1이다.
- **R-5:** L3 실패 끝에 `resume_required=True`가 있다.

## 2. 발견

### S3-1 — L3 성공·L6-G·L7의 끝 상태가 최종 화면 값과 다르다

- **사실(main `1872e6c6` `ui/main.py`):**
  - `failure(code)`(578-589)는 `_announce("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")`를 부른다.
    - `_announce`(1424-1429)는 결과 칸(`operation_status`)에 늘 쓴다.
    - warning에도 쓰는데, 경고(`_alert_text`)가 떠 있으면 양보한다. "절전 복귀 …"는 `_alert`가 아니라 직접 쓴 글이라 덮인다.
  - 이어 `failure` 끝의 `_drain_power()`가 미뤄진 `power.suspend()`를 새 `operation`으로 시작한다.
  - 그 작업이 성공하면 `success`(567-576)가 먼저 `operation_status.setText("")`(C-O7 LT-B)를 하고, `paused(True)`가 indicator를 "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"로 둔다.
  - warning은 아무도 지우지 않는다.
- **그래서 최종 값(손 literal 후보):**

| 행 | indicator | 결과 칸 | warning | 상태 |
| --- | --- | --- | --- | --- |
| L3 성공·L6-G 성공 | "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다" | `""` | "작업 실패: WRITER_ACK_PENDING · 보존된 원본과 복구 정보를 확인하세요."(경고가 떠 있으면 그 경고) | PAUSED, `ack_pending` False, `resume_required` True |
| L3 실패·L6-G 실패 | "종료 확인 대기 · 일부 원본 보존" | "작업 실패: WRITER_ACK_PENDING · …" | 같은 문구 | RECORDING, `ack_pending` True, `resume_required` True |
| L6-P | 일시정지 문구 | `""` | "절전 복귀 · 자동 녹음 재개 없음. …" | PAUSED, `resume_required` False |
| L7, 재시도 성공 뒤 | 일시정지 문구 | `""` | "현재 작업의 확인을 기다린 뒤 닫아주세요."가 남음 | PAUSED |
| L7, 재시도 실패 뒤 | "종료 확인 대기 · 일부 원본 보존" | "작업 실패: …" | "작업 실패: …"(덮임) | RECORDING, `ack_pending` True |

- **제안 서술과의 차이:**
  - L6-G는 "먼저 `failure`가 … 결과 칸과 warning에 둔다 … 이어 … 성공하면 PAUSED"로 중간 값만 적었다. 이대로 UI 행을 쓰면 결과 칸 단언이 틀리거나, 중간 시점을 잡는 시험이 된다.
  - L3 성공도 같은 순서다.
  - L7은 재시도 끝의 warning을 적지 않았다.
- **고칠 것(제안):**
  - 다섯 행의 최종 값(indicator·결과 칸·warning·상태·`resume_required`)을 위 표처럼 손 literal로 적는다.
  - "PAUSED인데 warning은 '작업 실패'" 같은 섞인 표시를 지금 동작으로 받을지 한 줄 정한다. 바꾸려면 `ui/main.py` 변경이라 후속이다.

## 3. 기록(심각도 없음)

- **R-1(옛 표현):** 두 곳이 r2 표현 그대로다. §4와 §1a에 맞춘다.
  - §8 표: "ACK-02·WINDOW-02에 한 줄씩, UI 행 4" → 2줄 안팎, UI 행 7
  - §5.2 기존 고정: "(§4 한 줄)"
- **R-2(OS 종료·로그오프):** 재시도 중 Windows 종료·로그오프에서 닫기가 어떻게 되는지(`closeEvent`가 불리는지, 강제 종료인지)는 이 단위 밖이다.
  - stop 재시도(R3)에도 같은 질문이 있다.
  - 후속 §7-1과 함께 적어 두면 좋다.

## 4. 운영

- **쓰기:** `build/def-desktop-pause-ack/review-p9-r3/report.md` 하나만 썼다. 판독용 main 사본(TEMP)은 지웠다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0

## 설계 제안 r4 재확인(rcy-claude-p9, root 배정 r296, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — DEF-DESKTOP-PAUSE-ACK 제안 r4 재확인(rcy-claude-p9, root 배정 r296). 작성은 rcy-claude-p8, 대상은 `proposal-r4.md` `590dacfb9c468df9`, 판정 `decisions-r4.json`. 검토자 판정이며 최종 승인이 아니다. 실행 0, main `1872e6c6` 판독만 했다.
- **S3-1(r3) 닫힘:** §3.3이 L2·L3 성공·L3 실패·L6-P·L6-G 성공·L6-G 실패·L7-S·L7-F의 최종 화면 값(indicator·결과 칸·warning·상태)을 손 literal로 적는다. 여덟 행 모두 main 코드와 맞는다.
  - 결과 칸은 마지막 작업의 `success`가 `""`로 지운다.
  - warning은 아무도 지우지 않는다.
  - indicator는 `_show_capture_status`가 다시 계산한다.
- **섞인 표시:** 판정 r4대로 받아들였고, 후속 UI-STALE-WARNING(§7-1c)을 열었다.
- **UI 행:** 8행(L7을 S·F 둘로)이고, 최종 시점 기준(`not busy`와 `_pending_suspend` False)을 적었다.
- **기록 둘(R-1·R-2) 반영:** §5.2·§8 옛 표현 정리, OS 종료·로그오프는 §7-1b로 옮겼다.

# DEF-DESKTOP-PAUSE-ACK 제안 r4 재확인(p9)

## 1. §3.3 최종 값 대조(main `1872e6c6` `ui/main.py`·`app/status.py`·`app/power.py`)

- **쓰인 규칙(모두 맞음):**
  - `failure`(578-589)는 `_announce`로 결과 칸에 늘 쓰고, warning에는 `_alert_text`가 없을 때만 쓴다(1424-1429). 끝에 `_drain_power()`를 부른다.
  - `success`(567-576)는 결과 칸 `""` → `done` → `_update_controls` → `_drain_power()` 순서다.
  - warning을 지우는 코드는 없다.
  - indicator는 `pause_resume`의 `done`(715-718)과 `_tick`(1694)이 `_show_capture_status`(1649-1678)로 다시 그린다. `paused(True)`(547-550)는 절전 문구를 둔다.

| 행 | 대조 |
| --- | --- |
| L2 | 사용자 pause 성공 → 결과 칸 `""` → 미뤄진 `power.suspend()`가 PAUSED를 보고 `False`(power.py 24-30) → 다시 `""`. warning은 "절전 알림 …"이 남고, indicator는 PAUSED·`resume_required` False라 "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"(status.py 37-38). 맞음 |
| L3 성공 | 실패 안내(결과 칸·warning) → SUSPEND 작업 성공이 결과 칸만 `""`로 지운다. warning은 실패 문구. indicator는 절전 문구(1668-1675 조건 충족). `resume_required` True. 맞음 |
| L3 실패 | 두 번째 `failure`가 같은 문구를 다시 쓴다. indicator는 `ack_pending`이라 "종료 확인 대기 · 일부 원본 보존"(status.py 31-32). 맞음 |
| L6-P | "절전 복귀 …"(535-539)가 남고, 나머지는 L2와 같다. 맞음 |
| L6-G 성공·실패 | "절전 복귀 …"는 `_alert`가 아니라 직접 쓴 글이라 `_announce`가 덮는다. 그 뒤는 L3와 같다. 맞음 |
| L7-S | 닫기 거절 문구(1772-1774)가 남고, 결과 칸 `""`, 일시정지 문구, 창 열림(닫기 요청은 기억되지 않음). 맞음 |
| L7-F | 실패 문구가 닫기 거절 문구를 덮는다. 맞음 |

- **경고 예외("`_alert_text`가 떠 있으면 warning 칸은 그 경고"):** `_announce`의 양보 조건과 같다.

## 2. 나머지

- **§1b 변경표:** 실제 본문 변경(§3.3 새 절, UI 행 8, §5.2·§8 표현, §7-1b·1c)과 같다.
- **UI 행 8:** L1·L2·L3 성공·L3 실패·L6-P·L6-G 성공·L7-S·L7-F다. L6-G 실패는 L3 실패와 같은 최종 값이라 행을 따로 두지 않은 것이 일관된다.
- **최종 시점("`_spin(not busy)`와 `_pending_suspend` False"):**
  - `failure`·`success`가 같은 GUI 처리 안에서 `_drain_power()`로 다음 작업을 곧바로 시작한다. 그래서 두 조건이 함께 참인 때는 미뤄진 작업까지 끝난 뒤뿐이다. 중간 값을 단언할 틈이 없다.
- **기준 문구:** 머리의 "main `10820e2b`에서도 … bytes가 같다"는 새 main `1872e6c6`에서도 그대로다. 그 사이 main 변경은 `schema.py` 등 4파일뿐이다.

## 3. 운영

- **쓰기:** `build/def-desktop-pause-ack/review-p9-r4/report.md` 하나만 썼다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0

## 구현 비작성자 코드 검토 r1(root 하위 검토자, ACCEPTABLE S3 2, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1~§3 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(rr.py, ast_cmp.py), `mutants/RR-M1..M4.json`, `runs/`다. root 판정은 `build/def-desktop-pause-ack/decisions-r6.json`이다.

# DEF-DESKTOP-PAUSE-ACK 구현 비작성자 검토 r1(root 확인, D06, 구현 rcy-claude-pa, 설계 rcy-claude-p8, 최종 승인 아님)

## 0. 대상과 기준

- `impl/report.md` `be485452`, 설계 `proposal-r4.md` `590dacfb`, 판정 r1~r5, `impl/sha256.txt` 28행 OK. 후보 desktop.py `76d4e01e`, 새 시험 `6a3ddaed`·`f709cf62`, 기존 시험 `29bc00f8`, 사례 문서 `76241f8c`.
- 아래층: `5bf2dd2b`의 desktop.py `03f946a8`, stop 시험 `c9095f56`, capture_start `c33ffd9f`가 pA 기준과 같다. 후보를 `5bf2dd2b` 위에 그대로 얹을 수 있다.

## 1. 봉인

- 봉인 11:17:27Z(판정 r5 11:12:38Z 뒤), 첫 코드 mtime 53초 뒤, 사례 문서 앞 14,241 bytes가 봉인 해시 `125c0a42`와 같다(경계 `## 7.` 앞).
- 완전성: L1·L2·L3 성공·실패·L6-P·L6-G 성공·L7-S·F UI 8행(끝 상태 §3.3 손 literal과 같음), X8 V07~V09, helper 범위 `released == 1`·B01·B02·M08·M13, 단발 S01(SUSPEND)·S02(시작 실패 정리)·S03(resume). 빠진 것: L4·L5, L6-G 실패, X3 "진전 뒤 정체"(S3-2).

## 2. 제품 diff

- stop 고리를 `_retry_writer_ack`로 옮겼고 순서는 같다. 차이 (a) AD-5 `note_stop_retry(deadline)`이 `try` 안(더 보수적), 차이 (b) N-2 stop 창·상한을 `stop()` 호출 때 한 번 읽음(재시도 중 전역을 바꾸는 코드·시험 없음). stop 40 node LF·CRLF 통과, `test_r3f_3b`도 helper로 통과.
- pause는 `reason == "PAUSE"`일 때만 helper가 `recording.pause(reason="PAUSE")` 한 호출을 감싼다. `_close_sources()`는 재시도 밖, `_persist_backend_health()`는 성공 뒤 한 번. SUSPEND와 `_open_sources` 정리는 단발.
- `PAUSE_RETRY_WINDOW = 65.0`, `PAUSE_RETRY_CAP = 120.0`(stop과 같은 값), 간격 0.5와 진전 기준은 공용. UI·status·power·recording 변경 0(새 사용자 문구 0). 녹음 경로 독립(셈한 손실 불변, L1이 실제 Library로 bytes 일치 확인).

## 3. 시험

- oracle은 손 literal(상수는 literal로 patch, 제품 상수 import 없음). ACK-02·WINDOW-02는 pause 갈래 두 개를 빼면 `5bf2dd2b`와 AST가 같고 assert 59 = 59.
- BASE 열 재실행 PASS 11 / FAIL 19(봉인 §5와 같음).

| 변이 | 결과 |
|---|---|
| DPA-M02·M09·M14·M15(작성자, 직접 재실행) | 모두 KILLED |
| RR-M2 stop이 pause 상수를 읽음 | KILLED 16/40 |
| RR-M3 이후 시도 오류를 성공으로 삼킴 | KILLED 3/5 |
| RR-M1 pause 기본값 65/120 → 15/30 | **SURVIVED** |
| RR-M4 helper 시작의 `_stop_cancel.clear()` 제거 | SURVIVED(stop에서 물려받은 공백) |

## 4. 재실행(5bf2dd2b + 후보 5파일, 출처 단언, 약 4.5분)

| 실행 | 결과 |
|---|---|
| LF 새 시험 둘 + stop_retry + desktop_independent + capture_start_ui + r3f_3b | 593 passed |
| LF blocked_reason ui·flow `-k G07-FIX1` | 60 passed |
| CRLF 새 시험 둘 + stop 40 | 70 passed |
| BASE 제품 + 새 시험 | 19 failed / 11 passed |
| ruff | 통과 |

## 5. 발견

- **S3-1:** pause 기본 창·상한 값을 고정하는 행이 없다(RR-M1 생존). 손 literal 한 줄 `(PAUSE_RETRY_WINDOW, PAUSE_RETRY_CAP, STOP_RETRY_MIN_INTERVAL) == (65.0, 120.0, 0.5)` 또는 상수를 patch하지 않는 V행. stop 상수도 R3 이래 같은 공백.
- **S3-2:** 봉인 X7이 L4·L5를 근거 없이 뺐다. 추록에 L4(알림 없는 실제 절전: 자동 검증 대상 아님), L5(이미 미뤄진 절전: 경로 불변, busy가 막음), L6-G 실패, X3 "진전 뒤 정체"(공용 helper라 stop V24·M01이 덮음)를 한 줄씩. 기대 변경 0.
- 기록: N-1 stale cancel 해제 행 없음(제품 호출자 0), N-2 창·상한 읽는 때 변화, N-3 L1 실시간 여유 2 s, N-4 실장비 미검증.

## 구현 r2 비작성자 재확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(r1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(rr2.py, ast_r1_r2.py, commit_gate.py), `mutants/`(RR-M1, RR-M4, RR-S1, RR-S2), `runs/`다. root 판정은 `build/def-desktop-pause-ack/decisions-r7.json`이다.

# DEF-DESKTOP-PAUSE-ACK 구현 r2 재확인(D06, 구현 rcy-claude-pa, 최종 승인 아님)

- 입력: `impl/r2/report.md` `787febbd`, `impl/r2/sha256.txt` 28행 OK, 판정 r6.
- **S3-1 닫힘:** 새 행 DPA-C01이 `(PAUSE_RETRY_WINDOW, PAUSE_RETRY_CAP, STOP_RETRY_MIN_INTERVAL, STOP_RETRY_WINDOW, STOP_RETRY_CAP) == (65.0, 120.0, 0.5, 65.0, 120.0)`을 patch 없이 손 literal로 고정(V행 patch는 `MonkeyPatch.context` 안). 변이 RR-M1(pause 15/30), RR-S1(stop 창 60), RR-S2(stop 상한 90·간격 0.25) 모두 C01에서 KILLED, RR-M4(취소 해제 제거)는 새 행 V17에서 KILLED(r1 기록 N-1도 닫힘).
- **S3-2 닫힘:** 추록 AD-8~AD-11(L4, L5, L6-G 실패, X3) 기대 변경 0. r1 문서 15,077 bytes가 r2 앞부분과 같고 봉인 앞부분 해시 `125c0a42` 그대로.
- **r1 대비:** desktop.py `76d4e01e`·`test_capture_start_ui.py` `29bc00f8`·`test_pause_retry_ui.py` `f709cf62` 바이트 같음(제품 변경 0). 통합 시험 `6a3ddaed` → `2c247f58`은 r2 추가 4건(`VCase.stale_cancel` 기본 False, DPA-V17, `event.flag = case.stale_cancel`, `test_c01`)을 빼면 AST 같음, assert 40 → 41(r1 assert 모두 유지). 사례 문서 `76241f8c` → `352a0061`(§8 덧붙임만).
- **재실행**(5bf2dd2b + r2 후보 5파일, 기준·후보 sha 단언, 출처 단언, 단일 모듈, 매 실행 전 commit free 4.2~4.5 GB):

| 실행 | 결과 |
|---|---|
| test_desktop_pause_retry.py LF | 24 passed(22 + C01 + V17) |
| test_pause_retry_ui.py LF | 8 passed |
| test_desktop_stop_retry.py LF | 40 passed |
| 변이 4개(각 1 node) | 4/4 KILLED |

- 기록(심각도 없음) N-r2: L4 줄의 "포기면 L3 실패와 같다"는 상태(RECORDING, ack_pending)에만 맞다 — 알림이 없으면 `resume_required`는 False(L3 실패는 True). 기대 영향 없음.
- 쓰기는 `review-root-impl-r2/` 안뿐, `.git/index.lock` 없음.
