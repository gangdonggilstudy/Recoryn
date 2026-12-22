REPRODUCED — OBS-1: `operation()`이 Task를 만들기 전에 부르는 `_update_controls()`에서 저장소 읽기가 한 번만 실패해도 `busy`가 영구히 True로 남는다. 녹음 중 정지, 창 닫기, 절전 처리가 모두 막히고, 원인이 사라져도 풀리지 않는다. 주입 2행과 주입 없는 실제 `.tmp-` 잔여 2행이 BASE, fb6c500, PRIV-QTIMER-S3 후보 사본 모두에서 재현됐다(실행 10/10). 등급 제안은 S2(상한 S1 검토)다.

# GS-P01-OBS1-REPRO-COMPLETE 보고

## 0. 기준·작성·방법

- **배정:** root r7. 이어받은 증거는 root 하위 에이전트가 한도로 중단되기 전에 남긴 `test_obs1_busy_stuck.py`(probe, repo 시험 아님), `run.sh`, `probe-base-stop.json`·`probe-base-close.json`, `junit-base-*.xml`, `run-base-*.log`, `tree/`다. 이 파일들은 고치지 않았다.
- **작성:** rcy-claude-p8(w5:p8, Claude). 제품 변경은 0이다.
- **하위 에이전트 1개(D07, 이 세션의 일부):** 정적 인과·현실성 분석을 맡겼다(`analysis/static-chain.md`, 실행 0). 아래 file:line 중 핵심은 이 세션이 직접 원문으로 확인했다(§7).
- **기준 사본:**
  - `tree/`: 이어받은 사본. `main.py`·`library.py` 내용(LF 환산)이 cf1e561 = fb6c500와 같다(`194d6ae9…`, `9f1e625c…`). cf1e561과 fb6c500 사이에 src 변경은 0이다(`git diff --stat`).
  - `tree-fb6c500/`: 새로 만든 `git archive fb6c500` 사본. `core.autocrlf=true`라 CRLF다.
  - `tree-qtimer/`: `tree-fb6c500/`에 PRIV-QTIMER-S3 후보 `main.py`(LF 69012 B, `47dc60f4…`)를 얹은 사본.
- **실행:** `run2.sh`(이어받은 `run.sh`와 같은 구조, scratchpad 경로만 이 세션 것). 한 번에 pytest 1개, 노드 단위만 돌렸다. 시작 전 여유 메모리는 19.3~22.0 GB였다(각 `run-*.log` 첫 줄). 이어받은 2회는 6.29·6.57 GB였다. 첫 `fb-real-idle` 시도는 시험 경로를 `/d/…` 형식으로 줘서 "no tests ran"(exit 4)이었고, 같은 log 파일이 바로 다음의 정상 실행으로 덮어써졌다. 제품 결과로 세지 않는다.

## 1. 결과 요약(실행 10회 모두 단언 FAIL = 결함 재현, 직접 확인)

| 행 | 사본 | 주입 | 직후 busy | 마지막 관측 | 시험 구조로 busy를 푼 뒤 |
|---|---|---|---|---|---|
| Q6-STOP | tree(이어받음) / fb6c500 / qtimer | `get_session` 1회 DHU(operation:460에서만 발화) | True, tasks 0, pool 0 | 정지 재클릭·Ctrl+. 무반응, 닫기 → "현재 작업의 확인을 기다린 뒤 닫아주세요.", tick·suspend 뒤에도 busy True. **녹음은 계속 수락**(frames 48→192), state RECORDING, mode ACTIVE | FINALIZED, 192 frames 영속(세 사본 같음) |
| Q6-CLOSE | tree / fb6c500 / qtimer | 같은 주입, closeEvent의 operation:460 | True, `_closing_requested` True, central 비활성, stop 비활성 | 정지·Ctrl+.·재닫기 무반응, 녹음 계속 수락(192). 표시는 "● REC · 녹음 중" | FINALIZED, 192 |
| REAL-IDLE | fb6c500 / qtimer | **없음.** 녹음을 마친 창 + 실제 `deletion-journal/.tmp-obs1` | True | 잔여를 지워 읽기가 FINALIZED로 회복된 뒤에도 닫기 불가(busy 경고) | FINALIZED, 48 |
| REAL-REC | fb6c500 / qtimer | **없음.** 녹음 중 + 실제 `.tmp-obs1` | True | 정지 클릭이 고착, 표시는 "정지 중 · 종료 확인 대기". 잔여가 있는 동안 writer도 실패(`storage_failed` True, accepting False). 잔여를 지운 뒤에도 정지·닫기 불가 | **INTERRUPTED, 영속 frames 0**(§4) |

- 주입 행의 `fired`는 모두 `['_update_controls<-operation:460']`이다. 예외 경로(probe가 기록한 traceback)는 다음과 같다.
  - 정지: `ui/main.py:598:stop_recording > 460:operation > 489:_update_controls`(excepthook)
  - 닫기: `1498:closeEvent > 460 > 489`(`QMainWindow::closeEvent` override 예외가 직접 호출자에게 전파)
  - 실제 잔여: `… > storage/library.py:1286:get_session > 1137:_live`
- **PRIV-QTIMER-S3 후보는 결과를 바꾸지 않는다.** 네 행 모두 BASE와 같은 관측이다. 후보는 success·failure·closed만 보호하고 operation 앞단(459~461)과 `_update_controls`는 바꾸지 않는다. 정적 분석 예측과도 일치한다.

## 2. 인과 사슬(file:line, fb6c500 `src/recoryn/ui/main.py`, 직접 확인)

1. `operation()` 457~458행: `if self.busy: return`. 459행: `self.busy = True`. **460행: `self._update_controls()`.** 461행 이후에야 `Task(action)` 생성, signal 연결, `pool.start`가 온다.
2. `_update_controls()` 486~489행: `self.recorder.session_id`가 있으면 `self.library.get_session(...)`을 GUI thread에서 부른다. 예외 처리는 없다.
3. `storage/library.py` 1284~1286행: `get_session` → `_live`. 1133~1137행: `_writer_intent`의 `ValueError·OSError·sqlite3.Error`는 모두 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`가 된다. journal에 `.tmp-` 이름이 있으면 1054~1058행이 "Incomplete deletion intent"(ValueError)를 내고, 이것도 같은 DHU가 된다.
4. 예외가 460에서 나면 Task가 없다. busy를 False로 되돌리는 곳은 Task의 `success`·`failure` callback뿐이라(분석: 466·474) **영구 고착**이 된다. 시간 제한이나 재시도 경로는 없다.
5. 고착 뒤에는 이렇게 막힌다.
   - **정지** `stop_recording` 582~598행: 583행은 `stop_button.isEnabled()`만 본다. 버튼은 460 예외가 `setEnabled` 줄(493~502)보다 먼저 나서 활성인 채로 남는다. 596~597행이 `_capture_request = "STOPPING"`과 상태 표시를 먼저 하고, 598행 `operation`은 busy라서 return한다. 그래서 **"정지 중 · 종료 확인 대기" 표시가 남는데 실제 캡처는 ACTIVE로 계속 수락한다**(STOP 관측).
   - **닫기** `closeEvent` 1460~1498행: busy이면 1464~1467에서 경고만 띄우고 끝난다. 처음 닫기에서 고착이 생기면, 1469 `_closing_requested=True`와 history·policy 닫기, central 비활성이 **예외 전에** 실행된다. 그 결과 UI 전체가 잠기고 `closed`·`shutdown`(`recorder.close`)은 실행되지 않는다.
   - **절전** `_power_event`(419~)는 경고를 쓰고 `_pending_suspend=True`만 세운다. `_drain_power` 443행이 `self.busy`로 return하므로 `power.suspend`가 실행되지 않는다(STOP 관측: 절전 뒤에도 ACTIVE·수락).
   - 그 밖의 operation 호출 12곳(분석: 452·532·566·580·598·853·903·980·996·1025·1252·1498)은 모두 조용히 return한다.
6. 녹음이 끝난 창에서도 이 경로는 열려 있다. `recorder.session_id`가 정지·닫기 뒤에도 남기 때문이다(분석: `app/desktop.py:105-107`). 그래서 녹음을 한 번 한 창의 이후 모든 operation이 저장소 읽기에 걸린다(REAL-IDLE).

## 3. 주입의 현실성

- **실제 경로로 재현했다.** REAL-IDLE과 REAL-REC는 주입 없이 실제 저장소 상태(`deletion-journal/.tmp-` 잔여)만으로, 같은 `operation:460 → _update_controls:489 → get_session:1286 → _live:1137` 사슬을 밟았다. 주입 행은 그 실패를 1회로 한정한 형태이고 예외 값(DHU)도 같다.
- **현실 원인(분석, 일부는 직접 확인):**
  1. **저장 위치의 I/O·권한 오류(OSError → DHU):** journal 목록, 경로 검사, version 읽기. 예: 이동식·네트워크 위치가 끊기거나, 백신·백업 도구가 파일을 잠근 경우. 설계상 네트워크·동기화 폴더는 지원 전 활성 위치로 허용하지 않는다(`architecture-v1.md` 저장 절). 그래도 로컬 디스크의 일시적 잠금이나 권한 오류는 남는다.
  2. **`library.sqlite` 외부 잠금이나 I/O 오류:** 연결 timeout은 5초다(`library.py:284`, 직접 확인). GUI thread가 최대 5초 멈춘 뒤 DHU 또는 `sqlite3.OperationalError`가 난다. 실험의 "1회 일시 실패"와 가장 가까운 모양이다.
  3. **journal의 `.tmp-` 잔여:** 현재 제품은 intent를 root 쪽 staging에 쓴 뒤 journal로 `os.replace`한다(3684~3690, 직접 확인). 그래서 현재 빌드는 journal 안에 `.tmp-`를 남기지 않는다. 그러나 494342a 이전 빌드는 `atomic_json`으로 journal에 직접 썼다(`git show 494342a~1` 2758, 직접 확인). 그 시기에 중단되면 잔여가 남을 수 있고, 기동 정리는 없다(분석). 다만 기동 때 이미 잔여가 있으면 녹음 시작 자체가 실패해서 `recording`이 생기지 않는다(분석: `recording.py:112`). 녹음 중이나 녹음 뒤에 잔여가 새로 생기는 것은 외부 도구, 수동 복원 같은 외부 원인뿐이다.
- 같은 프로세스 안의 journal 쓰기 도중 관측은 mutex와 원자 rename 때문에 불가능하다(분석). 그러므로 "일시적" 원인은 OS나 외부 요인이다. **빈도는 측정하지 않았다.** Windows 실장비, 실제 백신·잠금 재현은 미실행이다.

## 4. 녹음 영향

- **고착 자체(주입 1회):** 캡처는 계속 수락하고 저장된다. 시험 구조로 busy를 풀면 FINALIZED·192 frames가 영속됐다. 그러나 사용자는 **정지할 수 없다**(녹음이 무기한 이어지고 디스크를 계속 쓴다). 닫기도 막히고, 절전 시 캡처 정지·확인이 실행되지 않으며, 표시는 "정지 중"으로 사실과 다르다. 빠져나갈 수단은 프로세스 강제 종료뿐이고, 그러면 세션은 기동 복구 경로로 넘어간다(강제 종료 뒤 복구는 이번에 실행하지 않음).
- **실제 잔여가 녹음 중에 생긴 경우(REAL-REC):** OBS-1과 별개로 writer도 같은 삭제 이력 검사에서 실패했다(`storage_failed` True, accepting False). 결과는 INTERRUPTED이고 catalog chunk 0이었다. 이는 U2 쪽 GS02·U2P-R-05 계열(일시적 삭제 검증 불확실이 녹음을 멈춤)의 BASE 동작이며 OBS-1의 원인이 아니다. OBS-1은 여기에 "원인이 사라진 뒤에도 정지·닫기 불가"를 더한다. staging에 PCM이 남았는지는 확인하지 않았다.
- 원본 데이터 손상이나 무동의 전송은 관측되지 않았다.

## 5. 등급 제안

**S2를 제안한다. root가 S1 상향을 검토하기를 권한다.**

- **S2 근거:**
  - 촉발에 비정상 저장소 상태(I/O·잠금·외부 잔여)가 필요하다.
  - 주입 사례에서 원본은 계속 저장됐고 손상·유실이 관측되지 않았다.
  - 프로세스 강제 종료와 기존 기동 복구라는 우회가 있다.
- **S1로 볼 근거:**
  - 핵심 기능(녹음 정지·종료·절전 처리)이 막힌다.
  - 원인이 사라져도 세션 안에서 회복되지 않는다(REAL-IDLE·REAL-REC의 heal 뒤 관측).
  - "정지 중" 오표시로 사용자가 정지됐다고 믿을 수 있다. 품질 체계의 S1 정의("복구 불가·핵심 기능 실패")에 걸친다.
- 어느 쪽이든 GS-P01 안에서 우선 처리할 항목이다. 현장 빈도 근거(백신 잠금 등)가 확인되면 S1로 올리기를 권한다.

## 6. 최소 수정 방향(제안만, 제품 미변경)

1. **operation 순서(필수):** `_update_controls()`를 Task 생성·`pool.start` 뒤로 옮기거나, 시작부 실패를 잡더라도 Task는 반드시 시작하게 한다. 정지 Task가 시작만 되면 `desktop.stop`이 `_close_sources()`를 저장소 읽기보다 먼저 실행하므로, 장애가 지속돼도 장치 캡처는 멈춘다(`app/desktop.py:336~339`, 직접 확인).
2. **`_update_controls`의 안전한 read model:** 저장소 읽기가 실패하면 상태를 "알 수 없음"으로 둔다. 정지·일시정지는 활성(fail-open, 정지를 막지 않음), 녹음 시작·장치는 비활성(fail-closed)으로 둔다. 가능하면 recorder 메모리 상태를 쓴다. 이렇게 하면 같은 원인의 다른 예외 지점(469·479·755·1185 등, 분석)과 5초 GUI 정지도 함께 줄어든다. R2-O2(선택 slot)와 같은 계약이다.
3. **closeEvent 순서:** `_closing_requested`, central 비활성, history·policy 닫기(1469~1479)를 Task 시작 뒤로 옮기거나 실패하면 되돌린다.
4. **절전:** `_drain_power`가 `_update_controls` 실패와 무관하게 실행되게 한다.
5. **회귀 시험:** 이 probe의 네 행을 tests/ui의 정식 행으로 옮긴다. 후보 기대는 "busy 고착 0, 정지 Task 시작, 닫기 완료, 절전 처리". 변이는 `_update_controls`를 operation 앞으로 되돌리기, try/finally만 두기(장애 지속 시 정지 불가) 등이다. 경우의 수 문서(case-space)가 필요하다.
6. **직렬 관계:** PRIV-QTIMER-S3(같은 `operation`의 success·failure) → GS-P01(OBS-1 + R2-O1 + R2-O2) 순서다. `tasks.py` SAFE_CODES(R2-O1)와 함께 정한다. 지속 장애 때 `desktop.close`가 DHU를 다시 던져 닫기 Task가 실패하는 경로(분석: `desktop.py:364~372`)는 별도 위험으로 기록한다.

## 7. 직접 확인한 것과 분석에만 근거한 것

**직접 확인(이 세션):**
- 실행 8회의 log·junit·probe JSON과, 이어받은 2회의 log·probe
- `main.py` 454~462·486~495·582~598·1460~1498행, `_drain_power` 442~453행
- `library.py` 1131~1138·1284~1290·1052~1060·3640~3644·3684~3691행과 timeout=5
- `desktop.py` 336~342행
- `git show 494342a~1` journal 직접 쓰기
- 사본 hash와 cf1e561→fb6c500 src diff 0

**분석(`analysis/static-chain.md`)에만 근거:**
- operation 호출 12곳 목록
- success·failure의 busy 복구 행(466·474)
- `desktop.py:105-107`·364~372
- `recording.py:112`·867
- 기동 정리 없음(813, `deletion_history.py:158-159`)
- 2차 경로(469·479)
- G1~G10 실패 조건 표

**미검증:**
- 실제 GUI 클릭에서 excepthook 출력 방식(probe는 `sys.excepthook`을 가로챘다)
- 창 모드 패키지에서 stderr 유무
- 강제 종료 뒤 기동 복구 결과
- REAL-REC staging PCM 잔존
- Windows 실장비, 백신 잠금 재현과 빈도

## 8. 산출물과 자기 점검

모두 `build/gs-p01-obs1/` 아래에 있다.
- 이 보고서
- `run2.sh`
- 실행 8회의 `run-*.log`·`junit-*.xml`·`probe-*.json`: fb-stop, fb-close, fb-real-idle, fb-real-rec, qt-stop, qt-close, qt-real-idle, qt-real-rec
- `tree-fb6c500/`, `tree-qtimer/`
- `analysis/static-chain.md`(하위 에이전트)

이어받은 파일은 수정하지 않았다. `tree-fb6c500/`과 `tree-qtimer/`은 root 운영 공지(끝난 사본 tree 삭제)에 따라 나중에 **삭제했다.** 다시 만드는 방법: `git archive fb6c500`, 그리고 그 위에 `build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py`(LF `47dc60f4…`)를 얹는다. 실행 log·junit·probe JSON은 남아 있다. 이어받은 `tree/`는 root 하위 에이전트가 만든 것이라 남겨 두었다. 실행 pytest 임시 폴더는 이 세션 scratchpad의 `obs1/bt-*`에 있으며 아래에서 정리한다. 공유 src/tests/docs, 후보 원본, 배정표, Git, 메모리는 수정하지 않았다. 동시 시험 프로세스는 1개, 하위 에이전트는 1개였다. 이 보고는 최종 승인이 아니다.
