# U2-FOLLOWUP-S3 U24 정체 행 보강과 journal_meta 주석 검토

이 문서는 비작성자 검토 하나를 바이트 그대로 싣는다(원문 LF). 실린 검토 `build/u2-followup-s3/review-p9-r1/report.md`는 검토자 rcy-claude-p9가 직접 쓴 파일이고, root가 저장한 사본이 아니다('root 저장 메모'가 없다). 실린 bytes는 판정 `build/u2-followup-s3/decisions-r1.json`이 입력으로 적은 sha(`113140fa118717bc`)와 같고, 판정 뒤에 고치지 않았다. 근거로 인용하는 재확인 둘(`build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/report.md`, `build/g04-f3-hold-u2-implementation/fix-r25/review-root-r1/report.md`)은 root가 하위 검토자·재검토자의 반환 전문을 저장한 사본이라 첫머리에 그 메모가 있다. 이 문서는 그 둘과 작성자 보고 `build/u2-followup-s3/report.md`를 싣지 않고 아래 증거 목록에 sha로만 적는다.

결정 R27(`build/g04-f3-hold-u2-scope/decision-r27.json`)은 FIX-R24 재확인 R1(`27c3dd08…`)의 S3 둘을 공개 비차단 후속 결함으로 남겼다. S3-2 DEF-U2-U24MC-SENSITIVITY는 다음 `test_append_fencing.py` 변경 때 `max(seconds) >= 5.0`(또는 정체 시작 직후 submit)을 단언하게 했다. 사례 문서 §19는 U24-M·C의 `any(seconds >= 4.0)` 단언의 실측 여유가 0.36초라고 적었다. S3-3 DEF-U2-PR12-ROWS는 검토자 probe PR-1(거래 중 root 정체)·PR-2(gate 정체)를 이후 단위에서 행으로 채택하게 했다. 결정 R32 O7(`build/g04-f3-hold-u2-scope/decision-r32.json`)은 R25 gate tree와 공개 시험 bytes를 같게 두려고 `test_deletion_history_races.py`의 'directory and its entries' 주석을 후속 단위로 미뤘다(DEF-U2-DHR-COMMENT). 이 단위는 시험 두 파일만 바꾼다. 제품 bytes는 0이다.

작성은 rcy-claude-pb다(root 배정 r225). U24-M·C의 helper `u24_precommit`은 block 0 등록 뒤 coordinator의 `request`를 감싸, 첫 `kind == "capture"` 요청에서 Event를 세운다. `u24_slow_commit`의 새 선택 인자 `pin`이 그 Event다. 정체하는 관리 COMMIT은 `began` 뒤 그것을 최대 10 s 기다린 다음 5.5 s 잔다. 그래서 정체가 capture registration의 D 요청 직후에 시작하고, writer·sealer 지연이 D 대기를 줄이지 않는다. 옛 판은 정체가 COMMIT 시작과 함께 시작했다. 그래서 0.1 s 뒤 submit한 block 1의 D 대기가 5.5 s에서 그 0.1 s와 writer·sealer 지연을 뺀 값이었다. 단언은 전제 `requested.is_set()`, `max(seconds) >= 5.0`(옛 `any(seconds >= 4.0)`를 함의), `REGISTRATION_ADMISSION_WAIT point=D outcome=acquired` warning이다. warning 단언은 옛 판에서 대기가 5.0 s 이상일 때만 했고, 지금은 조건이 없다. 감싸기는 `finally`에서 되돌린다. `pin` 기본값 None은 옛 동작이라 U24-L은 그대로다.

새 시험 `test_capture_admission_stall_points`(id `G04-HU2-U24-SR`·`-SG`, helper `u24_stall`)는 검토자 probe PR-1·PR-2(`fix-r24/review-root-r1/tools/test_review_r24_probe.py`)를 행으로 옮긴다. `_ADMISSION_LIMIT` 0.4 s, `_PUBLICATION_ROOT_SLICE` 0.1 s에서 U24-SR은 첫 capture registration의 catalog SELECT 지점에서 다른 thread가 root를 1.5 s 쥐어 거래 중 root 재획득을 정체시킨다. U24-SG는 capture 요청 때 gate dict 잠금을 1.5 s 쥔다. 두 행은 다음을 단언한다. 원인 사슬에 `StateConflict("REGISTRATION_ADMISSION_STALLED")`가 있고 `sqlite3.OperationalError`가 없다. fence가 없고, 보유 thread가 끝나고, coordinator가 비어 있다. 고리 마지막은 (admission, root|gate, stalled)이고, warning은 정확히 1줄이며 정규식에 맞는다. catalog 행은 0이고, 회복은 `(adopted, recovered, quarantined) == (1, 1, 0)`이며 `INVALID_` warning이 없다. SR은 정체 지점이 거래 안이라는 전제(`events["in_transaction"] is True`)도 단언한다. 그 값은 `u24_jump_rig`의 `fire()`가 기록하며, 기존 행은 읽지 않는다. 회복의 (1, 1, 0)과 거래 안 전제는 probe(`adopted + recovered >= 1`)보다 엄격하다(p9 검토 §1.2). `test_deletion_history_races.py`는 `HISTORY_EXACT` 위 주석의 'deletion-journal entries'를 'the deletion-journal directory and its entries (DEF-U2-DHR-COMMENT: the filter counts the directory too)'로 바꿨다(+2/−1). 파일 AST가 같다.

결과(작성자, 이 PC, 실행 tree는 `git archive c8b9833` 위에 G-P08b r4 파일 셋과 후보를 얹은 것, 한 번에 하나). r4 파일은 `library.py` `85ba5ef2…`, `test_health_deferral_resolution.py` `c3e3230d…`이고, `test_append_fencing.py`는 BASE 실행에서만 r4 판이다. 봉인 전 관측에서 BASE(r4 시험)의 U24-M D 대기는 평소 5.362 s, sealer의 `ChunkWriter.seal`을 0.6 s 늦춘 느린 host 모형에서 4.772 s였다. 느린 모형에서 BASE U24-M·C는 D 대기 4.763·4.762 s로 통과했다. capture 대기 상한을 5 s로 둔 변이 MU-5S(`_ADMISSION_LIMIT` 60 → 5.0, FIX-R23처럼)는 BASE에서 평소에는 죽었지만 느린 모형에서는 살았다(4.758·4.756 s). 후보의 D 대기는 평소 5.512·5.501 s, 느린 모형 5.503·5.502 s이고, MU-5S는 두 모형 모두 U24-M·C를 죽였다. U24 9행은 LF 3회·CRLF 1회 모두 9 passed다. `test_append_fencing.py`는 185/185, `test_deletion_history_races.py`는 100/100이다(각각 LF·CRLF). 변이 MS-RT(`_acquire_sql_root` capture 갈래 끔)는 U24-SR·O·R을, MS-GT(`_sql_gate` capture 갈래 끔)와 MS-POINT(gate 기록 point를 root로)는 U24-SG·G를, MS-FENCE(예외면 늘 fence)는 U24-SR을 죽였다. 봉인 §5는 MS-FENCE가 SG도 죽인다고 예상했다. 그러나 gate 정체는 fence 갈래 앞이라 SG는 살았다(봉인 뒤 관측 P-1.1). 이 생성기는 변이 다섯을 r4 `library.py`에 적용해 실행 기록의 변이 파일 sha를 다시 얻었다. ruff check·format은 두 파일에서 통과했다.

이 생성기가 부모 blob과 후보를 작성자 `tools/static_check.py`의 정의로 AST 비교했고, 결과가 `static-check.json`과 같다. `test_append_fencing.py`의 최상위 정의 가운데 바뀐 것은 `u24_jump_rig`·`u24_precommit`·`u24_slow_commit`이다. 더한 것은 `STALLED`·`U24_STALL_CASES`·`test_capture_admission_stall_points`·`u24_stall`이고, 지운 것은 0, 같은 것은 39이다. 단언은 187 → 200개다. 차이는 `requested.is_set()` 삽입 1, `any(... >= 4.0)` → `longest >= 5.0` 교체 1, 새 행의 12개 삽입뿐이다. 나머지 186개는 순서와 글자가 같다(p9 `check.json`과 같음). `test_deletion_history_races.py`는 파일 AST 전체가 같다.

비작성자 검토 r1(rcy-claude-p9, root 배정 r232)은 ACCEPTABLE, OPEN S0 0 / S1 0 / S2 0 / S3 0이다. p9는 pB와 다른 느린 host 모형(`Library.register_chunk` 진입 +1.0 s, `tools/p9_slow_register.py`)에서 후보 D 대기 5.503·5.501 s, BASE 4.374·4.365 s를 얻었다. MU-5S와 p9의 변이 MX-WARN-ACQ(5 s 이상 acquired warning 제거)를 후보는 죽이고 BASE는 놓쳤다. p9의 변이 MX-WARN-STALL(짧은 stalled에 warning 없음)은 SR·SG를 모두 죽였다. p9는 U24 9행 LF·CRLF, SR·SG 3회 반복, `test_append_fencing.py` LF 185/185를 재현했다. 기록 넷은 심각도가 없다. R-1은 SG의 fence 단언을 판별하는 변이가 없다는 것, R-2는 사건 고정이 내부 API(`coordinator.request`, `result.kind`)에 기댄다는 것이다. R-3은 공개 순서(fencing의 부모가 G-P08b r4), R-4는 실제 CI의 D 대기 분포를 재지 않았다는 것이다. 판정 `decisions-r1.json`은 이 검토를 받고 세 후속을 이 단위로 닫았으며, DEF-FINALIZE-RECEIPT(`b14bf09a`) 뒤에 공개하게 했다.

- 부모 대조: 부모 `b14bf09`는 DEF-FINALIZE-RECEIPT 공개 commit이고, `c8b9833` 뒤 부모까지 commit 9개(`9793644`, `bb1192a`, `97a584f`, `28fd955`, `4bac3b4`, `600d831`, `5a18f79`, `5f90435`, `b14bf09`)가 있다. `test_append_fencing.py`의 부모 blob `f469e3535e`(LF SHA256 `eae2fddc…`)은 G-P08b r4 공개 commit `28fd955`의 blob이고, r4 후보 `build/g-p08b/r4/candidate/tests/integration/test_append_fencing.py`와 bytes가 같다. `28fd955` 뒤로 이 파일을 바꾼 commit은 없다. `test_deletion_history_races.py`의 부모 blob `0cb336acb2`(LF SHA256 `f2a4c132…`)은 `7795855`·`c8b9833`의 blob과 같고, `7795855` 뒤로 이 파일을 바꾼 commit은 없다. 두 base는 작성자 보고 §0, `static-check.json`, p9 검토 §0의 값과 같다. `candidate.diff`(`c0c1ac54`)는 부모 blob 둘 위에 그대로 적용되어 후보 두 파일을 낸다. 부모 대비 줄 수는 `tests/integration/test_append_fencing.py` +97/−7, `tests/integration/test_deletion_history_races.py` +2/−1(합 +99/−8)다. 사례 문서는 +134/−0(부모 bytes 뒤 순수 추가)이고, 이 검토 문서는 부모에 없는 새 파일이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. 이 commit에는 제품 경로가 없다.
- 실행 tree와 부모의 차이: 작성자와 p9의 실행은 모두 `c8b9833` + G-P08b r4 파일 위였다. 두 r4 파일(`library.py`, `test_health_deferral_resolution.py`)은 `28fd955`의 blob과 bytes가 같다. 부모에는 그 위에 `c8b9833`과 `28fd955` 사이의 commit 셋과 `28fd955` 뒤 commit 5개가 더 있다. 그 가운데 `28fd955` 뒤로 `library.py`를 바꾼 것은 DEF-FINALIZE-RECEIPT(`b14bf09`)뿐이다. 그 변경 줄은 관리 작업의 수신증 갱신(`MANAGEMENT_RENEW_MARGIN_NS`, `_renewed_capture_health`)이고, capture admission의 이름(`_ADMISSION_LIMIT`, `_admission_wait`, `_PUBLICATION_ROOT_SLICE`, `_sql_gate`, `_acquire_sql_root`, `_sql_fenced`, `coordinator`, `_publication_waits`, `REGISTRATION_ADMISSION_WAIT`, `_sql_owner`)을 담은 줄이 없다. 작성자 변이 다섯과 p9 변이 셋의 바꿀 글자는 부모 `library.py`에도 각각 한 번씩 있다. TEST-QT-LIFETIME-01의 새 `tests/conftest.py`(`5a18f79`)는 Qt 모듈의 시험에만 작동한다. 부모 conftest의 판별 함수만 떼어 정적으로 평가하면 두 후보 파일은 Qt 모듈이 아니다. 이것은 정적 확인이고 실행이 아니다. 부모의 정확한 tree 위 실행은 없으며, 이 commit의 CI가 처음이다.
- 사례 문서: `docs/testing/g04-unfinished-session-cases.md`에 §21을 덧붙였다. 이 문서의 §19(G04-F3-HOLD U2)가 U2의 행을 적은 절이다. 그 'FIX-R23~R24와 비작성자 검토' 소절이 U24 행과 이 단위가 닫는 두 후속 결함을 적었고, 'FIX-R25 결과와 비작성자 재확인' 소절이 `journal_meta`(디렉터리와 그 항목)를 적었다. 부모의 `docs/testing` 가운데 'U24'나 'DEF-U2-'를 담은 문서는 이것 하나다. 부모의 DEF-FINALIZE-RECEIPT도 같은 문서 끝에 §20을 순수 추가로 덧붙였다. §21은 작성자의 봉인 경우의 수와 봉인 뒤 관측 P-1을 바이트 그대로 잇고, 짧은 머리말과 각 원문 앞의 `### … 원문` 제목만 더했다. 검토자는 이렇게 이은 절이 아니라 원본 파일을 보았다. §19의 후속 기록 문장과 '현재 상태와 남은 게이트' 소절은 이력이라 고치지 않았다. 판정 `decision-stack-r1.json`은 같은 사례 문서에 덧붙이는 단위가 공개 생성기에서 각자의 부모 bytes 위 순수 추가로 합쳐진다고 정했다.
- 공개 순서와 배정표: 판정 `decisions-r1.json`은 이 단위를 DEF-FINALIZE-RECEIPT(부모 `b14bf09a`) 뒤에 공개하게 했다. p9 검토 R-3은 fencing의 부모가 G-P08b r4라 그 위에 그대로 얹힌다고 적었다. 배정표 `docs/collaboration/assignments.md` 49~51행(DEF-U2-U24MC-SENSITIVITY, DEF-U2-PR12-ROWS, DEF-U2-DHR-COMMENT)은 부모에서 모두 RECORDED_FOLLOWUP_S3이다. 이 commit은 그 행을 고치지 않는다. 판정대로 뒤의 root 기록 commit이 고친다.
- 검토자와 작성자: 실린 검토의 검토자 rcy-claude-p9는 이 단위의 작성자가 아니고, 작성자 rcy-claude-pb는 이 판을 검토하지 않았다. 모두 Claude이므로 D06 예외다.
- 미검증: 실제 CI의 D 대기 분포(사건 고정으로 하한이 약 5.5 s라는 판독뿐), 부모의 정확한 tree, Python 3.11, 로컬 전체 suite. 로컬 실행은 두 runner 모두 저장소 `.venv`의 interpreter(지금 Python 3.13.1)로 돌았다. p9는 `test_deletion_history_races.py` 모듈을 다시 돌리지 않았다(AST 같음, 작성자 LF·CRLF 100/100). SG의 fence 단언은 이 단위의 변이로 판별되지 않는다(P-1.1, p9 R-1). 사건 고정은 내부 API(`coordinator.request`, `result.kind == "capture"`)에 기댄다. 이름이 바뀌면 `requested`가 서지 않아 행이 크게 실패한다(p9 R-2). Windows 실장비 검증은 하지 않았다.

- 비작성자 검토 r1(rcy-claude-p9, root 배정 r232, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/u2-followup-s3/review-p9-r1/report.md` SHA256 `113140fa118717bc7300d5d1fe52aee43db254b83e166175796179407c0f6bb7`.
- 작성자 증거와 판정: `build/u2-followup-s3/report.md` `f10110b21e4c3e1ff68ddd51c1ade3e8a544a58ebc6b69d935421a29d37b62ed`, `build/u2-followup-s3/case-space.md` `0843a1837a40f8bf05b67f605629013003f709f778056b994cada17e1e5c7193`, `build/u2-followup-s3/case-space-seal.txt` `9c43bab63caa85b37d5adf84d53585f2aa72dadee8baba2ad01830e8ef5e3e77`, `build/u2-followup-s3/case-space-post-1.md` `f2805e50766c13dc05f93cf53f9bf6b288d86cf4c4d82dabee571edb23b614d5`, `build/u2-followup-s3/static-check.json` `089c6503648bf69e2f26602703e2e89f26bbc39ae44b6cd5119fe677694fc315`, `build/u2-followup-s3/candidate.diff` `c0c1ac549018d0d324728521d29062d476e9132395d99b6d32eed220c01c95ab`, `build/u2-followup-s3/tools/make_candidate.py` `59aca70d5b37d076d5cdff5661060bea67161c6dae42c4ea3591327a15c16455`, `build/u2-followup-s3/tools/run.py` `fe631de43d60d4697be8bb45bd941d65e34f8631c43ca579865552bf25d95644`, `build/u2-followup-s3/tools/static_check.py` `c65c02609179b2e474f20733f271e83909aef223cc22ca5cdabbd0af7776e528`, `build/u2-followup-s3/tools/mutants.json` `b911e481656eb26f5d878f9f7c73f0727e8f4b115396863c95f9c308da763a7d`, `build/u2-followup-s3/probe/u2fs3_slow_seal.py` `386207016484289b0673eecc875884d63b883840704ad8d37ae2ce16c072f41b`, `build/u2-followup-s3/probe/test_u2fs3_observe.py` `1cd4016febafb6d94014c7f22e409ac4bb9ea72e9d67c585bcbe0dcfc5cec43d`, `build/u2-followup-s3/review-p9-r1/check.json` `67df3519ef7b203bdae70636a873bf2402df915898f8b397283226c54c74e661`, `build/u2-followup-s3/review-p9-r1/light.log` `7fa9272cea7c82a3c3cca292967ff30b16cde32aecf2532e4161f409130effec`, `build/u2-followup-s3/review-p9-r1/tools/run.py` `2c5c905c6c6481d6b5f3d0a8803b33a0f89e17bf670aaea2aa27811e7e69c34f`, `build/u2-followup-s3/review-p9-r1/tools/check.py` `97a40192384a62dc8c0ab7b952bcdc7ba517ca3db2d8c8f5810004b668dbc74e`, `build/u2-followup-s3/review-p9-r1/tools/p9_slow_register.py` `bb985cf093197160e2b1f034ed07a433f84d4b5f4b0c29e114e8a1e46547539a`, `build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/report.md` `27c3dd0839f4998955d1099a7b21ba40814cd494f50c8957cf60d478d1f557db`, `build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/tools/test_review_r24_probe.py` `ab041ab47620fc32d0a5c1456cfbedf8b30c673cc692234dafffc263fce3706b`, `build/g04-f3-hold-u2-implementation/fix-r25/review-root-r1/report.md` `75e2655fd23374252a9fa21018570263102b3eff93052b8553dacde09a3db132`, `build/g-p08b/r4/candidate/tests/integration/test_append_fencing.py` `eae2fddca30110f39024cfbca01cf637076c8103b7fe68cec3121d89e7971ff0`, `build/g04-f3-hold-u2-scope/decision-r27.json` `53d10107166b9434363e8704021164521fa65f0f398187c071669ed94cc7bed7`, `build/g04-f3-hold-u2-scope/decision-r32.json` `809222fb1c80ba7fe98a40f0bfa73b4c883a6e25cb029203babef233c0b759cb`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/u2-followup-s3/decisions-r1.json` `57b45eb0bef008c206d37919506337ab10318a0179c4b9e436885f7bebbebe3e`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_append_fencing.py `ea1f96f2b1bef70f2bc4202c1e6c0aba5ad2aef1bad5957e3fbbb8fc4c2b17d7`
  - tests/integration/test_deletion_history_races.py `4ecd8428fd40bda30a2bbc7017b0ecf50e3e9371f159e11ecb8deb9e7df49c91`
  - docs/testing/g04-unfinished-session-cases.md `e3a37ef7394ca1d0d151e6c9a132d80ebc5a064ba85301f8d8e9d3598ee61ca4`

## 비작성자 검토 r1(rcy-claude-p9, root 배정 r232, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — U2-FOLLOWUP-S3 비작성자 검토 r1(rcy-claude-p9, root 배정 r232). 작성은 rcy-claude-pb이고, 이 검토는 최종 승인이 아니다.
- **DEF-U2-U24MC-SENSITIVITY:** 판정 r27 S3-2대로 닫혔다.
  - 정체를 capture D 요청 사건에 묶었고, `max(seconds) >= 5.0`와 조건 없는 warning을 단언한다.
  - 내 느린 host 모형은 pB와 다른 자리(등록 진입 +1.0 s)에 넣었다. 그 모형에서 후보 D 대기는 5.50 s, BASE는 4.37 s다.
  - capture 예산 5 s 변이(MU-5S)와 acquired warning 제거 변이(MX-WARN-ACQ)를 후보는 죽이고 BASE는 놓친다.
- **DEF-U2-PR12-ROWS:** 판정 r27 S3-3대로 닫혔다.
  - 검토자 probe PR-1·PR-2의 단언 12개가 모두 새 행 U24-SR·SG로 옮겨졌다. 회복 (1, 1, 0)과 "거래 안" 전제는 더 엄격하다.
  - pB 변이 넷과 내 변이 MX-WARN-STALL이 새 행을 죽인다.
  - SR·SG를 3회 반복해 모두 통과했다.
- **DEF-U2-DHR-COMMENT:** 판정 r32 O7대로 닫혔다. 주석 두 줄만 바뀌었고 파일 AST가 같다.
- **기존 단언과 bytes:**
  - 기존 단언 187개 가운데 186개가 순서·글자까지 같다. 하나는 `any(>= 4.0)` → `longest >= 5.0`(함의, 더 엄격)이다.
  - 제품 bytes는 0이다.
  - 내 재현: U24 9행 LF·CRLF, fencing 모듈 185/185
- **공개 사슬과 겹침:**
  - 두 파일은 공개 사슬 꼭대기(600d831c)의 판과 이 단위의 부모가 같다. fencing은 G-P08b r4 `eae2fddc`, races는 `c8b9833` 판이다.
  - 대기 단위 넷과 파일 겹침은 0이다.

# U2-FOLLOWUP-S3 비작성자 검토(p9)

## 0. 입력(bytes 확인, `check.json` `67df3519…`)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 보고 `report.md` | `f10110b21e4c3e1f` | 배정값과 같음 |
| 판정 r27 / r32 | `53d10107…` / `809222fb…` | 읽음 |
| 근거 재확인 fix-r24 R1 / fix-r25 R1 | `27c3dd08…`(§4 S3-2·S3-3, §5) / `75e2655f…`(S3-2) | 읽음 |
| 검토자 probe `test_review_r24_probe.py` | `ab041ab4…` | 보고 인용과 같음 |
| 경우의 수 `case-space.md` / 봉인 기록 | `0843a183…` / 기록이 이 hash를 담는다(11:42:23Z, 후보 0) | 봉인 뒤 관측 `case-space-post-1.md` `f2805e50…`(P-1.1 MS-FENCE, P-1.2 `STALLED`) |
| 부모 | fencing `eae2fddc`(G-P08b r4 후보 = 사슬 28fd955 판 = 사슬 꼭대기 600d831c 판), races `f2a4c132`(`c8b9833` = 사슬 꼭대기 판) | 같음 |
| 후보 | fencing `ea1f96f2`, races `4ecd8428` | CR 0. 후보 폴더는 이 2파일뿐이다(제품 0) |
| `candidate.diff` | `c0c1ac54…` | 부모 tree(`c8b9833` tests + r4 fencing)에 `git -c core.autocrlf=false apply`로 왕복해 2/2 같음 |

## 1. 확인 항목

### 1.1 DEF-U2-U24MC-SENSITIVITY(판정 r27 S3-2: "`max(seconds) >= 5.0`, 또는 정체 시작 직후 submit")

- **바뀐 것(diff 판독):**
  - `u24_slow_commit(..., pin=None)`: `pin`이 있으면 정체하는 COMMIT이 `began` 뒤 `pin.wait(10)`을 하고 나서 5.5 s 잔다.
  - `u24_precommit`: block 0 뒤 `coordinator.request`를 감싸, 첫 `kind == "capture"` 요청에서 `pin`을 세운다.
    - 단언은 `requested.is_set()`, `max >= 5.0`, `REGISTRATION_ADMISSION_WAIT point=D outcome=acquired`(조건 없음)다.
    - 감싸기는 `finally`에서 되돌린다.
- **판별력(내 재현, 느린 host 모형):** 모형은 `tools/p9_slow_register.py`다.
  - pB의 모형은 `ChunkWriter.seal` +0.6 s였다.
  - 내 모형은 `Library.register_chunk` 진입을 +1.0 s 늦춘다. capture registration이 D 요청에 늦게 닿는 다른 자리다.

  | 실행(`runs/`) | 후보 | BASE(r4 시험) |
  | --- | --- | --- |
  | `mc-*-slow`(D 대기 기록) | 2 passed, D 대기 library **5.503**·content **5.501** s | 2 passed, D 대기 **4.374**·**4.365** s(옛 5 s 예산 아래) |
  | `mc-*-slow-MU5S`(`_ADMISSION_LIMIT` 60 → 5.0, R23처럼) | **2 failed**(block 2의 `submit`이 False: 녹음이 멈춤) | **2 passed(생존)**, D 대기 4.378·4.367 s |
  | `mc-*-slow-WACQ`(내 변이: acquired 5 s 이상 warning 제거) | **2 failed**(조건 없는 warning 단언) | **2 passed(생존)**, 옛 단언이 "≥ 5.0일 때만"이라 건너뜀 |

  - 정체를 사건에 묶었으므로 D 대기는 host 지연과 상관없이 약 5.5 s다(pB 모형과 내 모형 모두). 그래서 `max >= 5.0`이 느린 host에서 간헐적으로 실패하지 않는다.
  - 두 변이 모두 BASE는 놓치고 후보는 잡는다. 재확인 R1 §4 S3-2가 말한 "판별력을 잃은 채 조용히 PASS"가 닫혔다.
- **oracle 독립성:**
  - 5.0은 옛 capture 예산(판정 r27의 값)이다.
  - D 대기는 제품의 `_publication_waits` 기록이고, warning은 제품 log다.
  - 전제 `requested.is_set()`이 있어서, capture가 D를 요청하지 않는 회귀(사건 미발생)는 10 s 뒤 행 실패로 드러난다(판독).

### 1.2 DEF-U2-PR12-ROWS(판정 r27 S3-3: PR-1·PR-2를 행으로)

- **probe → 행 대조(`_stall_probe` 대 `u24_stall`, 판독):** PR-1·PR-2의 단언 12개가 모두 같은 식으로 옮겨졌다.
  - 원인 사슬에 `STALLED`가 있고 OperationalError가 없다.
  - fence 없음, 보유 thread 끝남, coordinator 빔
  - 고리 마지막 (admission, root|gate, stalled)
  - warning 정확히 1줄과 정규식
  - catalog 행 0
  - `quarantined == 0`, `INVALID_` 없음
- **더 엄격해진 둘:**
  - 회복: probe의 `adopted + recovered >= 1` 대신 손 literal `(adopted, recovered, quarantined) == (1, 1, 0)`
    - 두 트랙 block 0의 chunk 둘에서 하나는 정체된 등록의 게시 bundle이라 adopt되고, 하나는 sealer `failed` 뒤 abort되어 recover된다(봉인 §2, 판독).
  - SR 전제: `events["in_transaction"] is True`. 정체가 거래 안이라는 것이다(봉인 §0 관측).
- **변이:**

  | 변이 | SR | SG | 출처 |
  | --- | --- | --- | --- |
  | MS-RT(`_acquire_sql_root` capture 갈래 끔) | 죽음 | — | pB 기록 |
  | MS-GT(`_sql_gate` capture 갈래 끔) | — | 죽음 | pB 기록 |
  | MS-FENCE(예외면 늘 fence) | 죽음 | 생존(P-1.1: gate 정체는 fence 갈래 앞) | pB 기록 |
  | MS-POINT(gate 기록 point를 root로) | — | 죽음 | pB 기록 |
  | **MX-WARN-STALL**(내 변이: 짧은 stalled에 warning 없음) | **죽음** | **죽음** | `runs/srsg-cand-WSTALL`, `len(stalled) == 1`에서 0 |

- **안정성:** `srsg-rep-1~3` 3회 모두 2 passed다. (1, 1, 0)이 매번 성립했다.

### 1.3 DEF-U2-DHR-COMMENT(판정 r32 O7)

- 바뀐 줄은 `"-# deletion-journal entries. …"` → `"+# the deletion-journal directory and its entries (DEF-U2-DHR-COMMENT: the filter counts the directory too). …"` 둘(+2/−1)이다.
- 파일 AST가 같다. 문구는 재확인 R1 S3-2의 "디렉터리와 그 항목"과 맞다.

### 1.4 기존 단언 불변(AST, `tools/check.py`)

- **fencing:**
  - 바뀐 정의: `u24_jump_rig`·`u24_precommit`·`u24_slow_commit`
  - 더한 정의: `STALLED`·`U24_STALL_CASES`·`u24_stall`·`test_capture_admission_stall_points`
  - 지운 정의 0, 같은 정의 39
- **단언 목록(부모 187 → 후보 200):**
  - replace 1: `any(w["seconds"] >= 4.0 …)` → `longest >= 5.0`(함의, 더 엄격)
  - insert 1: `requested.is_set()`(전제)
  - insert 12: 새 행 `u24_stall`
  - 나머지 186개는 같은 순서·같은 글자다. warning 단언은 같은 글자로 남고, 감싸던 `if any(... >= 5.0)`만 빠졌다(더 엄격).
- **helper 단언:** `u24_slow_commit`·`u24_jump_rig`의 단언은 같다. 바뀐 것은 `pin` 인자와 `in_transaction` 기록뿐이고, 기존 행은 둘 다 쓰지 않는다.
- **races:** AST가 같다.

### 1.5 제품 bytes 0

- 후보는 시험 2파일뿐이다.
- 내 실행 tree의 제품은 `c8b9833` blob + r4 `library.py` `85ba5ef2`다(변이 실행 제외, `summary.json`).

## 2. 실행(이 PC, 가벼움, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB, 13회: RAM 11.4~11.7 GB, commit 7.0~7.4 GB)

| 실행(`runs/`) | 결과 |
| --- | --- |
| `u24-cand-lf` / `u24-cand-crlf`(`-k capture_admission`) | 9 / 9 passed(M·C·O·R·G·L·B·SR·SG) |
| `srsg-rep-1~3` | 2 passed ×3 |
| `mc-cand-slow` / `mc-base-slow` | 2 / 2 passed(D 대기 §1.1) |
| `mc-cand-slow-MU5S` / `mc-base-slow-MU5S` | 2 failed / 2 passed |
| `mc-cand-slow-WACQ` / `mc-base-slow-WACQ` | 2 failed / 2 passed |
| `srsg-cand-WSTALL` | 2 failed |
| `mod-fencing-lf` | **185 passed** |

- runner `tools/run.py` `2c5c905c…`
  - `git archive c8b9833`(blob 확인) 위에 r4 파일 3과 후보 2를 hash 단언 뒤 얹는다.
  - import 출처 단언, `-W error::ResourceWarning`
  - scratch는 실행마다 지웠고 남은 것은 0이다.
- 변이 3(`mutants/`, 실행 5회)은 L35의 10 초과가 아니다.
- races 모듈(100행)은 다시 돌리지 않았다. AST가 같고, pB 기록은 LF·CRLF 100/100이다.

## 3. 기록(심각도 없음)

- **R-1(SG의 fence 단언):** `"s" not in _sql_fenced`는 SG에서 참이지만, 판별하는 변이가 없다. pB P-1.1의 판독(gate 정체는 `_sql_section` fence 갈래 앞)과 맞다. SG는 MS-GT·MS-POINT·MX-WARN-STALL이 판별한다.
- **R-2(사건 고정의 의존):** `coordinator.request` 감싸기와 `result.kind == "capture"`는 내부 API다.
  - 이름이 바뀌면 `requested`가 서지 않아 행이 크게 실패한다(조용히 약해지지 않음).
  - 실패할 때는 mgmt COMMIT이 `pin.wait(10)` 동안 D를 더 쥔다(실패 경로에서만).
- **R-3(공개 순서):** fencing의 부모가 G-P08b r4(사슬 28fd955)다. 사슬 꼭대기 600d831c까지 두 파일이 바뀌지 않았으므로, 지금 사슬 위에 그대로 얹힌다.
- **R-4(실제 CI):** D 대기 분포는 재지 않았다(pB와 같음). 사건 고정이라 하한이 약 5.5 s다.

## 4. 운영

- **쓰기:** `build/u2-followup-s3/review-p9-r1/` 안에만 썼다: 이 보고, `check.json`, `tools/`, `mutants/`, `runs/`
  - pB 산출, G-P08b r4 후보, 검토자 probe는 읽기만 했다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0
- `git status --short`는 시작 때와 같다.
