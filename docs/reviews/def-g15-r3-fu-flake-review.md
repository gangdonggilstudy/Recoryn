# DEF-G15-R3-FU-FLAKE 검토 기록

- 단위: DEF-G15-R3(`204a880f`)가 더한 `test_seal_backpressure.py`의 실시간 가정 수정이다. 시험만 바꾼다(제품 bytes 0). 작성 rcy-claude-p9, 공개 root rcy-claude04.
- 결함: 느린 CI runner에서 back-pressure 행 H2-10(submit False)과 H2-13-a(정체 중 경고 없음)가 실패했다(`f04acb9d` 3.11·3.13, `24bde6da` 3.11에서 H2-13-a 재발, 판정 decision-ci-flake-r9). 행이 고정 시간 정체와 빠른 host의 처리 속도를 가정했기 때문이다.
- 고침: H2-10은 흐름 조절(FU-1), H2-13-a는 고정 15초 sleep을 사건 붙잡기로 바꾸고 15초 하한은 유지(FU-2), 느린 모형 감사로 찾은 stall-under·H2-11·12·R3F-3b도 고쳤다(FU-3~5). 붙잡기 해제는 넘긴 chunk 수로 정하고 알림 상태를 읽지 않으므로 경고를 내지 않는 제품은 여전히 실패한다. 기준 단언 123개가 같은 순서로 남았다.
- 실행(작성자, 이 PC): 모듈 LF·CRLF 32/32, 느린 모형(+6·+10cov·+15cov·+20cov·+30cov)에서 바뀐 행 통과·기준 판은 +10cov부터 CI와 같은 서명으로 실패, 제품 변이 9개 KILLED. r2(주석·docstring과 문서만, docstring을 뺀 AST는 r1과 같음)는 사슬 맨 위 `93ea258b` + 후보 LF 32 passed(547 s).
- 비작성자 검토 r1(아래 원문, 검토자가 쓴 파일, 최종 승인 아님): ACCEPTABLE S3 6. 봉인 순서, 단언 보존, 변이, 느린 모형을 확인했고 `93ea258b` + 후보 LF 32 passed(525 s). S3 넷(R-1 주석, R-2 기록 문장, R-5 근거, R-6 문구)은 r2가 고쳤고, R-3(MF5·MF6 기준 문자열 이동)과 R-4(H2-13-a 38.56초 벽시계 상한, H2-3 18초 꼬리)는 §21.7 알려진 한계에 적었다.
- 부모: `93ea258b`(GS-P11b-FU-HISTORY, 검토가 쓴 기준 tree 그대로).
- 정정(공개 문서 검토 FUF-DR-01): MF5·MF6 기준 문자열을 옮긴 commit은 `5bf2dd2b`가 아니라 `9f751236`(DEF-DESKTOP-PAUSE-ACK)이다. §21.7은 root가 그 commit 표기 하나를 고쳐 실었고, 아래 검토 r1 원문(R-3)과 판정 r1의 같은 표기는 원문 그대로 둔다.
- 미검증: 이 정확 tree의 전체 suite와 Python 3.11 실행은 이 commit의 CI가 처음 돌린다. 실장비와 무관한 시험 수정이다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r9.json` `13b8daf76c1769ad`
  - `build/def-g15-r3-fu-flake/decisions-r1.json` `89351d3e62ff0efe`
  - `build/def-g15-r3-fu-flake/report.md` `dc5e6806aefd9a73`
  - `build/def-g15-r3-fu-flake/r2/report.md` `e80475b30d676a39`
  - `build/def-g15-r3-fu-flake/r2/sha256.txt` `ecc1b277a977b268`
  - `build/def-g15-r3-fu-flake/r2/case-space-post-2-correction.md` `4948626517e60bd0`
  - `build/def-g15-r3-fu-flake/case-space.md` `291af64a90831da7`
  - `build/def-g15-r3-fu-flake/seal.txt` `46a381d16bb5bc3b`
  - `build/def-g15-r3-fu-flake/case-space-post-1-seal.txt` `6d265d0a94ae9d81`
  - `build/def-g15-r3-fu-flake/case-space-post-2-seal.txt` `7bf160241ec22e3d`
  - `build/def-g15-r3-fu-flake/r2/runs/r2-lf/summary.json` `e9bc44909a6d7d4d`
  - `build/def-g15-r3-fu-flake/review-root-r1/census.py` `61ac17093080dc16`
  - `build/def-g15-r3-fu-flake/review-root-r1/light-summary.json` `9acd0cbe9960c4e9`
  - `build/ci-evidence/24bde6da-311.log` `3c7d62e691bfe7cd`
  - 공개 파일(LF SHA256): `tests/integration/test_seal_backpressure.py` `e56c3b23488dde6a`, `docs/testing/g15-seal-mutex-cases.md` `c124bc9da4d7ab7c`

## 비작성자 검토 r1 원문

# DEF-G15-R3-FU-FLAKE 비작성자 검토 r1(root 배정, D06 같은 모형 검토, 최종 승인 아님)

- **대상:** rcy-claude-p9의 `build/def-g15-r3-fu-flake/`(report `dc5e6806…`, 후보 `6646ba15…`)
- **기준:** main `204a880f`. 시험 파일은 체인 최상단 `93ea258b`까지 같다(sha256 `b378a261…`, git blob `ebbae49d`).
- **판정:** **ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 6**. 같은 모형 비작성자 검토라 최종 승인이 아니다.
  - 봉인과 두 기록이 코드 변경보다 먼저 있고, 내용도 정직하다.
  - 기준 단언 123개가 같은 순서·같은 문맥으로 남았다. 바뀐 행 다섯 묶음의 뜻이 유지되고, 빈 통과 경로가 없다.
  - 변이 9개를 죽이는 논리가 최종 bytes에 있다. 느린 모형은 제품 논리를 바꾸지 않는다.
  - 체인 최상단(`93ea258b`) + 후보 LF 모듈이 **32 passed**였다.

## 0. 판정 요약

| 등급 | 수 | 항목 |
| --- | --- | --- |
| S0 | 0 | |
| S1 | 0 | |
| S2 | 0 | |
| S3 | 6 | R-1 ~ R-6(기록·문구, 통합을 막지 않음) |

## 1. 봉인 순서와 봉인 뒤 기록(검토 1)

- **봉인 → 편집:** `seal.txt` 21:09:03.400(+09) 직후 `candidate/` 디렉터리가 21:09:03.427에 생겼다(생성 시각). 후보 트리는 봉인 전에 없었다. 진단 `d-*`는 모두 기준 판(`b378a261`)이다.
- **P-1:**
  - 기록 22:35:52.69, 봉인 22:35:53.241
  - 26 ms 뒤 `base/candidate-1-60ab30be.py`가 보관됐다. 그때 살아 있던 후보가 고치기 전 판이었다.
  - 첫 `8a710cb4` 실행(`fu2-lf`)은 그 뒤(≈22:36)에 시작했다.
  - **수치 대조:** `runs/mu-MH1`·`mu-MW3`가 `1 passed`(rc 0)였다. 측정도 기록과 같다. MH1은 단계 2가 정체 뒤 35.76 s, 전이 `[42.5, 2, 42.0, 6, 1]`이다. MW3은 30.28 s, `[37.0, 1, 36.0, 5, 1]`이다.
  - **고침 diff(60ab30be → 8a710cb4):** 해제 사건을 표본의 단계 1·2에서 `_hand_off` 반환 수(전제)로 바꿨고, `stalled`에 `setup`을 넘겼다. 그 밖의 변경은 없다. 기록이 정직하다.
- **P-2:**
  - 기록 23:21:35.72, 봉인 23:21:36.247
  - `candidate-2-8a710cb4` 보관이 23:21:36.271이고, 최종 파일은 23:21:51.80이다.
  - **수치 대조:** `ch2-slow6`~`30cov`가 모두 R3C-2a·H2-3에서만 실패했다. `ch2-slow6` 측정은 `stall_end_s` 123.82, 압박 20,078, 첫 단계 1 8.26 s로 기록과 같다.
  - **고침 diff(8a710cb4 → 6646ba15):** `all(트랙별 ≥ chunks)`를 `max(트랙별 수) ≥ chunks`로 바꿨다. docstring 외 변경은 없다.
  - **제품 근거:** `_Backlog._waiting_audio()`는 트랙별 합의 최대다. 따라서 "어느 한 트랙"이 단계 1의 정확한 전제다.
- **결론:** 봉인과 두 기록은 각 코드 변경보다 먼저 있다. 내용도 실행 출력과 맞는다.

## 2. 약화 없음(검토 2)

**단언 조사**(독립 스크립트 `census.py`): 단언을 (둘러싼 정의, 조상 제어 흐름 경로, `ast.unparse`)로 키를 매겨 비교했다.
- 기준(93ea258 = b378a261) 123개가 후보 126개 안에 같은 순서·같은 제어 흐름 문맥으로 모두 있다(missing 0).
- 늘어난 3개는 `room` 둘(`_queue is not None`, 기한)과 `drained` 하나다.
- 바뀐 정의: `stalled`(+`prepare`), H2-10, H2-11·12, H2-13-a, R3F-3b
- 더한 정의: `NoticeHold`, `room`, `drained`, H2-11·12의 `extend`
- 지운 정의: H2-13-a의 내부 `setup`(고정 15 s sleep)뿐
- `EventHold`·`drive`·`record`·`assert_common`·`SealerCommits`·`HandOffWatch`·`install`의 AST는 기준과 같다.
- `candidate.diff`를 `patch`로 기준에 적용하면 후보 `6646ba15`와 같다. CR 0, `sha256.txt` 24줄 모두 OK다.

| ID | 행 | 뜻 유지 | 빈 통과 가능성 |
| --- | --- | --- | --- |
| FU-1 | H2-10 | `room`은 `BoundedCaptureQueue.snapshot()`만 읽는다(capture queue, `_Backlog`·`health_snapshot` 아님). 그래서 MH9("읽기만 이력 갱신")의 전제(대기 중 공개 읽기 없음)가 같다. backlog 시계는 고정이라 흐름 조절의 시간 지연이 판정에 들어가지 않는다. `assert service.submit(...)`·10 ms·끝 상태(1 in flight + 5 waiting, C=10이라 FIFO 막힘 없음)는 그대로다 | 소비자가 자리를 못 만들면 60 s 뒤 `the consumer never made room`으로 실패한다. 자리가 있는데 거부되면 기존 단언으로 실패한다 |
| FU-2 | H2-13-a | 하한 `held >= planned(15.0)` 유지, 상한 `t_tol(C,1,6 s)` = 38.56 s 단언 유지. `plan.first_stall` sleep → gate의 바꿈은 sealer 단일 스레드라 첫 쓰기 정체와 같다 | 해제 사건은 시험이 `_hand_off` 반환을 센 값이다(알림 상태 아님). 2번째 chunk + 1 s에 놓이면 FIFO 포화(7번째 chunk)도 깊이 래치(대기 5)도 생기지 않는다. 그래서 단계 1 없는 제품은 경고 없이 실패한다(`mu3-MH1`·`mu3-MW3`의 `None is not None`). 전제가 끝내 오지 않는 경우: 둘째 chunk가 넘어가지 않으면 포화도 불가능해 경고가 없고 실패한다. `_hand_off` 이름이 사라지면 `setattr`이 오류를 낸다 |
| FU-3 | stall-under(R3C-2a·H2-3) | 빠른 host에서 전제(+1 s ≈ 7 s)가 계획 끝(12.08 s)보다 앞이라 붙잡기가 기준과 같다(`fu3-lf` [2.30, 12.08], 기준 `d-r5-fast` [2.36, 12.14]). 느린 host에서는 붙잡기가 길어질 뿐이라 R3C-2a(압박 0)에는 더 엄격하다. 18 s 꼬리는 기준 30 − 12.1 s와 같다 | 비둘기집으로, FIFO 포화(≥ 11 chunk)가 생기기 전에 어느 한 트랙 ≥ 3이 반드시 먼저 온다. 그래서 단계 1 없는 제품은 해제 전 경고가 없다(`mu3-MH1` H2-3 `assert False`). 전제가 안 오면 상한 120 s에서 압박이 생겨 실패한다(P-2가 실증) |
| FU-4 | H2-11·12 | 구동을 늘리기만 한다(≥ 20·30 s). `{0}` 단언의 관측 구간이 넓어져 더 엄격하다 | chunk가 대기로 보이지 않으면 120 s 뒤 `max waiting` 단언으로 실패한다. MW1·MW2의 단계 1은 `seen`을 만드는 그 표본에 함께 나타난다(`mu-MW1`·`mu-MW2` 둘 다 KILLED) |
| FU-5 | R3F-3b | `drained`는 capture queue만 본다. stop의 attempt 1 안 첫 등록(3 s 타이머) → 창 8 s → 시도 정확히 3이라는 빠른 host의 시간선을 되살린다. 단언 7개는 그대로다 | 큐가 안 비면 60 s 뒤 실패한다. MF5(6 == 3), MF6(StateConflict), MF7(2 == 3)은 KILLED다 |

## 3. 제품 변이(검토 3, 실행하지 않고 정의와 행을 읽음)

| 변이 | 바꾸는 것 | 죽이는 행과 근거 | 실행 근거(bytes) |
| --- | --- | --- | --- |
| MH1 | `level()`의 `return 1` → 0 | H2-13-a `first is None`(정체 2 chunk + 1 s 해제, 포화 불가), H2-3 `any(level in (1, 2) …)` False | `mu3-MH1` 최종 |
| MW3 | 저율 여유 2 → 100 s(W1 106 s) | H2-13-a: 대기 12 s < 106 s, 깊이 래치 대기 5에 미달 | `mu3-MW3` 최종 |
| MH3 | 래치가 내려오지 않음 | H2-3 `zero is None`(`the backlog never drained`) | `mu3-MH3` 최종 |
| MH9 | 사건에서 settle 없음, 읽기에서 settle | H2-10 첫 읽기 `level == 1`이 0이 됨(`room`은 backlog를 읽지 않음) | `mu-MH9`, 함수·`room` AST 최종과 같음 |
| MW1·MW2 | W1이 chunk 길이를 무시하거나 여유 0 | H2-11·12 `{0}`에 1이 섞임(16k·8k) | `mu-MW1`·`mu-MW2`, 같음 |
| MF5·MF6·MF7 | 창 없음, 살아 있는데 finalize, 진전 = FIFO 깊이 | R3F-3b 시도 수·finalize·예외 | `mu-MF*`, 함수·`drained` 같음 |

- 9개 모두 최종 bytes의 행 논리로 죽는다.
- 첫 후보로 돌린 6개는 해당 함수와 도우미의 AST가 최종과 같아 결과를 쓸 수 있다(`census.py` `same_in_cand1`).

## 4. 느린 모형(검토 4)

- **`tools/fu_slow.py`:**
  - `ChunkWriter.append`를 클래스 속성으로 한 번 감싼다. `recoryn-writer-*` 스레드(제품 소비자 이름은 `recording.py` 770/850행에서 확인)일 때만 앞에 sleep을 넣고, 원래 `append`의 반환과 예외를 그대로 넘긴다. 제품 논리는 바꾸지 않는다.
  - `--cov`는 CI core와 같은 `--cov=recoryn --cov-branch`로, 모든 스레드(구동 포함)를 느리게 한다.
  - kill 자식은 `-c` 자식에서만 켜지는 scratch `sitecustomize`를 쓴다.
- **보정:**
  - CI `f04acb9d-311`의 H2-13은 탈락 551개, 첫 탈락 4.75 s, `stall_start` 12.92 s, `max_waiting` 6.0이다. 모형 +10cov는 H2-11 554개, 6.43 s다.
  - `24bde6da-311`의 H2-13-a도 같은 서명이다(`stall_start` 13.08 s, `max_waiting` 6.0, 탈락 691).
  - 모형은 CI가 늦추는 핵심(소비자의 블록당 비용 > 10 ms → f < 1 → chunk 지연, queue 포화)을 재현한다.
- **주장 대조(실행 출력):**
  - 기준 `d-r5-slow10cov`는 H2-13-a 하나가 실패했다. `d-r5-slow15cov`·`20cov`는 H2-13-a, H2-10, R3F-3b가 실패했다.
  - `r5-ch-slow30cov`는 6개가 실패했다(R3C-2a만 통과).
  - 최종 bytes의 `ch3-slow6`~`30cov`(7행)는 모두 통과했다. 첫 후보(같은 함수)의 `fu-ch-slow30cov`는 7/7이다.
  - `summary.json`의 `sbp_sha256_16`이 각 판과 맞는다.
- **한계(R-4):** 모형은 sealer와 구동 스레드의 자체 지연(cov 외)을 늦추지 않는다. 다만 바뀐 붙잡기는 sealer 사건(`first_at`)과 `_hand_off` 반환에 묶여 있어 그쪽 지연에도 뜻이 같다.

## 5. 가벼운 실행(검토 5)

- **트리:** `git --no-optional-locks -c core.autocrlf=false archive 93ea258be0084345449652a3b92e0ef685d29ecc`
  - 602개 파일 모두 git blob sha1을 `ls-tree`와 대조했다. 시험 파일은 `b378a261`이었다.
  - 그 파일을 후보 `6646ba1509dfbbb3`(CR 0)로 바꿨다. 위치는 `review-root-r1/w/t`이다.
- **실행:** `.venv/Scripts/python.exe -I -B -X utf8 wrap.py -q -rA -p no:cacheprovider -W error::ResourceWarning --basetemp=<review>/w/tmp/bt tests/integration/test_seal_backpressure.py`
  - TEMP·TMP·TMPDIR = `review-root-r1/w/tmp`, `PYTHONPATH`·`PYTEST_ADDOPTS` 제거
  - 시작 직전 commit free 8.39 GB(≥ 3 GB). pytest 하나, 변이·느린 모형 없음
- **출처 확인:** `recoryn`·`recoryn.app.recording`·`recoryn.app.desktop`의 `__file__`이 실행 전후 모두 `review-root-r1/w/t/src/…`였다(단언).
- **결과:** **32 passed in 525.38 s**, rc 0, stderr 0 B(`light-summary.json`, `light-stdout.log`)
- **측정(체인 최상단 제품, 빠른 host):**
  - **stall-under:** [2.29, 12.07], 첫 단계 1 6.0 s, 압박 0. 기준 `d-r5-fast` [2.36, 12.14]와 같은 모양이다.
  - **H2-13:** 정체 6.69 s, 경고 5.31 s 뒤, 최대 대기 18.0(해제 뒤 3 s 구동으로 넷째 chunk 표본)
  - **H2-11·12:** `{0}`, 최대 대기 6.0·12.0
  - **R3F-3b:** 시도 3, 15.02 s, `WRITER_ACK_PENDING`. 5bf2dd2의 재시도 간격 아래에서도 그대로다.
  - **R3C-2b:** 압박 356
- **정리:** `w/`(트리·TEMP·basetemp)를 지웠다(`work_removed: true`, `ls w` 없음).

## 6. 지적(모두 S3)

- **R-1(S3, 코드 주석 낡음):** `stalled()`의 주석이 여전히 "three 2 s chunks **per track** handed"라고 한다(후보 627~629행). P-2 뒤 실제 전제는 "어느 한 트랙"(`max`)이다. `NoticeHold` docstring과 보고서는 맞다. 고칠 문구 예: "three 2 s chunks handed on some track: 6 s >= W1 5 s". 같은 docstring의 "at\n    most ``cap`` s. Afterwards the input goes on\n    ``after`` s." 줄바꿈도 어색하다(형식만).
- **R-2(S3, 기록의 정확도):** post-2의 MH8 기록 "원래 행도 같은 하한이라 같은 성질이다"는 엄밀하지 않다.
  - 기준 행은 구동 18 s에서 표본을 끝낸다. MH8의 경고는 정확히 18.0 s(`mu2-MH8` `first_level1_s` 18.0, 1800번째 블록 = 셋째 chunk)에 온다.
  - 그래서 기준에서는 우연히(≈10 ms 경계) 죽거나 경쟁에 달렸을 가능성이 크다. 후보는 해제 뒤 3 s 구동으로 그 경고를 표본에 담아 산다.
  - MH8은 H2-13-a의 지정 변이가 아니고, 경고 11.28 s < T_tol 38.56 s라 계약 위반도 아니다. 뜻의 약화는 아니다. 기록 문구만 "기준은 구동 끝(18 s)과 경고 시각이 겹쳐 경계였다"로 바로잡기를 권한다.
- **R-3(S3, 체인 최상단 변이 기준 문자열):** MF5·MF6의 기준 문자열은 `93ea258b` `desktop.py`에 없다(5bf2dd2가 `_retry_writer_ack(window=…, cap=…)`로 옮김). 개수 1/1 → 0/0이다.
  - 이 단위의 kill 근거는 `204a880f` 제품 위의 것이다.
  - R3F-3b가 고치는 `STOP_RETRY_WINDOW`·`STOP_RETRY_CAP`은 `stop()`이 호출 때 모듈 값을 넘긴다. 그래서 체인 최상단에서도 시험이 같은 경로를 친다(아래 실행). 각 시도는 `stop(timeout=5.0)`이라 `STOP_RETRY_MIN_INTERVAL` 0.5 s는 끼지 않는다.
  - R3 변이 묶음의 재기준은 이 단위 밖이다. root가 체인 위에서 변이를 다시 돌릴 때만 필요하다.
- **R-4(S3, 남는 고정 시간):** 두 고정 시간이 남는다.
  - H2-13-a의 `< 38.56 s`는 벽시계 상한이다. 1트랙 f가 약 0.16 미만(둘째 chunk가 정체 뒤 38.56 s 넘어 넘어감)이면 다시 실패한다. 여유는 +30cov 22.27 s(f ≈ 0.27)이고, CI 관측(551개 / 13 s)은 그보다 훨씬 빠르다.
  - H2-3의 해제 뒤 18 s 꼬리는 sealer drain 속도에 기대는 고정 시간이다(기준과 같음).
  - 둘 다 기록할 거리다.
- **R-5(S3, 근거 누락):** `24bde6da-311.log`(`3c7d62e691bfe7cd`)의 H2-13-a 재발(같은 서명)은 봉인 뒤 CI라 case-space에 없다. 보고서와 `doc_section21_7.md` 초안에도 없다. 근거 목록에 더하기를 권한다.
- **R-6(S3, 보고 문구):**
  - 보고서 요약의 "바뀐 붙잡기를 읽는 7행 … 7/7"(ch3: R3C-2a, H2-3, H2-13-a, stall-over 넷)과 "같은 +30cov에서 기준 r5는 바뀐 행 6개가 실패"(r5-ch: H2-10, H2-13-a, R3C-2a, H2-3, H2-11, H2-12, R3F-3b)는 행 묶음이 다르다.
  - "그 밖의 26행"은 R3C-2a를 '그 밖'에 넣은 셈이다(32 − 6).
  - §3 표가 이를 풀어 주므로 오해 위험은 낮다.

## 7. 운영

- 쓰기는 `build/def-g15-r3-fu-flake/review-root-r1/` 안에만 했다(`census.py`, `light_run.py`, `light-*.log`, `light-summary.json`, 이 파일). 조사에 쓴 기준 사본(`git show 93ea258b:…`)은 지웠다..
- Git은 읽기만, 모두 `--no-optional-locks`로 썼다. 제품·저장소 편집 0, 변이와 느린 모형 실행 0, 하위 에이전트 0
- `build/`를 재귀 grep하지 않았다. CI 근거는 `build/ci-evidence/`를 한 번 나열하고 지정 파일만 읽었다.
