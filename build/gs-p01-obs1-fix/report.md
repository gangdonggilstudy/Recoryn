**REVIEW_READY — GS-P01-OBS1-FIX(S1) / 작성자 게이트를 모두 통과했다. operation 시작부 busy 고착을 없애고 컨트롤에 안전한 read model을 적용했다. 회귀 10행은 BASE에서 FAIL하고 후보에서 PASS하며(LF·CRLF), 변이 8/8 KILLED, ruff·format·mypy PASS, 관련 기존 25 모듈은 LF·CRLF 각 3287개 PASS다. 남은 것은 `test_basis_a11y_ui`(1254) HEAVY 요청과 비작성자 검토다. 자기 최종 승인 0.**

- **배정:** root r8. 판정 `build/gs-p01-obs1/severity-decision.json`(OBS-1 = S1). 작성자는 rcy-claude-p8(w5:p8, Claude)이다. 비작성자 검토는 다른 세션이 한다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다.
- **BASE:** PRIV-QTIMER-S3 공개 후보 `4d7b29756915d7a9b3be243be53d34a90f6e2546`(parent fb6c500). `git archive`로 받은 LF 사본(`base-lf/`)과 CRLF 사본(`base-crlf/`)을 썼다. BASE `main.py` LF `47dc60f4…`. QTIMER가 main에 들어가면 그 main으로 다시 맞춘다.
- **D07:** 하위 에이전트 1개가 관련 모듈 LF·CRLF 회귀 실행을 맡았다(순차, 1 프로세스). 결과는 `runs/regression-summary.md`이고, junit 집계로 직접 확인했다. 구현, 시험, 변이, 정적 검사, 안정성 확인은 이 세션이 직접 했다.

## 1. 후보(정확 3파일, 모두 LF)

| 파일 | bytes | SHA256 | 내용 |
|---|---:|---|---|
| `src/recoryn/ui/main.py` | 70143 | `a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368` | BASE 대비 +42/−16. `operation()`과 `_update_controls()`, 새 helper `_recording_live()`만 |
| `tests/ui/test_operation_busy_ui.py`(신규) | 16593 | `e7283087a7405ddcaf39a4aced5f26f3bef6e653d716b15e79d31d42743a0681` | OB-01~07, RM-01~03, 10행 |
| `docs/testing/gs-p01-obs1-cases.md`(신규) | 15722 | `72ce1eb301bc3c6ae19a25f1ffe1faa3594f58d19b876509a17ea8215cc10770` | `case-space.md`와 같은 bytes |

제품 편집은 `work/apply_fix.py`(`e947dedd…`)가 BASE에 정확히 1회 치환을 2건 단언하며 적용했다. diff는 `work/main.diff`(초기 적용분 기록)에 있다.

## 2. 수정 내용

1. **원칙 ①(busy 고착 금지):**
   - `operation()`에서 `busy = True` 뒤 Task 생성을 try로 감쌌다. 실패하면 busy를 False로 되돌리고 예외를 다시 던진다.
   - signal 연결과 `pool.start`도 try로 감쌌다. 실패하면 `_tasks`에서 빼고 busy를 되돌린 뒤 다시 던진다.
   - `_update_controls()`는 Task가 시작된 **뒤에** 부른다. 그래서 컨트롤 갱신이 어떤 이유로 실패해도 이미 시작된 Task의 success·failure가 busy를 푼다.
2. **원칙 ②(안전한 read model):** 새 `_recording_live() -> bool | None`.
   - recorder 메모리 사실 우선: control_mode가 STARTING·ACTIVE·PAUSED이면 True, ENDED이면 False이고 저장소를 읽지 않는다.
   - 그 밖의 모드(STOPPING·START_FAILED 등)에서만 `get_session`을 읽는다. `KeyError·ValueError 계열·OSError·sqlite3.Error`이면 None(알 수 없음)이다.
   - `_update_controls()`: 비활성이 확실할 때만 녹음 시작·장치 선택·새로고침을 열고, 활성이거나 알 수 없으면 정지·일시정지를 연다(fail-open). 시작·장치는 닫는다(fail-closed).
3. **원칙 ③:** 녹음·저장 경로(`app/`, `storage/`)와 그 밖의 `main.py`는 바꾸지 않았다.

## 3. 작성자 게이트(근거는 `runs/`)

| 게이트 | 결과 |
|---|---|
| 경우의 수를 코드보다 먼저 작성 | `case-space.md` r1(9행, 변이 X1~X7)을 먼저 썼다. 코드 뒤 변경 두 가지를 문서에 그대로 적었다. ① 복합 변이 X2를 단일 지점 X2·X8로 나눔. ② X8이 SURVIVED여서 OB-07을 더함(§3·§7) |
| BASE FAIL → 수정 PASS | BASE+최종 시험 10/10 FAIL, 모두 목표 단언(`runs/base-lf-new.*`). 후보 LF 10/10 PASS(`final-lf-new`), CRLF 10/10 PASS(`final-crlf-new`) |
| Q6-STOP·Q6-CLOSE·REAL-IDLE·REAL-REC 형태 포함 | OB-01·OB-02(1회 일시 읽기 실패), OB-04(녹음 뒤 실제 `.tmp-` 잔여 → 닫기, 치유 뒤 완료), OB-05(녹음 중 실제 잔여 → 정지, 알 수 없음 컨트롤, 치유 뒤 닫기 완료). 절전(OB-03)과 시작 전 예외(OB-06·07)를 더했다 |
| 결정성 | fake source, 멈춘 창 타이머, 술어 대기(상한 15초). 최종판 모듈 5회 50/50, OB-05 LF·CRLF 동시 부하 각 10회 20/20 PASS(§4 주의) |
| 결함 facet마다 변이 1개 이상 KILLED | 8/8 KILLED(X1~X8), 모두 목표 단언, 복원 hash가 후보와 같다(`runs/mut-*`, `work/mutants.py` `f4a324b3…`) |
| ruff check·format·mypy | ruff check PASS, format --check "2 files already formatted", mypy(`src/recoryn scripts packaging`) 100 files 오류 0(`runs/static.log`) |
| LF·CRLF 관련 모듈 | `tests/ui` 20 + `tests/integration`(ai_independent, deletion_history_authority, desktop_independent, resource_policy, selection_version_cas) 5 = 기존 25 모듈, LF·CRLF 각 3287개 FAIL·ERROR·SKIP 0(junit 직접 집계). 새 모듈 포함 26 모듈 3296개 중 실패 1은 이전 판 OB-05의 대기 상한(§4) |
| 1000개 이상 모듈 | **HEAVY 요청:** `tests/ui/test_basis_a11y_ui.py`(수집 1254)의 LF·CRLF 실행. 이 모듈은 MainWindow 전반을 다루므로 공개 전에 필요하다. 전체 suite, coverage, 정확 tree QA도 root가 정한다 |

## 4. 주의·범위 밖 관측

1. **OB-05의 이전 판 실패 2건(해결, 원인 미확정).**
   - 대기 상한 5초 판에서 동시 실행 부하 아래 치유 뒤 닫기 대기가 2회 실패했다(`runs/mut-normal` 당시, 회귀 `runs/crlf-operation_busy_ui`).
   - 진단 probe 5회에서는 닫기가 0.12~0.14초에 끝났다(`runs/probe-ob05.json`). 최종판(15초, 실패 시 `seen()` 상태 출력)으로는 부하 아래 25회 이상 모두 PASS다.
   - 두 실패가 느린 shutdown이었는지 거부된 shutdown이었는지는 당시 진단이 없어 확정하지 못했다. 다시 실패하면 `seen()`이 구별 근거를 남긴다.
2. **동작 변화(의도).**
   - 메모리 우선 규칙 때문에 메모리가 ACTIVE·PAUSED인데 DB가 RECORDING·PAUSED가 아닌 드문 경우, BASE와 달리 정지가 열린다. 정지는 열어 둔다는 원칙에 따른 것이다. 기존 25 모듈에는 이를 단언하는 행이 없었고 모두 PASS였다.
   - 알 수 없음 상태에서는 새 안내 문구를 추가하지 않았다. 녹음 시작은 다음 컨트롤 갱신 때까지 닫혀 있다.
3. **범위 밖(원칙 ③):**
   - 녹음 중 `.tmp-` 잔여로 writer가 실패하는 것(`storage_failed`, INTERRUPTED; U2 GS02·U2P-R-05 계열)
   - 잔여가 지속되는 동안 `desktop.close`가 DHU를 다시 던져 닫기 Task가 실패하는 것. 이번 수정 뒤에는 busy가 남지 않고 치유 뒤 다시 닫힌다(OB-04).
   - closeEvent가 operation 전에 세우는 `_closing_requested`·central 비활성
   - `_tick`이 컨트롤을 갱신하지 않는 것
4. **GS-P01b와의 관계.**
   - 같은 read model이 `_session_selected` → `_update_controls`(R2-O2의 :755 지점)의 예외도 없앤다. 다만 `_tick`의 `ai_bridge.tick` → `content.load` 경로와 R2-O1(작업 실패 문구가 장치 경고를 덮음), `capture_health` 지점은 그대로다. GS-P01b에서 다룬다.
   - 이 단위의 `operation()` 변경과 R2-O1 수정은 같은 함수라 직렬이다.

## 5. 산출물(`build/gs-p01-obs1-fix/`)

- `candidate/`: 3파일, §1
- `case-space.md`: 사례 문서 원본. `candidate/docs/testing/gs-p01-obs1-cases.md`와 같은 bytes
- `work/`: `apply_fix.py`, `mutants.py`, `run.sh`(`cd9b0ecd…`), `probe_ob05.py`, `main.diff`
- `runs/`: 모든 실행의 log·junit, `static.log`, `probe-ob05.json`, `regression-summary.md`(하위 에이전트)
- 참고: 폴더 바로 아래의 `runs$LABEL.xml`(23040 B)은 초기 실행기의 junit 경로 역슬래시 처리 오류로 생긴 파일이다. 내용은 첫 BASE 실행(초기판 시험, 10 tests / 9 failures / 1 error, 03:07:13)이다. 고친 실행기 기록과 섞이지 않도록 지우지 않고 그대로 둔다
- `base-lf/`, `base-crlf/`, `run/`(base-lf, fix-lf, fix-crlf, mut-lf, 약 100 MB)은 **삭제했다.** root 운영 공지(커밋 메모리, 끝난 사본 tree는 증거만 남기고 삭제)에 따른 것이다. pytest 임시 폴더는 실행마다 정리했다.
  - 다시 만드는 방법: `git -c core.autocrlf=false archive 4d7b297`(LF) 또는 `-c core.autocrlf=true`(CRLF)로 BASE를 풀고, `candidate/`의 3파일을 얹는다. CRLF 사본은 LF 후보를 CRLF로 바꾼다.
  - 실행: `work/run.sh <label> <tree> <node>`. 변이 사본은 수정본 사본을 복사한 뒤 `work/mutants.py`로 만든다. `run.sh`와 `mutants.py`의 사본 경로는 `build/gs-p01-obs1-fix/run/...`이다.
  - 후보 3파일의 hash(§1), BASE main.py LF `47dc60f4…`, 모든 실행의 log·junit(`runs/`)은 남아 있다

공유 src/tests/docs, 배정표, Git, Claude 메모리는 수정하지 않았다. `git status`는 미추적 보류 4건 그대로다. 동시 시험 프로세스는 최대 2개, 하위 에이전트는 1개였고, 모든 실행 전 여유 메모리는 12 GB 이상이었다. 실음성, 모델, 네트워크는 0이다.
