"""GS-P01b r3 case-space edits (root r37, decisions-r4): head/tail copies under r3/work."""
import pathlib
import shutil

W = pathlib.Path("D:/project/Recoryn/build/gs-p01b/work")
R3 = pathlib.Path("D:/project/Recoryn/build/gs-p01b/r3/work")
R3.mkdir(parents=True, exist_ok=True)
for name in ("case-space-head.md", "case-space-tail.md"):
    shutil.copyfile(W / name, R3 / name)


def edit(name: str, pairs: list[tuple[str, str]]) -> None:
    path = R3 / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, old[:60], text.count(old))
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit("case-space-head.md", [
    ("- **상태:** 작성자 경우의 수 r2(root r31).",
     "- **상태:** 작성자 경우의 수 r3(root r37, 판정 `build/gs-p01b/decisions-r4.json` raw `174d14fa1629cd11…`). root 비작성자 검토 r1(`review-root-r1/report.md` `470eaa78…`, CHANGES_REQUESTED S2 1 / S3 7)을 반영했다. 바뀐 것은 Q10 M22 행 추가(94행), Q1S 실제 손상, 판정 r3·r4 반영, 알려진 잔여 DEF-GS01-15a·DEF-GS01-R9S·C-R1d 부작용, C-R6의 OBS1 예외, 변이 열 분리다. 제품 main.py는 r2와 같다. 아래는 r2 상태 문장이다. 작성자 경우의 수 r2(root r31)."),
    ("root 판정은 `decisions-r1.json`(`512c4d51…`)과 `decisions-r2.json`(`cc12dc1f…`)이다.",
     "root 판정은 `decisions-r1.json`(`512c4d51…`), `decisions-r2.json`(`cc12dc1f…`), `build/gs-p01-contract/decisions-r3.json`(`13c77de61553f96b…`, GD-24·25·27 채택, GD-15a 보류, GD-22a 선택 유지), `build/gs-p01b/decisions-r4.json`(`174d14fa1629cd11…`, 검토 r1 처리)이다."),
    ("| C-R6 | 안전 실패 집합 `(KeyError, ValueError, OSError, sqlite3.Error)`는 모듈 상수 하나이고, 동기 guard 지점이 모두 이 상수를 쓴다 | 모듈 상수 |",
     "| C-R6 | 안전 실패 집합 `(KeyError, ValueError, OSError, sqlite3.Error)`는 모듈 상수 하나(`_SAFE_READ_ERRORS`, X1과 공유)이고, 동기 guard 지점이 모두 이 상수를 쓴다. **예외(GPB-R1-08, r4 판정):** OBS1-FIX 소유 `_recording_live`의 except(main.py 530 근처)는 원소가 같은 문자열 tuple로 남는다. M5는 이 지점에 닿지 않는다. 상수로 바꾸는 일은 이후 main.py 단위가 한다 | 모듈 상수 |"),
    ("| GD-24 | **AP-1.** `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다. details만 비동기다 |",
     "| GD-24 | **판정 r3: AP-1 채택.** `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다. details만 비동기다 |"),
    ("| GD-25 | **P-b.** 선택 실패 때 패널을 비활성으로 두고 초기화한다(`session_id=None`, 전사·요약·versions 비움). 같은 선택을 다시 읽다 실패하면 비활성으로 두되 내용은 유지한다 |",
     "| GD-25 | **판정 r3: P-b 채택.** 선택 실패 때 패널을 비활성으로 두고 초기화한다(`session_id=None`, 전사·요약·versions·요약 후보 콤보 비움). 같은 선택을 다시 읽다 실패하면 비활성으로 두되 내용은 유지한다 |"),
    ("| GD-27 | **범위에 넣는다.** `tests/ui/test_track_health_ui.py:292-300`에 선택 결과 대기만 더한다. 기대의 의미는 바꾸지 않는다 |",
     "| GD-27 | **판정 r3: 포함.** `tests/ui/test_track_health_ui.py:292-300`에 선택 결과 대기와 그 성공 단언(r3, GPB-R1-07)을 더한다. 기대의 의미는 바꾸지 않는다 |"),
    ("| GD-15a | 미판정이라 L14를 추가하지 않는다. busy 중 재개로 epoch가 바뀌면 key가 달라져 0을 쓴다. 이는 BASE와 같은 결과다 |",
     "| GD-15a | **판정 r3: b에서 뺀다. 알려진 S3 잔여 `DEF-GS01-15a`.** busy 중 재개로 epoch가 바뀌면 key가 달라져 수락 오디오가 0.00부터 다시 센다. BASE와 같은 결과이고 L14는 없다. 이후 main.py 단위에서 다시 본다 |"),
    ("| GD-22a 나머지 | M17~M24는 선택 변이로 실행한다. 필수 판정이 나면 필수로 옮긴다 |",
     "| GD-22a 나머지 | **판정 r3: M17~M24는 선택이다.** M22는 r4 판정으로 Q10 행이 KILLED 증거를 낸다(GPB-R1-01) |"),
    ("| Q1S 손상 방식 | **주입으로 바꿨다(계약 r3의 \"세션 데이터 손상\"과 다름).** 같은 선택을 다시 읽는 worker `chunks`에 X4 `ValidationError`를 1회 주입한다 | inventory `inspection_error`를 만들지 않으면서 결정적으로 생기는 실제 손상 형을 이번에 확정하지 못했다. 검출 대상(M3, 같은 선택 경로)은 같다. root 확인 대상이다 |",
     "| Q1S 손상 방식 | **r3: 실제 손상 형(GPB-R1-04).** 실제 정지로 FINALIZED가 된 세션의 `chunks.descriptor` 행을 SQLite에서 `{`로 손상시킨다. 그러면 `chunks`가 `ValidationError('Invalid JSON')`을 내고(X4와 같은 리터럴), inventory 표시는 0(FINALIZED 제외)이며, 영수증은 READY를 유지한다. 계약 b.3 예시 \"chunk descriptor 손상\"과 같다 | r2의 X4 주입은 r3에서 바꿨다. 근거는 검토 probe `test_probe_q1s_real_descriptor_damage`다 |"),
    ("| U9·U10 D | Q4·Q4S·Q8·QG·Q1S는 D=N, Q9는 D=A다. D=E의 선택 대상은 끝난 녹음 세션이 아닌 다른 세션 B다 |",
     "| U9·U10 D | Q4·Q4S·Q8·QG는 D=N, Q9는 D=A다. D=E의 선택 대상은 끝난 녹음 세션이 아닌 다른 세션 B다. **r3:** Q1S는 실제 정지 뒤 그 세션을 손상시키므로 녹음기가 끝난 세션 자신을 든다. D=E 변형(선택 대상 = 끝난 녹음 세션 자신)으로 적는다. ID는 바꾸지 않는다 |"),
    ("- **가족(r2):** T1 단일 읽기 실패 48, T2 상태열 21, L 수락 시간 13, C16P 8, C16W 3. **합계 93**이다.",
     "- **가족(r3):** T1 단일 읽기 실패 48, T2 상태열 22(r3 Q10 추가), L 수락 시간 13, C16P 8, C16W 3. **합계 94**다. r2 93에 GPB-R1-01의 `GSP01B-Q10-superseded-same-selection-failure` 1행을 더했다(같은 선택 재렌더의 세대 증가, C-R1). 이 ID는 r4 `ids.b` 밖의 새 ID다."),
])

R3_RESULTS = """### r3(root r37, decisions-r4)

- **사본(작성자 검증):** `r3/run/cand-lf` = 2b8275a + X1 후보 3파일 + main.py `89feac97…`(r2와 같음) + r3 시험 2개. `r3/run/mut` = 같은 구성의 변이 전용 사본.
- **시험:** `test_gsp01b_safe_reads_ui.py` `cc50dae2…`(1673줄, 수집 94), `test_track_health_ui.py` `7517453b…`(314줄, GD-27 성공 단언 1줄).
- **후보:** 하위 에이전트 LF `sa3-cand-lf-1·2` 각 94/94, CRLF `sa3-cand-crlf-1` 94/94, track_health LF·CRLF 각 43/43, 표본 5 모듈 207/207(`sa3-cand-sample`). 이 세션이 다시 돌린 `r3-cand-lf`(새 모듈 + track_health)는 137/137이다.
- **BASE(`sa3-base-1`):** 68 FAIL / 26 PASS. 기존 93행은 r2 `sa2-base-1`과 행별 결과가 같다. Q10은 FAIL-S(BASE에 비동기 선택 읽기 worker가 없음), Q1S 실제 손상은 PASS(예상과 같음), R4 4행은 새 주입 위치에서도 FAIL이다.
- **변이(`r3/work/mutants_b3.py`, b2와 정의 같음, status.py 원본만 `git show 2b8275a`로 고정; 실측 `r3/work/measured-r3.json`):** 필수 9 모두 KILLED. MC-1 3, MC-2 7, M3 28, M4 10, M5 4, M8 5(r2 4 + Q10), M10 28, M11 4, M15 1행. **M22 KILLED(Q10 1행).** 복원 hash는 후보와 같다. 선택 M17~M21·M23·M24는 r3에서 다시 돌리지 않았다(§5 실측 열은 r2 값).
- **정적:** 두 시험 ruff check·format PASS. main.py는 r2와 bytes가 같다.

"""

edit("case-space-tail.md", [
    ("**M22는 SURVIVED.** 세대를 선택 변경 때만 올려도 같은 선택의 늦은 결과는 C-R1d 쓰기 계수 검사와 직렬 pool 순서 때문에 적용되지 않는다. 중간 상태를 관측하는 행이 없어 동치로 본다. GD-22a에서 필수로 정하면 행 보강이 필요하다.",
     "**M22(r2 실측 SURVIVED)는 동치가 아니었다(GPB-R1-01).** 같은 선택의 읽기 2개(진행 중 1개는 1회 실패, 최신 1개는 성공)에서 M22는 밀려난 실패를 적용해 SAFE와 비활성 패널을 남긴다. 뒤이은 성공은 details만 쓰고 패널을 켜지 않으므로 최종 상태가 \"정상 상세 + 비활성 패널\"이 된다. r3의 Q10 행이 이를 잡는다(§8)."),
    ("| T1-R2·R3·R5(27), Q1S. **Q1(3)은 검출하지 않는다**",
     "| T1-R2·R3·R5(27), Q1S(r3 실제 손상에서도 검출). **Q1(3)은 검출하지 않는다**"),
    ("| T1-R4(4), Q1(3), 추가로 Q2(3) |",
     "| T1-R4(4), Q1(3), 추가로 Q2(3). r3b: R4 주입을 main.py 호출 지점(`ai_bridge.selection`)으로 옮긴 뒤에도 같은 10행이다 |"),
    ("| Q4(2), Q4S(2). **Q8-review-details(2)는 검출하지 않는다**",
     "| Q4(2), Q4S(2), r3 Q10. **Q8-review-details(2)는 검출하지 않는다**"),
    ("r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다. 아래는 r2다.\n",
     R3_RESULTS + "### r2\n\nr1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다. 아래는 r2다.\n"),
    ("- **관련 tests/ui·integration 모듈 LF·CRLF:** 하위 에이전트가 실행한다(`runs/reg2-*`). 결과는 report에 적는다.\n",
     "- **관련 tests/ui·integration 모듈 LF·CRLF(`runs/reg2-*`, 하위 에이전트 실행):** 28 모듈 LF 3419/3419, CRLF 3419/3419.\n"),
    ("- **HEAVY:** `test_basis_a11y_ui`(1254)는 실행하지 않았다. root에 요청한다.",
     "- **HEAVY:** `test_basis_a11y_ui`(1254)는 작성자가 실행하지 않았다. root 큐에 들어갔다(decisions-r3). 결과는 이 문서 작성 시점에 받지 않았다."),
    ("## 7. 제외·미검증",
     """## 7. 제외·미검증

**알려진 잔여(r3, decisions-r4):**
- **DEF-GS01-15a(S3):** busy 중 재개로 epoch가 바뀌면 수락 오디오가 0.00부터 다시 센다. BASE와 같고 L14는 없다. 이후 main.py 단위에서 다시 본다.
- **DEF-GS01-R9S(S3, GPB-R1-05):** `pause_resume`의 읽기가 실패하고 메모리 mode가 {PAUSED, ACTIVE, STARTING} 밖(ENDED·STOPPING)이면 안내 없이 return한다. OBS1 fail-open이 그 상태에서 일시정지 버튼을 열기 때문에 사용자가 누를 수 있다. 제품은 바꾸지 않고, GS-P01c 결과 영역 작업이나 그 뒤에 다시 본다.
- **C-R1d 부작용(GPB-R1-06):** 바뀐 선택의 읽기가 대기 중일 때 다른 경로(예: ai_bridge `:653-654`의 안내 덧붙이기)가 details에 쓰면, 다음 재렌더까지 `WAIT + 안내`가 남는다. 대기 중 선택이 None이 되면 WAIT가 남을 수 있다(추론). BASE는 그때 삭제된 세션 상세를 남기므로 회귀는 아니다. 제품은 바꾸지 않는다.
"""),
])
print("r3 head/tail edited")
