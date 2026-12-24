# CI-TIMING-05-FIX D08 fence-first 순서의 사건 고정 검토

이 문서는 비작성자 검토 하나를 바이트 그대로 싣는다(원문 LF). 실린 검토는 검토자 rcy-claude-p9가 직접 쓴 파일 `build/ci-timing-05-fix/review-p9-r1/report.md`이며, 'root 저장 메모'가 없다. p9는 이 단위의 작성자가 아니다. 실린 bytes는 판정 r1(`build/ci-timing-05-fix/decisions-r1.json`)이 입력으로 적은 sha(`5e55a5be…`)와 같고, 판정 뒤에 고치지 않았다.

`test_management_deadline[G04-HU2-D08]`의 fence-first 하위 실행은 writer의 첫 capture fence가 모든 marking보다 먼저였는지를 `_d08_order_facts`의 `assert all(row["fence_at_entry"] > 0 for row in log["marks"])`로 본다. 판정 `decision-ci-flake-r4`에 따르면 이 행은 `7795855` 위 commit들의 최근 core job 9개 중 3개(`0c79d80` 3.11, `bb1192a` 3.11, `c3cc072` 3.13)에서 실패했다. 로그가 있는 둘(`gs-p09b-c3cc072-core313.log`, `closure-bb1192a-core311.log`)은 이 단언에서 실패했고, writer의 capture fence(stamp 1, `_health_authority`)가 있는데도 fence 0을 본 marking이 있었다. 작성자의 판독(경우의 수 §1)은 이렇다. 시험은 writer의 주기 건강 COMMIT이 반환되기를 기다린 뒤 root를 잡는다. 그런데 sealer의 admission 기한(1.0 s)은 proof cut보다 앞인 `_SQLBound.admitted`부터 센다. 그래서 root를 잡을 때 기한이 거의 다 쓰였거나 끝났으면 sealer의 marking이 writer의 fence와 경주하고, sealer가 먼저면 fence 0을 본다. 이 단위는 시험 하네스와 사례 문서만 바꾼다. 제품 bytes는 0이다.

작성은 rcy-claude-pb다(root 배정 r216). 판정 `decision-ci-flake-r4`는 이 일을 DEF-G15-R1에서 떼어 G-P08b r4 바로 위의 작은 시험 단위로 두었고, 담당을 p8로 적었다. 고침은 DEF-G15-R1 판정 r3 PB-R1P-03 선택지 (가)('pin D08 fence-first order by events, not by a time margin')를 따른다. 설계는 rcy-claude-p8의 DEF-G15-R1 작업물 `build/def-g15-r1/work/edit_isolation.py`(`fb825888…`) 70~99행의 세 편집에서 출처를 밝혀 가져왔다. 세 편집은 `events["fenced"]` 사건, capture fence에서 그 사건을 세움, fence-first에서 writer가 아닌 thread의 marking이 진입 때 그 사건을 기다림이다. R1의 다른 변경(`health_writer`, `_health_thread`, `who()`의 `"health"`)은 섞지 않았다. `c8b9833`에서는 writer가 건강 writer이므로 조건은 `who() != "writer"`다. p8 판과 다른 점은 하나다. 사건을 `real_add` 직후가 아니라 fence 행을 `log["fences"]`에 적은 뒤에 세워, 기다린 marking 행이 fence 행보다 먼저 적히지 않게 한다. fence-first marking 행에는 `waited_for_fence`(진입 때 사건이 아직 없었는가)를 기록으로만 더한다. 기한 1.0 s와 throttle 같은 시간 값은 바꾸지 않았다. 이 생성기가 작성자 `tools/ast_check.py` 방식으로 다시 계산하면, 바뀐 최상위 이름은 `_d08_order` 하나(안의 `add`·`mark`)이고 나머지 36개는 AST가 같다. `_d08_order_facts`는 주석만 바뀌었다. 파일의 `assert` 234개는 순서와 AST dump가 그대로다.

검토의 열린 지적 S3-1(공개 비차단)은 사건 고정 뒤 '남는 제품 사실'의 서술이 실제보다 넓다는 것이다. 판정 r1에 따라 이 문서는 검토자가 관측한 좁은 제품 사실을 적는다. fence-first의 marking 행은 실행마다 1행 또는 2행이다. 작성자 probe 기록 73건은 2행 51건·1행 22건이다(검토 S3-1의 셈이고, 이 생성기가 다시 셌다). 2행이면 sealer 행 말고 둘째 행은 writer 자신의 marking이다. 근거는 검토자가 모든 행을 기록한 v2 3건이며, log 안에서 writer 행의 자리는 실행마다 다르다. 1행인 실행에서 그 행은 sealer다. 검토자의 1행 실행 12개가 모두 그렇고, 작성자 기록의 1행 22건 가운데 21건도 그렇다. 나머지 1건은 sealer가 15 s 기다리다 행을 남기지 못한 변이 MF-S다. 그래서 sealer 행의 'fence 뒤'는 이제 하네스가 강제하는 값이고, 1행 실행에서 `all(row["fence_at_entry"] > 0 …)`가 확인하는 제품 사실은 없다. 남는 제품 증거는 셋이다. writer가 `_health_authority`로 첫 capture fence를 어느 marking보다 먼저 게시한다(`marks_before == 0`). writer 자신의 marking이 있으면 그 행이 fence를 본다. 어느 marking도 commit하지 않는다. 검토자에 따르면 marking 행의 거절 사유는 fence 0인 행까지 모두 `SESSION_OPERATION_IN_PROGRESS`였다. 이 생성기도 두 사람의 probe 기록에 있는 fence-first sealer 행 전부와 v2의 모든 행에서 같은 사유를 확인했다. 그래서 이 거절은 fence 때문이라는 증거가 아니다. 거절 사유를 기록하거나 단언하는 일(검토 권고 (b))은 이 commit에 없다. 넓은 서술은 작성자 기록으로 그대로 둔다. §20.1의 'writer 자신의 marking은 기다리지 않는다. 그 행의 "fence를 봤다"와 모든 행의 "commit하지 않았다"는 여전히 제품 사실이다'가 그것이다. 검토는 이를 '보고 §1과 §20.1의 서술'로 인용했다. 글자 그대로는 §20.1과 그 원고 `tools/section20.md`에 있고, `report.md`에는 없다. 경우의 수 §3의 같은 뜻 문장과, `c8b9833`부터 있던 시험 docstring의 'every marking is refused' 문장도 그대로 둔다. `_d08_order_facts` 주석의 'every marking then saw a fence and none of them committed' 문장도 남는다. 이 commit은 그 주석 끝에 CI-TIMING-05-FIX 문장을 덧붙였을 뿐이다.

- CI 근거: `build/ci-evidence/gs-p09b-c3cc072-core313.log`(1 failed, G04-HU2-D08, Python 3.13), `build/ci-evidence/closure-bb1192a-core311.log`(2 failed, G04-HU2-D08과 G17-R-02, Python 3.11). 두 로그 모두 위 fence-first 단언에서 실패했다. G17-R-02는 G-P08b r4가 고친 다른 결함이다(판정 stack r1). `decision-ci-flake-r4`는 이 경주를 이 PC의 1/50(PB-P08b-02)인 기존 드문 경주로 적었다.
- 경우의 수 봉인: 작성자가 시험을 바꾸기 전에 `build/ci-timing-05-fix/case-space.md`(`6259f45b…`)를 봉인했다(`case-space-seal.txt`: 2026-12-24T08:53:32Z, 후보 파일 0/0). 축은 강제 순서 O(mark-first·fence-first), fence-first의 상대 시점 R1~R3, 줄 끝 LF·CRLF, 시험 BASE·후보다. 검토 §0도 봉인 기록이 이 hash를 담는 것을 확인했다.
- 작성자 실행(`c8b9833` tree, 제품 `library.py` `b1bb00cc`, 시험 모듈의 `wait()`를 감싼 probe): 후보 D08은 주입 없음 LF 20/20·CRLF 10/10, `observe` 10/10, `late-fence` LF 5/5·CRLF 3/3, `expired` LF 5/5·CRLF 3/3, `slow-entry` 5/5가 통과했고, 모듈은 LF·CRLF 27/27이다. probe 기록에서 후보 fence-first sealer 행은 매번 `fence_at_entry` 1로 거절됐고, `waited_for_fence`는 강제 모양에서 true, `observe`에서 false였다. mark-first sealer 행은 매번 fence 0, returned였다. BASE(`c8b9833` 시험)는 `late-fence` 3/3, `expired` 5/5, `slow-entry` 3/3 실패했고, 주입 없음 10회 중 4회와 `observe` 10회 중 2회 실패했다. 변이 MF-0(대기 제거)·MF-T(사건을 `taken`에 묶음)·MF-S(사건을 capture가 아닌 sid에만)는 모두 실패했다(이 생성기가 실행 기록 meta와 probe 기록으로 확인).
- 새 기준 실행(`c8b9833` tree + G-P08b r4의 `library.py` `85ba5ef2`, `test_append_fencing.py`, `test_health_deferral_resolution.py`): 작성자 `r4-base-check.md`(root 알림 r220)에서 후보는 주입 없음 LF 10/10·CRLF 5/5, `late-fence` LF 3·CRLF 2, `expired` 3, `slow-entry` 2가 모두 통과했고 모듈은 LF·CRLF 27/27이다. BASE는 `late-fence` 2/2 실패, `observe` 5/5 통과였고, 변이 MF-0은 실패했다. 이 시험 파일은 r4가 바꾸지 않으므로 후보 bytes는 그대로다.
- 검토 r1(p9, root 배정 r222): ACCEPTABLE, OPEN S0 0 / S1 0 / S2 0 / S3 1이다. 검토자 probe는 제품 클래스에 시간을 끼운다. `slow-fence`(첫 capture fence 게시를 1.5 s 늦춤, CI 모양)에서 후보 LF 5/5·CRLF 2/2 통과, BASE 3/3 실패였다. `slow-mark`(sealer marking을 1.5 s 늦춤)에서 후보 3/3·BASE 2/2, `observe`에서 후보 5/5(sealer가 기다린 것 1회)·BASE 3/3이 통과했고, 모듈은 LF·CRLF 27/27이다. v2 probe(모든 행 기록)로 후보 2회 통과, BASE 1회 실패였다. 검토 변이 MW0(대기 제거)은 2/2 실패했고, MP8(p8 판처럼 `real_add` 직후 세움)은 3/3 통과해 기록으로만 남겼다. 검토자 실행 tree는 모두 새 기준이다(각 `summary.json`의 `files_sha256_16`, 이 생성기가 확인). 기록 R-1~R-4는 심각도가 없다. R-1은 보고 본문 실행이 `c8b9833` 단독 tree라는 것, R-2는 MP8의 창이 아주 좁다는 판독, R-3은 writer가 아닌 모든 thread(`"other"` 포함)가 기다린다는 것, R-4는 실제 CI의 대기 빈도를 재지 않았다는 것이다.
- 판정 r1(`221f9955`): r2 없이 받았다. D08 fence-first 순서는 사건으로 고정되었고, 두 순서는 `c8b9833` + G-P08b r4 위 강제 순서 probe에서 결정적이며, 단언은 그대로(234개, 순서까지)이고 제품 bytes는 0이다. S3-1은 위 셋째 문단처럼 다룬다. 공개는 CI-TIMING-04b `4bac3b42` 위이고, g08 사례 문서는 부모 g08 bytes(G-P08b r4 판)에 이 단위의 tail을 붙여 합성한다.
- 부모 대조: 부모 `4bac3b4`는 CI-TIMING-04b 공개 commit이고, `c8b9833` 뒤 부모까지 commit 5개(`9793644`, `bb1192a`, `97a584f`, `28fd955`, `4bac3b4`)가 있다. 이 시험 파일의 부모 blob은 `c8b9833` blob(`cd12e0a5dd`, LF SHA256 `f133139d…`)과 같고, `c8b9833` 뒤 이 파일을 바꾼 commit은 없다. 부모의 `app/recording.py`는 `c8b9833`과 같은 blob(SHA256 `6509473d…`)이고 `storage/library.py`는 G-P08b r4 bytes(SHA256 `85ba5ef2…`)라서, 두 제품 파일은 위 새 기준 실행 tree와 같다. `c8b9833` 위에서 바뀐 제품 경로는 `library.py`, `ui/a11y.py`, `ui/content.py`이고, 이 commit에는 제품 경로가 없다. 이 검토 문서는 부모에 없다. 부모 대비 시험은 +20/−1줄이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. 지운 한 줄은 `_d08_order_facts`의 주석이다. 작성자 `candidate.diff`(`50aebffc`)는 부모 시험 blob과 `c8b9833` 문서에 그대로 적용되어 후보 두 파일을 낸다. 부모 `4bac3b4`의 정확한 tree 위 실행은 없으며, 이 commit의 CI가 처음이다.
- 사례 문서 합성: 작성자 문서(`fb9264c4…`, 165 316 B)의 기준은 `c8b9833` 판이다. `c8b9833` 문서 bytes(`acace1dc…`, 160 430 B)로 시작하고, G-P08b r4 판으로는 시작하지 않는다. 그 위에 §20을 붙인 순수 추가다. 붙인 부분(tail)은 4 886 B, 50줄이고 `\n## §20`으로 시작한다(`git diff --no-index --numstat` +50/−0). 부모 문서(`3ba312ed…`, 163 700 B)도 `c8b9833` 문서 bytes로 시작하고, 그 뒤에 G-P08b r4가 `### 19.6 r4` 절(3 270 B)을 붙였다. 판정 r1과 판정 stack r1에 따라, 이 commit의 문서는 부모 문서 bytes 전체 뒤에 그 tail을 그대로 붙인 것이다(`3383dc02…`, 168 586 B, CR 0). 부모 대비 차이는 끝의 50줄 추가뿐이고 지운 줄은 0이다(`git diff --no-index --numstat`, difflib 셈과 같음). 절 순서는 §19 → `### 19.6 r4` → §20이고, tail은 19.6을 가리키지 않는다. 검토자는 이렇게 이은 합성 문서를 보지 않았다. p9는 §20을 `c8b9833` 문서 뒤의 덧붙임으로 검토했고, 같은 합성을 계산해 `3383dc023538f619`(CR 0)와 절 순서를 적었을 뿐이다(검토 §1.6). 작성자도 `r4-base-check.md`에 같은 값을 적었다. §20의 '기준은 G-P08b 후보 `c8b9833` 판이다'는 시험 파일에 대해 사실이다(r4가 바꾸지 않음). §20.2의 결과는 `c8b9833` tree 실행이고, 새 기준 실행은 `r4-base-check.md`와 검토에 있으며 §20에는 없다. 시험은 이 문서를 읽지 않는다.
- 공개 순서: 판정 stack r1의 순서는 `… -> G-P08b r4 -> CI-TIMING-04b r5 -> CI-TIMING-05-FIX -> TEST-QT-LIFETIME-01 r2 -> …`이다. 같은 사례 문서에 덧붙이는 단위는 생성기에서 부모 bytes 위의 순수 덧붙임으로 잇는다(g08: G-P08b r4 다음 CI-TIMING-05-FIX). 판정 `decision-ci-flake-r5`는 G-P08b r4 + CI-TIMING-04b + CI-TIMING-05-FIX보다 아래의 commit이 all-green이기를 기대하지 않는다. 이 commit이 셋을 모두 담는 첫 commit이고, main은 chain-top 규칙으로 그 이상에서 첫 all-green commit으로 간다. DEF-G15-R1은 나중에 이 단위 위로 다시 맞춘다(`decision-ci-flake-r4`).
- 실행 범위: 위 실행은 모두 D08 한 행이나 이 모듈 하나의 가벼운 실행이었고, 한 번에 pytest 하나씩 돌렸다. 두 사람의 실행 기록에 전체 suite·coverage 실행은 없다(L35, 정확 commit CI가 맡는다).
- 기록: 보고가 적은 실행기 hash `8a3db2e0`은 지금 `tools/run.py`(`3d2844a3`, 뒤에 `--p08b-r4` 선택지를 더한 판, `r4-base-check.md`)와 다르다. probe `tools/pb_d08_order_probe.py`는 두 판이다. `c8b9833` tree의 `late-fence`·`expired`·`slow-entry`는 첫 판(`d6af510f`)으로, `observe`·변이와 새 기준 실행은 둘째 판(`1c359f49`, 지금 파일)으로 돌렸다. BASE 주입 없음 실패율(10회 중 4회)은 이전 측정 1/50보다 높았고, 그때 이 PC에는 다른 세션의 실행이 있었다(보고 §2).
- 검토자와 작성자: 실린 검토자 p9는 이 단위의 작성자가 아니고, 작성자 pB는 이 판을 검토하지 않았다. p8은 설계 출처일 뿐 이 단위의 작성자도 검토자도 아니다. 모두 Claude이므로 D06 예외다.
- 미검증: 실제 Python 3.11·3.13 CI runner에서 sealer가 fence를 기다리는 빈도와 시간(작성자와 검토자 모두 재지 않았다). 이 PC에서는 검토자 `observe` 5회 중 1회, 작성자 `observe` 10회 중 0회 기다렸다. 강제 probe는 sleep으로 순서를 만든 모형이다. 사건 대기는 `wait()`의 15 s 한도 안이며, fence가 끝내 오지 않는 회귀는 sealer 행 없이 `assert sealer`로 실패한다(변이 MF-S). 앞으로 fence-first에서 `taken` 전에 marking하는 다른 thread가 생기면 15 s 뒤 실패한다(검토 R-3). marking 거절이 fence 때문인지는 단언하지 않는다(S3-1). 부모 `4bac3b4`의 정확한 tree 위 실행(이 commit의 CI가 처음이다)과 Windows 실장비도 검증하지 않았다.

- 비작성자 검토 r1(rcy-claude-p9, root 배정 r222, ACCEPTABLE S3 1, 검토자가 쓴 파일): `build/ci-timing-05-fix/review-p9-r1/report.md` SHA256 `5e55a5be1531a11ee09cd134a2b6b7930f093cbd34987199a4674ac924b51fbf`.
- 작성자 증거와 판정: `build/ci-evidence/gs-p09b-c3cc072-core313.log` `7e0ef6dca6751182ca5271bac70553c07ff265c3dda6502e4ca65d4c894d6898`, `build/ci-evidence/closure-bb1192a-core311.log` `6d49004dda64f55abe158daddbfd9a63bf62d266ccb0fc7a1a1aec370493d6b9`, `build/def-g15-r1/review-pb-pre1/report.md` `c7a42dd80649d0c28a8dc42c22058705c7cb158f53f13fdca5d54176aa6ebd7a`, `build/def-g15-r1-contract/decisions-r3.json` `5fc97bb4c333159f845d320ea952caef65e9ec2fc9280220985239e9e157dfef`, `build/orchestrator-resource/decision-ci-flake-r4.json` `fe7268fbda87afc23ed18bef9c1b33ff92d205539596afc620b354e783d12d83`, `build/orchestrator-resource/decision-ci-flake-r5.json` `d5e5ae686f16be42f06b4878d1d4ab2fcd16bd5c9eb671430ce471f2313e8406`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/def-g15-r1/work/edit_isolation.py` `fb825888ffe756bb8e53e87ffa22263a130d23a4503d84b52b7f464e34d9a5fb`, `build/ci-timing-05-fix/case-space.md` `6259f45b62d914619f6b0b79f6eaea2aef12c5537f6406e144bec3a1a3cc88e9`, `build/ci-timing-05-fix/case-space-seal.txt` `5c22d34861e9e437cbce0a67dbb3fc294c9e42e9242380099131f9844f0162be`, `build/ci-timing-05-fix/report.md` `4c66d19fc09eca894a48d87cc4fc0dba61cb43c257ce0a837b0bb28005c6d3b5`, `build/ci-timing-05-fix/candidate.diff` `50aebffca44821a4110c279f82ebbefc4c7e194875e1ac5adaa060f80497122f`, `build/ci-timing-05-fix/ast-check.json` `81bf82b932f3c0f3f7c1e0bc1b19c88286b4b48305f4985379218c79f719f9cd`, `build/ci-timing-05-fix/r4-base-check.md` `be691c7abb1a25cab5d4dd38611a2c48a5aef4cec17910f50b77d9dc148e5f3c`, `build/ci-timing-05-fix/review-p9-r1/check.json` `5d65d1c8f5ebcc3acfb36d4162ff5231967dcfb06f139aa20ad31d807035f401`, `build/ci-timing-05-fix/decisions-r1.json` `221f9955828cd2f3fbd53851031aaddc9234725a97234a274ed05a4f52ac5933`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_management_commit_isolation.py `c72f37b93d5da899095b1f1a0bd051004db82181b7720075472cb6404941fa63`
  - docs/testing/g08-track-health-cases.md `3383dc023538f6193202b47c4948dc421d974f5d3f7a1de06f393b453cfad34d`

## 비작성자 검토 r1(rcy-claude-p9, root 배정 r222, ACCEPTABLE S3 1, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — CI-TIMING-05-FIX 비작성자 검토 r1(rcy-claude-p9, root 배정 r222). 작성은 rcy-claude-pb이고, 이 검토는 최종 승인이 아니다.
- **사건 고정:** D08 fence-first 순서는 시간 여유가 아니라 사건(`events["fenced"]`)으로 고정됐다. 기한 1.0 s와 throttle 같은 시간 값은 바뀌지 않았다.
- **두 순서의 결정성:** pB의 probe와 다른 자리에 넣은 내 강제 순서 probe에서 확인했다. 기준은 `c8b9833` + G-P08b r4다.
  - CI 모양(제품의 fence 게시를 1.5 s 늦춤)에서 BASE는 3/3 실패, 후보는 LF 5/5·CRLF 2/2 통과했다.
  - 늦은 sealer에서도 mark-first는 후보 3/3·BASE 2/2 통과했다.
- **단언:** AST로 약해지지 않았다. 바뀐 최상위 정의는 `_d08_order` 하나이고, 파일의 단언 234개가 순서까지 같다.
- **범위:**
  - R1의 다른 변경은 섞이지 않았다.
  - 제품 bytes는 0이다.
  - 사례 문서는 `c8b9833` 판과 r4 판 위의 순수 덧붙임이다.
- **S3-1:** 사건 고정 뒤 제품 증거로 남는 것의 서술이 실제보다 넓다. 공개 비차단이다.

# CI-TIMING-05-FIX 비작성자 검토(p9)

## 0. 입력(bytes 확인, `check.json`)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 보고 `report.md` | `4c66d19fc09eca89` | 배정값과 같음 |
| 새 기준 확인 `r4-base-check.md`(보고 뒤 추가) | `be691c7abb1a25ca` | 읽음 |
| 판정 `decision-ci-flake-r4.json` | `fe7268fbda87afc2` | 보고 인용과 같음 |
| DEF-G15-R1 판정 `decisions-r3.json`(PB-R1P-03 (가)) | `5fc97bb4c333159f` | "pin D08 fence-first order by events, not by a time margin" |
| 설계 출처 `build/def-g15-r1/work/edit_isolation.py` | `fb825888ffe756bb` | 보고 인용과 같음 |
| 경우의 수 `case-space.md` / 봉인 기록 | `6259f45b…` / 기록이 이 hash를 담는다 | 봉인 08:53:32Z → 생성기 08:54:08 → 시험 08:54:09 → 문서 09:20:20(파일 시각, UTC) |
| 후보 시험 / g08 문서 | `c72f37b9…` / `fb9264c4…` | CR 0. 후보 폴더는 이 2파일뿐이다 |
| BASE 시험 / g08 문서(`c8b9833`) | `f133139d…` / `acace1dc…` | 보고와 같음 |
| G-P08b r4 `library.py` / g08 | `85ba5ef2…` / `3ba312ed…` | 배정의 기준값과 같음 |
| CI 로그 | `7e0ef6dc…`(c3cc072 3.13), `6d49004d…`(bb1192a 3.11) | 보고와 같음 |

## 1. 질문별 결론

### 1.1 사건 고정인가

- **바뀐 동작(판독):** fence-first에서 writer가 아닌 thread의 marking은 `_mark_interrupted` 진입 때 `events["fenced"]`를 기다린다.
  - 사건은 `add`가 capture fence 행을 log에 적은 **뒤**에 선다.
  - 기다림은 시험의 `wait()`(15 s 상한 단언)다.
  - 시간 값(`_ADMISSION_LIMIT` 1.0, throttle)은 그대로다. 그래서 순서를 정하는 것은 사건이다.
- **교착 판독:**
  - sealer는 `item.hold()` 안의 실패 경로에서 `_mark_interrupted`를 부르고, 예외를 삼킨다(`recording.py`).
  - writer의 fence는 COMMIT 뒤 root try-only 재획득이 거절된 except 갈래에서 게시된다(`library.py` r4 :6487). 이때 필요한 것은 `_TargetFences`의 짧은 RAM 잠금뿐이다.
  - 그래서 sealer가 쥔 것을 writer가 기다리는 고리는 없다.
  - fence가 끝내 오지 않으면 15 s 뒤 sealer 행이 없어 `assert sealer`로 크게 실패한다. pB 변이 MF-S 기록(`assert []`)과 같다.
- **CI 로그 두 개:** writer의 capture fence(stamp 1)가 있는데 어떤 marking이 fence 0을 봤다. 그 marking은 `StateConflict SESSION_OPERATION_IN_PROGRESS`로 거절됐다.
  - 즉 CI 실패에서도 제품 결과(commit 없음)는 같았다. 어긋난 것은 순서 관측뿐이다.

### 1.2 두 순서가 결정적인가(강제 순서 probe)

- **내 probe(`tools/p9_d08_probe.py`, scratch tree에만 `-p`로):**
  - pB의 probe는 시험 모듈의 `wait()`를 감싸 시간을 끼운다. 내 probe는 **제품 클래스**에 끼운다.
    - `slow-fence`: D08 강제 구간 안에서 writer가 첫 capture fence를 게시하는 `_TargetFences.add`를 1.5 s 늦춘다. sealer의 admission 기한 1.0 s가 먼저 끝나는 CI 모양이다.
    - `slow-mark`: sealer의 실제 `_mark_interrupted`를 1.5 s 늦게 시작시킨다(두 순서).
    - `observe`: 끼우지 않고 기록만 한다.
  - 두 순서의 사실(sealer 행, 첫 capture fence, v2에서는 모든 marking 행)을 기록만 하고, 시험의 단언은 그대로 돈다.
- **기준:** `git archive c8b9833` 위에 G-P08b r4의 `library.py` `85ba5ef2`, `test_append_fencing.py`, `test_health_deferral_resolution.py`(hash 단언)
  - 후보는 pB 후보 시험 `c72f37b9`, BASE는 `c8b9833` 시험이다.
- **조건:** 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB 단언, 한 번에 하나

| 실행(`runs/`) | 후보 | BASE |
| --- | --- | --- |
| `observe`(D08) | `c-obs-1~5` 5/5 passed. sealer `waited_for_fence` false 4회, true 1회 | `b-obs-1~3` 3/3 passed(이번 3회는 경주 없음) |
| `slow-fence`(CI 모양 강제) | `c-sf-1~5` LF 5/5, `c-sf-crlf-1~2` CRLF 2/2 passed. sealer 행 매번 `fence_at_entry` 1, `waited_for_fence` true, 거절 | `b-sf-1~3` **3/3 failed**: sealer `fence_at_entry` 0(CI와 같은 단언) |
| `slow-mark`(늦은 sealer) | `c-sm-1~3` 3/3 passed. mark-first sealer `{fence 0, returned}` | `b-sm-1~2` 2/2 passed |
| 모듈 `test_management_commit_isolation.py` | `c-mod-lf` / `c-mod-crlf` **27/27**, 27/27 | — |

- **mark-first:** 모든 실행에서 sealer 행이 `{"thread": "sealer", "fence_at_entry": 0, "outcome": "returned"}`이고 fence가 없었다.
- **fence-first:** 후보는 주입 모양과 상관없이 같은 sealer 행(`fence_at_entry` 1, 거절)이다. BASE는 내 주입 자리에서도 결정적으로 실패한다.
  - pB의 `late-fence`·`expired`와 다른 자리에서 같은 결론이 나왔다.
- **내 변이(`mutants/`, 후보 위 × `slow-fence`):**

  | 변이 | 변경 | 결과 |
  | --- | --- | --- |
  | MW0 | 사건 대기를 지운다(BASE 뜻) | 2/2 failed(KILLED) |
  | MP8 | 사건을 p8 판처럼 `real_add` 직후에 세운다 | 3/3 passed. 기록이며 oracle 아님(§3 R-2) |

- **pB 변이 기록 대조:** MF-0·MF-T·p4-MF-0은 `fence_at_entry > 0`(assert False)에서, MF-S는 `assert sealer`(`assert []`)에서 실패했다. 보고와 같다.

### 1.3 기존 단언이 약해지지 않았는가(AST)

- **`check.json`(c8b9833 시험 → 후보):**
  - 바뀐 최상위 정의는 `_d08_order` 하나다(docstring을 빼도 같다). 더하거나 지운 정의는 0이다.
  - 파일 전체의 `assert` 234개가 같은 순서·같은 dump다.
  - `_d08_order_facts`는 AST가 같다(주석만 바뀜).
  - `_d08_order` 안의 문 변경은 모두 **더한 것**이다.
    - docstring 문단 하나
    - `events`에 `"fenced"`
    - `add`의 `if sid == "capture": events["fenced"].set()`
    - `mark`의 `waited`·조건부 `wait`·`waited_for_fence` 기록
  - 텍스트 diff는 +20/−1이다(−1은 `_d08_order_facts`의 주석 한 줄).
- **단언의 뜻(S3-1로 이어짐):** 글자로는 그대로지만, fence-first의 두 단언 가운데 하나는 이제 하네스가 일부를 보장한다. §2 S3-1에 적는다.

### 1.4 R1의 다른 변경이 섞이지 않았는가

- p8 `edit_isolation.py`의 PB-R1P-03 세 편집(`fenced` 사건, capture fence에서 세움, writer가 아닌 marking의 대기)만 들어왔다.
- R1 표지는 후보와 BASE에서 같다: `health_writer` 0 / 0, `_health_thread` 0 / 0, `"health"` 3 / 3(기존 문자열).
- 조건은 p8 판의 `who() != health_writer`가 아니라 `who() != "writer"`다. c8b9833에서는 writer가 건강 writer이므로 맞다.
- **p8 판과 다른 점 하나:** 사건을 세우는 자리(fence 행 기록 뒤). 보고 §1에 적혀 있다.

### 1.5 제품 bytes 0

- 후보 폴더는 시험·문서 2파일뿐이다.
- pB 실행 기록의 제품 `library.py`는 `c8b9833` 판 `b1bb00cc`(20 실행)와 r4 판 `85ba5ef2`(`p4-*` 11 실행)다.
- 내 실행 tree의 제품은 `c8b9833` blob + r4 `library.py`다(`summary.json`의 `files_sha256_16`).

### 1.6 사례 문서

- 후보 g08은 `c8b9833` 판 bytes로 시작하고, 4,886 B를 덧붙였다(`\n## §20 CI-TIMING-05-FIX`로 시작).
- r4 g08(`3ba312ed`)도 `c8b9833` 판 bytes로 시작한다. 그 위에 같은 tail을 얹은 합성은 `3383dc023538f619`, CR 0이다.
  - pB `r4-base-check.md`의 값과 같다.
  - 절 순서는 `### 19.6 r4` → `## §20`이다.
- §20 본문의 결과표·근거는 보고·실행 기록과 맞다.

### 1.7 diff·lint

- `candidate.diff` `50aebffc…`는 새 archive에 `git apply`(autocrlf 끔)로 왕복해 2/2가 같다.
- ruff check·format(후보 시험)을 통과했다.

## 2. 열린 지적

### S3-1: 사건 고정 뒤 "남는 제품 사실"의 서술이 넓다

- **보고 §1과 §20.1의 서술:** "writer 자신의 marking은 기다리지 않는다. 그 행의 'fence를 봤다'와 모든 행의 'commit하지 않았다'는 여전히 제품 사실이다"
- **관측:**
  - fence-first의 marking 행은 실행마다 1행 또는 2행이다.
    - pB 기록 73건: 2행 51, 1행 22
    - 내 `observe`: 대부분 1행
  - 2행일 때 두 번째는 **writer 자신의** marking이다(v2 기록 3건: 후보 `v2-c-sf-1·2`, BASE `v2-b-sf-1`의 `('writer', 1, None, StateConflict …)`).
  - 1행인 실행에서 그 행은 sealer다(sealer 행 1개 = 전체 행 1개, `c-obs-1·2·4·5`, `c-sm-*`, `b-obs-*`).
  - 그런 실행에서는 `all(row["fence_at_entry"] > 0 …)`가 하네스가 보장한 값만 본다. 확인하는 제품 사실이 없다.
  - **모든** marking 행의 거절 사유는 `SESSION_OPERATION_IN_PROGRESS`였다. 범위는 후보, BASE 통과, BASE 실패, CI 실패 로그 둘 모두다.
    - fence가 없던(fence 0) marking도 같은 사유로 거절됐다.
    - 그래서 `all(row["outcome"] != "returned" …)`와 공개 하위 실행의 손 값 RECORDING/1은 제품 사실이다. 다만 **fence 때문에** 거절됐다는 증거는 아니다.
  - docstring의 "the product publishes the fence before any marking, every marking is refused"와 "a fence that precedes `_mark_interrupted` makes its strict transition wait …"는 이 실행들에서 관측된 거절 기제와 다르다.
- **영향:**
  - 판정 (가)가 받아들인 대가다. sealer의 "fence가 먼저"는 이제 강제되므로 확인 대상이 아니다.
  - 그러나 보고와 문서는 무엇이 강제이고 무엇이 제품 증거인지를 실제보다 넓게 적었다.
  - 이 단위가 단언을 약하게 만들지는 않았다. 거절 사유의 문제는 이 단위 전부터 있었다.
- **권고(둘 중 하나, 시험 동작은 그대로 둬도 된다):**
  - (a) §20.1과 docstring에 남는 것을 정확히 적는다.
    - 제품 증거: writer가 `_health_authority`로 첫 capture fence를 게시한다(`marks_before == 0`). writer 자신의 marking이 있으면 그 행은 fence를 본다. 어느 marking도 commit하지 않는다(관측된 사유는 `SESSION_OPERATION_IN_PROGRESS`).
    - 강제: writer가 아닌 marking의 "fence 뒤"
  - (b) 거절이 fence 때문임을 보이려면 그 사유(code)를 기록하거나 단언한다. 이는 D08 소유 단위(DEF-G15-R1)의 몫으로 넘겨도 된다.

## 3. 기록(심각도 없음)

- **R-1(실행 기준):** 보고 본문의 실행은 `c8b9833` 단독 tree였다. 새 기준(+ r4) 확인은 보고 뒤의 `r4-base-check.md`가 했다. 내 실행은 모두 새 기준(`c8b9833` + r4)이다.
- **R-2(MP8):**
  - pB는 p8 판(사건을 `real_add` 직후)에서 `marks_before == 0`이 경주할 수 있다고 적었다.
  - 내 MP8 3회에서는 재현되지 않았다. 판독상 창이 아주 좁다. 깨어난 sealer는 `real_mark`(DB 전이)를 마친 뒤 `finally`에서야 행을 적고, 그동안 writer는 fence 행을 이미 적는다.
  - 후보의 자리(행 기록 뒤)는 그 창까지 닫는 무해한 강화다.
- **R-3(대기 대상):** writer가 아닌 **모든** thread(`"other"` 포함)가 기다린다.
  - 지금 fence-first에서 `taken` 전에 marking하는 다른 thread는 없다(판독).
  - 앞으로 그런 경로가 생기면 writer가 `taken`을 기다리는 동안 교착이 된다. 15 s 뒤 크게 실패한다.
- **R-4(측정):** 실제 CI에서 sealer가 기다린 빈도와 시간은 재지 않았다(pB와 같음). 이 PC의 `observe`에서는 5회 중 1회 기다렸다.

## 4. 운영

- **쓰기:**
  - `build/ci-timing-05-fix/review-p9-r1/` 안에만 썼다: 이 보고, `check.json`, `tools/`(run, check, p9_d08_probe, light.sh), `mutants/` 2, `runs/`
  - C: TEMP(`rcy-p9-ctf5-*`)는 실행마다 지웠고 남은 것은 0이다.
  - pB 산출, p8 작업물, G-P08b r4 후보는 읽기만 했다.
- **가벼운 실행만 했다:** D08 한 행이나 한 모듈씩, 한 번에 하나, 변이 2개.
- **probe 판:**
  - `runs/v2-*`는 모든 marking 행을 더 기록한 판 `4a8593fe…`로 돌렸다. 그 앞 판은 행 수만 기록했다.
  - v2 실행 5개 가운데 셋이 처음에 시작 직전 commit 5.5 GB로 조건에 못 미쳐 runner가 거부했다.
    - 회복(6.75 GB) 뒤 BASE `v2-b-sf-1`은 돌렸다.
    - observe 둘은 다시 5.78 GB로 거부돼 돌리지 않았고, 빈 폴더는 지웠다.
    - 1행 실행의 행이 sealer라는 사실은 v1 기록(sealer 1행 = 전체 1행)으로 이미 확정이라, 판정에 빠진 것은 없다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0
