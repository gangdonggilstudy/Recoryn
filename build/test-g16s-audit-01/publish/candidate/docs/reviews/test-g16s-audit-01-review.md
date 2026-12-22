# TEST-G16S-AUDIT-01 G16-S fixture 삭제 이력 감사 구동 검토

G04-F3-HOLD-U2의 FIX-R14·R15 정확 23 전체 실행에서 `tests/ui/test_device_policy_ui.py::test_a_saved_choice_reaches_only_new_snapshots`가 실패했다. 실패 수는 17건과 5건이었고, 모두 S 구간 누적 29.9 s부터였다. 오류는 주로 `StateConflict: DELETION_HISTORY_UNAVAILABLE`이었다(R14 17건 모두, R15 5건 중 4건). R15의 G16-S-176 1건은 그 귀결인 상태 단언 실패(`'BLOCKED' == 'QUEUED'`)였다.

root 진단(작성자 rcy-claude04):
- 모듈 범위 S fixture는 결정적 tick을 위해 `window.timer.stop()`을 한다. 그래서 창의 `HistoryAuditCoordinator`가 하던 5초 주기 삭제 이력 감사가 돌지 않는다.
- S 구간이 초기화 영수증의 수명(30 s)을 넘으면, claim·block_pending·명시 계속(resume)이 실행 시간만으로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다.
- 이 결함은 BASE부터 있었고, U2가 이 경로를 느리게 만들어 드러났다. 수명만 줄인 기제 시험(6 s)에서 BASE 원 fixture는 FAIL, 수정본은 BASE와 U2에서 180 PASS였다.

수정은 S 행마다 창 자신의 `_request_history()`를 부르는 것이다. 감사가 시작됐으면 응답 전달까지 기다리고, 행마다 `deletion_history_status()`가 READY임을 단언한다. 정책·Job 동작, 입력, ID, 분모(S180, 모듈 263), oracle은 바꾸지 않았다. 사례 문서 §10.4에 이 fixture 해석을 한 줄 더했다. 제품 source 변경은 0이다.

이 문서는 pA의 검토 보고 R1·R2를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외(작성자가 아닌 Claude 세션의 검토)이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/test-g16s-audit-01/review-pa-r1/report.md`, raw SHA256 `f681a052e0d8367adf084983532a259f5b694f1565d62efbeecd3b2f3ba1cec1`. 시험 code는 수용했고, 문서·보고 문구 S3 3건으로 CHANGES_REQUESTED였다.
- R2 원문: 원 파일 `build/test-g16s-audit-01/review-pa-r2/report.md`, raw SHA256 `959f2a676eeccca92446221a0da6f354b058f60a0e05884971facd0da2afa970`. S3 3건이 모두 CLOSED되어 ACCEPTABLE이다.
- 작성자 증거: `build/test-g16s-audit-01/report.md`, raw SHA256 `240390092b88fe8305d4d5ed1ae8b3bc21d8cb5724e95cd4d9b5e230235b515d`.
  - 정확 code tree CRLF 전체 31239 PASS / 0 FAIL, coverage 7종·정적 3종·wheel PASS. QA tree `2239303c489b7f1339bac3c86f0b65d839735662`, QA commit `60dc8905878e76044538de3763f65e911fa30485`.
  - 시험 후보 LF SHA256 `910a06e04819f2072e05431ae4d2bb0fc9ae11d326a318875e7240bcf0b5ed28`, 사례 문서 LF SHA256 `c80c0f733919aea5da5dd3ad69ebc7b73fb45f57a9d9b5ab93cddbaaed31ca39`.

## 검토 R1 원문

**CHANGES_REQUESTED — TEST-G16S-AUDIT-01-REVIEW-R1 / OPEN S0 0 · S1 0 · S2 0 · S3 3 / 시험 code 변경(`SEnv.audit()`)은 수용 가능. 요청은 문서 §10.4와 보고서 문구의 정정뿐이다**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | TEST-G16S-AUDIT-01-REVIEW-R1 (root rcy-claude04 배정, 2026-12-22) |
| 검토자 | rcy-claude-pa, w5:pA. 같은 pane의 이전 Codex 세션과는 다른 세션(새 대화)이다. 이 단위의 작성자(root)와도 다른 세션이다 |
| 독립성 한계 | D06 예외: 작성자와 검토자 모두 Claude다. 같은 모델 사이의 검토이며 인간 전문가 검토나 실장비 검증을 대체하지 않는다 |
| 하위 에이전트 | D07에 따라 1개를 사용했다. (5)항의 정적 조사만 맡겼고 pytest는 실행하지 않았다. 산출물은 `survey/`이며, 그 결론은 §5에서 내가 직접 대조한 것만 채택했다 |
| 기준판 | `report.md` cfaf44a9…(REVIEW_READY), 후보 시험 LF 41108 B `910a06e0…`, 후보 문서 LF 46015 B `22119b83…`, BASE 원본 `base/`(시험 b30016cf…, 문서 c7600109…), `qa-exact1-r1/qa.json` 8a56a460…. 검토 전후 hash가 같음을 확인했다(내가 수정하지 않음) |
| 환경 | Windows 11 10.0.26300, Python 3.13.1, PySide6 6.12.0, pytest 9.2.0, ruff 0.15.22. 실행 시점은 root의 exact25 QA가 동시에 돌던 때다(§7 한계) |
| 실행 규칙 | 시험 프로세스는 한 번에 1개만 돌렸다(전체 suite·coverage 0). 쓰기는 이 폴더만, TEMP는 C:의 세션 scratchpad. Git 쓰기 0. `git archive`(읽기)만 사용 |

## 1. 고친 fixture가 제품 실패를 가리는가 — 가리지 않는다

**경로의 동일성.**
- 제품 `_tick`(src/recoryn/ui/main.py:1411-1412)의 첫 동작은 `self._request_history()`다.
- 후보 `SEnv.audit()`(후보 :264-275)도 같은 메서드를 같은 기본 인자(fresh=False, force=False)로 부른다.
- 감사가 due인지는 `HistoryAuditCoordinator.request`(app/history.py:54-74)의 5초 주기(`REQUEST_INTERVAL_NS`, deletion_history.py:35)가 정한다. 시험이 force나 fresh를 쓰지 않으므로 제품의 주기보다 자주 감사하지 않는다.
- 감사 완료는 `_start_history`의 `complete`(main.py:630-647)가 QueuedConnection으로 `_history_tasks`에서 task를 빼는 시점이다. 이어지는 `following` 요청도 같은 콜백 안에서 추가되므로 `spin(… not _history_tasks)`는 그것까지 기다린다.

**READY 단언.**
- `deletion_history_status()`(library.py:398-404)의 반환 형식 `{"status": "READY", "code": ""}`와 정확히 같다.
- 감사 시작 여부와 관계없이 행마다 단언하므로, 영수증이 무효이면 행 시작에서 바로 실패한다.

**정책·Job·분모·oracle 불변.**
- diff는 `audit()` 메서드 추가(+13)와 S 시험 첫 줄 호출(+1)뿐이다.
- 수집 노드를 내 tree 3개에서 비교했다. BASE 원본, BASE+수정, U2+수정 모두 263 노드가 같은 순서로 수집되고, S는 정확히 G16-S-001…180이다(`runs/collect-*`).
- oracle 줄은 바뀌지 않았다.

**결함 주입으로 확인한 비가림.** 내 harness가 이 프로세스 안에서만 제품 동작을 바꿨고, 소스 변경은 0이다. 수명 6 s, BASE+수정 조건이다.

| 주입 결함 | 결과 | 실패 위치 |
| --- | --- | --- |
| `audit_unavailable`: 창 coordinator 감사가 UNAVAILABLE로 답함 | **106 FAIL**/74 PASS | 105건이 `env.audit()`(:388)→READY 단언(:275), 1건은 READY 직후 경계에서 만료된 `block_pending`(:415) |
| `coordinator_never_due`: 5초 주기가 사라짐(fresh/force만 감사) | **78 FAIL**/102 PASS | 78건 모두 :388→:275 READY 단언 |

두 결함 모두 실패로 드러났다. 수정본은 제품 coordinator의 주기에 의존하며, 감사 실패나 주기 상실을 통과로 바꾸지 않는다.

`_tick`의 배선 자체(`_tick`→`_request_history`)는 이 모듈이 확인하지 않는다. 그러나 BASE도 타이머를 멈췄으므로 검출력이 줄어든 것은 아니다.

**같은 fixture를 쓰는 X-03.** `test_a_restore_never_starts_ai_work`(후보 :924-956)는 Job 전이를 부르지 않는다. 확인하는 것은 Job 목록, dispatch 수, 요청·준비 spy뿐이고, `bridge.tick()`(ai_bridge.py:1354-)은 Job을 읽고 표시만 한다. 그러므로 `audit()`을 넣지 않은 것은 타당하다.

**정적 검사.** 내 tree에서 ruff check PASS, ruff format `--check` PASS. mypy는 CI 범위 밖이라 재실행하지 않았다.

## 2. 기제의 독립 재현

**root 자료와의 독립성.**
- **tree:** root tar 대신 `git archive cf1e561`로 만들었다. 로컬 `core.autocrlf=true`가 적용되어 469파일 중 406개가 CRLF다(root 기제 실행은 LF). root tar와 LF 정규화 내용 차이는 0/469다.
- **overlay:** 후보 시험과 `spec-exact23-r15.json`의 23파일이며, 각 파일의 LF hash를 spec과 대조했다(`tools/build_trees.py`, `trees.json`).
- **수명 단축 기제:** root의 wrapper와 다르다. `HistoryClockSample.within.__defaults__ = (6e9,)`로 기본 인자만 바꿨고, 명시 수명(5 s due, library.py:2782)은 그대로다.
- **실제 30 s 기제:** 제품 패치가 전혀 없다. S 행 setup 전마다 0.25 s를 sleep해서 실제 30 s 영수증을 모듈 안에서 넘긴다.
- **실행기·trace:** 직접 작성했다(`tools/pa_run.py`, `tools/pa_harness.py`). root의 `run_module.py`, `short_lifetime.py`, `trace_audits.py`는 쓰지 않았다.

**S 180행 결과.**

| label | 조건 | tree | 결과 | 창 감사 | job_authority | 영수증 나이 |
| --- | --- | --- | --- | --- | --- | --- |
| L6-base-orig | 6 s | BASE 원본 | **53 FAIL**/127 PASS | 0회 | VALID 82, UNAVAILABLE 53 | 실패 행 시작 ≥ 6016 ms |
| L6-base-fix | 6 s | BASE 수정 | 180 PASS | 1회 READY | VALID 164 | 통과 행 끝 ≤ 5187 ms |
| L6-u2-orig | 6 s | U2 원본 | **87 FAIL**/93 PASS | 0회 | VALID 34, UNAVAILABLE 86 | 실패 행 시작 ≥ 5956 ms |
| L6-u2-fix | 6 s | U2 수정 | 180 PASS | 4회 READY | VALID 164 | ≤ 5618 ms |
| RT-base-orig | 실제 30 s + 0.25 s/행 | BASE 원본 | **48 FAIL**/132 PASS | 0회 | VALID 92, UNAVAILABLE 48 | 실패 행 시작 ≥ 31368 ms |
| RT-base-fix | 실제 30 s + 0.25 s/행 | BASE 수정 | 180 PASS (S 구간 52.0 s) | 10회 READY | VALID 164 | ≤ 5013 ms |
| RT-u2-orig | 실제 30 s + 0.25 s/행 | U2 원본 | **66 FAIL**/114 PASS | 0회 | VALID 64, UNAVAILABLE 66 | 실패 행 시작 ≥ 29945 ms |
| RT-u2-fix | 실제 30 s + 0.25 s/행 | U2 수정 | 180 PASS (S 구간 79.0 s) | 14회 READY | VALID 164 | ≤ 5596 ms |
| MOD-base-fix | 정상, 모듈 전체, harness 없음 | BASE 수정 | 263 PASS (33.30 s) | — | — | — |
| MOD-u2-fix | 정상, 모듈 전체, harness 없음 | U2 수정 | 263 PASS (40.26 s, S 합 29.28 s) | — | — | — |

모든 실행에서 recoryn은 해당 사본 src에서 import되었다(trace의 `recoryn_origin`).

**원본 fixture 4개 실행의 일관된 양상.**
- 실패는 running, blocked, remote_unknown 단계에서만 나고, 첫 실패 뒤의 prepare/queued 행은 모두 통과한다.
- 실패 254건 중 253건은 행 안에서 `job_authority`가 HISTORY_UNAVAILABLE을 냈다. 나머지 1건(L6-u2-orig S-038)은 진입 때 VALID였다가 commit 직전 만료 fence(`assert_job_authority_current`)에서 거부됐다. 그 행의 시작 나이는 5955.6 ms, 끝 나이는 6002.0 ms다.
- 수정본에서는 모든 조건의 S 180행이 PASS이고, 최대 영수증 나이는 "5 s 주기 + 한 행 길이"(≤5.6 s)로 묶인다. 실제 30 s 수명 대비 여유는 24 s 이상이다.

**root 표와의 대조.**
- 실패 여부, 창 감사 횟수(BASE 1, U2 4), 원인(HISTORY_UNAVAILABLE)은 일치한다.
- 실패 개수는 실행 속도에 따라 달라진다. root mech-base-old-6s는 26, 나는 53이다. 내 tree가 CRLF이고 trace가 있어 S 구간이 7.15 s에서 8.98 s로 느렸다.

## 3. 근본 원인 서술의 대조

| 서술 | 판정 | 근거 |
| --- | --- | --- |
| 타이머 정지로 창 감사가 0회 | 맞음 | 코드: Library 생성자가 fresh 감사를 한다(library.py:384-386). 창 coordinator는 READY에서 `initially_verified`로 시작한다(main.py:170-173). 그래서 생성자 끝의 `_request_history()`(:211)는 due가 아니다. 이후 tick이 없다. trace: 원본 4개 실행 모두 coordinator 감사 0, 다른 경로 fresh READY 1 |
| 30 s 영수증 만료 | 맞음 | `LIFETIME_NS=30e9`(deletion_history.py:34), `valid()`가 기본 수명 `within`을 쓴다(:275-282). 실제 30 s 실행의 실패 행 시작 나이 ≥ 29.9 s(U2) / 31.4 s(BASE). 만료 뒤에 통과한 행은 권한을 보지 않는 prepare/queued뿐 |
| 첫 실패 누적 29.9 s | 맞음 | 내 junit 분석(`runs/junit-history.json`): R14 S-156 누적 29.866→29.931 s, R15 S-176 29.648→29.924 s. junit 합은 setup을 포함하고 시험 사이 오버헤드를 빼므로 영수증 나이의 근사다 |
| 거부되는 전이: block_pending·**fail**·claim·계속 | **부분 오류(AUD-R1-01)** | `fail`은 거부되지 않는다(§6) |
| R15 5 FAIL과 R14 17 FAIL은 같은 원인 | 맞음 | R14 17건: claim 12, block_pending 5, 모두 메시지 HISTORY_UNAVAILABLE. R15 5건: claim 4, 명시 계속 뒤 `BLOCKED≠QUEUED` 1(S-176, 계속이 거부되어 BLOCKED 유지). root 기제 실행의 같은 형태(S-055)도 포함한다 |
| "mech-base-old-8s 180 PASS(구간 8.8 s, 경계 밖)" | **표기 부정확(AUD-R1-03)** | §6 |
| prepare와 queued는 authority를 보지 않음 | 맞음 | 위 양상: 만료 뒤에도 prepare/queued 행이 100% 통과(4개 실행) |

참고로 exact1 QA(31239 PASS)는 회귀 증거다. 그 실행의 S 구간 junit 합은 11.48 s로 30 s보다 짧아서, 수정의 효과 자체를 보여 주지는 않는다. 효과는 기제 실행(root와 나), root `mod-u2-fix-crlf`(정상 수명, S 31.69 s, PASS), 내 RT-*-fix가 보여 준다.

## 4. §10.4 문서 항목의 정확성

후보 문서 215행을 대상으로 했다.

- 정확한 부분: 타이머 정지와 결정적 tick, 창 `HistoryAuditCoordinator`의 5초 요청 간격, 행마다 시작에서 `_request_history()`를 명시 구동, due 판단은 coordinator, 정책·요청·Job 동작이 아니므로 분모와 oracle 불변.
- 정정이 필요한 부분:
  - `fail`을 거부 목록에 넣었다(AUD-R1-01).
  - "이 구동이 없으면 … 모듈 중간에 만료"가 무조건처럼 읽힌다. BASE의 S 구간은 7~13 s라 만료되지 않는다. 조건(S 구간이 영수증 시작 후 30 s를 넘을 때)을 적어야 한다.
  - "감사가 시작됐으면 응답 전달까지 기다린 뒤 READY임을 확인"은 READY 단언이 감사가 시작된 경우에만 있는 것처럼 읽힐 수 있다. 실제로는 매 행 단언한다.
  - "26 FAIL"은 실행 속도에 따라 달라지는 1회 수치다(AUD-R1-02).

## 5. 같은 패턴의 잠복 위험(목록과 근거만, 수정 0)

하위 에이전트의 정적 조사(`survey/ui-latent-risk.md` c5622319…, `.json` 672aabac…)를 내가 아래와 같이 대조했다.

| 후보 | 등급 | 내가 확인한 근거 | 의존 구간 junit 합(BASE / U2 R15 / U2 R14) |
| --- | --- | --- | --- |
| `tests/ui/test_resource_policy_ui.py` `env` | **높음(아직 실패 없음)** | module 범위(:157), MainWindow 뒤 `timer.stop()`(:91), 감사 명시 구동 없음(grep 0). `claim`(:255), `block_pending`(:259), UB 실제 runner 경로 | **7.15 / 23.61 / 26.69 s**(env 첫 사용~마지막 사용 197행). 30 s까지 여유 22.9 / 6.4 / **3.3 s**. 내가 junit 3개에서 따로 계산해 일치를 확인했다 |
| `test_device_policy_ui.py` `senv` | (이 단위의 대상) | 실패 확인됨 | 11.47 / 30.21 / 32.44 s |
| `test_manual_model_ui.py` `world` | 낮음 | module(:527-528), `timer.stop()`(:478), 의존 동작은 `block_pending`(:614) 1곳 | 0.52 / 1.33 / 1.50 s |
| `test_basis_a11y_ui.py` `env` | 잠복 아님 | MainWindow 없는 module Library(:257). 의존 동작 직전마다 `_prepare_fixture_history`(:647-651, worker thread에서 `verify_deletion_history(fresh=True)`)를 부른다(:664, :1124, :2234) | 모듈 61.9 / 175.0 / 203.9 s여도 무관 |
| `timer.stop()`을 쓰는 나머지 8모듈 | 낮음·없음 | blocked_reason, capture_start, gpu_runtime, live, pending_deletion, recovery, secret_lifetime, track_health. 넓은 범위 fixture는 QApplication, 보안 store, Library 없는 template뿐이다. 표본 확인: pending_deletion `template`는 Path를 돌려주고 시험마다 복제, secret_lifetime은 ConsentStore 계열. 창은 함수 범위(시험마다 새 Library)다. 시험 하나의 최대 시간은 11.61 s(하위 에이전트 수치, 미재검) | — |

- 하위 에이전트 결과에서 바로잡은 점: 그 표의 device_policy 행은 `fail`(:395)을 의존 동작으로 적었지만, `fail`은 acknowledgement 경로라 거부되지 않는다(AUD-R1-01과 같은 근거).
- 하위 에이전트가 원시 출력 `spans.json`을 지시한 `survey/` 밖인 세션 scratchpad(C:, 저장소 밖)에 둔 사실도 기록한다. 보고서에 넣은 수치는 내가 junit에서 다시 계산한 resource_policy 구간뿐이다.

## 6. 발견 사항

| ID | 심각도 | 상태 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- | --- |
| AUD-R1-01 | S3 | OPEN | 후보 문서 §10.4(215행) "S의 block_pending·fail·claim·계속이 … 거부된다"; `report.md` 목적 절 "Job 전이(block_pending, fail, claim, 명시 계속)가 … 거부된다"(같은 문구가 이 단위 밖인 `fix-r15/report.md` UI 실패 분류 1에도 있음) | `JobStore.fail`은 `_session_transaction(acknowledgement=True)`(jobs/__init__.py:808)라서 권한이 HISTORY_UNAVAILABLE이어도 진행한다. commit 직전 fence도 건너뛴다(:243-244). `REMOTE_OUTCOME_UNKNOWN`은 `session_valid`와 무관하게 BLOCKED/UNKNOWN이다(failures.py:113-114). 관측: 기존 실패 204건과 내 재현 원본 실패 254건의 실패 줄은 `claim`, `block_pending`, 명시 계속(`ai.py:162` `jobs.resume`→jobs/__init__.py:525) 뒤 단언뿐이고 `fail` 줄은 0건이다 | "claim·block_pending·명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 거부되지 않음)"으로 정정 |
| AUD-R1-02 | S3 | OPEN | 후보 문서 §10.4(215행) | (a) "이 구동이 없으면 … 모듈 중간에 만료"가 무조건처럼 읽힘. BASE S 구간은 7~13 s(만료 없음). (b) READY 단언이 감사 시작 시에만 있는 것처럼 읽힘(실제로는 매 행). (c) "BASE 원 fixture 26 FAIL"은 실행 속도에 따라 달라지는 1회 수치(독립 재현 53) | "S 구간이 영수증 시작 후 30초를 넘으면 …", "행마다 READY를 단언하고, 감사가 시작됐으면 응답 전달까지 기다린다", "원 fixture는 FAIL(수는 실행 속도에 따라 다름, 예: 26)"으로 조건과 성격을 적기 |
| AUD-R1-03 | S3 | OPEN | `report.md` 검증 표 "mech-base-old-8s / trace-base-old-8s … 180 PASS(구간 8.8 s, 경계 밖)" | 8.8 s는 trace-base-old-8s의 pytest 세션 시간(8.82 s, 수집 포함)과 같다. mech-base-old-8s의 세션 시간은 11.58 s다. junit S 합은 7.71 s / 8.14 s다. "8 s보다 긴 구간에서 통과"라는 읽기를 영수증 나이로 뒷받침하는 측정이 없다 | junit S 합이나 측정한 영수증 나이로 표기하고, 통과 이유(마지막 권한 행 시점 나이 < 8 s)를 적기 |

S0·S1·S2는 0건이다. 시험 code(`tests/ui/test_device_policy_ui.py`)에 대한 요청은 없다.

## 7. 관찰(이 단위의 OPEN으로 세지 않음)과 한계

- **OBS-01(root 판단 요청):** `test_resource_policy_ui.py` `env`는 같은 잠복 결함을 갖고 있고, U2에서 30 s까지 여유가 3.3~6.4 s다(junit 합 기준, 실제 여유는 시험 사이 오버헤드만큼 더 작다). 진행 중인 exact25 QA나 U2 공개 게이트가 부하에 따라 이 모듈에서 같은 형태(HISTORY_UNAVAILABLE)로 실패할 수 있다. 같은 방식의 별도 시험 단위를 둘지는 root가 정한다. 이 검토는 아무것도 고치지 않았다.
- **OBS-02 잔여 위험:** 감사가 일시적 I/O 오류로 실패하면 영수증이 버려진다(deletion_history.py:385-390). 그러면 수정본의 READY 단언이 정직하게 실패한다. 이 모듈이 이전에는 창 감사를 하지 않았으므로 새 노출이다(약 5 s마다 1회). 내 실행에서는 29/29회 READY였고, 가림은 아니다.
- **OBS-03:** 기존 선례로 `test_basis_a11y_ui.py`의 `_prepare_fixture_history`는 fresh 감사를 직접 부른다. 이번 수정은 제품 coordinator의 주기 경로를 써서 제품 동작에 더 가깝다. 대신 비공개 `_request_history`와 `_history_tasks`에 의존한다. 이 모듈은 이미 `_policy_tasks`, `_job_options` 같은 비공개 멤버를 쓰므로 관례와 일치한다.
- **OBS-04(U2P-PERF-01 참고):** 문서 §10.5의 "신규 3파일 650 passed 19.93초(60초 게이트)"는 과거 측정이다. U2에서는 이 모듈만 40.26 s(MOD-u2-fix)였다. U2 기준 3파일 합은 측정하지 않았다.
- **한계:**
  - 실행 시점에 root의 exact25 QA가 동시에 돌았으므로 절대 시간과 실패 개수는 부하의 영향을 받는다. 판정은 개수가 아니라 실패 유무, 원인, 영수증 나이에 기반한다.
  - 각 조건은 1회 실행이다.
  - 8 s 조건은 재현하지 않았다.
  - mutation은 위 결함 주입 2종뿐이고, 소스 사본 변이는 0이다.
  - 실제 장치, 모델, 네트워크는 사용하지 않았다.
  - 하위 에이전트의 다른 수치(모듈 수명 61.9/175.0/203.9 s, 최대 11.61 s)는 재계산하지 않았다(미검증).
- 나는 이 검토를 최종 승인하지 않는다. 정정 후 재확인과 종결은 root의 판정과 기록을 따른다.

## 8. 증거(이 폴더)

| 경로 | SHA-256(앞 16) | 내용 |
| --- | --- | --- |
| `tools/build_trees.py` | 7379f7b09d49a8c8 | `git archive` 기반 비공개 tree 4개 생성, overlay hash 대조 |
| `trees.json` | 2828df578a3f4b83 | archive 469파일(CRLF 406), tree별 overlay LF hash |
| `tools/pa_harness.py` | d337217814ace6ba | 수명 `__defaults__`, 실제 시간 지연, 결함 주입 2종, trace |
| `tools/pa_run.py` | 730f281cfd00f9d2 | 실행기(사본 src, C: TEMP, 1프로세스) |
| `tools/run_batch.sh` | a3dc183114f45a4e | 12개 실행 순차 배치 |
| `tools/junit_s_segment.py` | 2d1f0de212fd37a6 | S 구간 누적·첫 실패·단계 분석(손으로 쓴 S 격자) |
| `tools/failure_lines.py` | 678bb5a1a2108172 | 실패 행의 시험 함수 frame 줄 분류 |
| `tools/summarize_runs.py` | 470dcacdcfa26ed0 | 실행 요약표 |
| `runs/summary-table.json` | c544e9336035f362 | 12개 실행 + 수집 3건 요약 |
| `runs/junit-history.json` / `junit-root-runs.json` / `junit-mine.json` | 5ee446f4… / 74c2c913… / bcb94c14… | R14·R15·exact1, root 실행 12건, 내 원본 4건의 S 구간 분석 |
| `runs/failure-lines-history.json` / `failure-lines-mine.json` | 7e91e2ba… / 8fdf8da1… | 실패 줄 분류(기존 204건, 내 실행) |
| `runs/<label>/` | junit·trace hash는 각 `summary.json`과 함께 보존 | 각 실행의 stdout/stderr/junit/trace/summary. 모든 실행의 harness hash는 d3372178…, runner hash는 730f281c…로 동일 |
| `survey/ui-latent-risk.md` / `.json` / `junit_spans.py` | c562231f… / 672aabac… / e40423d4… | 하위 에이전트 정적 조사(§5에서 대조) |

`trees/`(약 69 MB)는 재현용 사본이며 공개 대상이 아니다.

## 검토 R2 원문

**ACCEPTABLE — TEST-G16S-AUDIT-01-REVIEW-R2 / AUD-R1-01·02·03 모두 CLOSED, OPEN S0 0 · S1 0 · S2 0 · S3 0**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | TEST-G16S-AUDIT-01-REVIEW-R2 (root 배정 r3, 2026-12-22) |
| 검토자 | rcy-claude-pa, w5:pA. R1과 같은 세션이며 작성자(root rcy-claude04)가 아니다. 같은 pane의 이전 Codex와는 다른 세션이다 |
| 독립성 한계 | D06 예외(같은 모델 Claude 사이의 검토). 인간 전문가 검토나 실장비 검증을 대체하지 않는다. 하위 에이전트는 쓰지 않았다 |
| 대상 | 정정 스크립트 `apply_r2_wording.py`(65bcddb3…), 후보 문서 `candidate/docs/testing/g16-device-policy-cases.md`(LF 46217 B, c80c0f733919aea5…, CR 0), `report.md`(24039009…), `fix-r15/report.md`(bc3228b2…). 시험 code는 `910a06e0…`로 R1과 같다 |
| 방법 | 읽기 전용 대조만 했다. BASE 문서(`base/` c7600109…)와 diff, 스크립트의 치환 쌍, 세 파일의 해당 문장 확인. 시험 실행 0 |

## 1. 문서 변경 범위

`diff base/g16-device-policy-cases.md candidate/…` 결과는 214a215에 1줄(§10.4의 S 항목)만 추가된 것이다. 그 밖의 변경은 0이다. 스크립트는 그 항목을 시작 문자열부터 줄 끝까지 정확히 1회 바꾸고, 보고서 두 곳과 R15 보고서 한 곳도 각각 정확히 1회 치환을 assert한다.

## 2. 발견별 판정

| ID | R1 요청 | 정정 내용(확인 위치) | 판정 |
| --- | --- | --- | --- |
| AUD-R1-01 | 거부 전이 목록에서 `fail`을 빼고, acknowledgement 경로임을 적기 | 문서 §10.4: "claim·block_pending·명시 계속(resume)이 … 거부된다(fail은 acknowledgement 경로라 거부되지 않는다)". `report.md` 7행: "Job 전이(claim, block_pending, 명시 계속) … (fail은 acknowledgement 경로라 거부되지 않는다. AUD-R1-01 정정)". `fix-r15/report.md` 63행: "claim, block_pending, 명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 진행한다 …)". R1 근거(jobs/__init__.py:808, :243-244, failures.py:113-114, ai.py:162→:525)와 일치한다 | **CLOSED** |
| AUD-R1-02 | (a) 만료 조건 명시, (b) READY 단언이 매 행임을 명시, (c) FAIL 수가 실행 속도에 따라 다름을 명시 | (a) "S 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료되고". (b) "감사가 시작됐으면 응답 전달까지 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다". 코드(후보 :273-275: spin 뒤 무조건 assert)와 맞다. (c) "FAIL이었고(개수는 실행 속도에 따라 다르다, 예: 26)" | **CLOSED** |
| AUD-R1-03 | "구간 8.8 s"를 junit S 합이나 측정한 영수증 나이로 바꾸고, 통과 이유를 적기 | `report.md` 31행: "180 PASS(junit S 합 7.71/8.14 s. 마지막 권한 행 시점의 영수증 나이가 8 s 미만이었다고 보지만 직접 측정은 없다. AUD-R1-03 정정)". 수치는 R1 분석(`review-pa-r1/runs/junit-root-runs.json`: trace 7.708, mech 8.14)과 같다. 통과 이유를 측정이 아닌 추정으로 명시했으므로 R1 요청을 충족한다 | **CLOSED** |

## 3. 남은 사항

- 새 발견은 0건이다.
- `report.md` 검증 표의 "26 FAIL"(28행)은 해당 실행(mech-base-old-6s)의 결과로 표기돼 있어 문제없다.
- R1의 관찰 OBS-01(`test_resource_policy_ui.py` `env`의 같은 잠복 위험, U2 여유 3.3~6.4 s)은 이 단위의 OPEN이 아니다. 처리 여부는 root가 판단한다(R1 보고서 §7).
- 정정 뒤 정확 tree QA-R2(문서 포함)와 공개는 root 몫이다. 이 재확인은 문구 대조이며 새 실행 증거가 아니다.
- 나는 이 결과를 최종 승인하지 않는다.
