ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2 (G11B-R2-01 문서·주석에 "X1 없음" 문구가 남음, G11B-R2-02 X1 tree에서 RS의 frame 단언은 판별력이 없음을 기록해야 함). R1 발견 6건은 모두 CLOSED다(R1-04·R1-05는 root가 수용한 잔여로 기록됨). 제품 `ai_bridge.py`는 `1327f9e2…`이고 r1과 bytes가 같다.

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 `runs/index.json` 7def0e5a…, `work/run.py` 8f383b22…, 작성자 `r2/runs/heavy-summary.json` 9d4c8fb3…다.

# G11b-LIVE-TICK-DEFENSE 비작성자 재확인 r2 (root 하위 에이전트)

## 0. 역할과 범위

| 항목 | 내용 |
| --- | --- |
| 검토자 | root rcy-claude04의 비작성자 재확인 하위 에이전트다. 작성자 rcy-claude-p9가 아니다. R1 검토 실행기도 쓰지 않고 새로 썼다 |
| 독립성 | 작성자와 검토자가 모두 Claude다(D06 예외). 이 재확인은 최종 승인이 아니다. 판정과 수용은 root가 한다 |
| 대상 | `r2/report.md` `86292166…`(REVIEW_READY), `r2/response.md` `a8a9b0e5…`, 후보 3파일, `decisions-r1.json` `6500da82…`, R1 검토 `review-root-r1/report.md` `2063e3a0…` |
| 쓰기 범위 | `review-root-r2/`만 썼다. 저장소 src·tests·docs 수정, git 쓰기, herdr, 네트워크, 자동 메모리, Workflow 도구는 0이다. 시작과 끝의 `git status --short`가 같다 |
| 실행 방식 | 실행기 `work/run.py`를 직접 썼다. `git archive` tree의 각 파일을 blob id와 대조했다. CRLF tree는 `core.autocrlf=true` archive로 만들고 LF로 되돌린 값을 blob과 대조했다. pytest plugin `probe/r2probe.py`가 실제 import된 `ai_bridge.py`·`main.py`의 경로와 LF sha를 기록한다. 8회 실행 모두 tree의 파일이 import되었다 |

## 1. 입력 대조

- **제품 bytes.** `r2/candidate/src/recoryn/ui/ai_bridge.py`는 `1327f9e2d96b…`(LF)이고, r1 후보와 `cmp` 결과가 같다.
- **BASE.** `ddbb909`와 `9b7ad0a`의 `ai_bridge.py` blob은 같은 `10064e5c…`다(LF `23fc136f…`).
- **X1 후보.**
  - `main.py`는 `03105b52…`다.
  - 핵심 변경 1: `self.ai_bridge.tick()`을 기록 구간 뒤로 옮기고 `except _SAFE_READ_ERRORS: pass`로 감쌌다.
  - 핵심 변경 2: `library.chunks` 읽기도 같은 집합으로 감쌌다.
- **시험 diff**(r1 `c020b4de…` → r2 `801729eb…`).
  - LN-05를 더했다.
  - LI에 `order` spy와 LI-04를 더했다.
  - RS는 조건부 불변식으로 바꿨다.
  - docstring 2곳을 고쳤다.
- **정적 검사.** ruff check와 format이 PASS다.
- **문서.** 앞 951줄은 BASE와 같다. G11b 절만 바뀌었다.

## 2. R1 발견별 판정

| ID | 판정 | 근거 |
| --- | --- | --- |
| G11B-R1-01(S2) | **CLOSED** | 같은 시험 bytes가 X1 없는 9b7ad0a(v2)와 X1 결합 tree(v3 LF, v4 CRLF)에서 모두 25/25다. RS의 조건부 분기는 tree마다 다른 쪽이 실제로 실행된다. 사례 문서와 report §2도 고쳤다. 남은 문구는 R2-01에 적었다 |
| G11B-R1-02(S3) | **CLOSED** | LI-04가 정상 경로에서 호출 순서 `["selected","live"]`를 단언한다. R1-M1은 v6에서 KILLED다(LI-04). BASE에서는 PASS다(회귀 방지 행) |
| G11B-R1-03(S3) | **CLOSED** | LN-05: 세션 A에서 H → 정지 → 새 녹음 B에서 H이면 안내는 2회다. R1-M2는 v7에서 KILLED다(LN-05) |
| G11B-R1-04(S3) | **CLOSED**(수용 잔여 기록) | 사례 문서 "남은 위험"에 사건열을 적었고, 행 번호 정정도 맞다 |
| G11B-R1-05(S3) | **CLOSED**(수용 잔여 기록) | 문서에 범위, `INVALID_RESOURCE_REQUEST`, traceback이 남지 않는다는 점, P10 재검토를 적었다. R1-M3로 경계를 다시 확인했다(v8, LA-10 KILLED) |
| G11B-R1-06(S3) | **CLOSED** | 파일 수는 ddbb909 473, 9b7ad0a 477이다. m9 실행도 반영됐다 |

## 3. 독립 실행(신규 25행, 순차 1 프로세스)

| label | tree | ai_bridge(LF) | main.py(LF) | 결과 | 초 | RAM / 커밋 여유 GB |
| --- | --- | --- | --- | --- | ---: | --- |
| v1-base-ddbb-lf | ddbb909 LF(473) | BASE `23fc136f` | `47dc60f4` | **20 FAIL / 5 PASS** | 38.4 | 13.44 / 9.72 |
| v2-cand-9b-lf | 9b7ad0a LF(477), X1 없음 | `1327f9e2` | `91d9ee8f` | **25/25** | 38.0 | 13.54 / 10.02 |
| v3-cand-9b-x1-lf | 9b7ad0a + X1 main | `1327f9e2` | `03105b52` | **25/25** | 38.4 | 13.45 / 9.40 |
| v4-cand-9b-x1-crlf | 9b7ad0a + X1 main, CRLF | `1327f9e2` | `03105b52` | **25/25** | 38.6 | 12.98 / 8.62 |
| v5-base-9b-x1-lf | 9b7ad0a + X1 main | BASE `23fc136f` | `03105b52` | **20 FAIL / 5 PASS** | 37.9 | 13.28 / 8.79 |
| v6-m1-order-9b-x1-lf | 9b7ad0a + X1 main | R1-M1 `9b25c8b8` | `03105b52` | KILLED(LI-04) | 38.1 | 13.04 / 8.87 |
| v7-m2-codekey-9b-x1-lf | 9b7ad0a + X1 main | R1-M2 `90d75918` | `03105b52` | KILLED(LN-05) | 38.9 | 12.97 / 8.83 |
| v8-m3-typeerror-9b-lf | 9b7ad0a LF, X1 없음 | R1-M3 `995e8952` | `91d9ee8f` | KILLED(LA-10) | 39.0 | 12.57 / 8.69 |

- **BASE FAIL 20(v1, v5).** 작성자 목록과 같다: LA-01~09, LN-01~05, LI-01~03, RS-01·02·06.
- **BASE PASS 5.** LA-10, LI-04, RS-03·04·05다.
- **변이.** R1 edit을 r2 후보에 다시 적용했고, R1 변이 파일과 bytes가 같다.
- **메모리.** 최저값은 RAM 12.57 GB, 커밋 여유 8.62 GB였다. 내 실행은 작성자 HEAVY와 시간이 겹쳤다. 내 쪽은 항상 1 프로세스였고, 결과는 결정적으로 재현되었다.

## 4. RS 불변식: X1 무관성과 판별력

- **X1 무관성: 맞다.** 같은 bytes가 두 tree에서 PASS한다.
- **X1 없는 tree의 판별력: 있다.** BASE의 RS-01·02·06은 의도한 frame 단언에서 FAIL한다(v1). 예외가 있으면 `frames[1] == ('library.py','chunks')`를 요구하므로, 다른 경로에서 나간 예외는 모두 FAIL한다.
- **X1 tree의 판별력: 다른 단언이 맡는다(R2-02).**
  - X1이 `ai_bridge.tick()`의 안전 집합 예외를 `pass`로 삼킨다. 그래서 "ai_bridge frame 0" 단언은 FAIL할 수 없다.
  - v5에서 RS-01·02·06은 안내 단언 `assert [] == ['삭제 이력 확인 불가 · 임시 전사 보류']`에서 FAIL했다.
  - 안전 집합 밖 예외는 frame 단언이 FAIL한다(코드만 읽음).
- **모듈 전체의 판별력은 X1과 무관하다.** "`_live_tick` 밖 예외 0"은 LA·LN·LI 17행이 직접 호출로 단언한다. X1 tree에서도 BASE에서 같은 17 FAIL이 난다(v5).
- **보조 관찰.**
  - `len(reports) <= 1`은 구조상 항상 참이다. 해는 없다.
  - RS-03은 대조·회귀 행이다.

## 5. 새 발견(S3, 막지 않음)

### G11B-R2-01 (S3, 문서·주석) — "X1 없음" 문구가 남음

- **사례 문서 992행.** 경우의 수 표에 `RS 재현 행(X1 없음, BASE \`main.py\`)`이 남아 있다.
- **시험 278행.** `Rig.main_tick` docstring이 `"One MainWindow._tick() on BASE main.py; …"`다.
- **RS-03 설명.** 문서에 "…만 단언한다"고 되어 있어 실제보다 좁다.
- **제안.** 고칠 시점을 root가 정한다. 시험 동작은 바뀌지 않는다.

### G11B-R2-02 (S3, 판별력 기록) — X1 tree에서는 RS의 frame 단언이 판별하지 못함

- **제안.** 사례 문서 RS 설명에 다음 한 문장을 더한다. "X1이 있으면 RS-01·02·06은 안내·provider 단언이 판별하고, '`_live_tick` 밖 예외 0'은 LA·LN·LI가 맡는다."

## 6. 작성자 HEAVY(읽기만 함)

- **기록.** `r2/runs/heavy-summary.json`(`9d4c8fb3…`, 04:36:20Z~04:47:09Z)
- **대조.** h-control은 25/25다.
- **변이.** ML-01~12가 모두 KILLED다. FAIL 수는 18 / 13 / 1 / 6 / 1 / 11 / 2 / 2 / 7 / 18 / 1 / 1이다. ML-11·12의 sha는 R1-M1·M2와 같다.
- **a11y.** LF·CRLF 모두 1254/1254 PASS이고, `Internal C++ object`는 0이다.
- **한계.** ML-01~10의 변이 내용과 각 FAIL의 정당성은 검토하지 않았다.

## 7. 한계와 미검증

- 관련 22·23모듈, 전체 suite, coverage, mypy는 다시 돌리지 않았다. 제품 bytes가 r1과 같아 R1과 작성자 기록을 쓴다.
- §4의 일부는 코드만 읽었다.
- X1 후보는 아직 리뷰 중이다. 바뀌면 결합 tree를 다시 확인해야 한다.
- 실제 WASAPI, 창 모드·frozen, Python 3.11, 원격 CI는 돌리지 않았다.

## 8. 산출물(`build/g11b-live-tick-defense/review-root-r2/`)

| 파일 | sha256 앞 16자 |
| --- | --- |
| `work/run.py` | `8f383b224f67e97d` |
| `work/make_mutants.py` | `c6af7231a37b01da` |
| `probe/r2probe.py` | `37a30e46ed54f63e` |
| `mutants/mutants.json` | `ca51fadc369ff036` |
| `mutants/R1-M1·M2·M3` | `9b25c8b81a9af862` · `90d75918b7dfe3dc` · `995e8952d72be23a` |
| `runs/index.json` | `7def0e5a2c2f12d0` |
