# DEF-G15-R1 건강 checkpoint 전용 thread(SLOW-4)와 D08·L21 시험 고침 검토

이 문서는 비작성자 검토 여덟 개를 바이트 그대로 싣는다(여덟 원문 모두 LF). 셋은 검토자가 자기 검토 폴더에 직접 쓴 파일이다. rcy-claude-pb의 구현 WIP 사전 검토 pre1(`build/def-g15-r1/review-pb-pre1/report.md`)과 제품 검토 r1(`build/def-g15-r1/review-pb-r1/report.md`), 그리고 U2 작성자 rcy-claude-pa의 D-9 (i) 검토(`build/def-g15-r1/review-pa-d9/report.md`)다. pB는 이 단위의 계약 작성자이고, pA는 U2(`library.py`의 root 재획득 경로) 작성자다. 둘 다 구현과 재정렬 작성자(rcy-claude-p8)가 아니다. 나머지 다섯은 root가 띄운 하위 검토자(확인자)의 반환 본문을 root가 저장한 사본이다. 계약 r1 검토(`build/def-g15-r1-contract/review-root-r1/report.md`), 계약 r2 재확인(`build/def-g15-r1-contract/review-root-r2/report.md`), 재정렬 seq-top r1·r2 확인(`build/def-g15-r1/seq-top-check-root/report.md`), r3 재확인(`build/def-g15-r1/seq-top-check-root/r3/report.md`), r4 확인(`build/def-g15-r1/seq-top-check-root/r4/report.md`)이다. 하위 검토자는 계약 작성자도 구현 작성자도 아니다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 다섯 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 일부 근거 서술과 표는 요지만 옮겼다(범위는 각 메모가 적는다). 실린 bytes는 판정 r1~r8이 입력으로 적은 sha(`9846657a2984a654`, `6bb0fdd35b213080`, `c7a42dd80649d0c2`, `8977392ca6aa4d4e`, `37fea83dd31592dc`, `ae15e457acaba8d3`, `8099a1b926f94d1d`, `4882d72b155571e3`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`runs/…`, `tools/…`, `merge/…`, `doc/…`, `probe/…`, `evidence/…`, `work/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 비작성자 Claude 검토를 쓴다(D06).

결함(SLOW-4, 계약 r2 §0): 녹음 중 소비자 thread(writer)가 주기적인 건강 checkpoint COMMIT을 직접 했다(`_consume`의 `queue.Empty` 갈래와 packet 마지막 fragment 뒤의 `_checkpoint_health()` 두 호출). COMMIT 하나가 capture queue 여유(2트랙 1.28초, 1트랙 2.56초)보다 길면 그동안 들어온 block이 거부되어 QUEUE_DROP 손실로 계수됐다.

고침(계약 선택지 A, 판정 r1·r2): 건강 쓰기는 run마다 하나인 non-daemon 건강 thread `recoryn-health-<sid>`가 맡고, 소비자는 건강 SQL을 쓰지 않는다. thread는 `_begin_epoch`에서 `_accepting = True` 블록 뒤, G15R-02 try 밖의 자기 try에서 시작한다(R1R-02). 시작 실패는 handle을 비우고 쓰기 연기(RAM note, marker 대기, SQL 없음)로 분류하며 `start()`는 성공한다. 정지 Event, capture queue 닫힘, `_writer_error`, 소비자 종료, run id 변경 가운데 하나면 0.1초 조각 안에 끝나고, 진행 중 시도는 마친다(R1R-01). Event는 `_drain`, `join_writer`, G15R-02와 begin 실패 경로가 세운다(제품의 `self._health_stop.set()` 네 곳). ACK tuple 셋째 원소(형식 그대로), `worker_alive`, `_join_workers`가 소비자와 건강 thread를 함께 본다. 비정상 종료(BaseException)는 drain이 쓰기 연기로 분류한다. 다음 시도는 직전 시도가 끝난 뒤 max(1초, 2 × 직전 시도 시간)에 한다(K). library에서는 건강 thread의 bound만 root를 획득마다 최대 `T_root` 50 ms, bound 누적 `W_cap` 150 ms 기다리고(W), 모든 health bound가 COMMIT 반환 뒤 root를 다시 잡을 때마다 0.5초 조각으로 1.0초까지 기다린다(`T_post`, `_acquire_post_commit_root`, D-9 (i), F2 `_acquire_publication_root`와 같은 모양). 그래서 짧은 root 보유가 끈적한 세션 fence를 남기지 않는다(R1R-03, U2-OBS-2). 어느 상한이든 넘으면 전처럼 `_HealthDeferred`이고, `T_post`를 넘는 root 보유의 fence만 잔여다(I5 (a)). P(health bound의 `_HealthDeferred`를 capture 권위 확인이 지우지 않음)는 G-P08b r4가 같은 코드로 먼저 공개해 이 diff에 없다(추록 AD-31). 행 F5a~F5d와 변이 MP1·MP2는 남는다(AD-32). 새 대기 간선 셋(W, `T_post`, join)은 모두 상한이 있고 새 대기 순환이 없다(`lock-order-note.md`, 계약 r2 재확인 §0, pB r1 §1). `T_post`는 재획득마다 새로 쓰는 예산이고 health section은 COMMIT 뒤 root를 두 번(COMMIT 반환 뒤와 PRAGMA busy_timeout 복원 때) 다시 잡으므로, COMMIT 뒤 D 보유의 최악은 약 2 × `T_post`(약 2초)다. G09D-01의 10초 안이다(pA 검토 RD9-01, 판정 r8). 그래서 정지 지연 상한은 시도당 bound 수 n ≤ 4에 대해 n × (`W_cap` + d_COMMIT + 2 × `T_post`)로 읽는다. 남는 것은 계약 I1의 단일 writer 예외다. 건강 bound가 W·`T_post` 동안 D를 쥐어 sealer 등록이 그만큼 기다린다. 제품 변경은 부모 대비 `src/recoryn/app/recording.py` +109/−8, `src/recoryn/storage/library.py` +54/−2줄이다. 더한 제품 줄에 SQL 문·네트워크·파일 쓰기·로그·print·예외 문자열은 없다(이 생성기가 확인).

시험: 새 `tests/integration/test_health_checkpoint_thread.py`(32개 시험 함수, 경우의 수 45행·노드 47)가 수명, ACK, W·`T_post`·K, 분류, 느린 건강 COMMIT(S 행)을 본다. S 행의 실시간 문턱(거부 0, `checkpoint_seq` ≥ 4, S11의 n ≥ 4·duty ≤ 0.4)은 `RECORYN_R1_STRICT_TIMING=1`(로컬 HEAVY)에서만 단언하고, CI에서는 junit 속성으로 기록한다(판정 r3 PB-R1P-02 (나), AD-29). bytes·손실·영속 분기 같은 공통 단언은 늘 한다. `pyproject.toml`은 바꾸지 않았다. 적응은 다섯 파일이다. `tests/integration/test_packet_split.py` GS06-G는 '영속 checkpoint는 packet 전체 또는 0만 센다'로 바뀌었다(AD-23). `tests/integration/test_health_deferral_resolution.py` C-5의 주입 조건은 건강 thread를 건강 쓰기 주체로 본다(AD-34). `tests/integration/test_append_durability_crash.py`의 forced 행 G17-NS-03b·05b는 stage-13 stop 직전에 거부 한 번을 최대 10초 기다린다(AD-42). `tests/unit/test_library_db_lanes.py` L21은 관측 창에 I14 방식 정지를 둔다(AD-28, 판정 r3 L21 (A)). WIP에서 후보 단독 10/10 실패, BASE 10/10 통과였다. 진단 탐침 둘 가운데 `probes/test_l21_probe.py.txt`는 후보에서 두 번 다 실패를 재현했고(`l21-probe`·`l21-probe2`), 건강 기회를 멈춘 `probes/test_l21_quiet.py.txt`는 후보 5/5 통과였다. 고친 뒤 L21 ×10 통과다. `tests/integration/test_management_commit_isolation.py`는 D08이다(아래).

D08(`_d08_order`): R1에서는 건강 COMMIT과 그 capture fence가 건강 thread에서 난다. 부모 사슬의 CI-TIMING-05-FIX(`600d831`) 사건 고정은 건강 writer를 소비자(`who() == "writer"`)로 전제한다. 그래서 그 판 그대로는 R1에서 D08이 15초 대기 끝에 실패한다(pB r1 PB-R1-01 실측). 공개 판은 R1의 `health_writer` 적응(`who()`의 `"health"`, park·hook, 첫 fence thread 단언)을 남기고, 05-FIX의 대기 조건을 `who() != health_writer`로 넓혔다(seq-top AD-40, 판정 r4). seq-top r1·r2 확인의 S2-1(R1에서 mark-first의 소비자·sealer marking 순서가 고정되지 않음, 탐침 P1로 1 failed 재현)은 r3에서 고쳤다. mark-first에서 sealer가 아닌 marking은 `events["marked"]`를 기다리고 `waited_for_sealer_mark`로 기록한다(판정 r5). r3 재확인이 S2-1과 S3-2(문구)를 닫았고, 남은 관찰(`hand_off` 주석과 docstring)은 r4가 고쳤다. 부모 대비 isolation의 assert는 235 = 235이고, 바뀐 최상위 정의는 `_d08_order`·`_d08_order_facts` 둘, hunk 14개(+62/−29)이며 모두 부모의 431행까지에 있다(이 생성기 확인). 06-FIX의 `stop(timeout=60.0)`과 R3 r5의 F5(M1 전 `verify_deletion_history(fresh=True)`)·F6이 남아 있다.

계약과 판정: rcy-claude-pb가 계약 r1·r2를 썼다. 계약 r1 검토(CHANGES_REQUESTED S2 3·S3 7) 뒤 판정 r1(`abcb68cc`)이 수명(R1R-01), 시작 자리(R1R-02), 끈적한 fence의 결정 (i) `T_post`(R1R-03, D-9)와 S3 일곱을 정했다. 계약 r2 재확인(RECHECK_FAIL S2 2·S3 4. 제품 규칙은 문언으로 닫혔고 새 lock 순환·멈춤·건강 데이터 손실은 없음) 뒤 판정 r2(`f4711252`)는 계약 r2를 제품 규칙의 기준으로 받고 R2R-01~06을 구현 봉인에서 닫게 했다. 판정 r3(`5fc97bb4`)은 pB 사전 검토 pre1의 셋(BASE 실측 추록, S 행의 CI 판정은 상대 판정·특성 기록, D08 사건 고정)과 L21 (A)를 정했고, heavy 판정 r1(`d5df54a3`)이 변이 24의 HEAVY 조건을 정했다. 판정 r4(`8e0ce8aa`)가 pB r1(ACCEPTABLE S3 1)로 R1 제품 diff를 받고 PB-R1-01의 재정렬 지침을 정했다. 판정 r5(`fcc7dd0e`)는 seq-top r1·r2 확인의 S2-1·S3-2를 고치게 했고, 판정 r6(`559576ec`)이 seq-top r3를 받았다. 판정 r7(`2255e880`)이 seq-top r4를 받고 이 공개(부모 `f04acb9d`, 사례 문서는 확인자 병합본, root 손질 S3-A·S3-B, TEST-QT-LIFETIME-02는 R1 위)를 정했다. 판정 r8(`0fbc0da7`)이 pA의 D-9 (i) 검토로 판정 r1 R1R-03의 검토 조건을 닫았고(제품 변경 없음), RD9-01을 사례 문서 §22.5와 이 문서에 적고, RD9-02를 후속 DEF-TPOST-OBS로 두고, RD9-03으로 이 commit이 U2 경계 문서의 U2-OBS-2 한 줄을 고치게 했다.

D-9 (i) 검토(pA, ACCEPTABLE S3 3): 판정 r1 R1R-03이 구현 때 U2 작성자 검토를 조건으로 둔 `T_post`(U2 파일 `library.py`의 COMMIT 뒤 root 재획득)를 pA가 보았다. 별도 상한·F2 모양·모든 health bound 적용, hook 행 F9와 변이 MR3(KILLED), 잔여 행 F10, 제어 thread 행 F12, I5 분할(F9·F10 / F6a), lock-order 논증(root 보유자의 SQL 진입은 `ROOT_SQL_REENTRY`로 거부)이 판정·계약대로라고 보았다. U2의 다른 경계와 G-P09a a-2 설계(유지보수 gate는 새 입장만, drain 중 root·`_sql_gates_lock` 비보유)와도 부딪치지 않는다고 보았다. probe 한 번(`git archive f04acb9d` + R1 후보, 3 passed)으로 health section의 COMMIT 뒤 root 재획득 수를 셌고(최대 2), 발견은 S3 셋이다. RD9-01은 `T_post`가 bound당이 아니라 재획득당이라 COMMIT 뒤 D 보유 최악이 약 2 × `T_post`라는 것, RD9-02는 `T_post` 대기와 F10 잔여를 셀 기록이 없다는 것, RD9-03은 U2 문서의 U2-OBS-2가 '닫을 예정'으로 남는다는 것이다.

경우의 수: p8이 코드·시험 전에 `build/def-g15-r1/case-space.md`(`2ac4c70a…`, 2026-12-23T22:51:44Z, `case-space-seal.txt`)를 봉인했다. 봉인 §0이 R2R-01~06과 D-9 (i)를 항목마다 닫고(pB pre1 §1 확인), 행 45(계획 r2 43 + L10·F12)와 변이 24(계획 23 + MA2)를 정했다. 봉인본은 고치지 않았다. 봉인 뒤 차이는 추록 `case-space-addenda.md`(AD-1~39, AD-30b·37b 포함)와 재정렬 부록 `seq-top/addendum.md`(AD-40~42)에 있다. 추록에는 BASE 이동(AD-1·31), 시험 장치(AD-4 Connection factory COMMIT seam 등), 행 정의, 판정 r3 처리(AD-27~30), 변이 첫 실행 뒤 고침(AD-35~39)이 있다. AD-35~38은 변경 전 고정이 아니라 실행 뒤 기록이다(pB r1 O-4). BASE 예상은 실측으로 18/29(S1·S2·S7은 부하에 따라 실패)로 정정했다(AD-30·30b).

작성자 증거(BASE `c8b9833` + G-P08b r4, AD-31): HEAVY 엄격 S 묶음 H-R1-S는 2026-12-24T11:50:25Z 다른 Recoryn 시험 0에서 14/14(S1~S12 엄격 + F4 + O2, 217.56 s)였다. 변이 24의 첫 실행(12:01~12:10Z, 묶음마다 함께 돈 Recoryn pytest 1개)은 18 KILLED, 5 SURVIVED(MT1·MT3·MT4·MF1·MO2), 1 TIMEOUT(MJ1)이었고, 다르게 나온 여섯은 한 번 다시 돌려도 같았다. 원인은 변이 구현이 계획보다 약함(MT1·MT3, AD-35), 시험 약점(MF1·MJ1, AD-36·38), 지정 행이 가를 수 없음(MT1 S5·MT3·MT4·MO2, AD-37·37b)이었다. 고친 뒤 24/24 KILLED다(`verdicts.json`, `runs/mutants-final.json`). MJ1에서는 행이 모두 실패한 뒤 남은 non-daemon 건강 thread가 interpreter 종료를 막았다(AD-39). pB r1이 최종 시험 bytes에서 MJ2·MS1·MA2·MJ3을 다시 돌려 4/4 KILLED였다. 이 생성기는 변이 24개의 편집 앵커가 공개 제품 bytes(`recording.py`·`library.py`)에서 각각 정확히 한 번 맞음을 확인했다(변이한 자리가 재정렬 뒤에도 그대로 있다). 변이를 공개 bytes에서 다시 돌리지는 않았다. 가벼운 실행은 새 모듈 LF·CRLF 47/47(312.23 s·307.66 s), G-P08b 모듈 on R1 64/64(209.62 s), isolation 27·lanes 86·packet_split 117(CRLF 세 모듈 합 230), D08 ×10, L21 ×10, 회귀 846(`test_append_fencing` 183, `test_track_health` + `test_health_crash` 425, `test_append_durability_crash` 134, `test_seal_mutex` 104), ruff·format 276파일, mypy 103 source files 0 issue였다. BASE는 엄격 모드 15 failed / 32 passed, CI 방식 7 failed / 40 passed(L6·L10·T5·F6a·F9·F12·D1)였다. 부하 관찰로, 다른 시험 10개가 겹친 후보 실행 한 번에서 S11 거부가 574였고 다시 3회는 0이었다.

재정렬(seq-top r1~r4, 작성 p8): r1은 `42e23f4` + DEF-G15-R3 r4 위로 R1 파일마다 3-way 병합했다(`recording.py`·`library.py`·isolation 충돌 0, AD-40~42). r2는 CI-TIMING-06-FIX의 isolation hunk를 얹었고, r3는 S2-1·S3-2를 고쳤다. r4는 기준을 `42e23f41` + R3 r4 제품 + R3 r5 시험 2파일 + 06-FIX(= `dd16430` + R3 r5 시험 2파일)로 바꿨다. isolation은 R3 r5판 위에 06-FIX를 3-way로 얹은 `d48ea1b5` 위에 R1 r3을 3-way로 얹고(`54b91b65`), `hand_off` 주석과 docstring만 고쳐 `7460f9fe5074b7b6`이 됐다. r4 실행은 isolation LF·CRLF 27/27, D08 ×5, 확인자 탐침 P1 ×3, 새 모듈 LF·CRLF 47/47, R3 back-pressure LF·CRLF 32/32였다. seq-top r1·r2 확인은 S2-1을 찾았고(CHANGES_REQUESTED), r3 재확인은 ACCEPTABLE S3 1(문서 S3-1은 다음 재정렬로), r4 확인은 ACCEPTABLE S3 2(S3-A·S3-B)였다.

공개 부모 tree 실행(r4 확인 §4): 확인자가 `f04acb9d`의 `git archive`(LF와 `core.autocrlf=true` 두 벌)에 R1 여덟 파일과 병합 문서 `7c536fd9`를 얹고, 모든 파일을 대조했다(584파일 가운데 R1 아홉을 뺀 575개는 `f04acb9d` blob 그대로, bad 0). LF에서 isolation 27, 새 모듈 47(298.67 s), D08 ×3, back-pressure 32, CRLF에서 isolation 27, 새 모듈 47(308.35 s)이 통과했다(합 1,354 s, 실행 전 다른 Recoryn pytest 0~2개). D08 fence-first 기록은 다섯 실행 모두 첫 capture fence를 건강 thread가 냈고(`marks_before` 0), 소비자·sealer marking이 그 fence를 기다린 뒤 `SESSION_OPERATION_IN_PROGRESS`로 거부됐다. mark-first는 sealer가 fence 0에서 marking하고 끝났다. 이번 mark-first 실행은 S2-1 대기 경로를 직접 지나지 않았다(p8 r4의 P1 ×3이 덮음). 이 실행의 문서는 아래 root 손질 전 병합본이다. 손질은 문서 문장만 바꾸고, 부모에서 사례 문서를 읽는 코드·시험은 없다(모듈 docstring 세 곳이 이름만 적음, 이 생성기 확인).

공개 판 사례 문서(판정 r7): `docs/testing/g15-seal-mutex-cases.md`는 r4 작성자 문서가 아니라 확인자의 3-way 병합본이다. base는 r4 기준 문서(`dd16430` 판 `1e4f40e5`), ours는 부모 문서(`e6ffd1ca`, R3 -r2가 21.6을 덧붙임), theirs는 r4 작성자 문서(`0629a172`)다. 양쪽이 21.5 끝에 덧붙여 충돌이 1개 났고, 21.6 → 빈 줄 → §22 순서로 풀었다(`7c536fd9d7062e74`, 1,881줄). 이 생성기가 확인자 입력 셋의 bytes를 대조하고 `git merge-file -p`를 다시 돌려 확인자의 원 출력과 같음을 보았고, 같은 풀이로 병합본을 다시 얻었다. 병합본은 부모 문서 + R1 블록(§22)이다. 그 위에 root 손질 7개를 정확한 치환으로 적용했다. S3-A-1~4와 S3-B는 판정 r7, ORDER와 RD9-01은 판정 r8이다. 치환마다 옛 글이 §22 안에 정확히 한 번 있고, 새 글이 손질 뒤 정확히 한 번 있음을 단언했다(한 줄을 끼우는 S3-B·RD9-01은 기준 줄도 한 번). S3-A는 확인자 제안(`proposed-doc-edits.md` `594023db`)을 따르되 다음을 맞췄다. 제안의 'main `22efcfbd`'는 확인 시각의 main 이름이라, 사슬을 `42e23f41` 위에서부터 단위 이름(C4-DOCS -r2 등)과 함께 적었다. 새 시험 파일은 부모와 r4 기준 모두에 없다는 것을 괄호로 더했고, S3-A-3에는 병합한 쪽(root 확인자)과 base(r4 기준 문서)를 더했다. 제안이 '뺄 수 있다'고 한 '잠정' 둘은 뺐다. 'r4 실행(잠정 기준'은 그 실행이 부모 tree가 아니었음을 남기려고 'r4 실행(r4 기준 tree'로 적었다(S3-A-2, S3-A-4). S3-B는 제안의 '가 안'대로 §22.5 r4 항목 아래, '- **병합:**' 줄 앞에 한 줄을 끼웠고(아래 전·후에 그 기준 줄을 함께 적는다), 21.6 본문은 그대로다. ORDER는 §22 BASE 줄 끝의 공개 순서 문장이다. 판정 r7대로 TEST-QT-LIFETIME-02를 이 단위 위로 적었고, 그것과 DEF-DESKTOP-RETRY-SPIN 사이의 순서는 판정에 없어 적지 않았다. RD9-01은 §22.5 끝(r4 실행 목록 뒤)에 한 문장 한 줄을 더했다. §22.1의 정지 지연식 줄은 고치지 않고, 그 줄이 이 배수를 넣어 읽힌다는 것을 RD9-01 줄이 적는다. 부모 대비 사례 문서는 +105/−0줄로 순수 덧붙임이다. 손질 줄은 병합본 → 공개 문서 기준 1790행 → 1790행, 1856행 → 1856행, 1876행 → 1877행, 1883행(새 줄)이다.

**S3-A-1(§22 BASE 줄) 전:**

```text
지금(seq-top r4, 잠정)은 main `42e23f41` + DEF-G15-R3 r4 제품(`4eea3ec`의 src) + R3 r5 시험 2파일(back-pressure, isolation) + CI-TIMING-06-FIX(isolation hunk)이고, 다시 맞춘 기록은 22.5에 있다.
```

**S3-A-1 후:**

```text
공개 부모는 CI-TIMING-06-FIX -r2 `f04acb9d`다(`42e23f41` 위 사슬: C4-DOCS -r2 `22efcfbd` → AM-3 `76f5c1d3` → G-P09a a-1 `10820e2b` → C4-LOCK r5.1 `1872e6c6` → DEF-G15-R3 -r2 `204a880f` → CI-TIMING-06-FIX -r2 `f04acb9d`). R1이 바꾸는 아홉 경로 가운데 이 부모의 blob이 seq-top r4 기준(main `42e23f41` + R3 r4 제품 + R3 r5 시험 2파일 + 06-FIX)과 다른 것은 이 문서(R3 -r2가 21.6을 덧붙임)뿐이다(새 시험 파일은 양쪽 모두 없다). 다시 맞춘 기록은 22.5에 있다.
```

**S3-A-2(§22.5 r4 항목 머리) 전:**

```text
  - r4(root r275, 잠정): 기준을 main `42e23f41`
```

**S3-A-2 후:**

```text
  - r4(root r275): 기준을 main `42e23f41`
```

**S3-A-3(§22.5 r4 항목 끝) 전:**

```text
증거는 `seq-top/r4/`다. R3 r5 재확인에서 바뀌면 다시 맞춘다.
```

**S3-A-3 후:**

```text
증거는 `seq-top/r4/`다. 공개 판은 부모 `f04acb9d` 위다. 이 문서만 root 확인자가 3-way로 병합했다(base는 r4 기준 문서, 양쪽이 21.5 끝에 덧붙여 충돌 1, 21.6 다음 22로 풀었다). 나머지 여덟 파일은 부모 blob이 r4 기준과 같아(새 시험 파일은 양쪽 모두 없다) r4 bytes 그대로다.
```

**S3-A-4(§22.5 r4 실행 줄) 전:**

```text
- **r4 실행(잠정 기준, 이 PC,
```

**S3-A-4 후:**

```text
- **r4 실행(r4 기준 tree, 이 PC,
```

**S3-B(§22.5 r4 항목 아래 한 줄, 21.6 줄 번호) 전:**

```text
- **병합:** `recording.py`(R3)·`library.py`(FINALIZE)·isolation 시험(600d831c + R3)은 충돌 0이다.
```

**S3-B 후:**

```text
    - 21.6의 isolation 줄 번호: R1이 그 앞의 `_d08_order`·`_d08_order_facts`를 고쳐 줄이 33줄 늘어, 21.6 '남는 틈'의 `recorder.start()`(1369행)와 `try:`(1498행)는 R1 공개 뒤 1402행과 1531행이다. 21.6 본문(DEF-G15-R3 -r2)은 그대로 둔다.
- **병합:** `recording.py`(R3)·`library.py`(FINALIZE)·isolation 시험(600d831c + R3)은 충돌 0이다.
```

**ORDER(§22 BASE 줄의 공개 순서) 전:**

```text
공개 순서는 R3 r5 → CI-TIMING-06-FIX → 이 단위 → DEF-DESKTOP-RETRY-SPIN → CI-TIMING-07 → 07B다(`build/ci-timing-07-sweep/decisions-r1.json`).
```

**ORDER 후:**

```text
공개 순서는 DEF-G15-R3 -r2 → CI-TIMING-06-FIX -r2 → 이 단위다. 이 단위 위로 TEST-QT-LIFETIME-02가 온다(판정 r7: 그 conftest 변경이 이 단위를 막지 않도록 이 단위 위로 옮김). 그 밖의 뒤 순서는 DEF-DESKTOP-RETRY-SPIN → CI-TIMING-07 → 07B다(`build/ci-timing-07-sweep/decisions-r1.json`).
```

**RD9-01(§22.5 끝에 한 줄, COMMIT 뒤 D 보유) 전:**

```text
  - R3 back-pressure(R3 r5 시험) LF / CRLF 32 / 32
```

**RD9-01 후:**

```text
  - R3 back-pressure(R3 r5 시험) LF / CRLF 32 / 32
- **COMMIT 뒤 D 보유(U2 작성자 pA의 D-9 (i) 검토 RD9-01, 판정 r8):** `T_post`는 root 재획득마다 새로 쓰는 예산이고 health section은 COMMIT 뒤 root를 두 번(COMMIT 반환 뒤와 PRAGMA busy_timeout 복원 때) 다시 잡으므로, COMMIT 뒤 D 보유의 최악은 약 2 × `T_post`(약 2초)로 G09D-01의 10초 안이며, 계약 §5.7의 문언과 R2R-03(a)의 정지 지연식(22.1)은 이 배수를 넣어 n × (`W_cap` + d_COMMIT + 2 × `T_post`)로 읽는다.
```

U2 경계 문서(판정 r8 RD9-03): 이 commit은 `docs/implementation/g04-management-commit-boundary.md`의 U2-OBS-2 항목(§'남는 위험(결정 R27의 셋에 더함)', 부모 350행) 한 줄에서 3곳을 정확히 바꾼다. 부모 blob은 `42e23f41` blob(`212045fa`)과 같고, `42e23f41`부터 부모까지 어느 commit도 이 문서를 바꾸지 않았다. 옛 글은 셋 다 부모 문서에 정확히 한 번(그 줄 안에) 있고, 바뀐 줄은 그 한 줄이다(+1/−1). RD9-03은 '닫을 예정' 문장을 닫힘 문장으로 바꾼다. 공개 문서 비작성자 검토(root 배정, CHANGES_REQUESTED S3 2)의 R1PUB-DR-01에 따라, 같은 줄 뒤쪽의 규칙 설명에서 닫힘 문장·RD9-01과 어긋나던 '제안 1.0초'와 'D 보유 상한 포함'(`T_post`는 재획득당 예산이라 D 보유 상한이 아님)과, 끝의 'U2 작성자 pA가 검토한다'(검토는 이미 끝남)를 뺐다(R1PUB-DR-01a·b). 같은 검토의 R1PUB-DR-02에 따라 이 문서와 사례 문서 RD9-01 줄은 최악값의 근거인 COMMIT 뒤 재획득을 하한이 아니라 정확한 횟수, 두 번(COMMIT 반환 뒤와 PRAGMA busy_timeout 복원 때)으로 적는다. 공개 `library.py`의 `_health_transaction`이 `finally`에서 `PRAGMA busy_timeout`을 되돌리고, pA probe가 본 재획득 수는 최대 2였다(이 생성기 확인). pA 검토 원문의 '최소 두 번'은 원문 그대로 둔다.

**RD9-03(`docs/implementation/g04-management-commit-boundary.md` 350행, U2-OBS-2의 닫힘) 전:**

```text
DEF-G15-R1 계약 r2 §5.7의 규칙 (i)가 이를 닫을 예정이다.
```

**RD9-03 후:**

```text
DEF-G15-R1(계약 r2 §5.7의 규칙 (i))이 이를 닫았다. `T_post`는 root 재획득마다 1.0초이고, 남는 것은 `T_post`를 넘는 장기 root 보유가 남기는 fence다(행 F10). U2 작성자 pA가 검토했다(`build/def-g15-r1/review-pa-d9/report.md`, ACCEPTABLE S3 3, 판정 r8).
```

**R1PUB-DR-01a(`docs/implementation/g04-management-commit-boundary.md` 350행, 같은 줄의 규칙 설명) 전:**

```text
(제안 1.0초, F2와 같은 모양, D 보유 상한 포함)
```

**R1PUB-DR-01a 후:**

```text
(F2와 같은 모양)
```

**R1PUB-DR-01b(`docs/implementation/g04-management-commit-boundary.md` 350행, 같은 줄의 끝) 전:**

```text
구현은 U2 공개 뒤의 DEF-G15-R1 단위이고, U2 작성자 pA가 검토한다.
```

**R1PUB-DR-01b 후:**

```text
구현은 U2 공개 뒤의 DEF-G15-R1 단위다.
```

**350행 전체 전:**

```text
  - DEF-G15-R1 계약 r2 §5.7의 규칙 (i)가 이를 닫을 예정이다. COMMIT 반환 뒤의 건강 root 재획득에 별도 상한 `T_post`(제안 1.0초, F2와 같은 모양, D 보유 상한 포함)를 두고, 모든 health bound에 적용한다(DEF-G15-R1 판정 r1 `decisions-r1.json` abcb68cc…의 D-9 (i)와 U2-OBS-2 항목). 구현은 U2 공개 뒤의 DEF-G15-R1 단위이고, U2 작성자 pA가 검토한다.
```

**350행 전체 후:**

```text
  - DEF-G15-R1(계약 r2 §5.7의 규칙 (i))이 이를 닫았다. `T_post`는 root 재획득마다 1.0초이고, 남는 것은 `T_post`를 넘는 장기 root 보유가 남기는 fence다(행 F10). U2 작성자 pA가 검토했다(`build/def-g15-r1/review-pa-d9/report.md`, ACCEPTABLE S3 3, 판정 r8). COMMIT 반환 뒤의 건강 root 재획득에 별도 상한 `T_post`(F2와 같은 모양)를 두고, 모든 health bound에 적용한다(DEF-G15-R1 판정 r1 `decisions-r1.json` abcb68cc…의 D-9 (i)와 U2-OBS-2 항목). 구현은 U2 공개 뒤의 DEF-G15-R1 단위다.
```

- 부모 대조: 부모 `f04acb9d`는 `42e23f41`(U2-FOLLOWUP-S3) 위 공개 사슬 C4-DOCS -r2 `22efcfbd` → AM-3 `76f5c1d3` → G-P09a a-1 `10820e2b` → C4-LOCK r5.1 `1872e6c6` → DEF-G15-R3 -r2 `204a880f` → CI-TIMING-06-FIX -r2 `f04acb9d`의 맨 위다. R1 경로 여덟 개(사례 문서 제외)의 부모 blob은 `seq-top/r4/candidate.diff`의 index 줄이 적은 r4 기준 blob과 같고, 확인자의 `f04acb9d-lstree.txt`(`git ls-tree -r f04acb9d`와 같음)와도 같다. 그 가운데 여섯은 `dd16430` blob과 같고, isolation은 r4 기준 `d48ea1b5`(= 확인자 병합 m1 결과)이며, 새 시험 파일은 없다. 사례 문서의 부모 blob은 `f04acb9d` 판(`e6ffd1ca`)이다. `seq-top/r4/candidate.diff`(`85d97afe`)는 그 r4 기준 blob 위에 엄격히 적용되어 아홉 후보 파일을 낸다. 공개 코드·시험 여덟 파일은 `seq-top/r4/candidate-full` bytes이고 `seq-top/r4/sha256.txt`와 확인자 `expect-r1.json`의 sha와 같다.
- 부모 대비 줄 수(`git diff --no-index --numstat`, LF로 나눈 difflib 셈과 같음): `src/recoryn/app/recording.py` +109/−8, `src/recoryn/storage/library.py` +54/−2, `tests/integration/test_append_durability_crash.py` +12/−2, `tests/integration/test_health_checkpoint_thread.py` +1450/−0, `tests/integration/test_health_deferral_resolution.py` +3/−1, `tests/integration/test_management_commit_isolation.py` +62/−29, `tests/integration/test_packet_split.py` +6/−3, `tests/unit/test_library_db_lanes.py` +60/−1, `docs/testing/g15-seal-mutex-cases.md` +105/−0, `docs/implementation/g04-management-commit-boundary.md` +1/−1. 이 검토 문서는 새 파일이다. 공개 경로는 R1 아홉, U2 경계 문서, 이 검토 문서의 열하나다.
- 실행 tree와 부모: 구현과 HEAVY는 `c8b9833` + G-P08b r4, seq-top r1~r3는 `42e23f4`·`dd16430` 기준, r4는 r4 기준 tree(`dd16430` + R3 r5 시험 2파일) 위였다. 공개 부모 tree(`f04acb9d` + 공개 코드·시험)에서 돈 것은 r4 확인의 위 실행뿐이다. resolution, packet_split, lanes, durability_crash, R3·FINALIZE·UI 묶음은 r1~r3에서 돌았고 r4·부모 tree에서는 돌지 않았다(그 기준 blob은 `f04acb9d`에서도 같다).
- CI 시간: 새 모듈은 이 PC에서 47 passed 298.67~313.14 s다(작성자 최종·r4, 확인자 부모 tree, LF·CRLF 6회). G-P08b 모듈(`tests/integration/test_health_deferral_resolution.py`)은 `T_post` 대기로 약 58 s에서 209.62 s가 됐다(보고, `w3b-res`). L21은 단독 20.91~22.71 s(BASE 14.52~15.22 s)다. 보고 수치로 어림하면 새 모듈 약 5분과 G-P08b 모듈 약 +2.5분을 합쳐 core job마다 약 +7.5분이고, pB r1 O-1은 약 +6.5분으로 보았다. 이 시간의 대부분은 실시간 capture와 `T_post`의 벽시계 대기라 CI에서도 크게 줄지 않을 것으로 본다(판독). core3.11의 120분 한도 여유는 `4eea3ec` 로그에서 9분 57초(pytest 끝이 첫 로그 줄 뒤 110분 3초, '10 failed, 32915 passed in 6547.14s (1:49:07)', DEF-G15-R3 -r2 검토의 '약 9분'), `600d831` 로그에서 18분 32초('1 failed, 32835 passed in 6021.78s (1:40:21)')였다. `204a880`·`f04acb9` 자신의 CI 기록은 이 생성기의 입력에 없다. R1을 더한 core3.11 시간은 이 commit의 CI가 처음 보여 준다.
- 검토자와 작성자: 계약 작성자는 pB, 구현·재정렬 작성자는 p8이다. pB의 두 검토와 pA의 D-9 (i) 검토는 구현 비작성자 검토이고, 계약 검토 둘과 재정렬 확인 셋은 root 하위 검토자(작성자 아님)의 것이다. pA는 U2 작성자로서 자기 U2 경계(`library.py` 재획득 경로)를 R1이 어떻게 바꾸는지 보았다. 어느 검토도 최종 승인이 아니다.
- 미검증: 원격 CI(Python 3.11·3.13, coverage, 전체 suite)는 이 commit에서 처음 돈다. 그것이 증거다. Python 3.11 로컬, 실장비(느린 디스크·백신·fsync 경합 G-P17, S 행 지연은 sleep 모형), 이 정확 tree의 전체 suite·coverage·변이, `T_post` 1.0초를 넘는 root 보유가 실제로 생기는지, RD9-01의 2배 상황의 실제 재현(pA의 판독과 재획득 수 probe만), 3.11 runner에서 S 행 특성의 값은 확인하지 않았다. Windows 실장비 검증은 하지 않았다.
- 후속: TEST-RESIDUAL-GUARD(DEF-G15-R3 -r2 검토 S3-5)는 suite 끝에 남은 `recoryn-*` worker를 검사하는 guard다. R1이 non-daemon `recoryn-health-*` thread를 더하므로 그 이름도 대상이다(MJ1의 종료 지연, AD-39). DEF-WRITER-THROUGHPUT(같은 검토 S3-6)은 소비자 처리량의 기존 위험이다. R1 뒤 `_consume`은 건강 호출이 빠진 모양이므로, 그 단위는 R1의 `_consume` 위에서 잰다. DEF-TPOST-OBS(판정 r8 RD9-02)는 `T_post` 대기의 결과(획득·stall)와 시간을 F2와 같은 publication 대기 고리에 닫힌 code(`phase=health_post_commit`)로 남기고, stall이면 경로·세션 id 없이 warning 한 줄을 낸다. 행 F10이 기록 1건을 단언한다. 그때까지는 `T_post` 대기와 F10 잔여(끈적한 fence)를 셀 기록이 `_sql_fenced` 말고는 없다.
- 계약 r1 비작성자 검토(root 하위 검토자, CHANGES_REQUESTED S2 3·S3 7, root가 저장한 사본): `build/def-g15-r1-contract/review-root-r1/report.md` SHA256 `9846657a2984a65495546004301db5a47cacc3a60e7c72d4683b61b52f24164b`.
- 계약 r2 비작성자 재확인(root 하위 검토자, RECHECK_FAIL S2 2·S3 4, root가 저장한 사본): `build/def-g15-r1-contract/review-root-r2/report.md` SHA256 `6bb0fdd35b2130800950710d09e07c09cd3c8c2da8bdca6817dc78be4061038f`.
- 구현 WIP 사전 검토 pre1(rcy-claude-pb, root 배정 r204, CHANGES_REQUESTED S3 3, 검토자가 쓴 파일): `build/def-g15-r1/review-pb-pre1/report.md` SHA256 `c7a42dd80649d0c28a8dc42c22058705c7cb158f53f13fdca5d54176aa6ebd7a`.
- 구현 제품 검토 r1(rcy-claude-pb, root 배정 r237, ACCEPTABLE S3 1, 검토자가 쓴 파일): `build/def-g15-r1/review-pb-r1/report.md` SHA256 `8977392ca6aa4d4e616a79c2b0d2d8b56292f8d69eda2c91c6317baaeabe6fec`.
- 재정렬 seq-top r1·r2 비작성자 확인(root 하위 확인자, CHANGES_REQUESTED S2 1·S3 2, root가 저장한 사본): `build/def-g15-r1/seq-top-check-root/report.md` SHA256 `37fea83dd31592dcc183cb8e4b3ec114a62d37af708508b816cf6357d65f5d80`.
- 재정렬 seq-top r3 비작성자 재확인(root 하위 확인자, ACCEPTABLE S3 1, root가 저장한 사본): `build/def-g15-r1/seq-top-check-root/r3/report.md` SHA256 `ae15e457acaba8d3bd843d4d75c7128c3869fa908c69611cf5b98da8c97b41c0`.
- 재정렬 seq-top r4 비작성자 확인과 공개 부모 tree 실행(root 하위 확인자, ACCEPTABLE S3 2, root가 저장한 사본): `build/def-g15-r1/seq-top-check-root/r4/report.md` SHA256 `8099a1b926f94d1d1211f8b73b3518d4613b732c65df064b5cf042973da60ddf`.
- D-9 (i) U2 작성자 검토(rcy-claude-pa, root 배정 r289, ACCEPTABLE S3 3, 검토자가 쓴 파일): `build/def-g15-r1/review-pa-d9/report.md` SHA256 `4882d72b155571e3ae1c91b298d865170d515b7396176e7c085909d0afc325eb`.
- 작성자 증거, 판정, 확인자 기록, CI 로그: `build/def-g15-r1-contract/r1/contract.md` `2f5b34325806ad749dc5a9626d70495067a21af033148adcd4e2e638fc2c12c2`, `build/def-g15-r1-contract/r1/cases-plan.md` `33a985331dfa64eea2a9b12885248357545c1827e637ec9a22672903de2ba217`, `build/def-g15-r1-contract/r1/report.md` `d8ed1a698987d55f5282216648d8b83a03580c10d5b8ff571d374b13358e9c80`, `build/def-g15-r1-contract/r2/contract.md` `cf10817ab82e661390a00de33bdf69a355a7920b6f007c3759684b0af304064c`, `build/def-g15-r1-contract/r2/cases-plan.md` `9b7d562bef7a9216b3a8bea6c14602d53fc1fbad6d63783781f73579d17032aa`, `build/def-g15-r1-contract/r2/response.md` `939730e489538c52fad5b18fa46eaa044a81c940659569b89b2b38f3c74a5816`, `build/def-g15-r1-contract/r2/report.md` `3635c99c0ff3a3a683709afb07165471e2bf56046abf883379ef8a199d2b7ce4`, `build/def-g15-r1-contract/decisions-r1.json` `abcb68ccffd387ef1339cce845664bf0af60edb30140ea12d5ccbee24bdb79fb`, `build/def-g15-r1-contract/decisions-r2.json` `f4711252a286d959c07476c7e71e9ed93361cc67e18991b9bc84f2bdfc0f1f95`, `build/def-g15-r1-contract/decisions-r3.json` `5fc97bb4c333159f845d320ea952caef65e9ec2fc9280220985239e9e157dfef`, `build/def-g15-r1-contract/decisions-r4.json` `8e0ce8aa6a5e08579b17f7e68942971e15135c8ee1c54dc2f631ebd9adec4035`, `build/def-g15-r1-contract/decisions-r5.json` `fcc7dd0eb7f7d1aaefe75ff38bc500b10d989d534aa289d575b959b93da36d81`, `build/def-g15-r1-contract/decisions-r6.json` `559576ec12479f70da53483ea246b69f46275f425196d8a7703670aaf81d7945`, `build/def-g15-r1-contract/decisions-r7.json` `2255e880c7c864138056f5bfbddbe579f4bef0989edb5d596bc5b10c0f86db96`, `build/def-g15-r1-contract/decisions-r8.json` `0fbc0da78670dff12daf34cd10d10866b10faec4e85152d158ea7a2e9ff34a61`, `build/def-g15-r1-contract/heavy-decision-r1.json` `d5df54a36c42684627422dba73540afbd820a736fd52d11ad8e2937d755a24a9`, `build/def-g15-r1/review-pa-d9/probe/probe.json` `be2716e87a7967969feeb8d116c3c9b0b9e24542646e32b3cd0a10a621e7e189`, `build/def-g15-r1/review-pa-d9/probe/probe_plugin.py` `6bfb076c298203fc4ca4003b88fe7c9308f5a8516d452949ef30c4e1f38cb87e`, `build/def-g15-r1/case-space.md` `2ac4c70af5f96410dbe08d4ed097507d6b39464efa833489c48fb7437182bc8a`, `build/def-g15-r1/case-space-seal.txt` `6986b72fd8a99012613792256ee48a6d60034348fb1213a68e9a43a7f6c5c99b`, `build/def-g15-r1/case-space-addenda.md` `fb3b52d71f93a9ea29d79850ce5ba499b7b895bec17b5c9d827b9044ebd25c30`, `build/def-g15-r1/lock-order-note.md` `f33ae46f5ef63853c48fe8f98a912d99933023b4cd2e804b231bbd0fff53c875`, `build/def-g15-r1/heavy-request.md` `7e4e8d7ee2486963fef72e5bad3ad59404829bfa4a3f43c242a38843703d551d`, `build/def-g15-r1/report.md` `d5c2d5128418300cd8579af803af1f48306f14d6195c1cc6bbdc8e2e7c293230`, `build/def-g15-r1/verdicts.json` `da86d75c361fe403f91b1943f66b95c8fe5db4d12a6b171cffa68661265a20b0`, `build/def-g15-r1/runs/mutants-final.json` `a3c59f10830df7015a8bf7c2960ad97f6b387c9ddacd142a30482a58b15854b9`, `build/def-g15-r1/runs/heavy-summary.txt` `285381aa8b08f3cb37fa2e647bb02ecc1940b61f035158695a9aac67aadb215f`, `build/def-g15-r1/mutants/MA1.json` `b7bf8d6cf462d4af1c4c3aaff8efb3acf89e8958659edddc8754179a0e83e378`, `build/def-g15-r1/mutants/MA2.json` `de92b10d30df567355ab17614408d613765d9afbfcdedafd7315e8a3bac3e1b9`, `build/def-g15-r1/mutants/MD1.json` `9032cf4a52c9c591a205a96fe189224ccbd97a1436f9c0357ede3c53ca481627`, `build/def-g15-r1/mutants/MF1.json` `7579fa40441cd4350470dab0e4cb5799aaaa0034a16f2cdfce17bffe0587c126`, `build/def-g15-r1/mutants/MI1.json` `e96f35c3ec8c338cb43333b0ea834df22d5d6edfbfe1899b06829c0e317d8f71`, `build/def-g15-r1/mutants/MJ1.json` `37ccd722188f651cae6ba19674ca6f12789679629ff9292cab91c8a54130b7a9`, `build/def-g15-r1/mutants/MJ2.json` `0b1aa9987620be90b0a5a14a7ea61279580d55db6fd8fc32f35e90b9aac132c7`, `build/def-g15-r1/mutants/MJ3.json` `ef2b3f9cc74c0d4105ed6d06d00d8044f9045bd090ec7825d5ade65683abf097`, `build/def-g15-r1/mutants/MK1.json` `fef3b662d9d9ab8776a61a0375c654e973e747a500eab28fe392aade58d6678d`, `build/def-g15-r1/mutants/MK2.json` `6ea8a1a023a683cf7093d76dd50e337d7eeef97aa02449241ad9a734d85e1a25`, `build/def-g15-r1/mutants/MO2.json` `e6420c898a17b99601683288ec48ba40235dfec3cd43384034fac551bdca652a`, `build/def-g15-r1/mutants/MP1.json` `88d32356070d7969050dafdbc4a4c56dfd896115da44430576c4dc9326e68045`, `build/def-g15-r1/mutants/MP2.json` `8c762a995a14f86feb656af65cc1f61b4e858cabd065677a4baf3b939b0bf851`, `build/def-g15-r1/mutants/MR3.json` `57d13b46fd195eddfef68f02d4b851945578a48364b3a1e2d8d2af2d60b5c653`, `build/def-g15-r1/mutants/MS1.json` `01c13910659baa262e4d4be49f871c1a34094b657683c25699b973ce01490b9a`, `build/def-g15-r1/mutants/MS2.json` `625daf640d0326d2f9255b56633f821ba68f1d74b583cb4a07c094e4651fe1ce`, `build/def-g15-r1/mutants/MS3.json` `8a638ded0f76c1ce246ed171238ff8783df6508457565123dbc07ddfc937231f`, `build/def-g15-r1/mutants/MT1.json` `12f6e6fcc8f609fd841baaa5745ec4e3eb67cb6f376d593ffe959d993583ad46`, `build/def-g15-r1/mutants/MT2.json` `15fc6eb0fe658ed724136acbfc5307c333269dfc0a7c1297e429fef84196b72e`, `build/def-g15-r1/mutants/MT3.json` `5a217b2da6745dc7188916de580954fe1db22251a2d37fc05b0b3b317f94cd40`, `build/def-g15-r1/mutants/MT4.json` `b787bb6a89269b68443f87d365aba52252639503931fd13da7b64b5a4de8626a`, `build/def-g15-r1/mutants/MW1.json` `6b5e22d45ff7cce3c2de48ef6fef852f2094f964a383946c3e97be9c875c371b`, `build/def-g15-r1/mutants/MW2.json` `21f54002c98d7f1ae93691303c23d2fb4c309343853b09454c8e628d7b5a5f26`, `build/def-g15-r1/mutants/MW3.json` `be988bd691a6175d27b362de4979842b65135d91ecd14f6135d0cf2749846edc`, `build/def-g15-r1/probes/test_l21_probe.py.txt` `4644011d76a5333baf99fbdd25c3d5064466fdd8ef225d397a0bf00223ff5d00`, `build/def-g15-r1/probes/test_l21_quiet.py.txt` `2c12f1bd00580f0fce64cf0e59f87614caa252e98c1a0ad3f898f050359d661a`, `build/def-g15-r1/review-pb-pre1/checkpoint.md` `d9ef6d65c469f1cc7f5ae844dab4bccd858ee8cf9738133fd515ed520eb07755`, `build/def-g15-r1/seq-top/report.md` `863e58f6c231dec9f05006405697459bd56935b16132ac883a845b7c82a9226a`, `build/def-g15-r1/seq-top/addendum.md` `6a591b95f2727bf822e320e2056ab20aea953c1358e2d1dfdb43311c3a69340d`, `build/def-g15-r1/seq-top/r2/report.md` `2eec03dce703e68e60ba46acfbb3085452f533665027f0db5403287b92957d01`, `build/def-g15-r1/seq-top/r3/report.md` `a2dc1d5b3450f9de50965885bf9ad761063f31cafff624b5ad2ad4ae8abe8fe9`, `build/def-g15-r1/seq-top/r3/sha256.txt` `fd961bf2053aca8741394e276ab536dcd39b95c004d4c407aba9fac8894ee7a6`, `build/def-g15-r1/seq-top/r4/report.md` `1c9bb67afda6c3375cef90c4a8235abb87a8fbf735b3fc9a24d429404ccd68df`, `build/def-g15-r1/seq-top/r4/sha256.txt` `b7c1b7ef8411a38495fb1821e2066a69f8c3afd34f720988600802c31c5ddc71`, `build/def-g15-r1/seq-top/r4/candidate.diff` `85d97afe5b7557347598f7df090a3ef4173b7ec0bbce0e874811aeef883f6525`, `build/def-g15-r1/seq-top/r4/runs/batch.out` `4e9b6015adabc04890815ed22cb43196e9d1d7c6e59f25c06978a6a2fb0f5367`, `build/def-g15-r1/seq-top-check-root/r4/sha256.txt` `6efae2faa2ffcc75ed41370114eb4371e9a3953df7bfee8abeee41ea9e253561`, `build/def-g15-r1/seq-top-check-root/r4/expect-r1.json` `004fe5b178ecfd9e177d238df329a8e3989626370767b0c9dab4a80c60026d1f`, `build/def-g15-r1/seq-top-check-root/r4/iso-check.json` `2675c33363915a41cbe144240ef6004ff63e1a9e3c296f0193b60092dc0095e0`, `build/def-g15-r1/seq-top-check-root/r4/tree-check-lf.json` `9c09f9359306a406fed4d23a0c15252181c0491449903cded24c0be662c11a7d`, `build/def-g15-r1/seq-top-check-root/r4/tree-check-cr.json` `b8835ff944c13e299bedb53320eaba2650b1ad51a0ac5bc32dd2e88999ce1b40`, `build/def-g15-r1/seq-top-check-root/r4/f04acb9d-lstree.txt` `61875fd32df3ead9ac03c995c4036aa145e6c967ce512fdc740f70b023ba2913`, `build/def-g15-r1/seq-top-check-root/r4/doc/g15-seal-mutex-cases.merged.md` `7c536fd9d7062e742f36cc91bdf7cd07c8ab08795fabc30935080143d9db5d26`, `build/def-g15-r1/seq-top-check-root/r4/doc/merge-file-raw.md` `5cf031f1f8a5fdb429d57111b5082975836bcaa5483fd7ff8bfcbe0c2fd5e2fe`, `build/def-g15-r1/seq-top-check-root/r4/proposed-doc-edits.md` `594023db2b1cf9c93cac0b591cf4f8080278956bc7f112ec1518df48d2f1761d`, `build/def-g15-r1/seq-top-check-root/r4/runs/batch.out` `fdba3599cb2aa08f4f5ed9abdb11d2ebbe51f6745606305da2cef702733045ae`, `build/def-g15-r1/seq-top-check-root/r4/tools/resolve_doc.py` `07439b408b4346bacc2dff7d8e1c01267b67cdfc25b2f6a3394fd80b403a84bc`, `build/def-g15-r1/seq-top-check-root/r4/tools/tree_check.py` `9351b50b75cc5ab6893740793cae8c2def80033a2b61827ca6c6e0eb66eab0f1`, `build/def-g15-r1/seq-top-check-root/r4/tools/make_trees.sh` `02236f3dd077cb15c30d8d84b1befc9d0bd5338a3b98170dd7d479a8886b42a0`, `build/ci-evidence/4eea3ec3-core311.log` `485ec3c29d0ad946c5625a180ee88c0b0993adeba090c59ad443e5450329e38f`, `build/ci-evidence/600d831c-core311.log` `239099801fdd0f0719b819ca542a703dd703d60e9c3ef30664cb7bc79deeddb9`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/recording.py `58e330f552225c9b4258e368474dcb5d0e5c77b1f916ce7130946592e1ceaeaa`
  - src/recoryn/storage/library.py `235b128635a2089791801122e1069a5a5192092f814adcdc91da5f9f2cf69b0a`
  - tests/integration/test_append_durability_crash.py `ce2c8d21d2e8cf246ec2f09f696a1d7733965b7c8715ad98ca9b740440ef74df`
  - tests/integration/test_health_checkpoint_thread.py `7cc42a0e1b2e50fab4c0537473a7be03ae6fcffc3080d1fc4bfb174c8dd43fb8`
  - tests/integration/test_health_deferral_resolution.py `fc7c13de1df923df6759e48659f583b0bbcc81b9f6a39556c553bb70b7a7a799`
  - tests/integration/test_management_commit_isolation.py `7460f9fe5074b7b6d662d3d890a5b6cfc4ce4e84ae0845c89860077b6c92cb89`
  - tests/integration/test_packet_split.py `332c75b8b3dfd629702534f96ce582a3f266d8e8b9c0c9afe165b445c37f557f`
  - tests/unit/test_library_db_lanes.py `a82eaebe852652c3a49098f9cb309d9817657df0bea80dae5b04b33ce577a22b`
  - docs/testing/g15-seal-mutex-cases.md `ae126f136827216811d2655c47d39ad89c70bfdabec638b35800f67fe79dd187`
  - docs/implementation/g04-management-commit-boundary.md `4d49d7498daa244132ba06c45216dc81881fb5361162f951e7ed7bf6d273addb`

## 계약 r1 비작성자 검토(root 하위 검토자, CHANGES_REQUESTED S2 3·S3 7, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 3 / S3 7

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 이 검토는 실행 0(판독·probe JSON 재집계)이다. 판정·발견·요구는 반환 본문 그대로이고, 일부 근거 서술은 요지만 옮겼다. root 판정은 `build/def-g15-r1-contract/decisions-r1.json`이다.

# DEF-G15 R1 계약 r1 비작성자 검토(root 하위 검토자, 2026-12-24)

- **대상:** `build/def-g15-r1-contract/r1/` — `report.md` `d8ed1a698987d55f…`(DRAFT_READY), `contract.md` `2f5b34325806ad74…`, `cases-plan.md` `33a985331dfa64ea…`, `checkpoint.md` `65504e1ef445b02a…`, `work/probe_r1_options.py` `d6d686f44b9f9916…`, `work/probe-r1-e7d0aa5.json` `7ea128a21404817a…`
- **입력(해시 대조함):** decisions-r1 `4b231f32…`, decisions-r2 `86050acd…`, 메모 `2ecfcfa8…`, G-P08b r3 계약 `f2157bcb…`·재확인 r3 `62f859ce…`·판정 r3 `434ff511…`, lock-order 감사 r24 `f2ee713a…`, R3 메모(경계 확인용)
- **기준 tree:** U2 R24 정확 tree `e7d0aa5`. blob이 계약 머리 표와 같다.
- **방법:** 판독·grep·`git show`와 probe JSON 재집계만 했다. 시험·probe 실행 0, 저장소 수정 0, Git 쓰기 0. 자기 최종 승인 아님.

## 0. 요약

| 점검 | 결과 |
|---|---|
| 선택지 판단(A 권고, B·C·D·E 기각) | **동의.** C는 1.5초 > 1.28초라 SLOW-4를 닫지 못한다. B는 sealer `_fail`(`recording.py:821`)과 R3에 결합된다. D는 lane loan·`_sql_current`가 thread-local이라 성립하지 않는다 |
| W의 lock-order(I7 a) | **성립.** 건강 thread가 D·H/K·W loan·RESERVED를 쥔 채 root를 기다리는 모양은 감사 r24 §3 A2 열과 같다. root 보유자는 D·H/K·loan·RESERVED를 기다리지 않는다(`library.py:6087`) |
| P의 자리 셋 | **맞다.** `_writer_intent` `:1282-1283`, `_health_authority` `:3248-3249`, `_health_commit_guard` `:3322-3329` |
| probe 수치 | **JSON과 일치.** cur_E 261, wait 최장 대기 1.0 ms·timeout 0, 1.5·3.0초 거부 0, 5.0초 145. 5.0초 145는 T_tol 산식과 맞는다((5.0 − 4.28) × 200블록/s ≈ 144) |
| 메모 정정(§2.3) | **맞다** |
| 수 | 32행(FAIL 10 / FAIL-S 1 / PASS 21), D 제외 30, 변이 16. 표와 본문이 일치한다 |
| **열린 문제** | 수명(정지·종료 경로, 시작 경로)과 소비자 fence 결합에 S2 셋. W·K·P 정의, 경계, 분류, 경우의 수, 개인정보에 S3 일곱 |

## 1. 발견

### R1R-01 (S2) 정지·종료 경로 — 정지 Event가 `_drain`에서만 서면 건강 thread가 끝나지 않는다

- `_drain` 없이 `join_writer`만 부르는 제품 경로가 있다: 저장 실패 뒤 앱 종료(`_consume` except → `_fail` → INTERRUPTED, `desktop.close()`가 `join_writer()`만 호출, `desktop.py:373-375`), 삭제 의도 세션 close(`desktop.py:363-372`), CLI 예외 경로(`cli.py:189`). 문언대로면 건강 thread가 Event를 기다린 채 살아 `_join_workers(None)`이 무한히 기다리고, `daemon=False`라 프로세스도 끝나지 않는다.
- writer_error 뒤에도 건강 thread가 drain까지 쓰기를 계속해 실패 뒤 영속 의미가 BASE와 달라진다.
- `capture_control_state()`(`:137-149`) ACK tuple이 건강 thread를 보지 않아 quiesce를 건너뛸 수 있다.
- **요구:** 종료 조건을 "정지 Event ∨ capture queue 닫힘 ∨ `_writer_error` ∨ 소비자 종료"로 적고, `join_writer`·`_begin_epoch` 실패 경로·G15R-02 처리도 Event를 세운다. ACK tuple 3번째 원소를 "소비자와 건강 thread 모두 종료"로 바꾼다(형식 유지). 행 (a)~(d)와 변이 셋("join_writer가 Event를 세우지 않음", "ACK tuple이 건강 thread를 보지 않음", "writer_error 뒤 새 시도")을 더한다.

### R1R-02 (S2) 시작 경로 — 시작 위치가 고정되지 않았다

- 같은 try 안에서 시작하면 G15R-02 처리가 시작 실패를 `start()` 실패로 바꾸고(I1 위반), begin·전이 실패 경로에 고아 thread가 남고, `begin_capture_health`와 겹쳐 I6이 깨지며, 시작되지 않은 handle의 join이 `RuntimeError`를 낸다. §7의 G15-START 매개변수 추가는 L6과 반대다.
- **요구:** `:382-392`의 `_accepting = True` 블록 뒤, G15R-02 try 밖의 별도 try에서 시작한다. 시작 실패는 handle을 None으로 지우고 분류만 한다. I6에 begin과 begin 실패의 `_defer_health`를 넣는다. thread는 만들 때 run_id를 잡고 바뀌면 끝난다. G15-START는 별도 행(L6)으로 둔다. 고아·느린 begin 행을 더한다.

### R1R-03 (S2) 건강 thread 실패가 소비자를 SQL 판정으로 떨어뜨리는 기제

- 판독상 충분 기제: post-COMMIT health root 재획득 실패 → `_HealthDeferred`가 `_sql_section` 밖으로 → `commit_attempted`라 `_sql_fenced.add(session_id)`(`library.py:6286-6291`) → `_append_check` AM3 조건(`:1501`)이 깨져 소비자는 append마다 R lane 읽기 transaction으로 간다. 실행 중에는 fence를 풀 수 없다(`:1852-1860`).
- **BASE(U2 R24)에도 같은 기제가 있다.** 소비자 자신의 post-COMMIT 재획득도 try-only다. A+W는 빈도를 줄이지만 0으로 만들지 않는다.
- I1 문언과 충돌하고, F6b·MI1로는 재현되지 않으며, D-6 척도가 끈적한 fence에 맞지 않는다.
- **요구:** §5.7에 두 기제를 나눠 적는다((a) 끈적한 fence, (b) root 경합 target 대체). (a)의 규칙을 root 결정(D-9)으로 고른다: (i) commit_returned 뒤 health 재획득에 W보다 긴 별도 상한, (ii) fence 의미 변경(U2 owner 검토 필요), (iii) 수용하고 비용 계수. 행과 변이 "commit_returned health 거부가 fence를 남김"을 더한다.

### R1R-04 (S3) 시작 실패·비정상 종료를 "관측 미상"으로 두는 분류가 맞지 않는다

- RAM 관측은 완전하고 빠진 것은 영속뿐이다. "쓰기 연기"(해소 가능) 또는 "중간 checkpoint 없음, finish 정상"으로 분류를 근거와 함께 정한다.

### R1R-05 (S3) W의 정의 — 시도 전체 상한이 없다. I1 문언도 좁혀야 한다

- 시도 누적 root 대기 상한(예: 100~200 ms, 넘으면 `_HealthDeferred`)을 두고, W가 덮는 지점과 W 밖의 try-only 지점을 열거한다. 반복 보유 root 아래 시도 행을 더한다. I1은 "단일 writer 한계를 빼고"로 좁힌다.

### R1R-06 (S3) K의 정의가 열려 있다

- "직전 시도 시간"의 범위, 문턱 0.2초의 효과 없음, 기존 throttle과의 관계, stop 지연 상한(d = 3초면 기본 5초 초과 → `WRITER_ACK_PENDING`), S11 창 경계, 미영속 사건 256 상한, BASE 대비 D 수요 논증을 적는다.

### R1R-07 (S3) P의 술어·시험·소유

- 술어를 "현재 bound가 health이고 failed"로 적는다. F5c 주입 형을 명시한다(아니면 MP2는 동치). 실제 경합 판을 함께 둔다. P의 필요성 근거를 정확히 적는다. 소유(G-P08b로 옮길지)를 정하고 바뀔 G-P08b 행을 미리 적는다.

### R1R-08 (S3) DEF-G15-R3·G-P17과의 경계와 직렬

- R3도 `recording.py`를 쓰므로 직렬을 D-4에 넣는다. 허용 시간은 `SEAL_CAPACITY`(F)의 함수로 적는다. R3 영역 비교는 결론이 없으니 구조 논증이나 특성 행을 둔다. G-P17(R2)과의 fsync 경합은 sleep 모형 probe로 볼 수 없다고 적고 실장비 항목을 미검증에 더한다.

### R1R-09 (S3) 경우의 수와 증거

- 공통 단언의 정확/미상 분기, O2 상대 기준, F4 반복 수, 보존되지 않은 앞 실행 값과 귀속 문제, 증거의 폭(3.0초는 COMMIT 1회, L 묶음은 probe 근거 없음), BASE 대 A 연기율 특성, 분모 재계산.

### R1R-10 (S3) 개인정보·진단

- 진단을 남기면 예외 문자열(`str(e)`)을 로그·payload·UI에 넣지 않는다(경로가 들어감). 닫힌 code와 class 이름만 쓴다.

## 2. 조건 W·P·K 판단

| 조건 | 정의 | 시험 가능성 | 남는 것 |
|---|---|---|---|
| W | root `acquire(timeout)`, D try-only | F4·F8·MW1·MW2 | 누적 상한, 지점 열거(R1R-05) |
| P | 자리 셋이 맞다 | F5a·F5b·F5c | 술어, 실제 경합 주입, MP2 동치, 소유(R1R-07) |
| K | max(1초, 2d) | S11·MK1·MK2 | 시도 범위, 문턱 중복, throttle 관계, 창 경계(R1R-06) |

## 3. 데이터 정확성(동의한 부분)

- 스냅숏은 `_gate` 아래에서 만든다. seq는 쓰기 전에 오르고 실패한 시도는 seq를 소비할 뿐이다. 사건 중복·손실은 없다. 제어 건강 쓰기는 join 뒤다(예외는 begin과 `join_writer` 경로). 크래시 의미는 같고 묵은 정도만 커진다.

## 4. 미검증

- 실행 0이다. R1R-03의 fence 기제와 target 대체 귀속은 판독 추론이다.
- U2 공개 commit의 줄과 동작, desktop·CLI hang 재현, R3 계약 r1 파일 집합 대조는 하지 않았다.

## 계약 r2 비작성자 재확인(root 하위 검토자, RECHECK_FAIL S2 2·S3 4, root가 저장한 사본) 원문

RECHECK_FAIL — OPEN S0 0 / S1 0 / S2 2 / S3 4

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 이 재확인은 실행 0(판독·grep·`git show`)이다. 판정·발견·요구는 반환 본문 그대로이고, 인용 대조 목록과 일부 근거 서술은 요지만 옮겼다. root 판정은 `build/def-g15-r1-contract/decisions-r2.json`이다.

# DEF-G15 R1 계약 r2 비작성자 재확인(root 하위 검토자, 2026-12-24)

- **대상:** `build/def-g15-r1-contract/r2/` — `report.md` `3635c99c0ff3a3a6`(DRAFT_READY), `contract.md` `cf10817ab82e6613`, `cases-plan.md` `9b7d562bef7a9216`, `response.md` `939730e489538c52`, `checkpoint.md` `374f339b74ae53a4`
- **입력(해시 대조, 모두 일치):** 검토 r1 `9846657a`, 판정 r1 `abcb68cc`, r1 contract `2f5b3432`·cases `33a98533`, DEF-G15 판정 `4b231f32`·`86050acd`, G-P08b r3 계약 `f2157bcb`·판정 `434ff511`, DEF-G15-R3 r1 계약 `3a8dd482`, 감사 r24 `f2ee713a`
- **기준 tree:** U2 R24 정확 tree `e7d0aa5`. `813f35b`에서도 관련 여섯 파일과 `_coordination.py`, 적응 대상 시험 셋의 바이트가 같다. G15-START는 `813f35b`에서 `test_seal_mutex.py:1713`으로 옮겨졌다.
- **방법:** 판독, grep, `git show`만 했다. 시험·probe 실행 0, 저장소 수정 0, Git 쓰기 0. 자기 최종 승인이 아니다.

## 0. 요약

| 점검 | 결과 |
|---|---|
| 제품 규칙(수명, 시작 자리, ACK tuple, `T_post`, W 누적 상한, K, P 술어, 로그) | 문언으로 닫혔다. 코드 근거와 맞는다 |
| 새 lock-order 순환 | **없음** |
| 건강 thread가 녹음이나 프로세스를 멈추거나 매다는 경로 | **없음.** 남는 것은 상한 있는 대기뿐이다. 상한 식 하나가 틀렸다(R2R-03) |
| 건강 데이터 손실 | **새 손실 없음** |
| 수 재집계 | 43행(D 제외 41), FAIL 11 / FAIL-S 2 / PASS 29 / 기록 1, 변이 23(D 제외 22). 표·본문·response와 일치 |
| **열린 문제** | S2 둘: 정확한 구현이 통과할 수 없는 oracle과 죽일 수 없는 필수 변이(P 시험 rig, R1R-01 행 (d)와 MJ3). S3 넷: 상한 문언, 시간 의존 oracle, 경우의 수 공백, 경계·파일 집합·인용 |

## 1. 판정 항목별 종결

- R1R-01 수명: 제품 문언 종결, 행·변이 일부 미종결(R2R-02). R1R-02 시작: 종결. R1R-03·D-9 (i): 종결(문언 잔여는 R2R-03 c·d). U2-OBS-2: 종결. R1R-04: 종결(G-P08b §3.1 문언 충돌은 R2R-06 a). R1R-05 W: 종결(시험 결정성은 R2R-05). R1R-06 K: 대부분 종결(정지 지연 식은 R2R-03 a, S11 창은 R2R-04). R1R-07 P: **미종결**(R2R-01). R1R-08: 종결(인계 문언은 R2R-03 b). R1R-09: 종결(oracle 강건성은 R2R-04). R1R-10: 종결.

## 2. 새 모순 탐색 — 이상 없는 부분

- **lock-order:** W·`T_post` 대기 중 건강 bound는 D·H/K·W loan을 쥐지만 root 보유자는 reservation에 들어올 수 없다(`:6087` → `:5768-5770`). `_sql_gates_lock`은 대기 사이에 쥐지 않는다. 소비자의 `write_fence`는 root를 놓은 뒤 판정하고 비차단으로만 다시 잡는다. join은 `_gate` 밖에서 root 없이 한다. 순환이 없다.
- **멈춤·매달림:** 건강 thread는 `_fail`·queue close·`_accepting`을 건드리지 않는다. 프로세스 종료는 소비자 수명에 묶인다.
- **데이터:** 패킷 회계는 `submit`이 `_gate` 아래에서 한 번에 한다. 커밋된 사건만 `_pending_events`에서 빼고 seq는 계속 오른다. 제어 thread의 쓰기는 join 뒤다.
- **기존 시험 seam:** `_real_health_fence`와 `test_library_db_lanes.py:4191-4220`은 `T_post` 만료 1.0초 뒤 같은 `_HealthDeferred`와 fence가 나므로 통과한다(동작 변화 기록은 R2R-06 b).

## 3. 발견

### R2R-01 (S2) P 시험 rig가 정확한 구현에서 성립하지 않는다(R1R-07 미종결)

- **(a)** 술어 "bound가 health이고 failed"의 `failed` 연언 때문에, `_HealthDeferred` 인스턴스를 직접 던지는 F5a·F5b 주입에서는 `state.failed`가 서지 않아(세우는 곳은 `:5775`뿐) 정확한 구현이 `:1282`에서 변환하고 FAIL한다. 같은 이유로 MP2는 F5c에서 죽지 않는다. **요구:** failed 연언을 빼거나(제품에서 `_HealthDeferred`는 `_defer_sql_bound`만 만들어 동치), F5a·F5b 주입을 `library._defer_sql_bound()`로 만들게 고정하고 MP2를 죽일 변형을 더한다. MP2 정의를 한 문장으로 고정한다.
- **(b)** F5d hook은 건강 thread가 root를 쥔 지점(`:6284`·`:3323`)에 걸려 교착한다. **요구:** hook을 root를 놓은 지점(purpose `_writer_intent`인 `_sql_call`의 native operation 안, `_without_root` 안)으로 옮긴다.

### R2R-02 (S2) R1R-01 행 (d)·T1이 필수 변이 MJ2·MJ3을 죽이지 못한다

- **(a) T4(d):** 녹음 중에는 소비자가 살아 있어 `capture_control_state()[2]`가 건강 thread와 무관하게 False다. **요구:** 건강 COMMIT을 붙잡은 채 다른 thread에서 `stop()`이나 `join_writer()`를 부르고, 소비자·sealer 종료를 확인한 뒤 `[2]` False와 `SESSION_LIVE`, 풀면 True를 단언한다.
- **(b) T1과 MJ3:** 제품의 writer_error 경로에서는 queue가 곧 닫혀(`:776-777`, `:746-747`) MJ3이 동치다. **요구:** sealer 기원 writer_error를 일으키되 소비자를 hook으로 max(1, 2d)보다 길게 붙잡은 상태에서 새 시도 시작 0을 단언한다. T1은 "writer_error 뒤 시작한 시도 0"으로 바꾸고 시도 사이에 주입한다.

### R2R-03 (S3) 상한·잔여·인계 문언의 정밀도

- (a) 시도 길이·정지 지연 상한은 bound 하나의 상한이다. 한 시도에 bound가 여럿 들어 최악은 약 2 × (`W_cap` + d_COMMIT + `T_post`) + CAS다. "bound당"과 "시도당 n배"로 나누거나, Event 뒤에는 `_defer_health`의 즉시 marker 재시도를 건너뛰고 drain에 맡긴다.
- (b) R3 r1 §7.2의 정지 자동 재시도는 FIFO·등록 진행만 보므로 건강 thread만 남은 경우를 이어받지 않는다(`_ack_pending`으로 감). 문언을 고친다.
- (c) I5(a)는 "root 재획득에서 생기는 fence 0"으로 좁힌다(COMMIT 자체 실패의 fence는 정당).
- (d) `T_post`가 모든 health bound라면 제어 thread bound(`:307`, `:265`)와 D를 기다리는 관리 쓰기도 최대 `T_post`를 기다린다고 적는다.

### R2R-04 (S3) 시간 의존 oracle

- S11 창은 완결 주기 [start_1, start_n)로 두거나 캡처 길이(≥ 20초)와 자르기 규칙을 고정한다. F9는 fence 0을 결정 oracle로 두고 대체 ≤ 1을 함께 단언하거나 창을 옮긴다. F4는 연기 원인을 root/D로 나눠 root 원인 연기 0만 단언한다. O2는 p99끼리 비교하거나 여유를 늘린다.

### R2R-05 (S3) 경우의 수 공백·결정성

- F11은 helper가 건강 thread의 획득 직전에 root를 잡게 하여(5회 이상, 회당 40 ms) MW3을 결정적으로 잡는다. 비정상 종료 행(BaseException → drain DEFERRED, blocking marker 1회)을 더한다. 건강 thread가 아닌 bound의 `T_post` 변형을 더한다.

### R2R-06 (S3) 경계·파일 집합·인용

- (a) G-P08b r3 §3.1 문언(`_health_write_deferred`는 허용 목록 예외 실패 때만)과 충돌하므로 §6 "바뀌는 G-P08b 행"에 넣는다. (b) 기존 seam이 `T_post` 만료로 동작이 바뀌는 것(호출마다 1.0초)을 기록하고 `test_track_health.py:214` 의미를 확인 항목으로 둔다. (c) W 밖 try-only 목록에 `_sql_gates_lock` 비차단 획득(`:6027-6032`)을 더한다. (d) 줄 어긋남 넷(G15R-02 `:353-365`, begin `:366-381`, `_accepting` `:382-392`, lower try `:6163-6164`)과 G15-START `813f35b:1713`.

## 4. 미검증

- 실행 0이다. F5d 교착, T4·MJ2, MJ3 동치, S11 비율, 기존 seam의 `T_post` 만료 동작은 판독과 손 계산이다.
- U2 공개 commit의 줄과 동작, pA 검토, G-P17 fsync 경합, 실장비는 확인하지 않았다.

## 구현 WIP 사전 검토 pre1(rcy-claude-pb, root 배정 r204, CHANGES_REQUESTED S3 3, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — DEF-G15-R1 WIP 사전 검토 pre1(rcy-claude-pb, R1 계약 작성자, root 배정 r204) / OPEN S0 0 · S1 0 · S2 0 · S3 3. 설계와 봉인은 맞다. 고칠 것은 봉인 기록 하나와 시험 결정성·CI 견고성 계획 둘이다.
- **맞는 것:**
  - 봉인 §0이 R2R-01~06과 D-9 (i)를 항목마다 닫는다.
  - 건강 thread로 옮긴 B1은 G-P08b r3 코드 그대로다. 장부·CAS·"기회당 COMMIT 1"이 유지되고, 바뀐 것은 부르는 thread뿐이다.
  - 녹음 경로는 건강 thread 실패와 분리된다. 남는 것은 계약 I1의 단일 writer 예외뿐이다.
  - D08의 "약 1초 등록 기한"은 시험이 줄인 값이다. 제품 `_ADMISSION_LIMIT`·`_PUBLICATION_ROOT_LIMIT`은 60초라, `T_post` 1.0초가 제품 등록 기한을 넘기지 않는다.
- **고칠 것:**
  - (01) BASE 실측이 봉인 예상과 세 행(S1·S2·S7)에서 다르다. 추록이 없다.
  - (02) S 행의 실시간 "거부 0"이 CI에서 흔들릴 위험이 있다. 표지가 없어 CI 전체 실행에 들어간다.
  - (03) D08 fence-first를 시간 여유(4.5초)로 맞췄을 뿐, 순서를 고정하지 않았다. CI-TIMING-OBS-05와 같은 파일·단언이다.
- 검토자 판정이며 최종 승인 아님

# DEF-G15-R1 WIP 사전 검토 pre1(pB)

## 0. 입력과 범위

| 항목 | 내용 |
|---|---|
| 배정 | root r204. 작성 p8, WIP(REVIEW_READY 전)이라 설계·봉인 적합성 중심 |
| 근거 | 계약 r2 `contract.md` `cf10817a`·`cases-plan.md` `9b7d562b`, 판정 r1 `abcb68cc`·r2 `f4711252`, 재확인 R2 `6bb0fdd3`(R2R-01~06) |
| 대상 | 봉인 `case-space.md` `2ac4c70a`(22:51:44Z), 추록 `case-space-addenda.md` `d87a3961`(AD-1~26, 12:35), 보고 `report.md` `264190f8`(WIP 1, 08:09), `candidate-wip.diff` `05c2b387`(WIP 1 판), `checkpoint.md` `ca139e56`, `lock-order-note.md` `f33ae46f`, `heavy-request.md` `03076f3e` |
| 후보(지금) | `recording.py` `032d39b0`, `library.py` `1426ba94`(BASE = 813f35b + G-P08b r3 제품 `6509473d`/`7e02adb2`). `candidate-wip.diff`와 보고는 WIP 1 판이라, 판독은 `candidate/`의 지금 bytes와 G-P08b r3 후보의 diff로 했다 |
| 실행 | 0이다. 작성자 `runs/`의 junit을 읽었다. 다른 Recoryn 실행이 진행 중이었다 |

## 1. 봉인이 R2R-01~06·D-9 (i)를 닫는가 — **닫는다**

| 항목 | 봉인 §0 | 후보 코드(판독) |
|---|---|---|
| R2R-01 (a) P 술어 | "SQL bound가 있고 `bound.kind == "health"`"(failed 연언 없음). MP2 한 문장, 킬러 F5c register 변형 | `_health_bound()`가 꼭 그 술어다. `_writer_intent`(:1294)와 `_health_authority` capture 갈래(:3299) 두 자리 |
| R2R-01 (b) F5d hook | root를 놓은 `_sql_call` native operation 안. AD-19가 중첩 section 때문에 "의도 조회 중 첫 `_sql_call`의 native operation 뒤"로 구체화했다 | — |
| R2R-02 (a) T4 | 건강 COMMIT hold + 다른 thread `join_writer()` → 소비자·sealer 종료 → `[2]` False·`SESSION_LIVE` → 풀면 True | 판정이 "stop()/join_writer()"이므로 `join_writer` 하나로 충분하다. AD-22(블록 없이)도 근거가 있다 |
| R2R-02 (b) T1·MJ3 | sealer 기원 writer_error, 소비자 hold ≥ max(1, 2d) + 0.5초, "writer_error 뒤 시작한 시도 0" | AD-13이 구현 모양을 적었다 |
| R2R-03 (a) | bound당 상한. 시도당 n ≤ 7, 즉시 marker 재시도는 유지 | AD-2가 G-P08b P08bI-05로 n ≤ 4로 좁혔다. 판정의 두 길 가운데 "bound당/시도당 n배" 쪽이다 |
| R2R-03 (b)·(c)·(d) | R3 인계 문언, I5(a) "재획득 fence 0", 제어 thread bound도 `T_post`(F12) | `_acquire_sql_root`의 `T_post` 갈래가 `kind == "health"`만 보므로 제어 thread bound에도 걸린다(F12와 맞음) |
| R2R-04 | S11 완결 주기, F9 fence 0 + 대체 ≤ 1, F4 root 원인만, O2 p99 대 p99 | AD-8·AD-10·AD-16이 구현을 적었다 |
| R2R-05 | F11 결정적 seam, L10 비정상 종료, F12 | AD-11. `_health_loop`의 바깥 `BaseException` → `_health_abnormal` → drain의 `_health_write_deferred()` |
| R2R-06 (a)~(d) | G-P08b §3.1 문언 추가, seam 동작 변화 기록, `_sql_gates_lock` W 밖, 줄·G15-START | AD-3: G-P08b R-A1c 원본이 R1에서 58/58이라 적응하지 않음(실행 시간 증가 기록) |
| D-9 (i) | `T_post` 1.0초, 조각 0.5초, 자기 시계, F2 모양, pA 검토 요청 | `_acquire_post_commit_root`: `_publication_clock`, 0.5초 조각, 초과 시 `_defer_sql_bound()`. register 갈래(F2)는 그대로다 |
| D-2·3·5·7 | `root_wait`/`root_budget` 인자, 50 ms·150 ms, k = 2 | `_SQLBound.root_wait/root_budget/root_waited`, `_HEALTH_ROOT_WAIT` 0.05·`_HEALTH_ROOT_BUDGET` 0.15. W는 `_health_local.on`(건강 thread)일 때만 걸린다 |

## 2. 건강 thread의 B1이 G-P08b r3 장부·CAS 규칙을 지키는가 — **지킨다**

- **호출 경로:** 소비자 루프의 `_checkpoint_health()` 두 호출(`queue.Empty`, packet 마지막 fragment)이 지워졌다. `_health_loop`가 같은 `_checkpoint_health()`를 부른다.
- **그 함수는 r3와 bytes가 같다.**
  - 맨 앞이 B1 `_try_resolve_open()`이고, 시도했으면 바로 반환한다(P08bI-05 "기회당 COMMIT 1").
  - `_next_resolve_attempt` 1초 간격, `_resolve_or_classify` 분류, `_resolved` 단일 `_gate` 블록, `_health_version` CAS 재시도(`HEALTH_SNAPSHOT_CHANGED` 한 번), `_checkpoint_seq` 증가가 모두 그대로다.
- **thread 정체성:** recording 안에서 thread 정체성에 기대는 곳은 ACK tuple과 assert뿐이다. snapshot은 `_health_record()`가 `_gate` 아래에서 만든다.
- **B2·B3:** `_drain`·stop 경로에서 그대로이고, `_join_workers`가 건강 thread까지 join한 뒤 제어 thread에서 돈다(행 D2). B1이 건강 thread에서 일어남은 행 D1·변이 MD1이 맡는다.
- **빈도:** B1은 "1초에 최대 1회"(G-P08b)에서 "건강 주기 max(1, 2×직전)마다 최대 1회"로 드물어질 수만 있다. 규칙 위반 방향이 아니다.
- **동시성:** `_drain`이 join 전에 하는 제어 thread의 `_defer_health`·marker 재시도와 진행 중 건강 시도의 겹침은 BASE에서도 소비자와 같은 모양으로 있었다. library의 D가 순서를 정한다. 새 간선이 아니다(lock-order 메모 (c)도 같다).

## 3. 녹음 경로가 건강 thread 실패에 영향받지 않는가 — **영향받지 않는다(I1 예외 제외)**

- 건강 thread는 `_fail`·queue close·`_accepting`을 건드리지 않는다.
  - 시도마다 `Exception`은 `_defer_health(error)`로 분류해 삼킨다.
  - `BaseException`은 `_health_abnormal`로 남기고, drain이 쓰기 연기로 분류한다(L10).
  - 시작 실패는 `_health_write_deferred()`다. RAM note만 하고 SQL은 없으며, `start()`는 성공한다(L6).
- **끝나는 조건 다섯:** Event, writer_error, run id 변경, 소비자 종료, queue 닫힘. `daemon=False`이지만 소비자 종료에 묶인다.
- **Event 설정:** `_drain`·`join_writer`·G15R-02·begin 실패에서 세운다. 앞의 둘은 그 run의 Event다. 뒤의 둘은 새 thread 시작 전이라 이전 Event를 세우는데, 무해하다.
- **남는 것(계약 I1 예외, 문서화됨):** 건강 bound는 W 대기와 `T_post` 대기 동안 D를 쥔다. 그래서 bound 하나의 D 보유는 최대 `W_cap` 0.15 + d_COMMIT + `T_post` 1.0초이고, sealer 등록이 그만큼 기다린다.
  - 제품 등록 기한은 60초라 admission 정지는 없다.
  - seal FIFO 역압 허용 T_tol(C=5 LATQ 4.28초)과의 여유는 1.15초 줄어든다. 계약 §5.6·§7이 적은 대로다. 행은 O-1을 보라.

## 4. 발견

### PB-R1P-01 (S3, 봉인 기록) — BASE 실측이 봉인 예상과 S1·S2·S7에서 다르다

- **사실:**
  - 작성자 `runs/base-wip2b.xml`(14:10)은 47 tests 중 **18 failed / 29 passed**다.
  - 봉인 §2의 BASE 예상은 FAIL 12 + FAIL-S 3 = 15다. 실패 행을 하나씩 맞추면 예상한 15행(S3·S4·S5·S10·S11, L6·L10·T5, F5a·F5b·F5d·F6a·F9·F12, D1)이 모두 실패했다. 거기에 더해 **S1(지연 0, 거부 9), S2(0.7초, 거부 378), S7(0.7초+연기, 거부 133)** 이 실패했다. 봉인 예상은 셋 다 PASS다.
  - 마지막 추록(12:35)은 이 실행보다 앞서므로 기록이 없다.
- **왜 중요한가:**
  - S1은 COMMIT 지연이 0인데도 BASE가 PCM을 거부한다. 이것이 BASE 소비자의 동기 건강 작업 때문인지, 그 시각 PC 부하(다른 프로젝트 시험 진행 중) 때문인지에 따라 행의 뜻이 갈린다.
  - 앞의 경우라면 R1이 예상보다 넓게 고친 것이고, 뒤의 경우라면 그 판정이 부하에 민감하다는 뜻이다(PB-R1P-02).
- **고칠 것:** REVIEW_READY 전에 추록(STG A-3 방식)으로 다음을 적는다.
  - 세 행의 BASE 실측과 원인 판단
  - BASE 예상 정정(18/29)
  - 원인을 가르려면 같은 tree에서 S1 BASE를 부하 없이 한 번 더 돌린다.

### PB-R1P-02 (S3, CI 견고성 — root 결정 필요) — S 행의 실시간 "거부 0"이 CI 전체 실행에 표지 없이 들어간다

- **사실:**
  - AD-5에 따라 `slow` 표지가 없다(등록하려면 파일 집합 밖 `pyproject.toml`을 바꿔야 함). 그래서 S1~S12·O2·S11·A1이 일반 `integration`으로 CI 전체 실행에 들어간다.
  - 새 모듈은 이 PC에서 318초다(`new-wip2b`).
  - S 행은 실시간 producer(트랙마다 10 ms 블록)와 LATQ 구성에서 "거부 0"을 정확히 단언한다. 그런데 BASE에서는 지연 0에도 거부가 났다(PB-R1P-01).
  - Recoryn CI-TIMING 기록(CI-TIMING-01~05, U2P-R-31)은 모두 coverage를 켠 GitHub runner에서 이런 벽시계 판정이 흔들린 경우다.
- **고칠 것(제안, 어느 것을 쓸지는 root가 정함):**
  - (가) `slow` 표지를 등록한다. 파일 집합에 `pyproject.toml` 한 줄을 더하고, CI는 별도 job이나 비coverage로 돈다.
  - (나) S 행의 CI 판정을 "후보 거부 ≤ BASE 거부" 같은 상대 판정이나 특성 기록으로 두고, 절대 0은 로컬 HEAVY에서만 단언한다.
  - (다) 그대로 두되, 정확 tree CI 전에 원격 3.11 coverage 조건에서 S 행만 반복 측정해 여유를 기록한다.

### PB-R1P-03 (S3, 시험 결정성) — D08 fence-first를 시간 여유로 맞췄고, CI-TIMING-OBS-05와 겹친다

- **사실:**
  - `_d08_order` fence-first는 두 사건이 경주한다.
    - 건강 COMMIT 반환 → 시험이 root를 잡음 → 건강 thread가 `T_post` 1.0초 뒤 fence 게시
    - sealer admission 기한(`_ADMISSION_LIMIT`, 등록 진입부터 셈) → marking
  - R1에서는 fence가 1.0초 늦어 기한 1.0초가 먼저 끝난다(`adapt-wip2`·`reg-isolation`의 D08 실패, AD-26).
  - AD-26은 fence-first이고 `T_post`가 있을 때만 기한을 1.0 + 1.0(건강 주기) + `T_post` + 1.5 = 4.5초로 늘렸다. 적응 뒤 실행은 `iso-wip2b` 한 번(27 passed)이다.
- **위험:**
  - "건강 주기 1.0초"는 K = max(1, 2 × 직전 시도)라, 느린 조건에서 직전 시도가 0.5초를 넘으면 더 길어진다.
  - 순서는 여전히 시간 여유 1.5초로 정해진다. BASE에서도 이 단언은 1/50 깨졌다(PB-P08b-02 = CI-TIMING-OBS-05). R1은 여기에 `T_post`와 건강 주기의 변동을 더한다.
  - 같은 파일·같은 단언을 p8이 G-P08b 공개 뒤 OBS-05 후속에서 고친다.
- **고칠 것:**
  - (가) fence-first 순서를 사건으로 고정한다. 예:
    1. 기한을 크게 둔다.
    2. `_sql_fenced.add` 관측(이미 있는 `add` 감싸기)이 fence를 본 뒤에 `_ADMISSION_LIMIT`을 짧게 되돌려 stall을 일으킨다.
    - 제품이 그 상수를 호출 때마다 읽는지 확인이 먼저다.
  - (나) 계획에 적는다:
    - OBS-05 수정이 R1보다 먼저 공개되고, R1이 그 위로 다시 맞춘다는 순서
    - R1 tree에서 D08 fence-first 반복(예: 50회)을 HEAVY 요청에 넣는다는 것(G-P08b r3 재확인 때 49/50 방식)

## 5. 관찰(차단 아님)

- **O-1:** I1 예외의 최악값(bound 하나의 D 보유 = `W_cap` + d + `T_post`)을 T_tol과 맞대는 행이 없다.
  - S 행은 COMMIT 지연만, F9·F10은 COMMIT 반환 때 root 경합만 본다.
  - 두 가지가 겹친 경우(예: S4 d=3.0 + COMMIT 반환 경합 → 4.15초 < 4.28초)를 특성 행 하나로 기록하거나, 문서 절에 식으로 적어 두기를 권한다.
- **O-2:** 정지 지연 상한은 n ≤ 4 × (0.15 + d + 1.0)이다. 경합이 있으면 `stop()` 기본 5초를 넘어 `WRITER_ACK_PENDING`이 될 수 있다(L5가 그 경로를 고정). 문서 절에 기본 timeout과의 관계를 한 줄 적어 두면 좋다.
- **O-3(재정렬):** 후보는 813f35b + G-P08b r3 위다. 공개 사슬에서는 다음이 남았다.
  - G-P08b 재정렬본(`build/g-p08b/r3-seq/`: `library.py` = STG + G-P08b `b1bb00cc`, 기준 `0c79d80`) 위로 다시 맞추기
  - DEF-G15-R3 위로 다시 맞추기
  - R1의 `library.py` 변경(:160대 상수, :1294·:3299 P, :5953~:6150 bound·root)은 STG 변경(:60 import, :4440 `_staging_prefix`)과 떨어져 있어 깨끗할 것으로 본다[판독].
- **O-4:** 보고 `report.md`와 `candidate-wip.diff`는 WIP 1(08:09) 판이다. 지금 후보(`032d39b0`, 새 시험 47행 통과)와 다르다. REVIEW_READY 때 함께 갱신한다.

## 6. 운영

- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/def-g15-r1/review-pb-pre1/`(보고서, checkpoint)와 scratchpad(diff 두 개, 끝나고 지움)뿐이다. 작성자 산출은 읽기만 했다.

## 구현 제품 검토 r1(rcy-claude-pb, root 배정 r237, ACCEPTABLE S3 1, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 · S1 0 · S2 0 · S3 1. DEF-G15-R1 비작성자 제품 검토(rcy-claude-pb, root 배정 r237, 작성 p8, 대상 `report.md` `d5c2d512`).
- **제품 diff는 지정 항목을 모두 지킨다.**
  - 건강 thread의 시작·끝·join과 ACK가 소비자 수명에 묶이고, 새 대기 간선 셋(W, `T_post`, join)은 모두 상한이 있다.
  - 건강 실패는 녹음을 멈추지 않고, 소비자는 건강 SQL을 쓰지 않는다.
  - 분류는 fail-closed다. 모르는 오류는 관측 불명이고, 시작 실패와 비정상 끝은 쓰기 연기다.
  - G-P08b r4의 P는 diff에서 빠졌다(AD-31).
- **기록:** 변이 24/24·엄격 S 14/14의 기록과 수치가 원본과 같다. 부하 민감 처리는 해당 없음(부하 0에서 14/14)이다.
- **재현(가볍게):**
  - 새 모듈 47/47
  - 첫 실행 KILLED였던 변이 넷을 최종 bytes에서 다시 돌려 모두 KILLED
  - R1 제품 위의 사슬판 U24 9/9
- **고칠 것 하나(PB-R1-01, 재정렬):** "D08 AD-27은 CI-TIMING-05-FIX(`600d831`)가 사슬에 있으니 R1에서 뺀다"를 isolation 파일을 `600d831` 판으로 두는 것으로 하면, R1 제품에서 D08이 실패한다(실측). R1에는 `health_writer` 적응이 남아야 하고, 05-FIX의 조건도 그에 맞게 넓혀야 한다. 그렇게 푼 병합본은 3/3 통과한다.
- 검토자 판정이며 최종 승인 아님

# DEF-G15-R1 제품 검토 r1(pB)

## 0. 입력

| 항목 | 값 |
|---|---|
| 대상 | `report.md` `d5c2d5128418300c`, `candidate/` 8파일(`sha256.txt`), `candidate-wip.diff` `b4a3927c`, 추록 AD-1~39, `verdicts.json`, `runs/`(heavy-s, mutants), `lock-order-note.md` |
| 판정 | `decisions-r1.json` `abcb68cc`, `decisions-r2.json` `f4711252`, `decisions-r3.json` `5fc97bb4`, `heavy-decision-r1.json` `d5df54a3` |
| 내 사전 검토 | `review-pb-pre1/report.md` `c7a42dd8`(PB-R1P-01~03) |
| 기준 | `c8b9833` + G-P08b r4(library `85ba5ef2`, 시험 2) |
| 사슬 | `600d831`(CI-TIMING-05-FIX, isolation `c72f37b9`) … `42e23f4`(사슬 머리: library `c93781a3`, `test_append_fencing.py` `ea1f96f2`). DEF-G15-R3 r4 `recording.py` `27a28993` |
| 내 도구 | `tools/run.py` `afab3a2c`: `git archive c8b9833` + r4 3파일 + R1 8파일(전부 sha 단언) + `--overlay` 증거 + `--mutant`. 반복마다 시작 직전 RAM·commit ≥ 6 GB |

## 1. 제품 diff 판독(`recording.py` `032d39b0`, `library.py` `bfc741cc`)

| 항목 | 판단 | 근거 |
|---|---|---|
| thread 시작 | **성립** | `_begin_epoch`에서 `_accepting = True` 블록 뒤, G15R-02 try 밖의 자기 try에서 시작한다. `daemon=False`, 이름 `recoryn-health-<sid>`, 인자는 그 run의 `run_id`·소비자·queue다. 시작 실패면 handle None + `_health_write_deferred()`이고 `start()`는 성공한다(R1R-02, 행 MS1). resume도 `_begin_epoch`로 새 thread다(MT2) |
| thread 끝 | **성립** | `_health_loop` 끝 조건은 stop Event, `writer_error`, `_capture_run_id` 변경, 소비자 종료, queue 닫힘이다. 0.1 s 조각으로 보고, 진행 중 시도 1회 뒤 끝난다(R1R-01) |
| | | Event를 세우는 곳: `_drain`(맨 앞), `join_writer`, G15R-02 두 실패 경로. run마다 새 Event를 쓴다 |
| join·ACK | **성립** | `_join_workers`는 소비자 → 건강 → sealer를 한 deadline으로 기다린다. `worker_alive`와 `capture_control_state()[2]`는 소비자와 건강 thread가 모두 끝나야 참이다(형식 그대로, MJ2·MT3·MT4) |
| | | R3 r4는 `_join_workers`를 바꾸지 않는다(R1 보고 §5의 "R3가 `_join_workers`를 바꾼다"는 사실과 다름, 관찰 O-3) |
| 잠금 순서 | **성립(새 순환 없음)** | (a) W: 건강 thread bound만 root를 획득마다 50 ms, 누적 150 ms 기다리고, 넘으면 `_defer_sql_bound`다 |
| | | (b) `T_post`: 모든 health bound가 COMMIT 반환 뒤 root를 0.5 s 조각, 합 1.0 s 기다린다(D-9 (i), F2와 같은 모양). root 보유자는 D·lane을 기다리지 않는다(`ROOT_SQL_REENTRY`) |
| | | (c) join: 제어 thread는 library 잠금 없이 join하고, 건강 thread는 `_gate`를 쥔 채 library를 부르지 않는다(`_health_call`이 gate 밖). 그래서 둘 다 상한이 있고 대기 순환이 없다(`lock-order-note.md`와 같은 결론, MO2가 gate 보유 회귀를 L5·T4에서 잡음) |
| | | register bound 갈래(capture admission, F2)는 바뀌지 않았다 |
| 녹음 저장 경로 독립 | **성립** | 소비자 loop에서 `_checkpoint_health` 두 호출이 지워졌다(행 MI1 "the consumer writes no health SQL"). 건강 thread는 `_fail`을 부르지 않는다. 그 thread의 예외는 `_defer_health(error)`로 분류되고 thread를 끝내지 않는다(MF1). 비정상 끝은 플래그만 남긴다. 그래서 건강 COMMIT 정체는 PCM 입력을 막지 않는다(S 행, SLOW-4) |
| fail-closed 분류 | **성립** | `_checkpoint_health`의 예외는 기존 `_resolvable` 닫힌 목록을 따른다(`_HealthDeferred`·BUSY/LOCKED는 쓰기 연기, 그 밖은 관측 불명) |
| | | 시작 실패와 비정상 끝은 RAM 사실이 온전하고 기록만 빠진 경우다. 그래서 쓰기 연기로 분류하고(`_write_deferred_runs` + marker), B3가 stop에서 닫는다(판정 r1 S3 "write-deferred, not observation-unknown", MS1·MA2) |
| G-P08b r4의 P(AD-31) | **빠짐** | `candidate-wip.diff`에 `_health_bound`가 없다. 후보와 r4 기준 `library.py` 모두 `_health_bound`가 같은 세 곳에 있다. R1의 library 변경은 W·`T_post` 상수, `_sql_bound_scope` 인자, `_acquire_post_commit_root`, `_acquire_sql_root` health 갈래, `_SQLBound` 필드 셋뿐이다 |
| D08 AD-27 | **빠져야 맞다. 다만 파일 전체는 아니다(PB-R1-01)** | 아래 |

## 2. 기록 확인

| 항목 | 판단 | 근거 |
|---|---|---|
| 변이 24/24 | **기록 일치** | `verdicts.json`: 최종 KILLED 24, 첫 실행 KILLED 18. 첫 실행과 다른 여섯(MT1·MT3·MT4·MF1·MO2·MJ1)은 한 번 다시 돌렸고 같았다. 고친 뒤(AD-35~38) KILLED다. 묶음마다 함께 돈 Recoryn pytest 수(0~2)가 적혀 있다(heavy-decision r1 요구) |
| | | 정정의 근거는 기제로 적혀 있다. MT1·MT3 구현이 계획 정의보다 약했고, MT4·MO2·MT1·MT3 지정 행은 가를 수 없었다(모듈 전체 탐색으로 다시 정함). F1·F2에는 약점이 있었다 |
| | | AD-36·38 전 시험으로 KILLED된 18개 가운데 넷(MJ2·MS1·MA2·MJ3)을 최종 시험 bytes(`be92e51a`)에서 내가 다시 돌렸다. 모두 지정 행이 단언에서 실패했다(`mut-*`). 각각 `assert True is False`, `RuntimeError: cannot start the health thread`(시작 실패 누출), `resolve…ok` 0 ≠ 1, `the health thread ended` |
| 엄격 S 14/14 | **기록 일치** | `runs/heavy-s.log`·`heavy-s.xml`: 2026-12-24T11:50:25Z 시작, RAM 12.19·commit 7.30, 다른 Recoryn 시험 0(요청서 H-R1-S 조건)이다. 14 passed, 모든 행 `r1_strict_timing` True다. 거부 0을 단언하는 행은 거부 0이다(S8 182·S9 43은 경계·특성 행이라 단언하지 않음) |
| | | 판정 r228(11:58Z) 전의 실행이지만, 이미 승인된 HEAVY 요청서의 더 엄격한 조건이다. 판정 r228이 이를 그대로 두었다(`heavy-summary.txt` "H-R1-S kept") |
| 부하 민감 처리 | **해당 없음, 맞음** | 엄격 S에서 실패한 행이 없어 다시 돌릴 행이 없다. CI 방식의 S 행은 판정 r3 PB-R1P-02 (나)의 "recorded characteristic"대로 거부·checkpoint·duty를 junit 특성으로만 남긴다(`STRICT_TIMING` 아닐 때 `return`). 부하 아래 S11 거부 574는 보고 §3에 특성으로 적혀 있다 |
| 내 PB-R1P-01~03 | **닫힘** | 01: BASE S1·S2·S7을 추록에 적었다(AD-30). 02: 위 (나). 03: D08 사건 고정(AD-27). 지금은 05-FIX가 사슬에 있다 |

## 3. 재현(이 PC, 한 번에 하나, 12회, 시작 RAM 11.8~12.2 GB · commit 7.1~7.7 GB, HEAVY 0)

| 실행(`runs/`) | 결과 |
|---|---|
| `new-lf`(새 모듈 전체, CI 방식) | **47 passed**(304 s) |
| `mut-MJ2`·`mut-MS1`·`mut-MA2`·`mut-MJ3`(지정 행) | 4/4 KILLED |
| `u24-chain`(R1 제품 + 사슬 머리 판 `test_append_fencing.py` `ea1f96f2`, U2-FOLLOWUP-S3) | 9 passed(U24-M·C 사건 고정과 SR·SG가 R1에서도 성립) |
| `d08-cand`(R1 후보 판 isolation) | 2/2 passed |
| `d08-600d831`(isolation만 `600d831` 판으로) | **1 failed**(40.8 s): `AssertionError: writer's periodic health COMMIT returned`(`wait(15)` 거짓) |
| `d08-resolved`(내 병합본, 아래) | **3/3 passed** |

- **텍스트 병합(재정렬 위험 가늠):**
  - R1 `library.py`(`bfc741cc`)를 사슬 머리 `c93781a3`(FINALIZE 포함)에 3-way(부모 `85ba5ef2`)로 병합하면 충돌 0이다.
  - R1 `recording.py`를 DEF-G15-R3 r4(`27a28993`)에 3-way(부모 `c8b9833`)로 병합하면 충돌 0이고, 병합본이 구문 통과한다.
  - 뜻의 확인은 재정렬 단위의 몫이다.

## 4. 발견

### PB-R1-01 (S3, 재정렬) — AD-27을 빼려고 isolation 파일을 `600d831` 판으로 두면 R1에서 D08이 실패한다

- **사실:**
  - R1에서는 건강 COMMIT과 그 fence 게시가 건강 thread에서 일어난다.
  - 05-FIX(`600d831`)의 `_d08_order`는 다음 셋을 전제한다. 셋 다 R1의 `who()`가 `"health"`로 돌려주는 thread와 맞지 않는다.
    - fence-first에서 `who() == "writer"`인 건강 COMMIT만 붙잡는다.
    - `who() != "writer"`의 marking만 기다린다.
    - 첫 fence의 thread를 `"writer"`로 단언한다.
  - R1 후보 판(`5f689762`)에는 이 적응(`health_writer`, `who()`의 `"health"`)과 R1 자신의 사건 고정(AD-27)이 함께 있다.
- **재현:** R1 제품 + `600d831` 판에서 D08은 붙잡을 COMMIT이 오지 않아 15 s 뒤 실패한다(`d08-600d831`).
- **기계 병합 결과:** R1 판과 `600d831` 판을 부모 `f133139d`로 3-way 병합하면 충돌이 2곳이고, 조용한 함정이 하나 있다.
  - 충돌 1: `health_writer`와 log 블록. R1 쪽을 택한다.
  - 충돌 2: mark 대기. 05-FIX 쪽(기록 `waited_for_fence` 포함)을 택하되 조건을 `who() != health_writer`로 바꾼다.
  - 함정: `add`에서 R1의 이른 `events["fenced"].set()`(`real_add` 직후)과 05-FIX의 늦은 set(fence 행 기록 뒤)이 충돌 없이 **둘 다** 남는다. 이른 set이 남으면 05-FIX가 없앤 `marks_before` 경주가 되살아난다. 이른 set을 지워야 한다.
- **고칠 것(재정렬 지침):**
  - R1이 `600d831` 위로 올 때 isolation 파일은 "05-FIX bytes + R1의 `health_writer` 적응"만으로 한다. AD-27 사건 고정은 05-FIX 것을 쓰고, 그 조건만 `health_writer`로 넓힌다.
  - 내 병합본 `evidence/isolation-resolved.py` `9c950a27`(ruff 통과)이 그 모양이고 R1 제품에서 D08 3/3이다. 재정렬 단위는 같은 결과를 D08 ×10으로 다시 보인다.
  - isolation 파일은 R1 파일 집합에 남는다("R1에서 빠짐"은 AD-27 고정만이다).

## 5. 관찰(차단 아님)

- **O-1 CI 시간:** 새 모듈이 약 5분(내 재현 304 s)을 더한다. `T_post` 때문에 G-P08b 모듈은 약 58 s에서 210 s가 된다. core job마다 약 +6.5분이고, 3.11 runner에서는 더 크다(보고 §5에 있음). root가 예산을 본다.
- **O-2 CI 방식의 판별력:** CI에서 S 행은 특성만 남긴다.
  - MK1·MK2(K 주기)와 S 행이 잡는 MT1 모양은 로컬 HEAVY 엄격 모드에서만 실패한다.
  - CI에서 소비자 건강 SQL 회귀는 결정적 행 MI1이 잡는다.
  - 판정 r3 (나)가 받아들인 한계다.
- **O-3 보고 문구:** §5의 "DEF-G15-R3가 `recording.py`의 `_join_workers`를 바꾼다"는 R3 r4와 다르다(R3 r4의 `_join_workers`는 `c8b9833`과 같음). 병합에는 영향이 없다.
- **O-4 추록 시각:** `case-space-addenda.md` 마지막 수정(13:04:15Z)이 최종 시험(12:58:16Z)보다 뒤다. AD-35~38은 "변경 전 고정"이 아니라 "실행 뒤 변경 기록"이다. 내용은 기제와 실행 경로를 밝힌다.
- **O-5 R3와의 상호작용:** 건강 thread가 join을 넘기면 등록 진행 없는 `WRITER_ACK_PENDING`이 생기고, R3의 desktop 재시도가 이를 최대 65 s 이어받는다(R3 §21.5 R1 경계). 이 단위가 code를 나누지 않는 것은 두 단위의 기록과 같다. 바쁜 루프는 아니다(시도마다 join, DEF-DESKTOP-RETRY-SPIN 제안 §1.2).

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0
- 쓰기는 이 폴더(`tools/`, `runs/` 12, `evidence/` 3, 이 보고서)와 scratch(실행 tree·병합 실험, 지움)뿐이다. p8 산출은 읽기만 했다(변이 JSON은 실행 tree에 적용).

## 재정렬 seq-top r1·r2 비작성자 확인(root 하위 확인자, CHANGES_REQUESTED S2 1·S3 2, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 2

> root 저장 메모: 하위 확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다(사용량 한도로 멈췄다가 재개한 같은 확인자). 판정·지적·hash·수치는 반환 본문 그대로이고 §2·§3 근거 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`, `runs/`, `work/`, `probe/`다. root 판정은 `build/def-g15-r1-contract/decisions-r5.json`이다.

# DEF-G15-R1 seq-top r1·r2 비작성자 확인(D06, 작성 rcy-claude-p8, 최종 승인 아님)

## 0. 입력

- 대상 `seq-top/report.md` `863e58f6`, `seq-top/addendum.md` `6a591b95`, `seq-top/r2/report.md` `2eec03dc`, `r2/candidate-full/` 9파일, `r2/candidate.diff` `a07e072c`. 판정 `decisions-r4.json`(PB-R1-01), pB 검토 `8977392c`. 부모 사슬 42e23f41 → 4eea3ec3(R3) → dd16430c(06-FIX), 둘 다 CI 실패로 push 불가(decision-ci-flake-r8).

## 1. 기준 tree

- `42e23f4..4eea3ec3`의 R3 경로 8파일은 R3 r4 병합 후보와 bytes가 같고, `4eea3ec3..dd16430c`는 isolation(06-FIX)과 문서 둘뿐이다. p8의 기준은 isolation을 빼면 dd16430c와 같다.

## 2. 3-way 병합(base = c8b9833 + G-P08b r4, ours = dd16430c, theirs = R1)

- recording.py rc 0, 양방향 `58e330f5` = p8, 양쪽 hunk 보존(16/13). library.py rc 0, 양방향 `235b1286` = p8(6/5).
- isolation: R1 원본(AD-27 포함)은 충돌 2와 이른 `fenced.set()` 함정이 있다. AD-27을 뺀 판(`263e9163` = p8)을 dd16430c에 병합하면 rc 0 `680cd462`(06-FIX 포함), AD-40을 더하면 r2 `19892110`. 06-FIX hunk는 2198(+11)에 그대로 맞는다.
- g15 문서는 R3 문서 `1e4f40e5` 뒤에 R1 §21을 §22로 바꾼 절과 §22.5를 붙인 `2ae4f6d4`. durability_crash는 ours + AD-42, health_checkpoint_thread는 R1 + AD-41. r2 `candidate.diff`를 dd16430c에 적용하면 9/9 bytes 일치.

## 3. 적응 판단

- AD-40(isolation 조건·주석·메시지 각 한 줄), AD-41(R3에 `SEAL_CAPACITY` 없음, 창을 지연 + 2 s로), AD-42(거부 호출 계수와 stage-13 직전 최대 10 s 대기) 모두 필요하고 최소다.

## 4. PB-R1-01

- 대기 조건은 `who() != health_writer`로 건강 writer 하나만 면제한다(BASE에서는 05-FIX와 같음). D08 4회 모두 두 순서 통과, p8 기록 ×15도 같은 판정.

## 5. G-P08b r4 P·FINALIZE

- R1 diff(dd16430c → 최종) 6 hunk에 `_health_bound` 없음, FINALIZE 변경 위치와 겹치지 않는다.

## 6. 재실행(dd16430c + p8 9파일 sha 9/9, import 출처 단언)

| 실행 | 결과 |
|---|---|
| isolation LF | 27 passed |
| D08 단독 ×3 | 3/3 |
| 새 모듈 LF / CRLF | 47 / 47 |
| resolution LF | 64 |
| seal_backpressure(R3) LF | 32 |
| 탐침 P1 | 의도한 1 failed |
| ruff / mypy | 통과·283 files / 103 source files 0 issue |

## 7. 지적(OPEN)

### S2-1: R1에서 D08 mark-first의 소비자·sealer marking 순서가 고정되지 않음

- BASE에서는 소비자가 건강 writer라 mark-first park에 붙잡혔다. R1에서는 park가 건강 thread로 옮겨가 소비자가 풀려 있고, `_writer_error`를 보면 자기 실패 경로에서 `_mark_interrupted`를 부른다.
- 증거: r2 4·5회 소비자 행 "cannot transition INTERRUPTED to INTERRUPTED at version 1"은 두 marking이 겹친 것이다(p8의 "이미 INTERRUPTED라 거부" 해석과 다름). 탐침 P1(`probe/isolation-probe-p1.py` `848219c7`)으로 두 전이 순서만 바꾸면 D08이 1 failed(`_d08_order_facts`의 `sealer[0] == {... "returned"}`).
- 영향: 겹침 실측 2/19회, CI 시점 의존 거짓 실패 위험.
- 고칠 것: `mark()`에서 `order == "mark-first" and who() != "sealer"`이면 `events["marked"]`를 기다리고 기다렸는지 기록한다(05-FIX fence-first 대기와 대칭). D08 두 순서를 ×N 다시 보인다.

### S3-1: g15 문서 §22 기준 줄과 §22.5에 06-FIX와 실제 부모가 없다. R3 r5 재정렬 때 함께 고친다.

### S3-2: `_d08_order` docstring과 대기 줄 주석이 소비자를 건강 writer로 적는다. S2-1과 함께 고친다.

## 8. 관찰

- R3 r5가 들어오면 recording.py 3-way, isolation(R3 case 11 포함), AD-41을 새 부모 위에서 다시 해야 한다. 이 확인은 재정렬 논리의 확인으로만 유효하다. 이 확인의 로컬 실행에서는 R3 back-pressure 행 실패가 없었다.
- 점검 폴더에서 `git init` 시도는 권한 검사에서 거부되어 실행되지 않았다(대신 `GIT_CEILING_DIRECTORIES`와 `git apply`만 사용). Git 쓰기 0.

## 재정렬 seq-top r3 비작성자 재확인(root 하위 확인자, ACCEPTABLE S3 1, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 재확인자(r2 확인과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §1 교착 검토와 §3 AST 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`, `probe/`, `runs/`다. root 판정은 `build/def-g15-r1-contract/decisions-r6.json`이다.

# DEF-G15-R1 seq-top r3 비작성자 재확인(D06, 작성 rcy-claude-p8, 최종 승인 아님)

## 0. 입력

- 대상 `seq-top/r3/report.md` `a2dc1d5b`, `r3/candidate-full` 9파일(isolation `02584ffe`), `r3/candidate.diff` `bc737acc`. 앞 확인 `37fea83d`, 판정 `decisions-r5.json`.

## 1. S2-1 — 닫힘

- `elif order == "mark-first" and who() != "sealer"`: sealer가 아닌 marking이 `events["marked"]`를 기다리고 `waited_for_sealer_mark`를 기록한다. sealer 행은 키가 생기지 않아 기존 동등 단언이 그대로 성립한다.
- 교착 없음: 소비자·sealer marking 모두 gate를 놓은 뒤 잠금 없이 부르고, 대기는 `real_mark` 전이며, `events["marked"]`는 sealer wrapper의 `finally`에서 set된다. sealer는 marking 뒤에야 `_STOP`을 기다려 순환이 없다. 최악은 `wait()`의 15 s 단언.
- BASE: 새 대기는 늘 이미 set된 사건을 만나 기다리지 않는다. dd16430c 제품 + r3 isolation에서 D08 2/2(waited False).
- 탐침 P1: r3 2/2 통과(소비자가 sealer를 기다린 뒤 전이 없이 returned), r2 대조 1 failed(같은 단언).

## 2. S3-2 — 닫힘

- docstring, 대기 줄 주석, checkpoint 대기 주석과 라벨, `_d08_order_facts` 주석이 BASE와 R1의 건강 writer를 구분해 적는다.
- 관찰: mark-first `hand_off` 주석과 docstring의 "no health write runs from the chunk handoff"는 R1에서 정확하지 않다(실측 영향 없음). 다음 재정렬에서 S3-1과 함께 고친다.

## 3. 약화 없음

- 정의 108 → 108, 바뀐 정의는 `_d08_order`·`mark`·`checkpoint`뿐(mark는 elif 대기와 기록 키, checkpoint는 대기 라벨 문자열). assert 234/234 순서까지 같음. 9파일 중 isolation만 다르고(`19892110` → `02584ffe`) 나머지 8파일은 r2와 bytes가 같다. diff 왕복 9/9, ruff 통과, 100자 초과 줄 증가 0.

## 4. 재실행(dd16430c + r3 9파일, 출처 단언 3/3, commit 6.40~7.46 GB, 하나씩, 219 s)

| 실행 | 결과 |
|---|---|
| isolation LF | 27 passed |
| D08 ×3 | 3/3 |
| P1 r3 ×2 / r2 대조 | 2/2 / 1 failed |
| BASE D08 ×2 | 2/2 |

- 독립 판정기로 R1 실행 6회 모두 OK. p8의 r3 기록(D08 ×10, P1 ×3, base ×2, r2 대조)도 같은 판정.

## 5. OPEN·관찰

- S3-1(OPEN, 판정 r5로 미룸): g15 §22 기준 줄과 §22.5에 06-FIX와 실제 부모가 없다.
- R3 r5가 오면 recording.py 3-way, isolation(R3 case 11 포함), AD-41, S3-1을 다시 해야 한다. 이 확인은 재정렬 논리의 확인이다.

## 재정렬 seq-top r4 비작성자 확인과 공개 부모 tree 실행(root 하위 확인자, ACCEPTABLE S3 2, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§4 표는 요지만 옮겼다. 증거는 같은 폴더의 `merge/`, `doc/`(병합본 `g15-seal-mutex-cases.merged.md` `7c536fd9`), `proposed-doc-edits.md` `594023db`, `iso-check.json`, `tree-check-*.json`, `runs/`, `tools/`, `sha256.txt`다. root 판정은 `build/def-g15-r1-contract/decisions-r7.json`이다.

# DEF-G15-R1 seq-top r4 비작성자 확인(D06, 작성 rcy-claude-p8, 최종 승인 아님, 2026-12-25 09:15Z~09:50Z)

## 0. 입력

- `seq-top/r4/report.md` `1c9bb67a`, `candidate.diff` `85d97afe`, `candidate-full/` 9파일, 판정 r4~r6, r3 확인 `ae15e457`.
- 실제 공개 부모 `f04acb9d` = main `22efcfbd` → AM-3 `76f5c1d3` → a-1 `10820e2b` → C4-LOCK `1872e6c6` → R3 -r2 `204a880f` → 06 -r2 `f04acb9d`. 부모는 r4(08:32Z)보다 나중(09:10~09:14Z)에 생겼다.

## 1. isolation 병합 재현

| 단계 | base / ours / theirs | 결과 |
|---|---|---|
| m1 | `64475142` / R3 r5 `bf3bd081` / 06 `3625497a` | rc 0, `d48ea1b5`(반대 순서도 같음), f04acb9d isolation blob과 같음 |
| m2 | `3625497a` / `d48ea1b5` / R1 r3 `02584ffe` | rc 0, `54b91b65`(반대 순서도 같음), p8과 같음 |

- `54b91b65` → `7460f9fe`는 docstring mark-first 문단과 `hand_off` 주석 한 줄뿐(docstring 뺀 AST 같음).
- R1 문장 변경은 r3와 같다(정의 집합, 줄 hunk 13개, assert 235 → 235). R3 r5 F5(1573)·F6(1809~1823) hunk 4개와 06 `stop(timeout=60.0)`(2237) 보존, 빠진 hunk 0.

## 2. 나머지 파일과 f04acb9d 기준

- 일곱 파일은 r4 = r3(`recording.py` `58e330f5`, `library.py` `235b1286`, append_durability_crash `ce2c8d21`, 새 health_checkpoint_thread `7cc42a0e`, health_deferral_resolution `fc7c13de`, packet_split `332c75b8`, library_db_lanes `a82eaebe`), 기준 blob은 r4 기준과 f04acb9d에서 같다.
- 다른 것은 g15 문서 하나(r4 기준 sha256 `1e4f40e5` → f04 `e6ffd1ca`, R3 -r2가 21.6 140줄을 덧붙임).
- **g15 문서 3-way:** base dd16430c, ours f04 문서, theirs r4 후보 `0629a172` → 충돌 1(양쪽이 21.5 끝에 덧붙임). 21.6 → 빈 줄 → §22 순서로 풀어 `doc/g15-seal-mutex-cases.merged.md` sha256 `7c536fd9d7062e742f36cc91bdf7cd07c8ab08795fabc30935080143d9db5d26`(1881줄, LF, CR 0) = f04 문서 + R1 블록. `candidate.diff`의 문서 hunk는 f04 문서에 그대로 적용되지 않으므로 공개 판은 병합본을 쓴다.

## 3. S3-1과 hand_off 주석·docstring

- R1 코드와 맞다: R1의 `_consume`는 `_checkpoint_health`를 부르지 않고, 건강 쓰기는 `_health_loop`와 `_defer_health` → `_retry_defer_markers`뿐이라 handoff 때 건강 thread 쓰기가 진행 중일 수 있다. BASE(f04 `recording.py` 1182·1192·1200)와도 맞다. r3 관찰 닫힘. "No fence exists when the sealer marks"는 `_d08_order_facts`의 `capture == []` 단언이 받친다.

## 4. 실제 공개 tree에서 가벼운 재실행(f04acb9d + R1 8파일 + 병합 문서, 584파일 대조 bad 0, 출처 3/3, 1354 s)

| run | 결과 |
|---|---|
| LF isolation / 새 모듈 / D08 ×3 / sbp | 27 / 47 / 3/3(독립 판정기 OK) / 32 passed |
| CRLF isolation / 새 모듈 | 27 / 47 passed |

- ruff check·format 통과. 실행기 결함으로 시험 본문 없이 끝난 시도 둘(heredoc `\\`, basetemp 부모 폴더)은 고친 뒤 tree 재대조. `.git/index.lock` 없음.

## 5. OPEN(S3, 문서)

- **S3-A:** §22 BASE 줄 "지금(seq-top r4, 잠정)은 main `42e23f41` + …"와 §22.5 r4 항목이 실제 공개 부모 f04acb9d를 적지 않는다(부모가 r4 뒤에 생김, 작성자 잘못 아님). 제안 문구는 `proposed-doc-edits.md`.
- **S3-B:** 21.6 "남는 틈"의 `try:`(1498)·`recorder.start()`(1369)는 R1 뒤 1531·1402가 된다. R3 본문은 두고 §22.5에 대응 한 줄을 적기를 권장.

## 6. 관찰

- 이번 mark-first 실행에서는 S2-1 대기 경로를 직접 지나지 않았다(p8 r4 P1 ×3이 덮음, f04 tree에서 P1 미재실행).
- 21.6은 부록 원문을 제목 단계 그대로 싣는다(`## 22.`가 `## P-3.` 바로 뒤) — R3 -r2 구조, R1 범위 밖.
- 이번에 돌리지 않은 묶음: resolution, packet_split·lanes, durability_crash, R3·FINALIZE·UI(기준 blob은 f04에서도 같음).

## D-9 (i) U2 작성자 검토(rcy-claude-pa, root 배정 r289, ACCEPTABLE S3 3, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

# DEF-G15-R1 D-9 (i) 검토(U2 작성자 pA, root 배정 r289)

- 판정 r1(`build/def-g15-r1-contract/decisions-r1.json` `abcb68cc…`) R1R-03(S2)/D-9의 "U2 owner(pA)가 구현 때 검토한다"에 해당하는 기록이다.
- 작성 rcy-claude-p8의 R1에 대한 비작성자 검토이고, 최종 승인이 아니다.
- 읽기 위주로 했다. probe는 시험 3개짜리 하나뿐이다(§3).

## 0. 대상과 근거

| 항목 | 값 |
|---|---|
| 후보 | `build/def-g15-r1/seq-top/r4/candidate-full`: `src/recoryn/storage/library.py` `235b1286`, `src/recoryn/app/recording.py` `58e330f5`, `tests/integration/test_health_checkpoint_thread.py` |
| 기준 | 실제 공개 부모 `f04acb9d`(main `22efcfb` → AM-3 → a-1 → C4-LOCK → R3 -r2 → 06 -r2). `library.py` 차이는 hunk 5개다(상수 4, `_sql_bound_scope` 인자, `_acquire_post_commit_root`, `_acquire_sql_root`의 health 두 갈래, `_SQLBound` 필드 3) |
| 계약 | R1 계약 r2 §3 I5·I7, §5.7(`build/def-g15-r1-contract/r2/contract.md`) |
| 경우의 수 | `build/def-g15-r1/case-space.md` R2R-03·D-9·F9·F10·F12, 추록 AD-10·24·26 |
| 기타 | `lock-order-note.md`, `mutants/MR3.json`, `verdicts.json`(24/24 KILLED, MR3 KILLED by F9), seq-top-check-root r4 `report.md`(ACCEPTABLE S3 2, f04acb9d 위 실행 통과) |
| U2 문서 | f04acb9d `docs/implementation/g04-management-commit-boundary.md` 346~350행 U2-OBS-2 |

## 1. 판정 요구와 구현 대조

| D-9 요구 | 구현 | 판정 |
|---|---|---|
| commit_returned 뒤 health root 재획득에 별도의 더 긴 상한 | `_acquire_sql_root`: 비차단 실패 → `kind == "health" and _sql_commit_returned()`면 `_acquire_post_commit_root()`. 0.5 s 조각으로 합 1.0 s(`_HEALTH_POST_COMMIT_LIMIT`), 자기 시계 `_publication_clock`, 넘으면 `_defer_sql_bound()` | 맞음. W 갈래보다 앞이라 건강 thread bound도 COMMIT 뒤에는 W가 아니라 `T_post`를 쓴다. register(F2) 갈래는 그대로다 |
| F2 `_acquire_publication_root`와 같은 모양 | 조각 대기·자기 시계·초과 시 닫힌 실패는 같다. **F2의 대기 기록(`_publication_waits` 고리, 5 s 이상·stall warning)은 없다** | RD9-02 |
| D 보유 상한 | 이 대기 동안 bound는 D·lane을 쥔다. 상한은 재획득 한 번에 1.0 s다. **health section은 COMMIT 뒤 root를 두 번 다시 잡는다** | RD9-01 |
| 건강 실패가 sticky fence를 남기지 않음 | `T_post` 안 보유는 fence 0(F9). 넘으면 `_HealthDeferred` → `commit_attempted`라 `_sql_fenced.add`(`_sql_section` except) → 남음(F10, 계약 §5.7 "유일한 잔여") | 계약대로다. I5(a)는 "비정상 장기 보유 빼고 0"이다 |
| hook 행(COMMIT 반환 때 root를 T_root보다 오래 쥠)과 변이 | `test_a_root_holder_at_commit_return_and_t_post[R1-F9]`: COMMIT 반환 hook에서 helper가 root를 0.3 s(> `T_root` 50 ms) 쥔다 → 마지막 시도 ok, fence 0. MR3(COMMIT 뒤 즉시 연기)이 이 행에서 죽는다(verdicts). R1-F10(1.5 s)은 잔여 fence를 단언한다. R1-F12는 제어 thread의 try-only bound에서 0.3 s → fence 0과 marker 성공 | 맞음 |
| I5 분할 | 계약 r2 I5: (a) 끈적한 fence 0(`T_post` 초과만 예외), (b) 경합 대체 시도당 ≤ 1. 행: (a) F9·F10, (b) F6a(`test_the_consumer_writes_no_health_sql`: 소비자 비건강 transaction ≤ 같은 창의 건강 시도 수, 소비자 건강 SQL 0) | 맞음 |

### 1.1 lock-order(I7 b)

- 주장: "root 보유자는 D·lane을 기다리지 않는다."
- 근거로 확인한 것:
  - `_sql_bound_scope`는 root를 쥔 채 들어오면 `ROOT_SQL_REENTRY`로 거부한다(후보 `library.py` 6038~6039).
  - 그러니 root 보유자가 SQL reservation(D·lane)에서 **기다리는** 경로는 없다. 기다리지 않고 거부된다.
  - 건강 thread는 recorder `_gate`를 쥔 채 library를 부르지 않는다(`_health_call`, 변이 MO2).
- 감사 r24의 A2 열과 같은 모양이다. 모든 root 보유 경로를 다시 감사하지는 않았다.

### 1.2 recording 쪽

- `_health_call`(후보 `recording.py` 490~503)은 건강 thread(`_health_local.on`)에만 `root_wait`·`root_budget`(W)을 넘긴다.
- 다른 thread의 health bound는 W 없이 `T_post`만 가진다(R2R-03 d, F12). 계약과 같다.

## 2. U2 경계와 G-P09a a-2와의 관계

- **U2 경계:**
  - U2 문서는 U2-OBS-2를 "DEF-G15-R1 계약 r2 §5.7의 규칙 (i)가 닫을 예정"으로 적는다(f04acb9d 350행). 값·모양·적용 범위(모든 health bound)가 구현과 같다.
  - 다만 R1 파일 집합에 이 문서 갱신이 없다 → RD9-03.
  - U2의 다른 경계(register F2·FIX-R24 capture admission·`_without_root`의 2차 오류 note 처리)는 바뀌지 않았다.
- **G-P09a a-2(설계 r2, 판정 r2 수락)와 부딪침 없음.** 확인한 것:
  - **lane gate:** a-2의 유지보수 gate는 lane 진입 **앞**(새 입장만)이다. 이미 입장한 health bound의 `T_post` 대기는 gate와 무관하다.
  - **drain:** a-2는 drain 대기 중 root(MA-19·20)와 `_sql_gates_lock`(MA-21)을 쥐지 않는다. 그래서 drain이 `T_post` 대기 중인 health bound를 만나도 root가 비어 있어 bound가 끝나고, fence 0이다. 이 규칙이 깨지면 health bound는 `T_post` 뒤 끈적한 fence를 남긴다. 그래서 a-2의 MA-19·21은 R1 뒤에 더 중요하다.
  - **G09D-01 10 s:** health bound 하나의 drain 최악은 `W_cap`(0.15 s) + d_COMMIT + COMMIT 뒤 재획득 2회 × `T_post`(RD9-01) ≈ 2.2 s + d_COMMIT이다. 10 s 안이다.
  - **`_sql_gates_lock`:** R1의 health 경로는 비차단(try-only, R2R-06 c)이다. 경합하면 COMMIT 전 D 원인 연기라 fence가 아니다.
- **a-2 봉인에 옮길 것(이 검토의 발견은 아님, pA 자기 설계 메모):**
  1. U2-11 lock-order 표에 R1 간선 (a) W, (b) `T_post`, (c) join을 R1 공개 HEAD 줄로 더한다.
  2. 보강 행: "drain이 `T_post` 대기 중인 health bound를 만남 → 유지보수 root·gates 보유 0, fence 0"
  3. 유지보수 입장이 새 health bound를 거부할 때 그 오류가 `_HealthDeferred`로 보여야 한다. 그래야 recording `_resolvable` 허용 목록에서 해소 가능한 쓰기 연기로 분류된다.

## 3. probe(L34, 가벼운 실행 1회)

- **tree:** `git archive f04acb9d` + R1 후보 9파일(TEMP, 끝나고 지움)
- **plugin:** `probe/probe_plugin.py`. `Library._acquire_sql_root`·`_acquire_post_commit_root`를 감싸, health section마다 "COMMIT 반환 뒤 root 재획득 수"와 "`T_post` 대기 진입 수"를 센다.
- **실행:** `test_a_control_thread_bound_also_waits_t_post`, `test_a_root_holder_at_commit_return_and_t_post[R1-F9, R1-F10]` → 3 passed, 8.5 s
- **결과(`probe/probe.json`):**

| section(purpose) | COMMIT 뒤 재획득 | `T_post` 대기 진입 | 수 |
|---|---:|---:|---:|
| `_health_authority` | 2 | 1 | 1(F9: COMMIT 직후 0.3 s 대기 → 성공, 이어서 `PRAGMA busy_timeout` 복원 뒤 재획득) |
| `_health_authority` | 1 | 1 | 2(F10의 stall → 연기라 둘째 재획득 없음, F12) |
| `_health_authority` | 1 | 0 | 1 |

- 둘째 재획득은 `_health_transaction`의 `finally`(`connection.execute(f"PRAGMA busy_timeout={timeout}")`, 후보 `library.py` `_health_transaction`)다.
  - 이 실행도 `_SQLAccess.execute` → `run`(= `_sql_call`) → `_without_root` → `_acquire_sql_root`를 거친다.
  - `commit_returned`는 section 끝까지 True이므로 다시 `T_post` 갈래로 간다.

## 4. 발견

| ID | 심각도 | 내용 | 요청 |
|---|---|---|---|
| **RD9-01** | S3 | **COMMIT 뒤 D 보유 상한이 bound당이 아니라 재획득당이다.** `_acquire_post_commit_root`는 부를 때마다 새 1.0 s 예산을 쓴다. 건강 section은 COMMIT 뒤 root를 최소 두 번 다시 잡는다(§3). 그래서 COMMIT 뒤 D 보유 최악은 약 2 × `T_post`다. 계약 §5.7 "`T_post`가 COMMIT 뒤 D 보유의 상한"과 R2R-03(a)의 정지 지연식 n × (`W_cap` + d_COMMIT + `T_post`)이 이 배수를 빠뜨린다. 영향은 경합이 거듭될 때 관리 쓰기·sealer 등록이 D 뒤에서 최대 약 1 s 더 기다리는 것뿐이다. 데이터 영향은 없다 | 둘 중 하나: (가) 문언과 식을 k × `T_post`(k = health section의 COMMIT 뒤 SQL 문 수, 지금 2)로 고치고 행을 하나 더한다(COMMIT 반환과 `PRAGMA` 복원 두 자리에서 helper가 0.9 s씩 root를 쥠 → fence 0, D 보유 ≤ 2.0 s + ε). (나) bound당 누적 예산(`state.post_waited`, W와 같은 모양)으로 바꿔 문언을 지킨다. 다만 둘째 재획득이 더 쉽게 연기돼 fence가 남을 수 있다. **권고는 (가)다.** D-9의 목적(끈적한 fence 회피)을 앞에 둔다 |
| **RD9-02** | S3 | **잔여를 셀 기록이 없다.** F2는 대기마다 `_publication_waits`에 남기고, 5 s 이상이거나 stall이면 warning을 낸다. `T_post` 대기와 그 stall(F10 잔여 = 끈적한 fence)은 `_sql_fenced` 소속 말고는 흔적이 없다. 실장비에서 `T_post` 1.0 s가 충분한지(lock-order 노트 "미검증") 셀 수 없다 | `T_post` 대기의 결과(acquired·stalled)와 시간을 같은 고리에 닫힌 code로 남긴다(예: `phase="health_post_commit"`). stall이면 warning 한 줄(경로·세션 id 없이). 행: F10에서 기록 1건 단언 |
| **RD9-03** | S3 | **U2 문서의 U2-OBS-2가 "닫을 예정"으로 남는다.** R1 파일 집합에 `docs/implementation/g04-management-commit-boundary.md`가 없다 | R1 공개 문서 또는 바로 뒤 문서 정리에서 U2-OBS-2를 갱신한다: "R1 `<commit>`에서 닫힘. `T_post` 1.0 s(재획득당), 잔여는 `T_post` 초과 장기 root 보유(F10)" |

## 5. 결론

- D-9 (i)는 판정·계약대로 구현됐다.
  - 별도 상한·F2 모양·모든 health bound 적용
  - hook 행 F9와 변이 MR3(KILLED), 잔여 행 F10, 제어 thread 행 F12
  - I5 분할(F9·F10 / F6a)
  - lock-order 논증(ROOT_SQL_REENTRY)
- U2 경계와 G-P09a a-2 설계(lane gate는 새 입장만, drain 중 root·`_sql_gates_lock` 비보유)와 부딪치지 않는다.
- 남은 것은 S3 셋이다.
  - D 보유 상한을 재획득당 2배로 바로 적기(RD9-01)
  - 잔여 기록(RD9-02)
  - U2 문서 갱신(RD9-03)
  - 공개 전에 고칠지 뒤로 미룰지는 root가 정한다.

## 6. 운영

- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0
- probe 1회(L34, 3 passed). TEMP tree는 지웠다. 쓰기는 이 폴더(`report.md`, `probe/`)뿐이다.
- 미검증:
  - 모든 root 보유 경로의 재감사
  - 실장비에서 1.0 s를 넘는 root 보유의 빈도
  - RD9-01 2배 상황의 실제 재현(판독과 재획득 횟수 probe만)
