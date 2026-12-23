# GS-P01b 변이 하네스(`work/mutants_b.py`)

- **작성:** rcy-claude-p8 하위 에이전트. 하네스 준비만 했다. **시험은 실행하지 않았다.** 그래서 KILLED·SURVIVED 판정은 없다.
- **원본(hash 고정):**
  - 후보 `candidate/src/recoryn/ui/main.py` `ed8c24caf9c52fc20672be79607803bfd7f087627975c9046f258062bca2bcf7`(LF, 1658줄)
  - BASE `run/base-lf/src/recoryn/app/status.py` `6987c7a5dc3ca553e6f2d00bfb9fff28c36154a38a1d886cd6c19638b4b4da7f`. 후보는 이 파일을 바꾸지 않았고, HEAD `src/recoryn/app/status.py`와 hash가 같다.
- **스크립트:** `work/mutants_b.py` sha256 `a016b63fc3fa203affd4a3109e0f875636206a2e6fb135884c7c4b1185b86245`
- **정의 출처:** `case-space.md` §6, 계약 `gs-p01-contract/r4/cases.md` b.4 필수 변이 표와 b.3 "변이" 목록. 아래 행 번호는 후보 `main.py`와 BASE `status.py` 기준이다.

## 1. 사용법

```
python build/gs-p01b/work/mutants_b.py CHECK                  # dry-run. 횟수·행·compile()·변이 hash만 보고, 아무것도 쓰지 않는다
python build/gs-p01b/work/mutants_b.py <ID> <target-tree>     # 변이 1개 적용
python build/gs-p01b/work/mutants_b.py RESTORE <target-tree>  # 두 파일을 원본으로 되돌리고 hash 출력
```

- `<target-tree>`는 `src/recoryn/ui/main.py`와 `src/recoryn/app/status.py`를 모두 가진 소유 사본이다. 예: `run/cand-lf`를 복사한 변이 전용 tree.
- **보장 1(정확 치환):** 원본 두 파일의 sha256을 단언한다. 각 span의 치환 전 문자열은 원본에 정확히 1회 있어야 하고, 적용 시점의 텍스트에도 정확히 1회 있어야 한다. 적용 결과가 원본과 같으면 실패한다.
- **보장 2(한 번에 하나):** 변이를 적용하면 대상 파일에는 변이본을 쓰고, 다른 파일에는 원본을 쓴다. 그래서 tree에 변이는 최대 1개만 있다.
- **보장 3(거부):** 대상 tree의 두 파일은 각각 "원본이거나 이미 알려진 변이본"이어야 한다. 그 밖의 tree는 쓰기 전에 거부한다. 거부를 확인한 경우는 다음과 같다.
  - BASE `main.py`(`91d9ee8f…`)
  - CRLF 사본
  - `candidate/` 경로
  - `run/base-lf/` 경로
  - 모르는 ID(exit 2)
- **보장 4(stale pyc):** 쓴 뒤에 대상 tree의 두 파일 `__pycache__/<stem>.*.pyc`를 지운다. 같은 크기의 내용을 같은 초에 다시 쓰면 이전 bytecode가 재사용될 수 있기 때문이다. 예: M11은 `!=`를 `==`로 바꿔 크기가 같다.
- 출력은 ASCII다. `<ID> applied src/recoryn/ui/main.py=<sha256> src/recoryn/app/status.py=<sha256> pyc_removed=<n>` 형식이다.
- 판정 규칙(§6)은 다음 순서다. 정상본 PASS → 변이 적용 → 목표 행 FAIL이면 KILLED → RESTORE. RESTORE 출력 hash가 위 원본 hash와 같은지 확인한다.

## 2. 요약 표

컴파일 확인은 두 가지로 했다. 하나는 `CHECK`의 `compile()`이다. 다른 하나는 scratchpad 사본 tree에서 실제 적용(`mutants_b.py <ID> <tree>`)을 한 뒤 `python -m py_compile main.py status.py`를 돌린 것이다. 20개 모두 OK다. 끝으로 RESTORE를 실행해 원본 hash 두 개가 되돌아오는 것을 확인했다(Python 3.13.1, `.venv`).

| ID | 구분 | 파일:행 | 정의(구현) | 치환 전 → 후(요약, 정확 문자열은 §3) | 기대 검출 행(case-space §6) | span | 원본 1회 | py_compile | 변이 sha256(앞 16) |
|---|---|---|---|---|---|---|---|---|---|
| MC-1 | 필수 | status.py:38 | PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | `return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"` → `return "Ⅱ 일시정지"` | C16P-sf0-ack0-fail0, C16W-after-pause, C16W-next-tick | 1 | 예 | OK | `60bb386cbe54f3da` |
| MC-2 | 필수 | status.py:29~38 | PAUSED 분기를 첫 분기(storage_failed 앞)로 올린다(r4 고정) | storage_failed·ack_pending·failure·START_FAILED 8줄 + PAUSED 2줄 → PAUSED 2줄 + 그 8줄 | C16P 플래그 참 7행 | 1(연속 10줄 안의 2줄 이동) | 예 | OK | `74b28ea538251b9c` |
| M3 | 필수 | main.py:903 | `_apply_selection` 실패 분기(`value is None`)에서 SAFE setPlainText 줄을 지운다 | `self._set_selection_details(_SELECTION_SAFE)  # a failed read leaves no stale detail` → 삭제 | T1-R2·R3·R5(27), Q1(3), Q1S | 1 | 예 | OK | `b1b9d26707751f79` |
| M4 | 필수 | main.py:836 | 동기 `ai_bridge.selection` guard 실패 분기의 패널 초기화(reset)를 없앤다 | `self._disable_panel(reset=session_id != self._selection_shown)` → `self._disable_panel(reset=False)` | T1-R4(4), Q1(3) | 1 | 예 | OK | `b69e7b606fec3256` |
| M5 | 필수 | main.py:66 | `_SAFE_READ_ERRORS`에서 `sqlite3.Error`를 뺀다 | `(KeyError, ValueError, OSError, sqlite3.Error)` → `(KeyError, ValueError, OSError)` | R4-X7, R6-X7(N·A), R7-X7(A·P·E), R8-X7, R9-X7(A·P) = 9 | 1 | 예 | OK | `8d38b401214fe57b` |
| M6 | 필수 | main.py:1594~1597 | `_tick`의 `ai_bridge.tick()` try/except 격리를 없앤다(호출만 남김) | `try:`/`self.ai_bridge.tick()`/`except _SAFE_READ_ERRORS:`/`pass …` 4줄 → `self.ai_bridge.tick()` | T1-R6(8) | 1 | 예 | OK | `5a4ef9c882069168` |
| M7 | 필수 | main.py:1572 | `_tick`의 chunks 실패 except에서 tick 나머지를 건너뛴다 | `chunks = None  # C-R4: isolated; …` → `return` | T1-R7(18), L11 | 1 | 예 | OK | `71a4de309f0c917f` |
| M8 | 필수 | main.py:896~897 | `_apply_selection`의 세대·선택 비교를 지운다 | `if generation != … or session_id != self.selected_session():` + `return  # superseded …` 2줄 → 삭제 | Q4(2), Q4S(2), Q8-review-details(2) | 1 | 예 | OK | `f2f34ac874795ca6` |
| M10 | 필수 | main.py:891~893 | `_read_selection`이 읽기 실패 대신 빈 chunks와 정상 상세 DTO를 돌려준다 | 본문 3줄 → 같은 3줄을 `try:`로 감싸고, `except Exception:`이면 `fake(state=FINALIZED, state_version=-1), [], {}`를 반환 | T1-R2·R3·R5(27) | 1 | 예 | OK | `5ffac0336db528b1` |
| M11 | 필수 | main.py:1578 | captured previous의 epoch 비교를 뒤집는다 | `chunk.epoch_id != epochs[track]` → `chunk.epoch_id == epochs[track]` | L05, L06, L11 | 1 | 예 | OK | `dab30718603c3916` |
| M15 | 필수 | main.py:1559 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | `"저장 오류 · 녹음 지속을 확인할 수 없습니다"` → `"저장 오류 · 녹음 지속 확인 불가"` | L08, L09 | 1 | 예 | OK | `4dce3ff66d2f56a6` |
| M17 | 선택 | main.py:1585 | 캐시 key 비교 `cached[0] == key`를 없앤다 | `previous = cached[1] if cached is not None and cached[0] == key else {}` → `previous = cached[1] if cached is not None else {}` | L13 | 1 | 예 | OK | `6fd4d45989408e02` |
| M18 | 선택 | main.py:1593 | `recording is None` 분기의 `수락된 오디오: 없음` setText를 지운다 | `self.captured.setText("수락된 오디오: 없음")` → 삭제 | L12 | 1 | 예 | OK | `08cdd3fa6e6735e6` |
| M19 | 선택 | main.py:1585 | busy·실패 때 캐시 대신 0을 쓴다 | 같은 줄 → `previous = {}` | L06, L11 | 1 | 예 | OK | `82a03a5e69babc2d` |
| M20 | 선택 | main.py:879~880 | `_start_selection` complete의 닫기·파괴 guard를 지운다 | `if self._closing_requested or not a11y.alive(self):` + `return  # closing or destroyed …` 2줄 → 삭제 | QG | 1 | 예 | OK | `123d0a33ec17294f` |
| M21 | 선택 | main.py:898~899 | 명시 상세 우선(`writes != self._details_writes`) 검사를 지운다 | `if writes != self._details_writes:` + `return  # C-R1d …` 2줄 → 삭제 | Q8 | 1 | 예 | OK | `3de48e8ce64182c3` |
| M22 | 선택 | main.py:798 | 세대를 선택이 바뀔 때만 올린다 | `self._selection_generation += 1` → `self._selection_generation += 1 if session_id != self._selection_session else 0` | Q8 복구·확정 | 1 | 예 | OK | `c55579604ff560dc` |
| M23 | 선택 | main.py:887 | `_start_selection`의 선택 읽기를 제어 pool에 제출한다 | `self._inventory_pool.start(task)` → `self.pool.start(task)`(바로 위 주석 줄로 위치 고정) | Q9 | 1 | 예 | OK | `797a2bf004a8a792` |
| M24 | 선택 | main.py:840~841 | 선택 변경 때 WAIT 대기 문구 setText를 생략한다 | `if changed:` + `self._set_selection_details(_SELECTION_PENDING)` 2줄 → 삭제 | Q1, Q4(즉시 관측) | 1 | 예 | OK | `45e9aefae69b0a18` |
| M6b | 선택 | main.py:1594 → 1539 | 격리된 `ai_bridge.tick()` 블록을 `_tick` 앞쪽(녹음 사실 갱신 전, BASE 순서)으로 되돌린다 | 끝의 try/except 4줄 삭제 + `# C-R4 (GD-26): …` 주석 앞에 같은 4줄 삽입 | R6-XO | **2** | 예(각 span) | OK | `a2e074f00b743d97` |

변이 sha256 전체 값은 `python mutants_b.py CHECK` 출력에 있다. 위 값은 그 출력의 앞 16자리다.

## 3. 치환 전/후 정확 문자열(여러 줄 변이)

한 줄 변이(MC-1, M4, M5, M7, M11, M15, M17, M19, M22, M23)는 §2 표의 문자열이 그대로 치환 전/후다(들여쓰기와 줄 끝 `\n` 포함, 스크립트 `MUTANTS` 참조). 여러 줄 변이는 아래와 같다.

**MC-2**(status.py 29~38, 연속 1 span)

```python
# 전
    if facts.storage_failed:
        return "저장 오류 · 확정된 원본 보존 · 종료 확인 필요"
    if facts.ack_pending:
        return "종료 확인 대기 · 일부 원본 보존"
    if facts.failure:
        return "장치 오류 · 일부 원본 보존 · 상태 확인 필요"
    if facts.control_mode == "START_FAILED":
        return "시작 실패 · 기존 원본 보존 · 시작 조건을 확인하세요"
    if facts.control_mode == "PAUSED":
        return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"
# 후
    if facts.control_mode == "PAUSED":
        return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"
    if facts.storage_failed:
        ... (위 8줄 그대로)
```

**M3**(main.py 903, 1줄 삭제)

```python
# 전
            self._disable_panel(reset=reset)
            self._set_selection_details(_SELECTION_SAFE)  # a failed read leaves no stale detail
            return
# 후
            self._disable_panel(reset=reset)
            return
```

**M6**(main.py 1594~1597)

```python
# 전
        try:
            self.ai_bridge.tick()
        except _SAFE_READ_ERRORS:
            pass  # C-R4: isolated; the AI status keeps its last text until a later tick
# 후
        self.ai_bridge.tick()
```

**M8**(main.py 896~897, 2줄 삭제)

```python
# 전
    def _apply_selection(self, generation: int, session_id: str, writes: int, value: Any) -> None:
        if generation != self._selection_generation or session_id != self.selected_session():
            return  # superseded by a newer selection read
        if writes != self._details_writes:
# 후
    def _apply_selection(self, generation: int, session_id: str, writes: int, value: Any) -> None:
        if writes != self._details_writes:
```

**M10**(main.py 891~893)

```python
# 전
        session = self.library.get_session(session_id)
        chunks = self.library.chunks(session_id)
        return session, chunks, self.library.capture_health(session_id)
# 후
        try:
            session = self.library.get_session(session_id)
            chunks = self.library.chunks(session_id)
            return session, chunks, self.library.capture_health(session_id)
        except Exception:  # M10: a failed read passes as an empty, normal detail
            fake = type("S", (), {"state": SessionState.FINALIZED, "state_version": -1})()
            return fake, [], {}
```

**M18**(main.py 1593, 1줄 삭제). `else:` 아래 `self._captured_cache = None`은 남는다.

**M20**(main.py 879~880, 2줄 삭제)

```python
# 전
            self._selection_tasks.discard(task)
            if self._closing_requested or not a11y.alive(self):
                return  # closing or destroyed: a late selection result changes nothing
            self._apply_selection(generation, session_id, writes, value)
# 후
            self._selection_tasks.discard(task)
            self._apply_selection(generation, session_id, writes, value)
```

**M21**(main.py 898~899, 2줄 삭제): `if writes != self._details_writes:`와 `return  # C-R1d: an explicit detail shown after this request keeps the slot`

**M24**(main.py 840~841, 2줄 삭제): `if changed:`와 `self._set_selection_details(_SELECTION_PENDING)`. `changed` 변수는 쓰이지 않게 되지만 컴파일된다.

**M6b**(2 span, 순서대로 적용)

```python
# span 1(main.py 1594~1597): M6의 "전" 4줄 → 삭제
# span 2(main.py 1539, 앵커 줄 앞에 삽입)
# 전
        # C-R4 (GD-26): recording, device and storage facts come first, so an AI or
# 후
        try:
            self.ai_bridge.tick()
        except _SAFE_READ_ERRORS:
            pass  # C-R4: isolated; the AI status keeps its last text until a later tick
        # C-R4 (GD-26): recording, device and storage facts come first, so an AI or
```

## 4. 정의와 다르게 또는 해석해 구현한 점

- **M4:** 오케스트레이터 지시대로 `reset=False`로 바꿨다. `_disable_panel` 안의 `panel.setEnabled(False)`는 남는다. 그래서 이 변이가 없애는 것은 `session_id=None`과 전사·요약·versions 비움뿐이다.
  - r3 b.4 원문은 "초기화는 비활성, `panel.session_id=None`, … 비움"이라고 해서 비활성까지 초기화에 넣는다. 반면 case-space §2 U1과 GD-25 P-b는 비활성과 초기화를 나눈다.
  - 비활성까지 지우는 변형(`_disable_panel(...)` 줄 전체 삭제)은 넣지 않았다. 필요하면 같은 방식으로 1 span 추가가 가능하다.
  - 참고: `ContentPanel.load`(`ui/content.py:311`)는 읽기 전에 `self.session_id = session_id`를 쓴다. 그래서 새 창에서도 R4 실패 뒤 `panel.session_id`가 남는다. 이 변이는 `panel.session_id is None` 단언이 있으면 비동치다 [추론].
- **M10:** 단일 span으로 만들려고 `_read_selection` 본문 전체를 `try/except Exception`으로 감쌌다. 실패하면 duck-typed 가짜 세션을 돌려준다(`state=SessionState.FINALIZED`, `state_version=-1`).
  - 실제 `Session`은 `main.py`에 import되지 않았다. 그래서 import 줄을 바꾸지 않으려고 이 방식을 골랐다.
  - `state_version=-1`은 고정된 review 판(state_version)과 일치하지 않는다. 그래서 항상 `녹음 상태: FINALIZED`와 `확정 청크: 0`이 있는 정상 상세가 나온다.
  - R3·R5 실패 때 이미 읽은 실제 session도 가짜로 바뀐다. 검출 근거(정상 상세에 `녹음 상태:`가 있음)에는 영향이 없다.
  - `Exception`을 잡는 것은 `Task.run`이 모든 Exception을 실패로 바꾸는 범위와 같다.
- **M15:** 대체 리터럴은 `저장 오류 · 녹음 지속 확인 불가`다. 앞부분 `저장 오류 · `를 유지했으므로 정확 일치 단언만 이 변이를 죽인다. 제품의 다른 리터럴과도 겹치지 않는다. `_show_capture_status()`의 `저장 오류 · 확정된 원본 보존 · 종료 확인 필요`를 고르면 override 줄 삭제와 같아지므로 피했다.
- **M7:** 후보는 C-R4에 따라 미터·삭제 대기·indicator·alert·track_health를 chunks 읽기보다 먼저 갱신한다. 그래서 `return`이 건너뛰는 것은 captured label과 캐시 갱신, 끝의 `ai_bridge.tick()`뿐이다. r4 원문의 "captured·미터·삭제 대기"는 fb6c500 순서 기준이다.
- **M8·M20·M21·M24:** `if` 줄만 지우면 남은 `return`이 고아 들여쓰기가 되어 문법 오류가 난다. 그래서 `if`와 `return` 2줄(연속 1 span)을 함께 지웠다. M3·M18은 1줄 삭제다.
- **M22:** `changed`는 바로 아래에서 계산된다. 증가 줄 자체를 `+= 1 if session_id != self._selection_session else 0`으로 바꿨다. 이 시점의 `_selection_session`은 이전 호출의 선택이므로 `changed`와 같은 조건이다.
- **M23:** `self._inventory_pool.start(task)`는 파일에 4회 나온다. 그래서 `_start_selection`의 것만 바뀌도록 바로 위 주석 줄(변경 없음)을 앵커로 span에 넣었다.
- **MC-2:** 이동이지만 연속 10줄 1 span 치환으로 구현했다. START_FAILED 분기보다도 앞으로 간다. control_mode가 PAUSED이면 START_FAILED와 동시에 참일 수 없으므로 r4 정의("첫 분기")와 같다.
- **M6b(단일 지점 아님):** 블록 이동이라 **2 span**(끝 4줄 삭제 + 앞 앵커 앞 삽입)이다. 각 span은 원본과 적용 시점에서 각각 정확히 1회임을 단언한다.
  - 격리(try/except)는 유지한다. 맨 앞으로 bare 호출만 옮기면 M6과 섞이기 때문이다.
  - R6-XO(안전 집합 밖 예외)는 녹음 사실보다 먼저 tick을 끊는다.
- **넣지 않은 선택 변이:** b.3이 선택으로 유지한 r1의 MC-3, M12, M13, M14, M16은 이번 지시 목록에 없어서 넣지 않았다.

## 5. 검출 위험 메모([추론], 시험 미실행)

후보 코드를 읽고 추론한 것이다. 실행으로 확인하지 않았다. 작성자 실행 때 대조한다.

- **M22는 생존(동치) 가능성이 높다.** Q8 복구·확정 경로는 다음 순서로 진행된다.
  1. 선택 읽기 v0가 barrier에 묶인다.
  2. done이 `refresh_sessions()`를 부르고 `_pin_review`가 `details.setPlainText`를 부른다. 이때 `_details_written`가 writes를 올린다.
  3. v0가 도착하면 `writes != self._details_writes`로 버려진다.

  세대 비교와 무관하게 C-R1d 검사가 먼저 막는 것이다. 또 `_inventory_pool`이 직렬이라 inventory 재렌더는 v0 뒤에 실행된다. 이 경우 case-space §6의 M22 검출 행(Q8 복구·확정)으로는 죽지 않는다.
- **M8의 Q8-review-details 2행도 같은 이유로 검출하지 않을 수 있다.** M8은 Q4·Q4S(B 결과가 writes 검사를 통과해 적용됨)로 죽을 것으로 본다.
- **M20은 QG-closing-requested에서 동치일 수 있다.** `closeEvent`가 busy가 아니면 `_selection_generation += 1`을 한다. 그래서 늦은 결과는 `_apply_selection`의 세대 비교에서 return한다. 그 뒤 `_start_selection()`은 `_closing_requested`로 return한다. QG-destroyed가 closeEvent를 거치지 않고 파괴하면 `selected_session()`이 삭제된 C++ 객체를 만져 예외가 나므로 검출된다. closeEvent를 거치면 거기서도 동치다.
- **M21은 Q8-review에서 검출될 것으로 본다.** writes 검사가 없으면 v0가 재렌더 전에 적용된다. 그러면 `_review_details`가 해제되고 최종 details가 일반 상세가 된다.
- **M15·L09:** L09(`_show_capture_status()`만 호출한 뒤의 indicator)가 tick 직후 indicator를 따로 단언하지 않으면 이 변이는 L08로만 죽는다.
- **M7:** 위 §4와 같이 미터·삭제 대기는 건너뛰지 않는다. T1-R7 행이 captured label(캐시 값)이나 AI 상태를 단언해야 검출된다.

## 6. 검증 기록과 정리

- `CHECK`: 20개 변이 모두 `count=1`, `compile=ok`, 출력 `CHECK ok 20 mutants`
- scratchpad 사본 tree에서 20개를 차례로 적용했다. 매번 두 파일 `py_compile`이 OK였고, 다른 파일은 원본 hash로 되돌아갔다(보장 2). 끝으로 RESTORE 출력과 `sha256sum`이 `ed8c24ca…`·`6987c7a5…`인 것을 확인했다.
- 거부 경로 5종을 확인했다(§1 보장 3). 후보·`run/base-lf` 원본 hash는 작업 전후로 같다.
- scratchpad 임시 tree는 지웠다. 후보, 사본 tree, case-space에는 쓰지 않았다.
