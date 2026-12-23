**REVIEW_READY — G-P12c 구현: 작성자 게이트를 모두 통과했다. 자기 최종 승인 아님.**
- HEAVY(a11y 1,254 LF·CRLF, 변이 14 + CONTROL)는 root 승인 뒤 완료했다.
- decisions-r2(`cf3113ab…`)를 반영했다. 결합 행 포함 33행이다.
- 비작성자 검토가 필요하다(pA·p8 제외, decisions-r2 review).

# G-P12c 구현 보고서 — ContentPanel slot의 삭제 계열 읽기 실패(G12R-11)

- **역할:** 구현 작성자 rcy-claude-pa(w5:pA, root r28 배정). 범위 작성자는 rcy-claude-p8이다.
- **입력:**
  - 범위 `build/g-p12c/scope-draft.md`(`a18a1ef4…`)
  - 판정 `decisions-r1.json`(`20793aeb…`), `decisions-r2.json`(`cf3113ab…`)
  - root 평가 `root-eval/eval.md`(K1~K11, F1~F7)
- **BASE:** main `ddbb909b…`
- **경우의 수:** `case-space.md`를 코드보다 먼저 썼다(`precode-seal.json` `a92ebc43…`). 최종 계약은 사례 문서 절이다.
- **하위 에이전트:** X1·GS-P01b 결합 조사 1개를 썼다(읽기 전용, `coupling/coupling.json` `1e4bf2fd…`). 결론은 실행으로 직접 확인한 것만 반영했다(§3).
- **Workflow·Git 쓰기:** 0
- **중간 작업:** root 지시로 FIX-R18을 먼저 끝냈다(REVIEW_READY, `fix-r18/report.md` `caf4626f…`).

## 1. 후보(3파일, BASE 대비)

| 파일 | LF sha256 | 내용 |
|---|---|---|
| `src/recoryn/ui/content.py` | `c57183bb0aa30d87e4f82d7745defee3a1d88322c5e34acf7269112dbcbb78bd` | 아래 목록 참고. 재생성은 `tools/apply_fix.py`, diff는 `candidate.diff` |
| `tests/ui/test_content_deletion_slots_ui.py` | `2dc8eaace1cedc7d…` | 42 node: census 1, 33행(panel 29 + tick 3 + 결합 1), 문구 표 8 |
| `docs/testing/g12-basis-a11y-cases.md` | `2504bd5d6eb2582a…` | 끝에 `§G-P12c` 절을 추가했다. 절 앞 bytes(`ee12eee6…`)는 그대로다 |

content.py에 넣은 것:
- 읽기 경계와 code 기준 문구
- A·B·C·D·D2·E 경계
- read-before-assign
- C2 비움
- A `finally` restore
- B 콤보 되돌림

## 2. 계약 요지(상세는 사례 문서 절)

- **예외 집합:** `(KeyError, StateConflict, ValidationError)`(Q2)
- **문구는 거부 code를 따른다(decisions-r2 P7 채택).**

| code | 문구 |
|---|---|
| DHU(두 클래스 모두) | 삭제 이력 |
| 의도, `CONTENT_SESSION_DELETED` | 삭제 |
| KeyError, `CONTENT_SESSION_MISSING` | 찾을 수 없음("삭제" 없음) |
| 그 밖 | 일반 문구 |

- **commit 사실 접두:** A와 E에 붙인다.
- **알림:** 기존 `SELECTION_CONFLICT` assertive를 재사용한다(decisions-r2 확정). version은 (문구, 세션, 화면 세대)이므로 같은 화면의 같은 거부는 1회만 알린다(G-P12b 규칙). 패널 `status`·`candidate_info`에만 쓰고, `MainWindow.warning`에는 쓰지 않는다.
- **load:** 읽기 3개를 마친 뒤에만 상태를 바꾼다(Q3).
  - 같은 세션: 실패해도 표시를 유지한다.
  - 다른 세션 전환: 실패하면 새 id로 비우고, 안내는 빈 전사 문구 뒤에 쓴다(Q4, K11).
- **E:** 세션 수준 읽기를 먼저 한다.
- **GS-P01b가 쓰는 패널 멤버 4개는 의미를 바꾸지 않았다(결합 C5).**
- **두 표시 불가 상태(decisions-r2 P9):**
  - 각자의 trigger에 둔다. G-P12c C2는 ContentPanel load 실패, GS-P01b AP-1은 선택 읽기 실패다.
  - 둘이 함께 걸리는 경우는 결합 행 `G12C-C2-INTENT-AP1-T`가 단언한다.
  - 이 행은 실제 MainWindow에서 진행한다. 순서는 o를 보던 중 → t에 삭제 의도 → t 선택(선택 guard 거부, 패널 비활성) → tick load(t) 거부(C2)다.
  - **순서와 무관한 단언:**
    - `session_id` ∈ {None, t}
    - o의 내용 0
    - 패널은 비활성
    - warning 불변
  - **이 tree의 정확 단언:** `session_id == t`, 삭제 안내 1회, 전사 실행 권유 없음. GS-P01b 공개 뒤 다시 고정한다(P8).

### 봉인 case-space r1과 달라진 점(모두 사례 문서와 시험에 반영)

1. **알림 kind:** 기존 `SELECTION_CONFLICT`를 쓴다. 새 kind는 공용 a11y 표 밖이라 `ValueError`가 났다(cand-lf-1). root가 확정했다.
2. **넷째 일반 문구와 code 기준 분류:** 결합 C2를 반영했고 root가 채택했다.
3. **같은 거부 1회 알림:** G-P12b 규칙을 따른다. C1 행이 반복 거부를 단언한다.
4. **E 읽기 순서:** 세션 수준 읽기를 먼저 한다.
5. **A 대조 행의 초점 oracle:** "패널 안"으로 단언한다. BASE 성공 경로다.
6. **알림 spy:** 실제 sink 출력을 대상 위젯으로 걸러 센다(결합 C4).
7. **추가 항목:** 문구 표 8행(33행 밖), 결합 행 1개(decisions-r2 P9), 변이 MG-Q4.

## 3. 실행(작성자, `tools/run.py`: `git archive` raw blob + overlay, OS TEMP, 1회, retry 0)

| 실행 | tree | 결과 |
|---|---|---|
| `cand-lf-6` / `cand-crlf-2` | ddbb909 + 후보 | 42/42 / 42/42 |
| `base-lf-3` | ddbb909 + 새 시험만(BASE content) | PASS 7(census, 대조 6), FAIL 35 |
| `x1-base-lf-3` | 6a69f8c + X1-TICK-FIX p8 후보 3파일 + 새 시험(BASE content) | PASS 7, FAIL 35 |
| `x1-cand-lf-3` / `x1-cand-crlf-3` | X1 tree + 후보 + X1 시험 | 58/58 / 58/58(G-P12c 42 + X1 16) |
| `static-lf` | ddbb909 + 후보 | ruff check 0, format 0, mypy 0(src·scripts·packaging) |
| `rel-G1` LF / CRLF | 11 모듈 | 566 / 566 |
| `rel-G2` LF / CRLF | blocked_reason, resource_policy, device_policy | 692 / 692 |
| `rel-G3` LF / CRLF | manual_model, basis_publication | 718 / 718 |
| **HEAVY** `heavy-a11y-lf` / `-crlf` | ddbb909 + 후보 | **1,254 / 1,254**(50.8 s / 49.4 s) |
| **HEAVY** `mut-*` | ddbb909 + 후보 + 변이 1개씩 | **CONTROL 42/42, 14/14 KILLED, INVALID 0** |

**BASE에서의 실패 사유는 모두 의도한 결함이다.**
- 결함 행과 결합 행: slot 예외
- A-OUTSIDE: restore 0
- C2-OUTSIDE: OBS-3
- 문구 표: load 예외

**X1 tree에서의 판별.** T 3행과 결합 행은 X1 guard 때문에 excepthook이 0인데도, `load-raised`·`tick-raised`·`_live_tick` 부재로 판별된다.

**기타.**
- rel-G1의 11 모듈: content_ui, desktop_ui, live_ui, gpu_runtime_ui, recovery_ui, pending_deletion_ui, ai_independent, desktop_independent, basis_a11y_case_space, claim_basis, selection_version_cas
- rel·static의 시험 모듈 hash `5fc25d06`은 결합 행 추가 전이다. 바뀐 것은 이 새 모듈뿐이고 rel 모듈은 이것을 import하지 않는다. content.py는 같다(`c57183bb`).
- 그 밖의 표 항목은 최종 후보(content `c57183bb`, 시험 `2dc8eaac`) 기준이다. 근거는 각 `runs/*/summary.json`이다.
- L34: HEAVY 시작 직전 RAM 11.6 GB, 커밋 여유 8.2 GB. 다른 HEAVY와 겹치지 않았고, 동시 시험 프로세스는 1개였다.

### 변이(`mutants/results.json` `41bb35f0…`, `tools/summarize_mutants.py`)

| ID | 주입 | 실패 행 수 | 손 기대와 |
|---|---|---:|---|
| MG-A | A 경계 제거 | 7 | 일치 |
| MG-B | B 경계 제거 | 3 | 일치 |
| MG-C | load 경계 제거 | 18 | 일치 |
| MG-D | D 경계 제거 | 2 | 일치 |
| MG-E | E 경계 제거 | 3 | 일치 |
| MG-F | A restore를 `finally` 밖으로(순차) | 1(A-OUTSIDE, restore 0) | 일치 |
| MG-R | 읽기 전 `session_id` 대입 | 1(C2-OUTSIDE, `'t' == 'o'`) | 일치 |
| MG-V | B 콤보 되돌림 제거 | 3 | 일치 |
| MG-SC | 집합에서 StateConflict 제거 | 19 | 일치 |
| MG-VE | 집합에서 ValidationError 제거 | 11 | 일치 |
| MG-KE | 집합에서 KeyError 제거 | 3 | 일치 |
| MG-AN | 알림 누락 | 33(결함 25 + 문구 표 8) | 일치 |
| MG-KM | KeyError를 삭제 문구로 | 3 | 일치 |
| MG-Q4 | C2 안내를 비우기 앞에 씀 | 13(전사 실행 권유가 남음) | 일치 |

"일치"는 손 기대 집합과 정확히 같다는 뜻이다. 빠진 것 0, 초과한 것 0이다.

## 4. root 판정 반영(decisions-r2)

- **P7·알림 kind:** §2대로 반영했다.
- **P8:** 공개 순서는 X1 → GS-P01b → G-P12c다. G-P12c는 공개 때 사례 문서의 BASE·행 번호와 결합 행의 정확 단언을 다시 고정한다. GS-P01b는 R4 주입을 호출 지점으로 옮긴다(그 단위 소관).
- **P9:** 결합 행 1개를 이번 판에 넣었다(§2).
- **OBS-G12C-1(S3, 소유 P10):** content 내부 slot에서 `OSError`·`sqlite3.Error`가 아직 나간다. 사례 문서에 기록했다.

## 5. 의존·한계

- **X1-TICK-FIX:** 양립을 실행으로 확인했다(§3).
- **GS-P01b:** 공개 뒤 다시 고정할 때 결합 행의 정확 단언을 다시 정한다. 결합 조사 C3이 지적한 비동기 선택 읽기와 tick의 선후는 그 tree에서 처음 생긴다.
- **미검증:** 실제 GUI 클릭, 화면낭독기 출력, 창 모드 stderr, Windows 실장비, U2 R17·R18 tree와의 결합.
- **직렬 대상:** GS-P03a·GS-P09는 같은 파일이므로 G-P12c와 직렬로 한다.
- **쓰기 범위:** `build/g-p12c/impl/` 아래와 C: TEMP(`recoryn-pa-gp12c`, 실행 뒤 삭제)뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
