# DEF-DESKTOP-RETRY-SPIN 정지 재시도 시도 사이 최소 간격 검토

이 문서는 비작성자 검토 네 개를 바이트 그대로 싣는다(네 원문 모두 LF). 둘은 검토자가 자기 검토 폴더에 직접 쓴 파일이다. R3 desktop 정지 재시도의 작성자 rcy-claude-pa가 쓴 제안 r1 검토(`build/def-desktop-retry-spin/review-pa-r1/report.md`)와 제안 r2 재확인(`build/def-desktop-retry-spin/review-pa-r2/report.md`)이다. 나머지 둘은 root가 띄운 하위 검토자의 반환 본문을 root가 저장한 사본이다. 구현 검토 r1(`build/def-desktop-retry-spin/review-root-r1/report.md`)과 같은 검토자의 r2 재확인(`build/def-desktop-retry-spin/review-root-r2/report.md`)이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 두 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 일부 판독 서술은 요지만 옮겼다(범위는 각 메모가 적는다). 이 단위의 제안과 구현 작성자는 rcy-claude-pb다. pA와 하위 검토자는 이 단위의 작성자가 아니다. 실린 bytes는 판정 r1~r4가 입력으로 적은 sha(`888f1ab12487971b`, `0d32617e6d2d6655`, `fed2f4c63fe967fc`, `7998e42e70bc1f86`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`impl/…`, `runs/…`, `tools/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 같은 모델의 비작성자 검토를 쓴다(D06). 어느 검토도 최종 승인이 아니다.

결함(DEF-G15-R3 p9 확인 S3-2, R3 판정 r8이 R3 밖의 후속으로 둠): DEF-G15-R3가 더한 desktop 정지 재시도(`DesktopRecorder.stop()`)는 `WRITER_ACK_PENDING`만 다시 시도하고, 등록 진행 없이 65초(`STOP_RETRY_WINDOW`)나 모두 120초(`STOP_RETRY_CAP`)가 지나거나 `cancel_stop_retry()`가 오면 포기한다. 시도 사이에는 쉼이 없었다. 제품 경로에서는 실패한 시도마다 `_join_workers(5.0)`가 최대 5초 기다린 뒤 실패하므로(R3 실측 시도당 약 5.0초) 바쁜 루프가 되지 않는다. 그러나 즉시 실패하는 시도(시험 가짜나 앞으로의 코드)에서는 한 core를 65~120초 다 썼다(p9 측정: 65초에 `_stop_clock` 75,799,843회, 제안 r1).

고침(안 B, 판정 r1, 제안 r2 계약 §2.1): 시도마다 시작 시각 `attempt = _stop_clock()`을 잡는다. 실패한 시도 뒤 R3의 진행·취소·창·상한 검사를 모두 지나면 `remaining = STOP_RETRY_MIN_INTERVAL - (now - attempt)`(0.5초 − 그 시도 길이)가 양수일 때만 `self._stop_cancel.wait(remaining)`으로 쉰다. 쉼 중의 `cancel_stop_retry()`는 곧바로 깨우고, 같은 `RecordingError`를 다시 던져 R3의 `ack_pending` 경로로 간다. 그래서 이웃 시도의 시작은 0.5초 이상 떨어지고, 0.5초보다 긴 시도(모든 제품 시도)는 쉬지 않아 제품 경로의 시점과 시도 수가 R3와 같다. 쉼은 소스가 닫힌 뒤에만 있고 desktop `_lock`·recording `_gate`를 쥐지 않으며, 포기 검사가 쉼보다 앞이라 R3보다 일찍 포기하지 않는다. 즉시·짧은 실패 경로에서만 마지막 쉼이 `started + CAP`을 최대 MIN + d만큼 넘을 수 있다(§23.2, V29). 제품 변경은 부모 대비 `src/recoryn/app/desktop.py` +10/−1줄이다(상수 하나와 주석 3줄, 루프 4줄, `cancel_stop_retry` docstring). AST로는 새 모듈 상수 `STOP_RETRY_MIN_INTERVAL`과 `DesktopRecorder.stop`만 바뀌었고, 더한 줄에 SQL·네트워크·파일 쓰기·로그·print·`time.sleep`·잠금은 없다(이 생성기가 확인).

시험: 새 `tests/integration/test_desktop_stop_retry.py`(시험 함수 9개, node 40)는 네 층이다. V 32행은 `_stop_clock`을 가상 시계로, `_stop_cancel`을 `FakeEvent`로 바꿔 실제 `DesktopRecorder.stop()`의 시도 시작·쉼 인자·끝·note·`ack_pending`을 손 literal과 `==`로 비교한다. R 5행은 실제 시계에서 CPU 상한(`thread_time` ≤ 0.2초), 사건 순서 부등식(τ ≤ MIN − 가짜 시도 길이), 이웃 시작 간격 하한 `GAP_FLOOR`, 취소 → 끝 ≤ 1.0초(유일한 벽시계 상한)를 본다. L 2행은 실제 `Library`·`RecordingService`로 두 트랙 녹음의 저장 PCM이 쉼과 무관하게 받아들인 payload와 같고, 쉼이 잠금을 쥐지 않으며, 취소 뒤 다시 정지하면 `FINALIZED`임을 본다. M01은 구현을 import하지 않는 독립 모델과 Hypothesis 400예(derandomize)를 `==`로 비교한다. BASE(R3 `desktop.py`)에서는 28 failed · 12 passed로, 봉인한 BASE 열과 40 node 모두 같았다.

경우의 수: pB가 시험·제품 편집 전에 `build/def-desktop-retry-spin/impl/case-space.md`(`6b414608`, 2026-12-24T14:07:09Z, `seal.txt`)를 봉인했다. 봉인본은 고치지 않았고, 봉인 뒤 차이는 추록 `impl/r2/case-space-addenda.md`(AD-1~9)에 있다. 공개 문서의 §23.1~23.13은 봉인본이고 절 번호만 다르다(아래 공개 판 사례 문서).

계약과 판정: pB가 제안 r1(`f1c59432`)과 r2(`98033511`)를 썼다. pA의 제안 r1 검토(CHANGES_REQUESTED S3 1·S4 2) 뒤 판정 r1(`39c12a48`)이 안 B를 방향으로 받고(사용자 결정 불필요) PA-01과 S4 둘을 r2에 넣게 했다. pA의 r2 재확인(ACCEPTABLE S3 0·S4 0) 뒤 판정 r2(`0ce79112`)가 제안 r2를 계약으로 받았다. 구현 r1(보고 `b891c9e7`)과 하위 검토 r1(ACCEPTABLE S3 3) 뒤 판정 r3(`47d3264c`)이 제품 diff를 받고, RS-3이 Python 3.11 Windows CI의 흔들림 위험이라 공개 전 r2를 정했다(RS-1·RS-2·RS-3·O-1, 절 번호 O-3은 R1 공개 때 root). r2(보고 `ff524101`)와 같은 검토자의 재확인(ACCEPTABLE S3 0) 뒤 판정 r4(`4f8d0799`)가 r2를 받고 RS-1·RS-2·RS-3·O-1을 닫았으며, 공개를 사슬의 DEF-G15-R1 뒤로 두고 사례 문서 절 번호(22 또는 23)를 공개 때 R1에 맞춰 정하게 했다.

r2 고침(제품 bytes 그대로, 시험·사례 문서·추록만): RS-1 — W = 0이면 첫 실패에서 포기해 실패 시도가 하나뿐이므로 w0 ∧ f3 칸은 만들 수 없다. 제외 규칙 X4를 더해 |F|는 628에서 592(864 − 108 − 96 − 32 − 36), (W × F)는 12에서 11쌍이 됐고, V28c는 V28b와 같은 중복 행으로 남는다(AD-4, §23.14). 봉인본 §23.4·§23.10의 628과 12는 봉인 기록으로 그대로다. RS-2 — r1 결과 절과 보고의 메모리 범위를 `impl/runs/*/meta.json`으로 고쳤다. r1의 26반복(24실행) 시작 직전 RAM은 10.30~13.11 GB, commit은 6.07~9.03 GB이고, 6 GB 규칙은 모든 반복에서 지켜졌다(AD-7). RS-3 — CPython 3.12까지 Windows `time.monotonic()`은 `GetTickCount64()`(15.625 ms tick)라서, r1의 간격 하한 0.48초는 3.11에서 30 tick(0.46875초)에 깨질 수 있었다. R01·R02·L1의 하한을 `GAP_FLOOR = 0.5 − 0.02 − 2 × time.get_clock_info("monotonic").resolution`(3.13 0.48, 3.11 0.44875)으로 바꿨다(AD-5). pB의 시계 probe(pytest 없이 실제 재시도 루프)는 CPython 3.11.15에서 간격 48개 최소 0.500초(값은 500·515·516 ms), 3.13.1에서 최소 0.5005초였다. 재확인자는 3.11 시계를 흉내 낸 tick 양자화 실행에서 40 passed, tick 모델(설정마다 2만 회)에서 바닥 아래 0을 보았다. O-1 — R02는 각 쉼을 순번이 아니라 `SpyEvent` 진입 때 끝난 시도 수로 그 직전 시도와 짝짓고, `fake.ends[k] ≤ 진입 시각`으로 같은 짝을 시계에서도 확인한다(AD-6, 짝 `[1, 2, 3]`). 관찰 O-2(M01 칸 셈의 m0)도 고쳤다(AD-8, 판정 무관).

작성자 실행(pB, 이 PC): r1은 `git archive 42e23f41` + R3 r4 공개 파일 8 + 이 단위 3파일 tree에서 새 모듈 CAND LF·CRLF·LF ×3 다섯 번 40 passed, BASE 28 failed · 12 passed, 변이 MS-1~9 9/9 KILLED(지정 행), R3 회귀 `test_seal_backpressure.py -k r3f_3` CAND·BASE 5 passed(시도 수·오류·`cancel_to_end_s`가 같음), UI `tests/ui/test_capture_start_ui.py` CAND·BASE 493 passed, R3 변이 MF4~9 6/6 KILLED, ruff·mypy 통과였다. r2는 `dd16430c`(R3 `4eea3ec` + CI-TIMING-06-FIX) + 이 단위 3파일에서 CAND LF·CRLF 40 passed, BASE 28 failed · 12 passed, 바뀐 행의 변이 MS-1·4·5·7 4/4 KILLED, ruff 통과였다. 검토자 실행: r1 검토는 `dd16430c` + 후보에서 새 모듈 LF 40 passed와 `test_seal_backpressure.py` LF 32 passed(532초), r2 재확인은 LF·CRLF·모사 tick 40 passed와 추가 변이 MX-short(쉼 −30 ms)가 실제 시계와 모사 tick에서 죽음을 보았다. 이 생성기는 변이 9개의 편집 앵커가 공개 `desktop.py`에서 각각 정확히 한 번 맞고, 적용 결과가 `runs/mutants.json`이 적은 변이 sha와 같음을 확인했다. 변이를 다시 돌리지는 않았다.

공개 판 사례 문서: 부모 문서(`0014f646`, blob `c548285f`)는 DEF-G15-R1의 §22로 끝난다(최상위 절 번호의 최댓값이 22이고 `## 22.`는 그 하나). 그래서 이 단위의 절은 §23이다(판정 r4). 공개 문서는 부모 문서 + 이 단위 블록이다. 블록은 r2 후보 문서(`acdfb7b1`)에서 `dd16430c` 판 문서(`1e4f40e5`) 접두를 뗀 나머지, 곧 빈 줄 + 봉인본 `6b414608` + r2 결과 절 `cb6eaf00`이다. 이 생성기는 `dd16430c` 판 문서(base), R1 공개 문서(부모 쪽), r2 후보 문서로 `git merge-file -p`를 돌려 충돌 1개(양쪽이 21.5 끝에 덧붙임)를 보았고, 부모 쪽 → 빈 줄 → 이 단위 쪽의 풀이가 부모 문서 + 블록과 같음을 확인했다. 그 위에 손질 20개를 줄 단위의 정확한 치환으로 적용했다(옛 줄이 블록에 정확히 한 번, 새 줄이 손질 뒤 정확히 한 번). N-00~N-15는 절 머리, N-R1·N-R2는 블록 안의 절 참조(§22.2, §22.6~22.8)이고, 이 18개는 '22'를 '23'으로만 바꾼다. 블록에 남는 다른 '22'는 V22 행 둘뿐이다. root 손질 둘: E-SEAL은 §23.14 봉인 줄에 봉인본의 절 번호가 22였고 공개 때 번호만 바꿨다는 것을 더한다. E-O3은 §23.15 끝 줄의 '절 번호는 DEF-G15-R1 공개 때 root가 정한다(판정 r3 O-3)'를 정해진 번호로 바꾸고, 시험 파일 docstring·주석의 §22.x가 §23.x라는 것과 이 절의 실행이 R1이 없는 tree였다는 것, 공개 부모 tree에서는 root가 공개 전에 가볍게 돌렸다는 것(Python 3.13.1, 69 passed), Python 3.11과 전체 suite의 첫 실행이 이 commit의 CI라는 것을 적는다. 손질을 되돌리면 §23.1~23.13은 봉인본 bytes, §23.14~23.15는 r2 결과 절 bytes와 같다(이 생성기 확인). 부모 대비 사례 문서는 +362/−0줄로 순수 덧붙임이다. 아래 줄 번호는 공개 문서 기준이다.

**N-00~N-15, N-R1, N-R2(절 번호, 공개 문서 1885·1889·1907·1930·1947·1974·2005·2053·2078·2091·2110·2144·2156·2173·2189·2239·2002·2204행):**

```diff
-## 22. DEF-DESKTOP-RETRY-SPIN: 정지 재시도 시도 사이 최소 간격(기준 DEF-G15-R3 r4 `d1a4ffa0`, 공개는 R3 뒤)
+## 23. DEF-DESKTOP-RETRY-SPIN: 정지 재시도 시도 사이 최소 간격(기준 DEF-G15-R3 r4 `d1a4ffa0`, 공개는 R3 뒤)
-### 22.1 요구와 위험
+### 23.1 요구와 위험
-### 22.2 계약
+### 23.2 계약
-### 22.3 입력 분할
+### 23.3 입력 분할
-### 22.4 분모
+### 23.4 분모
-### 22.5 시험 계층(`tests/integration/test_desktop_stop_retry.py`, 새 파일)
+### 23.5 시험 계층(`tests/integration/test_desktop_stop_retry.py`, 새 파일)
-### 22.6 V 행(CAND = B, MIN 0.5, CAP 120, W 65, C stop이 기본)
+### 23.6 V 행(CAND = B, MIN 0.5, CAP 120, W 65, C stop이 기본)
-### 22.7 R 행(실시간, 효과)
+### 23.7 R 행(실시간, 효과)
-### 22.8 L 행(녹음 저장 경로·손실, 실제 저장)
+### 23.8 L 행(녹음 저장 경로·손실, 실제 저장)
-### 22.9 M01(Hypothesis, 가상 시간)
+### 23.9 M01(Hypothesis, 가상 시간)
-### 22.10 대응표
+### 23.10 대응표
-### 22.11 oracle과 벽시계 정책
+### 23.11 oracle과 벽시계 정책
-### 22.12 변이(CAND 위, 정확히 한 번 편집, 지정 행만, LF)
+### 23.12 변이(CAND 위, 정확히 한 번 편집, 지정 행만, LF)
-### 22.13 실행 계획(L35, 한 번에 하나, 반복마다 시작 직전 RAM·commit ≥ 6 GB)
+### 23.13 실행 계획(L35, 한 번에 하나, 반복마다 시작 직전 RAM·commit ≥ 6 GB)
-### 22.14 결과(작성자 pB, 이 PC)
+### 23.14 결과(작성자 pB, 이 PC)
-### 22.15 남는 것
+### 23.15 남는 것
-- 시험 파일 안에 §22.2 문장으로 쓴 시뮬레이터를 둔다. 구현을 import하지 않는다.
+- 시험 파일 안에 §23.2 문장으로 쓴 시뮬레이터를 둔다. 구현을 import하지 않는다.
-| BASE(R3 `desktop.py`) 새 모듈 | 28 failed · 12 passed. 40 node 모두 §22.6~22.8의 BASE 열과 같다 |
+| BASE(R3 `desktop.py`) 새 모듈 | 28 failed · 12 passed. 40 node 모두 §23.6~23.8의 BASE 열과 같다 |
```

**E-SEAL(§23.14 봉인 줄, root 손질, 공개 문서 2191행):**

```diff
-- **봉인:** §22.1~22.13은 `build/def-desktop-retry-spin/impl/case-space.md` `6b414608`이다. 2026-12-24T14:07:09Z, 시험·제품 편집 전에 봉인했다.
+- **봉인:** §23.1~23.13은 `build/def-desktop-retry-spin/impl/case-space.md` `6b414608`이다(봉인본에서는 §22.1~22.13이고, 공개 때 절 번호만 23으로 바꿨다). 2026-12-24T14:07:09Z, 시험·제품 편집 전에 봉인했다.
```

**E-O3(§23.15 끝 줄, root 손질, 공개 문서 2245행):**

```diff
-- R1 경계(§21.5)는 그대로다. 절 번호(§22·§23)는 DEF-G15-R1 공개 때 root가 정한다(판정 r3 O-3).
+- R1 경계(§21.5)는 그대로다. 절 번호는 DEF-G15-R1(`39a50dee`)이 §22로 먼저 공개되어 23이다(판정 r3 O-3, 판정 r4). 시험 파일 `tests/integration/test_desktop_stop_retry.py`의 docstring·주석이 가리키는 §22와 §22.x(22.2·22.6·22.8·22.9·22.11)는 이 절 §23과 §23.x다. 이 절의 r1·r2 실행은 R1이 없는 tree(`42e23f41` + R3 r4, `dd16430c`)에서 했다. 공개 부모 `0014f646` tree(R1의 건강 thread, TEST-QT-LIFETIME-02의 conftest 포함)에서는 root가 공개 전에 이 절의 시험 모듈과 `test_desktop_independent.py`를 가볍게 돌렸다(Python 3.13.1, 69 passed, `build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`). Python 3.11과 전체 suite의 첫 실행은 이 commit의 CI다.
```

공개 문서 검토 반영(root 배정 docs review r1 §4u, CHANGES_REQUESTED S3 1, DRS-DR-01): 이 꾸러미의 첫 판 뒤에 root가 공개 부모 `0014f646` tree에서 이 모듈과 `tests/integration/test_desktop_independent.py`를 가볍게 돌렸다(`git -c core.autocrlf=false archive 0014f646` + r2 후보 두 파일, Python 3.13.1, 69 passed in 18.86s, `build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`). 그래서 '공개 부모 tree 위의 첫 실행은 이 commit의 CI'라고 적은 첫 판 문장들이 사실이 아니게 되어, 다음 5곳을 정확한 치환으로 고쳤다(첫 판 글이 정확히 한 번, 고친 글이 고친 뒤 정확히 한 번). 사례 문서 E-O3 줄의 최종 모습은 위 E-O3 블록이다. Python 3.11과 전체 suite의 첫 실행이 이 commit의 CI라는 점은 그대로다.

**DR01-1(사례 문서 §23.15 E-O3 줄 끝) 전:**

```text
공개 부모 `0014f646`(R1의 건강 thread, TEST-QT-LIFETIME-02의 conftest 포함) 위의 첫 실행은 이 commit의 CI다.
```

**DR01-1 후:**

```text
공개 부모 `0014f646` tree(R1의 건강 thread, TEST-QT-LIFETIME-02의 conftest 포함)에서는 root가 공개 전에 이 절의 시험 모듈과 `test_desktop_independent.py`를 가볍게 돌렸다(Python 3.13.1, 69 passed, `build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`). Python 3.11과 전체 suite의 첫 실행은 이 commit의 CI다.
```

**DR01-2(머리말 '실행 tree와 부모' 끝) 전:**

```text
L1·L2는 실제 `RecordingService`를 쓰므로 R1의 건강 thread와 함께 도는 것은 이 commit의 CI가 처음이다(구현 보고 §5).
```

**DR01-2 후:**

```text
L1·L2는 실제 `RecordingService`를 쓴다. 작성자·검토자 실행에는 R1이 없었고(구현 보고 §5), R1의 건강 thread가 든 공개 부모 `0014f646` tree(`git -c core.autocrlf=false archive 0014f646` + r2 후보 두 파일, recoryn은 그 tree의 `src`에서 import)에서는 root가 공개 전에 이 모듈과 `tests/integration/test_desktop_independent.py`를 가볍게 돌려 69 passed(18.86초, Python 3.13.1)였다(`build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`).
```

**DR01-3(머리말 '미검증'의 정확 tree 문장) 전:**

```text
R1·TEST-QT-LIFETIME-02가 들어간 tree에서의 이 모듈(특히 L1·L2), desktop을 쓰는 27모듈 전체(HEAVY), 이 정확 tree의 전체 suite·coverage, 공개 bytes 위의 변이 재실행, 바쁜 루프의 SQL·`_gate` 경합 측정, 실장비·배터리는 확인하지 않았다.
```

**DR01-3 후:**

```text
이 정확 tree에서 있는 실행은 root의 로컬 Python 3.13.1 가벼운 실행(이 모듈과 `test_desktop_independent.py`, 69 passed)뿐이고, Python 3.11과 전체 suite·coverage의 첫 실행은 이 commit의 CI다. desktop을 쓰는 27모듈 전체(HEAVY), 공개 bytes 위의 변이 재실행, 바쁜 루프의 SQL·`_gate` 경합 측정, 실장비·배터리는 확인하지 않았다.
```

**DR01-4(commit 메시지의 Not verified 문장) 전:**

```text
Not verified: the module on Python 3.11 and on this exact tree,
which also holds DEF-G15-R1 and other later units; this commit's CI
runs both first. The 27 modules that use the desktop and real
devices were not checked either. The same retry for a user pause is
left to DEF-DESKTOP-PAUSE-ACK.
```

**DR01-4 후:**

```text
Not verified: the module on Python 3.11 (on this exact tree only a
light Python 3.13 run of it and test_desktop_independent.py passed,
69 tests) and the full suite on this tree, both first run in this
commit's CI, the 27 modules that use the desktop, and real devices.
The same retry for a user pause is left to DEF-DESKTOP-PAUSE-ACK.
```

**DR01-5(머리말 '공개 판 사례 문서'의 E-O3 설명) 전:**

```text
이 절의 실행이 R1이 없는 tree였고 공개 부모 위의 첫 실행이 이 commit의 CI라는 것을 적는다.
```

**DR01-5 후:**

```text
이 절의 실행이 R1이 없는 tree였다는 것, 공개 부모 tree에서는 root가 공개 전에 가볍게 돌렸다는 것(Python 3.13.1, 69 passed), Python 3.11과 전체 suite의 첫 실행이 이 commit의 CI라는 것을 적는다.
```

- 부모 대조: 부모 `0014f646`는 main `204a880f`(DEF-G15-R3 -r2) 위 사슬 CI-TIMING-06-FIX -r2 `f04acb9d` → DEF-G15-R1 `39a50dee` → TEST-QT-LIFETIME-02 `1822c692` → GC-P03 `0014f646`의 맨 위다. 그 사이에 merge는 없다. `204a880f..0014f646`에서 이 단위의 네 경로 가운데 바뀐 것은 사례 문서뿐이고, DEF-G15-R1 `39a50dee` 하나가 §22를 순수 덧붙임으로 더했다. `src/recoryn/app/desktop.py`의 부모 blob `7747fd9b`(sha256 `d1a4ffa0`, R3 r4 판)은 `4eea3ec3`·`dd16430c`·`204a880f`부터 부모까지 같고, `impl/candidate.diff`(`ecbc1dd5`)의 index 줄 base `7747fd9`와 그 a쪽 파일과 같다. 그 diff는 부모 `desktop.py`·`dd16430c` 문서·빈 시험 위에 엄격히 적용되어 r1 후보 세 파일을 내고, `impl/r2/r1-to-r2.diff`(`4e67c251`)가 그 위에서 r2 후보의 시험과 문서를 낸다. 그래서 `desktop.py`와 새 시험은 3-way 병합 없이 r2 bytes 그대로 놓인다(`impl/r2/sha256.txt`와 같음). 새 시험 파일과 이 검토 문서는 부모에 없다.
- 부모 대비 줄 수(`git diff --no-index --numstat`, LF로 나눈 difflib 셈과 같음): `src/recoryn/app/desktop.py` +10/−1, `tests/integration/test_desktop_stop_retry.py` +889/−0, `docs/testing/g15-seal-mutex-cases.md` +362/−0. 이 검토 문서는 새 파일이다. 공개 경로는 이 넷이다.
- 실행 tree와 부모: 작성자와 두 검토의 실행은 모두 R1이 없는 tree였다(r1은 `42e23f41` + R3 r4 공개 파일, r2와 두 검토는 `dd16430c`). 공개 부모의 `desktop.py`는 그 기준과 같지만, `dd16430c`와 부모 사이에 `src`와 `tests/conftest.py`의 4경로가 다르다(경로 뒤는 `42e23f41` 위에서 그 경로를 바꾼 단위: `src/recoryn/app/recording.py` DEF-G15-R3 -r2·DEF-G15-R1, `src/recoryn/schema.py` G-P09a a-1, `src/recoryn/storage/library.py` DEF-G15-R1, `tests/conftest.py` TEST-QT-LIFETIME-02). 그 밖에 GC-P03가 CI 설정을 바꿨다. V·R·M 행은 가짜 recording을 쓴다(`RecordingError`만 import). L1·L2는 실제 `RecordingService`를 쓴다. 작성자·검토자 실행에는 R1이 없었고(구현 보고 §5), R1의 건강 thread가 든 공개 부모 `0014f646` tree(`git -c core.autocrlf=false archive 0014f646` + r2 후보 두 파일, recoryn은 그 tree의 `src`에서 import)에서는 root가 공개 전에 이 모듈과 `tests/integration/test_desktop_independent.py`를 가볍게 돌려 69 passed(18.86초, Python 3.13.1)였다(`build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`).
- CI 시간: 새 모듈은 이 PC에서 40 passed 11.70~12.42초다(작성자·검토자의 LF·CRLF·모사 tick 기록 8회). 대부분 R·L 행의 실시간 쉼이다. core job 시간에 주는 영향은 작다(GC-P03가 core job 한도를 150분으로 늘렸다).
- 검토자와 작성자: 제안과 구현 작성자는 pB다. pA는 R3 desktop 정지 재시도 작성자로서 그 코드 위에 오는 이 제안을 보았다. 구현 검토 둘은 root 하위 검토자(작성자 아님)의 것이다. 모두 같은 모델의 비작성자 검토(D06)이고, 어느 검토도 최종 승인이 아니다.
- 미검증: 실제 Python 3.11에서 새 모듈 전체의 첫 실행은 이 정확 commit의 CI다(판정 r4). 이 PC에는 3.11용 hypothesis wheel이 없어, 3.11 근거는 판독(30 tick = 0.46875 ≥ 0.44875), pB의 3.11.15 시계 probe(pytest 없이), 재확인자의 모사 tick 실행뿐이다. 실제 `GetTickCount64` 위상과 floor 모형의 차이도 확인하지 않았다. 이 정확 tree에서 있는 실행은 root의 로컬 Python 3.13.1 가벼운 실행(이 모듈과 `test_desktop_independent.py`, 69 passed)뿐이고, Python 3.11과 전체 suite·coverage의 첫 실행은 이 commit의 CI다. desktop을 쓰는 27모듈 전체(HEAVY), 공개 bytes 위의 변이 재실행, 바쁜 루프의 SQL·`_gate` 경합 측정, 실장비·배터리는 확인하지 않았다. Windows 실장비 검증은 하지 않았다.
- 후속: DEF-DESKTOP-PAUSE-ACK는 사용자 일시정지(`recording.pause`)에도 정지의 진행 기반 `WRITER_ACK_PENDING` 재시도를 공용 helper로 씌우는 별도의 뒤 단위다(`build/def-desktop-pause-ack/decisions-r1.json` A1). 그 구현은 사슬에서 이 단위 뒤(`desktop.py`)이고, 제안이 검토 중이다. 이 commit에는 그 변경이 없다.
- 제안 r1 비작성자 검토(rcy-claude-pa, root 배정 r239, CHANGES_REQUESTED S3 1·S4 2, 검토자가 쓴 파일): `build/def-desktop-retry-spin/review-pa-r1/report.md` SHA256 `888f1ab12487971b7d0eed06baa293c0f4b8c08575a2e0e8aa139bf9888a131b`.
- 제안 r2 비작성자 재확인(rcy-claude-pa, root 배정 r249, ACCEPTABLE S3 0·S4 0, 검토자가 쓴 파일): `build/def-desktop-retry-spin/review-pa-r2/report.md` SHA256 `0d32617e6d2d665596a45932114ded7a561cfee26434aa2ba25f4fe31e5769f8`.
- 구현 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 3, root가 저장한 사본): `build/def-desktop-retry-spin/review-root-r1/report.md` SHA256 `fed2f4c63fe967fc6529820fc13068645c10e3e6271acb9aec0e58f7efd69cd5`.
- 구현 r2 비작성자 재확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본): `build/def-desktop-retry-spin/review-root-r2/report.md` SHA256 `7998e42e70bc1f8699c9c6e4524254dfce9efccb3a4d803b2f895aa95846867e`.
- 제안, 판정, 작성자 기록, 검토자 도구, 후속 판정: `build/def-desktop-retry-spin/proposal.md` `f1c59432160c8dafef098d05c4b6aa3b673144c642eff700df688c09acace64b`, `build/def-desktop-retry-spin/proposal-r2.md` `980335118d6b49ec58848dead8ca24b877506be2bfa3d4a19d7c5e348664bfac`, `build/def-desktop-retry-spin/decision-r1.json` `39c12a4807fa52e81f8b5a271cbaee912fc3596049948aa6538a26858496d7c2`, `build/def-desktop-retry-spin/decision-r2.json` `0ce791125a37df9303d0365da2095b49b3973d9af74369ce40a26c0bb6344e1c`, `build/def-desktop-retry-spin/decision-r3.json` `47d3264c1bec5a0900fb0e8933db0a7ee4fcecdc8ecd1fe468c47f7350070409`, `build/def-desktop-retry-spin/decision-r4.json` `4f8d079901990eafdbaef4e505d85da58073254cbb431ce0dd03409781e9cb94`, `build/def-desktop-retry-spin/impl/report.md` `b891c9e70ff7a6ac9125fdc16a668ed283f2b9bff5cc20ea2cbcb6c063b61e3f`, `build/def-desktop-retry-spin/impl/case-space.md` `6b41460805f4cfd49325823c87b4cef3312003ccc3fb4413c77c395bfca4c632`, `build/def-desktop-retry-spin/impl/seal.txt` `6db937210ac8e00d7477a78fbbb248fdb875414ad9f3d7f28407c22c1d660a3d`, `build/def-desktop-retry-spin/impl/case-space-addenda.md` `5d773e34431c8223614d7e8c996d786b5c3c7f2cf4860bd10e4ae9cf90821ed7`, `build/def-desktop-retry-spin/impl/doc_section22_results.md` `8bbf45d9d84c19f81a7c7e2446baf17a6c808d9726f13ca5da29b1cf48e0a7cc`, `build/def-desktop-retry-spin/impl/candidate.diff` `ecbc1dd5d7a378e2557e39f2991d7ce918295a55b7320cf21dbfbf9c5d3cd34f`, `build/def-desktop-retry-spin/impl/sha256.txt` `4b7d6cd0fc2028a1024c0b6a26360102552a50791314b8daadf39c557ef6766f`, `build/def-desktop-retry-spin/impl/runs/mutants.json` `2b437356fbf751724850ce819593c75078ecd982271095ac6ba657a0e4de5584`, `build/def-desktop-retry-spin/impl/tools/run.py` `c6f9c9f7b9aa3e8c8135049a0f4060cf612385a7a14a6ff2f60d0d46c6b0aef7`, `build/def-desktop-retry-spin/impl/tools/judge.py` `a8ed61c2c7a67b5d295798726bb2010479b50a628920e6b6bfcf1049325f72fc`, `build/def-desktop-retry-spin/impl/mutants/MS-1.json` `3065bbfcb703518de62fa4fba6a7bf0d0d261e8690aa55743952423fb8093403`, `build/def-desktop-retry-spin/impl/mutants/MS-2.json` `a8a54df159ca9eef11f4457739afa20eb5e7ae60aef1019cf0bc800a5f2c19e8`, `build/def-desktop-retry-spin/impl/mutants/MS-3.json` `f77e1b9554e9ceb2ac8c6d7e9e962eec8d93776ce10c21fc6bc9a75f4a0924c9`, `build/def-desktop-retry-spin/impl/mutants/MS-4.json` `1c16cdcc31ed79e167c8730f3b957bec986b72679194353d2d09d1e93a095397`, `build/def-desktop-retry-spin/impl/mutants/MS-5.json` `f6edb0adcd50101c4436dfadaf65361655036594b1d8181f58ac694afa937662`, `build/def-desktop-retry-spin/impl/mutants/MS-6.json` `da86675ec611ea1e5fd952bcc8583185c8312d01b174de69484c956c168cfa74`, `build/def-desktop-retry-spin/impl/mutants/MS-7.json` `b1bd8ca8b566085277f79eb8167b54b117597b618ce0054612b6969b16180697`, `build/def-desktop-retry-spin/impl/mutants/MS-8.json` `f277c8b63b4b80508c50e0fd79fea502f6f510ac37b96e2f7d6b010896597855`, `build/def-desktop-retry-spin/impl/mutants/MS-9.json` `a76c224304154717b4130b79162f9ae5391c39096a5f0b1121a1648715326c68`, `build/def-desktop-retry-spin/impl/r2/report.md` `ff524101319c2f3621363bf0faaf4ce0baa13287143be506f763589bf1f3cc24`, `build/def-desktop-retry-spin/impl/r2/case-space-addenda.md` `104a92116fd5a64d7280599381dac98c3255ea3b791dce7d65f1fbeb30b5aeb7`, `build/def-desktop-retry-spin/impl/r2/doc_section22_results.md` `cb6eaf00a214409f349f87b6a294281e9ab73796327ee2a0730ad4f3168077e9`, `build/def-desktop-retry-spin/impl/r2/r1-to-r2.diff` `4e67c251714cf38c4e7914a10a8a7a34edd83cf80de7d11e8c94bc4c255ec20b`, `build/def-desktop-retry-spin/impl/r2/sha256.txt` `78a040172d1df2e3ce31d02cf1aa8acb6fbe96753693f437931406094485cc1d`, `build/def-desktop-retry-spin/impl/r2/tools/run.py` `c17c80b94430c83a70f00e1d17f9c03ff03f5eaba3971d1245bac991bcb13f99`, `build/def-desktop-retry-spin/impl/r2/tools/probe_clock.py` `fef811059a3396e3f386bb4f8c316363d4636d6df781a0454cba63a103ba4df8`, `build/def-desktop-retry-spin/impl/r2/runs/probe/probe-cp311.json` `1bb329588d274e322e6f615fa8019dfc02b5e13cfbe2334b46f7dce607ae3067`, `build/def-desktop-retry-spin/impl/r2/runs/probe/probe-cp313.json` `c0a8a454b64659b5abbf1ac839c5553002d443ffda82409561beb0e9c96ace48`, `build/def-desktop-retry-spin/impl/r2/runs/static.txt` `aa8e052fa5b4a51efbaf8edb4592606bb8ab21409001a395ca479b446c8aaf59`, `build/def-desktop-retry-spin/review-root-r1/tools/boot.py` `ed70fdcbab95eea0a271774202f2843883ae2c2f0e4fdec9f560a297ac3b7b05`, `build/def-desktop-retry-spin/review-root-r1/tools/count.py` `d1dfcab534fa722fe98c7d8a45b03babbd6dc78e205653f3d7e632b40fdf5abb`, `build/def-desktop-retry-spin/review-root-r2/tools/boot.py` `d8fc17a3ac878d5105430e8c65e85e0d41fb0fb44d1b7ab41a20a151e5ec2bce`, `build/def-desktop-retry-spin/review-root-r2/tools/model.py` `4a76c63974a36e2ff3ef9f5ae6c51b9edc1c1e54760549e9dacce8c4964a7962`, `build/def-desktop-retry-spin/review-root-r2/tools/mutant-MX-short.json` `28ba166440a639a2b812fa8b10cb44a1280f410ef153109280dac7f2d92930e4`, `build/def-desktop-pause-ack/decisions-r1.json` `10f34f896827c11967175b75cf2d31b2c2817ccfa5342d9719f64cb27226e50f`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/desktop.py `03f946a8044580b7ddee397a48f8ea9dd9c1a4c7466bdbeb1582d3b9101bd395`
  - tests/integration/test_desktop_stop_retry.py `c9095f56c21d5233be2acf16beaef2f3b69853500ce43e50162ead07fd5a1a54`
  - docs/testing/g15-seal-mutex-cases.md `749d5dd8207f34fd432d03e3d2b2c6a414de9ffbf0df798a8cde54df1aa8d164`

## 제안 r1 비작성자 검토(rcy-claude-pa, root 배정 r239, CHANGES_REQUESTED S3 1·S4 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 · S1 0 · S2 0 · S3 1 · S4 2. DEF-DESKTOP-RETRY-SPIN 제안 비작성자 검토 R1(rcy-claude-pa, R3 desktop 정지 재시도 작성자, root 배정 r239, 작성 pB). 자기 최종 승인 아님.
- **판독과 권고는 맞다:**
  - 제품 경로의 시도마다 `_join_workers(5.0)`가 쉼 역할을 한다. 바쁜 루프는 즉시 `WRITER_ACK_PENDING`일 때만 열린다.
  - 안 B(최소 시도 간격 0.5 s, `_stop_cancel.wait`)는 제품 경로 시점을 바꾸지 않는다.
  - 취소는 즉시 깬다.
  - 녹음 저장 경로·손실 영향이 없다.
  - 기준 파일은 R3 r4 `desktop.py` `d1a4ffa0`이다.
  - R3 실행 기록이 시도당 5.0 s를 실측으로 받친다.
- **고칠 것은 경우의 수 초안 하나(PA-01, S3)다.** 안 B의 핵심인 "남은 시간만큼" 쉼을 고정하는 행이 없다. 그래서 "늘 0.5 s 더 쉼"이 아닌 다른 잘못된 산술(예: 짧은 시도 뒤 고정 0.5 s)이 11행을 통과한다. 선언한 (F × E) 쌍 덮기도 행과 맞지 않는다.

# DEF-DESKTOP-RETRY-SPIN 제안 검토 R1(pA)

## 0. 대상과 방법

| 항목 | 값 |
|---|---|
| 대상 | `build/def-desktop-retry-spin/proposal.md` `f1c59432160c8daf`(배정 값과 같음) |
| 근거 | R3 p9 확인 `build/def-g15-r3/review-p9-r1/report.md` `5831a56f` S3-2, 판정 `decisions-r8.json` S3-2 |
| 판독 기준 | R3 r4 후보 `build/def-g15-r3/r4/candidate/`: `desktop.py` `d1a4ffa085a2c73c`, `recording.py` `27a28993f3e041e6`. 시험 판독은 `c8b9833` `tests/`와 r4 `test_seal_backpressure.py` |
| 실측 근거(새 실행 없음) | R3 r3·r4 실행 로그의 `R3-MEASURE R3F-3*` 줄(최종 bytes, 각 4회) |
| 실행 | 없음(배정: 제안 판독. 기존 로그 읽기와 `git grep`만) |

## 1. 지정 항목

### 1.1 판독: 제품 경로의 5 s join이 쉼인가 — **맞다**

- **desktop 루프(`desktop.py:357-398`):** 제안 §1.1과 같다.
  - `_close_sources()`(`:305-322`, `STOPPING`, `source.stop`, `sources_released()`) 뒤에 루프가 돈다.
  - `recording.stop(health_extra=extra)`는 timeout을 넘기지 않으므로 기본 5.0이다.
  - `WRITER_ACK_PENDING`이면 `_registered`(`:87-91`)로 진행을 보고, 취소·창·상한 검사 뒤 **쉼 없이** 다시 부른다.
  - 취소(`:83-85`)는 실패한 시도 뒤의 검사에서만 본다.
- **`WRITER_ACK_PENDING` 발생처(R3 `recording.py`):** 두 곳뿐이다.
  - `_join_workers`(`:1268-1276`): deadline을 호출마다 새로 잡고 writer·sealer를 남은 시간으로 join한다.
  - `_flush_control_health`(`:1278-1281`): stop 경로의 두 호출이 모두 예외를 삼키거나(`_drain`의 `try`, PAUSED 갈래 `except Exception: self._defer_health(error)`, `:1455-1459`), join 성공 뒤에만 불린다. 그래서 stop 밖으로 즉시 나오지 않는다.
  - `src`의 다른 출현은 `ui/tasks.py` code 목록뿐이다(`git grep`, `c8b9833`).
- **재시도 시도마다 `_drain`을 다시 지난다:**
  - 첫 시도가 `_join_workers`에서 던지면 `PAUSED`·`FINALIZING` 전이가 없어 상태는 RECORDING 그대로다.
  - 그래서 다음 `stop()`도 `_capture_session(quiesce)` 또는 `_drain(5.0)` → `_join_workers(5.0)`를 지난다(`:1433-1452` 판독).
- **실측(R3 최종 bytes, 실제 `RecordingService`):**

| 행 | 시도 | 정지 시간 | 실패한 시도당 |
|---|---|---|---|
| R3F-3b(창 8 s, 진행 없음) | 3, 4회 모두 | 15.031~15.041 s | **5.01 s** |
| R3F-3d(시도 중 취소) | 1 | 5.004~5.016 s | 5.0 s, `cancel_to_end_s` 3.00~3.02 |
| R3F-3e(다른 writer가 D를 6 s 쥠) | 2(성공) | 7.89~9.12 s | 첫 실패 5 s + 성공 시도 2.9~4.1 s |
| R3F-3(가득 찬 backlog) | 3~4(성공) | 23.4~36.8 s | — |

- **즉시 실패는 시험 가짜에만 있다:**
  - desktop 재시도를 타며 `WRITER_ACK_PENDING`을 내는 시험 가짜는 `test_capture_start_ui.py`의 ACK-03(`:308·313`)과 WINDOW-03(`:447`)뿐이다. 둘 다 R3 r4에서 창 0이다.
  - `test_track_health.py:1018`은 `RecordingService.pause`를 직접 부르는 가짜라 desktop 재시도와 무관하다.

### 1.2 안 B가 제품 경로 시점을 바꾸지 않는가 — **바꾸지 않는다**

- **산술:**
  - 시도 시작을 `t0`라 하면 `remaining = MIN − (now − t0)`이고, 0보다 클 때만 기다린다.
  - 실패한 제품 시도는 ≥ 5.0 s(위 표)이고, 성공 시도도 ≥ 2.9 s다. 그래서 `remaining < 0`이라 쉼이 0회다. 검사식과 그 순서도 같다.
- **R3 행별 확인(판독):**
  - R3F-3b의 시도 3회와 15 s, R3F-3d의 취소 뒤 3 s, R3F-3e의 2회는 모두 시도가 0.5 s를 넘으므로 그대로다.
  - R3 시험은 `_stop_clock`을 바꾸지 않는다(`git grep`). 그래서 제안 §3이 걱정한 "가짜 시계 대 실제 `Event.wait`" 어긋남은 지금 없다.
- **창 0 행(ACK-03·WINDOW-03):** 제안 §3 "순서"대로 포기 검사가 쉼보다 먼저면 첫 실패에서 바로 끝난다. 지금의 0.16 s·0.87 s가 그대로다(R3 r4 `r4-ackwin-*`).

### 1.3 취소 즉시성 — **맞다(쉼 중 즉시, 시도 중은 지금과 같음)**

- **쉼 중:** `Event.wait(remaining)`은 `cancel_stop_retry()`의 `set()`에 바로 깬다. 깬 뒤 다시 던지면 `_ack_pending = True` 경로가 같다.
- **시도 중:** 지금처럼 그 시도(제품은 ≤ 5 s join)가 끝난 뒤 검사에서 끝난다. R3F-3d 실측 3 s가 그대로다.
- **BASE 대비:** BASE의 즉시 실패 바쁜 루프도 다음 검사에서 거의 바로 끝난다. 그러니 취소 지연은 나빠지지 않는다.

### 1.4 녹음 저장 경로·손실 — **영향 없음**

- **녹음은 이미 닫혀 있다:** 루프는 `_close_sources()` 뒤에 돈다. `sources_released()` 뒤라 새 입력이 없다.
- **쉼 동안 잡는 잠금이 없다:** 쉼은 desktop `_lock` 밖이다. 루프 전체가 `with self._lock` 밖이다(`:362-366`·`:389-392`만 짧게 잡음). writer·sealer는 쉼과 무관하게 계속한다.
- **일찍 포기하지 않는다:** 포기 검사는 실패한 시도 뒤에만 돈다. 즉시 실패 경로에서만 최대 MIN만큼 늦게 포기할 수 있다(제안 §4와 같음).
- **포기해도 R3와 같다:** `ack_pending`, "종료 확인 대기 · 일부 원본 보존", 원본 보존, 뒤의 close·회복 경로가 같다.
- **불변식(STT·LLM과 독립)과 닿는 경로가 없다.**

### 1.5 바뀔 파일 — **맞다**

- `src/recoryn/app/desktop.py`는 R3 r4 판 `d1a4ffa0` 위다. R3 r4는 판정 r9로 받아들여졌다. 제안 머리말의 "재확인 p9 진행 중"은 이제 낡은 표현이다(O-2).
- DEF-G15-R1 후보는 `recording.py`만 바꾼다.
- 사례 문서는 R3 r4가 §21을 단 판(`1e4f40e5`) 뒤 §22 덧붙임이다.
- 새 시험 파일은 겹침이 없다.

### 1.6 R3 변경과의 상호작용 — **충돌 없음, 관찰 하나**

- **진행 판정:** `_registered`(`health_snapshot()["storage_backlog"]["registered"]`)의 읽기 횟수가 줄 뿐, 진행 정의와 65 s 창 뜻은 같다.
  - 즉시 실패 경로에서는 진행 감지가 최대 0.5 s 늦는다. 창이 65 s라 의미 차이는 없다.
- **정지 마감 알림:** desktop이 `note_stop_retry(started + CAP)`로 넘기는 마감은 R3 `_Backlog.stop_deadline`(`recording.py:108·218-219`)으로 가서 snapshot의 `stop_retry_left_s`(`:235-237`, status `:132`)가 된다.
  - B는 마감 값을 바꾸지 않는다.
  - 즉시 실패 경로에서만 마지막 쉼 때문에 `stop_retry_left_s` = 0인 채 최대 0.5 s 더 시도할 수 있다(O-1).
- **R3 시험과 변이:**
  - R3F-3 계열은 위 §1.2대로 그대로다.
  - R3 변이 MF4~MF9(desktop 대상)는 B 뒤에도 같은 행에서 죽을 것으로 판독한다. 시도가 길어 쉼 갈래를 타지 않기 때문이다. 제안 §6.5의 재실행 계획이 이를 실행으로 확인한다.
- **H2-UI(뒤 단위)가 쓸 `cancel_stop_retry`:** 쉼 중에도 즉시 깨므로 그 단위의 "취소 버튼" 반응이 좋아진다(부수 이득).

## 2. 발견

### PA-01 (S3) — 안 B의 "남은 시간" 산술을 고정하는 행이 없고, (F × E) 쌍 덮기가 행과 맞지 않는다

- **사실 1(산술):**
  - 11행의 시도 길이는 둘뿐이다: 즉시(f2, ≈ 0 s)와 1 s 막힘(f1).
  - 즉시면 B의 쉼은 늘 MIN이고, 1 s면 늘 0이다.
  - 그래서 다음 잘못된 구현이 모든 행을 통과한다: **"시도가 MIN보다 짧으면 MIN을 통째로 쉼"**(`if now − t0 < MIN: wait(MIN)`, 남은 시간이 아님). 이 구현은 0.2 s 시도 뒤 0.5 s를 더 쉬어 시도 간격이 0.7 s가 된다. B는 0.5 s다.
  - MS-4(늘 MIN)는 S-02가 잡지만, 이 갈래는 잡지 못한다.
- **사실 2(쌍):**
  - §6.2는 "(F × E) 성립 쌍 전부"를 덮기 기준으로 적었다.
  - 행에는 다음 성립 쌍이 없다:
    - f1·e1: 느린 시도 뒤 성공. 제품에서 가장 흔한 모양이고 R3F-3e·3의 모양이다.
    - f1·e3: 느린 시도로 상한 만료
    - f3·e2·e3·e4: 섞인 실패에서 창·상한·쉼 중 취소
  - 쌍 대응표는 "봉인본에 둔다"로 미뤄져 있어 확인할 수 없다.
- **고칠 것(제안):**
  - 행 추가 S-12(f4: 시도가 0.2 s 막힘, p0, W 1.5 s)
    - 기대: 이웃 시도 **시작** 간격 ∈ [0.5, 0.6] s, 시도 수 ∈ [3, 4]
    - 새 변이 MS-7("짧으면 MIN을 통째로")은 간격 0.7 s로 죽는다.
  - 행 추가 S-13(f1·e1: 1 s 막힘 2회 뒤 성공)
    - 기대: 시도 3회, 경과 ∈ [2.0, 2.4] s, 쉼 0회(BASE와 같음)
    - MS-4가 여기서도 죽는다.
  - (F × E)·(W × F) 쌍 대응표를 제안이나 봉인 전 문서에 둔다. 성립하지 않는 쌍(예: f1·e4는 쉼이 없음)은 이유를 단다.

### PA-02 (S4) — 벽시계 상한 몇 개가 CI에서 빡빡하다

- **S-07:** "지연 ≤ 1.1 s"는 1 s 막힌 시도 위에 0.1 s 여유뿐이다. 3.11·Windows CI의 스케줄 흔들림에 걸릴 수 있다. 이 저장소는 벽시계 판정 때문에 흔들린 행을 이미 겪었다(R3 부록 r7 H2-6).
- **S-03 상한 2.0 s(실제 ≈ 1.5 s):** 같은 종류다.
- **제안:**
  - 판정은 사건 기준으로 한다: 가짜가 적은 시도 시작 시각의 간격, 시도 끝 대비 정지 끝(≤ 0.1 s), 시도 수.
  - 벽시계 상한은 넉넉히(예: 3배) 두거나 기록만 한다.
  - CPU(`thread_time`, Windows 분해능 약 15.6 ms) 상한 0.2 s는 여유가 충분하다.

### PA-03 (S4) — 쉼 중 취소 행의 결과 단언을 행에 적는다

- §6.3은 결과 oracle(`RecordingError` args, `ack_pending`, `note_stop_retry` 순서)을 일반으로 적었다. 그러나 S-06의 기대 칸은 "0.1 s 안 · 그 뒤 시도 0회"뿐이다.
- 쉼 중 취소에서 `break`·`return`처럼 다시 던지지 않는 변이는 결과 단언으로만 가려진다(MS-6는 "한 번 더 시도"만 겨눔).
- S-06 칸에 다음을 손 literal로 적기를 권한다: `WRITER_ACK_PENDING`, `ack_pending` 참, `note_stop_retry` 기록 `[started + CAP, None]`.

## 3. 관찰(차단 아님)

- **O-1:** 즉시 실패 경로에서 마지막 쉼 때문에 `stop_retry_left_s`가 0인 채 최대 MIN(0.5 s) 더 시도할 수 있다. 상태 줄은 정수 초 올림이라 사용자가 볼 차이는 거의 없다. 사례 문서 §22에 한 줄 적으면 충분하다.
- **O-2:** 제안 머리말의 판독 기준 "R3 r4(재확인 p9 진행 중)"는 판정 r9로 받아들여졌다. 공개 순서 판단(R3 공개 뒤)에는 영향이 없다.
- **O-3:** 권고 값 0.5 s는 제품 경로(≥ 2.9 s 시도)와 충분히 떨어져 있다. 0.25 s여도 §1.2 결론은 같다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, 실행 0
- 읽기: 제안, R3 r4 후보, `c8b9833` 시험·제품, R3 실행 로그
- 쓰기는 이 보고서뿐이다. 미추적 보류 4건은 그대로다.

## 제안 r2 비작성자 재확인(rcy-claude-pa, root 배정 r249, ACCEPTABLE S3 0·S4 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 · S1 0 · S2 0 · S3 0 · S4 0. DEF-DESKTOP-RETRY-SPIN 제안 r2 재확인(rcy-claude-pa, R1 검토자, root 배정 r249, 작성 pB). 자기 최종 승인 아님.
- **PA-01(S3)은 닫혔다.** "남은 시간만큼만 쉼"을 세 층으로 고정했다.
  - 가상 시간 V 행: f4 = 0.25 s, 경계 V25
  - 실시간 R02: 부하와 무관한 사건 부등식
  - 독립 모델 M01
  - 새 변이 MS-7("짧으면 MIN을 통째로")이 V12와 R02에서 죽는다.
  - (F × E) 23쌍과 (W × F) 12쌍을 모두 행 ID로 대응시켰다. 성립하지 않는 f1·e4는 이유를 달았다.
- **PA-02(S4)는 닫혔다.** 벽시계 상한은 R04 하나만 남았고, 여유가 1.7 s다. 나머지는 하한·사건 순서·CPU 단언이거나 기록만이다.
- **PA-03(S4)는 닫혔다.** 쉼 중 취소 행 넷(V04·V15·V21·R04)에 결과 literal을 적었고, 변이 MS-8(`break`)이 그것으로 죽는다.
- **검산:** 계약 §2.1 산술로 V 32행의 시작·쉼·끝을 내가 따로 손으로 계산했다. 모두 일치했다. 분모(864 − 236 = 628)와 변이 차이(MS-2·4·5·6·7·8·9)도 일치했다.

# DEF-DESKTOP-RETRY-SPIN 제안 r2 재확인(pA)

## 0. 대상

| 항목 | sha256 앞 16 |
|---|---|
| 제안 r2 `proposal-r2.md` | `980335118d6b49ec`(배정 값과 같음) |
| 근거 | 내 R1 `review-pa-r1/report.md` `888f1ab12487971b`, 판정 `decision-r1.json` |
| 기준 desktop | R3 r4 `d1a4ffa0`(판정 r9 수락) |
| 실행 | 없음(손 검산만, 파일 쓰기는 이 보고서뿐) |

## 1. R1 지적별 확인

### PA-01(S3) — 닫힘

**1) 산술 고정.**
- **계약 §2.1:** `attempt = _stop_clock()`을 시도마다 읽는다. `remaining = MIN − (now − attempt)`이고, `remaining > 0`(엄격)일 때만 `_stop_cancel.wait(remaining)`을 부른다. 포기 검사는 쉼보다 앞이다.
  - R1이 요청한 "짧은 시도 → 0.5 − 경과, 긴 시도 → 쉼 없음"이 문장과 코드로 정확하다.
- **V 행(가상 시계, `==`):** 다음 값을 내가 §2.1대로 따로 계산했다. 모두 표와 같다.

  | 행 | 시도 시작 | 쉼 | 끝 |
  |---|---|---|---|
  | V12(f4·e1) | 0, 0.5, 1.0 | 0.25 ×2 | 성공 1.25 |
  | V13(W 1.75) | 0, 0.5, 1.0, 1.5 | 0.25 ×3 | ACK 1.75 |
  | V14(CAP 1.25, p2) | 0, 0.5, 1.0 | 0.25 ×2 | ACK 1.25(상한 `>=` 경계) |
  | V15(둘째 쉼 +0.125 취소) | 0, 0.5 | 0.25, 0.25(참) | ACK 0.875 |
  | V18(섞임 0·0.25·1) | 0, 0.5, 1.0, 2.0 | 0.5, 0.25 | 성공 2.0 |
  | V19(W 3.5) | 0, 0.5, 1, 2, 2.5, 3 | 0.5, 0.25, 0.5, 0.25 | ACK 4.0 |
  | V20(CAP 2.5) | 0, 0.5, 1, 2, 2.5 | 0.5, 0.25, 0.5 | ACK 2.75 |
  | V21(셋째 쉼 +0.125 취소) | 0, 0.5, 1, 2 | 0.5, 0.25, 0.5(참) | ACK 2.125 |
  | V24(셋째 실패 뒤 진행, W 2.0) | 7회(0~3.0) | 0.5 ×6 | ACK 3.0 |
  | V25(d = 0.5, 0.4375, 0.5625) | 0, 0.5, 1.0, 1.5625 | **0.0625 하나** | 성공 1.5625 |
  | V29(CAP 1.25, 즉시) | 0, 0.5, 1.0, 1.5 | 0.5 ×3 | ACK 1.5(넘침 0.25) |

  - V01~V11·V26·V28도 같은 방식으로 맞다. 예: V02 131회·쉼 130, V03 241회·쉼 240, V08 ACK 3.0, V09 ACK 4.0, V26 MIN 0이면 쉼 없음, V28 W 0이면 첫 실패에서 끝.
  - dyadic 값이라 `==` 비교에 부동소수 오차가 없다.
- **R02(실시간):**
  - 단언 `τ_k ≤ MIN − (가짜 끝_k − 가짜 시작_k) + 1e-6`은 부하와 무관하다. desktop의 `attempt`는 가짜 시작 전에, `now`는 가짜 끝 뒤에 같은 단조 시계로 읽기 때문이다.
  - MS-7(τ = 0.5)은 가짜 0.2 s 시도에서 상한 0.3을 넘어 늘 죽는다.
- **M01:** 계약 문장으로 쓴 시뮬레이터와 실제 `DesktopRecorder`를 400 예(derandomize)에서 `==`로 비교한다. 보조 불변식은 다음 둘이다. 이 둘이 "남은 시간만큼"의 정의다.
  - `시작_{k+1} − 시작_k = max(d_k, MIN)`
  - 쉼 인자 = `MIN − d_k`

**2) 쌍 덮기.**
- (F × E)는 4 × 6 = 24칸이고, 성립하지 않는 f1·e4 하나를 빼 23쌍이다. 표 1이 모두 V·R 행 ID로 채운다.
  - f1·e4의 이유: d ≥ MIN이면 `remaining ≤ 0`이라 쉼이 없고, "쉼 중 취소"가 없다. X1과 같다.
- (W × F)는 3 × 4 = 12쌍을 표 2가 모두 채운다. w0 넷은 V28a~d의 parametrize다.
- 표 3: 나머지 축 값(p0·p1·p2, m 0.5·3.0·m0, C stop·close, d·창·상한 경계, 넘침)이 모두 행을 가진다.
- R1이 짚은 빠진 쌍이 모두 들어왔다.
  - f1·e1: 제품 모양, V07 + R03(쉼 호출 0회)
  - f1·e3: V09
  - f3·e2·e3·e4: V19·V20·V21
- **분모:** Ω = 4 × 3 × 6 × 3 × 2 × 2 = 864다. 제외 규칙을 첫 규칙 기준으로 셌다.
  - X1 108: e4 144칸 중 (f2·f3·f4) × m × (w65·ws) 36칸을 뺀 값
  - X2 96
  - X3 32
  - 합 236이라 628이다. 문서 값과 같다.

### PA-02(S4) — 닫힘

- §5.8 표가 R 행 단언을 방향별로 나눈다.
  - 하한: 경과 ≥ 창, 이웃 간격 ≥ MIN − 0.02
  - 사건 순서 상한: R02 τ
  - CPU 상한: R01 `thread_time` ≤ 0.2 s
  - 벽시계 상한: R04 취소 → 끝 ≤ 1.0 s 하나
- R04는 M을 3.0으로 둔다. Timer가 2.7 s까지 늦어도 같은 쉼 안에서 취소되고, MS-3(`time.sleep`)은 지연이 2.7 s 이상이다. 상한과 1.7 s 넘게 떨어져 부하에 흔들리지 않는다.
- r1의 S-03 ≤ 2.0 s와 S-07 ≤ 1.1 s는 없앴다. 같은 판별은 V03·V10의 정확 literal로 옮겼다(R05는 지연을 기록만 함).

### PA-03(S4) — 닫힘

- V04·V15·V21의 끝 칸에 다음이 손 literal로 있다: `ACK 시각`, `ack_pending 참`, `note [120.0, None]`, `취소 뒤 시도 0`.
- R04에도 같은 결과 literal이 있다: `RecordingError` args `("WRITER_ACK_PENDING",)`, `ack_pending` 참, `note_stop_retry` 기록 `[x, None]`의 범위 `t_call + CAP ≤ x ≤ 가짜 시작_1 + CAP`.
- **MS-8(`raise` 대신 `break`) 확인(판독):** 루프를 정상으로 빠져나가 `finally`가 돈다. 그 뒤 `_control_mode = "ENDED"`·`_ack_pending = False`를 세우고, `result.get`에서 `UnboundLocalError`가 난다. 그래서 literal(ack_pending 참)과 예외형에서 죽는다. 문서 §5.9와 같다.

## 2. 변이 대응 검산(V 행 기준)

| 변이 | 지정 행 | 내가 계산한 차이 | 문서 |
|---|---|---|---|
| MS-2 쉼을 검사 앞으로 | V28b / V02 | W 0인데 쉼 `[0.5]` / 쉼 131 | 같음 |
| MS-4 늘 MIN | V07 | 쉼 `[0.5, 0.5]`, 성공 4.0 | 같음(쉼 목록) |
| MS-5 `started`부터 | V18 | 시작 `[0, 0.5, 0.75, 1.75]` | 같음 |
| MS-6 쉼 중 취소에 한 번 더 | V04 | 1.125에 넷째 시작 → `ScriptEnd` 또는 시도 추가 | 같음 |
| MS-7 짧으면 MIN 통째 | V12 | 쉼 `[0.5, 0.5]`, 시작 0, 0.75, 1.5 | 같음 |
| MS-9 `>= 0` | V25 | 쉼 `[0.0, 0.0625]` | 같음 |

- MS-9는 효과가 `wait(0)`이라 거의 동치다. 문서도 봉인 때 root가 지정에서 뺄 수 있다고 적었다. 계약 문구(`> 0`)를 고정하는 값이 있어 남겨도 된다.

## 3. 관찰(차단 아님)

- **O-1:** R02의 "쉼 기록 ≥ 1"은 존재 하한이다. 모든 시도의 desktop 측정 경과가 부하로 0.5 s를 넘으면(0.2 s 막힘 + 0.3 s 이상 지연이 매번) 실패할 수 있다.
  - 확률은 낮다. 문서 §6의 봉인 전 probe(간격 최소값 기록)에서 가짜 막힘을 0.1 s로 줄일지 함께 보면 된다.
- **O-2:** M01 모델과 V literal은 같은 작성자가 같은 계약 문장에서 만든다. 이번 재확인에서 V 32행을 따로 손 계산해 일치했으므로, 봉인 때 그 사실(독립 검산)을 함께 적으면 좋다.
- **O-3:** 머리말 표의 판정 해시 `39c12a48…`는 `decision-r1.json`의 실제 sha256(`39c12a4807fa52e8`)과 같다(확인함).

## 4. 운영

- 하위 에이전트 0(이 재확인), Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, 실행 0
- 쓰기는 이 보고서뿐이다. 미추적 보류 4건은 그대로다.
- V-REMAINING-SURVEY는 이 재확인 동안 멈췄다. 그 조사의 하위 에이전트 둘은 따로 돌고 있다.

## 구현 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 3, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§2 판독 서술은 요지만 옮겼다. 실행 기록은 같은 폴더의 `runs/new-lf`, `runs/bp-lf`, 도구는 `tools/boot.py`, `tools/count.py`다. root 판정은 `build/def-desktop-retry-spin/decision-r3.json`이다.

# DEF-DESKTOP-RETRY-SPIN 구현 비작성자 검토 r1(D06, 작성 rcy-claude-pb, 최종 승인 아님)

## 0. 기준

- impl/sha256.txt 21개 항목 OK. R3 공개 commit 4eea3ec3과 06-FIX dd16430c의 `desktop.py`는 둘 다 `d1a4ffa0`이고 dd16430c는 `desktop.py`를 건드리지 않는다. dd16430c의 R3 파일은 pB 실행 tree 값과 같고 isolation만 06-FIX `3625497a`(새 모듈·backpressure 판정과 무관).

## 1. 제품 diff(`desktop.py` `03f946a8`)

- AST 차이 세 곳 + docstring: `STOP_RETRY_MIN_INTERVAL = 0.5`, 루프 첫 줄 `attempt = _stop_clock()`, 포기 검사 뒤 `remaining = ...; if remaining > 0 and self._stop_cancel.wait(remaining): raise`.
- 단조 시계(`time.monotonic`), `remaining > 0` 단락 가드(0 이하에서 wait 호출 없음), 취소 즉시 깨움(R04 지연 0.0001 s), 쉼은 desktop `_lock` 밖, 제품 경로(시도당 `_join_workers(5.0)`)는 쉼 호출 0회, 65/120 창 포기 검사가 쉼보다 먼저, R3 창 0 시험은 쉼 전에 포기, 저장·AI 경로 바뀐 줄 없음(L1·L2가 트랙별 PCM과 payload를 bytes로 비교).

## 2. 시험(`tests/integration/test_desktop_stop_retry.py` `cab4444c`)

- V 32행 literal을 계약 §2.1 산술로 따로 계산해 모두 일치. (F × E) 23쌍이 행과 맞다. 변이 9/9 KILLED(junit 메시지, mutated_sha 재현). 기존 desktop·seal 시험은 bytes 그대로. BASE 28 failed · 12 passed, PASS 집합이 봉인 BASE 열과 같다.

## 3. 사례 문서(`g15-seal-mutex-cases.md` `6b7f919e`)

- dd16430c 판 `1e4f40e5`가 정확한 접두, 덧붙임은 `"\n"` + 봉인본 `6b414608` + 결과 절 bytes. 분모 Ω 864, X1 108 / X2 96 / X3 32, |F| 628(아래 RS-1).

## 4. 재실행(dd16430c + 후보 3파일, import 출처 단언 통과)

| 항목 | 결과 |
|---|---|
| 새 모듈 LF | 40 passed in 12.15 s(R01 최소 간격 0.5076, R02 τ 0.2865/0.3/0.2979, R04 0.0001 s, L1 간격 ≥ 0.5105) |
| test_seal_backpressure.py LF | 32 passed in 532 s(R3F 수치가 pB·R3 기록과 같음) |
| 새 모듈 CRLF | 돌리지 않음(commit 4.63~5.47 GB가 4분 넘게 지속, 15분 한도). CRLF 근거는 pB `runs/cand-crlf` 40 passed뿐 |

## 5. 지적

- **RS-1(S3):** (W × F)의 w0·f3 칸은 만들 수 없다(W = 0이면 첫 실패에서 포기, 실패 시도는 하나). V28c는 V28b와 동작이 같다. |F| 628에 성립하지 않는 칸 36개가 들어 있어 592가 맞다. 추록과 §22.14 한 줄로 고친다.
- **RS-2(S3):** §22.14와 보고 §4의 메모리 범위가 실행 기록(`runs/*/meta.json`)과 다르다(예: commit 6.3~8.1 → 6.07~9.03 GB). 6 GB 규칙은 지켜졌다. 공개 전에 고친다.
- **RS-3(S3, 판독·미측정):** CPython 3.12까지 Windows `time.monotonic()`은 15.625 ms 단위로 양자화된다(3.13부터 QPC). 3.11 CI에서는 측정 간격 최저가 31τ = 0.484, 이른 깨움이 겹치면 30τ = 0.469로 하한 0.48에서 실패할 수 있다(R01, R02, L1). 하한을 `MIN − 0.02 − 2 × time.get_clock_info("monotonic").resolution`처럼 해상도에 맞추거나 3.11 CI 첫 실행으로 확인한다.
- 관찰: O-1 R02의 순번 짝짓기는 부하에 약하다(SpyEvent entered 시각으로 짝지으면 없어짐, RS-3과 함께). O-2 M01 cell()의 m0 분류. O-3 DEF-G15-R1도 같은 문서에 "## 21."을 덧붙인다(R3가 이미 §21을 씀, 순서·번호는 root). O-4 공개 기준 dd16430c에서도 LF 통과.

## 6. 운영

- 한 번에 하나, 시작 전 RAM·commit ≥ 6 GB. 시험 약 9분, 대기 포함 약 15분. 쓰기는 이 폴더뿐, scratchpad·/tmp 0, Git 쓰기 0.

## 구현 r2 비작성자 재확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(r1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §1.2 판독과 §4 AST 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`(new-lf, new-crlf, tick-lf, mx-real, mx-tick)와 `tools/`(boot.py, model.py, mutant-MX-short.json)다. root 판정은 `build/def-desktop-retry-spin/decision-r4.json`이다.

# DEF-DESKTOP-RETRY-SPIN r2 재확인(D06 비작성자, 작성 rcy-claude-pb, 최종 승인 아님)

## 0. 입력

- impl/r2/ 전체(r2/sha256.txt 11개 OK), 판정 decision-r3.json, 기준 dd16430c(desktop.py `d1a4ffa0`, 사례 문서 `1e4f40e5`). pB가 쓴 3.11.15는 2026-07-31 설치본(이번 다운로드 아님).

## 1. RS-3 — 닫힘

- `GAP_FLOOR = 0.5 − 0.02 − 2 × time.get_clock_info("monotonic").resolution`: 3.13 0.4799998, 3.11 0.44875. R01·R02·L1의 `>= 0.48`이 `>= GAP_FLOOR`로 바뀌었다.
- 양자화 판독: 이른 깨움 + 호출 비용이 1 tick 미만이면 측정 간격 ≥ 30τ = 0.46875(r1의 0.48은 깨질 수 있음, 새 바닥은 버팀), 2 tick 미만이면 ≥ 29τ = 0.453125(바닥 위). 나머지 단언(τ ≤ 0.5 − 길이, `ends[k] ≤ entered`, 경과 ≥ W, 시도 수 ≤ 6)도 성립.
- 모델(설정마다 2만 회): tick 시계에서 최악 29τ~31τ, 모든 설정에서 바닥 아래 0, τ 부등식 위반 0.
- 모사 해상도 실행(`time.monotonic` floor 양자화 + resolution 0.015625 보고): 새 모듈 40 passed(R01 최소 0.5, R02 짝 [1,2,3], L1 0.5~0.5156). pB 실제 3.11.15 probe와 맞는다.
- 변이 판별력: 등록 변이 9개 중 간격 하한에만 기대어 죽은 것은 없다. 추가 변이 MX-short(쉼 −30 ms)는 실제 시계에서 V01·R01·L1, 모사 tick에서 V01로 죽는다. 주 oracle은 V literal이고 간격 바닥은 보조 guard다.

## 2. O-1 — 닫힘

- R02가 SpyEvent 진입 때 끝난 시도 수로 짝짓고 `ended ≥ 1`, `fake.ends[k] ≤ entered`를 단언한다. 짝은 LF·CRLF·모사 모두 [1,2,3]. MS-7은 R02에서 계속 죽는다(τ 0.5).

## 3. RS-1·RS-2 — 닫힘

- AD-4 X4(w0 ∧ f3) 반영으로 |F| = 864 − 108 − 96 − 32 − 36 = 592, (F × E) 23, (W × F) 11. 봉인 §22.4·§22.10 bytes는 그대로이고 정정은 추록과 §22.14가 진다.
- AD-7과 §22.14의 메모리 범위 네 묶음이 `impl/runs/*/meta.json`에서 다시 낸 값과 같다(전체 RAM 10.30~13.11 / commit 6.07~9.03 GB 등).

## 4. 바이트·AST

- desktop.py `03f946a8`(r1과 같음). dd16430c 대비 다른 파일은 desktop.py, 시험 `c9095f56`, 사례 문서 `acdfb7b1` 셋뿐.
- r1 → r2 시험 AST: 새 대입 RESOLUTION·GAP_FLOOR, R01·L1 `0.48` → `GAP_FLOOR`, R02 같은 치환 + 단언 2개 추가 + 짝 루프. V_CASES·model·다른 시험은 같다. 약화는 의도된 플랫폼별 바닥뿐(3.13 2e-7 s, 3.11 31.25 ms).
- 사례 문서는 dd16430c 판 + `"\n"` + 봉인본 `6b414608` + r2 결과 절 `cb6eaf00`, 순수 덧붙임, CR 0.

## 5. 재실행(L34, 한 번에 하나, 시작 commit 7.90~8.05 GB)

| 실행 | 결과 |
|---|---|
| new-lf | 40 passed(11.82 s) |
| tick-lf(모사 3.11) | 40 passed(11.70 s) |
| new-crlf | 40 passed(11.95 s), 270개 .py CRLF |
| mx-real / mx-tick | §1 |
| ruff | 통과 |

## 6. 미검증

- 실제 3.11 모듈 전체 실행(원격 CI 3.11 첫 실행), 실제 GetTickCount64 위상과 floor 모형의 차이, desktop 27모듈(HEAVY), 실장비, 절 번호 §22/§23(O-3, R1 공개 때 root).
