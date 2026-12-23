# UI-S3-AB 사례 — 무세션 화면, content slot의 저장 실패, 녹음 조작 표시와 기본 위치

- **단위:** UI-S3-AB. `build/main-py-s3-memo/decisions-r2.json`이 묶음 A(UI-S3-A)와 B(UI-S3-B)를 합쳤다. 작성 rcy-claude-p8(root 배정 r124).
- **경우의 수(코드보다 먼저 봉인):**
  - A `build/ui-s3-a/case-space.md`(`0142ca04…`)
  - B `build/ui-s3-b/case-space.md`(`8bab4d53…`)
  - 추록 `build/ui-s3-ab/seal-addenda.md`
- **기준(r3):** main `44fa342`(OBS-AIB-01 공개). G-P16b-2와 떼었다(판정 `build/main-py-s3-memo/decisions-r4.json`). `main.py`는 정책 블록이 없는 main bytes(`d6e301c6…`) 위에 이 단위의 13곳만 얹었다. r1·r2는 G-P16b-2 r1 `main.py` 위였다
- **결정:** 봉인의 제안안을 따랐다(추록 AB-2).
  - D-S3A-1 요약 중립 문구 = 전사와 같은 문구
  - D-S3A-2 무선택 details = 빈 글
  - D-S3A-3 G-P12c N-GUARD를 `ValueError`로
  - D-S3A-4 (a) 후보 상태 잔류 정리 / (b) 거부된 새 세션의 요약 권유는 기록만
  - D-S3B-1 R9S 문구, D-S3B-2 하한 이어받기, D-S3B-3 GPB-R1-08 포함

## 바뀐 동작

### UI-S3-A

- **OBS-G12C-R2-3:** 선택이 어떤 세션에서 None이 되면(삭제 완료, 삭제 의도로 목록에서 숨김, 목록 읽기 실패) 다음을 한다.
  - 패널을 끄고 내용을 비운다(전사·요약·판·후보, 후보 상태 문장).
  - details를 비운다. 사라진 세션의 명시 detail(건강 세부 등)도 남기지 않는다.
  - 처음부터 선택이 없는 경우(None → None)는 그대로다.
- **OBS-G12C-R2-1:** 세션이 없으면 요약 영역도 전사와 같은 중립 문구 "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."를 쓴다. 제공업체 설정 권유는 살아 있는 세션에만 남는다. 다시 그리기 key에 세션 유무를 넣어, 같은 화면 세대 안의 전환도 다시 그린다.
- **OBS-G12C-1:** ContentPanel이 store를 읽는 11자리가 `OSError`·`sqlite3.Error`도 다른 거부와 같이 받는다.
  - 문구는 늘 일반 문구 "지금 이 내용을 읽을 수 없어 다시 표시하지 못했습니다."다. 그 오류의 args가 이력 code와 같아도 이력 문구로 바꾸지 않는다.
  - 다섯 자리는 원래 자기 동작을 그대로 한다: 조용히 return, 후보 불가 안내, 근거 확인 불가.
  - 그 밖의 형(`RuntimeError` 등)은 지금처럼 slot 밖으로 나간다.
  - 그래서 선택 경로에서 새 세션의 `sqlite3`·`OSError`는 main.py guard가 아니라 패널이 처리한다(G-P12c C2와 같은 상태).

### UI-S3-B

- **DEF-GS01-15a:** busy 중 재개로 epoch만 바뀌면, 같은 세션의 직전 숫자 표시값을 하한으로 이어받는다. busy가 끝난 첫 tick은 정확값을 다시 계산한다.
- **DEF-GS01-R9S:** 저장 읽기도 메모리 모드도 일시정지·재개를 정하지 못하면, 결과 영역에 "녹음 상태를 확인하지 못해 일시정지·재개를 하지 않았습니다 · 새로고침한 뒤 다시 시도하세요."를 쓴다. 작업은 시작하지 않는다. warning은 장치 알림이 떠 있으면 그 알림을 지킨다.
- **DEF-P03-1:** GUI 기본 위치에서 빈 `LOCALAPPDATA`는 "없음"과 같다(home 아래 `Recoryn`). 현재 폴더 아래에 라이브러리를 만들지 않는다.
- **GPB-R1-08:** `_recording_live`의 except가 `_SAFE_READ_ERRORS` 상수를 쓴다(동작 같음).

## 행

### UI-S3-A(`tests/ui/test_ui_s3a_ui.py`, 36행)

| ID | 내용 | BASE |
|---|---|---|
| S3A-R23-01 | 선택한 s를 삭제 → 무선택 상태(패널 꺼짐, 내용·판·후보 0, 전사·요약 중립, details 빈 글, 후보 상태 빈 글), 목록 [o] | FAIL |
| S3A-R23-02 | s에 삭제 의도(다른 경로) → 새로고침으로 숨김 → 무선택 상태 | FAIL |
| S3A-R23-03 | 목록 읽기 1회 실패 → 목록 실패 문구, 무선택 상태(즉시와 inventory 뒤) | FAIL |
| S3A-R23-04 | 선택 없는 시작: 패널이 켜진 채 열림 → 새로고침 → 패널·details·문구가 그대로 | PASS(회귀) |
| S3A-R23-05 | R23-01 뒤 o 선택 → 패널이 다시 켜지고 o를 보임 | PASS(회귀) |
| S3A-R23-06 | 건강 세부(명시 detail)를 본 뒤 삭제 → details 빈 글 | FAIL |
| S3A-R21-01 | 새 선택의 읽기 실패 reset(요약 있던 화면) → 요약 중립 | FAIL |
| S3A-R21-02 | 같은 reset, 요약 없는 세션(권유가 그려진 뒤) → 요약 중립 | FAIL |
| S3A-R21-03 | 선택 guard reset(`ValueError`) → 요약 중립 | FAIL |
| S3A-R21-04 | 요약 없는 세션 삭제 → 요약 중립 | FAIL |
| S3A-R21-05 | 요약 없는 살아 있는 세션 → 권유 그대로 | PASS(회귀) |
| S3A-R21-06 | 패널 규칙: 세션 None → 중립, 같은 세대에서 세션 있음 → 권유 | FAIL |
| S3A-G1-<자리>-<OS/SQL> 22 | 11자리(LS 선택 경로 load, LC 완료 콜백 load, V 판 전환, SV 판 선택, E 편집 완료, SC2 요약 선택 완료, N 활성 요약 안내, CC 후보 열람, SC1 요약 선택 확인 전, SS 근거 읽기, CL 근거 링크) × 두 형. 실제 신호·클릭·완료 콜백으로 구동. excepthook 0, 각 갈래의 원래 동작, 쓰기 0. LC는 같은 세션의 판·표 행·판 목록·index가 그대로다 | FAIL |
| S3A-G1-V-REAL | V를 저장소 연결을 밑에서 닫아 실제 `sqlite3.ProgrammingError`로 | FAIL |
| S3A-G1-V-CLS | V를 args가 이력 code인 `sqlite3.OperationalError`로 → 일반 문구 | FAIL |

### UI-S3-B(`tests/ui/test_ui_s3b_ui.py`, 21행)

| ID | 내용 | BASE |
|---|---|---|
| S3B-15A-01 | 0.03 표시 → 일시정지 → busy 재개 → 480×2 → busy tick `mic 0.05초` | FAIL(0.02) |
| S3B-15A-02 | 01 뒤 480 → 같은 busy의 둘째 tick `mic 0.06초` | FAIL(0.03) |
| S3B-15A-03 | 표시 안 된 480이 있음 → busy tick 하한 `mic 0.05초`, busy 뒤 정확값 `mic 0.06초` | FAIL |
| S3B-15A-04 | 이어받을 표시값 없음 → `mic 0.02초` | PASS(회귀) |
| S3B-15A-05 | "확인 불가" tick 뒤에도 하한 유지 → `mic 0.05초` | FAIL |
| S3B-15A-06 | 두 트랙 → `mic 0.04초 · system 0.03초` | FAIL |
| S3B-R9S-01~04 | `OSError` × ENDED(실제)·STOPPING·START_FAILED·IDLE(세션 남음) → 결과 영역·warning == R9S 문구, 작업 0 | FAIL |
| S3B-R9S-05~07 | ENDED × KeyError·ValueError·sqlite3 | FAIL |
| S3B-R9S-08 | 장치 알림이 떠 있음 → 결과 영역 == R9S 문구, warning == 알림 | FAIL |
| S3B-P03-01~03 | `_default_root`: 값 / 없음 / 빈 값 | FAIL(helper 없음) |
| S3B-P03-04 | 실제 `run()`, 빈 값 → home 아래, cwd 아래 없음 | FAIL(cwd 아래) |
| S3B-P03-05·06 | 실제 `run()`, 없음 / 값 | PASS(회귀) |
| S3B-R108-01 | AST: `_recording_live`의 except가 `_SAFE_READ_ERRORS` | FAIL |

### 바꾼 기존 행

- **G12C-N-GUARD-T**(`tests/ui/test_content_deletion_slots_ui.py`): 주입 형을 `sqlite3.OperationalError`에서 `ValueError`로 바꿨다. 패널 집합 밖이고 main.py guard 안이라 guard 경로를 계속 고정한다. 단언은 그대로다.
- `sqlite3`의 선택 경로는 S3A-G1-LS-SQL이 새 기대로 고정한다.

### 행이 고정하지 않는 줄과 행의 전제

- **reset의 `select_summary_button` 비활성(D-S3A-4 (a)):** 방어 줄이다. 관찰 가능한 차이가 없다.
  - reset 전에 버튼이 켜진 행이 없어, 이 줄을 지워도 잡는 행이 없다(pB R1 PB-BTN 생존).
  - 패널이 꺼진 동안 버튼은 쓸 수 없다. 패널을 다시 켜는 길(`selection` → `load` → `_show_candidate`)이 버튼 값을 다시 정한다.
- **S3A-R23-04의 시작 상태:** "선택 없는 시작에서 패널이 켜진 채 열림"을 손 literal로 단언한다(MA-4를 잡기 위해, 봉인 추록 A-11). 시작 상태를 바꾸는 뒤 단위는 이 행을 함께 고쳐야 한다.

## 결과(작성자, 이 PC)

| 실행 | 결과 |
|---|---|
| 새 57행 BASE / 후보 | FAIL 51 / PASS 6(R23-04·R23-05·R21-05·15A-04·P03-05·P03-06, 봉인의 PASS 행과 같음) / 후보 57 passed(census 2 포함 59, 3회). r3(main `44fa342` 위)에서 다시 돌려 같다 |
| G-P12c 모듈(N-GUARD 변경) BASE / 후보 | 47 / 47(r3에서도 같다) |
| 관련 UI 15모듈 LF / CRLF | r3: 714 / 714(실패·오류·건너뜀 0). r1의 779와 다른 것은 `test_device_policy_ui.py`가 main 판(263행)이기 때문이다(r1은 G-P16b-2 r1 판 328행) |
| 정적 | ruff check·format PASS. `mypy src/recoryn scripts packaging` 101파일 0 issue |

**변이(작성자 38 + 검토 pB 1, 모두 KILLED)**

| 변이 | 잡은 행 |
|---|---|
| 15a 하한 없음 / 매 tick 다시 잡음 / 봉인 합을 하한으로 / 세션 확인 없음 / 확인 불가가 지움 / 정확값 재계산 생략 | 15A-01·02·03·05·06 / 15A-02와 GS-P01b L06·L11 / 15A 5행과 L13 / L13(`mic 0.06초`) / 15A-05 / 15A-03·05 |
| R9S 조용한 return / 작업 시작 / warning에만 / 알림 덮음 / ENDED를 넓힘 | R9S 8행 / 8행 / 8행 / R9S-08 / R9S-01·05~08 |
| 빈 값을 값으로 / 없음만 cwd / 값 무시 / CLI 대체값 | P03-03·04 / P03-02·05 / P03-01·06 / P03-02~05 |
| literal tuple 복원 | R108-01 |
| 무선택 갈래 없음 / details 그대로 / 패널 켜 둠 / None→None에도 적용 / reset 없음 / 명시 detail 남김 | R23-01·02·03·06, R21-04 / R23-01·02·03·06 / 같음 / R23-04 / R23-01·02·03·06, R21-04 / R23-06 |
| 요약 None 늘 권유 / key 그대로 / 세션 있어도 중립 | R23 4행·R21-01~04·06 / R21-02·04·06 / R21-02·04·05·06 |
| 집합을 넓히지 않음 / `OSError`만 / `sqlite3.Error`만 | G1 24행 / `*-SQL` 11행·REAL·CLS / `*-OS` 11행 |
| N·CC·SC1·SS·CL 자리만 되돌림 | 각 자리 2행 |
| 형 규칙 없음 / 집합을 `Exception`으로 / load가 새 형에서 표지를 세우지 않음 | V-CLS / G12C-A-OUTSIDE·C2-OUTSIDE·N-GUARD-T, R21-03 / LC 2행 |
| 후보 상태 문장 그대로 | R23 4행·R21-01~04 |
| (G-P12c MQ-2 재확인) 무세션 문구를 패널 비활성일 때만 | G12C-N-PANEL(삭제 완료 패널이 꺼지므로 N-DELETE-T는 더 잡지 않음) |
| (r2, 검토 pB R1) 같은 세션에서 새 두 형일 때만 표를 비움(PB-LCCLEAR2) | LC-OS·LC-SQL(`rows` 0 ≠ 1). r1 시험과 G-P12c·OBS-AIB-01은 잡지 못했다 |

**r2(검토 pB R1 PB-01)에서 다시 돌린 것:** 바뀐 시험 파일 `test_ui_s3a_ui.py`만이다. 후보 LF 37 passed 3회, CRLF 37 passed, BASE 33 failed / 4 passed(r1과 같음).

**r3(main `44fa342` 위로 다시 맞춤):** 새 행 BASE·후보 3회, G-P12c 모듈, 관련 UI 15모듈 LF·CRLF와 정적 검사를 다시 돌렸다(위 표). 변이 표는 r1(G-P16b-2 r1 위)의 실행 결과이고 r3에서는 다시 돌리지 않았다. 변이 치환 원문은 모두 이 단위의 hunk 안에 있어 r3 bytes에서도 그대로다.

- **미검증:** `tests/ui` 전체·a11y 전체 LF·CRLF(HEAVY 요청), 원격 CI, 실제 GUI·화면 낭독기, Windows 실장비
