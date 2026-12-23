# GS-P01c 변이 하네스(`work/mutants_c.py`, root r35)

- **작성:** rcy-claude-p8 하위 에이전트. 하네스 준비만 했다. **시험은 실행하지 않았다.** 그래서 KILLED·SURVIVED 판정은 없다.
- **원본(hash 고정):** 후보 `candidate/src/recoryn/ui/main.py` `d6e301c6348c9fed502b0678df4301ef2ebfe5a76886f5ccdbdb5b07d6db6fb7`(LF, 1713줄). BASE `run/base-lf/src/recoryn/ui/main.py`(`89feac97…`)에 `work/apply_c.py`를 적용한 것이다. `run/cand-lf`의 main.py도 같은 hash다.
- **스크립트:** `work/mutants_c.py` sha256 `6ab7b5f2c22ff66d7a34cbd15b5ae5d8123df5d7fde81fc75a70daccfb80c503`
- **정의 출처:** case-space §6, 계약 `gs-p01-contract/r4/cases.md` c.4 표(`:331-341`)·c.3 선택 목록(`:293-295`), `research/rows.md` §5. 선택 변이는 `r2/research/unit-c.md` §6(`:340-373`)과 원 정의 `gs-p01-contract/research/warning.md` §6.4(`:354-368`)에서 찾았다.
- **범위:** 필수 11, 권고 추가 후보 2(MO-12, MLT-1), 선택 7(MG11a, MLT-3, MO-6a·b·c, R05x-a·b). 합계 20이다. 바꾸는 파일은 main.py 하나다. 아래 행 번호는 후보 기준이다.

## 1. 사용법(b2와 같은 인터페이스, 파일은 main.py 하나)

```
python build/gs-p01c/work/mutants_c.py CHECK                  # dry-run. 횟수·행·compile()·변이 hash만 보고, 아무것도 쓰지 않는다
python build/gs-p01c/work/mutants_c.py <ID> <target-tree>     # 변이 1개 적용. 예: run/cand-lf를 복사한 소유 사본(run/mut-lf 등)
python build/gs-p01c/work/mutants_c.py RESTORE <target-tree>  # 원본으로 되돌리고 hash 출력
```

- 원본 sha256을 단언한다. 각 span의 치환 전 문자열은 원본에서도, 적용 시점의 텍스트에서도 정확히 1회여야 한다.
- 변이 20개와 원본의 hash가 모두 서로 다른지도 단언한다(충돌 0).
- 대상 tree의 main.py는 원본이거나 알려진 변이본이어야 한다. 아니면 쓰기 전에 거부한다. 원본 위에 한 변이만 쓰므로 tree에 변이는 최대 1개다.
- 쓴 뒤 대상 tree의 `src/recoryn/ui/__pycache__/main.*.pyc`를 지운다.
- 출력 형식: `<ID> applied src/recoryn/ui/main.py=<sha256> pyc_removed=<n>`
- **거부 tree:** `candidate/`, `run/base-lf/`, `run/cand-lf/`. `run/cand-lf`는 정상본 기준 tree라서 b2와 달리 거부 목록에 넣었다. 변이는 그 사본에서 돌린다.
- **MLT-3 실행 조건:** 검출 행이 GS-P01c ID 밖의 QT-S3-03/04다. 그래서 `tests/ui/test_desktop_ui.py`를 함께 실행한다(r4 c.4).

## 2. 변이 표

"검출 행"은 case-space §6(필수)과 rows.md §5·r4 c.3(선택)의 기대다. "[추론] 추가"는 내가 코드에서 읽은 추가 검출 예상이고 실행으로 확인하지 않았다. 행 ID의 접두 `GSP01C-`는 생략했다. 모든 변이는 span 1개이고, 치환 전 문자열이 원본에서 정확히 1회다. `CHECK`의 `compile()`과 사본 적용 뒤 `python -m py_compile` 모두 OK였다.

| ID | 등급 | 정의 | 행 | 치환 전 | 치환 후 | span | 컴파일 | 검출 행(기대) |
|---|---|---|---:|---|---|---:|---|---|
| R05b | 필수 | `_delete_result` 대기·행 없음 분기의 `_announce`를 `warning.setText` 단독으로 | 1216 | `self._announce(`<br>`f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."`<br>`)` | `self.warning.setText(`<br>(같은 f-string)<br>`)` | 1 | OK | G05-{A0,A1}-PENDING-NOROW 2 |
| R05d | 필수 | NOT_FOUND 분기를 같은 방식으로 | 1222 | `self._announce(_REFUSALS["NOT_FOUND"])` | `self.warning.setText(_REFUSALS["NOT_FOUND"])` | 1 | OK | G05-{A0,A1}-NOTFOUND 2 |
| MO-1 | 필수 | `operation()` failure의 결과 호출을 직접 `warning.setText`로 | 529 | `self._announce("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")` | `self.warning.setText("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")` | 1 | OK | O1-{K2,K3,K4}-{A1,A2}-* 11. [추론] 추가: 결과 영역이 쓰이지 않으므로 K2·K3·K4의 A0·A3 10행도 결과 영역 단언에서 FAIL(합 21) |
| MO-2 | 필수 | `_announce` 안의 결과 영역 쓰기 제거 | 1359 | `self.operation_status.setText(text)  # C-O6: written before the alert guard` | (삭제) | 1 | OK | O1 35 + G05 12 + S1(STARTED 제외) 12 = 59 |
| MO-3 | 필수 | `_announce` guard 반전 | 1360 | `if self._alert_text is not None and self.warning.text() == self._alert_text:` | `if not (self._alert_text is not None and self.warning.text() == self._alert_text):` | 1 | OK | O1-*-{A0,A1}-* 20(G05·S1 A0·A1도 추가 검출). [추론] 추가: A2는 완료 직후 warning이 실패 문구, A3은 warning 미갱신으로 O1 A2·A3 15행도 |
| MO-4 | 필수 | guard를 `_alert_text is not None`만 검사 | 1360 | (MO-3과 같은 줄) | `if self._alert_text is not None:` | 1 | OK | O1-K4-A3-* 4 + O1-K1-A3-{F1,F3,F4} 3 = 7 |
| MO-5 | 필수 | 삭제 실패 분기의 `_adopt_pending`과 `refresh_sessions()` 둘 다 제거 | 1193 | `if not self._closing_requested:`<br>`    self._adopt_pending(start, snapshot)`<br>`    self.refresh_sessions()` | (3줄 삭제) | 1 | OK | O1-K1-{A0..A3}-{F1,F3,F4} 12 |
| MO-7 | 필수 | `_deletion_failure_code`의 정확 일치 매핑 루프 제거(Task 규칙만 남김) | 79 | `for kind, closed in _DELETION_CODES:`<br>`    if type(error) is kind and error.args == (closed,):`<br>`        return closed` | (3줄 삭제) | 1 | OK | O1-K1-{A0..A3}-{F3,F4} 8 |
| MO-8 | 필수 | 매핑을 넓혀 임의 예외 `args[0]`(str이면)을 code로 통과 | 82 | `code = getattr(error, "code", None)` | `if error.args and isinstance(error.args[0], str):`<br>`    return error.args[0]  # MO-8: …`<br>`code = getattr(error, "code", None)` | 1 | OK | O1-K1-{A0..A3}-F1 4 |
| MG10 | 필수 | `_announce`가 alert 표시 중이면 결과 영역 쓰기 전에 return(줄 순서 교환) | 1359 | `self.operation_status.setText(text)  # …`<br>`if <guard>:`<br>`    return  # G05R-01: …` | `if <guard>:`<br>`    return  # G05R-01: …`<br>`self.operation_status.setText(text)  # …` | 1 | OK | G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND} 4 + G05-A1-RT-{DONE,FAIL} 2 = 6. [추론] 추가: O1 A1·A2, S1(STARTED 제외) A1 |
| MG11 | 필수 | EXPORTED lambda의 `_announce`를 `warning.setText`로 | 1151 | `export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))` | `export, lambda value: self.warning.setText("오디오 내보내기 완료: " + str(destination))` | 1 | OK | S1-EXPORTED-{A0,A1} 2 |
| MO-12 | 권고 | 정확 일치 밖 예외를 모두 일반 code로(SAFE 규칙 상실) | 82 | Task 규칙 8줄(`code = getattr(…)` ~ `return code`) | `return "OPERATION_FAILED_MEDIA_PRESERVED"  # MO-12: …` | 1 | OK | O1-K1-{A0,A1}-F2 2 + 기존 `test_desktop_independent.py:691`(`test_b21_delete_keeps…[True]`) |
| MLT-1 | 권고 | success의 결과 영역 비움 제거 | 512 | `if a11y.alive(self):  # C-O7 LT-B: …`<br>`    self.operation_status.setText("")` | (2줄 삭제) | 1 | OK | LT-02 |
| MG11a | 선택 | STARTED의 직접 쓰기 두 줄을 `_announce`로(U16) | 636 | `self.operation_status.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")`<br>`self.warning.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")` | `self._announce("AI 실패는 원본 저장을 중단시키지 않습니다.")` | 1 | OK | S1-STARTED-{A1,A2}(A0은 동치) |
| MLT-3 | 선택 | success 비움의 `a11y.alive(self)` guard 제거 | 512 | (MLT-1과 같은 2줄) | `self.operation_status.setText("")` | 1 | OK | QT-S3-03/04(GS-P01c ID 밖, `tests/ui/test_desktop_ui.py` 함께 실행) |
| MO-6a | 선택 | 삭제 실패 재조회를 `fresh_history=True`로 | 1195 | `    self.refresh_sessions()`(삭제 실패 분기, span은 1193~1195) | `    self.refresh_sessions(fresh_history=True)` | 1 | OK | rows.md: O1-K2-*(동등 가능성 큼). §4 참조 |
| MO-6b | 선택 | 닫기 중에도 삭제 실패 뒤 재조회(`_closing_requested` guard 제거) | 1193 | `if not self._closing_requested:`<br>`    self._adopt_pending(start, snapshot)`<br>`    self.refresh_sessions()` | `self._adopt_pending(start, snapshot)`<br>`self.refresh_sessions()`(들여쓰기 한 단계 위) | 1 | OK | rows.md: O1-K2-*(동등 가능성 큼). §4 참조 |
| MO-6c | 선택 | close(종료) 실패를 포함해 `operation()` 실패 뒤 재조회 | 529 | (MO-1과 같은 줄) | (같은 줄)<br>`self.refresh_sessions()  # MO-6c: …` | 1 | OK | rows.md: O1-K2-*(동등 가능성 큼). §4 참조 |
| R05x-a | 선택 | 대기·행 없음 문구를 바꿈 | 1216 | (R05b와 같은 3줄) | `self._announce(`<br>`f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다."`<br>`)` | 1 | OK | G05-A0-PENDING-NOROW(A1은 [추론]: 결과 영역 문구 단언으로 A1도 FAIL 예상) |
| R05x-b | 선택 | 대기·행 없음 호출을 지움 | 1216 | (R05b와 같은 3줄) | `pass  # R05x-b: …` | 1 | OK | G05-A0-PENDING-NOROW(A1은 [추론]: 결과 영역이 빈 채로 남아 A1도 FAIL 예상) |

## 3. 치환 diff(원본 → 변이, 후보 행 번호, 문맥 0)

```diff
===== R05b
@@ -1216 +1216 @@
-            self._announce(
+            self.warning.setText(
===== R05d
@@ -1222 +1222 @@
-            self._announce(_REFUSALS["NOT_FOUND"])
+            self.warning.setText(_REFUSALS["NOT_FOUND"])
===== MO-1
@@ -529 +529 @@
-            self._announce("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")
+            self.warning.setText("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")
===== MO-2
@@ -1359 +1358,0 @@
-        self.operation_status.setText(text)  # C-O6: written before the alert guard
===== MO-3
@@ -1360 +1360 @@
-        if self._alert_text is not None and self.warning.text() == self._alert_text:
+        if not (self._alert_text is not None and self.warning.text() == self._alert_text):
===== MO-4
@@ -1360 +1360 @@
-        if self._alert_text is not None and self.warning.text() == self._alert_text:
+        if self._alert_text is not None:
===== MO-5
@@ -1193,3 +1192,0 @@
-            if not self._closing_requested:
-                self._adopt_pending(start, snapshot)
-                self.refresh_sessions()
===== MO-7
@@ -79,3 +78,0 @@
-    for kind, closed in _DELETION_CODES:
-        if type(error) is kind and error.args == (closed,):
-            return closed
===== MO-8
@@ -81,0 +82,2 @@
+    if error.args and isinstance(error.args[0], str):
+        return error.args[0]  # MO-8: any exception's text passes as the code
===== MG10
@@ -1359 +1358,0 @@
-        self.operation_status.setText(text)  # C-O6: written before the alert guard
@@ -1361,0 +1361 @@
+        self.operation_status.setText(text)  # C-O6: written before the alert guard
===== MG11
@@ -1151 +1151 @@
-            export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))
+            export, lambda value: self.warning.setText("오디오 내보내기 완료: " + str(destination))
===== MO-12
@@ -82,8 +82 @@
-    code = getattr(error, "code", None)
-    if isinstance(error, (StateConflict, ValidationError, RecordingError)) and len(error.args) == 1:
-        candidate = error.args[0]
-        if isinstance(candidate, str) and candidate in Task.SAFE_CODES:
-            code = candidate
-    if not isinstance(code, str) or code not in Task.SAFE_CODES:
-        code = "OPERATION_FAILED_MEDIA_PRESERVED"
-    return code
+    return "OPERATION_FAILED_MEDIA_PRESERVED"  # MO-12: the Task.SAFE_CODES rule is lost
===== MLT-1
@@ -512,2 +511,0 @@
-            if a11y.alive(self):  # C-O7 LT-B: a completed operation starts from no result
-                self.operation_status.setText("")
===== MG11a
@@ -636,2 +636 @@
-            self.operation_status.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")
-            self.warning.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")
+            self._announce("AI 실패는 원본 저장을 중단시키지 않습니다.")
===== MLT-3
@@ -512,2 +512 @@
-            if a11y.alive(self):  # C-O7 LT-B: a completed operation starts from no result
-                self.operation_status.setText("")
+            self.operation_status.setText("")
===== MO-6a
@@ -1195 +1195 @@
-                self.refresh_sessions()
+                self.refresh_sessions(fresh_history=True)
===== MO-6b
@@ -1193,3 +1193,2 @@
-            if not self._closing_requested:
-                self._adopt_pending(start, snapshot)
-                self.refresh_sessions()
+            self._adopt_pending(start, snapshot)
+            self.refresh_sessions()
===== MO-6c
@@ -529,0 +530 @@
+            self.refresh_sessions()  # MO-6c: re-query after any failure, a close too
===== R05x-a
@@ -1217 +1217 @@
-                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."
+                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다."
===== R05x-b
@@ -1216,3 +1216 @@
-            self._announce(
-                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."
-            )
+            pass  # R05x-b: the pending, no-row result call is gone
```

## 4. 정의와 다르게 구현했거나 해석한 점

- **MO-1:** 바로 위 주석 `# C-O1/C-O2: the result area, …`은 남겼다. 코드 의미에는 영향이 없다. 이 변이에서는 결과 영역도 쓰이지 않는다. 그래서 r4의 11행(warning 단언)보다 넓게, K2·K3·K4 21행 전부가 결과 영역 단언에서 걸릴 것으로 예상한다([추론]. r2 `unit-c.md:344`의 "H1이면 O1 전 행"과 같은 뜻이다).
- **MO-5:** 빈 `if` 본문은 컴파일되지 않는다. 그래서 `if not self._closing_requested:` 줄까지 3줄을 지웠다. 의미는 "두 호출 모두 제거"와 같다.
- **MO-8:** 통과 규칙을 정확 일치 루프 **뒤**, Task 규칙 앞에 넣었다. r2 `unit-c.md:350`의 "α-M에서는 그 밖 규칙 쪽 변이"를 따랐다. F3·F4는 루프가 먼저 같은 code를 돌려주므로 영향이 없다. F2는 `args[0]`가 같은 code라서 결과가 같다. F1(`RuntimeError("Authorization: Bearer sk-secret-canary")`, rows.md §3 #17·#20·#23·#26)은 canary 문자열이 code로 노출된다. 검출은 F1 예외의 `args[0]`가 canary를 담은 str일 때만 된다.
- **MO-7·MO-12:** 지운 뒤 `_DELETION_CODES`나 `RecordingError` import가 쓰이지 않게 된다. 실행에는 영향이 없다(lint만 해당).
- **MG10:** 기존 줄 3개의 순서만 바꿨다. 주석 `written before the alert guard`는 그대로라서 사실과 달라지지만 의미에는 영향이 없다.
- **MLT-1(LT 수명 제거):** r2 `unit-c.md` §6.2와 r4 c.4(권고 추가 후보)에 "success의 결과 영역 비움 제거 → LT-02"로 정의돼 있다. 그래서 이것을 쓰고 `MLT-B0`은 따로 두지 않았다. 빈 `if` 본문을 피하려고 alive guard 줄까지 2줄을 지웠다. MO-4는 지시대로 r4의 guard 변이다.
- **MO-6(정의가 "A 또는 B"):** 원 정의(`research/warning.md:361`)는 "재조회를 `fresh_history=True`로 바꾸거나 close 실패에서도 재조회한다"이다. α-M 구조에서 이것을 세 단일 지점으로 나눴다.
  - **MO-6a:** 삭제 실패 분기의 `refresh_sessions(fresh_history=True)`
  - **MO-6b:** 삭제 실패 분기의 `_closing_requested` guard 제거
  - **MO-6c:** `operation()` failure(종료 실패 포함)에 `refresh_sessions()` 추가. r2 `unit-c.md:351`의 "종료 실패 뒤 재조회"를 글자 그대로 옮긴 것이다.
  - **검출 기대 [추론]:** rows.md가 적은 `O1-K2-*`는 6a·6b로는 바뀔 수 없다. K2(종료 실패)는 `_delete_result`를 지나지 않기 때문이다.
    - 6b는 동등 변이로 본다. `closeEvent`가 busy이면 `_closing_requested`를 세우지 않고 return하고, 삭제는 busy인 operation 안에서 돈다. 그래서 삭제 실패 시점에 `_closing_requested`가 참일 수 없다(시험이 직접 세우는 경우만 예외다).
    - 6c는 K2에서 동등이다. `refresh_sessions`가 `_closing_requested`에서 바로 return한다(후보 :685). K3·K4 실패 뒤 재조회가 하나 더 생기지만, "재조회 0" 단언은 K2 행에만 있어 SURVIVED 가능성이 크다.
    - 6a는 K1 행이 결과 뒤 이력 상태나 inventory 타이밍을 단언할 때만 걸릴 수 있다.
- **R05x(정의가 "문구를 바꾸거나 호출을 지운다"):** 두 단일 지점으로 나눴다. R05x-a는 꼬리 문장 ` 목록을 다시 확인합니다.`를 지우고, R05x-b는 호출을 `pass`로 바꾼다. rows.md는 A1을 [추론]으로 남겼다. 지금 구조에서는 결과 영역 단언 때문에 A1도 걸릴 것으로 예상한다([추론]).
- **MG11a:** 지시대로 두 줄을 `_announce` 한 줄로 바꿨다. A0에서는 원본과 관측이 같다(결과 영역과 warning 모두 시작 문구). 그래서 검출 기대는 A1·A2뿐이다.

## 5. 단일 지점 여부

- 20개 모두 span 1개, 연속 구간 1곳이다. 여러 곳을 동시에 바꾸는 변이는 없다.
- MG10만 한 span 안에서 줄 순서를 바꾼다(3줄 → 3줄). diff로는 hunk 2개로 보이지만 연속 구간 1곳이다.
- 같은 지점을 공유하는 변이 묶음이 있다. 원본 기준으로 각각 따로 적용하므로 서로 겹치지 않는다.
  - R05b·R05x-a·R05x-b(1216)
  - MO-3·MO-4(1360)
  - MO-1·MO-6c(529)
  - MO-5·MO-6a·MO-6b(1193)
  - MLT-1·MLT-3(512)
  - MO-8·MO-12(82)
  - MO-2·MG10(1359)

## 6. 구현하지 않은 것

- **MO-9:** R-B(`deletion_status` note) 전용이라 해당 없음이다(r4 c.4).
- **MG11-{P}(나머지 결과 경로를 하나씩 되돌림), MO-13, MLT-2, MLT-4:** r2 `unit-c.md` §6.2 후보지만 r4 필수·권고·선택 목록에 없다. 그래서 넣지 않았다.
- **MO-14(`Task.SAFE_CODES`에 두 code 추가):** `ui/tasks.py` 변이라 main.py 단일 파일 범위 밖이다. r4 목록에도 없다.

## 7. 확인한 것(시험 실행 없음)

환경은 Python 3.13.1 `.venv`, `-B -X utf8`이다.

1. `CHECK`를 1회 돌렸다. 20개 모두 `count=1`, `compile=ok`였고 hash 충돌은 0이었다.
2. scratchpad 사본 tree(후보 main.py 복사)에 20개를 순서대로 적용했다. 매번 `python -m py_compile main.py`가 OK였다.
   - `pyc_removed`는 첫 적용에서 0, 그 뒤 1이었다. 직전 py_compile이 만든 pyc를 지운 것이다.
   - `RESTORE` 뒤 `d6e301c6…`로 돌아오는 것을 확인했다.
3. 거부를 확인했다. 모두 exit 1이었고 쓰기 전에 멈췄다.
   - BASE main.py(`89feac97…`) tree
   - CRLF 사본(`99bd4ba4…`)
   - `candidate/`, `run/base-lf/`, `run/cand-lf/` 경로
   - main.py가 없는 tree
4. 모르는 ID(`MO-6`, `MO-9`)와 인자 없음은 exit 2였다.
5. 실행 전후로 `candidate`, `run/cand-lf`, `run/base-lf`의 main.py hash가 바뀌지 않았다.
6. scratchpad는 지웠다.
