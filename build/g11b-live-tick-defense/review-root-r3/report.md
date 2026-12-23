ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 (G11B-R3-01: 새 RS-03 문장의 "X1 유무와 무관하게 판별"이 바로 아래 R2-02 문장과 어긋남, 막지 않음). R2 발견 G11B-R2-01·02는 모두 CLOSED다. 제품 `ai_bridge.py`는 `1327f9e2…`로 r2와 bytes가 같다. 시험은 docstring을 빼면 AST가 같다. 신규 25행은 main e76cf56에서 X1 없이 25/25, X1 r2 `main.py`와 함께 25/25다.

> **root 저장 메모.** 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거 hash는 다음과 같다.
> - `work/ast_cmp.json` 1647e66f…
> - `runs/r3-e76-nox1-lf/summary.json` e64dfbda…
> - `runs/r3-e76-x1-lf/summary.json` b4f25928…

# G11b-LIVE-TICK-DEFENSE r2b 비작성자 재확인 R3 (root 하위 에이전트)

## 0. 역할과 범위

| 항목 | 내용 |
| --- | --- |
| 검토자 | root rcy-claude04의 비작성자 재확인 하위 에이전트다. 작성자 rcy-claude-p9가 아니다. 실행기는 새로 썼다(`work/run.py`, `work/ast_cmp.py`, `probe/r3probe.py`) |
| 독립성 | D06 예외다. 이 재확인은 최종 승인이 아니다 |
| 대상 | 작성자 `r2b/report.md` `e68360e0…`, `r2b/candidate/` 3파일, 비교 기준 `r2/candidate/` 3파일 |
| 쓰기 범위 | `review-root-r3/`에만 썼다. 다음은 모두 0이다: 저장소 수정, git 쓰기, herdr, 네트워크, 자동 메모리, Workflow. `git status --short`는 시작과 끝이 같다 |

## 1. r2 → r2b diff 대조

| 파일 | r2 sha256 | r2b sha256 | 판정 |
| --- | --- | --- | --- |
| `src/recoryn/ui/ai_bridge.py` | `1327f9e2d96bfa3b…` | `1327f9e2d96bfa3b…` | `cmp`가 같다(72022 bytes, CR 0) |
| `tests/ui/test_g11b_live_tick_defense_ui.py` | `801729ebe2d62b6f…` | `9e8efd523ef2c7e8…` | docstring 1줄만 바뀌었다(278행) |
| `docs/testing/g11-resource-policy-cases.md` | `71dc63c27057aa5f…` | `7efea562b1ef2d59…` | G11b 절의 4줄만 바뀌었다 |

**시험 AST**
- docstring을 빼고 비교하면 AST가 같다. 두 dump의 sha256은 모두 `499cd282…`다.
- 바뀐 docstring은 `Rig.main_tick` 하나다.
- 주석은 46 / 46으로 같다.
- ruff check와 format이 PASS다.

**사례 문서**
- 앞 951줄은 e76cf56과 같다.
- G11b 절에서 바뀐 곳은 4곳이다: 955행(메타), 992행(R2-01), 1025행(R2-01), 1026행(R2-02, 추가).

## 2. R2 발견별 판정

| ID | 판정 | 행 근거 |
| --- | --- | --- |
| G11B-R2-01 (a) 표 | **CLOSED** | 992행이 `RS 재현 행(X1 유무와 무관한 불변식)`으로 바뀌었다 |
| G11B-R2-01 (b) 시험 docstring | **CLOSED** | 278행이 `"""One MainWindow._tick() (with or without X1); …"""`로 바뀌었다 |
| G11B-R2-01 (c) RS-03 "…만" | **CLOSED**(문구 잔여는 R3-01) | 1025행에서 "만"을 지웠고, 단언을 나열했다 |
| G11B-R2-02 판별력 기록 | **CLOSED** | 1026행에 R2가 제안한 문장이 그대로 들어갔다 |

## 3. 독립 실행(순차 1 프로세스씩)

**실행 조건**
- tree는 `git -c core.autocrlf=false archive e76cf56`이다. 482파일을 blob과 대조했다.
- r2b 후보 3파일을 LF로 덮었다. x1 실행에는 X1 r2 main.py `03105b52…`도 덮었다.
- probe로 실제 import된 파일이 tree의 것임을 확인했다.

| label | tree | ai_bridge | main.py | 결과 | 초 |
| --- | --- | --- | --- | --- | ---: |
| `r3-e76-nox1-lf` | e76cf56 LF, X1 없음 | `1327f9e2` | `91d9ee8f` | **25/25** | 38.9 |
| `r3-e76-x1-lf` | e76cf56 LF + X1 r2 main | `1327f9e2` | `03105b52` | **25/25** | 39.1 |

- stderr는 0 bytes다.
- 메모리 최저값은 RAM 8.19 GB, 커밋 여유 7.39 GB였다.

## 4. 새 발견

### G11B-R3-01 (S3, 문서 문구, 막지 않음)

**위치.** 1025행 "RS-03(live 끔)에서 X1 유무와 무관하게 판별하는 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다."

**어긋남.**
- 1026행은 "X1이 있으면 frame 단언은 판별하지 못한다"고 쓴다.
- 실제로 X1 tree에서 X1 유무와 무관하게 판별하는 것은 "안내 0"뿐이다.

**제안(택1).**
- 1025행의 "판별하는 단언"을 "무조건 성립을 요구하는 단언"으로 바꾼다.
- 또는 1025행 끝에 "(X1이 있으면 이 중 판별은 안내 0이 맡는다)"를 더한다.
- 1026행의 "tick 예외가 0이라"는 "안전 집합 예외를 X1이 삼키므로"로 바꾸는 것도 검토한다.

시험 동작, 제품, 25행 결과에는 영향이 없다.

**관찰(발견 아님).**
- 955행의 경로 표기가 R1과 r2b에서 서로 다르다.
- 절 제목은 "…, r2)" 그대로다.

## 5. 한계

다음은 다시 돌리지 않았다. 제품 bytes와 시험 AST가 r2와 같아 R2 실행과 작성자 HEAVY 기록이 유효하다고 본다.
- CRLF
- BASE 판별
- 변이
- a11y
- 관련 모듈
- 전체 suite
- coverage
- mypy

추가 한계는 다음과 같다.
- G11B-R3-01 분석은 코드만 읽고 했다.
- X1 후보는 아직 리뷰 중이다.
