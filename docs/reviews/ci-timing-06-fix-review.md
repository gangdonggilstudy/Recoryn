# CI-TIMING-06-FIX lane map 감사 행의 stop 시간 제한 검토

이 문서는 비작성자 검토 하나를 바이트 그대로 싣는다(원문 LF). 실린 검토는 검토자가 직접 쓴 파일이 아니라 root가 저장한 사본 `build/ci-timing-06-fix/review-root-r1/report.md`다. 검토자는 root가 띄운 하위 검토자이고 이 단위의 작성자가 아니다(판정 r1의 'root non-author'). 하네스가 하위 검토자의 .md 쓰기를 막아, root가 반환 본문을 저장했다. 원문 셋째 줄의 'root 저장 메모'가 이를 밝힌다. 판정·지적·수치는 반환 본문 그대로이고, §1·§3의 서술은 요지만 옮겼다. 검토자가 직접 쓴 검토 원문 파일은 없고, 그래서 이 문서에 실린 검토자 작성 원문도 없다. 실린 bytes는 판정 r1(`build/ci-timing-06-fix/decisions-r1.json`)이 입력으로 적은 sha(`da52a67c96dd4421`)와 같다. 원문이 가리키는 증거(`tools/`, `stops-scan.jsonl`, `ast-check.json`, `apply/result.json`, `runs/`)는 `build/ci-timing-06-fix/review-root-r1/`의 작업 기록이며 저장소에 없다.

`tests/integration/test_management_commit_isolation.py::test_management_lane_map_audit`는 모든 sqlite 연결을 계측 Connection·Cursor로 바꾼다. 계측은 호출마다 ROOT·G·W·gate 보유를 검사하고 횟수를 센다. 이 행은 그 상태로 200 block을 넣은 뒤 기본 5 s `stop()`을 불렀다. 판정 `decision-ci-flake-r7`에 따르면 `600d831`(CI-TIMING-05-FIX)의 CI에서 core3.13과 optional은 성공했고, core3.11에서 이 행 하나가 실패했다. 로그 `build/ci-evidence/600d831c-core311.log`(Python 3.11.9, coverage)의 끝은 '1 failed, 32835 passed in 6021.78s (1:40:21)'이다. 경로는 시험 2189행 `recorder.stop()` → `recording.py:1222 stop` → `:1115 _drain` → `:1044 _join_workers`(timeout = 5.0)의 `RecordingError("WRITER_ACK_PENDING")`다. `_join_workers`는 writer와 sealer를 같은 기한 안에서 차례로 join하고, 아직 살아 있으면 저장 소유를 지킨 채 이 오류를 낸다. 판정 r7은 이것이 제품 데이터 손실이 아니라고 적었고, `600d831`의 diff(D08 helper +20/−1)는 이 행을 건드리지 않는다고 보았다. 이 단위는 시험만 바꾼다. 제품 bytes는 0이다.

작성은 rcy-claude-p9다(root 배정 r243·r246). 판정 r7은 담당을 p8로 적었다. p8은 r241에 경우의 수 초안을 쓰다가 root r242로 이 단위를 넘겼고, 시험·probe·실행은 하지 않았다(초안 README). p9는 시험을 바꾸기 전에 자기 경우의 수(`case-space.md` `8f9a3e34…`, 2026-12-24T13:56:27Z)를 봉인했다. 초안에서 받아 쓴 항목에는 [p8]을 붙였다. 입력 분할의 두 축, oracle O1~O3, `stop(timeout=60)` 선택과 `join_writer()`를 고르지 않은 이유, 같은 모양 찾기 결론, probe 두 모형이다. 초안 파일은 그대로 두었다. 고침은 hunk 하나(`@@ -2187,7 +2187,9 @@`)다. `test_management_lane_map_audit`의 `result = recorder.stop()`을 `result = recorder.stop(timeout=60.0)`으로 바꾸고, 이유 주석 두 줄을 더한다. 부모의 `RecordingService.stop`은 `timeout: float | None = 5.0`을 받아 `_drain(timeout)`에 넘기고, 이 값은 `_join_workers`의 기한으로만 쓰인다(검토 §1). 그래서 `_drain(STOP)` 경로와 사유는 같고, 단언은 그대로다. 이 생성기가 AST로 다시 보면, 바뀐 최상위 이름은 `test_management_lane_map_audit` 하나이고 나머지 36개는 AST가 같다. 후보에서 그 호출의 `timeout=60.0` 인자 하나를 지우면 모듈 AST가 부모와 같다. 파일의 `assert` 234개(이 함수 안 19개)는 순서와 AST dump가 그대로다. 고른 이유는 봉인 §3에 있다. 기한이 있어 실제 정체가 계속 드러난다([p8]). `join_writer()`를 먼저 부르면 STOP 사유를 두기 전에 queue를 닫아, 행이 보는 stop 경로가 바뀐다([p9]). 60 s는 기본의 12배이고, 부모 `pyproject.toml` 47행의 `faulthandler_timeout = 600`보다 짧다. 검토는 근거를 보탰다. `42e23f4`의 tests에 `stop(timeout=60`이 이미 29줄 있고, GT-P02(`21a58bf`, `tests/e2e/test_ai_workflow.py` 45~47행)가 같은 증상에 같은 방법을 썼다. 이 생성기가 두 사실을 확인했다.

검토의 열린 지적은 S3 셋이고, 모두 공개 비차단이다. 판정 r1이 각각을 다룬 방식은 이렇다.

S3-1(잔여 위험): GT-P02 선례상 block 하나짜리 녹음도 느린 runner에서 5 s join을 넘겼다. 그래서 '많은 block'은 같은 모양을 가리는 충분한 기준이 아니다. 검토의 셈으로 기본 5 s `RecordingService.stop()`은 `tests/integration`에 약 30곳(예: `test_app_service.py` 8, `test_live_scope_follow.py` 4, `test_unfinished_recovery.py` 3, 이 파일 5), e2e `tests/e2e/test_ai_workflow.py` 288행에 하나 남는다. 이 생성기는 검토자의 `stops-scan.jsonl`(인자 없는 `.stop(...)` 106곳, 모든 receiver)에서 이 파일의 `recorder.stop()`이 후보 기준 1313·1738·1741·1836·1976행 다섯 곳임을 확인했다. 부모 e2e 288행이 `recorder.stop()`인 것도 확인했다. 약 30이라는 수는 검토의 어림이고 다시 세지 않았다. 판정 r1은 이를 후속 CI-TIMING-07-SWEEP으로 적었다. `tests/integration`과 `tests/e2e`의 기본 5 s stop 약 30곳을 훑고, 지연을 판정하는 행이 아닌 곳에 명시 기한을 준다. 이 commit은 그 일을 하지 않는다.

S3-2(주석 문구): 판정 r1에 따라 주석은 작성자 문구 그대로 둔다. 주석은 'CI-TIMING-06: 200 blocks through the audited sqlite factory can take a slow runner longer than stop()'s default 5 s to drain; a real stall still fails at 60 s.'다. 측정된 사실은 이렇다. 작성자 probe(`tools/p9_slow.py`)가 이 행을 기록한 실행 19개(행 단독 18, 모듈 LF 1)에서 writer thread는 매번 block append를 200회 했다. writer thread의 계측 SQL 호출은 지연 없음(S0)과 계측 SQL 지연(S1) 실행 전부에서 0회였다. sealer thread의 계측 SQL 호출은 모든 실행에서 42회였다. writer의 계측 SQL은 writer append를 늦춘 S2에서만 1,540회 나타났다(P-2, 판독상 건강 기록 쓰기). 검토는 42를 'sealer 등록 42회'라 적었고, 판정 r1도 'sealer registrations 42'라 적었다. 그러나 probe가 센 것은 sealer thread에서 이 행의 `counts`가 갱신된 횟수, 곧 계측 SQL 연산 수다. 검토자 probe(`rv_probe.py`)가 센 sealer의 `ChunkWriter.seal` 호출은 실행마다 1회였다. 그러니 '200 blocks through the audited sqlite factory'는 측정보다 넓다. 200 block은 writer append로 지나가고, worker thread의 계측 SQL은 sealer의 42회다. 'a real stall still fails at 60 s'는 60 s를 넘는 유한 정체에 대해서는 맞다. 작성자 S1(계측 SQL마다 1.76 s)에서 60.008 s에, 검토자 seal 65 s 지연에서 60.014 s에 `WRITER_ACK_PENDING`이 났다. 끝없는 정체에서는 `finally`의 `recorder.join_writer()`가 `_join_workers(None)`으로 기한 없이 기다린다. 이는 이 commit 전과 같다(봉인 §3도 같은 점을 적었다). 기한을 없앤 대조(`edits/O2-NONE.json`, `timeout=None`)는 같은 1.76 s 지연에서 75.208 s 뒤 통과했다.

S3-3(추적성·표기): 판정 r1에 따라 여기 적는다. 작성자 `runs/*/summary.json`은 probe sha를 적지 않는다. probe 첫 판(`tools/p9_slow_v1.py` `8709290d`)과 둘째 판(`tools/p9_slow.py` `1999df26`)은 stop 기록의 `join_s` 필드 유무로만 구분된다. 이 생성기가 보면 `join_s`는 `mod-cand-lf-v2`의 기록에만 있다(봉인 뒤 관측 P-1과 같음). 보고 §0의 '6파일'은 R3 r4 후보 8파일에서 isolation과 새 파일 `test_seal_backpressure.py`를 뺀 수다. 실제로 얹은 것은 그 여섯과 새 파일(7파일), 그리고 isolation 병합본이다. 작성자 실행 기록 21개의 `files_sha256_16`이 모두 이 8경로를 적고, 경우의 수 머리말은 '7파일'로 적는다. 검토자 실행 기록 7개는 tree 경로와 지연만 적고 얹은 파일 hash는 적지 않는다(얹을 때 `rv_tree.py`가 hash를 단언한다). BASE와 후보는 실행 이름과 probe가 적은 stop `timeout`(기본 / 60.0)으로 구분된다.

공개 위치와 DEF-G15-R1: 판정 r7은 이 단위를 DEF-G15-R3 다음, DEF-G15-R1 앞에 두었다. 세 단위가 같은 파일을 바꾼다. 판정 r1은 DEF-G15-R3 뒤에 공개하고, DEF-G15-R1 재정렬이 이 hunk를 합친다고 정했다. 근거는 hunk가 R1 seq-top 병합본에 fuzz 없이 2198행에 들어간다는 것이다. 이 생성기가 검토 §5(`apply/result.json`, GNU patch `--binary`, fuzz 0)의 네 대상에 hunk를 다시 놓았다. 옛 7줄은 각 대상에 정확히 한 번 있다. 대상별로 입력, 들어간 행, offset, 결과를 적으면 이렇다. R3 r4의 `600d831c` 병합본(= 부모 blob) `644751428ce5c504`, 2187행, +0, `3625497ae9cceb30`; `600d831c` 판 `c72f37b93d5da899`, 2186행, -1, `772a8115265d47a9`; R1 seq-top 병합본(`build/def-g15-r1/seq-top/candidate`) `5f03e291ab96898e`, 2198행, +11, `19892110af9fe29f`; R1 후보(`build/def-g15-r1/candidate`) `5f6897622817ad4a`, 2183행, -4, `5dc5eb037c37b4e7`. 첫 대상의 결과가 후보이고, 넷 모두 검토 기록과 같다. 이 commit은 R1 파일을 바꾸지 않는다.

- CI 근거: `build/ci-evidence/600d831c-core311.log`. 실패는 `tests/integration/test_management_commit_isolation.py::test_management_lane_map_audit` 하나이고, `600d831` 판 2189행에서 `WRITER_ACK_PENDING`이다. 같은 함수 경로(`stop → _drain → _join_workers`)가 부모 `recording.py`(SHA256 `27a28993…`)에서는 1454·1347·1276행이고, 작성자 BASE 실패 기록도 그 줄을 적는다(봉인 뒤 관측 P-4). 이 생성기가 두 판의 줄을 확인했다.
- 경우의 수 봉인: 작성자가 시험을 바꾸기 전에 `build/ci-timing-06-fix/case-space.md`(`8f9a3e34…`)를 봉인했다(`case-space-seal.txt`: 2026-12-24T13:56:27Z). 축은 D(`stop()` 시작부터 worker가 끝날 때까지: 5 s 미만 / 5~60 s / 60 s 이상), 시간 제한(기본 5 s / 60 s / 대조 `None`), 느린 원인 모형 S0~S2, 줄 끝 LF·CRLF다. 조합 분모는 D 3 × 제한 3 = 9칸이다. 봉인 뒤 관측 `case-space-post-1.md`가 P-1~P-4를 적는다. 두 파일은 `docs/testing/ci-timing-06-fix-cases.md`에 바이트 그대로 실렸다.
- 작성자 실행(21개, 한 번에 하나, `tools/run.py`): tree는 `git archive 42e23f41`에 R3 r4의 7파일과 isolation 병합본(BASE) 또는 후보를 hash 확인 뒤 얹은 것이다. 시작 직전 여유 RAM 10.57~13.22 GB, commit 6.85~8.21 GB였다. BASE 계수만(`b0-base-lf`)은 통과했고 stop은 1.251 s였다. coverage 아래(`b0c-base-lf-cov`)는 1.437 s였다. S1(worker thread의 계측 SQL마다 0.33 s, 실제로 지연된 것은 sealer의 42회)에서 BASE는 5.019 s에, S2(writer append마다 0.07 s, 200회)에서 BASE는 5.014 s에 `WRITER_ACK_PENDING`으로 실패했다. 같은 조건에서 후보는 stop 15.207 s·15.443 s로 통과했다. S1 1.76 s에서 후보는 60.008 s에 `WRITER_ACK_PENDING`으로 실패했고, 같은 지연의 `timeout=None` 대조는 75.208 s 뒤 통과했다. 지연 없는 후보 행은 LF 5/5(stop 1.227~1.314 s)·CRLF 5/5(1.213~1.371 s), 모듈은 LF·CRLF 27/27이다. 모듈 LF probe의 stop은 기본 17회, 0.05 s 1회(I13, 의도된 `WRITER_ACK_PENDING`), 60.0 1회였다. 기본 stop 가운데 가장 긴 것은 I11 둘째 stop 6.337 s였다. probe 둘째 판으로 다시 잰 stop 안 `_join_workers`는 I09·I10·I11에서 0.0 s, I01·I14에서 0.03 s였다(I11 둘째 stop 6.212 s, P-1). 이 생성기가 실행 기록 21개의 summary·probe 기록과 BASE·O2 실패의 traceback 줄을 확인했다.
- 실행 tree와 부모: `42e23f4`에서 부모까지 바뀐 경로는 R3 r4 8경로와 `docs/reviews/def-g15-r3-review.md`다. 작성자 실행 기록 21개의 8경로 hash는 isolation을 빼면 모두 부모 blob과 같고, isolation은 BASE에서 부모 blob(`644751428ce5c504`), 후보에서 후보, O2 대조에서 그 편집본이다. `42e23f4`의 `.gitattributes`에는 export 속성이 없다. 그래서 작성자 BASE 실행 tree는 부모 tree에서 R3 검토 문서 하나가 빠진 것이다. probe 실행은 tree 뿌리에 `p9_slow.py`를 더했고, CRLF 실행은 모든 `.py`를 CRLF로 바꿨다. 검토자 tree도 같은 방식으로 만들었다(`rv_tree.py`). 부모 commit의 archive 그대로 돈 실행은 없고, 이 commit의 CI가 처음이다.
- 검토 r1(root 하위 검토자, 비작성자): ACCEPTABLE, OPEN S0 0 / S1 0 / S2 0 / S3 3이다. 검토자 probe는 sealer의 `ChunkWriter.seal` 직전에 시간을 끼운다. LF 후보는 지연 0에서 1.120 s, 12 s에서 13.304 s로 통과했고, BASE는 12 s에서 5.016 s에 실패했다. 후보는 65 s에서 60.014 s에 실패했다. CRLF 후보는 0·12 s에서 1.207·13.130 s로 통과했고, BASE는 12 s에서 5.019 s에 실패했다. 이 생성기가 실행 기록 7개로 확인했다. 정적 검토는 단언 234 = 234(순서까지), 바뀐 문 하나, ruff 통과, 봉인 hash 일치를 적었다. 검토는 isolation 모듈 전체를 다시 돌리지 않았다(검토 §7).
- 판정 r1(`7e04be01`): 받았다. `test_management_lane_map_audit`의 `stop(timeout=60.0)`을 DEF-G15-R3 뒤에 공개하고, DEF-G15-R1 재정렬이 이 hunk를 합친다. S3 셋은 위 문단들처럼 다룬다.
- 부모 대조: 부모 `4eea3ec`는 DEF-G15-R3 공개 commit이고, 그 부모는 U2-FOLLOWUP-S3 `42e23f4`다. 이 시험 파일의 부모 blob(`08d8621627`, LF SHA256 `644751428ce5c504`)은 R3 r4의 `600d831c` 병합본 bytes와 같다. `600d831` 뒤에 이 파일을 바꾼 commit은 DEF-G15-R3 하나다. 작성자 `candidate.diff`(`3047aab0`)는 부모 blob에 그대로 적용되어 후보를 낸다. 부모 대비 시험은 +3/−1줄이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. 이 commit에는 제품 경로가 없다. 사례 문서와 이 검토 문서는 부모에 없는 새 파일이다.
- 사례 문서: `docs/testing/ci-timing-06-fix-cases.md`는 새 파일이다(+158줄). 작성자의 봉인 경우의 수와 봉인 뒤 관측 기록을 봉인 순서대로 바이트 그대로 잇고, 짧은 머리말과 각 원문 앞의 `## … 원문` 제목만 더했다. 덧붙일 문서를 하나로 정할 수 없었다. 이 시험 파일을 바꾼 네 commit은 사례를 `docs/testing/g04-unfinished-session-cases.md`(G04-F3-HOLD), `docs/testing/g08-track-health-cases.md`(G-P08b, CI-TIMING-05-FIX), `docs/testing/g15-seal-mutex-cases.md`(DEF-G15-R3)에 나눠 적었다. `test_management_lane_map_audit` 행의 사례 항목은 어느 문서에도 없다. 그래서 `docs/testing/qt-test-lifetime-cases.md`처럼 새 문서를 두었다. 이 생성기가 그 commit들과 문서 언급을 확인했다.
- 실행 범위: 위 실행은 모두 이 행 하나나 이 모듈 하나의 가벼운 실행이었고, 한 번에 pytest 하나씩 돌렸다. 두 사람의 실행 기록에 전체 suite와 HEAVY 실행은 없고, 변이는 대조 `timeout=None`(`o2-none-lf`) 하나뿐이다. coverage 아래 실행은 BASE 행 하나(`b0c-base-lf-cov`)뿐이다.
- 검토자와 작성자: 실린 검토의 검토자는 root 하위 검토자이고 이 단위의 작성자가 아니다. 작성자 p9는 이 판을 검토하지 않았다. p8은 초안의 출처일 뿐 이 단위의 작성자도 검토자도 아니다. 검토 원문은 root가 저장했다. 모두 Claude이므로 D06 예외다.
- 미검증: 실제 CI runner의 D 분포와 CI에서 무엇이 느렸는지(S1·S2와 검토자 seal 지연은 모형이다), Python 3.11 로컬(이 PC는 3.13.1), coverage 배수(이 PC에서 1.437 / 1.251). 60 s보다 느린 runner에서는 이 행이 60 s에 크게 실패한다. 끝없는 정체는 `finally`의 `join_writer()`에서 기한 없이 기다린다. 기본 5 s stop의 나머지(S3-1)는 CI-TIMING-07-SWEEP의 몫이다. 부모 `4eea3ec`의 정확한 tree 위 실행(이 commit의 CI가 처음이다)과 Windows 실장비도 검증하지 않았다.

- 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 3, root가 저장한 사본): `build/ci-timing-06-fix/review-root-r1/report.md` SHA256 `da52a67c96dd44218a435f707b555a47a162cc4e1ac3543c9db7850b8c8399ba`.
- 작성자 증거, p8 초안, 검토 증거, 판정, R1 대상: `build/ci-evidence/600d831c-core311.log` `239099801fdd0f0719b819ca542a703dd703d60e9c3ef30664cb7bc79deeddb9`, `build/orchestrator-resource/decision-ci-flake-r7.json` `ccaa028b6a4adb499acb8a82f47a50251d6ea926024d9da70cb5f9c9e94db4df`, `build/ci-timing-06-fix/decisions-r1.json` `7e04be0140fb49edf4ae52e730ffe9fcab21b3aa6194ea67f989e720ba9162d6`, `build/ci-timing-06-fix/report.md` `fb1f35ea8392b7c4eebf97e6fc1a1d1eb6196bad0fb7b4708bd7b637a11b2ceb`, `build/ci-timing-06-fix/case-space.md` `8f9a3e34b1d38feaac825daa2ae78cd2d097b47538effa9ece44c5e7c41ebf60`, `build/ci-timing-06-fix/case-space-seal.txt` `c85552a0fe356d055c4c7428db06fd226223fa31097e7b21ea8128c33571266a`, `build/ci-timing-06-fix/case-space-post-1.md` `708323688420174695098585a2d9c031bd5544624e747a97073ba128e1b511af`, `build/ci-timing-06-fix/candidate.diff` `3047aab0a3f6ef9c31c6a947e557370a8121ad57aa173d4cfa2d30f5e68fea2c`, `build/ci-timing-06-fix/check.json` `99bfc7a29a86fde4d29b582aca94126e1c6d537d143532567b5e6bad0abf1915`, `build/ci-timing-06-fix/edits/O2-NONE.json` `ec48e23bb0aefae168bbccc58870acc68e0b79b21a69eb1cc058f7747e3fc3cf`, `build/ci-timing-06-fix/tools/run.py` `2e0eac63c32ece510c2348cbc498981b53c4af35f7bbd21ca3fd2bd37fbb1479`, `build/ci-timing-06-fix/tools/p9_slow.py` `1999df26ea06ddfe5c9c0bdb5e46a194fc75300f9156af5ada533e939919b19a`, `build/ci-timing-06-fix/tools/p9_slow_v1.py` `8709290d8a1242cfbdde8bf2c5b52fdebe818a681bbc421ba01990fc2d53b4a5`, `build/ci-timing-06-fix/tools/check.py` `73f2ee7f77b6eaad509a5d815af2eb3535f1bb8510625a489e58c5eebe4b99d0`, `build/ci-timing-06-fix/p8-draft-r241/case-space.md` `84220fb746e11db1e342c99467bb00aed10e8e18264bbd480bca398238141336`, `build/ci-timing-06-fix/p8-draft-r241/case-space-seal.txt` `54e815846c1da427261b097b34abd1ba3c6c3799898d74b0df68f72796c8e49c`, `build/ci-timing-06-fix/p8-draft-r241/README.md` `430bf3bb5ecb2820cecdaa7c585a4b79a835a75e6aaeafeefd6ab727227a8839`, `build/ci-timing-06-fix/review-root-r1/ast-check.json` `402fc47b07b65d0db4015fe598706785b4a96dc5bc0db016897923c8ca3836e2`, `build/ci-timing-06-fix/review-root-r1/stops-scan.jsonl` `76ea0431729d2207aceb46fdd089be89ed341c5419d90464533d985cee81251c`, `build/ci-timing-06-fix/review-root-r1/apply/result.json` `f0761bd716c9c6b9971c7794ec4cefd93f40cf9932fde8491f31ec7a9cacffa2`, `build/ci-timing-06-fix/review-root-r1/tools/ast_check.py` `d0037bdb8cf11105f4ae21ec54195093892544918ae29e39fa4b2ab01e6a9c7a`, `build/ci-timing-06-fix/review-root-r1/tools/rv_probe.py` `14abde5716e215b19d5aba33d7149963d8de2dcb65506582c9011c199c41091a`, `build/ci-timing-06-fix/review-root-r1/tools/rv_run.py` `5f8ce632eb224099f937526c4f6b3fd0614125f2d178064c7f36724a779d81d1`, `build/ci-timing-06-fix/review-root-r1/tools/rv_tree.py` `b5969c8d9ea15774f9e4e74008094304f856521003d164dc48f6978276a3e9fb`, `build/ci-timing-06-fix/review-root-r1/tools/scan_stops.py` `7ce649ababbe8a790d9526e4fc1e0648dac5e9deee5ea87692d18681f9eb66f5`, `build/def-g15-r3/r4/merge/test_management_commit_isolation.600d831c+R3.py` `644751428ce5c50493d6e8ed50e90a6ca16795a2b8ea9e86ba507766be265a4f`, `build/def-g15-r1/seq-top/candidate/tests/integration/test_management_commit_isolation.py` `5f03e291ab96898e3a356b3a203cb8cac6230dd066cf383ba78fdab17225e317`, `build/def-g15-r1/candidate/tests/integration/test_management_commit_isolation.py` `5f6897622817ad4a59ebac96581f9040bff0c1e9e142cdcd00c306779e0a9fc5`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_management_commit_isolation.py `3625497ae9cceb30fdc2598740c4bd2772181ec28bd5bc9c10deca3377228924`
  - docs/testing/ci-timing-06-fix-cases.md `8e648addfd71bdf78baa7235eefcc957e64d11c695c2cc210b810bd2ceb95899`

## 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 3, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§3의 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(5), `stops-scan.jsonl`, `ast-check.json`, `apply/result.json`, `runs/`(7)다. root 판정은 `build/ci-timing-06-fix/decisions-r1.json`이다.

# CI-TIMING-06-FIX 비작성자 검토 r1 (D06, 최종 승인 아님)

## 0. 범위

- 대상: rcy-claude-p9 REVIEW_READY r1. 후보 `candidate/tests/integration/test_management_commit_isolation.py` `3625497ae9cceb30`(CR 0), `candidate.diff` `3047aab0a3f6ef9c`. p9 산출 전부, p8 초안(`84220fb7`, README `430bf3bb`), 판정 r7, CI 로그, R3 r4 `recording.py`·`desktop.py`, R1 판 둘을 읽었다.

## 1. 수정이 맞는가

- `stop(timeout)`의 값은 `_drain`을 거쳐 `_join_workers`의 기한으로만 쓰인다. `_drain(STOP)` 경로·cutoff·사유는 같고, 단언 FINALIZED·`frame_count == 96000`·`rejections == []`·계수·닫힘은 그대로다. 느린 runner에서 BASE는 stop 예외로 감사 단언까지 가지 못하므로 감사는 오히려 넓어진다.
- 끝없는 정체는 두 판 모두 `finally`의 `join_writer()`(기한 없음)에서 멈춰 비용 차이가 없다. 60 s를 넘는 유한 정체는 그대로 실패한다(p9 60.008 s, 이 검토 60.014 s). 이 PC의 stop은 1.1~1.4 s.
- 근거 보강: `42e23f41` tests에 `stop(timeout=60)`이 이미 29곳, GT-P02(`21a58bf`, `tests/e2e/test_ai_workflow.py:45-47`)가 같은 증상에 같은 방법을 썼다.
- 대안(`join_writer()` 먼저, `timeout=None`, 이름 붙은 상수, 재시도, block 수 줄이기)과 비교해 p9의 선택이 맞다.

## 2. 같은 모양 찾기

- `scan_stops.py`로 `tests/integration/*.py`의 인자 없는 `.stop(...)` 106곳을 AST로 훑었다. 같은 파일 결과는 p9 표와 같고, 형제 파일에 "많은 block + 계측 sqlite + 기본 5 s stop + 앞선 join 없음"은 없다.
- S3-1(잔여 위험): GT-P02 선례상 block 하나 녹음도 느린 runner에서 5 s join이 실패했으므로 "많은 block"은 충분한 판별 기준이 아니다. 기본 5 s `RecordingService.stop()`이 `tests/integration`에 약 30곳(예: `test_app_service.py` 8, `test_live_scope_follow.py` 4, `test_unfinished_recovery.py` 3, isolation 5)과 e2e `test_ai_workflow.py:288`에 남는다. CI 기록의 `WRITER_ACK_PENDING` 실패는 이 행(600d831c)과 그 e2e 둘뿐이다. 이 단위의 결함은 아니다.

## 3. probe 재현

- p9 probe(`p9_slow.py` v2 `1999df26`, v1 `8709290d`): BASE s1·s2 5.019·5.014 s 실패, 후보 15.207·15.443 s 통과, O2 후보 60.008 s 실패. traceback 경로가 CI와 같다.
- 독립 probe(sealer `ChunkWriter.seal` 직전 지연, `42e23f41` archive + R3 r4 7파일 + isolation, `recoryn.__file__` tree 안 단언, CI 플래그):

| 실행 | 결과 | stop |
| --- | --- | --- |
| LF 후보, 지연 0 | 1 passed | 1.120 s |
| LF 후보, 12 s | 1 passed | 13.304 s |
| LF BASE, 12 s | 1 failed `WRITER_ACK_PENDING` | 5.016 s |
| LF 후보, 65 s | 1 failed | 60.014 s |
| CRLF 후보, 0 / 12 s | 1 passed / 1 passed | 1.207 / 13.130 s |
| CRLF BASE, 12 s | 1 failed(CI와 같은 경로) | 5.019 s |

## 4. 정적

- AST: 최상위 정의 변화 0, 바뀐 정의 `test_management_lane_map_audit` 하나, 바뀐 문 하나, `ast.Assert` 234 = 234(순서까지 같음). 제품 bytes 0. ruff check 통과, format 후 sha 그대로. 봉인 `8f9a3e34`가 seal 기록과 같고 seal → 후보 → 첫 실행 순서.

## 5. 적용 위치(R1 재정렬용, GNU patch `--binary`, fuzz 0)

| 대상 | 입력 sha | hunk 위치 | offset | 결과 |
| --- | --- | --- | --- | --- |
| R3 r4 600d831c 병합본 | `644751428ce5c504` | 2187 | 0 | `3625497ae9cceb30` = 후보 |
| 600d831c 판 | `c72f37b93d5da899` | 2186 | −1 | `772a8115265d47a9` |
| R1 seq-top 병합본 | `5f03e291ab96898e` | 2198 | +11 | `19892110af9fe29f` |
| R1 candidate | `5f6897622817ad4a` | 2183 | −4 | `5dc5eb037c37b4e7` |

## 6. 지적(OPEN)

- S3-1 잔여 위험(§2): 기본 5 s stop 약 30곳. 범위 밖, root가 수용 또는 별도 훑기를 정한다.
- S3-2 주석 문구: "200 blocks through the audited sqlite factory"는 측정상 writer의 계측 SQL 0·sealer 등록 42회와 다르고, "a real stall still fails at 60 s"는 끝없는 정체에서 `finally`의 `join_writer()`가 기한 없이 기다리는 점을 빠뜨린다. 막지 않는다.
- S3-3 추적성·표기: p9 `runs/*/summary.json`에 probe sha가 없다(v1·v2는 `join_s` 필드 유무로만 구분). 보고 §0의 "6파일" 표기는 실제 overlay 7파일 + isolation과 어긋나 보인다.

## 7. 미검증·운영

- 3.11 로컬 없음, CI에서 실제로 무엇이 느렸는지 미결, 실제 runner 분포 모름, isolation 모듈 전체 재실행 안 함.
- 초기에 `/tmp`에 시험 파일 사본 둘을 실수로 썼다가 바로 지웠다(Claude scratchpad는 건드리지 않음). commit이 2.0~5.7 GB로 떨어져 두 번 기다렸다. Git 쓰기·herdr·네트워크·자동 메모리·Workflow 0, `git status` 시작 때와 같음.
