CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 0 / S3 11. 수치·ID·hash는 증거와 대부분 일치한다(MISMATCH 수치 0). 발견은 다음 셋이다. ① oracle 범위 과장(R4 "창 닫힘"). ② case-space 필수 항목 일부 누락(경쟁 순서 근거, mutation 실행 명령·조건, 최소 재현 전제). ③ 제외·동치류 근거의 과장.

# PRIV-QTIMER-S3-CASES-DOCS-R1 문서 검토(p8)

## 0. 대상·독립성·방법

- **대상:** `build/priv-qtimer-s3/candidate/docs/testing/priv-qtimer-s3-cases.md`(11191 B, raw `31e7e60dead1f506…`, LF, CR 0). 증거는 `build/priv-qtimer-s3/`의 `report.md`(`5d4050f6…`), `mutants.json`, `verify/`, junit xml·log, `diagnosis.md`, `probe/`, `candidate/`이다.
- **세션:**
  - 문서 작성자는 root rcy-claude04다(문서 3행). 진단과 후보는 root 하위 에이전트가 만들었다.
  - 검토자는 rcy-claude-p8(w5:p8, Claude)이고 이 단위의 어느 산출물도 쓰지 않았다.
  - 같은 모델 사이의 검토이므로 D06 예외이고, 인간 전문가나 실장비 검증을 대체하지 않는다.
  - 제품·시험 code의 정확성은 pB가 따로 검토하므로 이 검토는 문서 정확성만 본다. 독립성을 위해 `review-pb-r1/`은 읽지 않았다.
- **하위 에이전트 1개(D07, 이 세션의 일부):** 정적 대조 초안 `build/priv-qtimer-s3/p8-review-work/sa-findings.md`. 아래 발견의 근거는 이 세션이 직접 다시 확인했다(§4).
- **실행:** 시험 실행 0, git 읽기만. 메모리 공지를 지켰다(하위 에이전트 1개, 시험 프로세스 0).

## 1. case-space 필수 항목 점검

| 항목(case-space §제출과 수락) | 문서 위치 | 판정 |
|---|---|---|
| 요구사항/위험 | §1 R1~R4, S3 | 있음. 단 R4의 oracle 범위는 PQ-01 |
| 인자·동치류·경계 | §2 D1~D3 | 있음. D1 실패 대표와 D2 동치류 근거는 PQ-10·PQ-08 |
| 제약·제외 사유 | §3 X1~X4 | 있음. 사유 일부가 과장이거나 근거가 없다(PQ-07·08·09) |
| 분모 산식·유일 ID | §3 2·2·2=8, §4 QT-S3-01~08 | 있음. 시험 `QT_S3_CASES` 8 key와 맞다(하위 에이전트 대조) |
| 기존 시험 대응 | §5 | 부분. 기존 node ID 대신 helper 이름을 든 곳이 있다(PQ-12) |
| 추가 시험 node와 계층 | §5 | 부분. 순서·경쟁 성격인데 계층을 "유닛·매개변수화"로만 적었다(PQ-03) |
| 독립 oracle | §6 | 있음. 시간 상한·결정성 서술은 PQ-02 |
| 실제 관측·누락·불가 | §4 끝, §7 | 있음. 수치는 맞다. 사본 EOL 서술(PQ-06)과 최소 재현 조건(PQ-05)이 부정확하다 |
| seed/bound/오차 | §6 | 있음(seed 없음). 상한 서술은 PQ-02 |
| mutation 결과·한계 | §8 | 부분. 결과와 소스 hash는 있으나 실행 명령, harness, 조건, 사본 보존 여부가 없다(PQ-04) |
| 경쟁: happens-before·linear extension | 없음 | 누락(PQ-03) |
| 정의/예시/생성/실제 실행 구별 | §3 "생성기 없이 직접 열거", §7 "사본 실행 결과이며 전체 suite·CI 아님" | 있음 |

## 2. 발견(모두 S3)

| ID | 분류 | 문서 위치 | 내용과 근거(직접 확인) | 수정 제안 |
|---|---|---|---|---|
| PQ-01 | OVERSTATED | L12 R4 "성공이면 timer 정지와 창 닫힘", L70 "살아 있는 창 4행은 … R4 회귀 oracle다" | 후보 시험(`candidate/tests/ui/test_desktop_ui.py` 170~212행)은 창을 `show()`하지 않는다. 살아 있는 행에서 단언하는 것은 `timer.isActive()`(201행), 실패 경고(203행), 재 close 뒤 `_closing`·filter 1(206행)뿐이고, `closed`의 `self.close()`(후보 `main.py` 1494행)는 관측하지 않는다. mutant M1~M6에도 "close 호출 제거"는 없다. 그래서 "창 닫힘"은 oracle로 고정되지 않았다. 하위 에이전트는 close를 지운 mutant가 8행 모두 통과할 것으로 추정했다(미실행) | R4를 "timer 정지"로 줄이거나, 성공 행에 close 관측(closeEvent 재진입 수 또는 spy)을 더한다. 시험 code는 pB 검토 범위이므로 그쪽에 전달한다 |
| PQ-02 | MISMATCH | L78 "순서는 sleep 없이 결정적이다", L79 "시간 상한은 `settle`의 5초다" | `settle`(시험 25~30행)은 5초 deadline 안에서 `time.sleep(0.001)`으로 폴링한다. 파괴 행은 `QApplication.sendPostedEvents(None, DeferredDelete)`(시험 193행) 안에서 `~MainWindow`와 control pool 소멸자가 shutdown 완료를 기다리는데, 이 대기에는 문서의 5초 상한이 적용되지 않는다. 상한은 pytest faulthandler 설정뿐이다(하위 에이전트 근거: `pyproject.toml:47` 600 s, dump만) | "순서는 sleep에 의존하지 않는다(폴링 간격만 1 ms)". "5초 상한은 settle 구간에만, 파괴 행의 소멸자 대기는 상한 없음(X4)"으로 고친다 |
| PQ-03 | MISSING | L62 계층 "유닛·매개변수화", §2 D2 | 사례의 핵심은 "DeferredDelete 처리"와 "queued 완료 전달" 두 사건의 순서다. case-space(31·33·42·46행)는 경쟁에 happens-before와 양순서의 근거를 요구한다. 두 사건 사이에 순서 관계가 없으므로 linear extension은 2!=2이고 D2의 2값과 맞지만, 문서에는 이 산식과 근거가 없다. 살아 있는 행(시험 207~210행)이 "완료 뒤 파괴" 순서를 함께 관측한다는 점도 적혀 있지 않다 | §2나 §3에 사건 2개, HB 관계 없음, 2!=2=D2라는 대응을 적는다. 계층에 "동시성(결정적 순서 강제)"을 더한다 |
| PQ-04 | MISSING | §8 mutation | 소스 hash(`47dc60f4…`), 실패 행, 판정은 있다. 그러나 실행 harness(`probe/mutants.py`), 명령(`pytest -q -p no:cacheprovider -k test_close_completion_never_touches_a_destroyed_window`, `-s`와 `-W error::ResourceWarning` 없음), 사본 `tree-mut`이 지금 없다는 점, 진단 단계에 1회 실행했다는 점이 빠졌다. case-space 48행 "정상/변이 실행 명령, 소스 hash와 실패 node를 기록"에 비춰 부분 누락이다. `mutants.json`의 행별 결과는 문서 표와 맞다(M1·M2 03/04, M3 07/08, M4 03/04, M5 01) | 명령, harness 경로와 hash, 실행 조건, 사본 보존 여부를 적는다 |
| PQ-05 | MISSING(부분) | L7 "자연 발생은 … trace_bridge → trace_busy_selection 순서에서만 관측했다", L87 | `diagnosis.md`의 표(`run1-two-nodes.log`)에 따르면 두 node만 돌리면 재현되지 않는다(2 passed). 최소 자연 재현은 `test_trace_tab_between_links_survives_a_poll_and_names_are_present`로 module `env`를 먼저 만드는 3-node다(`diagnosis.md` 최소 재현 블록). L87은 3-node를 약칭으로만 적었고, L7은 2-node만으로 관측되는 것처럼 읽힌다 | L7에 3번째 node와 `env` 선생성 전제를 넣고, 전체 node ID를 적는다(case-space 52행 "최소 반례는 … 재현 가능하게") |
| PQ-06 | MISMATCH | L83 "진단 사본(`build/priv-qtimer-s3/tree*`, CRLF)" | `tree-red`와 `tree-green`의 `tests/ui/test_desktop_ui.py`(8729 B)는 CRLF 133줄과 bare LF 77줄이 섞여 있다. `main.py`(70036 B)만 순수 CRLF다. 순수 CRLF는 `verify/crlf`(8806 B, CRLF 210)다. 내용은 같고 EOL만 다르다(줄 수 210으로 같다) | "진단 사본(EOL 혼재)"으로 고치고, CRLF 판정 근거는 `verify/crlf`로 한정한다 |
| PQ-07 | OVERSTATED | L30 X1 "구성 불가다" | 제품 경로로는 도달할 수 없지만, fixture로는 timer만 파괴하는 상태를 만들 수 있다(예: `shiboken6.delete(window.timer)`, 미실행 추정). case-space 7행은 제외 사유로 "fixture 구성 자체의 불가능성 등 구체 근거"를 요구한다. 지금 사유는 구성 불가가 아니라 제품 도달 불가다 | "제품 도달 경로 없음(구성은 가능하나 범위 제외)"로 고친다. 후보의 `a11y.alive(self.timer)` 분기(1487행)가 이 상태도 덮는다면 그 점을 적는다 |
| PQ-08 | OVERSTATED | L21 "자연 경로(중첩 QMessageBox 루프)와 같은 동치류임을 mechanism probe로 확인했다", L31 X2 "… 모두 … 같은 관측 상태로 수렴하므로" | `probe/test_zz_mechanism_probe.py`는 최상위 processEvents와 bare 중첩 `QEventLoop` 두 경우만, 그것도 성공·timer stopped 한 조합만 다룬다(`diagnosis.md` probe 행). `QMessageBox` 자체, `shiboken6.delete`, GC는 실행하지 않았다. X2 끝의 "대표 외 방식은 probe 외에 미검증"과도 모순된다 | "중첩 QEventLoop는 probe로 확인했다(성공·stopped 1조합). QMessageBox·delete·GC는 같은 상태로 수렴한다고 추정하나 미검증"으로 고친다 |
| PQ-09 | UNSUPPORTED | L33 X4 "기존 ACK 계약의 범위다" | 연결된 문서, 절, node가 없다. X4는 PQ-02의 상한 없는 소멸자 대기와 직접 이어지는 잔여 위험이다 | 근거 계약(문서·절 또는 기존 시험 node)을 링크한다. 없으면 §9 잔여 위험으로 옮긴다 |
| PQ-10 | UNSUPPORTED | L20 D1 "실패 대표는 모든 자원을 닫은 뒤 1회만 예외를 내는 fixture다" | 이 대표가 실제 부분 실패(예: shutdown 중간에 멈추는 ACK 미완료. 하위 에이전트는 기존 `test_desktop_independent.py`의 `MODEL_DOWNLOAD_ACK_PENDING` 경로를 예로 들었다)와 같은 동치류라는 근거가 없다. 시험(178~183행)은 `ledger.close` 뒤 예외 1회로 구성한다. 창 파괴 뒤 부분 실패가 나면 남은 자원을 닫을 재시도 경로가 없을 수 있다는 잔여 위험(추정)도 §9에 없다 | 대표 선택 근거를 적거나 "부분 실패는 범위 밖, 잔여 위험"으로 §3·§9에 적는다 |
| PQ-12 | MISSING(부분) | L66 "01 근방: … `test_desktop_independent.py`의 `finish_window`" | `finish_window`는 helper이고 node ID가 아니다. case-space 46행은 기존 node ID와 근거를 연결하라고 한다 | 해당 helper를 쓰는 node ID를 적는다 |

(PQ-11은 §3 관찰로 옮겼다. ID는 하위 에이전트 초안과 맞추느라 비워 두었다.)

## 3. 관찰(발견 수에 넣지 않음)

1. **PQ-11:** L57 "bookkeeping 뒤 return"은 맞지만, 파괴된 창에서는 `_capture_request = None` 해제도 건너뛴다(후보 `main.py` 473~480행). 파괴된 창의 Python 속성이라 영향은 없을 것으로 보인다(추정). 정밀하게 적으려면 "`_tasks`·`busy`만 정리하고 return"으로 쓴다.
2. 수치와 문서 내부의 일관성은 좋다. 분모 8 = 표 8 = 시험 key 8. red 4/8 FAIL과 green 8/8. mutation 6/6 KILLED와 "일부 mutant이며 전체 mutation coverage 아님"이라는 한계 표기. `-s`에서만 보이는 비단언 stderr라는 관측 조건도 정확히 적었다.
3. PQ-01의 시험 공백은 제품 회귀 위험이 낮다. 살아 있는 창에서는 `a11y.alive(self)`가 참이라 BASE와 같은 `close()`를 부른다. 그래도 문서가 그 범위를 oracle로 주장하므로 문서나 시험 중 하나는 맞춰야 한다.

## 4. 직접 확인한 것과 하위 에이전트 근거에만 기댄 것

**직접 확인(이 세션):**
- 문서 전문(123행)과 hash
- 후보 시험 25~30행, 170~212행
- 후보 `main.py` 470~482행, 1484~1496행
- `mutants.json`의 M1~M5 행별 결과
- `probe/mutants.py`의 명령 인자와 `tree-mut`
- `diagnosis.md` 33~50행
- `tree-red`·`tree-green`·`verify/crlf` 시험 파일과 `main.py`의 EOL 집계
- 증거 폴더 목록(`tree-mut` 없음)

**하위 에이전트 근거만:**
- junit 직접 집계: red 8/4F, green 8/0, verify LF·CRLF의 desktop 16·a11y 1254·secret 131·independent 29, BASE desktop 16/4F
- BASE `main.py` 468·1482행
- `47dc60f4` hash
- 자연 재현 5/5 대 0/5와 stderr 427 B/0 B
- ruff·mypy 100 files
- "다른 15곳" 개수
- `pyproject.toml:47`
- M6 결과
- probe 22~46행의 조합 범위

## 5. 자기 점검

- 쓴 파일은 이 보고서와 하위 에이전트 초안(`p8-review-work/sa-findings.md`) 2개다. 후보, 증거, 공유 src/tests/docs, 배정표, Git, 메모리는 수정하지 않았다.
- 이 판정은 최종 승인이 아니다. 채택과 종결은 root가 하고, 수정 뒤 재확인은 이 검토자가 한다.
- PQ-01의 시험 공백은 pB 제품·시험 검토에 전달할 것을 권한다.
