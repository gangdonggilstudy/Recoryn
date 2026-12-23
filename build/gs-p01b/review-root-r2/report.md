ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 (GPB-R2-01: 사례 문서에 r3 이전 문장 2곳이 남았다. 문서만 고치면 되고 다시 실행할 필요는 없다)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 다음과 같다.
> - `evidence/measured-crosscheck.txt` 76d26d7f…
> - `evidence/r4-base-labels.txt` ac2cf2c5…
> - `evidence/mut.py` 10276b95…
> - `evidence/runs-table.md` 9ef2487c…

# GS-P01b 비작성자 재검토 r2(root 하위 에이전트)

- **대상:** GS-P01b r3(r3b 포함). 작성자 보고 `build/gs-p01b/r3/report.md` `63653b76…`(REVIEW_READY), 응답 `r3/response.md` `37ebabbf…`.
- **작성자:** rcy-claude-p8. 검토자는 rcy-claude04(root)의 하위 에이전트이고, 이 단위의 코드·시험·문서를 쓰지 않았다.
- **D06 예외:** 같은 모델(Claude) 사이의 비작성자 검토다. 인간 전문가 검토나 Windows 실장비 검증을 대체하지 않는다. 최종 판정은 root가 한다.
- **쓰기 범위:**
  - `build/gs-p01b/review-root-r2/`(evidence, runs)에만 썼다.
  - 저장소 편집, Git 쓰기, herdr, 네트워크, 자동 메모리, Workflow 도구는 쓰지 않았다.
  - `git status --short`는 검토 전후 같다(미추적 문서 4개).

## 0. 입력 확인(sha256 직접 계산)

| 입력 | sha256(앞 16) | 확인 |
|---|---|---|
| r3 `src/recoryn/ui/main.py` | `89feac975da6085f` | r2 후보·R1 검토본과 같은 bytes |
| r3 `tests/ui/test_gsp01b_safe_reads_ui.py` | `cc50dae26de73435` | r2 `69782410…`에서 변경(diff `evidence/diff-r2-r3-gsp01b.patch`) |
| r3 `tests/ui/test_track_health_ui.py` | `7517453b11610244` | r2 `9c09cf42…`에서 1줄 추가 |
| r3 사례 문서 = `r3/case-space.md` | `07117f9cbeec60b9` | r2 `4f8d47dd…`에서 변경 |
| r3 후보 파일 목록 | 위 4개뿐 | 제품 파일 변경 0 |
| decisions-r4 | `174d14fa1629cd11` | 문서 머리말 hash와 같다 |
| decisions-r3(`build/gs-p01-contract/`) | `13c77de61553f96b` | 문서 머리말 hash와 같다 |
| g-p12c decisions-r2 | `cf3113abf7d2aafa` | P8·P9 읽음 |
| R1 검토 report | `470eaa78a6c3bd6a` | 문서·응답의 인용 hash와 같다 |
| X1 후보 3파일 | main.py `03105b52…`, 시험 `1fe436cd…`, 사례 `a033e791…` | 일치 |
| G-P12c 후보 content.py | `c57183bb0aa30d87` | 독립성 확인용 |

- 사본 tree는 모두 `core.autocrlf=false`로 받은 `git archive 2b8275a…`(LF)에서 만들었다.
- tree 구성
  - `t/base`: 2b8275a + X1 3파일 + r3 시험 모듈
  - `t/cand`: 2b8275a + X1 3파일 + r3 후보 4파일
  - `t/gp12c`: `t/cand` + G-P12c content.py
  - `t/mut`: 변이를 하나씩 적용하고 매번 RESTORE했다.
  - `t/crlf`: CRLF로 변환했다(.py 242/242).

## 1. R1 발견별 판정

| ID | 판정 | 근거 |
|---|---|---|
| GPB-R1-01 (S2) M22 | **CLOSED** | `GSP01B-Q10-superseded-same-selection-failure`가 정규 행으로 들어왔다. 후보 LF 94/94, CRLF 94/94, 반복 10/10 PASS다. RM22에서는 94행 중 **Q10 1행만 FAIL**이다. 실패 단언은 `AI panel enabled`와 `superseded failure never shown`이다. R1 probe의 손상 형태(정상 상세 + 비활성 패널)와 같다. §6·§8의 "동치" 문구도 고쳤다 |
| GPB-R1-02 판정 반영 | **CLOSED** | 머리말에 decisions-r3·r4 hash가 있다. §2에 GD-24·25·27 채택이 있고, GD-15a → `DEF-GS01-15a`, GD-22a 결론도 적었다 |
| GPB-R1-03 변이 열 | **CLOSED** | §5 열을 "계약 표기 / 실측"으로 나눴다. 필수 9와 M22의 실측 열이 `r3/work/measured-r3.json`과 10/10 행 집합까지 같다 |
| GPB-R1-04 Q1S | **시험은 CLOSED, 문서는 GPB-R2-01로 이월** | Q1S는 실제 정지로 FINALIZED가 된 세션의 `chunks.descriptor`를 `{`로 손상시킨다. 후보 PASS(LF·CRLF·반복 10/10), RM10에서 FAIL이다. §7 268행 문장은 §2와 모순된다 |
| GPB-R1-05 R9 조용한 return | **CLOSED(판정대로 기록)** | §7에 `DEF-GS01-R9S`(S3)가 있다 |
| GPB-R1-06 C-R1d 부작용 | **CLOSED(판정대로 기록)** | §7에 적혀 있다 |
| GPB-R1-07 GD-27 성공 단언 | **CLOSED** | `test_track_health_ui.py:299`에 성공 단언이 추가됐다. RX-NOSTART에서 이 줄이 FAIL한다(R1에서는 PASS). 후보는 LF·CRLF 43/43이다 |
| GPB-R1-08 `_recording_live` tuple | **CLOSED(판정대로 기록)** | §1 C-R6 행에 OBS1 소유 예외로 적었다 |

## 2. 새 발견

| ID | 심각도 | 요지 | 요구 |
|---|---|---|---|
| GPB-R2-01 | S3 | 사례 문서에 r3 이전 문장 2곳이 남았다. 아래 참조 | (a) 문장을 지우거나 "r3에서 실제 손상 형으로 바꿨다(§2)"로 고친다. (b) 정의를 "R4 호출 지점(`ai_bridge.selection` wrapper)에서"로 고친다. 문서만 바뀌므로 문서 hash만 다시 고정한다 |

- **(a)** §7 268행 "Q1S는 주입으로 바꿨다. 실제 세션 데이터 손상 형은 확인하지 않았다"가 §2와 모순된다.
- **(b)** §3 X5 정의가 "R4·R6 주입 지점의 `ContentStore` 읽기"로 남았다. 실제로는 r3b 뒤 R4-X5가 `ai_bridge.selection` wrapper에서 난다.

참고(발견 아님): §5 R4 행의 "details 기대 미정" 문구는 r2부터 남아 있다. 공개 전에 함께 정리해도 된다.

## 3. 독립 실행 결과

| 확인 | 결과 |
|---|---|
| 후보 LF: 새 모듈 + track_health | **137/137**. 수집 ID 94 = 문서 ID 94 |
| 후보 CRLF: 같은 2모듈 | **137/137** |
| BASE: 새 모듈 | **68 FAIL / 26 PASS**. 문서 §5와 94행 모두 일치 |
| M22 행(Q10) | 후보 PASS. RM22에서 **Q10 1행만 FAIL** |
| Q1S 실제 손상 대 RM10 | 후보 PASS. RM10에서 **28 FAIL**(문서 M10 실측 28행과 같음) |
| GD-27 대 RX-NOSTART | 새 성공 단언에서 **FAIL** |
| R4 4행(호출 지점 이동 뒤) | 후보 PASS, BASE FAIL. 실패 단언 집합이 R1과 같다 |
| R4 독립성: G-P12c content.py tree | r3 모듈 **94/94 PASS** |
| 대조: 옛(r2) R4 주입을 G-P12c tree에서 실행 | **3 FAIL / 1 PASS**. 주입 위치를 옮길 필요가 있었고, 옮긴 효과가 있다 |
| 반복: Q10·Q1S·R4 4행 × 10 | **60/60** |
| 정적: 두 시험 ruff check·format | PASS |

변이는 3개(RM22, RM10, RX-NOSTART)만 돌렸다. 치환이 정확히 1회임을 확인했다.

## 4. 사례 문서

- **분모: 94**
  - T1 48
  - T2 22
  - L 13
  - C16P 8
  - C16W 3
- **ID:** 94/94 유일하고, 수집 ID 집합과 같다.
- **BASE 열:** 68 FAIL / 26 PASS로 실행과 일치한다.
- **제품 불변:** main.py가 r2와 bytes가 같다. 그래서 R1의 main.py 검토가 그대로 유효하고, GS-P01c BASE도 유효하다.

## 5. 실행 표

- 시험 프로세스는 한 번에 1개만 돌렸다. HEAVY는 0이다.
- 최저 측정값은 RAM 12.57, 커밋 여유 8.51이고, RESOURCE 거부는 0건이다.

| label | 결과 |
|---|---|
| cand-lf-1 | 137 passed |
| base-1 | 68 failed, 26 passed |
| gp12c-1 | 94 passed |
| gp12c-r2inj | 3 failed, 1 passed |
| mut-RM22 | 1 failed(Q10), 93 passed |
| mut-RM10 | 28 failed, 66 passed |
| mut-RX-NOSTART-gd27 | 1 failed |
| det-01~10 | 60/60 |
| cand-crlf-1 | 137 passed |

## 6. 한계

- **실행하지 않은 것**
  - HEAVY a11y 1254와 관련 28모듈 회귀
  - 필수 변이 대부분: 작성자 실측과 R1 실행에 기댄다.
- **G-P12c tree:** content.py만 얹었다. P9 결합 행은 G-P12c 단위에서 추가된다.
- **실행 환경:** 반복 10회는 한 기계에서 얻은 근거다. 실제 GUI, 실장비, 실음성, 모델, 네트워크는 실행하지 않았다.
