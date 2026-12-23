# GS-P01-OBS1-FIX 녹음 중 busy 고착(S1) 수정 검토

녹음 중 `MainWindow.operation()`이 Task를 만들기 전에 부르는 `_update_controls()`에서 저장소 읽기가 한 번만 실패해도 `busy`가 영구히 True로 남았다. 그러면 사용자는 녹음을 정지할 수 없고(캡처는 디스크에 계속 쓰인다) 창 닫기와 절전 처리도 막혔다. 화면은 "정지 중"을 잘못 표시했다. 주입 2행(Q6-STOP·Q6-CLOSE, BASE·fb6c500·4d7b297 사본)과 주입 없는 실제 `deletion-journal/.tmp-` 잔여 2행(REAL-IDLE·REAL-REC, fb6c500·4d7b297 사본)으로 재현됐다(실행 10회 모두 재현, 검토 PBD-01 반영). 오케스트레이터는 이를 S1(핵심 기능 실패)로 판정했다.

수정은 `src/recoryn/ui/main.py` 한 곳이다.
- `operation()`은 Task 시작 전에 예외가 나도 어느 경로에서든 `busy`를 남기지 않는다.
- `_update_controls()`는 안전한 read model을 쓴다. 저장소 읽기에 실패하면 상태를 알 수 없음으로 둔다. 이때 정지·일시정지는 열고(fail-open) 녹음 시작·장치 변경은 닫는다(fail-closed). 녹음 중에는 recorder의 메모리 사실을 우선한다.
- 정지한 뒤 확정되지 않은 세션(ENDED)은 BASE처럼 저장소를 읽어 확정 경로를 유지한다.
- 녹음·저장 경로는 바꾸지 않았다.

`tests/ui/test_operation_busy_ui.py`에 23행을 더했다. 실제 `.tmp-` 잔여 행과 writer 분기를 강제한 행이 들어 있다. BASE에서는 21행이 FAIL하고 회귀 방지 2행은 PASS하며, 후보에서는 LF·CRLF 모두 23 PASS다. 경우의 수와 알려진 잔여는 `docs/testing/gs-p01-obs1-cases.md`에 있다.

이 문서는 검토 보고 R1(rcy-claude-pa)과 R2(오케스트레이터 rcy-claude04의 하위 에이전트)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p8이고, 두 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p01-obs1-fix/review-pa-r1/report.md`, raw SHA256 `8b2d72298d3d8e06ae5ec9e9f3240ff812bb27a96cefee35caa2b1878230bb9c`. CHANGES_REQUESTED, S2 2 / S3 3. 내용은 다음과 같다.
  - RV1-01: DEFERRED 세션 확정 불가(BASE 대비 회귀)
  - RV1-02: OB-05 비결정성
  - 그 밖의 S3 3건
- R2 원문: 원 파일 `build/gs-p01-obs1-fix/review-root-r2/report.md`, raw SHA256 `38f7a19b5878f4f78fa70bab03b9fda0fd06150557ba8ca18ce888847a255a67`. ACCEPTABLE, S3 2.
  - RV1-01~05는 모두 CLOSED이고, a11y 1254 PASS, 변이 13/13 KILLED다.
  - OBF-R2-01(문서 seam 문구)은 작성자가 사례 문서 r2b에서 고쳤다.
  - OBF-R2-02(완료된 녹음에 잔여가 있을 때 정지가 열리고, 정지 클릭 직후 "작업 실패" 문구가 표시됨. 치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회. 데이터 영향 없음. 검토 PBD-02 반영)는 오케스트레이터가 원칙 ②의 결과로 수용했다. 이 항목은 GS-P01b/c 후속 관측이며, 사례 문서에 알려진 잔여로 적었다.
- 작성자 증거: `build/gs-p01-obs1-fix/r2/report.md`, raw SHA256 `c1cb973e646a05342b7997f9d8bb365f8d91af4a951bf2a27e5083267862ce11`.
  - 10회 반복 230/230, 변이 12/12, 기존 25 모듈 LF·CRLF 각 3287 PASS
  - main.py LF SHA256 `91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549`
  - 시험 LF SHA256 `9fef4fc36779a89cab680f21ac957aa3b36dcd8d2515f9a6ba6091d0c8191d0f`
  - 사례 문서(r2c) LF SHA256 `124d588a18612a0f76c796cddb04eabede47dd87411459f47880fa1b00978515`

## 검토 R1 원문

**CHANGES_REQUESTED — GS-P01-OBS1-FIX-REVIEW-R1 / OPEN S0 0 · S1 0 · S2 2 · S3 3. busy 고착은 모든 경로에서 사라졌다. 기존 25 모듈과 HEAVY `test_basis_a11y_ui`(1254)는 모두 PASS다. 다만 두 가지가 막는다. ① 새 read model이 "정지했지만 확정되지 않은" 세션(DEFERRED)에서 정지를 닫고 시작을 연다. 그 결과 그 세션은 앱을 다시 켜기 전에는 확정할 수 없다. ② OB-05는 결정적이지 않다(최종판 실패 재현, 분기 probe 24회 중 6회).**

- **배정:** root r12. 검토자는 rcy-claude-pa(w5:pA, Claude)이고 작성자는 rcy-claude-p8(w5:p8)이다. 같은 pane의 다른 세션이다. 같은 모델 사이의 검토는 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다. 이 보고는 자기 최종 승인이 아니다.
- **대상:** `build/gs-p01-obs1-fix/report.md`(`48f9a320…`, REVIEW_READY). 후보 3파일의 hash는 작성자 보고 §1과 같다.
  - `main.py` `a738307c…`
  - `test_operation_busy_ui.py` `e7283087…`
  - `gs-p01-obs1-cases.md` `72ce1eb3…`
- **BASE:** `4d7b297`(main.py LF `47dc60f4…`). 직접 `git show`로 받아 diff를 다시 떴다. 결과는 작성자 기술과 같다. 바뀐 곳은 `operation()`, 새 `_recording_live()`, `_update_controls()`뿐이다.
- **D07:** 하위 에이전트 1개가 독립 재현을 맡았다(`repro/`). 실행기와 patch는 그 에이전트가 직접 썼고, 작성자의 `work/` 스크립트는 쓰지 않았다. 그 결과는 junit을 내가 직접 다시 집계해 확인했다. 다만 OB-05 원인에 대한 그 에이전트의 가설(checkpoint가 writer 오류를 남김)은 코드와 맞지 않는다. `_checkpoint_health`는 예외를 `_defer_health`로 바꾼다(`recording.py:509-520`). 그래서 그 가설은 채택하지 않았다(§2 RV1-02). 정적 검토, probe, 보조 변이, HEAVY 실행은 이 세션이 직접 했다.

## 1. 확인 결과(배정 항목별)

### (1) busy 고착 해소와 원칙 ①~③

- **예외 위치별 정적 확인:**
  - Task 생성자 예외: busy를 되돌린 뒤 다시 던진다(후보 `main.py:460-464`).
  - signal 연결이나 `pool.start` 예외: `_tasks`에서 빼고 busy를 되돌린다(`:488-495`).
  - Task 시작 뒤의 `_update_controls()` 예외: Task 완료가 busy를 푼다. success와 failure 모두 callback보다 먼저 busy를 False로 바꾼다.
  - 그래서 "operation이 끝난 뒤 busy True"인 경로는 남지 않는다.
- **read model이 읽는 것:**
  - `capture_progress()`는 메모리만 읽는다(`desktop.py:81-100`, `health_snapshot`).
  - `_update_controls`의 나머지도 메모리만 읽는다. `_selected_pending`과 `_finalize_allowed`는 inventory dict를 읽는다.
  - `StateConflict`와 `ValidationError`는 모두 `ValueError` 하위다(`domain/__init__.py:25,29`). 그래서 잡는 예외 목록에 들어간다.
- **원칙 ③:** `app/`, `storage/`와 그 밖의 `main.py`는 바뀌지 않았다.
- **원칙 ②(fail-open/closed):** 알 수 없음, STOPPING, 메모리 ACTIVE·PAUSED에서는 원칙과 같다. **메모리 ENDED에서만 어긋난다(RV1-01).**

### (2) 회귀 10행, 결정성, 변이 독립 재현(`repro/`, junit 직접 집계)

| 실행 | 결과 |
|---|---|
| BASE + 후보 시험 | 10/10 FAIL. 수집·setup 오류 0, 모두 목표 단언 |
| 후보 LF 1·2회 | 각 10 PASS |
| **후보 LF 3회** | **9 PASS / OB-05 FAIL `:326`**. `seen`은 busy False, closing False, closing_requested True, 경고 `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED …`. 최종판(대기 15초)이다 |
| 후보 CRLF 1회 | 10 PASS(.py 240개를 CRLF로 바꿈) |
| CONTROL 1회 + 진단 6회 | 모두 10 PASS |
| 변이 X1~X8 | **8/8 KILLED**, 작성자 §9와 같다 |

변이별 실패 행(단언 줄):
- X1·X2: OB-06(:354)
- X3: RM-01·02(:431)
- X4·X5: OB-05(:322), RM-03(:432)
- X6: RM-02(:431)
- X7: OB-05(:322), RM-03(:425), OB-04(:305)
- X8: OB-07(:372)

oracle과 대기:
- **손 oracle:** 기대값은 모두 리터럴이다(33·34, 223-231, 263, 289, 300·321·416·421, 426-430). 시험은 `_recording_live`를 참조하지 않는다.
- **대기:** `wait()`(123-129)는 술어 대기다. sleep은 폴링 간격(0.002초) 하나뿐이다.
- **실제 `.tmp-` 잔여 행:** OB-04(301-306)와 OB-05(316-324)가 wrapper가 아닌 실제 deletion-journal 파일을 쓴다.
- **보조 변이(검토자, `extra-mutants/`):** read model의 except 목록에서 예외 종류를 하나씩 뺐다. CONTROL은 10 PASS였다. `sqlite3.Error`, `OSError`, `KeyError`를 각각 뺀 변이는 3/3 SURVIVED였다(RV1-03).
- **기존 25 모듈(작성자 `runs/`):** junit을 직접 다시 집계했다. LF·CRLF 각 3287개, FAIL·ERROR·SKIP 0이고, `run/fix-*` 사본의 main.py는 `a738307c…`였다(`regression-summary.md`).

### (3) RV-01 대응(root GS-P01-DECISIONS-R2)

| r1 항목 | OBS1-FIX | 판정 |
|---|---|---|
| M1 `_update_controls` guard 제거 | X7 | 성립. OB-05·RM-03·OB-04가 결정적으로 잡는다. 단, 예외 종류는 DHU 하나만 검출한다(RV1-03) |
| M2 조회 실패 시 정지까지 비활성 | X4/X5 | 성립. OB-05 :322, RM-03 :432 |
| M9 operation 시작 busy 복구 누락 | X1/X2 | 성립. OB-06 :354 |
| Q6 {stop, close} | OB-01/OB-02 | BASE 판별 행으로 성립(BASE :261, :275). 후보에서는 일회성 주입이 실제로 발화하는지가 시점에 달려 있다. 작성자도 문서에 이를 밝혔다. 변이 검출은 위의 결정적 행이 맡는다 |
| Q5 D ∈ {A, P} 2행 | OB-05 | **A만 대응한다.** P(일시정지 중 잔여 → 정지)는 행이 없다(RV1-05) |

### (4) HEAVY 1건(root 승인)

`tests/ui/test_basis_a11y_ui.py`, 후보 LF tree(4d7b297 + 후보 3파일, hash 단언, `-W error::ResourceWarning`):

- **결과: 1254/1254 PASS**(FAIL·ERROR·SKIP 0), 62.0초
- **시각:** 2026-12-22T19:12:09Z ~ 19:13:13Z
- **메모리:** 직전 RAM 11.1 GB · 커밋 여유 7.3 GB, 직후 12.7 GB · 9.2 GB
- **동시 실행:** 직전에 이 프로젝트의 다른 pytest 0개를 확인했고, 실행 중 다른 시험은 돌리지 않았다
- **근거:** `heavy/summary.json`(`b37d7849…`), `heavy/junit.xml`(`1e16cb54…`). 사본과 임시 폴더는 삭제했다

## 2. 발견(OPEN)

### RV1-01 [S2] DEFERRED 정지 뒤 현재 세션을 확정할 수 없게 된다(BASE 대비 회귀)

**결함.** `_recording_live`는 메모리 ENDED를 저장소를 읽지 않고 "비활성"으로 본다(`main.py:511`). 하지만 ENDED가 확정을 뜻하지는 않는다.
- health 복구가 DEFERRED이면 `RecordingService.stop`은 `finalized: False`를 돌려주고, 세션은 PAUSED로 남는다(`recording.py:885-912`).
- 그런데도 `DesktopRecorder.stop`은 mode를 ENDED로 바꾼다(`desktop.py:352`).
- 한편 창은 "일시정지된 현재 녹음은 정지 버튼으로 끝낸다"는 전제로 그 세션의 확정을 막는다(`main.py:541-543`).

**관측(probe `probe/r4`, BASE 대 후보, 같은 주입).**

| 항목 | BASE | 후보 |
|---|---|---|
| 첫 정지 뒤 mode / DB | ENDED / PAUSED | ENDED / PAUSED |
| 컨트롤 | 정지·일시정지 활성, 시작·장치 비활성 | **정지·일시정지 비활성, 시작·장치 활성** |
| 현재 세션 확정 허용 | False | False |
| 다음 조작 | 두 번째 정지 → **FINALIZED** | 시작 클릭 → `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED …`. 원인은 `RECORDING_ALREADY_ACTIVE`(`desktop.py:110-115`)이고, DB는 PAUSED, 컨트롤은 그대로 |

**영향.**
- 후보에서는 같은 앱 세션 안에서 그 녹음을 확정할 UI 경로가 없다. 앱을 다시 켜면 현재 세션이 아니게 되어 미확정 확정이나 복구를 쓸 수 있다.
- 원본은 손실되지 않는다. 그래서 S2(우회 가능)로 본다.
- 이는 case-space R2의 "활성과 비활성은 BASE 규칙 그대로다"에 어긋난다. 실패가 보장된 녹음 시작을 연다는 점에서 원칙 ②의 fail-closed에도 어긋난다.

**재현 조건.** probe는 명시 주입을 썼다. worker의 `capture_health_pending`이 True를 내고 `recover_session`이 1회 예외를 낸다. 그러면 제품 자체의 DEFERRED 대체 경로(`recording.py:894-900`)를 탄다.
- 자연 발생 경로도 코드에 있다. 실행 중 health가 지연된 뒤 `recover_session`이 DEFERRED를 돌려주는 경우다. 그 원인은 `library.py:2506-2523`의 StateConflict, ValueError, OSError, sqlite3.Error다.
- 자연 발생 빈도는 측정하지 않았다.

**권고(root 선택).**
- (a) ENDED도 메모리만으로 확정을 판단할 수 없는 모드로 보고 저장소를 읽는다. 이는 STOPPING과 같은 처리다. 이 경우 RM-02의 oracle은 "읽기 0"에서 바뀌고, X6은 수정 방향이 된다.
- (b) 창이 정지 결과의 `finalized is False`를 메모리 사실로 보관하고, 그동안 활성 또는 알 수 없음으로 본다.
- desktop의 mode 의미를 바꾸는 것은 원칙 ③의 범위 밖이다.
- 어느 쪽이든 행 1개와 변이 1개를 더하기를 권고한다.
  - 행 DEFERRED-STOP: 정지 활성, 시작·장치 비활성, 두 번째 정지가 FINALIZED.
  - 변이: ENDED를 무조건 비활성으로 판단.

### RV1-02 [S2] OB-05가 결정적이지 않다. 원인은 첫 정지의 writer 분기다

**관측.**
- 최종판 실패 재현: 위 (2)의 LF 3회차.
- **분기 probe(`probe/r5`, 후보, 주입 없음, OB-05 흐름 24회):**

  | 횟수 | 첫 정지 뒤 storage_failed | 치유 뒤 첫 닫기 | 두 번째 닫기 |
  |---:|---|---|---|
  | 18 | False | 완료 | — |
  | 6 | True | **실패**(busy False, `_closing` False) | 완료 |

  상관은 24/24다. 모든 회차에서 첫 정지 뒤 mode는 STOPPING, 치유 직후 DB는 RECORDING이었다. slot 밖 예외는 0이었다.

**구조(코드 확인).** writer가 실패한 분기에서는 다음 순서로 첫 닫기가 거부된다.
1. 치유 뒤 `desktop.close`가 상태 RECORDING을 보고 `stop()`을 부른다.
2. `_drain`이 `_mark_interrupted`를 거쳐 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`를 던진다(`recording.py:846-848`).
3. 닫기 Task가 실패한다.
4. 두 번째 닫기에서는 상태가 INTERRUPTED라 `stop`을 건너뛰고 닫힌다(`desktop.py:361-375`).

작성자 §4.1의 미확정 질문("느린 종료인가, 거부된 종료인가")에 답하면 **거부된 종료**다.

**분기 원인(추정).** 첫 정지에서 DHU가 언제 드러나는지에 따라 갈린다.
- `recording.stop` 첫 `get_session`(`:867`)에서 드러나면 drain이 일어나지 않는다.
- drain 안의 봉인·등록에서 드러나면 writer 오류가 남는다.
- 어느 쪽이 될지는 삭제 이력 영수증의 시점에 달린 것으로 본다. 확인하지는 않았다.

**영향.**
- R1(busy 해소)은 두 분기 모두에서 지켜진다.
- 반면 손 기대값 "치유 뒤 바로 다음 닫기가 완료된다"는 한 분기에서만 참이다. 그래서 R4(결정성)에 어긋나고, 공유 회귀 suite에서 간헐 실패를 낸다.

**권고.**
- OB-05가 첫 정지 뒤 `storage_failed`를 기록하게 한다. 그리고 분기별 손 oracle로 바꾼다.
  - False 분기: 첫 닫기가 완료된다.
  - True 분기: 첫 닫기가 실패하고 busy False, 두 번째 닫기가 완료된다(시도 상한 2).
- 또는 두 분기를 각각 강제하는 2행으로 나눈다.
- "writer가 실패한 녹음은 닫기를 두 번 해야 한다"는 제품 동작 자체는 이 단위의 범위 밖(U2 계열)이다. root에 관측으로 넘긴다.

### RV1-03 [S3] read model의 예외 종류 분할이 시험되지 않는다

- **현황.** 시험이 실제로 일으키는 예외는 DHU(ValueError 계열) 하나뿐이다. except 목록에서 `sqlite3.Error`, `OSError`, `KeyError`를 각각 뺀 변이 3개가 모두 SURVIVED였다(`extra-mutants/summary.json` `ce40e822…`).
- **경위.** GS-P01 r2에서 OBS1-FIX 쪽으로 넘긴 R1 15행(X1·X2·X3·X6·X7 × A·P·E)이 있다. 후보에서는 A·P·E가 저장소를 읽지 않으므로, 예외 종류라는 축은 메모리로 판단할 수 없는 모드에만 남는다.
- **권고.**
  - RM-03을 {ValidationError(DHU), StateConflict, KeyError, OSError, sqlite3.Error} 5행으로 parametrize한다.
  - 아니면 제외 근거를 case-space §6에 적는다.
  - R1 15행이 이렇게 접히는 대응도 §3에 적는다. RV1-01을 (a)로 고치면 ENDED도 이 축에 들어간다.

### RV1-04 [S3] 문서가 동작과 다르다

- **(a) 보고 §4.2.** 메모리가 ACTIVE·PAUSED인데 DB가 RECORDING·PAUSED가 아닌 경우를 "드문 경우"라고 적었다. 실제로는 녹음 중 writer·sealer 실패의 주 경로다.
  - `_fail`과 `_mark_interrupted`가 이 상태를 만들고(`recording.py:720-733, 757-768`), desktop mode는 ACTIVE로 남는다.
  - probe(`probe/r4`, `register_chunk` 1회 실패 주입) 결과:
    - 후보: 정지가 열리고 시작이 닫힌다. 정지를 누르면 `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED`가 뜨고 소스가 해제된다. 그 뒤 비활성 컨트롤이 되고, 녹음 시작으로 새 세션이 생긴다.
    - 현재 세션 확정 허용은 BASE와 후보 모두 True다.
    - BASE는 바로 시작이 열린다.
    - 막히는 곳은 없다. 다만 정지에서 실패 문구가 한 번 더 뜬다.
  - 의도한 변화라면 이 관측 결과와 함께 문서에 적기를 권고한다.
- **(b) case-space §5 79행.** "RM-03 … 그다음 실제 잔여를 넣는다"라고 적었지만, 시험(422-423)은 `always` wrapper로 주입한다.

### RV1-05 [S3] RV-01의 Q5 대응이 일부만 성립한다

Q5는 D ∈ {A, P} 2행이지만 OB-05는 A만 다룬다. 후보에서는 PAUSED도 메모리로 판단하므로 위험은 낮다. 권고는 둘 중 하나다.
- OB-05의 P 변형 1행을 더한다.
- Q5×P를 제외하는 근거를 기록하고, root 대응표(GD-22 추적)에 반영한다.

## 3. 관측(OPEN 아님, 넘김)

- **`pause_resume`의 직접 읽기.** `pause_resume`은 operation 밖에서 저장소를 직접 읽는다(후보 `:600`). 알 수 없음 상태에서는 fail-open으로 열린 일시정지를 누르면 DHU가 slot 밖으로 나간다. busy는 남지 않는다. GS-P01 r1의 R9(`pause_resume`)이 GS-P01b에서 다루는지 확인하기를 권고한다.
- **DEFERRED 정지 문구(BASE부터 있던 문제).** DEFERRED 정지 결과에도 `■ 원본 확정 · manifest 동기화 대기`가 표시된다(`:618`). 결과는 `finalized: False`인데 "원본 확정"이라고 적힌다. 이 단위의 범위 밖이다.
- **probe의 한계.** probe는 작성자 시험 모듈의 fixture와 helper를 import했다. 기록 항목과 해석은 검토자가 정했다. 실제 GUI 클릭, 창 모드 stderr, 실장비는 실행하지 않았다.

## 4. 산출물(`build/gs-p01-obs1-fix/review-pa-r1/`, 약 1 MB)

- `repro/`(하위 에이전트):
  - `runner.py` `57c89d6e…`, `mutants.json` `75b47801…`
  - `review-notes.json` `f827b7f5…`, `summary.json` `d89e7e55…`
  - `runs/<label>/`: base-1, cand-lf-1~3, cand-crlf-1, control-1, diag-lf-1~6, mut-X1~X8
- `probe/`: `README.md`(색인), 시험 3개, `run_probe.py` `ee9a4bd6…`, `run_branch.py` `3d409017…`, `r1`~`r5/`
- `extra-mutants/`: `run_extra.py` `f9af4fe7…`, `summary.json` `ce40e822…`, 변이별 junit과 log
- `heavy/`: `run_heavy.py` `11a3244e…`, `summary.json` `b37d7849…`, `junit.xml` `1e16cb54…`, `pytest.log`

사본 tree와 임시 폴더(`rcy-pa-obs1*`)는 모두 삭제했다.

## 5. 운영

- **쓰기:** `review-pa-r1/` 밖에는 쓰지 않았다. 공유 src/tests/docs, 배정표, Git, Claude 메모리는 바꾸지 않았다. `git status`는 미추적 보류 4건 그대로다.
- **동시 실행:** 시험 프로세스는 최대 2개(하위 에이전트 1 + 이 세션 1), 하위 에이전트는 1개였다.
- **메모리:** 실행 직전에 매번 확인했다. 최저 RAM 9.9 GB, 커밋 여유 5.1 GB였다.
- **HEAVY:** 1건이었고, 실행 중 다른 시험은 없었다.
- **실음성, 모델, 네트워크:** 0이다.

## 검토 R2 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

# GS-P01-OBS1-FIX r2 비작성자 재검토(root R2)

- **검토자:** root rcy-claude04의 하위 에이전트(Claude)다. 작성자(rcy-claude-p8)도, R1 검토자(rcy-claude-pa)도 아니다. 같은 모델 사이의 검토이므로 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다. 최종 승인은 root가 한다.
- **저장 경위:** 하위 에이전트의 .md 쓰기는 하네스가 막았다. root가 증거 hash를 대조한 뒤 이 본문을 저장했다.
  - `evidence/mutation-summary.json` 463e9d3f…
  - `evidence/trees.json` 2c4827c1…
  - `evidence/runs/heavy-a11y-r2-lf.xml` f2490263…(1254 tests / 0 failures / 0 errors)
- **대상:** `r2/report.md`(`c1cb973e…`, REVIEW_READY), `r2/response.md`(`c0aed7bc…`).
  - 후보 3파일: `main.py` `91d9ee8f…`, 시험 `9fef4fc3…`, 문서 `438d02d5…`(= `r2/case-space.md`)
  - R1 보고: `review-pa-r1/report.md` `8b2d7229…`
  - BASE `4d7b297`, `main.py` LF `47dc60f4…`
- **BASE 대비 diff(직접 생성):** `src/`에서 바뀐 것은 `ui/main.py` 하나다. 변경 위치는 `operation()`(454~497), 새 `_recording_live()`(499~517), `_update_controls()`(519~531)이다. r1 대비로는 ENDED 단락 2줄 삭제와 docstring 정정이다(+4/−4).
- **실행기:** 작성자 스크립트는 쓰지 않고 모두 새로 썼다(`tools/`).
  - `make_trees.py`
  - `run_review.py`: 메모리 확인, junit 직접 집계
  - `rcy_rep.py`: 프로세스 안 반복
  - `mutate.py`: M1~M13
  - `probe_live_window.py`
- **정적 검사:** ruff check PASS, format PASS, mypy(`src/recoryn scripts packaging`) 100 files 오류 0.

## 1. R1 발견별 판정

| ID | 판정 | 근거 |
| --- | --- | --- |
| RV1-01 [S2] | CLOSED | 아래 RV1-01 상세 참조 |
| RV1-02 [S2] | CLOSED | OB-05a·05b가 분기를 행 안에서 단언한다(test:392, :400-406, :411). 4행을 각 73회 실행해 모두 PASS였다(rep30-lf 120/120, rep30-crlf 120/120, rep10-module 230/230) |
| RV1-03 [S3] | CLOSED | RM-02a~e·03a~e가 있다. R1에서 SURVIVED였던 3종은 각 해당 행에서만 실패해 KILLED다(M11 KeyError → c, M12 OSError → d, M13 sqlite3.Error → e). M10(ValidationError 누출)도 KILLED다 |
| RV1-04 [S3] | CLOSED | 문서 §1을 probe S3(두 번째 append에 OSError)로 확인했다. 결과는 읽기 0, 정지 열림, 정지 클릭 뒤 작업 실패·STOPPING, 그 뒤 읽기 1로 비활성. 문서와 같다. §5의 always 주입 서술은 test:616-618과 같다 |
| RV1-05 [S3] | CLOSED(단위 수준) | OB-09와 RM-05는 BASE에서 FAIL, r2에서 PASS다. Q5·Q6 대응표는 response.md와 문서 §3에 있다. GD-22 표 반영은 root의 일이다 |

**RV1-01 상세**
- 메모리만으로 판단하는 모드가 STARTING·ACTIVE·PAUSED로 줄었다. ENDED는 이제 `get_session`을 읽는다(`main.py:511-517`).
- OB-08과 RM-04는 BASE PASS, r1 FAIL, r2 PASS다.
- 자체 probe S2에서는 다른 주입으로 library의 DEFERRED를 만들었다. BASE와 r2는 같았고, 두 번째 정지 뒤 FINALIZED·IDLE이 됐다. r1에서는 시작이 열렸고, 누르면 작업 실패가 나며 PAUSED로 남았다.
- 변이 M6·M7은 KILLED다.

## 2. 새 발견(OPEN)

| ID | 심각도 | 내용 | 권고 |
| --- | --- | --- | --- |
| OBF-R2-01 | S3 | 문서 §5(137행)는 seam이 "카운터와 Event를 갱신한다"고 적었다. 실제 `Appends`(test:101-130)는 lock과 카운터만 쓰고, 대기는 술어 폴링이다 | 문구를 고친다. 동작에는 영향이 없다 |
| OBF-R2-02 | S3 | r2에만 있는 부수 경로다(probe S5). FINALIZED 녹음 + ENDED + 실제 `.tmp-` 잔여에서 컨트롤이 '알 수 없음'이 되어 정지가 열린다. 누르면 busy는 False지만 STOPPING·ack_pending True가 되고, "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED"와 "종료 확인 대기 · 일부 원본 보존"이 표시된다. 치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회다. BASE는 같은 상태에서 `_update_controls`가 DHU를 냈다(operation 안이면 busy 고착). r1은 IDLE이었다 | 데이터 영향은 없다. 원칙 ②의 결과로 수용하거나 후속(GS-P01b/c)으로 넘긴다. 차단 사유가 아니다 |

**넘긴 관측(OPEN 아님)**
- DEFERRED 표시줄의 "원본 확정" 문구는 BASE부터 있다.
- 알 수 없음 상태에서 열린 일시정지는 `pause_resume`에서 직접 읽는다(GS-P01 R9).
- OB-05b의 닫기 2회와 START_FAILED 뒤 재시작 불가는 범위 밖이거나 BASE부터 있다.

## 3. 독립 재현

**새 23행**
- BASE: 21 FAIL / 2 PASS(OB-08·RM-04). 모두 목표 단언에서 실패했고 setup 오류는 0이다.
- r1: 7 FAIL(OB-08 :523, RM-02a~e·04 :621)
- r2: LF 23/23, CRLF 23/23. CRLF 사본의 .py 227/227이 CRLF다.

**자체 변이 13/13 KILLED**(매번 복원 hash 단언, 일부 변이이며 전체 coverage가 아님)

| 변이 | 잡은 행 |
| --- | --- |
| M1·M2 busy 복구 제거 | OB-06 |
| M3 `_tasks` 정리 제거 | OB-06 |
| M4 정지 fail-open 위반 | OB-05a·05b·09, RM-02·03 13행 |
| M5 알 수 없음에서 시작 열림 | M4와 같은 13행 |
| M6 ENDED를 활성으로 봄 | OB-01·08, RM-02·04 |
| M7 ENDED를 비활성으로 봄 | OB-08, RM-02·04 |
| M8 BASE 순서 | OB-07 |
| M9 Task 시작 뒤 갱신 제거 | OB-07 |
| M10 ValidationError 누출 | RM-02a·03a, OB-04·05a·05b·09 |
| M11~M13 예외 종류별 제거 | c, d, e 행 |

**녹음·저장 경로와 seam**
- `src/` 변경은 `ui/main.py` 하나다. ENDED 변경은 GUI thread의 `get_session` 읽기 1회이고, BASE와 같은 SELECT다.
- 살아 있는 창의 ENDED 컨트롤은 BASE와 같다.
- seam `Appends`는 monkeypatch로 `recording.ChunkWriter`를 바꾸고 되돌린다. 제품에는 시험용 분기나 환경변수가 없다.
- 관련 기존 UI 5모듈(desktop, capture_start, recovery, pending_deletion, live)은 r2 LF에서 622/622 PASS다.

**HEAVY(root 승인 1건)**
- `test_basis_a11y_ui.py`를 r2 LF로 1회 실행했다. 1254/1254 PASS, 55.1 s.
- 시작은 00:49:47Z이고, 직전 메모리는 RAM 12.4 GB, 커밋 여유 5.4 GB였다.
- 'Internal C++ object'는 프로세스 stderr 0 B, stdout 0건이다.
- L-01: `-s` 없이 기본 fd capture로 돌렸으므로, 통과한 시험 안의 stderr는 보존되지 않았다. 새 23행 모듈은 `-s`로 따로 돌렸고 23 PASS, stderr 0 B다.

**실행 합계**
- pytest 프로세스 28개, 시험 2774건, 동시 최대 2개
- RESOURCE 거부 0건, 최저 커밋 여유 2.2 GB

## 4. 한계

- 실제 GUI 클릭, 창 모드 stderr, 실장비, 전체 suite·coverage·CRLF clone 정확 tree QA는 실행하지 않았다.
- probe는 시험 전용 주입이다. DEFERRED의 자연 발생 빈도는 측정하지 않았다.
- 결정성은 반복과 코드 근거로만 판단했다.
- 기존 모듈은 5개만 재실행했다.
- HEAVY 실행에는 L-01 한계가 있다.
- 사본 tree는 삭제했다. 다시 만들려면 `tools/make_trees.py`와 `mutate.py setup`을 쓴다.
