# G-P12c 범위 초안 — 삭제 의도·삭제 이력 오류가 ContentPanel의 Qt slot 밖으로 나가는 결함(G12R-11, S3)

- **상태:** 범위 초안(DRAFT)이다. 제품·시험 코드 변경은 0이다. 구현은 나중에 다른 세션이 한다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r14(진단·재현·범위 초안), r15(일시 중단), r16(재개)이다.
- **BASE:** main `4d7b29756915d7a9b3be243be53d34a90f6e2546`. `src/recoryn/ui/content.py`는 961줄, sha256 `29c9978d…`이고, 마지막 변경은 `de27a81`(G-P12b)이다. 행 번호는 이 BASE 기준이다.
- **근거:**
  - `docs/collaboration/assignments.md` 532행(G12c/G-P12c PLANNED)
  - `docs/reviews/g12-basis-a11y-review.md` 357~365행(G12R-11 S3 OPEN)
  - `build/d06-onboarding/next-wave-survey.md` §3-4
  - GS-P01 판정(`build/gs-p01-contract/decisions-r1.json` GD-13, root eval `root-eval/eval.md` GD-13·R2)
  - 재현 `build/g-p12c/report.md`

## 1. 결함과 현재 코드(main 4d7b297, file:line)

결함의 모양은 하나다. ContentPanel이 GUI thread에서 store를 예외 처리 없이 읽는 Qt slot 또는 completion callback에서, 세션에 삭제 의도가 있거나(`StateConflict("Session has a deletion intent")`) 삭제 이력을 검증할 수 없으면(`ValidationError("DELETION_HISTORY_UNAVAILABLE")`, `.tmp-` 잔여) 그 예외가 slot 밖으로 나간다. 출처는 `ContentStore._live`(`content/store.py` 364~382) → `Library.get_session` → `Library._live`(`storage/library.py` 1124~1139)다. 잘못된 쓰기는 0이고 앱도 계속 돈다(PySide가 예외를 출력한다). 남는 문제는 세 가지다. 안내가 없고, 화면 상태가 어긋나며, 초점 복원이 건너뛰어진다.

| 경로 | 위치 | 예외 처리 없이 부르는 store 읽기 | 사용자에게 보이는 결과 |
|---|---|---|---|
| **A** 요약 후보 선택 완료 콜백 | `select_candidate` 539~620 → `done` 587~604 → 603 `_refresh_candidates()` → 355 `selection_state`(358 `list_revisions`, 350 `active_summary`) | 실제 앱에서는 `DesktopAI.operation`의 `finished` slot(`ui/ai_bridge.py` 407~422, 421 `done(value)`) 안이다 | 604 `focus.restore`가 건너뛰어진다. 확인 창이 `restore=False`이므로 초점이 돌아오지 않는다. 쓰기는 의도 전에 commit됐는데도 안내가 없고, 후보 안내 문구는 이전 그대로다 |
| **B** 전사 버전 콤보 | `_version_changed` 674~676(144 `currentIndexChanged`) → `store.transcript` | — | 콤보는 바뀌었는데 표시 전사는 그대로다. 안내가 없다 |
| **C** poll의 load | `load` 288~342: 311 `self.session_id = session_id` **선대입**(OBS-3) 뒤 312 `active_transcript`, 315 `list_revisions`, 339 `_refresh_candidates` | 실제 앱에서 막히지 않은 호출자는 **tick뿐**이다: 250 ms timer → `MainWindow._tick`(`main.py` 1414~1421, `ai_bridge.tick()`을 예외 처리 없이 부름) → `DesktopAI.tick` 1388~1391(`_last_snapshot = key`를 먼저 대입한 뒤 `panel.load`). 선택 경로 `DesktopAI.selection`(468~474)은 `main.py` 774~785가 `(KeyError, ValueError, OSError)`로 감싸 패널을 끄고 안내한다(repro2/tick T5) | 같은 세션이면 안내가 없다. 다른 세션으로 바꾸면 패널은 새 세션 id를 갖는데 이전 세션의 전사를 계속 보여 준다(OBS-3). **tick이 실패하면 `MainWindow._tick`의 나머지(녹음 관찰, 미터, 삭제 대기 표시)와 AI 상태 블록이 그 tick에서 건너뛰어진다.** key가 그대로면 다시 load하지 않으므로 AI 상태가 갱신되지 않는다(repro2/tick T1~T3) |
| **D** "이 버전 선택" 버튼(새로 찾음) | `select_version` 678~687(147 `clicked`) → 681 `active_transcript` | — | 안내 없이 아무 일도 일어나지 않는다 |
| **E** 전사 편집 완료 콜백(새로 찾음) | `_edited` 689~733 → `saved` 700~712 → 706 `self.load`, 709 `transcript`, 710 `active_transcript` | completion callback 안이다(A와 같은 구조) | 편집은 commit됐고 플래그도 풀렸지만, 화면 갱신과 안내가 없다 |

- **fault 없이 열리는 C의 계기(repro2/tick T8, 새로 찾음):** 목록의 "폴더만 있음"(DIRECTORY_ONLY) 항목을 선택하면, 선택 경로는 패널을 끄고 반환한다(`main.py` 768~773). 그러나 tick은 그 상태를 확인하지 않는다. 다음 tick에서 `load`가 `KeyError(session_id)`를 slot 밖으로 내고, OBS-3(패널 세션 f, 표시는 이전 세션)도 생긴다. 사용자의 평범한 선택만으로 결정적으로 생긴다.
- **실제 앱에서 삭제 의도를 만드는 곳:** 창의 삭제(`main.py` 1025)와 대기 재시도(1265)뿐이고, 둘 다 `window.operation` 안이다. 창 삭제 흐름(T6)에서는 진행 중 busy guard가 load를 미루고, 끝나면 선택이 해제돼 load가 일어나지 않는다. 다른 프로세스는 `.writer.lock`으로 막힌다(코드 근거). A의 경쟁은 AI lane(`DesktopAI.operation`)과 창 lane(`window.operation`)이 별개라 삭제를 AI 선택 쓰기와 동시에 할 수 있을 때 생긴다.
- **이미 처리된 지점(참고):** `_candidate_changed` 465·470, `select_candidate` 549, `_note_active` 426, `_show_summary` 807, `_claim_clicked` 919는 `(KeyError, StateConflict, ValidationError)`를 잡는다.
- **worker thread 쪽:** 612, 685, 721, 957 lambda와 write는 operation의 failure 경로를 탄다. 범위 밖이다.
- **열거 방법:** content.py의 `self.store.*` 호출을 AST로 전수 분류했다(report §2).

## 2. 재현(요약, 상세는 report)

- 재현 모듈 `repro/test_gp12c_repro.py`는 14행이다. 각 행은 main에서 관측된 결함을 단언하므로, PASS가 곧 REPRODUCED다.
- main 결과: 10행판 6회 60/60, 14행판 4회 56/56.
- U2 R16 정확 tree `2e38575`: 10행판·14행판 모두 PASS였고, 예외 종류도 main과 같다.
- **A의 실제 경쟁 순서:**
  - 실제 `DesktopAI.operation`과 `QThreadPool`을 썼다.
  - worker의 `select_summary_candidate`가 commit한 뒤 Event로 멈춘다. 그동안 GUI thread가 삭제 의도를 기록하고 worker를 풀어 준다. 그러면 `finished` slot에서 `done`이 불린다.
  - 결과: slot 밖 예외 1, `FocusReturn.restore` 호출 0, bridge busy False, `_tasks` 0이다.

## 3. 최소 수정 방향(권고)

**원칙.** 각 slot·completion 경계에서 삭제 계열 예외를 안내 문구로 바꾼다. 초점 복원은 예외와 무관하게 유지한다(`try/finally`). 화면 상태는 어긋나지 않게 둔다. store, ai_bridge, main.py는 바꾸지 않는다.

1. **경계 helper 1개(content.py 내부 private):** 정해진 예외 집합을 잡아 영역별 안내 위젯에 문구를 쓰고 announcer로 알린다. 영역은 요약이 `candidate_info`, 전사가 `status`다. 문구는 사실만 담는다.
   - 의도·삭제 완료: "이 세션은 삭제됐거나 삭제가 진행 중이라 내용을 다시 표시하지 못했습니다"
     - 삭제가 끝난 세션도 `deleted_sessions` 행 때문에 같은 `StateConflict("Session has a deletion intent")`로 보고된다(`library.py` 1041 → 1139, `repro2/gone/`).
     - 그래서 예외만으로는 "진행 중"과 "완료"를 구별할 수 없다. 두 경우를 함께 덮는 문구로 둔다.
     - 구별이 필요하면 별도 상태 조회가 있어야 하므로 Q7로 남긴다.
   - B의 삭제 완료: revision 행이 CASCADE로 지워져 `KeyError(revision_id)`(`store.py` 450)가 난다. 같은 문구를 쓴다.
   - 이력 확인 불가: "삭제 이력을 확인할 수 없어 내용을 다시 표시하지 못했습니다"
   - 예외 집합은 §6 Q2에서 정한다.
2. **A:** `done`에서 `_refresh_candidates()`를 경계 안에 둔다. `focus.restore(self.summary_candidates)`는 `finally`로 옮긴다.
   - `selected is True`이면 CAS 쓰기가 이미 commit됐다. 그러니 "선택은 저장됐지만 목록을 다시 표시하지 못했다"는 사실을 안내한다. 실패로 단정하지 않는다.
3. **B:** `_version_changed`의 읽기를 경계 안에 둔다. 실패하면 콤보를 표시 중인 revision의 index로 되돌린다(`_loading` guard로 재귀를 막는다).
4. **C(OBS-3 content 부분 포함 시):** `load`의 읽기(`active_transcript`, `list_revisions`, `selection_state`)를 지역 변수로 먼저 끝내고, 모두 성공한 뒤에 `self.session_id`와 화면 상태를 바꾼다(read-before-assign).
   - 같은 세션 poll이 실패하면 표시 중인 내용을 유지하고 안내한다.
   - 다른 세션 전환이 실패하면 이전 세션 내용을 새 세션 이름 아래 남기지 않는다. 새 세션의 "표시 불가" 상태로 비우고 안내한다(Q4).
   - 이렇게 하면 `_refresh_candidates`의 355·358 읽기도 load 경계 안으로 들어온다.
5. **D:** `select_version`의 681 읽기를 경계 안에 둔다. 실패하면 operation을 시작하지 않고 안내한다.
6. **E:** `saved`의 갱신(706 load, 709, 710)을 경계 안에 둔다. 편집 플래그는 지금처럼 먼저 푼다. "편집은 저장됐지만 화면을 갱신하지 못했다"고 안내한다.
7. **제약:**
   - `_show_summary`의 시그니처와 의미를 바꾸지 않는다. GS-P01 C-R2 초기화가 `main.py:1060` 선례로 이 private API를 부른다(eval R2).
   - `ui/ai_bridge.py`, `ui/main.py`, `content/store.py`, `storage/*`는 바꾸지 않는다.

## 4. 다른 단위와의 경계

- **GS-P01(GD-13(a)):**
  - GS-P01은 `main.py` 호출 지점 격리와 패널 초기화만 맡는다. `content.py` 내부는 G-P12c다(GS-P01 r3 contract:44·:112 "ui/content.py 바꾸지 않음").
  - G-P12c 뒤에는 `content.load`가 §3-1의 예외 집합을 밖으로 내지 않는다. 그래서 GS-P01 b의 R4 행(선택 → `ai_bridge.selection` → `content.load`, X1·X2 × N)은 "selection slot 밖 예외 0과 안전한 상태"라는 **행동 oracle**로 쓰면 두 단위의 공개 순서와 무관하게 성립한다.
  - 예외 집합 밖(예: X5 Content 전용, Q2에서 넓히지 않으면 X6·X7)은 GS-P01의 main.py 호출 지점 격리가 맡는다.
  - `MainWindow._tick`의 `ai_bridge.tick()` 호출(`main.py` 1420)은 GS-P01 R6 호출 지점이다. G-P12c 뒤에는 load가 예외 집합을 내지 않으므로, tick 실패로 `_tick`의 나머지가 건너뛰어지는 문제도 그 집합에 대해서는 함께 사라진다.
  - 두 단위는 파일이 겹치지 않는다(content.py와 main.py). 공개 순서는 root가 정한다.
- **OBS-3(content.load와 ai_bridge.tick의 선대입):**
  - root eval R2는 "content 부분은 G-P12c 범위를 명시적으로 넓히거나 새 관찰 행으로 둔다"고 했다. 채택 기록은 없다.
  - 이 초안은 **content 부분(311)을 G-P12c에 포함**하기를 권고한다. 근거: (i) 같은 load 경계의 같은 예외에서 생긴다. (ii) C-OBS3 재현으로 화면 불일치가 확인됐다(패널 세션 t, 표시 전사 o). (iii) read-before-assign 하나로 함께 닫힌다.
  - ai_bridge 부분(`_last_snapshot` 선대입, `ai_bridge.py` 1388~1390)과 OBS-4(`guarded`의 매핑 불일치)는 G11b 소유로 남긴다.
  - 참고: G-P12c 뒤에도 tick은 실패한 load를 key가 바뀔 때까지 재시도하지 않는다(ai_bridge 쪽). 패널은 안내 상태로 남는다.
- **U2:**
  - U2는 `content/store.py`와 `storage/library.py`를 바꾼다. `ui/content.py`는 U2 23파일에 없다. 재현은 R16 tree에서도 같았다.
  - G-P12c는 store를 바꾸지 않으므로 파일 겹침은 0이다. 공개는 U2 뒤로 하고 BASE를 다시 맞춘다(survey §1-3).
- **같은 파일 단위:** `ui/content.py`를 쓰는 GS-P03, 장래 GS-P09와는 직렬로 진행한다(survey §1-5).

## 5. 경우의 수 초안

**인자와 동치류.**

| 인자 | 동치류 | 근거 |
|---|---|---|
| P 경로 | A done / B combo / C1 같은 세션 poll load / C2 다른 세션 전환 load(OBS-3) / C3 폴더만 있음 선택 뒤 tick load(KeyError, fault 없음) / D 버전 선택 버튼 / E 편집 완료 | §1, repro2/tick |
| T tick 전달(C) | timer slot에서 `panel.load` / 실제 `MainWindow._tick` → `DesktopAI.tick` | repro2/tick |
| F 결함 | none(대조) / intent(`StateConflict`) / history(`ValidationError(DHU)`, 실제 `.tmp-`) / gone(삭제 완료 뒤. A·C·D·E는 intent와 같은 `StateConflict`, B는 `KeyError(revision_id)`) | `ContentStore._live` → `Library._live` 1139(`_writer_intent` 1041이 `deleted_sessions` 행을 의도로 봄), `store.py` 450. 실측은 `repro2/gone/`. `CONTENT_SESSION_DELETED`·`MISSING`(store 375·382)에는 GUI 경로가 닿지 않는다 |
| X 예외 집합 밖 종류(Q2가 넓힐 때만) | `OSError` / `sqlite3.Error` | GS-P01 X6·X7 |
| O 완료 전달(A·E) | fake 분리 콜백 / 실제 DesktopAI thread pool(순서 강제) | 재현 A-REAL |
| U 초점(A) | 사용자가 초점을 옮기지 않음 → opener로 복원 / 옮김 → 현재 초점 유지 | `a11y.FocusReturn.restore` 규칙 |

**분모(권고안).**
- 핵심: P(6) × F{intent, history} = 12
- 대조(F=none): 6
- gone: P 중 4(A, B, C2, E). B는 예외 종류(KeyError)가 달라 꼭 둔다. A·C2·E는 문구 oracle(완료도 덮는 문구)용이다. D와 C1은 intent와 같은 예외·경계라 대표만 둔다.
- A 실제 thread pool: × F{intent, history} = 2
- A 초점 U: 2
- OBS-3 C2 상태 단언: C2 행에 포함한다
- C3 폴더만 있음(F=none, KeyError): 1
- C 실제 `_tick` 전달 × F{intent, history}: 2. oracle은 tick 뒤 `_tick`의 나머지(녹음 관찰·AI 상태 블록)가 돈다는 것이다
- **합계: 29행**
- Q2에서 예외 집합을 넓히면 X × P = 12를 더해 **41**이 된다.

**유일 ID:** `G12C-{P}-{F}[-{O|U}]`(예: `G12C-A-INTENT-REAL`, `G12C-C2-HISTORY`).

**독립 oracle(손 기대값, 제품 helper import 금지).**
- `sys.excepthook` 기록 0
- 영역별 안내 위젯 문구: 손으로 쓴 단어 토큰
- `FocusReturn.restore` spy 호출 수 1과 U 규칙에 따른 초점 위젯
- 추가 store 쓰기 0: store 쓰기 함수 호출 counter
- C2: `panel.session_id`와 표시 revision의 session이 같거나, 표시가 비어 있다
- B: 콤보 index == 표시 revision
- A·E: commit 사실 안내(문구 토큰)와 실제 DB 상태(fault 제거 뒤 원본 읽기)가 일치

**결정성:**
- 실제 thread pool 행은 worker Event로 순서를 강제한다(재현 A-REAL 방식).
- `.tmp-` 잔여는 시험이 만들고 지운다.
- 시간 상한은 술어 대기 deadline이며 단언 기준이 아니다.

**변이(권고 최소):**
- A·B·C·D·E 경계 각각 제거(5)
- A의 `finally` 복원을 원래 위치로 되돌림(1)
- C의 read-before-assign을 되돌림(1, OBS-3)
- B의 콤보 되돌림 제거(1)
- 예외 집합에서 StateConflict·ValidationError 각각 제거(2)
- 합계 10개. Q2에서 넓히면 2개를 더한다.

**BASE 판별:** 결함 행은 BASE에서 FAIL(slot 예외)하고 수정본에서 PASS한다. 대조 행은 BASE에서도 PASS한다.

## 6. root 결정 요청

| Q | 질문 | 권고 |
|---|---|---|
| Q1 | 새로 찾은 D(버전 선택 버튼)와 E(편집 완료)를 G-P12c에 넣는가 | **넣는다.** 같은 파일, 같은 기제, 같은 고침 모양이다. 넣지 않으면 G12R-11이 CLOSED가 돼도 같은 결함이 남는다 |
| Q2 | 경계가 잡을 예외 집합 | content의 기존 처리와 같은 `(KeyError, StateConflict, ValidationError)`를 기본으로 권고한다. KeyError는 빼면 안 된다. B의 삭제 완료가 `KeyError`로 나기 때문이다(`repro2/gone/`). combo·done·버튼처럼 main.py 호출 지점이 없는 content 내부 slot에서는 `OSError`·`sqlite3.Error`도 slot 밖으로 나간다. 그래서 OBS1-FIX read model과 같은 `(KeyError, ValueError, OSError, sqlite3.Error)`로 넓히는 안도 타당하다. 이 경우 문구를 "내용을 읽지 못했다"로 일반화한다. 결정이 필요하다 |
| Q3 | OBS-3 content 부분(311 선대입)을 G-P12c에 넣는가(배정표 G-P12c 행 범위 확대) | **넣는다**(§4). ai_bridge 부분과 OBS-4는 G11b로 둔다 |
| Q4 | 다른 세션 전환 load 실패 때 화면 | 새 세션의 "표시 불가" 상태로 비우고 안내한다(권고). 이전 세션 내용을 유지하는 안은 세션 id가 어긋나므로 권고하지 않는다 |
| Q5 | 시험 위치 | 새 모듈 `tests/ui/test_content_deletion_slots_ui.py`를 권고한다. `test_basis_a11y_ui.py`(1254, HEAVY)에 더하면 실행이 무거워지고, `test_content_ui.py`는 fixture 모양이 다르다 |
| Q6 | 순서 | content.py를 쓰는 GS-P03·GS-P09와 직렬로 한다. GS-P01b와는 파일이 다르므로 병행할 수 있다. 공개는 U2 뒤다 |
| Q7 | 안내 문구가 "삭제 진행 중"과 "삭제 완료"를 구별해야 하는가 | **구별하지 않는다**(권고). 같은 예외로 보고되므로 "삭제됐거나 삭제가 진행 중"으로 함께 덮는다. 구별하려면 경계에서 삭제 상태를 추가로 읽어야 하고, 그 읽기도 같은 이유로 실패할 수 있다 |
| Q8 | fault 없이 생기는 C3(폴더만 있음 선택 뒤 tick load `KeyError`, repro2/tick T8)를 G-P12c에 넣는가 | **넣는다**(권고). load 경계가 KeyError를 잡으면 함께 닫히고, 사용자의 평범한 선택으로 결정적으로 생긴다. tick이 폴더만 있음 상태를 load하지 않게 하는 고침은 ai_bridge(G11b) 쪽이라 관측으로 넘긴다 |

## 7. 수정 파일 목록(예정, 정확 4)

| 파일 | 변경 |
|---|---|
| `src/recoryn/ui/content.py` | 경계 helper 1개, A·B·C·D·E 경계, load read-before-assign(Q3), 안내 문구 |
| `tests/ui/test_content_deletion_slots_ui.py`(신규, Q5) | §5 행(26 또는 38) |
| `docs/testing/g12-basis-a11y-cases.md` | G-P12c 절 추가(입력 분할, 분모, ID, oracle, 변이) |
| `docs/reviews/g12-basis-a11y-review.md` | G-P12c 절 추가. G12R-11 종결 근거와 비작성자 검토 기록 |

- 배정표 행은 U2 소유이므로 나중 문서 commit에서 갱신한다(survey §1-2).
- HEAVY `test_basis_a11y_ui`(1254)는 content.py를 쓰는 기존 모듈이다. 공개 전 실행 여부는 root가 정한다.

## 8. 미검증·한계

- 실제 MainWindow `_tick` → `DesktopAI.tick` 전체 경로는 repro2/tick에서 재현했다. 12행판 3회 36/36, 10행판 4회 40/40이다. 변이 대조(1391 load를 감쌈)에서는 결함 9행이 FAIL하고 대조 3행이 PASS했다.
- 창 삭제 흐름(T6)과 시작 시 잔여(T7)는 막힌다. 실행하지 않은 것: 대기 재시도 흐름(1265), 실행 중 unlink 실패로 잔여가 남는 경우, 녹음 중 tick 실패, R16 tree.
- gone(삭제 완료 뒤) 동치류는 6경로에서 재현했다(`repro2/gone/`, 21행 × 3회). 실제 thread pool A, `DesktopAI.selection`, U2 R16 tree, 앱 재시작 뒤의 gone, gone과 잔여가 겹치는 경우는 실행하지 않았다.
- 실제 GUI 클릭, 창 모드 stderr, Windows 실장비는 미실행이다.
