**REPRODUCED · DRAFT_READY — G-P12c-DIAG-SCOPE(r19 보강판) / 결과는 다음과 같다.**
- 삭제 의도(`StateConflict`), 삭제 이력 검증 실패(`ValidationError(DHU)`, 실제 `.tmp-` 잔여), 삭제 완료(gone)가 ContentPanel 경로에서 Qt slot 밖으로 나간다. 경로는 원래 셋(선택 완료 콜백, 버전 콤보, poll load)에 새로 찾은 둘(버전 선택 버튼, 편집 완료 콜백)을 더해 다섯이다.
- 재현 결과는 결정적이다.
  - main 4d7b297: 14행판 4회 56/56, gone 21행판 3회 63/63, 실제 MainWindow `_tick` 12행판 3회 36/36
  - U2 R16 tree: 14/14
- 실제 DesktopAI thread pool 경쟁에서 초점 복원은 0이다.
- 실제 앱에서 poll load로 들어오는 막히지 않은 호출자는 tick뿐이다. tick이 실패하면 `MainWindow._tick`의 나머지가 건너뛰어진다.
- fault 없이 "폴더만 있음" 항목 선택만으로도 같은 결함과 OBS-3이 생긴다.
- 범위 초안은 `scope-draft.md`이고 root 결정 8건이 남았다. 제품 코드 변경 0, 자기 최종 승인 0.

- **배정:** root r14(진단·재현·범위 초안), r15(일시 중단), r16(재개), r19(재개 지시, 이미 끝난 상태라 미검증 보강만 함), r19b(OBS1 r2b 정정을 먼저 처리)
- **작성자:** rcy-claude-p8(w5:p8, Claude)
- **이전 판:** report `b517c949…`, scope `68bcdfeb…`. 이 판은 §3b 보강을 더하고 C 경로 서술을 정정했다.
- **산출(`build/g-p12c/`):**
  - `scope-draft.md`
  - `repro/test_gp12c_repro.py` `491ab610…`(14행)과 `repro/run.sh` `5773d42b…`
  - `repro2/gone/test_gp12c_gone.py` `042709d6…`(21행)과 `run.sh` `0793641c…`
  - `repro2/tick/test_gp12c_tick_probe.py` `a904922d…`(12행)과 `run.sh` `bad35379…`
  - 각 폴더의 `logs/`·`out/`, `checkpoint.md`
  - 모든 재현 모듈은 main의 결함을 단언하므로 PASS가 곧 재현이다.

## 1. 현재 코드(main 4d7b297, 직접 확인)

- **`ui/content.py`:** 961줄, sha256 `29c9978d…`, 마지막 변경은 `de27a81`(G-P12b)이다. U2 R16 tree `2e38575`의 content.py도 같다.
- **A:** `done` 587~604. 603 `_refresh_candidates()` → 355 `selection_state`이고 예외 처리가 없다. 604 `focus.restore`는 건너뛰어진다. 실제 앱에서는 `ai_bridge.py` 407~422 `finished` slot이 421에서 `done`을 부른다.
- **B:** `_version_changed` 674~676 → `store.transcript`. 예외 처리가 없다.
- **C:** `load` 288~342. 311 선대입(OBS-3) 뒤 312·315·339의 읽기에 예외 처리가 없다.
  - 실제 앱 호출자는 250 ms timer → `MainWindow._tick`(`main.py` 1414~1421, `ai_bridge.tick()`을 예외 처리 없이 부름) → `DesktopAI.tick` 1388~1391(`_last_snapshot = key`를 먼저 대입한 뒤 `panel.load`)이다.
  - **정정:** 선택 경로 `DesktopAI.selection`은 `main.py` 774~785가 `(KeyError, ValueError, OSError)`로 감싸 패널을 끄고 안내한다. 이전 판의 C-SELECTION 행은 timer slot에서 `DesktopAI.selection`을 직접 부른 것이라, 실제 앱 경로를 나타내지 않는다.
- **예외 출처:** `ContentStore._live`(`content/store.py` 364~382) → `Library.get_session` → `Library._live`(`storage/library.py` 1124~1139)
  - 의도가 있거나 삭제가 끝난 세션: `StateConflict("Session has a deletion intent")`. `_writer_intent` 1041이 `deleted_sessions` 행을 상태와 무관하게 의도로 본다.
  - journal을 검증하지 못함: `ValidationError("DELETION_HISTORY_UNAVAILABLE")`
  - 삭제 완료 뒤 revision 읽기(B): `KeyError(revision_id)`(store.py 450, CASCADE로 행이 사라짐)
  - 폴더만 있는 세션: `KeyError(session_id)`

## 2. content.py의 store 호출 전수 분류(AST)

GUI thread에서 예외 처리 없이 store를 부르는 곳은 다음과 같다.
- load 312·315
- `_refresh_candidates` 350·355·358
- **`select_version` 681**(새로 찾음)
- **`saved` 709·710**(새로 찾음. 706에서 load도 부른다)
- `_version_changed` 676

이미 `(KeyError, StateConflict, ValidationError)`를 잡는 곳은 465·470·549·426·807·919다. worker 쪽(612·685·721 lambda, 957 write)은 operation의 failure 경로를 탄다.

## 3. 재현(1차, `repro/`)

**환경**
- 사본은 `git archive` LF tree 두 개다: main `4d7b297`, R16 `2e38575`.
- offscreen에서 실제 Library·ContentStore·JobStore를 TEMP에 둔다.
- **주입 방법:**
  - 의도: reader Job을 claim한 상태에서 `library.delete_session` → DELETE_PENDING
  - 잔여: `deletion-journal/.tmp-gp12c`
- **관측 방법:**
  - slot 예외: `sys.excepthook`
  - 초점 복원: `a11y.FocusReturn.restore` spy

| 행 | 주입 | 관측(main, R16도 같음) |
|---|---|---|
| A-FAKE intent / residue | 분리 fake: commit 뒤 fault, 그다음 timer slot으로 `done` 전달 | 쓰기는 fault 전에 commit됐다. slot 예외 1, done 안 `restore` 0이고 초점은 다른 버튼에 남았다. 후보 안내는 이전 문구 그대로였다 |
| **A-REAL** intent / residue | 실제 `DesktopAI.operation` + `QThreadPool`. 순서 강제: worker commit 뒤 Event로 대기 → GUI가 fault 기록 → 해제 → `finished` slot → `done` | worker thread에서 commit했다. slot 예외 1, `restore` 0. bridge는 busy False, `_tasks` 0이다 |
| B intent / residue | fault 뒤 콤보 index를 바꿈 | slot 예외 1 |
| C-POLL intent / residue | timer slot에서 `panel.load` | slot 예외 1 |
| C-SELECTION intent | timer slot에서 `DesktopAI.selection` | slot 예외 1. 실제 앱에서는 main.py guard가 막는다(§1 정정) |
| **C-OBS3** | 세션 o를 표시 중에 t에 의도를 만들고 `load("t")` | slot 예외 1. `panel.session_id == "t"`인데 표시 revision은 o의 것이다 |
| **D** intent / residue | fault 뒤 "이 버전 선택" 클릭 | slot 예외 1 |
| **E** intent / residue | 분리 fake 편집: commit 뒤 fault, 그다음 `saved` 전달 | slot 예외 1. 편집은 commit됐고 플래그는 풀렸다. 안내는 갱신되지 않았다 |

**반복 결과**
- main: 10행판 6회 60/60, 14행판 4회 56/56
- R16: 10행판 10/10, 14행판 14/14
- FAIL·ERROR 0

## 3b. 보강 진단(r19, 하위 에이전트 2개, 결론과 근거는 이 세션이 직접 확인)

### gone: 삭제 완료 뒤(`repro2/gone/`, 21행 × 3회 = 63/63, 정규화 뒤 관측 차이 0)

- **삭제 완료 방법(두 가지, 결과 동일):**
  - Job 없이 `delete_session` → DELETED_LOCAL
  - 의도 → `jobs.fail` → `retry_deletion` → DELETED_LOCAL
- **완료 뒤 DB 상태:** `sessions` 행 없음, content 행 CASCADE 삭제, `deleted_sessions` DELETED_LOCAL
- **경로별 결과(6경로 모두 slot 예외 1):**
  - A·C·C-switch·D·E: **intent와 똑같은** `StateConflict('Session has a deletion intent')`(library.py 1139)
  - B만 `KeyError(revision_id)`(store.py 450)
- **A·C-switch 추가 관측:** A는 restore 0이다. C-switch는 OBS-3과 같은 모양이다.
- **대조행:** F=none 6행 모두 slot 예외 0이다.
- **범위에 주는 영향:**
  - (i) 예외만으로는 "삭제 진행 중"과 "삭제 완료"를 구별할 수 없다. 안내 문구는 둘을 함께 덮어야 한다(scope §3-1, Q7).
  - (ii) KeyError를 예외 집합에서 빼면 B의 gone이 남는다(Q2).
  - (iii) GUI 경로는 store 375·382의 `CONTENT_SESSION_DELETED`·`MISSING`에 닿지 않는다(이전 판 근거 정정).

### 실제 `MainWindow._tick` 경로(`repro2/tick/`)

| 실행 | 결과 |
|---|---|
| 12행판 3회 | 36/36 |
| 10행판 4회 | 40/40 |
| t7 관측 | 1/1 |
| 변이 대조(사본의 1391 load를 try로 감쌈) | 결함 9행 FAIL, 대조 3행 PASS |

- **재현 확인(T1~T5):** 250 ms timer → `_tick` → `DesktopAI.tick` → `load` 경로에서 의도·잔여 예외가 slot 밖으로 나간다. `_tick`을 직접 부르면 호출자까지 전파된다.
- **tick 실패의 부수 효과:**
  - **그 tick에서 `_tick`의 나머지(녹음 관찰, 미터, 삭제 대기 표시)와 AI 상태 블록이 건너뛰어진다.**
  - `_last_snapshot`이 load 전에 대입되므로 key가 그대로면 다시 load하지 않는다. 그래서 AI 상태가 갱신되지 않는다(T1: RUNNING Job이 표시되지 않음).
  - busy guard는 load를 미룰 뿐 없애지 않는다. guard가 풀린 뒤 첫 tick에서 실패한다(T4).
- **막히는 경우:**
  - 창 자체의 삭제 흐름(T6): 진행 중에는 busy가 막고, 끝나면 선택이 해제된다.
  - 시작 시 잔여(T7): 목록이 빈다.
  - 선택 경로(T5): main.py 774~785가 막는다. 다만 다음 tick에서 load가 실패하고 OBS-3이 생긴다.
- **fault 없이 생기는 경로(T8, 새로 찾음):** "폴더만 있음" 항목을 선택하면 선택은 패널을 끄지만(`main.py` 768~773), 다음 tick이 load해 `KeyError(session_id)`가 slot 밖으로 나가고 OBS-3이 생긴다. 사용자의 평범한 선택으로 결정적으로 생긴다(Q8).
- **실제 앱에서 의도를 만드는 곳:**
  - 창의 삭제(`main.py` 1025)와 대기 재시도(1265)뿐이고, 둘 다 `window.operation` 안이다.
  - 다른 프로세스는 `.writer.lock`으로 막힌다(코드 근거).
  - 실행 중 잔여는 `atomic_json`의 unlink가 실패해야 남는다(코드 근거).
- **범위 밖 부수 관측:** 삭제가 끝나 선택이 None이 된 뒤에도 details와 `job_status`가 지운 세션의 정보를 보여 준다(`main.py` 759~760). 판정하지 않고 넘긴다.

## 4. 판단

- **심각도는 S3 유지를 권고한다.** 근거는 다음과 같다.
  - 잘못된 쓰기는 0이다. A·E의 쓰기는 fault 전에 정상 commit된 것이다.
  - 앱은 계속 돈다.
  - busy 고착이 없다.
- 다만 보강 결과 영향이 이전 판보다 넓다.
  - tick 실패가 `_tick` 한 회의 녹음 관찰·미터·삭제 대기 표시와 AI 상태 갱신을 건너뛴다. key가 같으면 AI 상태 정체가 이어진다.
  - T8은 fault 없이 결정적으로 생긴다.
  - 등급 재검토는 root가 정한다.
- **최소 수정 방향(`scope-draft.md` §3):**
  - content.py 안에 경계 helper 1개를 둔다. 안내 문구는 삭제 진행 중과 완료를 함께 덮고, 이력 확인 불가는 따로 둔다.
  - A·B·C·D·E 경계에서 안내로 바꾸고, A의 초점 복원은 `finally`로 유지한다.
  - load는 read-before-assign으로 바꾼다(OBS-3 content 부분, T5·T8의 화면 불일치도 함께 닫힌다).
  - store·ai_bridge·main.py는 바꾸지 않는다. `_show_summary` API도 유지한다.
- **경계:**
  - GS-P01은 GD-13(a)대로 main.py 호출 지점만 맡는다. `_tick`의 `ai_bridge.tick()` 호출(main.py 1420)이 GS-P01 R6이다. G-P12c 뒤에는 load가 예외 집합을 내지 않으므로, 그 집합에 대해서는 tick 부수 효과도 사라진다.
  - OBS-3의 ai_bridge 부분(`_last_snapshot` 선대입), 폴더만 있음 상태를 tick이 load하지 않게 하는 일, OBS-4는 G11b로 둔다.
  - U2와 파일 겹침은 0이다. 공개는 U2 뒤다.
- **경우의 수 초안:**
  - 분모는 29행(Q2에서 넓히면 41)이다.
  - ID는 `G12C-{P}-{F}[-{O|U|T}]`다.
  - 독립 oracle: excepthook 0, 안내 토큰, restore spy와 초점 규칙, 추가 쓰기 0, 세션·표시 일치, 콤보·표시 일치, tick 뒤 `_tick` 나머지 실행.
  - 최소 변이는 10개다.
- **수정 파일(정확 4):**
  - `ui/content.py`
  - 새 시험 모듈 1개
  - `g12-basis-a11y-cases.md` 절
  - `g12-basis-a11y-review.md` 절

## 5. root 결정 요청(`scope-draft.md` §6)

1. **Q1:** D·E를 넣을지. 권고는 포함이다.
2. **Q2:** 예외 집합. 기본은 `(KeyError, StateConflict, ValidationError)`이고, KeyError는 필수다.
3. **Q3:** OBS-3 content 부분을 포함할지. 권고는 포함이다.
4. **Q4:** 다른 세션 전환 실패 시 화면. 권고는 비우고 안내하는 것이다.
5. **Q5:** 시험 위치. 권고는 새 모듈이다.
6. **Q6:** 순서. content.py를 쓰는 단위와 직렬로 하고, 공개는 U2 뒤다.
7. **Q7:** 진행 중과 완료를 문구로 구별할지. 권고는 구별하지 않는 것이다.
8. **Q8:** 폴더만 있음 선택(T8)을 G-P12c에 넣을지. 권고는 포함이다.

## 6. 미검증

- **gone:** 실제 thread pool A, R16 tree, 앱 재시작 뒤의 gone, 잔여와 겹친 경우는 실행하지 않았다.
- **tick:** 대기 재시도 흐름(1265), 실행 중 unlink 실패로 잔여가 남는 경우, 녹음 중 tick 실패, 정책 콤보 `activated` 경로, R16 tree는 실행하지 않았다.
- **빈도:** A 경쟁 창 길이와 실제 빈도는 측정하지 않았다.
- **기타:** 실제 GUI 클릭, 창 모드 stderr, Windows 실장비는 실행하지 않았다.

## 7. 실행·규칙

- **1차 재현:** 이 세션이 직접 했다. 시험 프로세스는 한 번에 1개였다.
- **보강:** 하위 에이전트 2개(gone, tick)가 동시에 돌았고, 각자 시험 1개씩 썼다. 실행 전마다 메모리를 확인했다. 최저값은 RAM 8.4 GB, 커밋 여유 4.1 GB였다. 결론은 이 세션이 다음으로 직접 확인했다: 코드 줄(library 1041·1139, store 450, main 774~785·1414~1421·768~773, ai_bridge 1388~1391), 각 junit, 대표 JSON.
- **보고서 파일:** 두 에이전트는 하네스 규칙에 따라 보고서 .md를 쓰지 않았다. 요지는 이 보고서에 옮겼다.
- **정리:** 사본 tree와 scratchpad 임시 폴더는 모두 지웠다.
- **쓰기:** `build/g-p12c/` 안과 scratchpad만 썼다. r19b의 OBS1 r2b 정정은 `build/gs-p01-obs1-fix/r2/` 안에서만 했다.
- **쓰지 않은 것:** 공유 src/tests/docs, 배정표, Git, Claude 자동 메모리.
- **외부 호출:** 실음성, 장치, 모델, 네트워크는 0이다.
