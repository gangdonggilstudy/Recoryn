# GS-P01b r2 변이 하네스(`work/mutants_b2.py`, root r31)

- **작성:** rcy-claude-p8 하위 에이전트. 하네스 준비만 했다. **시험은 실행하지 않았다.** 그래서 KILLED·SURVIVED 판정은 없다.
- **원본(hash 고정):**
  - r2 후보 `candidate/src/recoryn/ui/main.py` `89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd`(LF, 1664줄). X1-TICK-FIX 후보 `03105b52…` 위에 `work/apply_b2.py`를 적용한 것이다.
  - status `run/base2-lf/src/recoryn/app/status.py` `6987c7a5dc3ca553e6f2d00bfb9fff28c36154a38a1d886cd6c19638b4b4da7f`(r1과 같다)
- **스크립트:** `work/mutants_b2.py` sha256 `ae845553919cb6f29385020a8c17dcc702290c34f37abb086d533868d9e2140c`
- **r1 하네스:** `work/mutants_b.py`(`a016b63f…`)와 `.md`(`8f74769d…`)는 손대지 않았다.
  - r1 하네스는 원본 경로가 `candidate/`이고 hash `ed8c24ca…`를 단언한다. 지금 후보가 r2로 바뀌었으므로 실행하면 원본 hash 단언에서 멈춘다. r2 판정에는 쓸 수 없다.
  - r1 원본 사본은 `work/main-r1-ed8c24ca.py`에 있다.
- **정의 출처:** case-space r2(`6de2353c…`) §6, 계약 `r4/cases.md` b.4·b.3. 아래 행 번호는 r2 후보 기준이다.
- **범위:** 필수 9(MC-1, MC-2, M3, M4, M5, M8, M10, M11, M15)와 선택 8(M17~M24)이다. **M6·M7·M6b는 X1이 맡으므로(XT2, XT5(case-space r2 표기 XT5·XT3), XT1) 넣지 않았다.** 이 ID를 주면 exit 2다.

## 1. 사용법(r1과 같은 인터페이스)

```
python build/gs-p01b/work/mutants_b2.py CHECK                  # dry-run. 횟수·행·compile()·변이 hash만 보고, 아무것도 쓰지 않는다
python build/gs-p01b/work/mutants_b2.py <ID> <target-tree>     # 변이 1개 적용. 예: run/cand2-lf를 복사한 소유 사본
python build/gs-p01b/work/mutants_b2.py RESTORE <target-tree>  # 두 파일을 원본으로 되돌리고 hash 출력
```

- 원본 두 파일의 sha256을 단언한다.
- 각 span의 치환 전 문자열은 원본에서도, 적용 시점의 텍스트에서도 정확히 1회여야 한다.
- 변이를 적용하면 다른 파일은 원본으로 다시 쓴다. 그래서 tree에 변이는 최대 1개만 있다.
- 대상 tree의 두 파일은 각각 원본이거나 r2의 알려진 변이본이어야 한다. 아니면 쓰기 전에 거부한다.
- 쓴 뒤 대상 tree의 두 파일 `__pycache__/<stem>.*.pyc`를 지운다.
- 출력 형식: `<ID> applied src/recoryn/ui/main.py=<sha256> src/recoryn/app/status.py=<sha256> pyc_removed=<n>`
- 다음 경우는 거부를 확인했다.
  - r1 후보 main.py(`ed8c24ca…`)를 가진 tree
  - CRLF 사본
  - `candidate/`, `run/base-lf/`, `run/base2-lf/` 경로
  - 모르는 ID와 M6·M7·M6b(exit 2)

## 2. 변이별 dry-run과 py_compile 결과

다음 순서로 확인했다(Python 3.13.1, `.venv`).
1. `CHECK`를 1회 돌렸다. 17개 모두 `count=1`, `compile=ok`였다.
2. scratchpad 사본 tree에 실제로 하나씩 적용하고 `python -m py_compile main.py status.py`를 돌렸다. 17개 모두 OK였고, 매번 `pyc_removed=2`였다.
3. RESTORE 뒤 `89feac97…`·`6987c7a5…`가 돌아오는 것을 확인했다.
4. scratchpad는 지웠다.

| ID | 구분 | 파일:행(span 첫 줄) | 치환 전 → 후(요약) | 기대 검출 행(case-space r2 §6) | span | 원본 1회 | py_compile | 변이 sha256(앞 16) |
|---|---|---|---|---|---|---|---|---|
| MC-1 | 필수 | status.py:38 | `return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"` → `return "Ⅱ 일시정지"` | C16P-sf0-ack0-fail0, C16W-after-pause, C16W-next-tick | 1 | 예 | OK | `60bb386cbe54f3da` |
| MC-2 | 필수 | status.py:29 | 플래그·START_FAILED 8줄 + PAUSED 2줄 → PAUSED 2줄 + 8줄(첫 분기로 이동) | C16P 플래그 참 7행 | 1(연속 10줄) | 예 | OK | `74b28ea538251b9c` |
| M3 | 필수 | main.py:904 | `self._set_selection_details(_SELECTION_SAFE)  # a failed read leaves no stale detail` → 삭제 | T1-R2·R3·R5(27), Q1(3), Q1S | 1 | 예 | OK | `011b85914487ccbd` |
| M4 | 필수 | main.py:836 | `self._disable_panel(reset=session_id != self._selection_shown)` → `self._disable_panel(reset=False)` | T1-R4(4), Q1(3) | 1 | 예 | OK | `973e819c7344c381` |
| M5 | 필수 | main.py:66 | `(KeyError, ValueError, OSError, sqlite3.Error)` → `(KeyError, ValueError, OSError)` | T1-R4-X7, R8-X7, R9-X7(A·P) | 1 | 예 | OK | `2d36267c1be0a6cd` |
| M8 | 필수 | main.py:897 | `if generation != … or session_id != self.selected_session():` + `return  # superseded …` 2줄 → 삭제 | Q4(2), Q4S(2), Q8-review-details(2) | 1 | 예 | OK | `d77869ab5c0500df` |
| M10 | 필수 | main.py:892 | `_read_selection` 본문 3줄 → `try:`로 감싸고 `except Exception:`이면 `fake(state=FINALIZED, state_version=-1), [], {}` | T1-R2·R3·R5(27) | 1 | 예 | OK | `5c3c973cba29ae01` |
| M11 | 필수 | main.py:1573 | `chunk.epoch_id != epochs[track]` → `chunk.epoch_id == epochs[track]` | L05, L06, L11(busy 판) | 1 | 예 | OK | `7ee89b31b85294a3` |
| M15 | 필수 | main.py:1553 | `"저장 오류 · 녹음 지속을 확인할 수 없습니다"` → `"저장 오류 · 녹음 지속 확인 불가"` | L08, L09 | 1 | 예 | OK | `32d2fc13514d1a62` |
| M17 | 선택 | main.py:1583 | `previous = cached[1] if cached is not None and cached[0] == key else {}` → `previous = cached[1] if cached is not None else {}`(20칸 들여쓰기) | L13 | 1 | 예 | OK | `bd253b7fbb2ef0a0` |
| M18 | 선택 | main.py:1592 | `else:` 분기의 `self.captured.setText("수락된 오디오: 없음")` → 삭제 | L12 | 1 | 예 | OK | `cc1045ed163eb0b3` |
| M19 | 선택 | main.py:1583 | 같은 줄 → `previous = {}`(busy 때 캐시 대신 0) | L06, L11 | 1 | 예 | OK | `9277088d27b709ee` |
| M20 | 선택 | main.py:880 | `if self._closing_requested or not a11y.alive(self):` + `return  # closing or destroyed …` 2줄 → 삭제 | QG | 1 | 예 | OK | `51ae92403b411218` |
| M21 | 선택 | main.py:899 | `if writes != self._details_writes:` + `return  # C-R1d …` 2줄 → 삭제 | Q8 | 1 | 예 | OK | `ae636f213f7b0ca5` |
| M22 | 선택 | main.py:798 | `self._selection_generation += 1` → `self._selection_generation += 1 if session_id != self._selection_session else 0` | Q8 복구·확정 | 1 | 예 | OK | `920d39bff312f576` |
| M23 | 선택 | main.py:887(앵커 주석), 888(변경) | `_start_selection`의 `self._inventory_pool.start(task)` → `self.pool.start(task)` | Q9 | 1 | 예 | OK | `0f46a825f0b7e03e` |
| M24 | 선택 | main.py:840 | `if changed:` + `self._set_selection_details(_SELECTION_PENDING)` 2줄 → 삭제 | Q1, Q4(즉시 관측) | 1 | 예 | OK | `b2321a84b52d067b` |

이번 r2에는 단일 지점이 아닌 변이가 없다. r1의 2 span 변이 M6b는 제외됐다. MC-2는 연속 10줄 1 span 안에서 2줄을 옮긴다. M8·M20·M21·M24는 `if`와 `return`(또는 본문) 2줄을 연속 1 span으로 지운다. 변이 sha256 전체 값은 `CHECK` 출력에 있다.

## 3. r1 하네스 대비 바뀐 점

비교 방법은 이렇다. r1·r2 스크립트의 `MUTANTS`를 import해서 span 문자열을 직접 비교했다. 그리고 r1 span이 r2 원본에 몇 번 나오는지 셌다.

| ID | r1 행 → r2 행 | 치환 전/후 문자열 | 비고 |
|---|---|---|---|
| MC-1 | 38 → 38 | 같음 | status.py가 바뀌지 않아 변이 hash도 같다(`60bb386c…`) |
| MC-2 | 29 → 29 | 같음 | 변이 hash가 같다(`74b28ea5…`) |
| M3 | 903 → 904 | 같음 | `_disable_panel`에 1줄이 더해져 행이 1 밀렸다 |
| M4 | 836 → 836 | 같음 | 효과가 늘었다. reset을 생략하면 r2에서 더해진 `panel.summary_candidates.clear()`도 빠진다(지시와 같은 정의) |
| M5 | 66 → 66 | 같음 | 바로 위 주석 줄만 X1 것으로 바뀌었다(span 밖). X1 XT9와 같은 치환이다. GS-P01b 검출 대상은 R4·R8·R9 X7이다 |
| M6 | 1594 → — | **제외** | X1 XT2 |
| M7 | 1572 → — | **제외** | X1 XT5(case-space r2: XT5·XT3). r2 chunks except는 `unknown = True`다 |
| M8 | 896 → 897 | 같음 | |
| M10 | 891 → 892 | 같음 | |
| M11 | 1578 → 1573 | 같음 | r2에서는 busy가 아니고 chunks가 성공한 `else:` 경로에서만 previous를 계산한다 |
| M15 | 1559 → 1553 | 같음 | X1이 미터·삭제 대기를 뒤로 옮겨 행이 6 당겨졌다 |
| M17 | 1585 → 1583 | **바뀜** | 들여쓰기가 16칸에서 20칸이 됐다(`if unknown:`의 `else:` 아래). 본문 글자는 같다 |
| M18 | 1593 → 1592 | 같음 | 이제 `recording is None` 분기(GS-P01b r2가 더한 else)다 |
| M19 | 1585 → 1583 | **바뀜** | M17과 같은 들여쓰기 변경이다. r2에서 chunks 실패는 캐시 대신 `확인 불가`를 쓰므로 이 변이는 **busy일 때만** 작동한다 |
| M20 | 879 → 880 | 같음 | |
| M21 | 898 → 899 | 같음 | |
| M22 | 798 → 798 | 같음 | |
| M23 | 886 → 887 | 같음 | 행은 앵커 주석 기준이다 |
| M24 | 840 → 840 | 같음 | |
| M6b | 1594·1539 → — | **제외** | X1 XT1 |

참고로 r1의 M17·M19 치환 전 문자열(16칸)도 r2 원본에서는 1회로 셌다. 20칸 줄의 뒷부분과 부분 문자열로 겹치기 때문이다. 결과는 같겠지만, r2에서는 실제 줄 전체(20칸)로 다시 고정했다.

## 4. 정의 해석(r1과 같음)

- **M4:** `reset=False`다. `setEnabled(False)`는 남고, session_id=None과 전사·요약·versions·summary_candidates 비움이 빠진다. r3 b.4 원문은 "비활성"도 초기화에 넣지만, U1과 GD-25 P-b는 둘을 나눈다. 비활성까지 지우는 변형은 넣지 않았다.
- **M10:** 단일 span이다. 실제 `Session`은 import되어 있지 않아 duck-typed 가짜를 쓴다. `state_version=-1`은 고정된 review 판과 일치하지 않으므로 항상 `녹음 상태: FINALIZED` 정상 상세가 나온다.
- **M15:** 대체 문구는 `저장 오류 · 녹음 지속 확인 불가`다. 접두를 유지했으므로 정확 일치 단언만 이 변이를 죽인다.
- **M22:** 증가 줄 자체를 조건식으로 바꿨다. 이 시점의 `_selection_session`은 이전 선택이므로 `changed`와 같은 조건이다.
- **M23:** `self._inventory_pool.start(task)`는 파일에 4회 나온다. 그래서 `_start_selection`의 것만 바뀌도록 바로 위 주석 줄(변경 없음)을 앵커로 넣었다.

## 5. 검출 위험과 case-space 관찰([추론], 시험 미실행)

- **선택 경로 위험(r1과 같음):** 선택 코드는 r1과 같다. r1·r2 main.py 차이는 상수 주석, `summary_candidates.clear()`, `_tick`뿐이다.
  - M22는 Q8 복구·확정에서 C-R1d writes 검사가 먼저 막으므로 동치일 가능성이 높다.
  - M8의 Q8-review-details 2행은 같은 이유로 검출하지 않을 수 있다. M8은 Q4·Q4S로 죽을 것으로 본다.
  - M20은 closeEvent가 세대를 올리므로 QG-closing-requested에서 동치일 수 있다. destroyed 행도 closeEvent를 거치면 동치다.
  - M15는 L09가 tick 직후의 indicator를 단언하지 않으면 L08로만 죽는다.
- **case-space r2 §5 L11·L13 행의 절차 열:** 두 행 모두 "chunks X1 주입 → 480 수락 → tick"으로 남아 있다. 그런데 §3.1 설명(105~106행)은 "busy 중 … busy tick"이다.
  - r2 코드에서는 busy가 아닐 때 chunks가 실패하면 `수락된 오디오 (저장 확정과 별개): 확인 불가`가 나온다. 그러면 기대 `mic 0.06초`·`0.01초`와 다르다.
  - 시험이 busy=True를 명시하는지 확인해야 한다. busy이면 chunks를 부르지 않으므로 주입은 발화하지 않는다. 이 경우 "주입 지점 1회 이상 호출" 보조 단언과도 충돌한다.
- **L11 행의 검출 열:** 아직 `M7, M11`이다. M7은 X1으로 옮겨졌다. M19(busy 때 previous 0 → 0.03)는 열에 없지만 §6 선택 목록에는 L06·L11로 적혀 있다.
- **§6 머리말:** 위치 고정 파일 이름이 `work/mutants.py`로 적혀 있다. 실제 파일은 r1 `work/mutants_b.py`, r2 `work/mutants_b2.py`다.
