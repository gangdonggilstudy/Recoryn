ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. r1 발견 11건 중 CLOSED 5(PQ-02·03·05·06·12), ACCEPTED_NARROWED 6(PQ-01·04·07·08·09·10)이다. 축소한 주장은 모두 지금 증거 범위 안에 있다. 남은 시험·증거 공백 3건은 문서 결함이 아니라 root 결정 대상으로 넘긴다(§3).

# PRIV-QTIMER-S3-CASES-DOCS-R2 재확인(p8)

## 0. 대상·방법

- **대상:** r2 `build/priv-qtimer-s3/candidate/docs/testing/priv-qtimer-s3-cases.md`(LF 23233 B, CR 0, sha256 `8e6c0d0c9ec715f3…`, 직접 계산). 대응표 `docs-r2-response.md`(`31f9ddbf…`). r1은 `candidate-r1-docs/`에 `31e7e60d…`로 보존돼 있다(직접 확인).
- **코드 2파일 불변:** `candidate/src/recoryn/ui/main.py`(LF 69012 B, `47dc60f4…`), `candidate/tests/ui/test_desktop_ui.py`(LF 8596 B, `36d37b17…`). 둘 다 CR 0이고 r1 때와 같다(직접 계산).
- **세션:** 검토자 rcy-claude-p8(w5:p8). r1과 같은 검토자다. 수정자는 root와 그 하위 에이전트다. 같은 모델 사이의 확인이므로 D06 예외이고, 인간 전문가나 실장비 검증을 대체하지 않는다.
- **방법:** 문서 전문(201행)과 대응표를 읽고, 새로 인용한 근거를 증거 파일에서 직접 대조했다. 시험 실행 0, 하위 에이전트 0, git은 읽기만 했다.

## 1. 발견별 판정

| ID | r1 분류 | r2 처리 | 직접 확인한 근거 | 판정 |
|---|---|---|---|---|
| PQ-01 | OVERSTATED | §1 R4(26~29)에서 관측값을 timer 비활성, `_closing`, filter 수, 경고, 재 close로 한정했다. 성공 뒤 `self.close()`는 oracle 범위 밖이라고 적었다. §5(122), §6(131), §8(189), §9(195)도 같은 한계로 맞췄다 | 시험 199~206행의 단언 범위와 `mutants.json`에 close 제거 mutant가 없음(r1에서 확인), "BASE에서도 01·02·05·06 PASS"(red) | **ACCEPTED_NARROWED.** 문서 주장이 증거와 맞는다. 시험 공백은 §3-1 |
| PQ-02 | MISMATCH | §6(130·132·133): 호출 순서로 강제한다. `settle`은 1 ms 폴링이다. 5초는 settle 구간에만 적용되고, 파괴 행의 소멸자 대기에는 시험 상한이 없다. 외부 상한은 subprocess timeout뿐이다 | `verify/run_tests.py:90` `timeout=1200`, `probe/mutants.py:60` `timeout=280`, `verify/lf/pyproject.toml:47` `faulthandler_timeout = 600`, `settle` 26~32행(r1에서 확인) | **CLOSED** |
| PQ-03 | MISSING | §2.1 신설. 사건 a·w·d·c, HB a→w·a→d·w→c, d와 c는 무관계. w 위치를 축약한 근거. linear extension 2! = 2 = D2. 순서별 강제·관측 행 표. X5(d 도중 c). §5(104) 계층에 동시성 추가 | HB와 시험 행(187 close → 190 `deleteLater` → 193 `sendPostedEvents` → 195 `settle` / 195 → 207~209)이 맞다. probe 38행 `window.pool.waitForDone(5000)`(w를 d 전에 끝냄)으로 w 축약 근거를 확인했다. 2!=2 산식이 맞다 | **CLOSED** |
| PQ-04 | MISSING | §8(160~189): 소스(`tree-green` main.py CRLF 1516줄·70528 B, LF `47dc60f4…`), harness 경로와 sha256, 1회 치환 단언과 복원, 명령 전문, env, timeout 280초, `-s`와 `-W` 미사용, 정상본 대조, 1회 실행·미재실행, `tree-mut` 부재, `mutants.json` sha256, 실패 단언 행 | `probe/mutants.py` sha256 `ebd8a1a6…`, `mutants.json` `2397f4d4…`. 명령 인자(50~64행)와 env(44~47행 offscreen, `PYTHONPATH=tree/src`, TEMP·TMP 경로)가 문서와 같다. `tree-green` main.py 70528 B·CRLF 1516·LF sha `47dc60f4`. M6 03·04가 `MainWindow already deleted`. `green.log` "8 passed, 8 deselected" | **ACCEPTED_NARROWED.** 진단 단계 정상본의 명령 인자와 `tree-mut` 내용은 증거가 없다고 문서에 명시했다. 결손은 §3-2 |
| PQ-05 | MISSING(부분) | §1(9~19): 3-node 전체 ID, 첫 node의 `env` 선생성 전제, 2-node가 재현되지 않는 이유. §7(146) | `diagnosis.md` 최소 재현 블록·`run1-two-nodes.log`(r1에서 확인), `verify/lf/tests/ui/test_basis_a11y_ui.py:1585` 셋째 node | **CLOSED** |
| PQ-06 | MISMATCH | §7(137~143): EOL이 섞여 있다고 고쳤다. 세 사본의 `main.py`는 CRLF다. `tree` 시험은 BASE 그대로 CRLF 133줄, `tree-red`·`tree-green` 시험은 CRLF 133 + bare LF 77. LF 변환 내용 hash. 순수 CRLF 판정은 `verify/crlf`로 한정 | `tree` 시험 4956 B·CRLF 133·bare LF 0. `tree-red` main.py 70036 B·CRLF 1509, LF sha `194d6ae9` = `git show cf1e561:src/recoryn/ui/main.py`의 sha. `tree-green` main.py `47dc60f4`(직접 계산) | **CLOSED** |
| PQ-07 | OVERSTATED | §3 X1(67): "구성 불가"를 "제품 도달 경로 없음, 범위 제외"로 바꿨다. fixture 구성은 가능해 보이나 미실행. 1487행 분기는 코드 읽기이며 미시험 | 후보 `main.py`의 `self.timer`는 207·208·209·1487·1488행뿐이다(grep). 삭제 호출이 없다 | **ACCEPTED_NARROWED.** 미실행 구성은 §3-3 |
| PQ-08 | OVERSTATED | §2 D2(38), §3 X2(68), §9(196): 실행으로 확인한 대응을 두 범위로 한정했다. bare 중첩 `QEventLoop`는 probe의 성공·stopped 1조합이고, `QMessageBox.question`은 자연 재현이다. `shiboken6.delete`·GC·실패 완료 자연 경로는 추정이며 미검증 | 검토자 제안("QMessageBox 미검증")과 다르게 쓴 근거를 확인했다. 셋째 node가 있는 모듈은 실제 `QMessageBox.question`을 키보드로 응답하는 harness를 쓴다(`test_basis_a11y_ui.py:4·119·127·132`). 자연 재현은 BASE 5/5, 후보 0/5다(`natural-repeat.log`, r1에서 확인). 그래서 "자연 재현 1경로(성공 완료)에서 관측"이 r1 제안보다 정확하다. 중첩 루프가 지연 삭제를 먼저 처리한다는 기제 귀속은 `diagnosis.md`의 해석이다. 문서는 그 범위를 넘지 않는다 | **ACCEPTED_NARROWED.** 검토자의 원 제안보다 r2 표현이 낫다 |
| PQ-09 | UNSUPPORTED | §3 X4(70): 제외 근거로 쓰지 않고 §9(197) 잔여 위험으로 옮겼다(코드 경로 추론, 미실행, 시험 상한 없음) | 근거 계약이 없다는 진술이 증거 폴더와 맞는다 | **ACCEPTED_NARROWED** |
| PQ-10 | UNSUPPORTED | §2 D1(37): 대표를 "마지막 단계 `ledger.close()` 실제 실행 뒤 1회 실패"로 명시하고, 부분 실패와의 동치 근거가 없다고 적었다. §3 X6(72~75) 신설, §9(198) | 기존 node `test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling`(`verify/lf/tests/integration/test_desktop_independent.py:499`, `StateConflict("MODEL_DOWNLOAD_ACK_PENDING")` :519)가 있다. `verify/runs/lf-independent.xml`·`crlf-independent.xml` 각 29 tests·failures 0·errors 0이고 이 node를 포함한다 | **ACCEPTED_NARROWED** |
| PQ-12 | MISSING(부분) | §5(106~120): helper 대신 node ID를 썼다. 01 근방 3개, 02 근방 5개, 05 근방(부분 실패 명시) | 인용한 node 8개가 `verify/lf/tests/integration/test_desktop_independent.py`의 330·365·499·539·581·616·663·804행에 모두 있다 | **CLOSED** |

관찰 PQ-11(발견 수 밖)도 반영됐다. §5(99)는 "`_tasks`·`busy`만 정리한 뒤 return, `_capture_request` 해제·경고·컨트롤 갱신은 건너뜀"이다.

## 2. r2에서 새로 생긴 문제

없다. 새로 들어간 수치, 행 번호, hash, 경로는 위 표에서 대조한 범위에서 모두 증거와 맞다(r2 3행의 기준 파일 크기 69012 B·8596 B 포함). 상태 행(3)도 "후보 r2 / 검토 r1 반영, 재검토 전"으로 정확하다.

## 3. root 결정 대상(문서 결함 아님, OPEN 수에 넣지 않음)

1. **PQ-01의 시험 공백.** 살아 있는 창의 성공 뒤 `self.close()` 호출을 시험이 고정하지 않는다. 문서는 이를 정확히 적었다. 고정하려면 시험 code에 close 관측(예: closeEvent 재진입 수나 `close` spy)과 해당 mutant를 더해야 한다. 시험 code는 pB 제품 검토 범위다. 제품 회귀 위험은 낮다고 본다. 살아 있는 창에서는 `a11y.alive(self)`가 참이라 BASE와 같은 `close()`를 부르기 때문이다(r1 §3-3).
2. **PQ-04의 증거 결손.** 진단 단계 정상본(`green.log`)의 명령 인자와 `tree-mut` 내용이 없다. 다시 만들려면 mutation 재실행이 필요한데, 현재 메모리 규칙상 변이 묶음 실행은 HEAVY라 root만 시작한다. 후보 단계 정상본(verify 16 PASS)과 변이 결과(6/6 KILLED, 소스 LF hash가 후보와 같음)로 판정 근거는 충분하다고 본다. 재실행 여부는 root가 정한다.
3. **PQ-07·PQ-10의 미실행 구성.** timer만 삭제한 fixture와 파괴된 창의 부분 실패는 분모 밖 제외(X1)와 잔여 위험(X6, §9)으로 공개돼 있다. 구성 시험을 더할지는 root가 정한다.

## 4. 자기 점검

쓴 파일은 이 보고서 1개다. 후보, 증거, 공유 src/tests/docs, 배정표, Git, 메모리는 수정하지 않았다. 이 재확인은 최종 승인이 아니며 종결은 root가 한다.
