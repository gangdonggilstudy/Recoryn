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
