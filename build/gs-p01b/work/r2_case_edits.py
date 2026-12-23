"""GS-P01b r2 case-space edits (root r31): BASE moves to the X1 candidate tree."""
import pathlib

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01b/work")


def edit(name: str, pairs: list[tuple[str, str]]) -> None:
    path = HERE / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, old[:60], text.count(old))
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit("case-space-head.md", [
    ("- **상태:** 작성자 경우의 수(코드보다 먼저 작성). 비작성자 검토 전이다.",
     "- **상태:** 작성자 경우의 수 r2(root r31). BASE를 X1-TICK-FIX 후보 tree로 옮겼다. C-R4 행 27개는 X1 대응표(§3.1)로 옮겼고, L11·L13은 root GD-26 결정에 맞춰 다시 정의했다. r1은 코드보다 먼저 썼고, r2 변경은 후보 r2 코드를 쓰기 전에 이 문서에 먼저 반영했다. 비작성자 검토 전이다."),
    ("- **작성:** rcy-claude-p8(w5:p8). 배정은 root r23이다.",
     "- **작성:** rcy-claude-p8(w5:p8). 배정은 root r23(r1), r31(r2)이다."),
    ("- **BASE:** OBS1-FIX 공개 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(parent `ddbb909`). `src/recoryn/ui/main.py`는 1542줄, `91d9ee8f…`다. 행 번호는 이 BASE 기준이다. 계약 행(fb6c500)과의 대응은 `build/gs-p01b/research/code-map.md`에 있다.",
     "- **BASE(r2):** OBS1 r2 공개 후보 `2b8275a`(parent `ddbb909`, main.py `91d9ee8f…`) archive 위에 X1-TICK-FIX 후보 3파일을 얹은 tree다. 3파일은 main.py `03105b52…`, `tests/ui/test_x1_tick_isolation_ui.py` `1fe436cd…`, `docs/testing/gs-p01-x1-tick-cases.md` `a033e791…`이다(`build/gs-p01-x1-tick-fix/`, REVIEW_READY). 행 번호는 이 BASE의 main.py 기준이다. r1 BASE는 `6a69f8c`였다. 계약 행(fb6c500)과의 대응은 `build/gs-p01b/research/code-map.md`에 있다."),
    ("| C-R4 | `_tick`은 녹음·alert·indicator·미터·삭제 대기를 `ai_bridge.tick()`보다 먼저 갱신한다. `ai_bridge.tick()`과 `chunks` 실패는 안전 집합으로 격리한다(GD-26) | `_tick` 1440~1483 |",
     "| C-R4 | **X1-TICK-FIX가 구현했다(root GD-26 결정, X1-SEVERITY-R1).** 순서 변경과 `ai_bridge.tick()`·`chunks` 격리, chunks 실패 때 '확인 불가'다. GS-P01b는 이 부분을 바꾸지 않는다. 행은 §3.1 대응표로 추적한다 | 없음(BASE에 있음) |"),
    ("| C-L | 수락 시간 label의 previous를 `(recording.session_id, tuple(sorted(epochs.items())))` 캐시에 묶는다. busy·읽기 실패 때 key가 같으면 캐시, 다르면 0이다. `recording is None`이면 `수락된 오디오: 없음`이다 | `_tick` 1465~1476 |",
     "| C-L | 수락 시간 label의 previous를 `(recording.session_id, tuple(sorted(epochs.items())))` 캐시에 묶는다. **busy** 때 key가 같으면 캐시, 다르면 0이다. **읽기 실패**는 root GD-26 결정(X1)에 따라 '확인 불가'이며 캐시를 쓰지 않는다. 계약 C-L의 '읽기 실패면 캐시'는 이 결정으로 대체됐다. `recording is None`이면 `수락된 오디오: 없음`이다 | X1 `_tick`의 chunks 구간 |"),
    ("| GD-26 | **순서 변경 + 안전 집합 격리.** R6-XO 1행으로 순서를 고정한다 |",
     "| GD-26 | **root가 결정했다(X1-SEVERITY-R1).** X1-TICK-FIX가 구현했고, chunks 실패는 '확인 불가'다. GS-P01b의 C-R4 행은 §3.1 대응표로 옮겼다 |"),
    ("- **가족:** T1 단일 읽기 실패 75, T2 상태열 21, L 수락 시간 13, C16P 8, C16W 3. **합계 120**이다(계약 r4와 같고, ID는 `r4/work/case-ids-r4.json`의 `ids.b`와 같다).",
     """- **가족(r2):** T1 단일 읽기 실패 48, T2 상태열 21, L 수락 시간 13, C16P 8, C16W 3. **합계 93**이다.
  - 계약 r4의 120에서 C-R4 행 27개(T1-R6 8, T1-R6-XO 1, T1-R7 18)를 §3.1 대응표로 옮겼다.
  - 남은 93 ID는 `r4/work/case-ids-r4.json`의 `ids.b`에 모두 들어 있다."""),
    ("## 4. 공통 oracle(손 리터럴)",
     """### 3.1 C-R4 행의 X1 대응(RV-01 방식, root r31)

GS-P01b r4의 C-R4 행 27개와 변이 3개는 X1-TICK-FIX의 행과 변이로 추적한다. 근거는 `build/gs-p01-x1-tick-fix/case-space.md`(`a033e791…`) §3·§5·§7이다.

| GS-P01b r4 | 의미 | X1 대응 | 판정 |
|---|---|---|---|
| T1-R6 × {X1, X2, X5, X7} × {N, A}(8) | `ai_bridge.tick` 실패 격리 | X1-TICK-StateConflict(ValueError 계열: X1 DHU·X2·X5의 대표), X1-TICK-sqlite3(X7). 실제 DHU는 X1-R-S·X1-R-D(`_live_tick`)다. 추가로 X1-TICK-KeyError·OSError가 있다 | 부분. X1 행은 D=A뿐이다. D=N(녹음 객체 없음)은 같은 격리 코드(`_tick` 끝 try)라 행이 없다 |
| T1-R6-XO-A(1) | 안전 집합 밖 예외라도 녹음 표시가 먼저 | X1-XO-tick | 완전 |
| T1-R7 × {X1, X2, X3, X4, X6, X7} × {A, P, E}(18) | `_tick` chunks 실패 격리 | X1-CHUNKS-{KeyError(X3), StateConflict(X1·X2·X4 ValueError 계열), OSError(X6), sqlite3(X7)}, 실제 DHU는 X1-R-*다 | 부분. X1 행은 D=A뿐이다. P·E는 녹음 객체가 남아 같은 chunks 구간을 지난다. 기대 label은 r4의 "캐시로 계속"이 아니라 root 결정의 '확인 불가'다 |
| 변이 M6(ai tick 격리 제거) | | X1 XT2 | 완전 |
| 변이 M7(chunks 실패 때 나머지 건너뜀) | | X1 XT5(그리고 XT3 격리 제거) | 완전 |
| 변이 M6b(ai tick 순서 되돌림, 선택) | | X1 XT1 | 완전 |
| 변이 M5의 R6·R7 X7 검출 | | X1 XT9(sqlite3 제거) | 완전. GS-P01b 안에서는 M5가 R4·R8·R9의 X7 행으로 남는다 |

- **덮지 않는 부분:** R6의 D=N, R7의 D=P·E, 예외 X4가 따로 고정되지 않는 점이다. 같은 코드 경로라는 추론에 기댄다. 행을 추가할지는 root가 정한다.
- **L 행 재정의(root GD-26 결정에 따름):**
  - L11은 원래 "chunks 실패 중 480 추가 수락 → 0.06"이었다. 이제는 **busy 중** 480 추가 수락 뒤 busy tick이다. 기대는 `mic 0.06초`(캐시 0.03 + 메모리 0.03)이고, M19(busy 때 previous 0)면 0.03이다.
  - L13은 원래 "새 녹음 + chunks 실패 주입"이었다. 이제는 새 녹음(새 key) + 이전 캐시가 남은 상태의 **busy tick** + 480 수락이다. 기대는 `mic 0.01초`이고, M17(key 비교 제거)이면 0.04다. BASE는 busy일 때 0을 써서 같은 0.01이므로 **BASE PASS(회귀 방지)**다.

## 4. 공통 oracle(손 리터럴)"""),
])

edit("case-space-tail.md", [
    ("## 6. 변이(필수 11, 선택 실행)",
     "## 6. 변이(필수 9 + X1 대응 2, 선택 실행)"),
    ("| M5 | 안전 실패 상수에서 `sqlite3.Error`를 뺀다(1 span) | T1-R4-X7, R6-X7(N·A), R7-X7(A·P·E), R8-X7, R9-X7(A·P) |",
     "| M5 | 안전 실패 상수(X1과 공유하는 `_SAFE_READ_ERRORS`)에서 `sqlite3.Error`를 뺀다(1 span) | T1-R4-X7, R8-X7, R9-X7(A·P) |"),
    ("| M6 | `_tick`의 `ai_bridge.tick()` 격리를 지운다 | T1-R6(8) |\n| M7 | `_tick`의 `chunks` 실패 때 tick의 나머지를 return으로 건너뛴다 | T1-R7(18), L11 |\n",
     "| M6 | X1으로 대응(XT2). GS-P01b 하네스에서는 실행하지 않는다 | — |\n| M7 | X1으로 대응(XT5·XT3). 같다 | — |\n"),
    ("| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11 |",
     "| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11(busy 판) |"),
    ("M6b(ai_bridge.tick 순서 되돌림 → R6-XO)도 실행한다.",
     "M6b는 X1 XT1로 대응한다."),
    ("## 8. 실행 결과(작성자 실행)\n\n코드와 시험을 쓴 뒤 채운다.",
     "## 8. 실행 결과(작성자 실행)\n\nr2 코드와 시험을 쓴 뒤 채운다. r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다."),
])
print("edited")
