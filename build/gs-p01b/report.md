**REVIEW_READY — GS-P01b(안전 읽기: R2-O2, G01BR-12, G01BR-16(c)) r2 / 작성자 게이트를 모두 통과했다.**
- **BASE:** X1-TICK-FIX 후보 tree(2b8275a + X1 3파일)로 옮겼고, C-R4 행 27개는 X1 대응표로 정리했다(RV-01 방식). 나머지 범위를 계약 r4대로 구현했다.
- **새 시험 93행:** BASE 67 FAIL / 26 PASS(예상과 일치), 후보 LF 3회·CRLF 각 93/93이다. 최종 시험판으로 LF·CRLF 1회씩 더 돌려 93/93이었다.
- **필수 변이:** 9/9 KILLED. 선택 8 중 7 KILLED이고, M22는 동치로 생존했다.
- **정적 3종:** PASS
- **관련 28 모듈:** LF·CRLF 각 3419/3419 PASS
- **남은 것:** 판정 대기 GD-15a·24·25·27과 GD-22a, 작성자 결정 확인, HEAVY a11y(1254)
- 자기 최종 승인은 0이다.

- **배정:** root r23(착수, r1), r24(X1 우선으로 일시 중단), r31(재개, BASE 이동). 작성자는 rcy-claude-p8(w5:p8, Claude)이다. 비작성자 검토는 다른 세션이 한다. 같은 모델 사이의 검토는 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **계약·판정:**
  - 계약: `build/gs-p01-contract/r4/`(report `aaf647ce…`, contract `cc36dc48…`, cases `4df90e70…`)
  - 판정: decisions-r1 `512c4d51…`, decisions-r2 `cc12dc1f…`, X1-SEVERITY-R1(GD-26 결정) `6047f5c2…`
- **BASE(r2):** `2b8275a`(OBS1 r2 공개 후보, parent `ddbb909`, main.py `91d9ee8f…`) archive 위에 X1-TICK-FIX 후보 3파일을 얹었다. 3파일은 main.py `03105b52…`, `test_x1_tick_isolation_ui.py` `1fe436cd…`, `gs-p01-x1-tick-cases.md` `a033e791…`이다.
- **r1(BASE `6a69f8c`, 120행):** 기록은 `checkpoint.md` 갱신 1~7과 `runs/sa-*`, r1 main.py는 `work/main-r1-ed8c24ca.py`로 보존했다.

## 1. 후보(정확 4파일, 모두 LF, CR 0)

| 파일 | bytes | sha256 | 내용 |
|---|---:|---|---|
| `src/recoryn/ui/main.py` | 76720 | `89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd` | BASE(X1) 대비 +148/−40. `work/apply_b2.py`(`879729bb…`)가 정확 치환을 단언하며 적용했다 |
| `tests/ui/test_gsp01b_safe_reads_ui.py`(신규) | 65506 | `6978241090ff3304dcf8574ea845f197c84a1ede2e38886c43155aff184e44eb` | 93행, 함수 12개. 하위 에이전트가 작성했고(r2 적응판 `9218aefc…`), 이 세션이 docstring의 사례 문서 경로 한 줄을 고쳤다 |
| `tests/ui/test_track_health_ui.py`(수정) | 13245 | `9c09cf42a61a5e106624b3d61afda454614c82766f32b469a6a12506dab4ecd9` | GD-27: 선택 결과 대기 4줄만 더했다(기대 의미 불변, `work/apply_gd27.py`) |
| `docs/testing/gs-p01b-safe-reads-cases.md`(신규) | 76266 | `4f8d47dd9512048e13c15562d946fb4365d32a0fe797d832b89196a2484b73b6` | 경우의 수 r2. `case-space.md`와 같은 bytes이고 생성기는 `work/make_cases.py`다 |

**구현 요지(계약 b.2):**
- **C-R1·C-R1b·C-R1c:**
  - 선택 상세 읽기(`get_session`·`chunks`·`capture_health`)를 worker 메서드 `_read_selection`으로 옮겨 `_inventory_pool`에서 돌린다. 진행 1개와 최신 1개로 합친다.
  - 세대는 `_session_selected` 호출마다 올린다. 선택이 바뀐 경우에만 대기 문구를 쓴다.
  - 닫기 요청 뒤나 창 파괴 뒤에는 결과를 적용하지 않는다.
  - 선택 slot이 직접 부르는 GUI 읽기는 0이다.
- **C-R1d:** 명시 상세 우선을 "선택 읽기를 제출한 뒤 다른 경로가 details를 쓰면 그 결과를 적용하지 않는다"로 일반화했다. details 쓰기 계수를 쓴다. 이 방식은 건강 상세와 복구·확정을 덮고, `test_blocked_reason_ui.py:799`의 덧붙인 안내가 늦은 결과에 지워지는 위험도 막는다. review 일치는 적용 시점에 판정한다.
- **C-R2(GD-24 AP-1, GD-25 P-b):**
  - `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다.
  - 실패하면 정확한 안전 문구를 쓰고 패널을 비활성으로 둔다. 선택이 바뀐 경우에만 초기화한다. 초기화 대상은 `session_id=None`, 전사, 요약, versions, **요약 후보 콤보**다. 콤보는 r1 시험에서 관측된 갭이라 r2에서 더했다.
  - 같은 선택을 다시 읽다 실패하면 비활성으로 두되 내용은 유지한다.
- **C-R5:**
  - `pause_resume` 읽기가 실패하면 recorder 메모리 `control_mode`로 판단한다.
  - 복구·확정 done의 읽기가 실패하면 review를 고정하지 않고 결과 문구는 그대로 쓴다(`_pin_review`).
- **C-R6:** X1과 공유하는 모듈 상수 `_SAFE_READ_ERRORS` 하나를 쓴다. **C-R9:** `_render_sessions`가 그 상수를 쓴다.
- **C-L:**
  - busy일 때 같은 `(session_id, epochs)` key의 캐시를 쓰고, key가 다르면 0이다.
  - 읽기 실패는 root GD-26 결정(X1)에 따라 '확인 불가'다. 계약의 "읽기 실패면 캐시"는 대체됐다.
  - `recording is None`이면 `수락된 오디오: 없음`이다.
- **C-R4:** X1이 구현했다. GS-P01b는 바꾸지 않는다. **C-16c:** BASE `app/status.py:38`에 이미 있어 회귀 방지만 한다.
- **바꾸지 않은 것:** `app/`, `storage/`, `ui/content.py`, `ui/ai_bridge.py`, `ui/tasks.py`, OBS1-FIX의 `_recording_live`.

## 2. 작성자 게이트(근거는 `runs/`)

| 게이트 | 결과 |
|---|---|
| 경우의 수를 코드보다 먼저 | r1 120행을 코드 전에 썼다. r2 변경(BASE 이동, C-R4 27행 대응표 이관, L11·L13 busy 재정의, P-b 콤보)은 r2 코드를 쓰기 전에 문서에 먼저 반영했다. 변이 검출 행은 실측 뒤 §6에서 고쳤다 |
| BASE FAIL → 후보 PASS | BASE(r2) `sa2-base-1`: 67 FAIL / 26 PASS. §5 예상(FAIL-D 57, FAIL-S 8, COND 2, PASS 26)과 행마다 일치하고, COND 2행(Q3)은 C-R1 단언으로 FAIL이다 |
| | 후보 LF `sa2-cand-1~3`: 93/93 ×3. CRLF `sa2-crlf-1`: 93/93 |
| | 최종 시험판 `final-cand2-lf`·`final-cand2-crlf`: 각 93/93 |
| | junit은 이 세션이 다시 집계했고, 수집 ID 집합은 §5 93 ID와 같다 |
| 필수 변이(`work/mutants_b2.py` `ae845553…`) | **9/9 KILLED**(`runs/mutation2-summary.json`). 수집 오류 0이고, 복원 hash는 후보와 같다 |
| | - MC-1: C16P·C16W 3행 |
| | - MC-2: C16P 7행 |
| | - M3: R2·R3·R5 27행 + Q1S |
| | - M4: R4·Q1·Q2 |
| | - M5: R4·R8·R9의 X7 4행 |
| | - M8: Q4·Q4S 4행 |
| | - M10: 27행 + Q1S |
| | - M11: L05·L06·L07·L11 |
| | - M15: L08 |
| | M6·M7(필수)과 M6b는 X1 XT2·XT5·XT1로 대응하며, X1에서 KILLED였다 |
| 선택 변이 | 7/8 KILLED: M17 → L13, M18 → L12, M19 → L06·L11, M20 → QG-destroyed, M21 → Q8-track-health, M23 → Q9, M24 → Q4·R2·R3·R5 |
| | **M22 SURVIVED.** 세대를 선택 변경 때만 올려도, 같은 선택의 늦은 결과는 C-R1d 쓰기 계수 검사와 직렬 pool 순서 때문에 적용되지 않는다. 중간 상태를 관측하는 행이 없어 동치로 본다 |
| 정적 3종 | ruff check·format PASS(main.py, 새 시험, GD-27 시험). mypy(`src/recoryn scripts packaging`) 100 files 오류 0. 시험은 프로젝트 mypy 범위 밖이다 |
| 관련 모듈 LF·CRLF | 하위 에이전트가 실행했고 junit은 이 세션이 다시 집계했다. 28 모듈 = `tests/ui` 23개(a11y 제외) + `tests/integration` 5개다 |
| | - `reg2-lf`: 3419/3419, FAIL·ERROR·SKIP 0 |
| | - `reg2-crlf`: 3419/3419, FAIL·ERROR·SKIP 0 |
| | - 기존 27 모듈 수는 X1 회귀(3326)와 같다 |
| | - X1 때 1회 났던 `test_cost_cap_ui`(clock) 비결정 실패는 이번에는 나지 않았다 |
| HEAVY | `tests/ui/test_basis_a11y_ui.py`(1254)는 실행하지 않았다. **root에 HEAVY 실행을 요청한다**(지금은 pA R17이 슬롯 사용 중) |

## 3. C-R4의 X1 대응(RV-01 방식, root r31)

사례 문서 §3.1이 상세하다. GS-P01b r4의 T1-R6(8), T1-R6-XO(1), T1-R7(18), 합 27행과 변이 M6·M7·M6b, 그리고 M5의 R6·R7 검출 부분은 X1 행과 변이로 추적한다.
- X1-TICK-*, X1-XO-tick, X1-CHUNKS-*, X1-R-*
- XT2·XT5(XT3)·XT1·XT9

**덮지 않는 부분:** R6의 D=N, R7의 D=P·E, 예외 X4 단독 행이다. 같은 코드 경로라는 추론에 기댄다. 행 추가는 root가 정한다.

## 4. root 확인·결정 요청

1. **판정 대기 항목.** GD-24(AP-1), GD-25(P-b), GD-26(X1로 결정됨), GD-27(범위 포함), GD-15a(미판정이라 L14 없음)를 계약 권고안으로 구현했다. 판정이 다르면 그 부분을 다시 맞춘다. GD-22a의 M17~M24 필수 여부도 정해 주기 바란다. 필수로 정하면 M22는 행 보강이 필요하다.
2. **C-L 대체.** 계약 C-L의 "읽기 실패면 캐시 previous"를 root GD-26('확인 불가')으로 대체했다. 그래서 L11·L13을 busy 기반으로 다시 정의했다. L13은 BASE에서도 PASS인 회귀 방지 행이 됐다.
3. **작성자 결정(사례 문서 §2 U1~U10).** 특히 아래 셋은 확인 대상이다.
   - **Q1S:** r3의 "세션 데이터 손상"을 worker `chunks` X4 주입으로 바꿨다. inventory `inspection_error`를 만들지 않으면서 결정적으로 생기는 손상 형을 확정하지 못했다.
   - **R9:** 원 문서가 요구한 "안전 문구"를 새로 만들지 않고, 메모리 판단으로 진행한다.
   - **C-R1d 일반화:** 명시 상세 우선을 details 쓰기 계수로 일반화했다.
4. **변이 검출 행의 계약 대비 차이.** M3는 Q1을, M8은 Q8-review를, M15는 L09를 검출하지 않는다. 이유는 사례 문서 §6에 적었다.
5. **HEAVY a11y(1254) 실행 요청.**

## 5. 주의·범위 밖

- 이 단위는 X1-TICK-FIX가 먼저 공개된다는 전제의 tree 위에 있다. X1 공개판이 후보와 다르면 다시 고정한다.
- 공개는 U2 뒤라는 계약 전제(eval R4)도 그대로다. U2 공개 tree에서 X1·X2 예외 형과 `.tmp-` fixture를 다시 확인해야 한다.
- G-P12c(content.py 내부)와 GS-P01c(경고 slot)는 별도 단위다. GS-P01c는 이 단위 공개 뒤에 진행한다.
- `test_blocked_reason_ui.py:799`의 타이밍 의존은 C-R1d 일반화로 구조적으로 막았다. 다만 그 파일은 고치지 않았다.

## 6. 산출물(`build/gs-p01b/`)

- **후보:** `candidate/`(§1 4파일). `case-space.md`(사례 문서 원본)
- **기록:** `checkpoint.md`(갱신 1~10)
- **조사:** `research/`(code-map, rows.md·rows.json, 하위 에이전트)
- **`work/`:**
  - r2 적용기·생성기: `apply_b2.py`, `make_cases.py`, `r2_case_edits.py`, `r2_tail_results.py`
  - 변이: `mutants_b2.py`·`.md`
  - GD-27: `apply_gd27.py`
  - r1 보존: `apply_b.py`, `mutants_b.py`·`.md`, `case-space.r1-67fee765.md`, 머리·꼬리 r1, `main-r1-ed8c24ca.py`
- **실행:** `runs/`(r1 `sa-*`, `early-cand*`, r2 `sa2-*`, `mut2-*`, `reg2-*`, `final-*`, 요약 json)
- **사본 tree(`run/`)는 삭제했다.**
  - 다시 만드는 방법: `git -c core.autocrlf=false archive 2b8275a`(CRLF는 `-c core.autocrlf=true`)에 X1 후보 3파일과 `candidate/` 4파일을 얹는다.
  - 실행: `work/run.sh <label> <tree> tests/ui/test_gsp01b_safe_reads_ui.py`
  - 변이: `work/mutants_b2.py <ID|RESTORE> <tree 사본>`

## 7. 실행·규칙

- **하위 에이전트(Agent 도구만, Workflow 0):** BASE 코드 지도, 행 명세, 시험 작성(r1·r2 재호출), 변이 하네스(r1·r2 재호출), 관련 모듈 회귀 2회. 동시에는 최대 2개였다. 결론은 이 세션이 junit·코드·원문으로 확인한 뒤 반영했다.
- **하위 에이전트의 보고서 .md 쓰기:** 하네스가 막아 응답 본문으로만 받았고, 요지는 이 보고서와 체크포인트에 옮겼다.
- **동시 시험 프로세스:** 이 세션 쪽 최대 2개였다.
- **메모리:** 실행기마다 기록했다. 최저는 RAM 10.95 GB, 커밋 여유 5.36 GB였고, 중단(RESOURCE)은 0건이다.
- **쓰기:** `build/gs-p01b/`와 scratchpad만 썼다. 일시 중단 중 처리한 X1·OBS1 r2b·r2c 문서는 각 단위 폴더 안에서만 썼다.
- **쓰지 않은 것:** 공유 src/tests/docs, 배정표, Git, Claude 자동 메모리.
- **외부 호출:** 실음성, 장치, 모델, 네트워크는 0이다.
