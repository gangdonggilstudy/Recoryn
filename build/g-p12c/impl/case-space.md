# G-P12c 경우의 수 — ContentPanel slot의 삭제 계열 읽기 실패(G12R-11, S3)

- **상태:** 구현 작성자 경우의 수 r1. 코드보다 먼저 썼다. 공개 때 `docs/testing/g12-basis-a11y-cases.md`의 G-P12c 절로 옮긴다.
- **작성:** rcy-claude-pa(w5:pA), 구현 작성자(root 배정 r28). 범위 작성자는 rcy-claude-p8이다. 자기 최종 승인 0.
- **근거:**
  - 범위 `build/g-p12c/scope-draft.md`(`a18a1ef4…`)
  - root 평가 `root-eval/eval.md`
  - 판정 `decisions-r1.json`(`20793aeb…`): 8건 권고 채택, 조건 포함
- **BASE:** main `ddbb909`. `src/recoryn/ui/content.py`(961줄), `ui/ai_bridge.py`, `ui/main.py`는 4d7b297과 같다. 행 번호는 이 BASE 기준이다.
- **G12 census 밖의 별도 family다(root Q5 조건).** ID는 `G12C-*`이고, 분모·유일성은 새 모듈 안의 자체 census가 단언한다. `tests/property/test_basis_a11y_case_space.py`(`G12-*` 2,555행)는 바꾸지 않는다.

## 1. 요구와 실패 계약

ContentPanel이 GUI thread에서 store를 읽는 Qt slot·completion callback에서, 삭제 계열 읽기 실패가 **slot 밖으로 나가지 않는다**. 각 경계는 다음을 지킨다.

- **R1 예외 집합(Q2):** `(KeyError, StateConflict, ValidationError)`. 같은 파일의 기존 처리 5곳과 같다.
  - `OSError`와 `sqlite3.Error`는 다른 실패 계약이라 잡지 않는다. 이 둘이 content 내부 slot(A·B·D·E)에서 여전히 나가는 문제는 관찰 OBS-G12C-1(S3, 소유 후보 P10)로 남긴다.
- **R2 안내(Q7 조건):** 영역 위젯에 세 갈래 사실 문구를 쓰고 announcer로 1회 알린다. 요약 경계는 `candidate_info`, 전사 경계는 `status`다.

  | 예외 | 문구 토큰(손) | 금지 토큰 |
  |---|---|---|
  | `StateConflict` | "삭제됐거나 삭제가 진행 중" | — |
  | `ValidationError` | "삭제 이력을 확인할 수 없어" | — |
  | `KeyError` | "찾을 수 없습니다" + "목록이 바뀌었을 수 있습니다" | "삭제"(C3는 삭제된 세션이 아니다, F6) |

  - 이미 commit된 쓰기 뒤의 실패에는 사실 접두를 붙인다. A는 "요약 선택은 저장됐습니다", E는 "편집은 저장됐습니다"다. 실패로 단정하지 않는다.
- **R3 초점:** A만 확인 창 opener로 초점을 돌려준다(`FocusReturn.restore`). 예외 여부와 무관하게 정확히 1회이고, `finally`에서 한다. 다른 경로는 초점을 옮기지 않는다.
- **R4 상태 일치**
  - **C1(같은 세션 poll 실패):** 표시 중인 revision, 표 행, 버전 콤보를 유지한다.
  - **C2(다른 세션 전환 실패, Q4):** 새 세션 id를 유지한 채 비운다(표시 불가 상태). 전사 None, 버전 콤보 비움, 요약 None, 후보 비움으로 두고 안내한다.
    - 안내는 `show_transcript(None)`의 "전체 전사를 실행하세요"보다 뒤에 쓴다(Q4 (a)).
    - 그래서 status에 전사 실행 권유가 남지 않는다.
  - **B(버전 콤보 실패):** 콤보를 표시 중인 revision의 index로 되돌린다(`_loading` guard).
  - **read-before-assign(Q3):** load는 store 읽기 3개(`active_transcript`, `list_revisions`, `selection_state`)를 끝낸 뒤에만 상태를 바꾼다. 상태는 `show_ai_status` 대기 문구, view_generation, 열람 상태, `session_id`다.
- **R5 쓰기 0:** 경계는 store 쓰기를 하지 않는다.
- **R6 alert 분리(GS-P01c):** 안내는 패널의 `status`·`candidate_info`에만 쓴다. `MainWindow.warning` 쓰기는 0이다.
- **두 표시 불가 상태의 정의(Q4 (b)):**
  - GS-P01b AP-1(`main.py:1061-1063`): `panel.session_id=None`, 전사 None, 요약 None. 선택 slot이 실패했거나 삭제된 세션이 선택에서 빠졌을 때다.
  - G-P12c C2: 새 id를 유지한 채 비우고 안내한다. 목록이 이미 그 세션을 선택했기 때문이다.
  - 두 상태 모두 이전 세션 내용을 다른 id 아래 남기지 않는다.

## 2. 인자와 동치류

| 인자 | 동치류 | 근거 |
|---|---|---|
| P 경로 | A `select_candidate`.done / B `_version_changed` / C1 같은 세션 load / C2 다른 세션 전환 load / C3 폴더만 있음 선택 뒤 tick load / D `select_version` 읽기 / D2 `select_version` 완료 콜백 load(F7) / E `_edited`.saved | 범위 §1, eval F7 |
| F 결함 | NONE(대조) / INTENT(`StateConflict` 의도) / HISTORY(실제 `.tmp-` 잔여 → `ValidationError(DHU)`) / GONE(삭제 완료: A·C2·E는 StateConflict, B는 `KeyError(revision_id)`) / MISSING(catalog 행 없음 → `KeyError`) / OUTSIDE(집합 밖 `RuntimeError`) | 범위 §5, eval K1·K2 |
| O 완료 전달(A) | 분리 fake 콜백 / REAL(실제 `DesktopAI.operation` thread pool, Event로 순서 강제) | 재현 A-REAL |
| U 초점(A) | 옮기지 않음(핵심 A행) / MOVED(확인 뒤 사용자가 초점을 옮김 → 현재 초점 유지) | `FocusReturn.restore` |
| T tick 전달 | 공개 호출(`panel.load`·버튼·콤보 직접) / T(실제 `MainWindow._tick` → `DesktopAI.tick`, `QTimer.singleShot(0, window._tick)` slot) | eval K6, §6 OBS1-FIX "행 번호가 아니라 timer나 공개 호출로" |

## 3. 분모와 유일 ID(32행)

| 가족 | 행 | 수 |
|---|---|---:|
| 핵심 | {A, B, C1, C2, D, E} × {INTENT, HISTORY} | 12 |
| 대조 | {A, B, C1, C2, D, E} × NONE | 6 |
| gone | {A, B, C2, E} × GONE | 4 |
| A 실제 pool | A × {INTENT, HISTORY} × REAL | 2 |
| A 초점 | A × {INTENT, HISTORY} × U-MOVED | 2 |
| C3 | C3 × MISSING × T(실제 MainWindow: inventory DIRECTORY_ONLY 선택 → tick) | 1 |
| T | C1 × {INTENT, HISTORY} × T(실제 `_tick`) | 2 |
| 집합 밖 | A × OUTSIDE(restore 1회, K1), C2 × OUTSIDE(세션·표시 일치, OBS-3 없음, K2) | 2 |
| D2 | D2 × INTENT(완료 콜백 load) | 1 |
| **합계** | | **32** |

- **ID 형식:** `G12C-{P}-{F}[-{O|U|T}]`
  - 예: `G12C-A-INTENT`, `G12C-A-INTENT-REAL`, `G12C-A-HISTORY-U-MOVED`, `G12C-C1-INTENT-T`, `G12C-C3-MISSING-T`, `G12C-A-OUTSIDE`, `G12C-D2-INTENT`
  - T 접미 덕분에 실제 `_tick` 행이 C1 핵심 행과 겹치지 않는다(F4).
  - 모듈의 고정 ID 목록과 `len(set) == 32`로 유일성을 단언한다.
- **넓은 Q2 대안(채택하지 않음):** X × P 12행을 더하면 44행이다.

## 4. 독립 oracle(손 기대값. 제품의 경계 helper·문구 상수 import 금지)

**공통.**
- `sys.excepthook` 기록 0. OUTSIDE 행만 1이다(집합 밖은 나가는 것이 계약).
- 영역 위젯 문구는 §1 R2의 손 토큰으로 본다.
- announcer spy의 `CONTENT_UNREADABLE` 알림은 결함 행에서 1회, 대조 행에서 0회다.
- 초점 위젯이 바뀌지 않는다(A를 뺀 행).
- **store 쓰기 0:** ContentStore 쓰기 함수 spy와 raw DB 행 수, `state_version` 차이로 본다. 사건 뒤 추가 쓰기가 0이어야 한다.

**경로별.**
- **A:** restore spy가 정확히 1회이고, 대상은 U 규칙을 따른다. commit 사실은 다음처럼 본다.
  - INTENT: 읽기 전용 raw SQLite로 선택이 commit됐음을 확인한다.
  - HISTORY: 잔여를 지운 뒤 store로 원본을 읽는다.
  - GONE: 추가 쓰기 0만 본다(K7).
- **B:** 콤보 index가 표시 revision과 같다. 표시 revision은 바뀌지 않는다.
- **C1:** 표시 revision id, 표 행 수, 콤보 항목이 사건 전과 같다(K5).
- **C2:** `panel.session_id == 새 id`, revision None, 표 행 0, 콤보 0, 요약 후보 0이다. status에 안내 토큰이 있고 "전체 전사를 실행하세요"는 없다(K11).
- **C2-OUTSIDE:** 예외가 나가도 `panel.session_id`와 표시 revision의 session이 같다(이전 세션 그대로, OBS-3 없음).
- **D:** operation 시작이 0이다.
- **D2:** 완료 콜백 load 뒤 C1과 같은 표시 유지와 안내.
- **E:** 편집 commit 사실 접두 토큰이 있다. INTENT는 raw DB에 편집 revision이 있음을 확인한다.
- **T행(K6, 판별 oracle을 ai_bridge 안쪽에 둔다):**
  - 결함 tick 1회 안에서 `panel.load` spy 1회, 그 뒤 `show_ai_status` spy 1회 이상, `_live_tick` spy 1회, 패널 status 안내 토큰, `MainWindow.warning` 문구 불변을 본다.
  - main.py `_tick` 나머지의 실행은 보조 관측으로만 기록하고 단언하지 않는다. GS-P01b C-R4나 X1-TICK-FIX의 순서 변경·격리가 공개되면 G-P12c 없이도 성립하기 때문이다.
- **C3:** 위 T 관측에 더해, 안내가 KeyError 문구이고 "삭제"가 없다. 패널은 새 id(`f`)의 비운 상태다.

## 5. 경쟁 순서(K10)

A의 DAG는 {W 쓰기 commit → F 완료 콜백}이고, I(삭제 의도 기록)가 들어갈 자리는 셋이다.
- **W < I < F(결함 순서):** REAL 2행이 Event로 강제한다.
- **I < W:** 쓰기 자체가 의도에 막혀 `failed` 경로(`candidate_info` "요약을 선택하지 못했습니다")로 간다. 이번 계약 밖이고, 기존 failure 경로가 처리한다(행 없음, 근거 `select_candidate.failed`).
- **F < I:** 완료 콜백이 의도보다 먼저 끝나 결함이 없다. 대조 A-NONE과 같다.

## 6. 변이(필수 11)

| ID | 결함 주입 | 검출 행(예상) |
|---|---|---|
| MG-A | A 경계 제거 | A-INTENT·HISTORY·GONE·REAL·U |
| MG-B | B 경계 제거 | B-INTENT·HISTORY·GONE |
| MG-C | load 경계 제거 | C1·C2·D2·T·C3 |
| MG-D | D 경계 제거 | D-INTENT·HISTORY |
| MG-E | E 경계 제거 | E-INTENT·HISTORY·GONE |
| MG-F | A의 restore를 `finally`에서 원래 위치(경계 뒤 순차)로 | A-OUTSIDE(restore 0) |
| MG-R | read-before-assign 되돌림(읽기 전에 `session_id` 대입) | C2-OUTSIDE(OBS-3) |
| MG-V | B 콤보 되돌림 제거 | B 결함 행(index ≠ 표시) |
| MG-SC | 집합에서 StateConflict 제거 | INTENT·GONE(B 제외) 행 |
| MG-VE | 집합에서 ValidationError 제거 | HISTORY 행 |
| MG-KE | 집합에서 KeyError 제거 | B-GONE, C3 |

- **권장(선택):** MG-AN 알림 누락(모든 결함 행의 알림 1회 단언), MG-KM KeyError를 삭제 문구로 매핑(C3·B-GONE의 금지 토큰).
- **실행 방식:** 변이는 소유 사본에서 하나씩 적용한다. 정확히 1회 일치하는 구간 치환이어야 하고, INVALID(수집·import 오류, timeout)는 검출로 세지 않는다. 변이 묶음 실행은 HEAVY 요청이다.

## 7. BASE 판별과 결정성

- **결함 행:** BASE(ddbb909)에서 FAIL(slot 예외 또는 상태 불일치)하고 후보에서 PASS한다.
  - 대조 6행은 BASE에서도 PASS한다.
  - OUTSIDE 2행은 BASE에서도 예외가 나간다. A-OUTSIDE는 BASE에서 restore 0이라 FAIL한다. C2-OUTSIDE는 BASE에서 OBS-3이 생겨 FAIL한다.
- **결정성:**
  - 실제 thread pool 행은 worker Event로 순서를 강제한다.
  - `.tmp-` 잔여는 시험이 만들고 지운다.
  - 실제 `_tick` 행은 `window.timer.stop()` 뒤 `QTimer.singleShot(0, window._tick)`으로 한 번씩 구동한다.
  - 시간 상한은 술어 대기 deadline이며 단언 기준이 아니다.
- **시간 예산:** 모듈 60초 이하가 목표다. 동시 시험 프로세스는 2개 이하다.

## 8. 의존 관계(보고서에도 적음)

- **X1-TICK-FIX(p8, S1)와 GS-P01b C-R4:** `MainWindow._tick` 순서와 격리를 바꾼다. T행 oracle은 `DesktopAI.tick` 안쪽 관측이라 main.py 순서와 무관하게 판별력을 유지하도록 설계했다(§4). 결합 조사 결과는 `impl/coupling/`에 따로 적는다.
- **GS-P01b R4·R6:** G-P12c 뒤에는 `content.load`가 R1 집합을 내지 않는다. 그래서 GS-P01b의 주입 지점은 호출 지점(`ai_bridge.selection`·`tick` 또는 `panel.load` 자체)이어야 한다(eval §6).
- **GS-P03a·GS-P09:** 같은 파일이라 G-P12c 뒤에 직렬로 한다. U2 공개 tree에서 X1·X2 형과 gone 동작을 다시 확인한다.

## 9. 제외·미검증

- **E×T, A×T:** 완료 콜백은 tick 경로가 아니다.
- **D·C1 × GONE:** INTENT와 같은 예외·경계라 대표만 둔다(범위 §5).
- **D2 × HISTORY:** load 경계가 같으므로 C1·T의 HISTORY가 대표한다.
- **tick의 `_last_snapshot` 선대입(ai_bridge, G11b)과 OBS-4:** 범위 밖이다. G-P12c 뒤에도 실패한 load는 key가 바뀔 때까지 다시 시도하지 않는다.
- **넓은 Q2(OSError·sqlite3.Error):** 관찰 OBS-G12C-1로 둔다.
- **미실행:** 실제 GUI 클릭, 창 모드 stderr, Windows 실장비, U2 R16 tree
