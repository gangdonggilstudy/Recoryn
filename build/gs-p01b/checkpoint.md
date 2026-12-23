# GS-P01b 체크포인트

## 갱신 1(root r23 착수, 2026-12-23)

- **배정:** root r23 GS-P01b 구현. 작성자는 rcy-claude-p8이다. 범위는 R2-O2, G01BR-12, G01BR-16(c)다.
- **기준:**
  - 계약: `build/gs-p01-contract/r4/`(report `aaf647ce…`, contract `cc36dc48…`, cases `4df90e70…`)
  - 판정: decisions-r1 `512c4d51…`, decisions-r2 `cc12dc1f…`
- **BASE:** OBS1-FIX 공개 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(parent `ddbb909` = 현재 main). `ui/main.py`는 `91d9ee8f…`(1542줄)로 OBS1-FIX r2 후보와 같다. 사본은 `run/base-lf`다.
- **판정 대기 항목:** b에 걸리는 GD-15a, GD-24, GD-25, GD-26, GD-27은 아직 판정이 없다(contract §5). 계약 권고안으로 구현하고 report에 명시한다.
  - GD-24: AP-1
  - GD-25: P-b
  - GD-26: 순서 변경 + 안전 집합 격리
  - GD-27: `test_track_health_ui` 최소 대기를 범위에 넣는다
  - GD-15a: L14 없음(권고 (a)이지만 미판정이라 행을 추가하지 않는다)
  - GD-22a의 권고 필수 후보 M17~M24도 미판정이다. 선택으로 실행한다.
- **사실:** C-16c 문구는 BASE `app/status.py:38`에 이미 있다. C16P·C16W는 회귀 방지 행이고, MC-1·MC-2 변이는 status.py에 건다.
- **진행 중:** 하위 에이전트 2개
  - `research/code-map.md`: BASE 코드 지도
  - `research/rows.md`: 120행 명세 통합
- **다음:** 경우의 수 문서(코드보다 먼저) → main.py 구현 → 시험 → 게이트.

## 갱신 2(설계 메모, 코드 전)

- **선택 비동기(C-R1):** `_pending` 관례(`_pending_tasks`, `_pending_requested`, QueuedConnection, `_inventory_pool`)를 본떠 `_selection_*`로 만든다.
  - 세대는 `_session_selected` 호출마다 올린다.
  - 진행 1개와 최신 1개로 합친다.
  - 적용 조건: 세대 일치, 선택 불변, `_closing_requested` 아님, 창 살아 있음, 명시 상세 epoch 불변.
  - 적용 시점에 `_review_details` 일치를 판정한다.
- **AP-1:** `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다. 실패하면 패널을 비활성으로 두고, 선택이 바뀐 경우에만 초기화한다. 초기화 선례는 main.py 1086~1089(`session_id=None`, `show_transcript(None)`, `_show_summary(None)`)이고 `versions.clear()`를 더한다.
- **안전 집합 상수:** `(KeyError, ValueError, OSError, sqlite3.Error)`를 모듈 상수 1개로 둔다. 사용처는 R4 guard, R6·R7 `_tick`, R8 `_render_sessions`, R9 `pause_resume`, R10 done 읽기다. OBS1-FIX의 `_recording_live`는 건드리지 않는다.
- **`_tick`(GD-26):** 녹음·alert·미터·삭제 대기를 먼저 처리하고, 그다음 `ai_bridge.tick()`을 guard해서 부른다. chunks 실패는 캐시를 쓰고 계속한다.
- **C-L:** 캐시 key는 `(session_id, tuple(sorted(epochs.items())))`이다. busy·실패 때 key가 같으면 캐시를 쓰고, 다르면 0이다. `recording is None`이면 `수락된 오디오: 없음`이다.
- **R10:** done의 GUI `get_session` 읽기를 guard한다(또는 worker로 옮긴다). 행 기대를 확인한 뒤 정한다.
- **R9:** 읽기가 실패하면 메모리 control_mode로 판단할지는 행 기대를 확인한 뒤 정한다.

## 갱신 3(사례 문서와 후보 main.py)

- `case-space.md`(82483 B 판): 생성기 `work/make_cases.py`, 머리 `work/case-space-head.md`, 꼬리 `work/case-space-tail.md`. 작성자 결정 U1~U10을 반영했다.
- 후보 `candidate/src/recoryn/ui/main.py` `ed8c24caf9c52fc20672be79607803bfd7f087627975c9046f258062bca2bcf7`(76409 B, BASE 대비 +160/−44). 적용기는 `work/apply_b.py`다(정확 치환, 각 1회 단언). ruff check와 format은 PASS다.
- 사본: `run/base-lf`(BASE), `run/cand-lf`(후보).
- 다음: 기존 모듈 조기 회귀 → 시험 모듈 작성(가족별로 하위 에이전트에 나눠 맡김) → 게이트.

## 갱신 4(GD-27 반영, 시험·변이 작업 위임)

- `candidate/tests/ui/test_track_health_ui.py` `9c09cf42a61a5e106624b3d61afda454614c82766f32b469a6a12506dab4ecd9`: GD-27 최소 대기를 넣었다(`work/apply_gd27.py`). 후보 사본에서 43/43 PASS다.
- 조기 회귀(`runs/early-cand`): track_health·recovery·blocked_reason·operation_busy·pending_deletion 398개 중 397개 PASS. 실패 1건은 GD-27 대상이었고 위 수정으로 해소했다.
- 하위 에이전트 2개가 진행 중이다.
  - 시험 모듈 작성(`candidate/tests/ui/test_gsp01b_safe_reads_ui.py`, 실행 사본 `sa-tests/`, 기록 `runs/sa-*`)
  - 변이 하네스(`work/mutants_b.py`, `mutants_b.md`)
- 다음: 결과 검토 → BASE·후보 LF·CRLF 실행 → 변이 → 관련 tests/ui 모듈 LF·CRLF → report.

## 갱신 5(root r24: S1 GS-P01-X1-TICK-FIX 우선, 일시 중단)

- **멈춘 지점:**
  - 사례 문서, 후보 main.py(`ed8c24ca…`), GD-27 시험 수정(`9c09cf42…`)은 끝났다.
  - 시험 모듈과 변이 하네스는 하위 에이전트 2개가 아직 진행 중이다. 두 작업 모두 범위가 정해져 있어 결과를 보존하려고 끝까지 둔다.
  - 게이트 실행은 0이다.
- **재개 때 반드시 할 일:** X1-TICK-FIX가 `_tick`의 순서 변경과 `ai_bridge.tick`·`chunks` 격리를 S1으로 먼저 공개한다(root 판정 GD-26).
  - X1은 chunks가 실패하면 합계를 '확인 불가'로 표시한다. 이 후보의 C-L 캐시 방식과 다르다.
  - 그래서 GS-P01b는 X1 공개 tree 위에서 다시 고정해야 한다. 다시 볼 것: `_tick` 겹침, C-L과 '확인 불가'의 관계, L06·L11·L13 기대, 변이 M6·M7·M6b.
  - case-space §1 C-R4·C-L과 §2 GD-26 행도 그때 갱신한다.
- 하위 에이전트 결과가 도착하면 이 파일에 hash를 적고 그대로 둔다.

## 갱신 6(일시 중단 중 결과 보존)

- 변이 하네스 완료: `work/mutants_b.py` `a016b63fc3fa203affd4a3109e0f875636206a2e6fb135884c7c4b1185b86245`, `work/mutants_b.md`. 변이 20개(필수 11 + 선택 9) 모두 치환 1회와 py_compile을 확인했다. 시험은 아직 돌리지 않았다.
- 하위 에이전트 추론에 따른 검출 위험: M22는 동치 가능, M8의 Q8 2행은 비검출 가능, M20은 closeEvent의 세대 증가로 동치 가능. 재개 때 실행으로 확인한다.

## 갱신 7(일시 중단 중 결과 보존: 시험 모듈 완료)

- **시험 모듈:** `candidate/tests/ui/test_gsp01b_safe_reads_ui.py` `c1c0737801acfb634fe21bba1035de170005baebfa7b7f0ef72fdd6b3a0af8c9`(1708줄, 함수 13개, 수집 120). 하위 에이전트가 작성했다.
  - 수집 ID 집합은 `case-ids-r4.json`의 `ids.b`와 같다(하위 에이전트 확인).
  - 이 세션은 아직 직접 검토하지 않았다.
- **실행 기록:**
  - 후보 `runs/sa-cand-1~3`: 각 120/120 PASS(38~44초)
  - BASE `runs/sa-base-2`: 95 FAIL / 25 PASS. 예상과 다른 행은 0이다.
  - 인접 모듈과 함께 실행한 `sa-cand-mixed`: 217 PASS
- **재개 때 판단할 것:**
  1. **제품 갭 의심.** `_disable_panel(reset=True)`가 `panel.summary_candidates` 콤보를 비우지 않는다. 그래서 A의 요약 후보 라벨이 비활성 패널에 남는다(probe `scratchpad/gsp01b-sa/probe/probe1.py`). GD-25 P-b의 "요약 비움"에 콤보를 넣을지 정하고, 넣으면 main.py와 행 단언을 보강한다.
  2. **하위 에이전트 비공식 변이 점검에서 나온 동치 의심.**
     - M8: 세대 비교만 지우는 판은 생존한다. 조건 전체를 지우는 판은 Q4·Q4S가 잡지만, Q8-review 2행은 C-R1d writes 가드 때문에 생존한다.
     - M20: QG-closing에서 생존한다(closeEvent가 세대를 올림).
     - M21·M22: Q8-review에서 생존한다.
     - M24·M3: Q1 3행은 동기 실패 경로라 생존한다.
     - case-space §6의 검출 행 표를 실제에 맞게 고치거나 행을 보강해야 한다. 공식 하네스는 `work/mutants_b.py`다.
  3. X1 공개 뒤 `_tick` 재기준(갱신 5).
  4. BASE Q4의 분류: 실제 실패 형태는 FAIL-S였고 판정은 FAIL로 같다.
  5. case-space와 다르게, 또는 구체화해 정한 점 16개(하위 에이전트 보고 §7). 사례 문서에 반영한다.

## 갱신 8(root r31 재개: BASE를 X1 후보 tree로 이동)

- **새 BASE:** `2b8275a`(OBS1 r2 공개 후보, main.py `91d9ee8f…`) archive 위에 X1 후보 3파일(main.py `03105b52…`, `test_x1_tick_isolation_ui.py` `1fe436cd…`, `gs-p01-x1-tick-cases.md` `a033e791…`)을 얹었다. 사본은 `run/base2-lf`다.
- **r2 후보 main.py:** `89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd`(76720 B, BASE 대비 +148/−40). 적용기는 `work/apply_b2.py`다. 정적 3종 PASS다. r1 후보는 `work/main-r1-ed8c24ca.py`로 보존했다.
- **r1 대비 바뀐 점:**
  - `_tick` 순서·격리·'확인 불가'는 X1 것을 그대로 쓴다.
  - GS-P01b는 `_tick`에 C-L(busy일 때 같은 key 캐시)과 `recording is None → 없음`만 더한다.
  - 안전 상수는 X1의 `_SAFE_READ_ERRORS` 하나를 공유한다.
  - P-b 초기화에 `summary_candidates.clear()`를 더했다(시험 하위 에이전트가 관측한 갭).
- **행 변경 계획(RV-01 방식):**
  - C-R4 행인 T1-R6(8), R6-XO(1), R7(18), 합 27행은 X1 행으로 대응표에 옮기고 b 분모에서 뺀다(120 → 93).
  - 변이 M6·M7·M6b는 X1 XT2·XT5·XT1로 대응한다.
  - L11·L13은 root GD-26('확인 불가')에 맞춰 busy 기반으로 다시 정의한다.
- **다음:** 시험 모듈 적응(하위 에이전트 재호출) → 사례 문서 r2 → 변이 하네스 갱신 → 게이트 → report.

## 갱신 9(r2 사례 문서와 위임)

- `case-space.md` r2: 93행, `6de2353c…`(73850 B). 생성기는 `work/make_cases.py`(r2 편집 반영), 편집 스크립트는 `work/r2_case_edits.py`다.
  - r1 판은 `work/case-space.r1-67fee765.md`, `case-space-head.r1.md`, `case-space-tail.r1.md`로 보존했다.
  - §3.1에 C-R4의 X1 대응표를 두었다.
  - L11·L13은 busy 기반으로 다시 정의했다.
  - P-b 콤보 단언이 37행에 붙었다.
  - BASE 예상은 r2 실행으로 확정한다.
- 하위 에이전트 2개를 재호출했다.
  - 시험 모듈 r2 적응: 93행, 새 BASE·CRLF 실행, `runs/sa2-*`
  - 변이 하네스 r2: `work/mutants_b2.py`, 필수 9 + 선택 8
- 다음: 두 결과 확인 → 변이 실행 → 관련 모듈 LF·CRLF(하위 에이전트) → 사례 문서 §8 → report.

## 갱신 10(r2 게이트 대부분 완료)

- **시험 모듈 r2:**
  - 하위 에이전트 판 `9218aefc…`(93행)
  - 이 세션이 docstring의 사례 문서 경로만 고친 최종판 `6978241090ff3304dcf8574ea845f197c84a1ede2e38886c43155aff184e44eb`
- **사례 문서 r2 최종:** `4f8d47dd…`(76266 B) = `candidate/docs/testing/gs-p01b-safe-reads-cases.md`. §6 검출 행을 실측으로 고치고 §8 결과를 넣었다.
- **실행:**
  - 후보 `sa2-cand-1~3`: 93/93 ×3
  - CRLF `sa2-crlf-1`: 93/93
  - BASE `sa2-base-1`: 67F/26P, 예상과 일치
  - 이 세션이 junit을 직접 다시 집계했다.
- **변이(mutants_b2):** 필수 9/9 KILLED, 선택 7/8(M22 SURVIVED, 동치). 기록은 `runs/mut2-*`, `runs/mutation2-summary.json`이다.
- **진행 중:** 관련 모듈 LF·CRLF 회귀(하위 에이전트, `runs/reg2-*`, 시험 판은 `9218aefc`)
- **남은 일:** 최종 시험판 `69782410`으로 LF·CRLF 1회씩 → report.md → 사본 정리

## 갱신 11(완료: REVIEW_READY r2)

- report.md를 썼다. 사본 tree(`run/`)와 basetemp·mypy cache를 지웠다.
- 회귀(`reg2-lf`·`reg2-crlf`): 28 모듈 3419/3419씩, 이 세션이 junit을 다시 집계했다.
- 최종 시험판 `69782410`: LF·CRLF 각 93/93(`final-*`).
- 다음: root 지시를 기다린다.

## 갱신 12(root r37: r3 착수)

- 검토 r1 `review-root-r1/report.md` `470eaa78…`(CHANGES_REQUESTED S2 1 / S3 7)와 판정 `decisions-r4.json` `174d14fa…`를 받았다. 제품 main.py는 `89feac97…` 그대로이고, `r3/candidate/`에 사본을 두었다.
- 사례 문서 r3 초안: `r3/case-space.md`(94행). 생성기는 `work/make_cases_r3.py`, 머리·꼬리 편집은 `work/r3_case_edits.py` → `r3/work/`다.
- 시험 변경 3건(Q10 M22 행, Q1S 실제 손상, GD-27 성공 단언)과 실행은 하위 에이전트(시험 작성자)를 재호출해 진행 중이다. 산출은 `r3/candidate/tests/ui/`, 기록은 `runs/sa3-*`다.
- GS-P01c는 일시 중단 중이다(`build/gs-p01c/checkpoint.md` 갱신 3).

## 갱신 13(r3 완료, REVIEW_READY)

- `r3/report.md` 첫 줄은 REVIEW_READY다. response는 `r3/response.md`, 사례 문서는 `07117f9c…`(94행), 시험은 `cc50dae2…`·`7517453b…`, main.py는 `89feac97…`(r2와 같음)다.
- 직접 확인: `r3-cand-lf` 137/137, 필수 9와 M22 KILLED(`runs/r3-mut-*`)다.
- r3b(R4 주입을 `ai_bridge.selection` 호출 지점으로 옮김)도 반영했다.
- `r3/run` 사본은 지웠다.

## 갱신 14(r3c, REVIEW_READY)

- root 재확인 `review-root-r2/report.md`는 ACCEPTABLE(S3 1)이었다. 지적은 GPB-R2-01이다.
- 사례 문서만 6줄을 고쳤다.
  - §7 Q1S 줄
  - §3 X5 정의
  - §5 R4 4행의 'details 기대 미정'
- 새 hash는 `b5c14216…`다(`r3c/case-space.md` = `r3c/candidate/docs/testing/…`).
- 시험·제품 bytes는 그대로다. 산출은 `r3c/report.md`, `case-space.diff`, `case-space.wdiff`다.
