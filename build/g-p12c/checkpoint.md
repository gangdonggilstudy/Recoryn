# G-P12c 체크포인트

## 갱신 5(보강 완료: REPRODUCED · DRAFT_READY, r19 보강판)

- **최종 산출물:**
  - `report.md` `dfac1d5b376e361e2fc020de6380d637d788b84e4b76d76973eb3ff734353795`(13625 B)
  - `scope-draft.md` `a18a1ef42220b234e4f3ab8db98c88a4c003d6af6f48f6a9647121053805f913`(18923 B)
- **보강 결과:**
  - `repro2/gone/`: 21행 × 3회 = 63/63
  - `repro2/tick/`: 12행 × 3회 = 36/36, 10행 × 4회 = 40/40, 변이 대조 FAIL 9 / PASS 3
  - 두 결과를 직접 확인한 뒤 반영했다.
- **이전 판 대비 바뀐 점:**
  - C 경로의 실제 호출자는 tick뿐이다. 선택 경로는 main.py 774~785가 막는다.
  - tick 실패는 `_tick`의 나머지를 건너뛴다.
  - T8(폴더만 있음 선택)을 새로 찾았다.
  - gone은 intent와 같은 예외이고, B만 KeyError다.
  - 분모를 29행으로 고쳤다.
  - root 결정은 8건(Q1~Q8)이다.
- 사본 tree와 scratchpad 임시 폴더는 모두 지웠다.
- root 결정을 기다린다.

## 갱신 4(r19b 처리 뒤 미검증 보강 시작)

- OBS1-FIX r2b 문서 정정을 끝냈다(`40dca2c6…`).
- report §6의 미검증 2건을 하위 에이전트 2개로 병렬 진행한다.
  - `repro2/tick/`: 실제 MainWindow `_tick` → `DesktopAI.tick` 전체 경로
  - `repro2/gone/`: 삭제 완료 뒤 동치류, 경로 A~E
- 결과를 직접 확인한 뒤 report.md와 scope-draft.md를 보강한다(hash가 바뀐다).
- 기존 report `b517c949…`과 scope `68bcdfeb…`는 보강 전 판이다.

## 갱신 3(root r19 수신)

r19는 "checkpoint에서 재개"였다. 갱신 2에서 이미 완료했으므로 다시 실행하지 않았다. 확인한 것은 다음과 같다.
- main은 여전히 `4d7b297`이고 `ui/content.py`는 `29c9978d…`로 그대로다.
- 산출물 hash는 갱신 2와 같다: report `b517c949…`, scope-draft `68bcdfeb…`, 재현 모듈 `491ab610…`.
- 남은 미검증 항목은 report §6에 있다(실제 `_tick` 전체 경로, gone 동치류, 빈도, 실장비). root가 원하면 하위 에이전트로 닫는다.

## 갱신 2(완료: REPRODUCED · DRAFT_READY)

- 산출물:
  - `report.md`(`b517c949…`)
  - `scope-draft.md`(`68bcdfeb…`)
  - `repro/`: 모듈 `491ab610…`, 실행기, logs, out
- 사본 tree(`run/`)와 scratchpad 임시 폴더는 삭제했다.
- root 결정 Q1~Q6을 기다린다.

## 갱신 1(root r16 재개 뒤, OBS1-FIX r2 REVIEW_READY 다음)

- **재현 완료.** 재현 모듈은 `repro/test_gp12c_repro.py`(최종 `491ab610…`, 14행)이고, 실행기는 `repro/run.sh`다. 기록 위치는 `repro/logs/`, `repro/out/`다.
  - main 4d7b297:
    - 10행판 6회: 60/60. 2~6회의 out JSON은 중복이라 지웠고, log와 junit은 남겼다.
    - 14행판 4회(main-7~10): 56/56.
  - U2 R16 tree `2e38575`: 10행판 1회와 14행판 1회 모두 PASS다. 예외 종류도 main과 같았다.
  - 행 구성:
    - A: 선택 완료 콜백. fake와 실제 DesktopAI 순서 강제, 각각 intent·DHU.
    - B: 버전 콤보. intent·DHU.
    - C: poll load(intent·DHU), DesktopAI.selection, OBS-3 세션 전환.
    - D: 이 버전 선택 버튼. 새로 찾은 경로다.
    - E: 편집 완료 콜백. 새로 찾은 경로다.
- **다음 할 일:** `scope-draft.md`와 `report.md`를 쓰고, 사본 tree(`run/`)를 지운다.

## 최초 기록(root r15 지시로 일시 중단, 2026-12-23)

작성자는 rcy-claude-p8(w5:p8, Claude)이다. 배정은 root r14 G-P12c-DIAG-SCOPE였다. root r15가 S1 단위 GS-P01-OBS1-FIX r2를 먼저 하라고 지시해 여기서 멈춘다.

**상태:** (1) 현재 코드 확인은 대부분 끝났다. (2) 재현 시험, (3) 수정 방향, (4) 경우의 수와 범위 초안은 시작하지 않았다. 사본 tree, 시험, 하위 에이전트는 0이다. 이 폴더의 파일은 이 체크포인트뿐이다.

## 1. 확인한 것(main `4d7b297`, 직접 읽음)

- `src/recoryn/ui/content.py`의 마지막 변경은 `de27a81`(G-P12b)이다. 4d7b297 blob은 961줄, sha256 `29c9978d…`이고, 배정표 G-P12b 행의 content.py hash와 같다.
- **경로 (a) 선택 완료 콜백:** `select_candidate`(539~620행) → `done`(587~604행) → 603행 `self._refresh_candidates()` → 355행 `self.store.selection_state(session_id)`다.
  - 예외 처리가 없다. 604행 `focus.restore(self.summary_candidates)`가 건너뛰어진다.
  - 실제 앱에서는 `DesktopAI.operation`의 `finished` slot(`ui/ai_bridge.py` 407~422행, 421행 `done(value)`)이 `done`을 부른다. `busy=False`는 409행에서 done보다 먼저 일어나므로 busy가 고착되지는 않는다.
- **경로 (b) 버전 콤보:** `_version_changed`(674~676행)가 예외 처리 없이 `self.store.transcript(...)`를 부른다. 연결은 144행 `currentIndexChanged`다.
- **경로 (c) poll의 load:** `load`(288~342행)는 311행에서 `self.session_id = session_id`를 먼저 대입하고(OBS-3), 312행 `active_transcript`, 315행 `list_revisions`, 339행 `_refresh_candidates`를 예외 처리 없이 부른다.
  - 호출자는 `DesktopAI.tick`(1354행~, `not self.busy and not self.window.busy`일 때 `_last_snapshot = key` 뒤 `panel.load`)과 `DesktopAI.selection`(468~474행)이다.
  - `_last_snapshot`을 먼저 대입하는 것은 ai_bridge 쪽 OBS-3이며, G11b 소유다.
- **예외의 출처:**
  - `ContentStore._live`(`content/store.py` 364~382행)가 `library.get_session`을 부른다.
  - `Library._live`(`storage/library.py` 1124~1139행)는 삭제 의도가 있으면 `StateConflict("Session has a deletion intent")`를 낸다. journal 검증이 실패하면 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`(`.tmp-` 잔여, OBS-1 계열)를 낸다.
  - 따라서 같은 세 경로에서 ValidationError(DHU)도 slot 밖으로 나갈 수 있다. 이 점은 재현으로 확인해야 한다.
  - 기존 처리(`_candidate_changed` 471행, `select_candidate` 550행, `_note_active` 427행, `_claim_clicked` 920행)는 `(KeyError, StateConflict, ValidationError)`를 잡는다.
- **U2 관계:**
  - U2 R16 정확 tree `2e38575`(parent fb6c500)은 `content/store.py`(+/− 284줄 규모)와 `storage/library.py`(+2918/−447 두 파일 합)를 바꾼다.
  - R16의 `ContentStore._live`는 `library._content_session_fence`를 부르고, `get_session`은 query-only proof와 재시도를 거친다.
  - R16 library에도 "Session has a deletion intent" StateConflict가 6곳 남아 있다. 재현은 4d7b297과 R16 tree 양쪽에서 해야 한다.
  - `ui/content.py`는 U2 23파일에 없다.
- **경계(GS-P01 GD-13(a)):**
  - GS-P01은 main.py 호출 지점 격리와 패널 초기화만 맡는다(`gs-p01-contract/decisions-r1.json` GD-13, `r3/contract.md`:44·:112 "ui/content.py 바꾸지 않음").
  - root eval R2는 다음을 권고했다. OBS-3 content 부분(`content.py:311`)은 G-P12c 범위를 명시적으로 넓히거나 새 관찰 행으로 둔다. ai_bridge 부분과 OBS-4는 G11b로 둔다. 이 권고의 채택 기록은 없다(GS-P01 r2 contract:213).
- **선례 probe:** `build/review-trees/g12b2-probe/`에 다음이 있다.
  - `probe_preexisting.py`: V·P 행. 출력은 둘 다 `StateConflict: Session has a deletion intent`다.
  - `probe_p12b.py`: DN 행, `Ops("split")`로 콜백을 분리한다.
  - 의도를 만드는 방법은 `jobs.create`·`bind_session`·`claim`으로 reader를 잡은 뒤 `library.delete_session`을 부르는 것이다.

## 2. 재개할 때 할 일

1. 메모리를 확인한 뒤 `build/g-p12c/`에 4d7b297 LF 사본을 만들고, 필요하면 2e38575 사본도 만든다.
2. 재현 모듈을 쓴다.
   - (a) split fake와 실제 DesktopAI.operation의 경쟁 순서 강제. worker 안 action이 쓰기 commit 뒤 Event로 멈추고, GUI thread가 의도를 만든 뒤 풀어 주면 `finished` slot이 의도 뒤에 처리된다.
   - (b) 콤보 변경
   - (c) tick과 selection의 load
   - 각각 StateConflict(의도)와 ValidationError(DHU)
   - 초점 복원 관측
   - slot 예외는 `sys.excepthook`으로 모은다. pytest-qt는 설치되어 있지 않다.
3. 수정 방향(slot 경계 안내와 초점 복원), OBS-3 content 부분의 귀속, 경우의 수 초안, 수정 파일 목록을 쓴다. 산출물은 `report.md`와 `scope-draft.md`다.

## 3. 규칙

- 쓰기는 이 파일 하나다. scratchpad에는 읽기용 blob 사본만 있다.
- Git은 읽기만 했다. 시험·하위 에이전트 실행은 0이다.
