# DEF-G15-R3 sealer back-pressure의 보존·손실 전 알림·FIFO 용량·정지 재시도 검토

이 문서는 비작성자 검토 다섯 개를 바이트 그대로 싣는다(다섯 원문 모두 LF). 처음 넷은 첫 공개 판(`4eea3ec`, CI 실패로 공개하지 않음)까지의 검토이고, 검토자가 자기 검토 폴더에 직접 쓴 파일이다. 첫째와 둘째는 rcy-claude-pb의 구현 검토 R1(`build/def-g15-r3/review-pb-r1/report.md`)과 r2 재확인(`build/def-g15-r3/review-pb-r2/report.md`)이다. pB는 계약 작성자이고 구현 작성자가 아니다. 셋째와 넷째는 rcy-claude-p9의 재정렬 확인 r1(`build/def-g15-r3/review-p9-r1/report.md`)과 r4 재확인(`build/def-g15-r3/review-p9-r2/report.md`)이다. 다섯째는 r5의 비작성자 검토(`build/def-g15-r3/review-root-r5/report.md`)다. 검토자는 root가 띄운 하위 검토자이고 r5 작성자(p9)가 아니다. 이 원문은 검토자가 직접 쓴 파일이 아니라 root가 저장한 사본이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 원문 셋째 줄의 'root 저장 메모'가 이를 밝힌다. 판정·지적·수치는 반환 본문 그대로이고 §1·§3·§4 표는 요지만 옮겼다. 실린 bytes는 판정 r4·r5·r8·r9·r11이 입력으로 적은 sha(`c9b194b62854292f`, `dfb0f8ec034478b8`, `5831a56f5763b4f3`, `cea08b6baf3639de`, `b315f5bbedfbb60c`)와 같다. 계약 단계의 비작성자 검토 둘(rcy-claude-pa의 계약 r1 검토와 r2 재확인, `build/def-g15-r3-contract/review-pa-r1/report.md`·`review-pa-r2/report.md`)도 검토자가 쓴 파일이지만 싣지 않고, 아래 증거 목록에 sha로만 적는다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`runs/…`, `tools/…`, `edits/…`, `overlap/…`, `r3/…`, `r4/…`, `r5/…`)는 작업 기록이며 저장소에 없다.

녹음 중 sealer가 쓰기를 따라가지 못하면 sealer FIFO가 차고, 소비자가 hand-off에서 기다리는 동안 capture queue가 넘쳐 새 block이 QUEUE_DROP gap(오디오 유실)이 된다. 유실은 정확히 계수됐지만 일어난 뒤에만 보였다. FIFO는 녹음과 무관한 고정 5 chunk였다. 2 s chunk 1트랙에서는 약 10 s 분량이지만 트랙이 늘거나 chunk가 짧으면 그보다 짧다. 정지는 worker join(최대 5 s) 뒤에도 sealer 일이 남아 있으면 `WRITER_ACK_PENDING`으로 실패하고, desktop은 `_ack_pending`(종료 확인 대기)을 남겼다(계약 r2 §1).

이 단위(계약 §9의 R3-C·H2·F·R3F-3)는 다음을 바꾼다. F: FIFO 용량을 녹음마다 C = clamp(⌈10 s × Σ(rate / chunk_frames)⌉, 5, 32)로 정하고 `RecordingService.seal_capacity`로 공개한다. `SEAL_CAPACITY`는 `SEAL_CAPACITY_MIN`(5)·`SEAL_CAPACITY_MAX`(32)로 바뀐다. H2: `health_snapshot()["storage_backlog"]`(RAM 전용, 건강 schema와 영속 기록 불변)를 더하고 단계 `level`을 준다. hand-off 대기가 0.5 s 이상이면 2다. 대기 오디오가 W1 이상이거나, 깊이가 C − K + 1 이상인 채 1 s가 지났거나, 래치 뒤 calm이 2 s 미만이면 1이다. 저장 실패나 알림 계산 실패면 null이다. W1은 max(2 s, 5 s, 가장 긴 트랙 chunk 길이 + 2 s)라서 48k·44.1k·32k는 5 s, 16k는 8 s, 8k는 14 s다(판정 r4, 부록 r5). 상태 줄은 고정 literal 세 개와 정수만 쓴다. 알림 계산은 사건 때 leaf 잠금 하나 안에서만 돌고 예외를 삼키므로, 녹음 경로를 멈추지 않는다(시험 전 고친 결함 2, H2-6). R3F-3: desktop 정지는 `WRITER_ACK_PENDING`만 자동으로 다시 부른다. 진행은 `registered`(등록 완료 수) 증가다. 마지막 진행에서 65 s(`STOP_RETRY_WINDOW`), 전체 120 s(`STOP_RETRY_CAP`), 또는 `cancel_stop_retry()`에서 멈추고, 그때는 전처럼 `_ack_pending`을 남긴다. 그 밖의 예외는 그대로 전파한다. R3-C는 시험으로만 back-pressure 아래 보존(저장 + 계수 = 생산, gap 좌표)을 고정한다. 제품 변경은 `recording.py` +244/−12, `status.py` +25, `desktop.py` +44/−1줄이다. 더한 제품 줄에 SQL 문·네트워크·파일 쓰기·로그·print는 없다(이 생성기가 확인). 닫기와 취소의 UI 연결, 경고 칸, 재시도 중 화면은 H2-UI 단위의 몫이다.

시험은 새 `tests/integration/test_seal_backpressure.py`(32행: R3-C 5, H2 14, P 2, F·R3F 11)다. `tests/integration/test_seal_mutex.py`의 U-LAT 11행은 `SEAL_CAPACITY_MIN`을 import하고 손 계산 C(1트랙 10, 2트랙 20)를 단언한다. `tests/integration/test_management_commit_isolation.py`의 case 11은 FIFO를 literal 5가 아니라 `seal_capacity`까지 채운다(판정 r3). `tests/ui/test_capture_start_ui.py`에서는 가짜 `FakeRecording`이 빈 `note_stop_retry`를 얻고(판정 r6 (가)), stop 갈래 두 행 G07-FIX1-WINDOW-03·ACK-03이 `STOP_RETRY_WINDOW`를 0으로 둔다. 사례는 `docs/testing/g15-seal-mutex-cases.md` §21이다(분모 43 = 새 32 + U-LAT 11). back-pressure 시험과 isolation 시험은 r5에서 다시 고쳤다(아래 r5, 사례 §21.6).

재시도 창 결정(판정 r6~r9): 판정 r6은 `test_capture_start_ui.py`의 199 실패(가짜에 `note_stop_retry`가 없음)를 가짜에 빈 메서드를 더해 풀게 했다. 그 뒤 남은 1행 WINDOW-03(가짜 stop이 늘 `WRITER_ACK_PENDING`을 내고 `_spin`으로 15 s를 기다림)은 65 s 창 때문에 실패했고, pA가 그 행에서만 창을 0으로 두었다(판정 r6 글자 범위 밖). 판정 r7은 이를 잠정 수락하고, 비작성자 확인이 그 행의 사례 뜻과 다른 행의 창 의존을 보게 했다. p9 r1은 WINDOW-03이 창 0에서 첫 실패 뒤 바로 올려 BASE와 같은 '제어 실패 뒤' 상태를 본다고 확인했다(창 0을 빼면 31.35 s에 실패). 그러나 ACK-03은 가짜 stop이 즉시 실패하고 진행이 0이라 매 실행 65.0 s 창을 다 쓴 뒤 올렸다(`_stop_clock` 읽기 75,799,843회, BASE 0.0 s, S3-1). 판정 r8은 ACK-03 stop 갈래에도 같은 처리를 하고 사례 뜻이 그대로임을 보이게 했다. r4(부록 r8)는 그 갈래에 3줄을 더했다. pA r4 실행에서 capture_start 모듈은 LF·CRLF 493 passed, 가장 긴 시험 1.00 s였다. 확인 변이 MA8(정지 실패에서 `_ack_pending = True`를 뺌)은 ACK-03과 WINDOW-03을 함께 죽였고, patch만 뺀 대조 ACK-03은 65.19 s였다. p9 r2는 같은 결과를 재현했다. 또 desktop을 쓰는 11모듈 1,621행의 `DesktopRecorder.stop()` 318호출에서 재시도 루프를 한 번 넘게 돈 호출이 0이고, 한 번 실패 뒤 바로 올린 것은 두 행뿐임을 보였다. pA는 r3 junit 77개(7,855 고유 시험)의 시간으로 같은 결론을 냈다. 판정 r9가 두 행의 창 0을 확정했다.

겹침 파일: 공개 사슬에서 R3 파일과 겹치는 것은 `tests/integration/test_management_commit_isolation.py` 하나다(`600d831` CI-TIMING-05-FIX, D08 순서 사건 고정). r4 판은 base `c8b9833` 판(`f133139d…`), ours 부모 판(= `600d831` 판, `c72f37b9…`), theirs R3 판(`304c62e2…`)의 3-way 병합본 `644751428ce5c504…`이고, -r2의 공개 판은 그 위에 r5 hunk 둘을 더한 `bf3bd0810ad3393b…`이다(아래 r5). 이 생성기가 `git merge-file`을 두 순서로 다시 돌려 모두 충돌 0이고 같은 병합본 bytes를 얻었다. 부모 대비 병합본의 바뀐 줄은 base 대비 R3의 바뀐 줄(+6/−5, hunk 5개)과 같고, R3 판 대비 병합본의 바뀐 줄은 base 대비 `600d831`의 바뀐 줄(+20/−1, hunk 6개)과 같다. 병합본으로 case 9·10·11과 D08이 LF·CRLF 4/4였고(pA r4, p9 r2 각각), 첫 판의 정확 tree 실행에서 모듈 전체가 통과했다. r5 bytes로는 아래 r5 실행에서 모듈 전체가 LF·CRLF로 통과했다.

후속 DEF-DESKTOP-RETRY-SPIN(이 단위 밖): desktop 재시도 루프는 시도 사이에 쉼이 없다(p9 r1 S3-2). 제품 경로에서는 `RecordingService.stop`이 시도마다 `_join_workers(timeout=5.0)`까지 기다리므로 바쁜 루프가 되지 않는다(판독, pB R1도 같음). 즉시 실패하는 경로(두 시험 가짜처럼)에서는 창이 끝날 때까지 core 하나를 쓴다. 판정 r8은 이것을 R3 밖 후속 후보로 두었고 제품은 바뀌지 않았다. 두 행의 창 patch는 그 루프를 시험에서 돌지 않게 할 뿐 루프 동작을 판정하지 않는다(부록 r8 R8-3).

r5와 다시 자르기(-r2): 첫 공개 판 `4eea3ec`(부모 `42e23f4`)의 CI(run 51608180631)에서 core3.13은 '3 failed, 32922 passed in 3620.31s (1:00:20)'로 끝났다. core3.11은 '10 failed, 32915 passed in 6547.14s (1:49:07)' 뒤 job이 120분 한도에서 취소됐다('The operation was canceled.'). 그 위의 CI-TIMING-06-FIX `dd16430`(run 51611141107)도 같은 R3 행으로 실패했다(3.13 '4 failed, 32921 passed in 4589.89s (1:16:29)', 3.11 '10 failed, 32915 passed in 6354.18s (1:45:54)' 뒤 취소). 이 생성기가 네 CI 로그에서 실패 행을 다시 셌다. 3.13은 R3C-2b-a·H2-1·H2-2이고 `dd16430`은 R3C-1a가 더 있다. 3.11은 그 넷과 H2-6-a, R3F-4-a, isolation I11(`DELETION_HISTORY_UNAVAILABLE`), seal_mutex G15-START 두 행, packet_split GS06-G 한 행(`4eea3ec` G-007, `dd16430` G-008)이다. 판정 `decision-ci-flake-r8`은 이를 기록된 flake가 아니라 DEF-G15-R3의 결함(시험 timing 가정이나 CI timing 아래 제품 동작)으로 읽었다. 그래서 main을 `42e23f4`에 두고 두 commit을 공개하지 않으며, 원인 분석과 r5를 rcy-claude-p9에게 맡기고 비작성자 재확인을 두었다.

원인(r5 보고 `7fdc9795`, 부록 r9 §1; 비작성자 검토 §1·§2가 행마다 같게 읽음): 실패는 시험 timing 가정과 그 연쇄이고, 제품 결함은 찾지 못했다. back-pressure 행은 소비자(writer)가 2 트랙 × 100 block/s 실시간 입력을 넉넉히 따라간다고 가정했다. CI에서는 소비자 자신의 block당 지연으로 capture queue가 먼저 넘쳤다(시험 분류로 latency 거부). 그래서 계획한 붙잡기 시간 안에 FIFO가 차지 않았고, back-pressure 거부와 단계 2가 없었다. CI의 R3-MEASURE 줄로 보면 실패한 R3C-1a·R3C-2b 측정 7개 모두 `pressure_rejections` 0, `first_level2_s` 없음이고 거부는 모두 latency 거부다. 3.11은 첫 거부가 1.88~2.02 s로 첫 sealer 쓰기(3.09~7.31 s)보다 앞이다. H2-6-a는 6 s 고정 구동이 첫 시계 사건을 2.0~2.74 s로 가정했다. R3F-4-a의 자식은 2 ms 간격(500 block/s)으로 넣어 CI에서 거부가 15·16개 났다(받은 수 = journal 315·314는 맞았다). I11은 R3가 case 11의 warm FIFO를 5에서 C(이 형식 10)로 늘린 탓에, 느린 runner에서 warm이 deletion history 권한 수명(검토: 30 s)을 넘겼다. 그래서 M1이 승인 단계 `_require_history`에서 `DELETION_HISTORY_UNAVAILABLE`로 거절됐다(제품 fail-closed, 설계대로). 그 실패 때 `profile_case`의 `finally`가 첫 `_join(actor)` 단언에서 끝나 `join_writer()`·`library.close()`를 건너뛰었다(main부터 있던 정리 순서). 남은 non-daemon worker `w0`·`w1`이 G15-START 두 행과 GS06-G 한 행을 깨고 interpreter 종료를 막아 3.11 job이 취소됐다.

정정(검토 S3-1): r5 보고 §1과 부록 r9 §0의 "3.13은 붙잡기 0.47~0.59 s 뒤에 시작한다."는 3.13 측정 셋 가운데 둘에만 맞는다. 이 생성기가 CI 로그의 R3-MEASURE로 다시 보았다. `4eea3ec` R3C-2b는 첫 거부 3.69 s가 붙잡기 시작 3.22 s의 0.47 s 뒤, `dd16430` R3C-1a는 2.66 s가 2.07 s의 0.59 s 뒤다. `dd16430` R3C-2b는 첫 거부 2.67 s가 붙잡기 시작 4.27 s보다 1.60 s 앞이다. 바른 문장은 "3.13에서 첫 거부는 붙잡기 시작의 1.60 s 앞부터 0.59 s 뒤 사이였다(측정 셋)."이다. 어느 쪽이든 back-pressure 거부 0, 단계 2 없음이라 결론은 같다.

r5(작성 rcy-claude-p9, 시험 2파일, 제품 bytes 0, 부록 r9 `73d28569` 봉인 2026-12-25T06:36:40Z 뒤): F1 stall-over 실행(R3C-2b-a·H2-1·H2-2)은 첫 sealer 쓰기를 `sleep(T_tol + 1.5)` 대신 새 `EventHold`로 붙잡는다. 해제는 'T_tol + 1.5 s가 지났고 첫 back-pressure 거부를 본 지 1 s' 둘 다이고(상한 120 s), 구동은 해제 뒤 3 s까지 늘린다(상한 150 s). F2 R3C-1a도 같은 `EventHold`로 붙잡는다(해제 '첫 back-pressure + 1 s', 상한 40 → 120 s). F3 H2-6-a는 '첫 unknown 표본 뒤 2.5 s'까지 구동한다(상한 60 s). F4 R3F-4-a의 자식은 넣기 전에 `queued_blocks < 192`를 기다린다(기한 60 s). F5 isolation `profile_case`는 M1(`armed[0] = True`) 앞에서 `library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}`를 단언해 권한을 새로 받는다. F6 같은 함수의 `finally`는 모든 actor의 `_join`을 모으고, 모든 recorder의 `join_writer()`와 store를 닫은 뒤 첫 실패를 다시 낸다. 단언은 back-pressure 123 = 123(같은 순서·글자), isolation 234 → 235(F5 하나 삽입)다(작성자 `check.json`, 검토 `ast.json`). R3C-2b-a의 하한 `first_pressure - stall_start ≥ 0.8·T_tol`, H2-1·H2-2의 순서, 보존 단언, R3F-4-a의 `rejected == 0`은 그대로다. 상한 쪽(계획 T_tol + 1.5 s 안의 손실)은 r4도 단언하지 않았다. 이 생성기는 `r5/candidate.diff`(`6720119a`)가 r4 back-pressure 파일(`c801d698`)과 r4 병합본(`64475142`)에 엄격히 적용되어 r5 두 파일을 낸다는 것을 다시 보았다. 곧 공개 isolation 파일은 r4 병합본 + r5 hunk 둘(`@@ -1534`, `@@ -1769`)이고, 검토의 `ast.json`·`trees.json`도 같은 r4 → r5 hash를 적는다. 부모 대비 줄 수는 back-pressure +1681(r4 +1619), isolation +19/−6(r4 +6/−5)다.

느린 모형과 측정 처리량(검토 S3-2): 처리량은 구동 동안 소비자가 받아 쓴 block 수를 구동 시간으로 나눈 값이다. r4의 고정 구동은 R3C-1a 20 s, stall-over 18 s이고, 실시간은 2 트랙 × 100 = 200 block/s다. CI는 R3-MEASURE의 거부 수로 (200 × 구동 − 거부) ÷ 구동을 쓴다. 이 식으로 CI 3.13은 116.4~143.2 block/s, 3.11은 76.1~84.9 block/s다. 검토 §1의 '3.13 약 116~143, 3.11 약 81'과 맞는다. 모형은 소비자 writer thread의 `ChunkWriter.append` 앞에 sleep을 넣는다. 처리량은 r4 tree 실행에서 잰다(r5는 구동을 사건까지 늘리므로 이 식이 맞지 않는다). 모형별 처리량(R3C-1a·stall-over, block/s)과 r4 결과는 다음과 같다. 지연 없음: 188.7·178.6(p9 `l0-r4-stall`, r4 통과). +3 ms: 156.1·175.8(p9 `s1-r4-bp-append3`, r4 실패 H2-1·H2-2·R3C-2b-a), 173.9·172.8(검토 `p-r4-append3`, r4 통과). +6 ms: 91.1·94.3(p9 `m-r4-bp-slow6`, r4 실패 H2-1·H2-2·H2-6-a·R3C-1a·R3C-2b-a), 126.2·131.7(검토 `p-r4-append6`, r4 실패 H2-1·H2-2·R3C-1a·R3C-2b-a). +10 ms와 coverage: R3C-1a 87.3(검토 `h-r4-append10-cov`, r4 실패 H2-6-a·R3C-1a). 그러니 +3 ms 모형의 stall-over 처리량은 172.8~175.8 block/s로 CI 3.13보다 높았다. 같은 모형에서 r4가 한 번은 실패하고 한 번은 통과했으므로, 이 모형의 판별력은 PC 부하에 달린다. 그래서 +3 ms를 'CI 3.13 모양'이라 부르지 않는다. CI 처리량 대에 든 모형은 +6 ms와 +10 ms + coverage(CI 3.11 대)다. 그 모형에서 r4는 CI와 같은 단언으로 실패했다. r5는 이 모형 모두에서 통과했다(p9 `m-r5-bp-slow3`·`m-r5-bp-slow6` 7 passed, 검토 `p-r5-append3`·`p-r5-append6`·`h-r5-append10-cov` 6 passed, 남은 worker 0). kill 자식 모형은 자식의 append에만 +12 ms를 넣는다(post-1 P-1: 넘침 문턱은 초당 약 112 block). r4는 실패했고 r5는 통과했다(검토는 +25 ms도 통과). I11 연쇄 모형(+15 ms, I11 행에서만)에서 r4는 I11과 G15-START 두 행이 실패하고 pytest 뒤 프로세스가 남아 420 s에 끊었다. r5는 11 passed로 정상 종료했다. 되돌린 변이 MF1(stall-over를 sleep으로)·MF4(흐름 조절 없음)·MF5(verify 없음)·MF5+MF6(정리도 되돌림)은 해당 모형에서 다시 실패했다. 검토의 F6 강제 실패(`edits/FORCE3.json`)에서 r5는 주입한 I09~I11만 실패하고 남은 worker 0으로 29.5 s에 끝났다. r4는 worker 4개가 남아 G15-START 두 행이 실패했고 90 s에 끊었다.

제품 변이 재실행(검토 S3-3): 시험이 바뀌었으므로 검토자가 r5 tree에서 변이 표의 제품 변이 다섯을 각자의 지정 행으로 다시 돌렸다. MC1(가득 찬 FIFO에서 기다리지 않고 writer를 멈춤)과 MC2(거부한 block을 `dropped_frames`에 더하지 않음)는 R3C-1a에서, MH1(단계 1 없음)과 MH2(깊이 래치 없이 hand-off 대기로만 단계 1)는 H2-1에서, MH6(알림 실패가 녹음 경로로 퍼짐)은 H2-6-a에서 죽었다(5/5 KILLED). 이 생성기가 `build/def-g15-r3/mutants/`의 다섯 편집을 r4 `recording.py`에 다시 적용해 실행 기록의 편집 hash와 같음을 보고, 각 junit에서 지정 행 하나가 실패했음을 확인했다.

비작성자 검토(root 하위 검토자, root 저장 사본 `b315f5bbedfbb60c`): ACCEPTABLE, OPEN S0 0 / S1 0 / S2 0 / S3 6. 검토는 행별 원인이 모두 일치하고(§1), 제품 결함이 없으며(§2), r4 → r5가 의미를 지킨다고(§3, 독립 AST) 보았다. LF probe 강건성(§4), F6 강제 실패(§5), 겹침(§6), CRLF r5 R3 3모듈 163 passed(§8)를 적었다. 판정 r11(`bada2adf`)이 r5를 받았다. `4eea3ec`의 CI 실패는 시험 timing 가정과 남은 worker의 연쇄이고 제품 결함은 아니라고 보았고, 공개 문서의 S3-1~S3-3과 후속 S3-4~S3-6을 정했다.

후속(판정 r11): S3-4는 F6의 남는 틈이다. `profile_case`에서 `recorder.start()`(1369행)부터 `try:`(1498행)까지의 실패는 F6의 정리를 거치지 않고, 실패 경로의 `join_writer()`는 기한이 없다. 사례 §21.6에 적었고 나중 시험 단위의 몫이다. S3-5 TEST-RESIDUAL-GUARD는 suite 끝에 남은 `recoryn-*` worker를 검사하는 guard다(r5 보고 R-2). GS06-G는 남은 worker에 여전히 약하다. CI 3.11 core 시간도 지켜본다. `4eea3ec` core3.11 로그에서 pytest 끝은 첫 로그 줄 뒤 110분 3초였고, 120분 한도까지 9분 57초 남았다(판정 r11 '약 9분'). S3-6 DEF-WRITER-THROUGHPUT은 R3 밖의 기존 제품 위험이다. CI급 디스크에서 2 트랙 소비자는 실시간의 40~70%만 처리했고 오디오의 30~60%가 QUEUE_DROP으로 계수됐다. fail-closed이고 보존되며 §17.2 C00이 받아들인 성질이지만, H2 알림은 sealer back-pressure만 다뤄 이 손실에는 사전 알림이 없다. block당 append 비용과 선택지는 그 단위가 잰다.

공개(판정 r11): -r2는 `4eea3ec`과 같은 아홉 경로다. 제품 세 파일, `test_seal_mutex.py`, `test_capture_start_ui.py`는 r4 bytes이고 `4eea3ec`의 blob과 같다. back-pressure와 isolation 시험은 r5 bytes, 사례 문서는 r4 문서 + §21.6, 이 검토 문서는 `4eea3ec` 판에 r5를 더한 것이다. 부모는 C4/G-P09a 사슬의 그때 맨 위 `1872e6c`(C4-LOCK r5.1, 판정 r11의 첫째 선택)다. `4eea3ec`과 `dd16430`은 공개하지 않는다.

- 계약과 봉인: rcy-claude-pb가 계약 r1·r2를 썼다. pA 계약 검토(`a1eb8ad3`, CHANGES_REQUESTED S2 1·S3 6) 뒤 판정 r1(`d85cb93b`)은 `test_seal_mutex.py`를 파일 집합에 넣고 `SEAL_CAPACITY`를 하한 상수 `SEAL_CAPACITY_MIN`과 녹음별 공개 값으로 정했다. pA 재확인(`fe970779`, RECHECK_PASS, 관찰 O-1~O-5) 뒤 판정 r2(`22a3eb98`)가 계약 r2를 받고 `recording.py` 직렬 순서를 G-P08b → 이 단위 → DEF-G15-R1로 정했다. pA가 코드·시험 전에 `build/def-g15-r3/case-space.md`(`8a20beab…`, SD-1~13이 O-1~O-5를 닫음)를 봉인했다. 부록 r1(시험 작성 전)·r2(가벼운 실행 뒤)·r3(BASE 측정 뒤)·r4(판정 r3)가 뒤따랐고, `sha256.txt`의 봉인·부록 hash가 지금 파일과 같다. 판정 r3(`74623a6c`)은 case 11을 파일 집합에 넣었다. r5의 부록 r9는 p9가 시험 변경 전에 봉인했다(봉인 기록의 hash가 지금 파일과 같다).
- 구현 검토(pB R1, `c9b194b6`, CHANGES_REQUESTED S2 1·S3 3): 녹음 경로는 안전하다고 보았다. PB-R3-04(S2)는 계약 SD-9의 W1 고정 5 s 때문에 16 kHz·8 kHz 장치가 정상 녹음 중에도 유실 경고를 낸다는 것이다(probe 알림 비율 0.41·0.20). PB-R3-01은 H2-3 calm 기준점의 흔들림, PB-R3-02는 시험 전 고친 결함 1(래치 순서)을 지키는 행이 없다는 것, PB-R3-03은 변이 MH2가 `_settle`의 깊이 래치를 남겨 지정 행 H2-1을 통과한다는 것이다. 판정 r4(`dd0ee557`)가 SD-9 (a)안(W1에 가장 긴 트랙 chunk 길이 + 여유)과 행 추가, 세 S3 고침을 정했다. r2는 부록 r5를 코드보다 먼저 두었다. pB r2 재확인(`dfb0f8ec`, ACCEPTABLE S3 0)은 낮은 표본율 알림 0(16k·8k), 16 kHz 실제 정체 경고(정체 시작 + 4.84 s), H2-3 3/3, H2-14의 PB-R1 검출, 완성한 MH2의 H2-1 검출을 재현했다. 판정 r5(`cf09f31b`)가 r2를 받았다.
- HEAVY와 재정렬(pA): r2 bytes HEAVY에서 MH7이 살아 부록 r6이 H2-7 판정식을 강화했고, 그 r6 bytes에서 변이 26이 모두 죽었다. 관련 회귀 g3에서 `test_capture_start_ui.py`가 199 실패해 판정 r6이 나왔다. 그 뒤 `c8b9833`(G-P08b 공개 commit) 위로 `recording.py`·case 11 파일·문서 §21을 다시 만들었다(`r3/`). p9 r1이 `recording.py` 재정렬을 독립 3-way 병합으로 재현해 같은 bytes를 얻었다. 재정렬 HEAVY 중 H2-6이 CRLF에서 벽시계 판정 때문에 1회 실패해 부록 r7이 사건 기준으로 고쳤다. 최종 bytes로 `test_seal_backpressure.py` LF×3·CRLF×1(매회 13 + 9 + 10), `test_seal_mutex.py` LF×3·CRLF×1(매회 104), 변이 26/26 KILLED(기대 누락 0), 관련 회귀 53모듈 LF·CRLF(g1a 1,614 / g1b 836 / g2 1,006 / g3 2,387 / g4a 235 / g4b 317 / g5 1,191 / g6 133), 정적 검사(ruff, format 276, mypy 103)가 통과했다. LF 1회차 rest-a 묶음 하나는 다른 세션의 pytest와 겹친 디스크 경합(`latency_rejections` 230~1,166)으로 H2-1·H2-2·R3C-2b가 실패했고, 사례 문서 O-2 기준으로 무효 처리해 다시 돌려 통과했다(뒤의 CI 실패와 같은 모양이다). 이 생성기가 이 실행 기록 전부의 base·overlay hash·결과 줄을 다시 확인했다.
- 판정의 흐름: 판정 r7(`18efe3cc`) WINDOW-03 잠정 수락 → p9 r1(`5831a56f`, CHANGES_REQUESTED S3 2) → 판정 r8(`63ef9a97`) ACK-03 고침, S3-2는 단위 밖, 겹침은 병합본 → r4(부록 r8 `d38ad7a4`) → p9 r2(`cea08b6b`, ACCEPTABLE S3 0) → 판정 r9(`ef00737e`) r4 수락, 두 행의 창 0 확정 → 판정 r10(`843b7d85`) 첫 판 `4eea3ec` 공개 → CI 실패, 판정 `decision-ci-flake-r8` → r5(p9) → r5 검토(root 하위 검토자, ACCEPTABLE S3 6) → 판정 r11(`bada2adf`) r5 수락, -r2.
- 부모 대조: 부모 `1872e6c`는 main `42e23f4`(U2-FOLLOWUP-S3) 위 공개 사슬 4개의 맨 위다(오래된 것부터).
  - `22efcfb` docs: refresh the release checklist and product results after L-P08(C4-DOCS -r2)
  - `76f5c1d` docs: re-pin the G09 case line evidence after the U2 publish(AM-3)
  - `10820e2` feat: judge open format versions, G1U policy and record context(G-P09a a-1)
  - `1872e6c` build: lock development requirements to wheel hashes(C4-LOCK r5.1)
  - `git diff --name-only 42e23f4 1872e6c`의 16경로는 이 commit의 경로와 겹치지 않고, 그 사이 어느 commit도 이 commit의 경로를 바꾸지 않았다. 그래서 이 commit의 아홉 경로의 부모 blob은 `42e23f4` blob과 같다(`tests/integration/test_seal_backpressure.py`와 이 검토 문서는 둘 다 없음). 그 16경로 가운데 제품은 `src/recoryn/schema.py` 하나(G-P09a a-1)이고, 시험 3개는 R3 제품을 쓰지 않는다. CI·설치 쪽은 `.github/workflows/core.yml`, `requirements-desktop.txt`, `requirements-dev.txt`, `requirements-release.txt`(C4-LOCK: 개발 의존성의 hash 잠금 설치)다. 나머지는 문서다.
  - `c8b9833`에서 `42e23f4`까지는 merge 없는 commit 10개가 있다(오래된 것부터).
    - `9793644` test: pin the torn-descriptor recovery result to the descriptorless one
    - `bb1192a` docs: record the G04-F3-HOLD closure
    - `97a584f` feat: announce a new unselected machine transcript
    - `28fd955` fix: keep a health bound's own deferral resolvable
    - `4bac3b4` test: take the stage-13 crash image on a deferred health write
    - `600d831` test: pin the D08 fence-first order with an event
    - `5a18f79` test: collect Qt test leftovers on the GUI thread after each test
    - `5f90435` fix: let the live view follow a settings change during recording
    - `b14bf09` fix: renew a nearly expired deletion receipt in management work
    - `42e23f4` test: pin the U24 D stall to the capture request and add stall rows
  - R3 파일 가운데 `src/recoryn/app/recording.py`, `src/recoryn/app/status.py`, `src/recoryn/app/desktop.py`, `tests/integration/test_seal_mutex.py`, `tests/ui/test_capture_start_ui.py`, `docs/testing/g15-seal-mutex-cases.md`의 부모 blob은 `c8b9833` blob과 같고, `c8b9833`부터 부모까지 어느 commit도 이 경로를 바꾸지 않았다. `tests/integration/test_management_commit_isolation.py`를 바꾼 commit은 `600d831` 하나다. `r4/candidate.diff`(`a729df15`)는 `c8b9833` blob 위에 그대로 적용되어 r4 여덟 파일을 낸다. 부모에서 옛 이름 `SEAL_CAPACITY`를 쓰는 파일은 R3가 바꾸는 `recording.py`와 `test_seal_mutex.py`뿐이다(back-pressure 시험은 BASE용 `getattr` 대체 하나만 그 이름을 읽는다). 부모 대비 줄 수는 `src/recoryn/app/recording.py` +244/−12, `src/recoryn/app/status.py` +25/−0, `src/recoryn/app/desktop.py` +44/−1, `tests/integration/test_seal_backpressure.py` +1681/−0, `tests/integration/test_seal_mutex.py` +6/−2, `tests/integration/test_management_commit_isolation.py` +19/−6, `tests/ui/test_capture_start_ui.py` +10/−0, `docs/testing/g15-seal-mutex-cases.md` +257/−1(합 +2286/−22)이고, 이 검토 문서는 새 파일이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다.
- 실행 tree와 부모: r1~r4의 작성자 실행과 p9 두 확인의 실행은 `c8b9833` + R3 파일 위였다(pB 두 검토는 그 전 `813f35b` + r1·r2 후보 위). `c8b9833`과 `42e23f4` 사이에는 제품 경로 4개(`src/recoryn/app/ai.py`(`5f90435`), `src/recoryn/storage/library.py`(`28fd955`·`b14bf09`), `src/recoryn/ui/a11y.py`(`97a584f`), `src/recoryn/ui/content.py`(`97a584f`·`5f90435`))와 TEST-QT-LIFETIME-01(`5a18f79`)의 루트 `tests/conftest.py`가 다르다. 첫 판의 정확 tree 실행, r5 실행, r5 검토 실행은 모두 `42e23f4` 위였다. 이 commit의 부모 `1872e6c`는 거기서 위 16경로가 더 다르다. R3의 관련 회귀 선정 규칙(`RecordingService` 또는 `recoryn.app.recording/desktop/status` 사용)에 드는 시험 가운데 `c8b9833` 뒤 바뀌거나 새로 생긴 모듈 10개(`test_append_durability_crash.py`, `test_append_fencing.py`, `test_deletion_history_authority.py`, `test_deletion_history_races.py`, `test_finalize_receipt.py`, `test_health_deferral_resolution.py`, `test_live_scope_follow.py`, `test_unfinished_recovery.py`, `test_desktop_ui.py`, `test_gsp03a_transcript_export_ui.py`)는 r4 제품과 함께 첫 판의 CI(두 Python)에서 실패 없이 돌았다. 이 정확 tree(부모 `1872e6c` + 이 commit)의 실행은 없고, 이 commit의 CI가 처음이다.
- 첫 판의 정확 tree 실행(판정 r9·r10, r4 bytes): 부모 `42e23f4`(tree `0aec479e9e`)의 `git -c core.autocrlf=false archive`에 r4 공개 여덟 파일(r4 후보 일곱과 병합본, `4eea3ec`의 blob과 같음)을 sha 확인 뒤 얹었다. pytest 한 process, LF, `-B`, `-W error::ResourceWarning`, `QT_QPA_PLATFORM=offscreen`, Python 3.13.1이다. 시작 조건은 여유 RAM·commit 각 6 GB 이상과 다른 Recoryn pytest 0이었다(기다림 3537 s, 시작 때 11.1 GB·6.18 GB). 실행 중 60 s마다 본 process 목록에 다른 세션의 Recoryn pytest process가 18개 있었다(디스크·CPU 경합이 있는 상태의 한 번). 결과는 `test_seal_mutex.py` 104 passed, `test_seal_backpressure.py` 32 passed, `test_management_commit_isolation.py` 27 passed, `test_capture_start_ui.py` 493 passed(합 656, 실패·오류·건너뜀 0, 860.3 s)이고, ACK-03 0.00 s, WINDOW-03 0.20 s였다. 부모의 루트 `tests/conftest.py`(TEST-QT-LIFETIME-01 `5a18f797`)가 이 실행에 들었다. 실행기 `build/def-g15-r3/publish/run_exact_tree.py`, 요약 `build/def-g15-r3/publish/exact-run/summary.json` `ef7ed5eb4bfda8c7`이다. 이 실행은 r5 전 bytes의 것이고, 같은 tree에서 CI는 위처럼 실패했다(로컬 통과와 CI 실패의 차이가 host timing이라는 판정 r8의 근거).
- r5 실행(p9, 22회, 한 번에 하나): tree는 `git archive 42e23f4`에 R3 r4 6파일과 isolation(r4 병합본 또는 r5), back-pressure(r4 또는 r5)를 hash 확인 뒤 얹은 것이다(`r5/tools/run.py`, `-W error::ResourceWarning`, offscreen). r5 bytes로 R3 4모듈이 LF·CRLF 각 656 passed(각 14분 40초)였고, 관련 회귀 5모듈(packet_split, track_health, desktop_independent, append_fencing, unit desktop)이 LF 719 passed였다. 나머지는 위 모형·변이 실행이다. 시작 직전 여유 RAM 16.16~20.89 GB, commit 6.58~11.56 GB였다. 검토자 실행(17회)은 같은 방식의 r4·r5·r5 CRLF tree 위였다(r4 tree는 `4eea3ec`과 576파일 blob 단위로 같음, 검토 `trees.json`). 이 생성기가 두 사람의 실행 기록 전부의 tree 종류, 얹은 파일과 편집 hash, 결과 줄을 확인했다.
- 사례 문서: 부모의 `docs/testing/g15-seal-mutex-cases.md`는 `c8b9833` blob 그대로다. 공개 문서는 순수 덧붙임이 **아니다.** §12.1 '구현'의 한 줄(`SEAL_CAPACITY=4` FIFO) 끝에 '(PART1 당시 값. 이후 5, DEF-G15-R3부터 형식별 C: §21)'을 줄 안에 끼우고, 문서 끝에 §21(`r4/doc_section21.md`)을 덧붙였다(r4, 판정 r10이 받음). 이번에는 그 r4 문서 끝에 §21.6을 덧붙였다. §21.6은 공개 생성기가 쓴 짧은 머리(덧붙인 방식, 바뀐 행 F1~F6, S3-1 정정, S3-4 남는 틈) 뒤에 r5의 부록 r9와 봉인 뒤 관측 기록 1을 바이트 그대로 잇는다. 머리의 문장은 작성자가 아니라 root 쪽 생성기의 글이다. 부모 대비 +257/−1줄(r4 문서 +117/−1에 §21.6 140줄)이다. 이 생성기가 부모 bytes에 한 줄 교체와 §21을 적용해 r4 문서와 bytes가 같음을, 공개 문서가 r4 문서로 시작하고 두 원문을 순서대로 한 번씩 담음을 확인했다.
- 실행 조건 정정: 작성자 r4 보고 §2의 실행 줄은 `-W error::ResourceWarning`을 적었다. 그러나 r1~r4 작성자 runner(`tools/run.py`, `r3/tools/run.py`, `r4/tools/run.py` `b8c2e8bb`)는 그 인자를 pytest에 넘기지 않고, `r3/runs/`·`r4/runs/` 실행 기록의 `pytest_args`에도 없다(이 생성기가 확인). pB 두 검토, p9 두 확인, r5 작성자·검토자 runner는 넘겼다. 모듈 전체가 그 조건으로 돈 것은 r4 bytes에서는 첫 판의 정확 tree 실행, r5 bytes에서는 r5 실행이다.
- 검토자와 작성자: 실린 처음 네 검토의 검토자(pB, p9)는 r1~r4 작성자(pA)가 아니다. pB는 계약 작성자라 계약 빈틈 PB-R3-04를 자기 누락으로 적었다. 계약 검토 둘의 검토자 pA는 구현 작성자다(계약 작성자 아님). r5의 작성자는 p9다(r5부터 이어받음). p9는 r1·r4의 재정렬 확인 검토자였고, r5는 root 하위 검토자(다섯째 검토)가 보았다. 그 검토 원문은 root가 저장한 사본이다. 모두 Claude이므로 D06 예외다. p9 r2 R-1: pA가 이전 판 사본 `build/def-g15-r3/candidate/tests/ui/test_capture_start_ui.py`를 r4 bytes로 덮어써 그 폴더의 r6 기록 hash와 맞지 않는다. `r3/candidate/`는 그대로라 r3 기록의 추적성은 남는다.
- 미검증: 실장비(실제 16 kHz·8 kHz 장치 포함), 느린 디스크와 실제 CI runner의 block당 지연 분포(모형은 sleep이다), Python 3.11 로컬, 이 정확 tree의 실행(이 commit의 CI가 처음이다). 부모 사슬에서 바뀐 `src/recoryn/schema.py`(a-1의 private 순수 함수, 아직 부르는 곳 없음) 및 C4-LOCK의 hash 잠금 설치(CI 환경이 첫 판 때와 다를 수 있음)와 함께 R3가 돈 적은 없다. r5 bytes로는 R3 4모듈·관련 5모듈·모형·변이 9개(MF 4 + 제품 5)만 돌았다. 나머지 suite, 관련 회귀 53모듈, 변이 26 전체는 `c8b9833` tree에서 r4 bytes로만 돌았다. r5의 사건 해제에는 상한(120 s, 150 s, 60 s)이 있어 그보다 느린 runner에서는 크게 실패한다. H2 행은 디스크 경합에 약하다(§21.5). R3F-2는 봉인 비용이 약 1 s인 느린 runner에서 흔들릴 수 있다. T_tol 기준점의 여유는 1.5 − p다(§21.3). 정지 재시도 중 화면과 닫기 연결은 H2-UI, 건강 thread의 `WRITER_ACK_PENDING` 구분은 DEF-G15-R1의 몫이다. p9의 동작 스캔 밖 16모듈은 시간 근거만 있다(p9 r2 R-2). 재시도 루프의 쉼은 DEF-DESKTOP-RETRY-SPIN, 후속 S3-4~S3-6은 위와 같다. Windows 실장비 검증은 하지 않았다.

- 구현 비작성자 검토 R1(rcy-claude-pb, root 배정 r160, CHANGES_REQUESTED S2 1·S3 3, 검토자가 쓴 파일): `build/def-g15-r3/review-pb-r1/report.md` SHA256 `c9b194b62854292f5ab5b39b1b96ebd303305adc5c5f659e0b31ec4b55336022`.
- r2 재확인(rcy-claude-pb, root 배정 r175, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/def-g15-r3/review-pb-r2/report.md` SHA256 `dfb0f8ec034478b853abc01d4382eff4e3a9173aee5a0397e7634bd228ec8558`.
- 재정렬 비작성자 확인 r1(rcy-claude-p9, root 배정 r227, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일): `build/def-g15-r3/review-p9-r1/report.md` SHA256 `5831a56f5763b4f32c0a658c6e07ed1a5e801c6f467b0b5919d59a994e5517fd`.
- r4 재확인(rcy-claude-p9, root 배정 r234, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/def-g15-r3/review-p9-r2/report.md` SHA256 `cea08b6baf3639de48cc1673bb01d6249112a12fdeaf19c998ef5185b66d60db`.
- r5 비작성자 검토(root 하위 검토자, ACCEPTABLE S3 6, root가 저장한 사본): `build/def-g15-r3/review-root-r5/report.md` SHA256 `b315f5bbedfbb60c0c3a149931dd48f436c80044ad34ce06b46e05d22d2c18a4`.
- 작성자 증거, 싣지 않은 검토, 판정, 실행 기록, CI 로그: `build/def-g15-r3-contract/r2/contract.md` `b6e0ebf36f70ba9eebaa44ff9896ebd0a36334de6a33a69cecb3f39b6047fcc7`, `build/def-g15-r3-contract/r2/cases-plan.md` `d569e106f144ed61e149f76e4f60279152ccee7454fbce2704571e96c1ffcdbc`, `build/def-g15-r3-contract/review-pa-r1/report.md` `a1eb8ad33a7b544da9f621c9582cd47788c694b8cca60a6086c9ab8a41612922`, `build/def-g15-r3-contract/review-pa-r2/report.md` `fe9707799d8b21f948c785e5a34d5e12e0b250ca0b35a33dc1bc877d37b36dea`, `build/def-g15-r3/case-space.md` `8a20beab5f80c78dfcada17acc9f502b69a40f59d5afa5948c380ad7663b3bad`, `build/def-g15-r3/case-space-addendum-r1.md` `26fa8d57a6ca8929597577d34edffc5f6cf11ee7b55169415e35afd0a1bea2af`, `build/def-g15-r3/case-space-addendum-r2.md` `b8643924182fc2a6cd2af92464fd0f201731a9c35622aba0472ef55d8d4c2c7e`, `build/def-g15-r3/case-space-addendum-r3.md` `ff8cb0bc44eb26cdef48e2edb4ca40c6e2e9e8060ff79ad33d0c619e59e64ab6`, `build/def-g15-r3/case-space-addendum-r4.md` `6c9b40a9dd506524a15a202044d260dfc0f2db8065a3af06b41b227c56062b27`, `build/def-g15-r3/sha256.txt` `28c6fefcdf032b1a9bbad954a7c6012558638839efb30af01bb193ba62c0e4ca`, `build/def-g15-r3/heavy-request.md` `75a570fd42575c136c2addb4fc2c36a430564b4c9362afd02b2f72dced3b9087`, `build/def-g15-r3/r2/case-space-addendum-r5.md` `cf7838bb9e7c9439699f9adb2fe9166a7c0d0873301f6f81f9a4d29525149db2`, `build/def-g15-r3/r2/report.md` `4c5724c41a13b83d2d8e919c0424c581a8e8bac57a15e2d5c0baf6c7670b3a7b`, `build/def-g15-r3/r2/case-space-addendum-r6.md` `0131f583aa7da8c2bb72e5007eedc85bfa87c8a620c046b498899222d45871d8`, `build/def-g15-r3/report.md` `24e474ffb9d37c4d3e51de1667b4e1e58157ff6965f04f620ecebcf62bcac9c2`, `build/def-g15-r3/r3/case-space-addendum-r7.md` `422253385758ac842817fdbf357340b4e7e1de6f65adb7f9a9a8b001915fa41b`, `build/def-g15-r3/r3/sha256.txt` `86007e814ce2125db3cd24cf02809b8eb8a52e2e1e69f87edae252cad8ffeaf2`, `build/def-g15-r3/r3/candidate.diff` `915de876d67210cf98605a722be0ca865f937415c3950719c2f0306484cd3d37`, `build/def-g15-r3/r3/tools/resequence.py` `5aaf04f11f0a35464e7554e9aa19a22609c83d6019e7584d96c87732ad610228`, `build/def-g15-r3/r3/tools/run.py` `8e6e7946baf8e804d578a7ebb250a400040192362b58f1314e8c6358843c5fc8`, `build/def-g15-r3/r3/doc_section21.md` `7bbcdd904b2a96107cdf15fc170dd9735108d7da42e6e81f0d09c4fc8477d010`, `build/def-g15-r3/r3/mutants-r3mb1a.json` `7f86c5c6d7bd013068f20a76d1f1f56dd13fe808f2174419697ab834b6dd1ec5`, `build/def-g15-r3/r3/mutants-r3mb1b.json` `6a37911978f15dca4a1df6de5ff44bfc41f26023c3f966e08a017b41ebc5c4e4`, `build/def-g15-r3/r3/mutants-r3mb2a.json` `dd377160682e6c5bbc9444f8058218662ea40850a111e843af4f7cccc8041fec`, `build/def-g15-r3/r3/mutants-r3mb2b.json` `474b571eff939d69105e3b7c7add9358fcf4359e651fe592bd3503043fc02213`, `build/def-g15-r3/r3/mutants-r3mb3.json` `3c4a2401d1458a53aad934949dea711fc3725dabf6ef8fba5464f9303fa30ca8`, `build/def-g15-r3/tools/apply_csu.py` `10ce7aa4a05617858d8447009ec9ec1a3561aa2d769b74dbb78ce3a1611dd092`, `build/def-g15-r3/r4/case-space-addendum-r8.md` `d38ad7a424cfa2ee3d8d22e299e4c57d7b5c2782d5fc23d820de6a54149c520c`, `build/def-g15-r3/r4/report.md` `4ef353c87efff01d6dc1e64a0a587dfe8144a5088eec012bdab2fdd84594e723`, `build/def-g15-r3/r4/sha256.txt` `1a98b2396880f09b955604e04e01bb9046776d7ce4deb3363395e463f6b1b014`, `build/def-g15-r3/r4/candidate.diff` `a729df1571ed504317217ac086cbdd8e5778f3f995f49bc663561931d7bdfd38`, `build/def-g15-r3/r4/doc_section21.md` `69275c161dbacc7b618cbfbfb34df9fca9e6be201d8847f976645af4386ea1e8`, `build/def-g15-r3/r4/tools/resequence.py` `5fe3d17b2152ec77ea77ffd57ff9e50d94d2b6de0e2abbe1dd10a8eb80a4debd`, `build/def-g15-r3/r4/tools/run.py` `b8c2e8bb9b834cb5957dfa5b42cd0afb63159241017c2784ff2cefd75b644436`, `build/def-g15-r3/r4/edits/MA8.json` `7f5c8a321ea0cf5f1a15560c7d1b0d9ecfb52e8c3d181cbca6ec1eaa3d6351b2`, `build/def-g15-r3/r4/edits/A03-NOPATCH.json` `92a55e39b3e586fd39d1592d3abd644c9f8f965b3d569fe07a696be03dcb8bd0`, `build/def-g15-r3/r4/merge/test_management_commit_isolation.600d831c+R3.py` `644751428ce5c50493d6e8ed50e90a6ca16795a2b8ea9e86ba507766be265a4f`, `build/def-g15-r3/review-pb-r1/tools/run.sh` `2433aaa73e573bed3c8f647518ad89e14bd1dbd45b6644039531fcc208a20976`, `build/def-g15-r3/review-pb-r1/tools/PB-R1.json` `fcf88dc3d7048ead2f9fc93a4850ce9a7a03130aad249a56abdc5cb28e52b052`, `build/def-g15-r3/review-pb-r1/tools/probe_lowrate.py` `f3af707cfee51263f0fec39d3882094595adb98ee6b7e2f57b930cff83a3a4f3`, `build/def-g15-r3/review-pb-r2/tools/run.sh` `b01b95d9c9cd6d81e52fbd39cfb5ed6e30c0eda4b6920c1644efaf5ed774fabe`, `build/def-g15-r3/review-pb-r2/tools/probe_lowrate.py` `3359ffb7b2c4ce1d1dce2aac320663d951329348cd17bbb01047703cb2141d7f`, `build/def-g15-r3/review-pb-r2/tools/probe_mixed_stall.py` `38ff81aa538cde8e2aee593e285ee08e1f1798c94fffcca6793448de6ffcdb4e`, `build/def-g15-r3/review-p9-r1/check.json` `4b160e818c1a64a358929dc124aac5d9f33789dc05b495917bb2cc73e29fe66b`, `build/def-g15-r3/review-p9-r1/tools/run.py` `b6362893cbee21f139702df0a398922baa27bf81338cc123f1ce754140b73709`, `build/def-g15-r3/review-p9-r1/tools/p9_retry_probe.py` `85f48a9e91794e671a68cc228a10ce69c450c4a652dfb256c3d34448b66a2312`, `build/def-g15-r3/review-p9-r1/edits/W03-NOPATCH.json` `2522b7eb165998790a121b7739e90a39e8722accf931737bc9799bf7e44d236a`, `build/def-g15-r3/review-p9-r1/edits/A03-WIN0.json` `6904032890b1c9bdac2383d8c0011d978384094d9d7748949195d2292d84e625`, `build/def-g15-r3/review-p9-r2/check.json` `41aaa30b221857245e0a892bcbd1801552577592cf17ea9b97f19e261fd8a824`, `build/def-g15-r3/review-p9-r2/tools/run.py` `f66ea1873243f70767bbd5cf8197d2c32d8a3229df439d99d009e904e22ce742`, `build/def-g15-r3/review-p9-r2/tools/p9_retry_probe2.py` `4c8bff45a2370965c207ecd6cf0719145d66b8fe8ef3a43a0c84dd8e1c36dce6`, `build/def-g15-r3/review-p9-r2/light.log` `ff6350745ee7a23bc2f0c0b29cceb1bfb4e33f995ddd2fd11628561949604208`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/def-g15-r3-contract/decisions-r1.json` `d85cb93b10b8be819c8cbd513f63aa40dc9a672fe5e19f4a869d92d017bdf5d0`, `build/def-g15-r3-contract/decisions-r2.json` `22a3eb98977fbd43b7b0785046070a3195f32531e38d7955ed1b3872ff54a1e4`, `build/def-g15-r3-contract/decisions-r3.json` `74623a6c889d1e09baed508045b3ca5bb23de09a0f7261043fc78dbf748826a2`, `build/def-g15-r3-contract/decisions-r4.json` `dd0ee5579975f82c51be517f5121ad913bb071d2cf8f39db3338e7fa2a5baffc`, `build/def-g15-r3-contract/decisions-r5.json` `cf09f31b7d49b559a7aa88e67f63ca0e6d0105dbdaced3a75a85d6ae4138bb66`, `build/def-g15-r3-contract/decisions-r6.json` `0700a4f9d457be39235e4e51864cacbb348e302ea93b9e8ce0a149dc5d1bb236`, `build/def-g15-r3-contract/decisions-r7.json` `18efe3ccc208e755fa744fee2fa67d5f73e7f32bc7eaf55749e54a00725c3a39`, `build/def-g15-r3-contract/decisions-r8.json` `63ef9a977e3fd1af50a0bde6611855a443cb03663d7876dce6483a10a19a125e`, `build/def-g15-r3-contract/decisions-r9.json` `ef00737edc0871e57dec67c8e4f4f34de731d089e387d865be6245c91f3806bf`, `build/def-g15-r3-contract/decisions-r10.json` `843b7d85d107ceb16896e2f5773540fe64ebf4dc74b03a7a9c5b0d21178236a0`, `build/def-g15-r3-contract/decisions-r11.json` `bada2adf93ef9ed96d0934c7d95d3ea2e063bc99c852b5546d82871d7ac92c9d`, `build/def-g15-r3/publish/make_publish.py` `54715dba4f31ea1032f58e518abc1c79b1597a1e5f7e53c2b974603290766a1b`, `build/def-g15-r3/publish/message.txt` `1917630a61c8cd9eda3329cb9c165d42f022c0bf8f1f5dc7192b6831e61e3b67`, `build/def-g15-r3/publish/publish-spec-result.json` `d154b1afb2d8821a2109b6a2671ec3aeee4abba10c4535d2cef68f98b2e89953`, `build/def-g15-r3/publish/run_exact_tree.py` `79b3777de89fac94190da3ff72d27042c9f77f37ca1763247f09ef8baf9d32a4`, `build/def-g15-r3/publish/exact_driver.py` `df00e60ce8952988c67d6410ee09a95be71988e99a92d0335f7d601e61191b4a`, `build/def-g15-r3/publish/exact-run/summary.json` `ef7ed5eb4bfda8c7dd8303fc4af79d4b02865cda3a2926b8be46315a58ee6f8c`, `build/def-g15-r3/publish/exact-run/origin.json` `954f40eb9f9d4ac74ac39b34ef9339b2f6dbc27cf1f1c2d7678c720422d6d044`, `build/def-g15-r3/publish/exact-run/junit.xml` `e997fe18ab9b25526cf8e034c1d9a20258b6e8d8135480e016733d7ed0b77246`, `build/orchestrator-resource/decision-ci-flake-r8.json` `1f528b2051794cf08605ee16a9d0f3bf92377104862c07ea242358260821422c`, `build/ci-evidence/4eea3ec3-core311.log` `485ec3c29d0ad946c5625a180ee88c0b0993adeba090c59ad443e5450329e38f`, `build/ci-evidence/4eea3ec3-core313.log` `113770d6ac8fd5b8ab3d776b8a96069a60694bdc7f7b480b3862d8dd6a9a3175`, `build/ci-evidence/dd16430c-core311.log` `aa07e75b13ef8087e2f161c83810a955bdf48affafcfe2ec889e4e390445106b`, `build/ci-evidence/dd16430c-core313.log` `0d4955e0d9dd2f7c7e4e7b7ebaa6528d8054c673d986f3de81d7c78697cea7a8`, `build/def-g15-r3/r5/report.md` `7fdc9795635b803854c9207cdc7822c5eccd73a666e151f6754b524062531938`, `build/def-g15-r3/r5/case-space-addendum-r9.md` `73d2856953a377a8434756b9ec964b1a36f9dcab442fc6852d4c4289c415c5b9`, `build/def-g15-r3/r5/case-space-addendum-r9-seal.txt` `85829ac59e62f4c7115eaadb2f60cd009ae9b2c877cfcfe417348f947a225e94`, `build/def-g15-r3/r5/case-space-addendum-r9-post-1.md` `d27b6015bddf52fb0d00b070db7a80b32214b27071f5a517d77a42faed7d0525`, `build/def-g15-r3/r5/candidate.diff` `6720119a4e913b5b69d43d0503594c4c123917b76a84a659b7a3b8459c562abb`, `build/def-g15-r3/r5/check.json` `14dd73337e23342a15b53868265369e58755ce7b22c5429d4151679cdf3d49e8`, `build/def-g15-r3/r5/tools/run.py` `1b084fdd179ca60e21ff3fe66a940574d32e96a36389fa6457f57d0c859e2fbb`, `build/def-g15-r3/r5/tools/r5_probe.py` `c391da7075d3d1d0955f8bf029a80a1ca25af506f62d5d9081b0da478fbc6ae5`, `build/def-g15-r3/r5/tools/make_r5.py` `f5887959a789c310440770cca51e93e0bb3834a25a567a23d632fbda1f4d81af`, `build/def-g15-r3/r5/tools/make_mutants.py` `822cd7829c9be4f7608df868c877e792d52a51d93992d6899318589cc9bf600b`, `build/def-g15-r3/r5/tools/models.sh` `068b5bb53e2a43fe1bb96910937a45b99bac94cb7d296bef9398fcac0eb84f89`, `build/def-g15-r3/r5/tools/modules.sh` `472550fed596a1a405ae0240967a61bc7c12f173d3900eb37fc73e6433e21860`, `build/def-g15-r3/r5/tools/check.py` `b1434359d32a104c1987af0b4ec3db0f10d499192fe86567cb71242806f2e1bb`, `build/def-g15-r3/r5/mutants/MF1.json` `189e8f21bae57106c11a993a6844243a67289e6cf789922fdcbc2cdde1537603`, `build/def-g15-r3/r5/mutants/MF4.json` `c5afd1661c1218169d5fc22560d6189ff842850063adb1d6e84f91f5ef3b7b63`, `build/def-g15-r3/r5/mutants/MF5.json` `d58f26a0f737da1f6f8131ac6c78a139f22e09ca5356eebb675dffcbb871848b`, `build/def-g15-r3/r5/mutants/MF6.json` `e0519129fdfc6cee44162f82534bbac7ba7582c0b2829d4d448e4aa2b159d7b0`, `build/def-g15-r3/r5/models-1.log` `4bc24a3ffb0124c2d7a48a80d473a5485c5f42a75efa6583d0861d21cde0c0b3`, `build/def-g15-r3/r5/models-2.log` `f70644033907da18896b653ff81a9bb09ba733cff9a77881e8cb9dd6c70eca2a`, `build/def-g15-r3/r5/modules.log` `d68511b08a832b8cc7ed4c1b84e28812e0bdfef6db39e95f50244b4d3fb64ba6`, `build/def-g15-r3/review-root-r5/ast.json` `739ebdbd01a4f29bed0c17bbe4b9cfc792c63edb8e96928baecee99f03e69bfb`, `build/def-g15-r3/review-root-r5/trees.json` `0ab1250860cd3e25e266d4186572aa28d139732166deb3765a3bc995e1996457`, `build/def-g15-r3/review-root-r5/overlap/overlap.json` `648035359df9885468d635da9c44aef110a086749a486c780f30e61c23bab8f1`, `build/def-g15-r3/review-root-r5/overlap/isolation.r5+ci-timing-06.py` `d48ea1b51849f2e0b1b4858a1c91b2fe67e14c1e03e83126d358846d8a7c348d`, `build/def-g15-r3/review-root-r5/edits/FORCE3.json` `8ba361351d6a43074102b40304c95ae147a3311bc0d2e9130d9195bcc1c01bad`, `build/def-g15-r3/review-root-r5/tools/rr.py` `e9a8062fb66a9f1f9f7cbf747f667136c9a34d14cc0bf4e4da0424068530ad1b`, `build/def-g15-r3/review-root-r5/tools/rv_plugin.py` `7d047ee8cad20f6c6eb326ab9fd3bb792b7ea4c050a592ee7358945bb4f8b3b2`, `build/def-g15-r3/review-root-r5/tools/ast_cmp.py` `84233681f0e8eb210475b331c94cb70e44d7c55166aeb96ae2afaef9da143122`, `build/def-g15-r3/review-root-r5/tools/overlap.py` `5d404f6bdd71fe9bbb07fd676813ddcfd6d5570662624c708f53a94200de87f2`, `build/def-g15-r3/mutants/MC1.json` `f053ad598c7c2a590a83ff410b86f8ffac919c7481530c6075cb8cabd5c07026`, `build/def-g15-r3/mutants/MC2.json` `8e97c5d65f12e253e7a766ccc0128a496665fc93aa30f9dc31c68cfa6e0c5efe`, `build/def-g15-r3/mutants/MH1.json` `91ee8b57a38d73f140e021a5d4ea485697505ba49f33cab3e581f3e65e95cf1d`, `build/def-g15-r3/mutants/MH2.json` `9084136d2faa0e5e8b42b4d006b6c69083d0627512f1e9920c76d754b54bfe78`, `build/def-g15-r3/mutants/MH6.json` `7ffe2875343e0413299284d28df9ca759456c09f56582d5e581b81abb1ce027e`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/recording.py `27a28993f3e041e68ae030c4227a77019bbc8a156bc26e28a39a56cd5752150c`
  - src/recoryn/app/status.py `1300e4b349bcf3e546caad96f8b67a541a8a28f30ba2610344722d029876cf23`
  - src/recoryn/app/desktop.py `d1a4ffa085a2c73c595ff5eee117aebdbc931315966fcd00482b8abd06bcde12`
  - tests/integration/test_seal_backpressure.py `b378a261dd6eb39ff0da8a6c609dafc53c2e2872fb74373fcfd9df20f37b8f72`
  - tests/integration/test_seal_mutex.py `d32d2b70bd1876470343c5ec8721bc1c5ef7053ea11c5bec5839590beca904b2`
  - tests/integration/test_management_commit_isolation.py `bf3bd0810ad3393b3465559f17ff1b39ef1dbb43f99ce21fd9d0f8a4d4cf02ab`
  - tests/ui/test_capture_start_ui.py `c33ffd9f2effa1ed72c8e3a2724b2aa093d0e67551dfcde4080784908d363580`
  - docs/testing/g15-seal-mutex-cases.md `e6ffd1ca303d6e8c87399ceeb3abc144becd7ac30716d4380c1668f458ced0bf`

## 구현 비작성자 검토 R1(rcy-claude-pb, root 배정 r160, CHANGES_REQUESTED S2 1·S3 3, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — DEF-G15-R3 구현 비작성자 검토 R1(rcy-claude-pb, 계약 작성자, root 배정 r160) / OPEN S0 0 · S1 0 · S2 1 · S3 3. 녹음 경로는 안전하다. back-pressure는 녹음을 멈추지 않고, 알림 계산 실패는 녹음에 닿지 않으며(H2-6, PB-R2 검출), 결함 2의 고침도 행에 묶였다. 정지 재시도는 바쁜 루프가 아니다. 고칠 것은 넷이다. 제가 쓴 계약 SD-9(W1 고정 5 s) 때문에 16 kHz·8 kHz 장치는 정상 녹음 중에도 유실 경고가 반복된다(PB-R3-04, S2, root 판단 필요). H2-3의 calm 기준점이 흔들려 이 PC에서 3번 중 3번 넘쳤다. 시험 전에 고친 결함 1(래치 순서)은 어느 행도 지키지 않는다. MH2 정의가 덜 넣어져 지정 행 H2-1을 통과한다. 검토자 판정이며 최종 승인 아님

# DEF-G15-R3 구현 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r160. 구현 작성자 rcy-claude-pa, 검토 pB(계약 작성자, 구현 작성자 아님) |
| 대상 | `build/def-g15-r3/report.md` `50911ee2`(REVIEW_READY 가벼운 게이트) |
| 근거 | 계약 r2 `b6e0ebf3`, 판정 r1~r3, 봉인 `case-space.md` `8a20beab`, 부록 r1 `26fa8d57`·r2 `b8643924`·r3 `ff8cb0bc`·r4 `6c9b40a9`, `heavy-request.md` `a1584c5e` |
| 후보 | `recording.py` `16f7579f`(재현 tree에서 같음) 외 6파일(`sha256.txt`) |
| BASE | U2 R25 gate `813f35b`. R26 gate `26dfadc`는 R3 파일 집합을 바꾸지 않았다(확인) |

## 1. root 우선 항목

### 1.1 sealer back-pressure가 녹음을 멈추지 않는가, hand-off 시계 예외 수정 — **성립**

- **back-pressure 경로:** FIFO 가득 → 소비자가 `put(timeout=0.1)`을 되풀이하며 기다린다 → capture queue가 넘치면 `submit` False(QUEUE_DROP gap)다. 녹음은 계속된다. 후보는 이 경로를 바꾸지 않고, C(10 s 분량)와 사건 기록만 더했다.
- **사건이 녹음 경로에 닿는지:** `_Backlog`의 `handing`·`blocked`·`handed`·`withdrawn`·`taken`·`finished`·`note_stop`은 모두 `_event`(예외를 삼키고 `broken`만 세움) 안에서 돈다. `snapshot`도 실패하면 `level` null만 낸다.
  - leaf 잠금 안에서 다른 잠금·대기·호출은 0이다. start의 `reset()`만 `_gate` 아래이고(gate → leaf), 거꾸로 가는 경로는 없다.
- **결함 2의 고침:** `_hand_off`의 `started`가 `self._backlog.clock()`(예외를 삼킴)으로 바뀌었다.
  - **검토 변이 PB-R2**(고침을 되돌려 `_backlog_clock()`을 보호 없이 부름): H2-6에서 죽는다. 소비자가 죽어 `STOP_REQUIRES_ACTIVE_SESSION`이 났다. MH6도 H2-6에서 죽는다.
  - H2-6 후보 LF·CRLF는 통과한다.
- **정지 재시도:** `stop()`은 시도마다 `_drain` → `_join_workers(timeout=5)`로 기다린다. 그래서 desktop 루프는 바쁜 루프가 아니다. 진행 = `registered` 증가, 창 65 s, 상한 120 s, 취소는 시도 사이에서 확인한다. SD-1·3·4·5와 같다.
- **관찰 O-1:** `handing()`의 `entry = (writer.track_id, int(getattr(writer, "_frames", 0)))`는 `_event` 보호 **밖**에서 계산한다. 실제로 실패할 길은 없어 보이지만 결함 2와 같은 부류다. update 안으로 옮기기를 권한다.

### 1.2 시험 전에 고친 제품 결함 2건 — **고침은 맞음. 결함 1은 행에 묶이지 않음(PB-R3-02)**

- **결함 1(`_settle` 래치 순서):** 후보 순서는 이전 calm ≥ 2 s면 해제 → 이전 깊이 ≥ 1 s면 래치 → 이력 갱신 → 새 조건이다. 부록 r1 A3와 같고 맞다.
  - 고정 시계 probe(`tools/probe_latch.py`): 32 kHz·chunk 96,000(3 s)에서 래치를 세우고, drain 뒤 calm 3 s를 두고, chunk 하나를 대기시킨다(3 s, W1/2와 W1 사이).

    | tree | level |
    |---|---|
    | 후보 | **0**(계약 §5.2대로) |
    | PB-R1(고침을 되돌림) | **1**(헛알림) |

  - 행은 이것을 지키지 않는다. PB-R3-02(§2)
- **결함 2(시계 예외):** 위 1.1. H2-6이 지킨다.

### 1.3 봉인 뒤 바뀐 단언·문턱

| 항목 | 판단 | 근거 |
|---|---|---|
| H2-3 calm 기준점(B1) | **흔들림(PB-R3-01)** | 계약 §5.2의 내려감 규칙을 옮긴 것은 맞다. 대기 오디오가 2 s chunk 단위라 반올림 경계도 없다. 그러나 기준점이 "정체 해소 뒤 첫 calm 표본"이다. drain 끝자락에서 calm이 끊기면 제품은 calm을 다시 시작하고, 시험은 첫 표본에서 잰다. 이 PC에서 3/3 넘쳤다 |
| H2-4b 0.3 s(B2) | **받아들일 만함** | S + s_real < d/K 조건과 측정 근거가 맞다. 부하가 약 70%다. 느린 runner 위험은 작성자가 §20.5에 적었다. 내 PB-R1 run에서도 H2-4는 통과했다(2 s chunk에서 PB-R1은 등가) |
| B5 분류 문턱 1.0 s | **실제 back-pressure 거부를 가리지 않음** | 빈 capture queue는 256/(100K) ≥ 1.28 s 안에 차지 않는다. 그래서 순수 back-pressure 거부는 늘 대기 1.0 s 뒤다. hand-off를 빠져나온 뒤 남은 queue로 나는 거부는 소비자 지연으로 세지만, 같은 일화에 back-pressure 거부가 먼저 있다.<br>실측(`stall-over`): 거부 393건 가운데 back-pressure 388건이다. `stall-under`·R3F-1은 거부 0건이다.<br>가려질 수 있는 것은 소비자 지연으로 queue가 미리 찬 섞인 경우뿐이다(O-2) |
| R3F-2 조임(C1) | **맞음** | 봉인 단언은 BASE(C = 5)도 통과했다. 새 단언(24 s 동안 back-pressure 거부 0)은 BASE 312건 FAIL, 후보 PASS다(작성자 측정). 느린 runner 위험은 작성자가 적었다 |
| H2-1 조임(C5) | **단언은 맞음. MH2 정의가 틀림(PB-R3-03)** | MH1은 H2-1에서 죽는다(재현). 작성자 MH2는 H2-1을 통과한다(재현). 깊이 래치까지 없앤 MH2′는 H2-1에서 죽는다 |

### 1.4 T_tol 식 정정(A1) — **식은 맞음, 시간 기준점은 적어야 함(O-3)**

- **식:** (⌈(C+2)/K⌉ − 1)·d + 256/(100K)는 처리 중 1 + FIFO C + 막힘 1을 센다. 손으로 센 값과 같다.
  - C = 10, K = 2, d = 2: 정체된 chunk를 넘긴 경계부터 10 s에 소비자가 막힌다. 거기서 1.28 s 뒤 첫 거부다.
  - 실측: 경계 2.0 s, 첫 거부 13.28 s다.
- **기준점:** 식은 **chunk 경계**부터 센다. 그런데 행은 정체를 **그 chunk의 쓰기 COMMIT 시작**부터 잰다(실측 2.41~2.46 s, 경계 + p, p ≈ 0.43 s).
  - 그래서 R3C-2a·H2-3(정체 T_tol − 1.5)의 실제 여유는 1.5 − p ≈ 1.07 s다.
  - §20.3의 "측정한 첫 거부는 정체 시작 + 10.9 s"(< 11.28)가 이 차이다.
  - p가 1.5 s를 넘는 runner에서는 두 행에 back-pressure 거부가 나 FAIL이 된다. 문서에 기준점을 적기를 권한다.

### 1.5 G-P08b·DEF-G15-R1과의 경계

- **G-P08b:**
  - G-P08b r2 `recording.py`(`6509473d`)는 hunk 18개다. R3 hunk(import 옆, `__init__`, `health_snapshot`, start)와 줄이 가깝지만 겹치지 않는다.
  - 작성자 `apply_product.py`의 `recording.py` span 11개를 G-P08b r2 bytes에 메모리에서 적용했다. 모두 정확히 한 번 적용되고 compile된다.
  - 의미 겹침: G-P08b는 `_drain`에 `_resolve_closing`을 넣지만, 재시도는 `_join_workers`의 `WRITER_ACK_PENDING`에서 갈리므로 순서가 맞다. 재정렬 뒤 녹음·저장 행 재실행(작성자 계획)이 필요하다.
- **DEF-G15-R1(O-4, R1 몫):**
  - R1 봉인 R2R-03 (b)는 "R3의 정지 자동 재시도는 건강 thread만 남은 경우를 이어받지 않고 `_ack_pending`으로 간다"고 적는다.
  - 그런데 R1 WIP의 `_join_workers`도 건강 thread가 살아 있으면 같은 `WRITER_ACK_PENDING`을 낸다(`def-g15-r1/candidate/.../recording.py:1126-1134`).
  - R3 desktop 루프는 code만 보므로, 등록 진행이 없는 그 경우를 최대 65 s(시도당 5 s) 재시도한 뒤에야 `_ack_pending`으로 간다.
  - R1이 다른 code를 내거나 desktop이 원인을 구분해야 한다. R3은 자기 계약(SD-3)대로다.

## 2. 발견

### PB-R3-04 (S2, 계약 빈틈 — 계약 작성자 pB의 누락) — 낮은 표본율 장치에서 정상 녹음 중 유실 경고가 반복된다

- **사실:**
  - chunk는 frame 수로 고정이다(`chunk_frames = 96_000`, desktop이 바꾸지 않음). chunk 길이는 96,000 / 표본율이다.
  - 캡처는 장치 mix 형식을 그대로 쓴다(`capture/wasapi.py:216` `_mix_format`, `AudioFormat`은 1~768,000 Hz 허용). Bluetooth 통화 모드 같은 16 kHz·8 kHz 장치가 들어올 수 있다.
  - W1 = max(2 s, `SEAL_SECONDS`/2) = 5 s 고정이고(계약 SD-9), 대기 오디오는 처리 중 chunk를 포함한다.
  - 그래서 16 kHz(6 s chunk)·8 kHz(12 s chunk)는 처리 중 chunk 하나만으로 단계 1이 되고, 래치와 calm 2 s가 그 뒤를 늘린다.
- **probe(`tools/probe_lowrate.py`, 고정 시계):** sealer 지연 없음, 실제 봉인 비용 0.4 s, chunk마다 한 번 처리할 때 단계 알림이 켜져 있는 비율이다.

  | 표본율 | chunk | 알림 비율 |
  |---|---|---|
  | 48k / 44.1k / 32k / 22.05k | 2.0 / 2.18 / 3.0 / 4.35 s | 0 |
  | **16k** | 6 s | **0.41** |
  | **8k** | 12 s | **0.20** |

  - 이때 문구는 "저장 지연 · 봉인 대기 오디오 약 6초 · 계속되면 오디오가 유실될 수 있습니다"다. FIFO는 C = 5개 × 6 s = 30 s 분량이므로 실제로는 유실과 거리가 멀다.
- **영향:** 사용자에게 보이는 거짓 유실 경고다. 데이터는 잃지 않는다. 행은 48k·44.1k·LATQ만 써서 드러나지 않는다(H2-4 "안전 run 경고 0"도 48k).
- **원인:** 계약 r2 SD-9가 chunk 길이와 무관한 W1을 정했다. 구현은 계약대로다. 계약 작성자인 제가 낮은 표본율을 놓쳤다.
- **고칠 안(root 판단):**
  - (a) W1 = max(2 s, `SEAL_SECONDS`/2, 가장 긴 트랙 chunk 길이 + 여유)
  - (b) 단계 1의 대기 오디오에서 트랙마다 chunk 하나(처리 중)를 뺀다
  - (c) 단계 1을 깊이(C − K + 1)만으로 정한다
  - 어느 안이든 16 kHz 1트랙의 H2-4형 "경고 0" 행을 더한다. 계약 r3 또는 부록으로 정한다.

### PB-R3-01 (S3) — H2-3의 calm 기준점이 drain 끝자락의 정상적인 calm 끊김을 반영하지 못해 흔들린다

- **단언(B1):** calm = 정체 해소 뒤 공개 표본에서 대기 오디오 < 2.5이고 hand-off 대기 0인 **첫** 시각이다. [calm, calm + 1.8] 동안 level 1, calm + 2.5 s 안에 0이어야 한다.
- **제품 규칙(맞음):** 대기 오디오가 다시 W1/2 이상이 되면 calm이 끊기고, 다음 calm부터 2 s를 다시 센다.
- **재현(이 PC, 3/3):**

  | run | 첫 calm | level 0 | 차 |
  |---|---|---|---|
  | `stall-under` | 19.27 | 22.05 | **2.78 s(FAIL)** |
  | `mut-pbr1`(PB-R1은 2 s chunk에서 등가) | 17.34 | 20.17 | **2.83 s(FAIL)** |
  | `h23-probe`(표본 덤프) | 17.40 | 20.18 | 2.78 s |

  - `h23-probe` 표본 변화: 17.40 대기 2.0(첫 calm) → **18.00 대기 4.0**(drain 중 같은 트랙 chunk 둘, calm 끊김) → 18.18 대기 2.0(calm 재시작) → **20.18 level 0**(= 18.18 + 2.0, 제품 규칙대로)
- **판단:** 제품은 계약대로다. 시험 기준점이 끊긴 calm의 시작을 쓴다. 작성자 측정(calm + 2.0)에서는 끊김이 없었을 뿐이고, 봉인 비용이 조금만 길어도(부하) 넘친다. CI에서도 같은 위험이 있다.
- **고칠 것:** 기준점을 "level 0 전이 직전에 끊김 없이 이어진 calm 구간의 시작"으로 바꾼다. 그 구간 시작부터 1.8 s 동안 1, 2.5 s 안에 0을 단언한다. 끊긴 calm 구간마다 "끊기기 전 0으로 떨어지지 않음"도 단언한다(MH3·즉시 내려감 검출 유지).

### PB-R3-02 (S3) — 시험 전에 고친 결함 1(래치 순서)을 어느 행도 지키지 않는다

- **검토 변이 PB-R1**(`tools/PB-R1.json`, 래치 해제를 calm 갱신 뒤로 되돌림): H2-3·H2-4·H2-10·R3C-2a를 돌렸다. H2-4·H2-10·R3C-2a는 통과했다. H2-3 실패는 PB-R3-01의 calm 끊김 신호(2.83 s)와 같아 변이와 무관하다.
- **이유:** 결함이 드러나려면 calm 2 s 뒤의 **첫 사건 하나**가 대기 오디오를 W1/2 아래에서 [W1/2, W1)로 올려야 한다. 2 s chunk(48k)·2.18 s(44.1k)·1 s(LATQ)에서는 사건 하나가 최대 chunk 하나만큼만 올리고, 그 사이 calm 사건이 래치를 먼저 푼다(probe 48k: 후보·PB-R1 모두 0). 3 s chunk(32k)에서만 갈린다(§1.2 probe).
- **고칠 것:** `_Backlog`를 고정 시계로 직접 모는 행 하나를 더한다(`probe_latch.py` 방식: 32 kHz 래치 → drain → calm 3 s → chunk 하나 → level 0). 또는 32 kHz 형식 run을 더한다. 변이 PB-R1을 변이 표에 올린다.

### PB-R3-03 (S3) — MH2 정의가 `_settle`의 깊이 래치를 남겨 지정 행 H2-1을 통과한다

- **MH2(`mutants/MH2.json`):** `_raw1`만 `self.handoff_since is not None`으로 바꾼다. `_settle` 2단계("깊이가 1 s 이어지면 래치")는 남는다.
- **재현(`mut-mh2`):** H2-1 **통과**(첫 level 1 12.00 s < hand-off 대기 12.11 s < 첫 back-pressure 13.28 s)다. 깊이 래치가 단계 1을 먼저 냈다. 함께 골린 H2-10만 실패했다(지정 행 아님).
  - 작성자 판정 기준(기대 node 모두 실패)으로는 **SURVIVED**다. 부록 r3 C5의 "MH2가 통과한다 → 새 단언이 잡는다"는 실행으로 보이지 않았다(변이는 아직 실행 0, HEAVY 대기).
- **완성 변이 PB-MH2x**(`tools/PB-MH2x.json`, MH2 + 깊이 래치 줄 제거): H2-1에서 죽는다(`12.1007 < 12.1007` 실패, 첫 level 1과 첫 대기가 같은 표본).
- **고칠 것:** MH2를 PB-MH2x처럼 고치거나, 지금 MH2의 지정 행을 H2-10으로 바꾸고 PB-MH2x를 더한다. HEAVY 변이 묶음 전에 고치면 된다.

## 3. 관찰(차단 아님)

- **O-1:** `handing()`의 entry 계산이 보호 밖이다(§1.1).
- **O-2(B5):** "back-pressure 거부 0" 행(R3C-2a·H2-3·R3F-1·R3F-2)은 소비자 지연 거부가 있어도 통과한다. 이때는 환경이 경합 중이라 그 행의 주장이 약해진다. 그런 run을 "판정 불가"로 실패시키거나, 적어도 측정 줄에 표시하기를 권한다(지금은 `rejections`만 기록).
- **O-3(T_tol 기준점):** §1.4
- **O-4(R1 경계):** §1.5. R1 단위에서 code를 구분해야 한다.
- **O-5:** case 11(판정 r3)과 U-LAT은 다시 돌리지 않았다(HEAVY·작성자 기록).

## 4. 실행(이 PC, `git archive 813f35b` + 후보 7파일, import 출처 단언, `-W error::ResourceWarning`, pytest 한 번에 하나)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| 정체 아래 run(R3C-2a·H2-3) | R3C-2a PASS(거부 0), **H2-3 FAIL**(2.78 s) | `stall-under` |
| 정체 위 run(R3C-2b·H2-1·H2-2) | 3 PASS(+ H2-10 함께 골림). 거부 393 / back-pressure 388, 첫 13.28 s, 단계 1 6.00 s, 단계 2 12.50 s | `stall-over` |
| H2-3 표본 덤프 probe | calm 끊김 확인(§2 PB-R3-01) | `h23-probe` |
| R3F-1 | PASS(거부 0, 최대 대기 오디오 10.0 s) | `r3f1` |
| H2-6·H2-10·P2·R3F-0 LF / CRLF | 4 PASS / 4 PASS | `short-lf`, `short-crlf` |
| PB-R2 × H2-6 | 실패(검출) | `mut-pbr2` |
| MH6 × H2-6 | 실패(검출) | `mut-mh6` |
| MH1 × H2-1(+H2-10) | 둘 다 실패(검출) | `mut-mh1` |
| MH2 × H2-1(+H2-10) | **H2-1 통과**, H2-10 실패 | `mut-mh2` |
| PB-MH2x × H2-1 | 실패(검출) | `mut-pbmh2x` |
| MH3 × H2-3 | 실패(검출, level 0 표본 없음) | `mut-mh3` |
| PB-R1 × H2-3·H2-4·H2-10·R3C-2a | H2-3만 실패(PB-R3-01 신호, 변이 무관), 나머지 통과 | `mut-pbr1` |
| 래치 probe 후보 / PB-R1(32 kHz) | 0 / 1 | `probe-latch-*.json` |
| 낮은 표본율 probe | §2 PB-R3-04 표 | `probe-lowrate.json` |

- **자원:** L34 가벼운 실행이다. RAM ≥ 11 GB, 커밋 6.6~7.2 GB였다. 가장 긴 것은 PB-R1 4행 132 s다.
- **같은 시간대 사건:** GS-P09a HEAVY 구동기 두 개가 23:37~23:45 UTC에 동시에 돌았다. 제 이 검토 실행은 그 둘을 모두 정리한 뒤(23:45) 시작해 겹치지 않았다.
- **도구(`tools/`):** `build.py` `10b7c4c4`, `run.sh` `2433aaa7`, `PB-R1.json` `fcf88dc3`, `PB-R2.json` `e47e4178`, `PB-MH2x.json` `74ad7e0b`, `probe_latch.py` `395549db`, `probe_lowrate.py` `f3af707c`, `test_pb_h23_probe.py` `b09ad68e`(scratch tree에만 넣음)

## 5. 미검증

- HEAVY(최종 bytes 모듈 LF×3·CRLF, 변이 22, 관련 48모듈, case 11)
- 실제 16 kHz·8 kHz 장치로 PB-R3-04 재현(probe는 `_Backlog` 직접 구동)
- G-P08b 재정렬 뒤 녹음·저장 행 재실행, 원격 CI, 3.11

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/def-g15-r3/review-pb-r1/`과 scratchpad(끝나고 지움)뿐이다.

## r2 재확인(rcy-claude-pb, root 배정 r175, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — DEF-G15-R3 r2 재확인(rcy-claude-pb, R1 검토자·계약 작성자, root 배정 r175) / OPEN S0 0 · S1 0 · S2 0 · S3 0. 판정 r4의 네 건이 모두 닫혔다. 부록 r5는 코드보다 먼저다.
- PB-R3-04: SD-9 (a)안으로 낮은 표본율 알림은 0이다. 48k·44.1k·32k의 W1은 5 s 그대로다. 16 kHz 실제 정체는 정체 시작 + 4.84 s에 경고하고(T_tol 38.56 s 안), 16k+48k 혼합도 손실보다 7.28 s 앞선다.
- PB-R3-01: H2-3이 새 기준점으로 3번 모두 통과했다. 세 run 모두 r1 때 넘치던 calm 끊김을 실제로 겪었다.
- PB-R3-02: H2-14가 결함 1을 고정하고 PB-R1을 잡는다.
- PB-R3-03: 완성한 MH2가 H2-1에서 죽는다.
- 막지 않는 관찰 2건. 검토자 판정이며 최종 승인 아님

# DEF-G15-R3 r2 재확인(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r175. 구현 작성자 rcy-claude-pa, 재확인 pB(R1 검토자) |
| 대상 | `build/def-g15-r3/r2/report.md` `ffa13a74`(REVIEW_READY 가벼운 게이트) |
| 근거 | 내 R1 `review-pb-r1/report.md` `c9b194b6`, 판정 `decisions-r4.json`, 부록 r5 `r2/case-space-addendum-r5.md` `cf7838bb` |
| 후보 | `recording.py` `69a9d7f9`(재현 tree에서 같음), 시험 `c3ac3f1f`, 사례 문서 `0e19467a`. 나머지 4파일은 r1과 같음 |
| BASE | U2 R25 gate `813f35b` |
| 순서 | 파일 시각이 부록 r5 09:12:32 → `recording.py` 09:13:05 → 시험 09:14:29다. 부록이 코드보다 먼저다 |

## 1. 판정 r4 항목

### 1.1 PB-R3-04(SD-9 (a)) — **닫힘**

- **코드(r1 → r2 diff):**
  - `_Backlog`가 `chunk_frames`를 받는다.
  - `reset()`(epoch 시작)에서 `w1 = max(_BACKLOG_W1, 가장 긴 트랙 chunk_frames/rate + _BACKLOG_CHUNK_MARGIN_S)`를 계산한다. 여유는 2.0 s다.
  - 단계 1(`_raw1`)과 calm 문턱(`w1/2`)이 인스턴스 W1을 쓴다. 깊이 조건과 단계 2는 그대로다. `_BACKLOG_W1`은 기본값·하한으로만 남는다.
- **probe(`tools/probe_lowrate.py` r2판, 고정 시계, 지연 없음, 봉인 비용 0.4 s):**

  | 표본율 | chunk | W1 | 알림 비율 |
  |---|---|---|---|
  | 48k | 2.0 s | **5.0** | 0 |
  | 44.1k | 2.18 s | **5.0** | 0 |
  | 32k | 3.0 s | 5.0 | 0 |
  | 22.05k | 4.35 s | 6.354 | 0 |
  | 16k | 6.0 s | 8.0 | **0**(r1 0.41) |
  | 8k | 12.0 s | 14.0 | **0**(r1 0.20) |

  - LATQ(48k, chunk 48,000)의 W1도 5.0이다. 그래서 기존 H2 행과 T_tol은 바뀌지 않는다.
- **행:**
  - H2-11(16k)·H2-12(8k) 통과(LF·CRLF)
  - H2-13(16k 정체 15 s) 통과: 정체 시작 7.16 s, 첫 단계 1 12.00 s(**+4.84 s**), T_tol(C = 5, K = 1, d = 6) = 38.56 s 안, 거부 0이다.
- **혼합 형식(검토 probe `tools/probe_mixed_stall.py`):** 16k + 48k(C = 7, K = 2, W1 = 8), 정체 시작부터 완전 정체다.
  - 16k chunk 위상 0·2·4 s 모두 단계 1이 6.0 s, FIFO 막힘이 12 s, 첫 손실이 13.28 s다(**7.28 s 앞섬**).
  - 하나의 W1(8)이 48k 트랙에도 적용되지만 경고는 늦어지지 않는다.
- **변이:**
  - MW1(chunk 길이 무시): H2-11·H2-12 둘 다 실패
  - MW2(여유 0): H2-11·H2-12 실패
  - MH4(그 녹음의 W1 = 0): H2-4a 실패

### 1.2 PB-R3-01(H2-3 기준점) — **닫힘**

- **단언(부록 r5 F3 그대로):**
  - calm 구간을 끊김 단위로 모은다.
  - z = 끝까지 이어지는 level 0 구간의 시작이다. s = z로 이어지는 끊기지 않은 calm 구간의 시작이다.
  - [s, s + 1.8] 동안 level 1, z − s ≤ 2.5다. 끊긴 calm 구간 안에는 0이 없어야 한다.
- **재현(3회, `runs/h23-run1~3`):** 3/3 통과다.

  | run | calm 구간(정체 해소 기준) | z − s |
  |---|---|---|
  | 1 | [5.38, 5.80 끊김], [6.26, 끝] | 2.0 |
  | 2 | [5.53, 5.64], [6.37, 끝] | 2.0 |
  | 3 | [5.51, 5.68], [6.33, 끝] | 2.001 |

  - r1 기준이었다면 세 번 모두 첫 구간에서 재 2.5 s를 넘었을 모양이다(r1 3/3 실패와 같은 끊김).
  - 거부·back-pressure·소비자 지연 거부는 모두 0이다(O-2의 `latency_rejections` 기록 확인).

### 1.3 PB-R3-02(래치 순서 결함 행) — **닫힘**

- **H2-14:** `_Backlog`를 고정 시계로 직접 구동한다. 32 kHz chunk 3 s에서 두 chunk 대기 → drain → calm 3 s(사건 없음) → chunk 하나 대기 순서다. 손 표는 (1, 1) → 0이고, 대기 3.0이다. 실제 시간에 기대지 않는다.
- **PB-R1:** 변이 표에 올랐고, H2-14 `assert 1 == 0`에서 죽는다(재현).
- H2-14는 CRLF에서도 통과한다.

### 1.4 PB-R3-03(MH2) — **닫힘**

- MH2가 PB-MH2x와 같아졌다(`_raw1` hand-off만 + `_settle` 깊이 래치 줄 제거).
- **재현:** H2-1 `12.1115 < 12.1115`에서 죽는다(첫 level 1 = 첫 대기 표본).

### 1.5 R1 관찰 반영

- **O-1:** `handing()`의 entry를 `_event` update 안에서 읽는다(diff 확인).
- **O-2:** 측정 줄에 `latency_rejections`가 있다(H2-3 run에서 0).
- **O-3:** §20.3에 T_tol 기준점(경계 vs COMMIT 시작, 여유 1.5 − p)이 적혔다.
- **O-4:** §20.5에 R1 `WRITER_ACK_PENDING` 경계(R3가 최대 65 s 이어받음, code 구분은 R1 몫)가 적혔다.

## 2. 관찰(차단 아님)

- **O-1(H2-3의 남은 모서리):** 새 단언은 level 0이 된 **뒤**의 calm 끊김을 가정하지 않는다. 0이 된 calm 구간이 나중에 끊기면 두 가지가 실패로 나타날 수 있다. 마지막 구간을 못 찾거나("no calm span leads into the final level 0"), 끊긴 구간 안 0 금지 단언이 걸린다.
  - 제품상 0 뒤 끊김(대기 ≥ W1/2, < W1)은 level을 되살리지 않는 정상 동작이다. 48k 2트랙 정상 부하에서는 drain 뒤 대기가 2.0 s를 넘지 않는다. 그래서 봉인 비용이 chunk당 약 1 s를 넘는 과부하에서만 생긴다.
  - 3/3 run에서는 나지 않았다. 느린 runner에서 보이면 "끊긴 구간 안 0 금지"를 "끊기기 전 2 s 안 0 금지"로 좁히면 된다.
- **O-2(혼합 형식 행 없음):** W1은 녹음 전체의 하나(가장 긴 chunk 기준)다. 16k + 48k에서도 경고가 손실보다 7.28 s 앞섬을 probe로 확인했다. 혼합 형식 행은 없다. 지금 수준이면 문제없다.

## 3. 실행(이 PC, `git archive 813f35b` + r2 후보 7파일, import 출처 단언, `-W error::ResourceWarning`, pytest 한 번에 하나, 실행마다 L34)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| H2-11·H2-12·H2-13·H2-14, LF | 4 PASS | `new-lowrate` |
| H2-11·H2-12·H2-14, CRLF | 3 PASS | `h214-crlf` |
| H2-3 + R3C-2a × 3, LF | 3/3 모두 2 PASS | `h23-run1~3` |
| PB-R1 × H2-14 | 실패(검출) | `mut-pbr1` |
| MH2 × H2-1 | 실패(검출) | `mut-mh2` |
| MW1 × H2-11·12 | 2 실패(검출) | `mut-mw1` |
| MW2 × H2-11·12 | 2 실패(검출) | `mut-mw2` |
| MH4 × H2-4 | 실패(검출, H2-4a) | `mut-mh4` |
| 낮은 표본율 probe(r2) | §1.1 표 | `probe-lowrate-r2.json` |
| 혼합 형식 정체 probe | §1.1 | `probe-mixed-stall.json` |

- **자원:** RAM ≥ 11.2 GB, 커밋 5.5~7.0 GB였다. 가장 긴 것은 새 행 4개 96 s다.
- **검토자 실수(정정함):** 혼합 형식 probe 첫판이 writer 대역 객체를 붙잡지 않았다. 그래서 `id()`가 재사용돼 대기 항목이 덮였다(단계 1 null로 잘못 나옴). 직접 추적으로 원인을 찾아, 객체를 유지한 판으로 다시 돌렸다. 제품에서는 writer가 대기 중 살아 있어 생기지 않는다. R1의 두 probe는 이 문제에 걸리지 않는다. 낮은 표본율 probe는 넘긴 즉시 꺼내고, 래치 probe는 목록으로 유지했다.
- **도구(`tools/`):**
  - `build.py` `10b7c4c4`
  - `run.sh` `b01b95d9`
  - `probe_lowrate.py` `3359ffb7`(r2 서명)
  - `probe_mixed_stall.py` `38ff81aa`
  - `probe_latch.py` `395549db`(r1과 같음)

## 4. 미검증

- HEAVY(최종 bytes 모듈 LF×3·CRLF, 변이 25 전체, 관련 48모듈, case 11)
- 실제 16 kHz·8 kHz 장치(행은 합성 PCM + 실제 RecordingService)
- U2·G-P08b 공개 뒤 재정렬, 원격 CI, 3.11

## 5. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/def-g15-r3/review-pb-r2/`와 scratchpad(끝나고 지움)뿐이다.

## 재정렬 비작성자 확인 r1(rcy-claude-p9, root 배정 r227, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2 — DEF-G15-R3 비작성자 확인 r1(rcy-claude-p9, root 배정 r227). 작성은 rcy-claude-pa이고, 이 확인은 최종 승인이 아니다.
- **기록과 재정렬:** `c8b9833` 위 최종 bytes의 기록이 모두 성립한다.
  - 모듈 LF×3·CRLF×1 통과, 변이 26/26 KILLED, 관련 회귀 53모듈 LF·CRLF 통과
  - recording.py 재정렬을 독립 3-way 병합으로 재현하면 r3 bytes와 정확히 같다.
- **판정 r6 (가):** 가짜의 빈 `note_stop_retry` 하나가 맞게 들어갔다. capture_start 모듈은 내 재현에서 493/493(LF·CRLF)이다.
- **판정 r7(WINDOW-03):** WINDOW-03의 재시도 창 0은 그 행의 사례 뜻을 지킨다. 그러나 **다른 행 G07-FIX1-ACK-03이 65 s 창에 기댄다**(S3-1).
  - 매 실행 65.0 s가 걸린다(BASE 0.0 s).
  - 그동안 desktop의 재시도 루프가 쉬지 않고 돈다. `_stop_clock` 읽기가 7,580만 회였다.
  - r7의 조건 "다른 행이 65 s 창에 기대지 않는다"가 성립하지 않으므로 고침을 요청한다. WINDOW-03과 같은 처리 두 줄로 0.6 s에 통과함을 probe로 보였다.
- **S3-2:** desktop 재시도 루프에 시도 사이 쉼이 없다. 제품 경로는 시도마다 최대 5 s join을 기다리므로 지금 영향은 낮다(판독). root가 정한다.
- **공개 사슬과의 겹침:** `c8b9833` 위 공개 사슬(9793644 … 600d831c)과 겹치는 R3 파일은 `tests/integration/test_management_commit_isolation.py` 하나다(600d831c CI-TIMING-05-FIX).
  - 지금 3-way로 합성하면 충돌 0이다. 합성본으로 case 9~11 + D08 4/4가 통과한다.
  - TEST-QT·LIVESEL·FINALIZE 후보와 겹치는 파일은 0이다.

# DEF-G15-R3 비작성자 확인(p9)

## 0. 입력(bytes 확인, `check.json` `4b160e81…`)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 보고 `report.md` | `24e474ffb9d37c4d` | 배정값과 같음 |
| 판정 r3~r7 | `74623a6c` / `dd0ee557` / `cf09f31b` / `0700a4f9` / `18efe3cc` | 읽음 |
| 공개 순서 `decision-stack-r1.json` | `dfed43a2…` | 읽음 |
| r3 후보 8파일 | `r3/sha256.txt`와 8/8 같음, CR 0 | `candidate.diff`(`c8b9833` 기준)를 새 archive에 `git -c core.autocrlf=false apply`로 왕복해 8/8 같음 |
| r6 후보와 같은 것 | desktop `d1a4ffa0`, status `1300e4b3`, seal_mutex `d32d2b70`, backpressure `c801d698`, capture_start `1d08ff35` | 같음 |
| `c8b9833`에서 새로 만든 것 | recording `27a28993`, case 11 파일 `304c62e2`, g15 문서 `3ef75da2` | 아래 §1.1 |

## 1. 확인 항목

### 1.1 `c8b9833` 위 최종 bytes

- **recording.py 재정렬(독립 재현):**
  - `git merge-file`의 입력은 base `813f35b` 판, ours `c8b9833` 판, theirs r6 후보(`69a9d7f9`)다.
  - 결과는 충돌 0이고 `27a28993…` = r3 bytes다.
  - ours와 theirs를 바꿔도 같다(대칭).
- **case 11 파일:** `c8b9833` 대비 바뀐 줄은 literal `5` 다섯 자리를 `seal_capacity`로 바꾼 것뿐이다(판정 r3 범위).
- **모듈 LF×3·CRLF×1(기록, `r3/runs/`):** 최종 시험 bytes(backpressure `c801d698`)로 돌렸다.
  - backpressure: `r3b-lf1..3-*` 13 + 9 + 10, `r3b-crlf1-*`
  - seal_mutex: `r3-lf1..3-sealmutex`·`r3b-crlf1-sealmutex` 104(seal_mutex bytes 불변)
  - 모두 exit 0이다.
  - `r3b-lf1-r2-rest-a`는 exit 1이었다. 보고 §R.4가 디스크 경합(`latency_rejections` 230~1,166)으로 무효 처리했고, `r3b-lf1q-r2-rest-a`로 다시 돌려 통과했다. 사례 문서 O-2 기준에 따른 처리다.
- **정적:** `r3-static-final`(ruff, format, mypy)이 exit 0이다.

### 1.2 변이 26 KILLED(기록)

- `r3/mutants-r3mb1a·1b·2a·2b·3.json` 5개 파일에 26항목이 있고, 모두 `killed: true`, `missing: []`, error 0이다.
- 각 변이 실행의 overlay는 recording `27a28993`·backpressure `c801d698`이다(실행 `summary.json`).
- 여러 행을 죽인 변이:
  - MF1: 14 failed, 기대 4
  - MF2: 3 failed, 기대 2
  - MH5·MF3·MW1: 2 failed, 기대 2
- 기대 행은 모두 실패 목록에 있다.

### 1.3 관련 회귀 53모듈(기록)

- `r3/runs/r3-rel-g1a~g6-{lf,crlf}` 16묶음이 모두 exit 0이다.
- 시험 수는 g1a 1,614, g1b 836, g2 1,006, g3 2,387, g4a 235, g4b 317, g5 1,191, g6 133(LF·CRLF 같음)으로 보고와 같다.
- 모든 overlay는 최종 bytes다.
- `WRITER_ACK_PENDING`이나 `DesktopRecorder`를 쓰는 다른 모듈(`test_app_service`, `test_append_fencing`, `test_track_health`, e2e 둘)도 이 묶음 안에 있다.

### 1.4 판정 r6 (가): `test_capture_start_ui.py`

- **BASE(`c8b9833`, `f42e9005`) 대비 diff:**
  - `FakeRecording.note_stop_retry(self, deadline): pass` 4줄(주석 포함)
  - WINDOW-03의 `STOP_RETRY_WINDOW` 0 3줄
  - 그 밖은 0이다.
- `GatedRecording`과 두 `Recording`이 상속한다(판독).
- **내 재현:** `capstart-lf` / `capstart-crlf`는 **493 / 493 passed**다(r3 tree).

### 1.5 판정 r7: WINDOW-03의 재시도 창 0

- **사례 뜻:** g07 사례 문서 768행이 "G07-FIX1-WINDOW-01~04: 시작/pause/stop 제어 실패 뒤 request 해제·tick, 절전 표시 보존"이라고 정의한다.
  - WINDOW-03(stop)의 단언은 셋이다: `_capture_request is None`, `ack_pending`, tick 3번 동안 "종료 확인 대기 · 일부 원본 보존".
- **창 0의 효과(판독 + probe):** 후보 desktop의 재시도 조건은 `now - last_progress >= STOP_RETRY_WINDOW`다. 창이 0이면 첫 `WRITER_ACK_PENDING`에서 바로 올린다.
  - 내 probe(`tools/p9_retry_probe.py`, `_stop_clock` 읽기 수)에서 이 행은 **3회**, 0.21 s였다. 시작 1 + 시도 1 + 판정 1이다.
  - 즉 BASE desktop처럼 한 번 시도하고 실패한다.
  - 그래서 행은 BASE와 같은 "제어 실패 뒤" 상태를 본다. **사례 뜻은 지켜진다.**
  - 이 행은 R3의 재시도 중 화면(정지 진행 줄)을 보지 않는다. 그 화면은 H2-UI 단위의 몫이다(보고 §5).
- **창 0을 빼면(`win03-nopatch`, 편집 `edits/W03-NOPATCH.json`):** 31.35 s에 실패한다(`_spin` 15 s 단언 둘). 그동안 196만 회 돈다. 그러니 창 0은 이 행에 필요하다.

### 1.6 다른 행이 65 s 창에 기대는가: **기댄다(S3-1)**

- **찾은 방법:** pA의 r3 실행 junit 전부(capture_start 단독, 회귀 53모듈 16묶음)에서 20 s 이상 걸린 시험을 모았다.
  - 정지 재시도와 관계없는 기존 성능 행: GS11-H-025~031, G04-F3-PERF-*, G05-PERF-retry, G04-HU2-I11
  - 정지 재시도와 관계된 것은 **G07-FIX1-ACK-03 하나**다.

  | 실행 | ACK-03 시간 |
  | --- | --- |
  | pA `r3-capstart-lf`, `r3-rel-g3-lf`, `r3-rel-g3-crlf`, `h7b-capstart-lf` | 모두 **65.0 s** |
  | pA `diag-capstart-base`(BASE 제품) | 0.0 s |
  | 내 `capstart-lf`(probe) | 65.0 s, `_stop_clock` 읽기 **75,799,843회** |
  | 내 `ack03-base`(BASE) | 0.0 s, 0회 |
  | 내 `ack03-win0`(r3 + 편집 `edits/A03-WIN0.json`: 그 행 stop에만 `STOP_RETRY_WINDOW` 0) | 0.0 s, 3회, passed |

- **기제(판독):**
  - ACK-03(`test_actual_capture_ack_failures_keep_pending_facts[stop]`)의 가짜 `Recording.stop`은 **즉시** `WRITER_ACK_PENDING`을 낸다.
  - 후보 desktop의 재시도 루프에는 시도 사이 쉼이 없다.
  - 가짜에는 `health_snapshot`이 없어 `_registered`가 0이고, 그래서 진행도 없다.
  - 결과적으로 65 s 창이 끝날 때까지 바쁜 루프로 수천만 번 시도한 뒤에 올린다.
- **행의 뜻:** 단언(`WRITER_ACK_PENDING`, `ack_pending`, "종료 확인 대기 · 일부 원본 보존")은 그대로 맞는다. 다만 이제 그 결과에 닿는 길이 "65 s 창이 다 쓰임"이다.
- **영향:**
  - CI의 core job마다 약 65 s가 늘고, 그동안 한 core를 다 쓴다.
  - 창 값이 바뀌면(예: 상한 120 s) 이 행의 시간도 바뀐다.
  - r7이 정한 확인 조건이 성립하지 않는다.
- **권고(S3-1):** WINDOW-03과 같은 처리를 ACK-03의 stop 갈래에 둔다(시험 2줄, 같은 파일, R3 집합 안).
  - `if action == "stop": monkeypatch.setattr(desktop, "STOP_RETRY_WINDOW", 0.0)`
  - probe `ack03-win0`에서 통과했다(0.6 s).
  - 고친 뒤에는 capture_start 모듈 LF·CRLF만 다시 돌리면 된다. 제품 bytes는 그대로다.

### 1.7 S3-2: desktop 재시도 루프에 쉼이 없다

- 후보 `desktop.py` `stop()`의 `while True` 루프는 `recording.stop()`이 `WRITER_ACK_PENDING`을 내면 곧바로 다시 부른다.
- **제품 경로(판독):** `RecordingService.stop`은 `_drain(timeout)` → `_join_workers(timeout=5.0)`에서 기다린 뒤에 그 오류를 낸다. 그래서 시도 간격은 최대 5 s이고 바쁜 루프가 되지 않는다.
  - PAUSED 경로의 `_flush_control_health` 오류는 `_defer_health`로 삼켜진다.
- **위험:** 즉시 실패하는 경로가 생기면 65~120 s 동안 한 core를 다 쓴다.
  - 시험 가짜(ACK-03, WINDOW-03 패치 없을 때)가 그 예다.
  - 앞으로의 제품 경로도 그럴 수 있다(사례 문서 §21.5 R1 경계: R1 WIP의 `_join_workers`).
- **권고(선택):** 시도 사이에 짧은 대기(예: `self._stop_cancel.wait(0.1)`, 취소에도 바로 깨어남)를 둔다.
  - 제품 변경이라 desktop 관련 실행(R3F-3 계열 변이 MF4~MF9 포함)을 다시 돌려야 한다.
  - 공개 비차단이고, 이 단위에서 할지 H2-UI·R1로 넘길지 root가 정한다.

### 1.8 공개 사슬과 겹치는 R3 파일(판정 r7 "check")

- **사슬:** `git log c8b9833..600d831c`
  - 9793644(STG-FU)
  - bb1192a(G04 종결 문서)
  - 97a584f(GS-P09a-FU)
  - 28fd955(G-P08b r4)
  - 4bac3b4(CI-TIMING-04b)
  - 600d831(CI-TIMING-05-FIX)

| R3 파일 | 사슬에서 바꾼 commit | 다음 재정렬 |
| --- | --- | --- |
| `tests/integration/test_management_commit_isolation.py` | **600d831**(`_d08_order`, CI-TIMING-05-FIX) | 3-way(base `c8b9833`, ours 600d831c, theirs r3) 충돌 0 → `merge/test_management_commit_isolation.600d831c+R3.py` `64475142…`. 합성본으로 r3 tree에서 case 9·10·11 + D08 **4 passed**(`mci-top`). R3 span(literal 5, 1,496행 근처)과 600d831c(146~430행)는 떨어져 있다 |
| 나머지 7(recording·desktop·status, seal_backpressure·seal_mutex·capture_start, g15 문서) | 없음 | 그대로 |

- **대기 단위(공개 순서상 R3보다 앞):**
  - TEST-QT-LIFETIME-01 r3: conftest, desktop_ui, gsp03a, deletion_history_authority, guard
  - DEF-G13B-LIVESEL impl r2: ai.py, content.py, 새 시험 둘, g13 문서
  - DEF-FINALIZE-RECEIPT r2: library.py, test_finalize_receipt, g04 문서
  - 셋 모두 R3와 **파일 겹침 0**이다.
- **동작 겹침(파일 아님):**
  - TEST-QT의 새 `tests/conftest.py`는 Qt 모듈마다 정리를 더한다. R3의 Qt 모듈 `test_capture_start_ui.py`도 그 아래에서 돈다. 이 확인에서는 TEST-QT 위로 돌리지 않았다.
  - ACK-03의 65 s 바쁜 루프는 TEST-QT의 시험마다 수거와 무관하다. 수거는 시험 뒤에 돈다.

## 2. 실행(이 PC, 가벼움, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB: RAM 11.1~11.5 GB, commit 6.7~7.0 GB)

| 실행(`runs/`) | tree | 결과 |
| --- | --- | --- |
| `capstart-lf` / `capstart-crlf` | `c8b9833` + r3 8파일 | 493 / 493 passed(68.0 s / 68.0 s, 그중 ACK-03 65.0 s) |
| `ack03-base` | `c8b9833`(BASE) | 1 passed, 0.48 s |
| `win03-nopatch` | r3 − WINDOW-03의 창 0 | 1 failed(31.35 s) |
| `ack03-win0` | r3 + ACK-03 stop에 창 0(probe 편집) | 1 passed, 0.60 s |
| `mci-top` | r3 + case 11 파일을 600d831c 합성본으로 | 4 passed(I09·I10·I11·D08) |

- runner `tools/run.py` `b6362893…`
  - `git archive c8b9833`(blob 확인) 위에 r3 8파일을 `sha256.txt`와 대조해 얹는다.
  - import 출처 단언, `-W error::ResourceWarning`
  - 실행마다 scratch를 지운다. 남은 것은 0이다.
- probe `tools/p9_retry_probe.py` `85f48a9e…`, 편집 `edits/W03-NOPATCH.json` `2522b7eb…`·`edits/A03-WIN0.json` `69040328…`

## 3. 기록(심각도 없음)

- **R-1(L35):** 보고 §H.2의 "L35 위반 1건"(r2 LF3 seal_mutex 조각)은 r2 bytes의 일이다. 보고에 이미 기록돼 있고, r3 실행과는 관계없다.
- **R-2(설계된 창 의존):** `test_seal_backpressure.py`의 R3F-3b·3e와 변이 MF5·MF8은 창 값에 일부러 기대는 R3 자신의 행이다. R3F-3b는 창을 8.0으로 둔다. 판정 r7이 묻는 "다른 행"이 아니다.
- **R-3(디스크 경합):** H2 계열 행이 디스크 경합에 약하다는 점은 보고 §21.5에 남아 있다. 무효 처리 기준은 사례 문서 O-2다.

## 4. 운영

- **쓰기:** `build/def-g15-r3/review-p9-r1/` 안에만 썼다: 이 보고, `check.json`, `tools/`, `edits/`, `merge/`, `runs/`
  - pA 산출과 다른 단위 후보는 읽기만 했다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0

## r4 재확인(rcy-claude-p9, root 배정 r234, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — DEF-G15-R3 r4 재확인(rcy-claude-p9, root 배정 r234). 작성은 rcy-claude-pa이고, 이 재확인은 최종 승인이 아니다.
- **S3-1(내 r1):** 닫혔다.
  - G07-FIX1-ACK-03의 stop 갈래에 WINDOW-03과 같은 창 0이 들어갔다. 그 행은 0.0 s이고, capture_start 모듈은 493/493(LF·CRLF)·3초다.
  - 확인 변이 MA8(정지 실패에 `ack_pending`을 세우지 않음)이 ACK-03과 WINDOW-03을 **함께** 죽인다. 두 행이 정지 ACK 실패의 상태 사실을 여전히 판정한다.
  - 창 패치를 빼면 65 s, 7,030만 회 루프로 되돌아간다(대조).
- **같은 창에 기대는 다른 행:** 없다. 근거는 둘이다.
  - pA의 시간 근거: r3 junit 77개, 7,855 고유 시험
  - 내 동작 근거: desktop을 쓰는 11모듈 1,621행에서 `DesktopRecorder.stop()` 한 호출 안의 재시도를 셌다. 306시험 318호출 가운데 재시도 루프를 한 번 넘게 돈 호출은 0이다. 한 번 실패하고 곧바로 올린 것은 ACK-03·WINDOW-03 둘뿐이다.
- **겹침 파일:** `test_management_commit_isolation.py`의 3-way 병합본 `644751428ce5c504`가 다음 넷에서 bytes까지 같다.
  - 새로 만든 병합
  - pA의 병합본
  - 내 r1 병합본
  - pA 병합 실행 tree의 파일

  그 tree에서 case 9·10·11과 D08이 **LF·CRLF 4/4**다.
- **r3 → r4:** 약해진 것이 없다.
  - 바뀐 bytes는 capture_start 시험(문 2개 추가, 단언 59개 같은 순서)과 g15 문서 한 줄이다.
  - 제품 3파일은 r3와 bytes가 같다.

# DEF-G15-R3 r4 재확인(p9)

## 0. 입력(bytes 확인, `check.json`)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 보고 `r4/report.md` | `4ef353c87efff01d` | 배정값과 같음 |
| 판정 `decisions-r8.json` | `63ef9a97…` | S3-1 r4에서 고침, S3-2 단위 밖(DEF-DESKTOP-RETRY-SPIN), overlap 병합본 |
| 내 r1 확인 | `5831a56f5763b4f3` | 근거 |
| 부록 r8 `r4/case-space-addendum-r8.md` | `d38ad7a4…` | 파일 시각 21:18:05. r4 시험·문서(21:23:40)보다 앞이다 |
| r4 후보 8파일 | `r4/sha256.txt` `1a98b239…`와 8/8 같음, CR 0 | `r4/candidate.diff` `a729df15…`를 새 `c8b9833` archive에 `git -c core.autocrlf=false apply`로 왕복해 8/8 같음 |

## 1. 확인 항목

### 1.1 S3-1: ACK-03의 재시도 창 0

- **bytes(r3 → r4):**

  | 파일 | r3 | r4 |
  | --- | --- | --- |
  | `tests/ui/test_capture_start_ui.py` | `1d08ff35` | `c33ffd9f` |
  | `docs/testing/g15-seal-mutex-cases.md` | `3ef75da2` | `1e4f40e5` |
  | recording / status / desktop / seal_mutex / case 11 / backpressure | 같음 | 같음(제품 3파일 포함) |

- **AST(capture_start):**
  - 단언 59 = 59, 같은 순서·같은 글자다.
  - 바뀐 함수는 `test_actual_capture_ack_failures_keep_pending_facts` 하나다.
  - 그 함수에 더한 문은 `if action == "stop":`과 `monkeypatch.setattr(desktop, "STOP_RETRY_WINDOW", 0.0)` 둘이다. 지운 문은 0이다.
  - partial-start·pause 갈래(ACK-01·02)는 그대로다.
- **사례 뜻:** g07 사례 문서 767행 "실제 부분 시작/일시정지/정지 ACK 실패, 정확한 종료 대기 text/상태"
  - stop 갈래 단언 넷은 그대로다: `WRITER_ACK_PENDING`, `ack_pending`, RECORDING, "종료 확인 대기 · 일부 원본 보존"
  - 창 0이면 첫 실패에서 바로 올리므로, BASE desktop과 같은 ACK 실패 상태에 닿는다.
- **내 재현(`runs/`, probe `tools/p9_retry_probe2.py`: 한 `stop()` 호출 안의 `_stop_clock` 읽기 수):**

  | 실행 | 결과 |
  | --- | --- |
  | `capstart-lf` / `capstart-crlf` | **493 / 493 passed**(3.15 s / 3.06 s) |
  | 그 안의 ACK-03 / WINDOW-03 | 각 2호출, 한 호출 최대 읽기 **2**(시작 1 + 실패 1회 뒤 올림), 0.0 s / 0.075 s |
  | `ma8`(pA `edits/MA8.json`: stop의 except에서 `_ack_pending = True` → `pass`) | **2 failed: ACK-03, WINDOW-03** |
  | `a03-nopatch`(대조: pA `edits/A03-NOPATCH.json`, ACK-03의 창 patch만 뺌) | 1 passed, **65.45 s**, 한 호출 읽기 **70,322,287**(r1의 7,580만 회와 같은 모양) |

  - MA8은 두 행 모두에서 `ack_pending` 단언이 살아 있음을 보인다. 그래서 창 0이 행의 판정 대상(정지 ACK 실패의 상태 사실)을 지우지 않았다.

### 1.2 같은 창에 기대는 다른 행이 없다는 근거

- **pA의 시간 근거(판독):**
  - r3 최종 bytes junit 77개, 7,855 고유 시험에서 20 s 이상인 28개를 셋으로 나눴다.
    - 창 의존: ACK-03 하나(고침)
    - R3 자신의 시간 행
    - desktop을 쓰지 않는 성능 행
  - desktop을 쓰는 27모듈만 보면, 20 s를 넘는 것은 ACK-03과 `test_unfinished_recovery`의 PERF 두 행이다. PERF 함수는 `RecordingService`를 직접 쓴다.
  - 내 r1 스캔(53모듈 16묶음, 20 s 이상)과 결론이 같다. 27모듈 목록은 내 `git grep`(`c8b9833`)과도 같다.
- **내 동작 근거(`scan-11`):** 대상은 desktop을 쓰는 27모듈 가운데 정지 실패 경로를 가진 11모듈이다(12모듈 미만이라 가벼운 실행).
  - 모듈: capture_start, append_fencing, track_health, desktop_independent, deletion_history_authority, packet_split, unit desktop, desktop_ui, track_health_ui, operation_busy_ui, recovery_ui
  - r4 tree, 1,621 passed

  | 측정 | 값 |
  | --- | --- |
  | `DesktopRecorder.stop()`을 부른 시험 / 호출 | 306 / 318 |
  | 한 호출 최대 읽기 1(첫 시도에 끝남) | 303 시험 |
  | 한 호출 최대 읽기 2(한 번 실패 뒤 바로 올림) | 2 시험: ACK-03, WINDOW-03 |
  | 한 호출 최대 읽기 0(`recording` 없음) | 1 시험 |
  | **재시도 루프를 한 번 넘게 돈 호출** | **0** |
  | 가장 긴 호출 | 0.394 s(`test_packet_split` GS06-W-032) |

  - 즉 이 11모듈에서 창 값에 닿는 호출은 없다. 창 값을 무엇으로 바꿔도 이 시험들의 결과와 시간은 같다(판독).
- **남은 16모듈:** 동작 스캔은 하지 않았다(L35 범위). pA·내 r1 시간 스캔만 있다. 그 모듈들은 모두 20 s 미만이다. 65 s 창에 기대는 행이면 65 s 이상이 걸린다.

### 1.3 겹침 파일의 3-way 병합본과 그 실행

- **병합:** `git merge-file`의 입력은 base `c8b9833` `f133139d`, ours `600d831c` `c72f37b9`, theirs r4 `304c62e2`다.
  - 충돌 0, `644751428ce5c504`다.
  - pA의 `r4/merge/…600d831c+R3.py`, 내 r1의 `review-p9-r1/merge/…`, pA 병합 실행 tree(`r4/candidate-600d831c-merge/`)의 파일이 모두 같은 bytes다.
  - 그 tree의 나머지 7파일은 r4 후보와 같다.
- **실행(runner가 병합본 hash와 tree 파일을 단언):**

  | 실행 | 결과 |
  | --- | --- |
  | `merge-lf`(I09·I10·I11·D08) | 4 passed(41.8 s) |
  | `merge-crlf` | 4 passed(42.1 s) |

  - D08은 600d831c의 사건 고정(`events["fenced"]`)을 가진 판으로 돌았다. R3 case 11 span(literal 5 → C)과 함께 통과했다.

### 1.4 r3 → r4 약화 없음

- capture_start: §1.1(단언 같음, 문 2개 추가)
- g15 문서 §21.1 capture_start 행 한 줄: WINDOW-03만 적던 것에 ACK-03과 그 이유(가짜 stop이 즉시 실패, 진행 0, 창이 열려 있으면 65 s)를 더했다. 다른 줄은 같다.
- 나머지 6파일은 bytes가 같다. 그래서 r3의 변이 26·모듈·53모듈 회귀 기록이 그대로 r4에 해당한다(시험·제품 bytes 동일). 바뀐 capture_start는 위에서 LF·CRLF로 다시 돌렸다.

### 1.5 제품 bytes가 r3와 같음

- `src/recoryn/app/recording.py` `27a28993`, `status.py` `1300e4b3`, `desktop.py` `d1a4ffa0`가 r3 후보와 bytes까지 같다.
- S3-2(재시도 루프의 쉼)는 판정 r8대로 이 단위 밖(DEF-DESKTOP-RETRY-SPIN)이고, 제품은 바뀌지 않았다.

## 2. 실행(이 PC, 가벼움, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB, 7회: RAM 11.3~12.0 GB, commit 6.9~7.6 GB)

- runner `tools/run.py`(내 r1 runner에서 파생)
  - `cand`는 r4 후보를, `merge`는 pA 병합 tree(병합본 hash 단언)를 `git archive c8b9833` 위에 얹는다.
  - import 출처 단언, `-W error::ResourceWarning`
  - scratch는 실행마다 지웠고 남은 것은 0이다.
- probe `tools/p9_retry_probe2.py`: `DesktopRecorder.stop` 감싸기, 한 호출 안의 `_stop_clock` 읽기 수
- 실행 결과는 §1.1~§1.3이다.

## 3. 기록(심각도 없음)

- **R-1(이전 산출 덮어씀):** pA가 `build/def-g15-r3/candidate/tests/ui/test_capture_start_ui.py`(813f35b 기준 사본)를 r4 bytes `c33ffd9f`로 맞췄다(보고 §6).
  - 그 폴더는 r6 HEAVY·§H.4 기록(`1d08ff35`)의 사본이었다. 이제 그 hash와 맞지 않는다.
  - `r3/candidate/`는 그대로(`1d08ff35`)라 r3 기록의 추적성은 남는다.
  - 이전 판의 사본은 바꾸지 않거나, 바꿨다는 사실을 그 판의 기록 옆에 적는 편이 낫다.
- **R-2(동작 스캔 범위):** 27모듈 가운데 11모듈이다. 나머지 16모듈은 시간 근거만 있다(§1.2).
- **R-3(MA8):** 26 집합 밖의 확인 변이다(부록 r8). 변이 26은 r3 bytes 기록 그대로다.

## 4. 운영

- **쓰기:** `build/def-g15-r3/review-p9-r2/` 안에만 썼다: 이 보고, `check.json`, `tools/`, `runs/`
  - pA 산출은 읽기만 했다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0

## r5 비작성자 검토(root 하위 검토자, ACCEPTABLE S3 6, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 6

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§3·§4 표는 요지만 옮겼다. 근거는 같은 폴더의 `runs/`(17개), `tools/`, `edits/FORCE3.json`, `overlap/`, `ast.json`, `trees.json`이다. root 판정은 `build/def-g15-r3-contract/decisions-r11.json`이다.

# DEF-G15-R3 r5 비작성자 검토(D06, 작성 rcy-claude-p9, 최종 승인 아님)

- 대상: `r5/report.md` `7fdc9795`, 후보 `test_seal_backpressure.py` `b378a261`·`test_management_commit_isolation.py` `bf3bd081`, `candidate.diff` `6720119a`, 부록 r9 `73d28569`(봉인 06:36:40Z, 후보는 66초 뒤), post-1 `d27b6015`.
- 기준: CI 로그 `build/ci-evidence/{4eea3ec3,dd16430c}-core{311,313}.log`, `decision-ci-flake-r8.json`, 4eea3ec3의 `recording.py`·`desktop.py`, 42e23f41의 `library.py`·`deletion_history.py`.

## 1. CI 실패 행별 원인 — 모두 일치

| 행 | 재현 |
|---|---|
| R3C-2b-a·H2-1·H2-2 | r4 +6 ms에서 같은 세 단언, pressure 0 |
| R3C-1a | r4 +6 ms와 +10 ms+cov에서 `assert 0 > 0` |
| H2-6-a | r4 +10 ms+cov에서 고정 6 s 구동이 첫 사건을 놓침(한 단계 덜 느린 서명) |
| R3F-4-a | r4 kill 자식 +12 ms에서 `assert (19 == 0)`, accepted = journal |
| isolation I11 | 권한 수명 30 s, CI 3.11 약 81 block/s에서 C=10 warm 약 35 s(C=5면 23 s), 3.13은 30 s 안 |
| G15-START ×2 | r4 + actor 실패 주입에서 같은 잔류 4 이름, 2행 실패 |
| GS06-G-007/008 | 확률적(잔류 있을 때) |
| 3.11 120분 취소 | non-daemon 4개가 종료를 막음(재현) |

- CI 처리량: 3.13 약 116~143 block/s, 3.11 약 81 block/s, 2 트랙 실시간 200 block/s.

## 2. 제품 결함 배제

- C 계산, 단계 알림 순서, kill 회복(accepted = journal), I11 fail-closed 모두 설계대로. 느린 소비자는 결함을 숨기지 않는다(r5 느린 모형 실행 다섯이 `assert_common` 통과, CI 3.11 보존 행 통과).

## 3. 의미 보존(r4 → r5)

- 독립 AST: back-pressure 단언 123 = 123(둘러싼 제어 흐름까지 같음, 상수 같음), isolation은 F5 단언 하나 삽입. ruff 통과, CR 0.
- F1~F6 각각 의미 유지(F1은 r4의 암묵적 상한만 빠짐 — FIFO 크기는 R3F-0·R3F-4-a가 따로 고정).
- 제품 변이 r5 재실행: MC1, MC2, MH1, MH2, MH6 모두 KILLED.

## 4. 강건성(LF probe)

| 실행 | 결과 |
|---|---|
| r4 / r5 +3 ms | 통과 / 통과(판별력 없음, S3-2) |
| r4 / r5 +6 ms | 4 failed(CI 단언 그대로) / 6 passed, 잔류 0 |
| r4 / r5 +10 ms + cov(처리량 CI 3.11과 같음) | R3C-1a·H2-6-a 실패 / 6 passed, 잔류 0(106 s) |
| kill 자식 r4 +12 / r5 +12·+25 ms | `19 == 0` 실패 / 둘 다 통과 |

## 5. F6 강제 실패

- 주입 셋(actor 전, M1 hold 안, CI 경로)에서 r5는 I09~I11만 주입 메시지로 실패, 나머지 10행 통과, 잔류 0, 29.5 s 정상 종료. r4는 잔류 4개, G15-START 2행 실패, 90 s에 끊음.

## 6. 겹침

- CI-TIMING-06-FIX hunk `@@ -2187` → r5 isolation 2199행(+12)에 한 번 맞고 결과 `d48ea1b51849f2e0`(단언 235)이 p8 seq-top r4 base와 같다. R1 r3 isolation hunk(129~470행)와 충돌 없음. r5 제품 bytes 0.

## 7. 발견(모두 S3)

- S3-1: r5 보고 §1의 3.13 시점 서술(dd16430c 3.13 첫 거부 2.67 s가 붙잡기 4.27 s보다 앞)이 틀렸다. 결론 영향 없음.
- S3-2: +3 ms 모형 판별력은 부하에 달렸다. 모형을 측정 처리량으로 적는다.
- S3-3: 제품 변이 재실행(MC1·MC2·MH1·MH2·MH6 KILLED)을 공개 근거에 넣는다.
- S3-4: F6의 남는 틈(`recorder.start()`부터 `try:`까지, 실패 경로 `join_writer()` 기한 없음).
- S3-5: GS06-G는 잔류 worker에 계속 약하다(suite 끝 `recoryn-*` 잔류 guard 권고). CI 3.11 core는 pytest 1:49:07로 120분 한도 여유 약 9분.
- S3-6(R3 밖, 기존 제품 위험): CI급 디스크에서 2 트랙 소비자는 실시간의 40~70%만 처리했고 오디오의 30~60%가 `QUEUE_DROP`으로 계수됐다(fail-closed, 보존, §17.2 C00이 받아들인 성질). H2 알림은 sealer back-pressure만 다뤄 이 손실은 사전 알림 없이 손실 줄만 나온다. 제품 위험 목록에 둔다.

## 8. 재실행

- r4 tree = 42e23f41 archive + R3 r4 후보 7파일 + 600d831c 병합 isolation(4eea3ec3과 576파일 blob 단위로 같음), r5 = r4 + 두 파일. 출처 단언.
- CRLF r5 R3 3모듈 163 passed(842.8 s), 잔류 0. LF 모듈 전체는 30분 한도로 하지 않음(probe와 p9 LF 656 passed).
- 17회, 28.1분, 한 번에 하나, free commit 11.3~11.6 GB. tree 삭제.
