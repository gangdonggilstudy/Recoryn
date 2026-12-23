## 6. 변이(필수 9 + X1 대응 2, 선택 실행)

정의는 계약 `r4/cases.md` b.4 표를 따른다. 위치는 후보 코드에서 다시 고정한다(r1 `work/mutants_b.py`, r2 `work/mutants_b2.py`).

| 변이 | 정의(단일 지점) | 검출 행 |
|---|---|---|
| MC-1 | `app/status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P-sf0-ack0-fail0, C16W-after-pause, C16W-next-tick |
| MC-2 | `app/status.py`의 PAUSED 분기를 첫 분기(storage_failed 앞)로 올린다 | C16P 플래그 참 7행 |
| M3 | 비동기 선택 읽기 실패 적용 분기에서 SAFE setPlainText를 지운다 | T1-R2·R3·R5(27), Q1S(r3 실제 손상에서도 검출). **Q1(3)은 검출하지 않는다**: 후보의 Q1은 동기 load 실패 경로라 비동기 분기를 지나지 않는다(r2 실측) |
| M4 | 동기 `ai_bridge.selection` guard 실패 분기에서 패널 초기화를 지운다(`reset=False`) | T1-R4(4), Q1(3), 추가로 Q2(3). r3b: R4 주입을 main.py 호출 지점(`ai_bridge.selection`)으로 옮긴 뒤에도 같은 10행이다 |
| M5 | 안전 실패 상수(X1과 공유하는 `_SAFE_READ_ERRORS`)에서 `sqlite3.Error`를 뺀다(1 span) | T1-R4-X7, R8-X7, R9-X7(A·P) |
| M6 | X1으로 대응(XT2). GS-P01b 하네스에서는 실행하지 않는다 | — |
| M7 | X1으로 대응(XT5·XT3). 같다 | — |
| M8 | 비동기 선택 결과 적용의 세대·선택 비교 줄을 지운다 | Q4(2), Q4S(2), r3 Q10. **Q8-review-details(2)는 검출하지 않는다**: 늦은 v0 결과는 C-R1d의 쓰기 계수 검사가 먼저 버린다(r2 실측, 이중 방어) |
| M10 | worker가 읽기 실패 대신 빈 chunks·정상 상세 DTO를 돌려준다 | T1-R2·R3·R5(27), 추가로 Q1S |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11(busy 판), 추가로 L07 |
| M15 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | L08. L09는 다른 indicator 문구(종료 확인 필요)를 단언하므로 검출하지 않는다 |

- **선택 실행(GD-22a 권고 후보와 계약 선택):** M17(캐시 key 비교 제거 → L13), M18(녹음 소멸 때 초기화 생략 → L12), M19(busy·실패 때 previous 0 → L06·L11), M20(닫기·파괴 guard 제거 → QG), M21(명시 상세 우선 제거 → Q8), M22(세대를 선택 변경 때만 증가 → Q8 복구·확정), M23(선택 읽기를 제어 pool에 제출 → Q9), M24(대기 문구 생략 → Q1·Q4). M6b는 X1 XT1로 대응한다.
- **선택 실행 결과(r2 실측):** M17 → L13, M18 → L12, M19 → L06·L11, M20 → QG-destroyed(QG-closing은 closeEvent의 세대 증가로 동치), M21 → Q8-track-health, M23 → Q9(그리고 Q8 3행), M24 → Q4(2)(그리고 R2·R3·R5). **M22(r2 실측 SURVIVED)는 동치가 아니었다(GPB-R1-01).** 같은 선택의 읽기 2개(진행 중 1개는 1회 실패, 최신 1개는 성공)에서 M22는 밀려난 실패를 적용해 SAFE와 비활성 패널을 남긴다. 뒤이은 성공은 details만 쓰고 패널을 켜지 않으므로 최종 상태가 "정상 상세 + 비활성 패널"이 된다. r3의 Q10 행이 이를 잡는다(§8).
- **판정 규칙:** 정상본 PASS, 변이 적용본에서 목표 행의 목표 단언 FAIL이면 KILLED다. 수집·import 오류만 난 경우는 세지 않는다. 변이는 소유 사본에서 하나씩 적용하고, 치환이 정확히 1회인지 단언한다.

## 7. 제외·미검증

**알려진 잔여(r3, decisions-r4):**
- **DEF-GS01-15a(S3):** busy 중 재개로 epoch가 바뀌면 수락 오디오가 0.00부터 다시 센다. BASE와 같고 L14는 없다. 이후 main.py 단위에서 다시 본다.
- **DEF-GS01-R9S(S3, GPB-R1-05):** `pause_resume`의 읽기가 실패하고 메모리 mode가 {PAUSED, ACTIVE, STARTING} 밖(ENDED·STOPPING)이면 안내 없이 return한다. OBS1 fail-open이 그 상태에서 일시정지 버튼을 열기 때문에 사용자가 누를 수 있다. 제품은 바꾸지 않고, GS-P01c 결과 영역 작업이나 그 뒤에 다시 본다.
- **C-R1d 부작용(GPB-R1-06):** 바뀐 선택의 읽기가 대기 중일 때 다른 경로(예: ai_bridge `:653-654`의 안내 덧붙이기)가 details에 쓰면, 다음 재렌더까지 `WAIT + 안내`가 남는다. 대기 중 선택이 None이 되면 WAIT가 남을 수 있다(추론). BASE는 그때 삭제된 세션 상세를 남기므로 회귀는 아니다. 제품은 바꾸지 않는다.


- 계약 b.3 "제외와 사유"를 따른다(비동기 C→B 역순, `inspection_error` × Q4S, X8 `Library is closed`, R3·R4·R5 × D≠N, L14, key에서 session_id만 뺀 변이, G01BR-16(b)).
- Q1S는 주입으로 바꿨다(§2). 실제 세션 데이터 손상 형은 확인하지 않았다.
- R9의 "안전 문구"는 만들지 않았다(§2 U3).
- 실제 GUI 클릭, 창 모드 stderr(QG의 C++ 메시지는 stderr capture로 대신 본다), Windows 실장비는 실행하지 않는다.

## 8. 실행 결과(작성자 실행)

### r3(root r37, decisions-r4)

- **사본(작성자 검증):** `r3/run/cand-lf` = 2b8275a + X1 후보 3파일 + main.py `89feac97…`(r2와 같음) + r3 시험 2개. `r3/run/mut` = 같은 구성의 변이 전용 사본.
- **시험:** `test_gsp01b_safe_reads_ui.py` `cc50dae2…`(1673줄, 수집 94), `test_track_health_ui.py` `7517453b…`(314줄, GD-27 성공 단언 1줄).
- **후보:** 하위 에이전트 LF `sa3-cand-lf-1·2` 각 94/94, CRLF `sa3-cand-crlf-1` 94/94, track_health LF·CRLF 각 43/43, 표본 5 모듈 207/207(`sa3-cand-sample`). 이 세션이 다시 돌린 `r3-cand-lf`(새 모듈 + track_health)는 137/137이다.
- **BASE(`sa3-base-1`):** 68 FAIL / 26 PASS. 기존 93행은 r2 `sa2-base-1`과 행별 결과가 같다. Q10은 FAIL-S(BASE에 비동기 선택 읽기 worker가 없음), Q1S 실제 손상은 PASS(예상과 같음), R4 4행은 새 주입 위치에서도 FAIL이다.
- **변이(`r3/work/mutants_b3.py`, b2와 정의 같음, status.py 원본만 `git show 2b8275a`로 고정; 실측 `r3/work/measured-r3.json`):** 필수 9 모두 KILLED. MC-1 3, MC-2 7, M3 28, M4 10, M5 4, M8 5(r2 4 + Q10), M10 28, M11 4, M15 1행. **M22 KILLED(Q10 1행).** 복원 hash는 후보와 같다. 선택 M17~M21·M23·M24는 r3에서 다시 돌리지 않았다(§5 실측 열은 r2 값).
- **정적:** 두 시험 ruff check·format PASS. main.py는 r2와 bytes가 같다.

### r2

r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다. 아래는 r2다.

- **사본:**
  - `run/base2-lf`: 2b8275a + X1 3파일
  - `run/cand2-lf`: + r2 main.py `89feac97…`, GD-27 `test_track_health_ui.py` `9c09cf42…`, 시험 `9218aefc…`
  - `run/cand2-crlf`: autocrlf=true archive + 같은 파일 CRLF, .py 242/242
  - `run/mut2`: 변이 전용
- **실행기:** `work/run.sh`. 메모리 L34 기준으로 거부한다.
- **후보:** LF `sa2-cand-1~3` 각 93/93(25.7~29.2초), CRLF `sa2-crlf-1` 93/93. 하위 에이전트가 실행했고, 이 세션이 junit을 다시 집계했다. 수집 ID 집합은 §5의 93 ID와 같다.
- **새 BASE(`sa2-base-1`):** 67 FAIL / 26 PASS다. §5 BASE 예상과 모두 일치하며, COND 2행(Q3)은 C-R1 단언으로 FAIL이다.
  - X1 때문에 Q2의 tick 관련 단언은 BASE에서도 통과한다. P-b와 C-R1 단언으로 여전히 FAIL이다.
  - L13은 새 정의로 BASE PASS(회귀 방지)다. L11은 BASE에서 0.03(busy 때 previous 0)이라 FAIL이다.
- **변이(`work/mutants_b2.py` `ae845553…`, `runs/mutation2-summary.json`):** 필수 **9/9 KILLED**, 선택 8 중 7 KILLED(M22 SURVIVED, §6). 수집 오류는 0이고, 복원 hash는 후보와 같다.
  - M6·M7·M6b는 X1 XT2·XT5·XT1로 대응한다(§3.1, X1 실측 KILLED).
- **정적:** ruff check·format PASS(main.py, 새 시험, GD-27 시험), mypy(`src/recoryn scripts packaging`) 100 files 오류 0.
- **관련 tests/ui·integration 모듈 LF·CRLF(`runs/reg2-*`, 하위 에이전트 실행):** 28 모듈 LF 3419/3419, CRLF 3419/3419.
- **HEAVY:** `test_basis_a11y_ui`(1254)는 작성자가 실행하지 않았다. root 큐에 들어갔다(decisions-r3). 결과는 이 문서 작성 시점에 받지 않았다.
