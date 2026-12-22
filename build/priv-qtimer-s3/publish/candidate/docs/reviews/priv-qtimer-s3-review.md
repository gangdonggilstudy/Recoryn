# PRIV-QTIMER-S3 종료 완료 callback의 파괴된 창 접근 수정 검토

PRIV-FLAKY-02 검토 때 관측된 `RuntimeError: libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.`(stderr, 단언 실패 아님, OPEN_S3_OBSERVATION)를 닫는 단위다.

root 진단(작성자 rcy-claude04, D07에 따라 root 하위 에이전트가 진단·후보 준비):
- 종료 shutdown이 control pool에서 도는 동안 창이 `deleteLater`로 파괴될 수 있다.
- 그러면 뒤늦게 도착한 queued `finished`가 `operation.success → closeEvent.closed`에서 이미 삭제된 `self.timer`와 위젯에 접근한다.
- 연결 대상이 receiver 없는 Python closure라서 창이 파괴돼도 queued 호출이 폐기되지 않는다.
- 자연 재현은 `tests/ui/test_basis_a11y_ui.py`의 세 node 순서에서 일어난다. BASE에서는 5/5, 후보에서는 0/5였다.

수정은 `src/recoryn/ui/main.py` 한 곳이다. 기존 관용구 `a11y.alive`를 써서 파괴된 timer·위젯·창에는 접근하지 않는다. 성공 종료의 `removeNativeEventFilter`와 `_closing=True`는 항상 실행한다. 살아 있는 창의 동작은 같다.

`tests/ui/test_desktop_ui.py`에는 손 oracle 8행 `QT-S3-01..08`을 더했다. 구성은 {finished, failed} × {살아 있는 창, 파괴된 창} × {timer active, stopped}다. BASE에서는 4행이 FAIL하고 후보에서는 8행이 PASS한다. 변이는 6/6 KILLED다.

경우의 수는 `docs/testing/priv-qtimer-s3-cases.md`에 있다. 제품의 다른 파일과 저장·녹음 경로는 바꾸지 않았다.

이 문서는 다음 세 보고를 바이트 그대로 싣는다.
- pB의 코드 검토 R1
- p8의 사례 문서 검토 R1·R2

오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외(작성자가 아닌 Claude 세션의 검토)이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 코드 검토 R1(pB): 원 파일 `build/priv-qtimer-s3/review-pb-r1/report.md`, raw SHA256 `b7c85feb3f68bdaaa2af255061db455b713de602b0fbdcf3d58e0a82b1ce8737`. ACCEPTABLE이고 S3 2건(PQS3-R-01 정책 서술과 "누수" 표현, PQS3-R-02 관측 추적성)이 있다. 오케스트레이터가 사례 문서 r3에서 두 건을 반영했다. filter 유지는 의도된 정책이라고 명시했고, 관측 ID는 PRIV-QTIMER-OBS-01로 남겼다.
- 사례 문서 검토 R1(p8): 원 파일 `build/priv-qtimer-s3/docs-review-p8-r1.md`, raw SHA256 `97aec45682a36baeb35ca15cbf21fbea65601e0ba6f919c216c10c5584a8bd20`. CHANGES_REQUESTED, S3 11건이다.
- 사례 문서 검토 R2(p8): 원 파일 `build/priv-qtimer-s3/docs-review-p8-r2.md`, raw SHA256 `21847d6b8698c1687fe17e3e8b358d4657e3e393e89b7766501eb07020d886f8`. ACCEPTABLE이다. CLOSED 5건, ACCEPTED_NARROWED 6건이다. 남은 공백 3건은 오케스트레이터가 잔여 위험으로 수용했다.
  - 살아 있는 창의 성공 뒤 `self.close()`는 시험이 고정하지 않는다.
  - 진단 단계 정상 실행의 명령 증거가 없다.
  - timer만 삭제된 구성은 실행하지 않았다.
- 작성자 증거: `build/priv-qtimer-s3/report.md`, raw SHA256 `5d4050f693d29b75fe667a4aefdc6cdbccd9554a7389c1a257b612863188e7a8`. 후보 8 run(LF·CRLF 사본 모듈)은 수집 2860, FAIL 0이다. 정적 3종도 PASS다.
  - main.py LF SHA256 `47dc60f4bf0c06271aa2c9f80da95467715bf6220bfabba4027ed51a8643cb40`
  - 시험 LF SHA256 `36d37b17ac42204ebd324af49a0295ca7e1a7d85120dda1db5621ea6a3133bd9`
  - 사례 문서 r3 LF SHA256 `f6735d836601ae2806a15cef519000e375a871d965197bc4a40e7a6502720894`

## 코드 검토 R1 원문

**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 2**

PRIV-QTIMER-S3-REVIEW-R1, 비작성자 검토. 검토자는 rcy-claude-pb(w5:pB)다. 이 pane에서 앞서 일한 세션과는 다른 세션이다. 작성자는 root rcy-claude04와 그 하위 에이전트다.

조사·재현·변이는 D07에 따라 pB 세션의 하위 에이전트 1개가 했고, 하위 에이전트는 pB 세션의 일부로 센다. 그 결론 가운데 내가 증거 파일로 직접 대조한 것만 판정에 넣었다. 대조하지 못한 것은 "추정"이나 "미검증"으로 적었다.

작성자와 검토자가 모두 Claude이므로 이 검토는 D06 예외다. 인간 전문가 검토나 실장비 검증을 대신하지 않는다. 나는 자기 결과를 최종 승인하지 않으며, 통합·공개 판단은 root가 한다.

## 고정 입력

| 입력 | 값 |
|---|---|
| 작성자 보고 `build/priv-qtimer-s3/report.md` | sha256 `5d4050f6…` |
| 후보 `src/recoryn/ui/main.py` | LF 69012 B, `47dc60f4…` |
| 후보 `tests/ui/test_desktop_ui.py` | LF 8596 B, `36d37b17…` |
| 후보 `docs/testing/priv-qtimer-s3-cases.md` | 신규, LF 11191 B, `31e7e60d…` |
| BASE | `cf1e561` |

후보 3파일은 내가 직접 hash를 재서 위 값과 같음을 확인했다. CR은 0이다.

사본 tree는 `base.tar`(469개, `git ls-tree -r cf1e561`의 blob과 불일치 0)를 풀어 `agent/base`와 `agent/cand` 두 벌을 만들었다. 시험은 모두 이 사본에서 LF, offscreen, `-p no:cacheprovider`, `-W error::ResourceWarning` 조건으로, 한 번에 1프로세스씩 돌렸다.

## (1) 원인 서술: 맞다

diagnosis.md의 원인은 두 가지가 겹친 것이다.

- a11y `trace_bridge` 시험이 창을 `close()`한 뒤 `_closing`을 기다리지 않고 `deleteLater()`를 부른다.
- 그 뒤 중첩 이벤트 루프에서 창의 소멸자가 shutdown 완료보다 먼저 처리된다. 이때 receiver 없는 closure로 연결된 queued 완료 호출이 이미 파괴된 QTimer에 닿는다.

근거 코드(BASE `main.py`):
- `:141` `QThreadPool(self)`와 `:207` `QTimer(self)`는 창의 자식이다.
- `:482–483`에서 완료 신호를 receiver 없는 closure에 연결한다.
- `:1460–1498`이 closeEvent에서 operation(shutdown, closed)을 거쳐 `:1482` `self.timer.stop()`으로 이어지는 경로다.
- `test_basis_a11y_ui.py:1580–1582`는 close → deleteLater → processEvents이고 `_closing`을 기다리지 않는다. close 직후 deleteLater를 쓰는 16곳 가운데 이곳만 그렇다는 것은 하위 에이전트가 대조했다.

독립 최소 재현 `agent/mech_probe.py`는 recoryn을 import하지 않는다. 결과(`runs/mech_probe.json`)는 다음과 같다.

| 시나리오 | 관측 |
|---|---|
| A | 최상위 `processEvents`는 deleteLater를 처리하지 않는다 |
| B | 중첩 루프에서 owner-destroyed가 먼저 일어나고, 이어 closure가 호출되어 "QTimer already deleted"가 난다 |
| C | 창 자식을 receiver로 연결하면 queued 호출이 버려진다 |
| D | 최상위에서 `sendPostedEvents(DeferredDelete)`를 부르면 B와 같은 상태가 된다. 시험의 대표 파괴 방식이 타당하다는 근거다 |
| E | finished가 deleteLater보다 먼저 게시되면 오류가 없다 |

결과는 게시 순서에 따라 갈린다는 진단 서술과 맞는다.

실제 코드의 자연 재현(a11y 3-node, 각 2회)도 진단과 같다. BASE는 매회 stderr에 traceback 1건(QTimer)이 났고, 후보는 0건이다. 2-node에서는 BASE도 0건이다.

## (2) 제품 수정: 살아 있는 창의 동작은 바뀌지 않는다

`agent/main.diff`(3 hunk, −4/+11)를 내가 직접 읽었다.

- 성공 꼬리(후보 `:469–471`): `_update_controls`와 `_drain_power`를 `a11y.alive(self)`일 때만 부른다.
- 실패(후보 `:476–477`): `_tasks`와 `busy` 정리 뒤 창이 파괴돼 있으면 return한다.
- `closed`(후보 `:1487–1494`): timer 정지와 `close()`는 각각 alive일 때만 한다. filter 제거와 `_closing=True`는 무조건 한다.

살아 있는 창에서는 모든 조건이 참이라 순서와 효과가 BASE와 같다. 다음 회귀가 모두 통과했다.
- 후보 `test_desktop_ui.py` 16/16
- 후보 `test_desktop_independent.py` 29/29
- 후보 `test_basis_a11y_ui.py` 1254/1254

XML은 내가 대조했다.

`removeNativeEventFilter`와 `_closing` 처리 순서는 BASE와 같다(timer → filter → `_closing` → close). filter 제거 앞에서 C++를 건드리는 것은 alive로 막은 timer뿐이므로, 예외 때문에 filter 제거를 건너뛰는 경로가 없어졌다. `closed`는 성공한 shutdown 1회에서만 실행된다. 이후 close 요청은 즉시 accept되므로 중복 제거가 없다는 것은 코드상 하위 에이전트가 확인했다.

놓친 경로:
- 종료가 아닌 operation 도중 파괴되는 경우(X3)에 `done(result)`는 여전히 보호되지 않는다. BASE보다 나빠지지 않았고, 문서 X3도 미검증으로 명시한다.
- 제품 `run()`에서는 close가 끝난 뒤에만 파괴되므로 이 경로에 도달하지 않는다는 판단은 추정이다.
- timer.timeout과 history·inventory·pending·policy·AI 완료 경로는 bound method 또는 `_closing_requested`/`_shutting_down` 가드로 막혀 있다는 것이 하위 에이전트의 코드 대조이며, 나는 대표 줄만 확인했다.

관찰(발견 수에 넣지 않음): 후보 `:469` 주석 "deleteLater/GC can destroy the window while its task runs"는 모든 operation을 보호하는 것처럼 읽힌다. 실제로는 `closed`와 꼬리 처리만 보호한다.

## (3) 시험과 독립 재현

| 실행(pB 세션 실행기) | 수집 | 결과 |
|---|---:|---|
| BASE 신규 8행 r1/r2 | 8 | 각 4 FAIL / 4 PASS(QT-S3-03·04·07·08), error 0 |
| 후보 신규 8행 r1/r2 | 8 | 각 8 PASS |
| BASE `test_desktop_ui.py` 모듈 | 16 | 12 PASS / 4 FAIL(같은 4행) |
| 후보 `test_desktop_ui.py` 모듈 | 16 | 16 PASS |

작성자 주장 "BASE 4 FAIL → 후보 8 PASS"를 독립 실행기로 2회씩 재현했다.

**결정성.** 순서는 sleep이 아니라 control pool 소멸자의 대기로 강제된다(probe D). Qt 순서 가정은 사전에 단언한다.
- close가 동기로 처리됐는지(`:188`)
- 파괴가 실제로 일어났는지(`:194`, `shiboken6.isValid` 둘 다 False)
- 전달이 끝났는지(`settle`)

가정이 깨지면 조용히 통과하지 않고 실패한다. `settle`의 5 s는 상한이며 기존 helper와 같은 위험이다.

**oracle.** `QT_S3_CASES` 표(`:140–147`)는 손으로 쓴 값이고 main.py의 조건식을 다시 계산하지 않는다.

**변이.** `agent/mutants_review.py`로 사본에 하나씩 적용했고, control(무변이)이 8 PASS임을 먼저 확인했다. M2는 같은 꼬리 문자열이 2곳에 있어 offset 역patch로 원문 복원을 확인했다(`runs/mut-M2-reverse-check.log`). 실행 뒤 후보 사본은 `47dc60f4`로 복원됐다.

| 변이 | 결과 | 실패 행(시험 줄) |
|---|---|---|
| M1 closed timer 무방비 | KILLED | 03·04(:196) |
| M2 성공 꼬리 무방비 | KILLED | 03·04(:196) |
| M3 failure 무방비 | KILLED | 07·08(:196) |
| M4 파괴 시 closed 조기 return | KILLED | 03·04(:197) |
| M5 closed가 timer를 멈추지 않음 | KILLED | 01(:201) |
| M6 closed의 close 무방비 | KILLED | 03·04(:196) |
| R7 filter 제거를 alive일 때만 | KILLED | 03·04(:198) |
| R8 `_closing`을 alive일 때만 | KILLED | 03·04(:197) |
| R9 failure 가드를 정리 앞으로 | KILLED | 07·08(:32 `settle` 상한) |
| R10 파괴 시 done 생략 | KILLED | 03·04(:197) |
| R11 실패+파괴 때 filter 제거 | KILLED | 07·08(:198) → PQS3-R-01 근거 |

작성자 변이 6/6과 추가 변이 5/5가 모두 목표 단언에서 실패했다. error, 수집 실패, timeout은 0이다. 근거는 `agent/mutants-review.json`, `runs/mut-*.diff`, 각 XML이다.

## (4) 경우의 수 문서

분모(Ω=F=8), ID 8개, 기대값 열(`_closing`, 제거 수, 살아 있는 창 추가 기대)이 `QT_S3_CASES`와 단언 `:196–206`에 1:1로 맞는다. §8 변이 표도 재실행 결과와 같다.

a11y 시험 위생 보강을 이 단위에서 뺀 결정은 타당하다. 이 단위의 목적은 제품 경계 결함 하나이고, 후보만으로 자연 재현 traceback이 0이 된다. 다만 추적성은 아래 PQS3-R-02로 남긴다.

## 발견 (모두 OPEN, 수정 제안만)

**PQS3-R-01 · S3 — 문서 안 정책 서술과 "누수" 표현이 서로 맞지 않는다.**
- 문서 R3(`:11`)는 "실패 종료는 filter를 제거하지 않고 `_closing=False` 유지"를 정책으로 정한다. 시험 07·08(`:146–147`, 단언 `:197–198`)도 제거 0을 필수 기대값으로 고정한다.
- 그런데 같은 문서 `:121`과 작성자 보고 §8은 같은 상태를 "잔여 누수"라 부른다. 이 "누수"를 고치는 변경(R11)을 넣으면 시험이 실패한다.
- 하위 에이전트의 probe(`runs/filter_ref_probe.json`)에서는 PySide가 설치된 native filter의 Python 참조를 붙잡지 않았다. 설치 상태에서도 gc 뒤 filter와 holder가 모두 회수됐다. Qt의 `~QAbstractNativeEventFilter`가 앱에서 자동 제거한다는 점은 Qt 문서에 근거한 추정이다.
- 제안: `:121`과 보고 §8의 문구를 "파괴된 창의 실패 종료도 filter를 유지하는 의도된 정책이며, 창 wrapper가 회수되면 자동 제거된다(추정)"로 바꾼다. 또는 정책을 바꾸려면 07·08 기대를 root가 다시 판정한다.

**PQS3-R-02 · S3 — 후속 관측의 추적성이 끊긴다.**
- 관측 ID PRIV-QTIMER-OBS-01은 버전 관리되지 않는 `build/.../report.md` §7에만 있다. 버전 관리되는 문서 `:122`에는 ID 없이 서술만 있다.
- 후보가 통합되면 a11y trace_bridge의 위생 문제(`_closing`을 기다리지 않음)를 드러내던 stderr traceback이 0이 되어 검출 신호가 사라진다.
- 제안: `:122`에 OBS ID를 적거나, 통합 때 배정표에 후속 항목으로 남긴다.

## 미실행·한계

- 실행하지 않은 것: CRLF 사본, mypy(ruff check·format은 후보 두 코드 파일에서 PASS), Python 3.11, 전체 suite·coverage, 원격 CI, 실장비.
- 검증하지 못한 경로: 제품 `run()`의 자연 파괴 경로, X2 변형(`shiboken6.delete`, GC), X3.
- 기제 probe A~E와 filter 회수 probe는 하위 에이전트가 실행했다. 나는 결과 JSON을 대조했고 재실행하지 않았다.
- 이 검토 실행 중 메모리 부족으로 끊긴 실행은 없다. 각 실행 뒤 TEMP와 basetemp는 지웠다.
- 운영 공지(메모리) 이후에는 이 검토에서 새 시험을 돌리지 않았다. 실행 직전 3 GB 확인은 공지 전 실행이라 하지 않았다.

쓰기는 `build/priv-qtimer-s3/review-pb-r1/` 아래뿐이다. 공유 src·tests·docs, 후보 원본, 배정표, Git, 자동 메모리에는 쓰지 않았다. 증거는 `review-pb-r1/agent/`의 `runs/*.xml|json|log`, `mutants-review.json`, `mech_probe.py`, `filter_ref_probe.py`, `run.py`, `mutants_review.py`, `main.diff`, `test.diff`, `base-verify.log`, `trees-sha.log`에 있다.

## 사례 문서 검토 R1 원문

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

## 사례 문서 검토 R2 원문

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
