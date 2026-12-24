# G-P08b 외부 SQLite 잠금으로 미룬 건강 checkpoint의 해소 검토

녹음 중 다른 연결이 SQLite 쓰기 잠금을 쥐면(예: 외부 `BEGIN EXCLUSIVE`) recorder의 try-only 건강 checkpoint 쓰기가 거부되어 미뤄지고, 세션 건강 기록에는 보수 marker(DEFERRED, `deferred_run_id`)가 남는다. 지금까지는 잠금이 풀린 뒤 정상 stop(FINALIZED)해도 이 연기가 해소되지 않았다. 그래서 영속 기록은 `has_unknown` True·트랙 미상으로 남고, 메모리의 정확한 누계는 쓰이지 않았다(G17R-03). 이 단위는 그 연기를 해소한다. `storage/library.py`의 새 `resolve_capture_health_deferral`은 쓰기 권위 구간 하나 안에서 전제를 확인한다. 전제는 영속 `deferred_run_id`가 없거나 이 run이고, 이 run 밖의 OPEN run이 없고, 메모리 연기 사실이 비었거나 이 run뿐인 것이다. 그 뒤 연기 키 넷을 빼고, `has_unknown`을 이 run이 처음 오염되기 직전 값(새 키 `deferred_prior`)과 이 run의 사실로 정한다. receipt를 넘기면 해소와 CLOSED를 한 transaction으로 쓴다. 메모리 연기 사실은 run 귀속 dict와 leaf 잠금(`_deferred_health_facts`·`_deferred_health_lock`)으로 바뀌고, 해소 쓰기의 모든 예외에서 잠정 제거를 되돌린다. `app/recording.py`는 연기 원인을 나눈다. 닫힌 허용 목록(`_HealthDeferred`, errorcode & 0xFF가 BUSY·LOCKED인 `sqlite3.OperationalError`)으로 실패한 쓰기 연기만 해소 대상이고, 관측 실패는 그 run이 끝날 때까지 해소하지 않는다. 해소 기회는 셋이다. B1은 소비자 checkpoint에서 try-only로 시도하고, 실패하면 1초 이상 쉰다. B2는 일시정지 run을 resume이나 PAUSED stop에서 해소와 CLOSED로 함께 쓴다. B3은 stop·pause drain에서 한 번 시도하고, 성공하면 marker 재시도와 control flush를 건너뛴다. marker 재시도는 version CAS를 쓰고, 거부되면 채택 읽기를 한다. 해소되지 않은 run은 stop 뒤 복구한 영속 결과가 미상이면 표시 전용 latch로 트랙 미상을 보인다(D-5). 녹음 불변식: B1·B2·B3의 모든 `Exception`은 분류한 뒤 삼킨다. 그래서 건강 기록의 실패·연기·해소가 녹음을 멈추지 않는다(계약 I1: PCM gate·sealer·capture 등록 대기는 바뀌지 않음). 건강 쓰기의 busy_timeout 0과 저장값 복원은 그대로이고, 행 B-H1·B-H2가 그것을 고정한다(G08R-13). 시험: 새 `test_health_deferral_resolution.py`(57행, 노드 58)는 실제 Library·RecordingService·SQLite를 쓴다. `test_append_fencing.py`는 외부 잠금 행 G17-R-01·02를 트랙별 정확 판정으로 바꾸고(G17R-05), `test_track_health.py`는 감싸기 세 곳의 서명만 바꾼다. `test_management_commit_isolation.py`는 coordinator 요청 목록이 비었는지 보는 검사 셋(I14 `health_case`, D01·D08이 쓰는 `proof_deadline_subtrace`, `registration_case`)에 같은 장치를 넣는다. 검사 동안 recorder 건강 기회를 멈추고 진행 중 연산이 끝나기를 기다린 뒤 보며, 실패하면 요청 snapshot(ordinal·kind·state·thread)을 남긴다. 사례는 g08 문서 §19와 g17 문서 §26에 덧붙인다.

이 문서는 비작성자 검토 네 개를 바이트 그대로 싣는다(네 원문 모두 LF). 첫째(R1)는 root가 저장한 사본이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·발견·요구는 반환 본문 그대로이며 대조 표는 요지만 옮겼다(원문 머리의 'root 저장 메모'). 나머지 셋(R2~R4)은 rcy-claude-pb가 직접 쓴 파일이다. 저장 뒤에는 어느 것도 고치지 않았다.

- 계약: 계약과 구현의 작성자는 rcy-claude-p8이다. 계약 r1~r3은 root 하위 검토자의 검토 R1(CHANGES_REQUESTED S2 2 / S3 8)과 재확인 R2·R3(RECHECK_PASS)을 거쳤고, 판정 r3(`434ff511`)이 r3을 구조 기준으로 받았다. 남은 P08bR3-01~08은 봉인에서 닫았다.
- 경우의 수 봉인: p8이 코드·시험보다 먼저 `build/g-p08b/case-space.md`를 봉인했다(`61115d6f…`, 2026-12-23T21:44:44Z). 구현 중 차이는 추록 AD-1~14(r1)와 AD-15~22(r2)에 있다. 행은 55 → 57(노드 58), 변이는 33 → 36이다.
- 구현: root 배정 r143(r1), r153(r2), r175(r3), r190·r192·r193(재정렬)이다.
- 구현 검토 R1(root가 띄운 하위 검토자, r1 대상): ACCEPTABLE S2 1 / S3 6이다. 예외 격리와 녹음 지속은 충족이고, lock order에 새 순환은 없다. S2 P08bI-01은 I14의 coordinator 비움 검사가 소비자 건강 연산과 겹치는 시험 oracle의 실제 경쟁이라는 것이다. BASE에도 있고 G-P08b가 노출을 키우며, 제품 경쟁은 아니다. 비작성자 재현은 새 모듈 56 passed였다. R1이 대상으로 적은 r1 보고 hash(`32f557bc…`)는 지금 파일(`4f512e51…`, §9 CRLF 덧붙임 포함)과 다르다.
- 판정 r4(`1621debf`): I14를 통합 전에 G-P08b 안에서 결정적으로 고친다((a) 검사 동안 건강 기회 정지 + (c) 실패 snapshot). isolation 시험을 파일 집합에 넣고, S3 여섯 건은 제안대로 고친다.
- 재확인 R2(rcy-claude-pb, r2 대상): ACCEPTABLE S3 1이다. P08bI-01~07이 닫혔고, I14 고정은 구조상 결정적이라고 판단했다(I14 20/20). PB-P08b-01은 같은 파일의 다른 coordinator 비움 검사 둘이 같은 경쟁에 노출돼 있다는 것이다. BASE 제품에서 D08이 1회 실패했다.
- 판정 r5(`4c89e1b0`): 그 두 검사에 같은 정지와 snapshot을 넣는다(r3).
- 재확인 R3(rcy-claude-pb, r3 대상): ACCEPTABLE S3 1이다. PB-P08b-01이 닫혔고, 제품 bytes는 r2와 같다. 재현은 D01 20/20, D01~D12 12/12, D08 49/50이고 coordinator 검사 실패는 0이다. 새 PB-P08b-02는 D08 fence-first 순서 사실 단언의 드문 실패다. 검토자는 U2 R17 하네스에 원래 있던 시간 경쟁으로 보았다(r3 귀속 아님).
- 판정 r6(`b66e551f`): r3을 받았다. PB-P08b-02는 CI-TIMING-OBS-05로 기록하고 G-P08b 공개 뒤 p8의 후속으로 둔다. 이 commit은 그것을 고치지 않으므로, D08 순서 단언은 CI에서 드물게 실패할 수 있다.
- 재정렬(작성자 p8, `build/g-p08b/r3-seq/`): 기준은 CI-TIMING-04-FIX commit `0c79d80`이다. STG `ebed3fb`가 바꾼 `library.py`는 3-way 병합(base `813f35b`, ours `0c79d80`, theirs r3)으로 충돌 0이다. g17 문서는 G-P08b 절 머리만 §24에서 §26으로 바꿔 덧붙였고(§24 G17-C-STAGE14, §25 CI-TIMING-04-FIX 뒤), g08 §19.1의 참조도 §26으로 고쳤다. 나머지 5파일은 r3 bytes 그대로다. 병합본 실행은 LF·CRLF 각 248 passed(새 모듈 58, isolation 27, STG 29, `test_append_durability_crash` 134)이고, ruff·format(272파일)·mypy(103 source files)는 통과다.
- 재정렬 확인 R4(rcy-claude-pb): ACCEPTABLE S3 0이다. 독립 `git merge-file`이 같은 bytes를 냈고, 두 변경이 줄 내용까지 보존됐으며 서로 다른 함수를 바꾼다. 문서 번호, 5파일 bytes, diff 왕복 8/8을 확인했다. 재현은 LF·CRLF 각 93 passed(STG 29, 새 모듈 58, CI-TIMING NS 6)다. NS-06은 병합 제품에서 B3 갈래로 돈다. 같은 검토자가 CRLF 결과 전 보고서판(`4cd1d45d`)에 쓴 이전 확인 `build/g-p08b/review-pb-r3seq/report.md`(ACCEPTABLE)는 싣지 않는다. R4가 그 bytes 검증을 최종 보고서판에 그대로 적용하고 CRLF를 더했기 때문이다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(r1~r3 BASE: U2 R25 gate `813f35b`): r1 BASE 제품 + 새 시험은 56 실패 / 2 통과(B-H1·B-H2)로 손 예상과 같다. r2 새 모듈은 LF·CRLF 58/58이다. 변이 36개(봉인 33 + MB31~33)는 모두 지정 행에서 죽었다(`r2/runs/mutants-verdicts.json`, 공개 `recording.py`·새 시험 bytes와 r3 `library.py`). 회귀는 LF 1,221·CRLF 651 passed(r2)와 바꾼 두 모듈 CRLF 566 passed(r1)다. I14 단독은 20/20이다. r3은 isolation LF·CRLF·BASE 각 27, D01·D08 각 20/20이다.
- 실행 범위: 변이는 지정 행만 돌렸다. 작성자·검토자 기록에 변이 × 새 모듈 전체 실행은 없다. 반복 통과(I14 20, D01·D08)는 통계적 증거가 아니고, 근거는 검사 창에 recorder 건강 연산이 없다는 구조다. 로컬 전체 suite·coverage는 돌리지 않았다(L35). 남은 게이트는 이 commit의 CI다.
- 부모 대조: 바꾸는 7파일의 부모 blob은 재정렬 기준 `0c79d80`의 blob과 같다(`recording.py` `7b5b783e54`, `library.py` `c1eb1a80db`(STG 판), `test_track_health.py` `d265d92002`, `test_append_fencing.py` `55fc2c8e4e`, isolation 시험 `d9bc2cfd9a`, g08 문서 `dbabdf1dab`, g17 문서 `877ae32874`). 새 시험은 부모에 없다. 부모는 `0c79d80` 뒤 1개 commit(`46ce863`)을 더 담고, 그 9경로는 이 단위 파일과 겹치지 않는다. 그래서 후보 8파일은 고치지 않고 부모 위에 얹힌다. 정확 tree 실행은 이 commit의 CI가 처음이다.
- 남는 위험: COMMIT 뒤 거부(A1c)는 세션 fence를 남기지만, 녹음과 건강 쓰기는 계속되고 stop 뒤 풀린다(U2의 기존 성질). P-4의 충돌은 seam으로 넣었다. DEF-G15-R1이 `_checkpoint_health`를 건강 thread로 옮길 때 B1도 함께 옮긴다.
- 미검증: 실제 desktop 흐름(판독과 seam), 실제 장치·느린 디스크·백신, 정확 tree CI.

- 구현 검토 R1(root 하위 검토자, r1 대상, ACCEPTABLE S2 1·S3 6): `build/g-p08b/review-root-r1/report.md` SHA256 `84a8e859a557bc64cda9d33f47699d20337c47cba25ed43d95d0d22adafcb972`.
- 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE S3 1): `build/g-p08b/review-pb-r2/report.md` SHA256 `697ee6c79f480b030c0b75db0c70f9116e5478105059f7effd6554eaf17ebe8c`.
- 재확인 R3(rcy-claude-pb, r3 대상, ACCEPTABLE S3 1): `build/g-p08b/review-pb-r3/report.md` SHA256 `7b95b512c837543917cf4e78fb217ed9d2b0ca3bb5153d1bc072bf5407f8ceb3`.
- 재정렬 확인 R4(rcy-claude-pb, `0c79d80` 재정렬 대상, ACCEPTABLE S3 0): `build/g-p08b/review-pb-r4/report.md` SHA256 `0b024c0baefdeb1f78b05a23e329e76a7a3fd77210140383653c940cf9cc6b25`.
- 작성자 증거와 판정: `build/g-p08b/report.md` `4f512e510bf16de7c8cf72f927c7643f89307e3cee53fcd90b88a7c36bf76799`, `build/g-p08b/r2/report.md` `f7fb582fc64f633637932549a6dc76807e128eff41fb77ec198c52329f3cac0b`, `build/g-p08b/r3/report.md` `9547300910351dd989be4bdd718c40d738790b4b762a63754619d929c835ad6b`, `build/g-p08b/r3-seq/report.md` `a31a667ca9631c03e1f710da69b28e102e5c2741b80eec0a7e2fd7b2edeeb80c`, `build/g-p08b/r3-seq/spec.json` `7a8102dd6535121988268eae9e656a0aa9d2b50a1166d7b9c9e927dd1fca33ef`, `build/g-p08b/r3-seq/candidate.diff` `71d0eb41cbe1b292cf58a787be20d5a06e0ee161e8e76903b0e6f51b46da90aa`, `build/g-p08b/case-space.md` `61115d6f255711198ccacc94aedbb7c7f0395a746e26003c7525b7a707239c10`, `build/g-p08b/case-space-seal.txt` `93a07da974f2f60148e48495442c0185eb7595bf33c4a39aef72d12590299d98`, `build/g-p08b/case-space-addenda.md` `21a93efc9db18e02b1504ceaf137dce0e551307add26eb86d746454abdefc1f9`, `build/g-p08b/r2/case-space-addenda-r2.md` `36816e804fc5a7355f3a7908866934d0767061cc319a6577bedc153cba7489cf`, `build/g-p08b/r2/runs/mutants-verdicts.json` `f1c1d7c3e71893d4d192702752375fb1e9c4cc3c65630b0c07454a6704823685`, `build/g-p08b/lock-order-note.md` `074104fca65d6fe7ab9cb867395d11591d4465f354c0ddc569ce71731a5d9b51`, `build/g-p08b/review-pb-r3seq/report.md` `e739a652ec48fd58c16879281087bbf4062b9fd6667b1d5e9eddecccf9d6bf6e`, `build/g-p08b-contract/r3/contract.md` `f2157bcb15ad32c3b08360f8df12b5d356fe2400118d8fc513a3a0cab8aa48d4`, `build/g-p08b-contract/decisions-r1.json` `cae2ea19a00eb7567adb04f434eab07f7fdd95485cde9f544431c3d15cc2dce2`, `build/g-p08b-contract/decisions-r2.json` `07bbdd573756baac0a69e5775a76adb59f33b3cd63cd170fed8213aa70029a17`, `build/g-p08b-contract/decisions-r3.json` `434ff511552e177579e735da775843e7bb3008915ad9f3510d7f43827ab45e9f`, `build/g-p08b-contract/decisions-r4.json` `1621debfe2ace7620d4f91ceba57f365586056ac1328df3b407a961886ecc0da`, `build/g-p08b-contract/decisions-r5.json` `4c89e1b04670c679ff2d7d10427a4bda92ce06bbb1fc75076b172c668de5d753`, `build/g-p08b-contract/decisions-r6.json` `b66e551fc908d8a230ae9b26eb4b80ad9e8d4e7dacebc16be37700dc391c935d`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/recording.py `6509473d84d387458d232e6bbfb30a72d95820f3350e50840e34c62f03320761`
  - src/recoryn/storage/library.py `b1bb00cc3d63f33bbc8db3d1abeefc6d170a8292d1d34578b832cd798bf09d27`
  - tests/integration/test_health_deferral_resolution.py `82160c3ae4e60ccb4453834ae26cabb7689dd812532f38308978dba4c1adae84`
  - tests/integration/test_track_health.py `6d41b463e1f6dbabbce842844f2448166de2bb5291c008d69f23c4bd68e36574`
  - tests/integration/test_append_fencing.py `f3fc69e68ec0b928ea3cd15450cbac79bcc1f239bd7f3e41b442840ca549bf3d`
  - tests/integration/test_management_commit_isolation.py `f133139dd6afc91c58e0cc19af4d4382ccefed6e2d172652d4cbc87194f2c23f`
  - docs/testing/g08-track-health-cases.md `acace1dc781f98715085a90dd486bc34b5498511786e6ddab02dec35cbe5851c`
  - docs/testing/g17-append-durability-cases.md `f06a4eece835cd1de9246fddc8c214f53b96d395a375c18fd324ff10543b8aac`

## 구현 검토 R1(root 하위 검토자, r1 대상, ACCEPTABLE S2 1·S3 6) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 1 / S3 6

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·발견·요구는 반환 본문 그대로이고 대조 표는 요지만 옮겼다. root 판정은 `build/g-p08b-contract/decisions-r4.json`이다.

# G-P08b 구현 비작성자 검토 R1(root 하위 검토자, 2026-12-24)

- **대상:** `build/g-p08b/`(작성자 rcy-claude-p8), `report.md` `32f557bc…` REVIEW_READY(HEAVY·CRLF 일부 제외). `case-space.md` `61115d6f…`(봉인 21:44:44Z), `case-space-addenda.md` `21a93efc…`, 후보 `recording.py` `51f51d10…`, `library.py` `7e02adb2…`, 시험 3개, `candidate.diff` `a7ad1db9…`, `lock-order-note.md` `074104fc…`.
- **기준:** 계약 r3 `f2157bcb…`, 재확인 R3 `62f859ce…`, 판정 r3 `434ff511…`, lock-order 감사 r24 `f2ee713a…`. BASE U2 R25 gate `813f35b`.
- **방법:** diff 전체와 관련 함수 판독, diff 왕복 7/7, ruff 5파일 통과, scratch 사본(`python -I`, `recoryn` 출처 단언)에서 새 모듈 한 프로세스 **56 passed in 55.78s**, 변이·BASE·회귀 로그 판독. 자기 최종 승인 아님.

## 1. 결론

| # | 항목 | 결론 |
|---|---|---|
| 1 | B1·B2 예외 격리, 녹음 지속 | **충족.** B1(`_try_resolve_open`)·B2·B3(`_resolve_closing`)이 `_resolve_or_classify`를 거쳐 `except Exception`으로 분류·삼킨다. 녹음 지속 oracle이 D·G·T·H·R-A1c·P-3·N·R 행에 있다. MB26은 T 행 `submit(...) is True`에서, MB27은 P-3 `resume()` 전파로 죽는다 |
| 2 | P08bR3-01 B2 발동·자리 | **충족.** `_control_health_pending`과 무관, PAUSED stop `else:` 첫머리·`health_extra` 앞, B3 성공은 뒤 분기를 모두 막는다 |
| 3 | B1 장부, marker CAS·채택 | **충족, 모서리 1건(P08bI-05)** |
| 4 | lock order | **새 순환 없음.** leaf 잠금은 dict/set 연산만, `_take_deferral` SQL은 잠금 밖, BASE의 root 획득 하나가 없어짐, recorder `_gate`는 library 호출을 가로지르지 않음 |
| 5 | 건강 데이터 정확성 | **최종 결과 보수, 중간 경합 1건(P08bI-02)** |
| 6 | I14 | **flake가 아니라 시험 oracle의 실제 경쟁이다.** BASE에도 있고 G-P08b가 노출을 약 2배 이상 키운다. 제품 경쟁은 아니다 |
| 7 | oracle 독립성·변이 | **대체로 충족**(판정 파일 낡음은 P08bI-07) |
| 8 | 경계 | **충족.** DEF-G15-R1 WIP는 B1을 `_health_loop`로 옮기고 `_join_workers`에 건강 thread를 넣어 상호 배제를 유지한다. DEF-G15-R3·STG-TORN-01과는 문자 재정렬만 필요하다 |

## 2. I14 분석

- 실패 본문: 관리 hold를 푼 직후 `coordinator._requests == {}` 검사에서 `{16: _Request}`가 남았다. 이어진 13회는 정상이었다. 검사 순간 소비자 연산이 진행 중이면 남은 항목이 정상적으로 보인다(누수를 기록으로 완전히 배제하지는 못함).
- BASE에도 hold 해제 직후 첫 marker 재시도 tick이 검사 창에 떨어지면 같은 실패가 난다. 후보는 B1·marker의 두 위상 일정, B1 실패 뒤 marker 재시도, 해소 뒤 매초 checkpoint 때문에 겹칠 확률이 대략 2배 이상이다.
- HEAVY H2(4 대 4)는 관측 빈도 약 7.7%에서 후보 4회 실패 0 확률이 약 0.73이라 판별력이 낮다.

## 3. 발견

| ID | 심각도 | 요지 | 요구 |
|---|---|---|---|
| P08bI-01 | **S2** | I14 경쟁(시험 쪽 실제 경쟁, BASE에도 있고 G-P08b가 키움). 정확 commit CI에 수 % flake로 남는다 | 통합 전 결정적 I14 고정: (a) 검사 동안 recorder 건강 기회를 멈추고 진행 중 연산 종료를 기다림, (b) recorder writer thread 요청을 제외하고 검사, (c) 실패 때 coordinator snapshot과 thread 기록 중 하나. H2는 보조로만 |
| P08bI-02 | S3 | `_resolved`가 B1 도중 생긴 관측 실패 표시(`_observation_failed`)를 `_defer_marker_pending = bool(_pending_health_markers)`로 지워, 녹음 중 그 gap의 note·marker가 생기지 않는다. 최종 결과는 보수 | `_defer_marker_pending = bool(self._pending_health_markers) or run_id in self._observation_unknown_runs`. 행(L-2 변형): 해소 hook 안에서 관측 실패를 일으킨 뒤 새 marker 영속 단언 |
| P08bI-03 | S3 | `_marker_refused`의 `_gate` 블록이 `except StateConflict` 처리 안에서 불려, 거기서 난 예외는 형제 `except Exception`에 잡히지 않는다(이론상 `_fail`까지). 실제로는 도달하지 않음 | `.get`을 쓰고 `try`로 감싼다 |
| P08bI-04 | S3 | `_resolution_token`은 올리기만 하고 읽지 않는다. 봉인·g08 §19.1은 "token·version·채택"이라고 적는다 | token을 지우거나 AD로 적고 문구를 고친다 |
| P08bI-05 | S3 | B1이 COMMIT 뒤 거부되면(A1c) 같은 호출에서 marker 재시도가 1회차 거부·채택 뒤 2회차에 COMMIT할 수 있어 "기회당 COMMIT 1회"를 넘는다. 결과는 보수 | B1을 시도한 기회에서는 marker 재시도를 건너뛰거나 채택 뒤 같은 호출에서는 재시도하지 않는다 |
| P08bI-06 | S3 | 오류 없는 `_defer_health()` 분류가 직전 쓰기 연기 여부에 따라 갈리는 규칙이 봉인·추록에 없고 행이 없다(실제 desktop pause 흐름에서 B2가 동작하는 근거) | 추록에 규칙을 적고 desktop 순서 1행(pause B3 실패 → backend 기록 충돌 → resume B2 해소)을 둔다 |
| P08bI-07 | S3 | `runs/mutants-verdicts.json`·summary가 MB4·MB5 재실행과 최종 시험 파일보다 앞서고, 바꾼 모듈 CRLF가 아직이다 | 최종 파일로 판정 JSON을 다시 만들고 CRLF 결과를 덧붙인다 |

## 4. 관찰(집계하지 않음)

- B3에 허용 목록 밖 예외를 넣는 행은 없다(감싸기 공유, MB26·MB27이 덮음). G17-R-01·02의 `has_unknown False` 무조건 단언은 2.5초 넘는 소비자 정지에서 실패할 수 있다(낮은 확률). B1 시도마다 `json_extract` 스캔 1회(연기 중 1초에 한 번 이하). 두 run 집합은 비우지 않는다(무시 가능). stop finish 일시 busy 실패 때 B3 기회 없이 복구로 가는 것은 BASE 한계다.

## 5. 미검증

- I14 반복 실행, 변이 전체 모듈, CRLF, mypy, 전체 suite(L35 제한). desktop 실제 흐름은 판독으로만. P08bI-02·05는 판독 결론. 실제 장치·느린 디스크·백신·원격 CI.

## 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE S3 1) 원문

ACCEPTABLE — G-P08b r2 비작성자 재확인(rcy-claude-pb, G-P08b 작성자 아님, root 배정 r166) / OPEN S0 0 · S1 0 · S2 0 · S3 1. P08bI-01(S2)~07(S3)은 판정 r4대로 닫혔다. I14 고정은 구조상 결정적이다. 검사 창 동안 recorder의 coordinator 요청 길은 소비자의 비강제 `_checkpoint_health` 하나뿐이고, 그 길은 진입 계수와 inf 시각으로 닫힌다. I14 20회 모두 통과, 남은 프로세스 0이다. 새 행 L-2b·P-4·R-A1c-RB는 LF·CRLF 통과, MB31·32·33은 지정 단언에서 죽는다. 녹음 불변식은 그대로다. 새로 하나: 같은 파일의 다른 coordinator 비움 검사 둘(`proof_deadline_subtrace`·`registration_case`)은 녹음기가 도는 채 같은 경쟁에 노출돼 있고, BASE 제품에서 D08이 실제로 1회 실패했다(PB-P08b-01, S3). 검토자 판정이며 최종 승인 아님

# G-P08b r2 재확인(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r166. 작성자 rcy-claude-p8, 재확인 pB(G-P08b 작성자 아님) |
| 대상 | `build/g-p08b/r2/report.md` `f7fb582f`(REVIEW_READY), 추록 r2 AD-15~22 |
| 근거 | root 검토 R1 `build/g-p08b/review-root-r1/report.md` `84a8e859`(S2 P08bI-01, S3 P08bI-02~07), 판정 `build/g-p08b-contract/decisions-r4.json` |
| 후보 | `recording.py` `6509473d`, `test_management_commit_isolation.py` `d077f0fe`(재현 tree에서 같음), 나머지는 보고 §2 |
| BASE | U2 R25 gate `813f35b` |

## 1. 지정 항목

### 1.1 I14 고정이 결정적인가 — **결정적(구조)**

- **장치(AD-15):**
  - `_health_quiet`는 recorder를 만든 직후, `start()` 전에 인스턴스 `_checkpoint_health`를 진입 계수로 감싼다.
  - 검사 직전 `pause()`가 `_next_resolve_attempt`·`_next_defer_retry`·`_last_checkpoint`를 inf로 두고, 계수가 0이 될 때까지 기다린다. 검사 뒤 `resume_health()`가 되돌린다.
  - 실패하면 `{key: (ordinal, kind, state, thread)}`가 단언 메시지로 남는다(판정 (c)).
- **결정적인 이유(판독):**
  1. 검사 창 동안 recorder가 coordinator에 요청을 내는 길을 모두 셌다.
     - `health_case`는 블록 2개(960 frame)만 넣는다. chunk가 차지 않으므로 sealer 등록이 없다.
     - `_defer_health`의 강제 marker 재시도(297행) 호출 지점은 셋이다. `_checkpoint_health` 안(764·772행)은 계수 안이다. `_begin_epoch`(574행)·`_drain`·pause/resume/stop은 창 밖이다.
     - 시험이 부르는 `_health_call`은 `_defer_health`를 부르지 않는다.
     - 남는 것은 소비자 루프의 비강제 `_checkpoint_health`(954·964행)뿐이다.
  2. 그 함수의 시각 검사는 모두 안쪽에 있다.
     - `_try_resolve_open`: `now < _next_resolve_attempt`면 None
     - `_retry_defer_markers`: `started < _next_defer_retry`면 반환
     - 정상 checkpoint: `now − _last_checkpoint < 1`이면 반환
  3. 감싸기는 계수를 먼저 올린 뒤 원 함수를 부른다. 그래서 inf 이전에 시각을 읽은 호출은 반드시 계수에 잡혀 기다려지고, 이후 호출은 inf를 보고 아무것도 하지 않는다. 경쟁 창이 없다.
- **재현(`runs/i14x20`):** I14 20회 모두 통과(0.67~0.88 s), 실행마다 L34 확인, 남은 python 0이다.
- 20회는 통계적 증거가 아니다. 근거는 위 구조다(작성자 §4와 같은 판단).

### 1.2 S3 여섯 건 — **닫힘**

| ID | 확인 | 근거 |
|---|---|---|
| P08bI-02 | 닫힘 | `_resolved`가 `_defer_marker_pending = bool(_pending_health_markers) or run_id in _observation_unknown_runs`(449~451행). L-2b 통과(LF·CRLF), MB31은 L-2b의 "the gap's marker" 단언에서 죽음 |
| P08bI-03 | 닫힘 | `_marker_refused` 전체가 `try/except Exception: return`이다. `health_version`은 `.get` → `type is int` → 같은 run·OPEN일 때만 채택한다(331~351행) |
| P08bI-04 | 닫힘 | `_resolution_token` 0회. g08 §19.4 표에 "늦은 marker는 version CAS가 거부"로 적혔다 |
| P08bI-05 | 닫힘 | `_try_resolve_open`이 None(시도 안 함)과 bool을 가르고, `_checkpoint_health`가 None이 아니면 곧 돌아간다(759~761행). R-A1c-RB 통과, MB32는 RB의 기회별 시도 단언에서 죽음.<br>강제 호출(`_drain` 1165행, 저장 실패 경로)도 이 조기 반환을 탈 수 있다. 그러나 바로 앞의 B3 시도가 실패하면 다음 시도가 1 s 뒤로 밀리므로 실제로는 건너뛰지 않는다[판독] |
| P08bI-06 | 닫힘 | 추록 AD-20에 오류 없는 `_defer_health()` 분류 규칙이 있다. P-4(desktop 순서) 통과(LF·CRLF), MB33은 P-4의 `_observation_unknown_runs` 단언에서 죽음 |
| P08bI-07 | 닫힘 | `runs/mutants-verdicts.json`(`f1c1d7c3`): 36개 모두 KILLED, 최종 파일 hash(`6509473d`·`82160c3a`·`7e02adb2`) 포함. CRLF 누계는 보고 §3에 있다 |

### 1.3 녹음 불변식 — **그대로**

- r1 → r2 `recording.py` 차이는 41줄이고, 모두 위 S3 처리다.
  - append·거부 계수·`_gate`·sealer 경로는 바뀌지 않았다.
  - B1·B2·B3의 `except Exception` 분류도 그대로다.
- `library.py`는 r1과 같다. 그래서 잠금 순서 메모(`lock-order-note.md`)가 유효하다.
- P08bI-05 처리는 건강 쓰기를 줄이기만 한다.

## 2. 발견

### PB-P08b-01 (S3) — 같은 파일의 다른 coordinator 비움 검사 둘이 녹음기가 도는 채 I14와 같은 경쟁에 노출돼 있다

- **자리:** `tests/integration/test_management_commit_isolation.py`(r2)
  - `proof_deadline_subtrace` 안 `assert queue._requests == {}`(326행, D01·D08이 씀)
  - `registration_case` 안 `queue._requests == {} and …`(1029행)
  - 둘 다 `RecordingService`가 블록을 받으며 도는 동안 coordinator 요청 목록이 비었는지 본다.
  - r2는 `health_case`(I14)에만 건강 기회 정지(AD-15)를 넣었다.
- **관측:**
  - GS-P09a 55파일 CRLF 묶음(BASE 제품 + GS-P09a, 2026-12-24 00:33 UTC)에서 D08이 이 단언으로 1회 실패했다. 메시지는 `assert {20: <_Request>} == {}`다(`build/gs-p09a/impl/runs/heavy/crlf55/`).
  - 같은 node를 다시 돌리니 GS-P09a tree 5/5, G-P08b r2 tree 20/20 통과했다(`runs/d08x20`). 드물지만 BASE에서도 나는 경쟁이다.
- **판단:**
  - 검토 R1 §2가 I14에 쓴 논리가 그대로 적용된다. 시험 쪽 경쟁이고 BASE에도 있다. G-P08b의 B1 일정과 해소 뒤 매초 checkpoint가 recorder 건강 기회를 늘리므로 노출이 커질 수 있다(측정은 안 함).
  - 이 파일은 r2부터 G-P08b 파일 집합이다.
- **고칠 것(제안):**
  - 두 검사에도 `_health_quiet`의 pause/resume을 적용하거나, 최소한 실패 snapshot `_coordinator_requests`(판정 (c))를 쓴다.
  - 같은 단위에서 고칠지 후속으로 넘길지는 root가 정한다.

## 3. 관찰(차단 아님)

- **O-1(자원 기록의 정확성):** 보고 §3은 변이 묶음(23:38~23:51, 23:57~00:08 UTC)마다 "다른 pytest 0"이라고 적었다. 그 시간대에는 제 프로세스가 pytest를 돌리고 있었다.
  - 23:37~23:45: GS-P09a 구동기 둘(사고, `build/gs-p09a/impl/heavy-local-r160.md`)
  - 00:02부터: GS-P09a 55파일 CRLF 구동기(root 승인)
  - 결과를 무효로 만들지는 않는다(변이는 단언 실패로 죽었다). 그러나 L35의 "Recoryn HEAVY는 한 번에 하나"와 그 확인 방법은 root가 볼 사항이다. 보고 §6도 I14 ×20 직전 확인이 PowerShell 인용 오류로 실패했다고 적었다.
- **O-2:** 작성자 변이는 지정 행만 돈다(보고 §4). 변이 × 새 모듈 전체는 root 판단이다.

## 4. 실행(이 PC, `git archive 813f35b` + r2 후보 8파일, import 출처 단언, `-W error::ResourceWarning`, pytest 한 번에 하나, 실행마다 L34)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| I14 × 20(LF) | 20/20 통과, 남은 python 0 | `i14x20` |
| D08 × 20(LF, PB-P08b-01 확인) | 20/20 통과 | `d08x20` |
| L-2b / P-4 / R-A1c-RB, LF | 통과 / 통과 / 통과 | `new-r2`, `p4-r2`, `rb-r2` |
| 같은 셋, CRLF | 통과 / 통과 / 통과 | `new-r2cr`, `p4-r2cr`, `rb-r2cr` |
| MB31 × L-2b | 실패(검출, "the gap's marker") | `mut-mb31` |
| MB32 × R-A1c-RB | 실패(검출, 기회별 시도 단언) | `mut-mb32` |
| MB33 × P-4 | 실패(검출, `_observation_unknown_runs` 단언) | `mut-mb33` |

- **자원:** 가벼운 실행만 했다. I14는 1회 1 s 이하, D08은 1회 약 11 s다. RAM ≥ 10 GB, 커밋 ≥ 6 GB였다. GS-P09a CRLF 구동기가 끝난 뒤(01:09:42 UTC) 시작해 겹치지 않았다.
- **도구(`tools/`):** `build.py` `856aec10`, `rep.sh` `29e01656`(반복마다 새 basetemp, 끝나고 남은 python 수 확인)
- 작성자 변이 JSON은 데이터로만 읽었다.

## 5. 미검증

- isolation 모듈 전체·회귀 묶음 재실행(작성자 기록만 대조)
- 변이 36 전체 재실행
- 정확 commit CI, 실제 desktop 흐름(P-4는 seam)

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/g-p08b/review-pb-r2/`와 scratchpad(끝나고 지움)뿐이다.

## 재확인 R3(rcy-claude-pb, r3 대상, ACCEPTABLE S3 1) 원문

ACCEPTABLE — G-P08b r3 재확인(rcy-claude-pb, root r175·r181) / OPEN S0 0 · S1 0 · S2 0 · S3 1(새로 본 것, r3 귀속 아님). PB-P08b-01은 닫혔다. 두 coordinator 비움 검사(`proof_deadline_subtrace`·`registration_case`)에 I14와 같은 건강 기회 정지와 실패 snapshot이 들어갔다. 정지는 교착하지 않는다(`_d08_order`의 mark-first park는 계수 밖). 제품 bytes는 r2와 같다. 재현: D01 20/20, D01~D12 1회 12/12, D08 50번 중 49번 통과. coordinator 검사 실패는 0이다. D08 1회 실패는 다른 단언(fence-first 순서 사실)이고, R17 하네스에 원래 있던 시간 경쟁으로 판단한다(같은 횟수 r2 50/50). 검토자 판정이며 최종 승인 아님

# G-P08b r3 재확인(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r175(가볍게: diff와 20회 반복), r181(먼저 처리) |
| 대상 | `build/g-p08b/r3/report.md` `95473009`(REVIEW_READY) |
| 근거 | 내 r2 재확인 `review-pb-r2/report.md` `697ee6c7`(PB-P08b-01), 판정 `decisions-r5.json` |
| 후보 | 시험 `test_management_commit_isolation.py` `f133139d`(재현 tree에서 같음), 문서 `ff33195d`. `recording.py`·`library.py`·나머지 시험 3개는 r2와 bytes가 같다(확인) |
| BASE | U2 R25 gate `813f35b` |

## 1. PB-P08b-01 — **닫힘**

- **diff(r2 → r3, +14줄):**
  - `proof_deadline_subtrace`: `recorder.start()` 앞에 `quiet = _health_quiet(patch, recorder)`를 둔다. cut 2의 비움 검사 직전에 `resume_health = quiet()` → `_coordinator_requests` snapshot 단언 → 원래 세 단언 → `resume_health()` 순서다.
  - `registration_case`: 같은 설치를 한다. `join_writer()` 뒤의 비움 검사 앞뒤로 같은 순서다. recorder thread가 끝난 뒤라 정지는 바로 끝나고, 값어치는 실패 snapshot이다.
  - snapshot helper는 `queue._condition`(재진입 안 되는 `Lock` 기반) 블록 밖에서 부른다. 교착이 없다.
- **교착 없음(판독):**
  - mark-first에서 `_d08_order`는 계수 감싸기가 설치된 **뒤에** `recorder._checkpoint_health`를 다시 감싼다(`real_checkpoint = recorder._checkpoint_health`가 이미 계수 감싸기다).
  - park(`wait(events["release"])`)는 계수 감싸기에 들어가기 전이다. 그래서 정지가 park된 연산을 기다리지 않는다.
  - fence-first의 park는 `_sql_call` 안(계수 안)이지만, test가 root를 잡은 뒤 try-only 거부로 끝나 계수가 0이 된다. 작성자 설명과 같다.
- **재현(`runs/`, r3 tree = `813f35b` + r3 후보 8파일, 실행마다 L34, 남은 python 0):**

  | 실행 | 결과 |
  |---|---|
  | D01 × 20 | 20/20 |
  | D08 × 20 | 19/20(실패 1은 아래 §2, coordinator 검사 아님) |
  | D08 × 30(`-vv`, 실패 기록 확보용) | 30/30 |
  | `test_management_deadline` D01~D12 × 1 | 12 passed(38 s) |
  | 비교: r2 tree D08 × 30 | 30/30(r2 재확인의 20/20과 합쳐 50/50) |

  - 90번(D01 20 + D08 50 + D01~D12 1회 안의 D01·D08 등)의 coordinator 비움 검사 실패는 0이다.

## 2. 발견

### PB-P08b-02 (S3, 새로 본 것 — r3 귀속 아님[판독]) — D08 fence-first의 순서 사실 단언이 드물게 깨진다

- **실패(`runs/d08x20/run13.log`):** `_d08_order_facts`의 `assert all(row["fence_at_entry"] > 0 for row in log["marks"])`(fence-first)
  - 앞 단언들은 통과했다. 첫 capture fence가 writer의 `_health_authority`이고 `marks_before == 0`이었다.
  - 그런데 한 mark가 `fence_at_entry` 0이었고, 결과는 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`였다.
- **기록 방식 때문에 생기는 모양:** `marks_before`는 fence 시점의 `len(log["marks"])`다. mark 행은 `real_mark()`가 끝난 뒤 `finally`에서 붙는다.
  - 그래서 fence보다 **먼저 들어가** 늦게 끝난 mark가 있으면, 첫 fence는 "mark 0개 이전"으로, 그 mark는 "fence 0"으로 기록된다.
  - 이 run에서는 강제하려던 fence-first 순서가 실제로 지켜지지 않았다.
- **원인 판단(판독):**
  - fence를 내는 쪽은 `taken.set()` 뒤 다시 움직이는 writer의 park된 건강 COMMIT이다. mark를 내는 쪽은 sealer의 등록 대기 실패 경로이고, 대기 기한은 진입부터 약 1 s다(`exit − entry ≥ 0.95`).
  - writer의 주기 건강 쓰기는 1 s 주기라, `armed` 뒤 `committed`까지 최대 약 1 s가 걸릴 수 있다. 그러면 sealer의 기한이 거의 끝난 때 test가 root를 잡고, writer가 fence를 내기 전에 sealer가 실패해 mark할 수 있다.
  - r3의 정지(`quiet()`)는 `wait(outcome)` 뒤, 곧 sealer 실패를 본 뒤에 들어간다. 정지는 park된 writer 연산이 끝나기를 기다릴 뿐 sealer를 막지 않는다. 그래서 fence·mark 순서를 바꾸지 않는다.
  - 이 단언은 U2 R17(U2P-R-14) 하네스의 것이다.
- **빈도:** r3 1/50, r2 0/50이다. 통계로는 구별되지 않는다.
- **고칠 것(제안, root가 배정):** fence-first에서 sealer의 등록 대기 기한(또는 그 진입)을 writer의 fence 발행 뒤로 묶는다. 예를 들어 `armed`를 sealer 진입 전에 세우거나, sealer의 admission 기한을 `forced["committed"]` 뒤부터 세게 한다. 최소한 실패 때 mark·fence의 시각과 thread를 메시지에 남긴다(지금은 긴 repr이 잘린다).

## 3. 관찰

- **O-1(검토자 실수, 정정함):** 이번 비교 실행을 준비하면서 이전 재확인 도구 `build/g-p08b/review-pb-r2/tools/rep.sh`에 sed를 잘못 적용했다(출처 검사 문자열). 곧바로 되돌렸고, hash가 r2 보고서에 적은 `29e01656`과 같음을 확인했다.
- **O-2:** r3 보고 §4의 자원 확인 정정(명령줄 기준 판별, 남는 한계)은 사실과 맞다. 제 구동기 사고 시간대를 그대로 적었다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/g-p08b/review-pb-r3/`(보고서, runs, tools)뿐이다. 실수로 바꿨다 되돌린 `review-pb-r2/tools/rep.sh`는 원래 bytes다.
- 도구: `build.py` `4e4e1d2c`, `rep.sh` `a4d4bf26`, `rep-vv.sh` `ab670d23`

## 재정렬 확인 R4(rcy-claude-pb, `0c79d80` 재정렬 대상, ACCEPTABLE S3 0) 원문

ACCEPTABLE — G-P08b r3 재정렬(기준 `0c79d80`) 비작성자 확인 R4(rcy-claude-pb, G-P08b r2·r3 재확인자, root 배정 r203) / OPEN S0 0 · S1 0 · S2 0 · S3 0.
- **`library.py`:** 독립 3-way 병합이 bytes 같음 `b1bb00cc`이고 충돌 0이다. STG 17줄과 G-P08b 294줄이 줄 내용까지 그대로 담겼다. 변경 위치와 호출이 서로 겹치지 않는다.
- **문서:** g17은 G-P08b 절 머리만 `## 26.`이다. g08 §19.1 참조는 §26이다.
- **나머지 5파일:** base blob(813f35b = `0c79d80`)과 r3 bytes가 같다.
- **diff 왕복:** 8/8
- **병합본 실행:**
  - 내 실행은 LF·CRLF 각 93 passed(STG 29·G-P08b 58·NS 6)다.
  - 작성자는 LF·CRLF 각 248 passed, 실패 0(junit 확인)이다.
- 검토자 판정이며 최종 승인 아님

# G-P08b r3 재정렬 확인 R4(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 배정 | root r203. main = `7795855`(G17 + GS-P09a 공개). 기준 `0c79d80`(CI-TIMING-04-FIX 공개 후보, parent `7795855`) |
| 대상 | `build/g-p08b/r3-seq/report.md` `a31a667c`(REVIEW_READY, CRLF 결과 반영판), `spec.json` `7a8102dd`, `candidate.diff` `71d0eb41`, `candidate/` 8파일 |
| 이전 확인 | 같은 대상의 이전 보고서판(`4cd1d45d`, CRLF 진행 중)에 대해 쓴 내 확인 `build/g-p08b/review-pb-r3seq/report.md` `e739a652`(ACCEPTABLE) |

- 그 뒤 바뀐 것은 작성자 보고서와 `runs/`(CRLF 결과)뿐이다. 후보 8파일·spec·diff의 hash는 그대로다(다시 계산).
- 그래서 아래 §1~§3의 bytes 검증은 그 확인을 이 판에 그대로 적용한다. §4에 CRLF를 더했다.

## 1. `library.py` 3-way 병합(지정: STG·G-P08b 변경을 둘 다 그대로, 의미 겹침 없음)

- **base:** G-P08b r3가 만들어진 기준이다. 813f35b = d11b5ae `library.py` blob `5613406c`(U2 공개 bytes, 판정 r6과 같다).
- **입력:** ours `0c79d80` blob `c1eb1a80`(STG `ebed3fb`가 바꾼 판), theirs r3 sha256 `7e02adb2`
- **독립 `git merge-file`:** 충돌 0이고, 결과 sha256 `b1bb00cc3d63f33b`가 작성자 산출과 같다.
- **보존(바뀐 줄 내용의 hash 비교):**
  - base→r3(G-P08b, 294줄) = STG판→병합본
  - base→STG판(17줄) = r3→병합본
  - 두 변경이 덧붙이거나 빠짐없이 함께 들어 있다.
- **의미 겹침[판독]:**
  - STG는 import 둘(`MAX_JSON_BYTES`, `SCHEMA_VERSION`)과 `_staging_prefix`의 staging descriptor 읽기(:4440 → 14줄, 찢긴 descriptor를 descriptor 없음으로)를 바꿨다.
  - G-P08b는 :130 부근 import와 :3104~:3990 부근의 건강 경로(`defer_capture_health`, `resolve_capture_health_deferral` 등)를 바꿨다.
  - 서로 다른 함수이고 서로 부르지 않는다.
  - 병합본에서 STG 29행과 G-P08b 58행이 함께 통과한다(§4).

## 2. 문서

| 지정 | 결과 |
|---|---|
| g17 §26 번호 | `0c79d80`과 r3 모두 813f35b 본문에 덧붙이기만 했다. 병합본 = `0c79d80` 전체 + r3 G-P08b 블록(14줄)이다. 블록과 다른 줄은 머리 `## 24. G-P08b — …` → `## 26. …` 하나다. 블록 안 자기 참조 "§24"는 없다. 절 순서는 §24 G17-C-STAGE14 → §25 CI-TIMING-04-FIX → §26 G-P08b다. CR은 0이다 |
| g08 §19.1 참조 | r3와 다른 줄은 :1037 하나다(§19.1 파일표 `test_append_fencing.py` 행 "g17 문서 §24" → "§26") |
| 잔존 참조 | G-P08b 제품·시험 파일에 "§24"/"section 24"가 없다 |

## 3. 다른 파일 base blob과 diff round-trip

| 파일 | 813f35b → `0c79d80` blob | r3 → r3-seq sha256 |
|---|---|---|
| `app/recording.py` | 같음 `7b5b783e` | 같음 `6509473d` |
| `test_track_health.py` | 같음 `d265d920` | 같음 `6d41b463` |
| `test_append_fencing.py` | 같음 `55fc2c8e` | 같음 `f3fc69e6` |
| `test_management_commit_isolation.py` | 같음 `d9bc2cfd` | 같음 `f133139d` |
| `g08-track-health-cases.md` | 같음 `dbabdf1d` | 참조 1곳만 다름(§2) |
| `test_health_deferral_resolution.py` | 둘 다 없음 | 같음 `82160c3a`(새 파일) |

- `spec.json`의 사슬(`ebed3fb`→`ef31494`→`7795855`→`0c79d80`), base blob이 그대로인 5파일, 새 파일 1, 후보 8 hash가 실제와 같다.
- **diff round-trip:** `git archive 0c79d80`에 `git apply candidate.diff`를 하면 8파일 hash가 모두 후보와 같다(**8/8**, 내 실행 LF·CRLF 두 번 모두).

## 4. 병합본 실행

| 실행 | 결과 |
|---|---|
| 내 `review-pb-r3seq/runs/seq-lf`(이전 확인 때) | 93 passed(70 s): STG 29, `test_health_deferral_resolution` 58, `test_append_durability_crash` NS 6 |
| 내 `review-pb-r4/runs/seq-crlf`(`tools/run.py` `b8a746f2`, `.py` 전부 CRLF) | **93 passed**(77 s), 같은 분포. L34: RAM 12.4 GB·커밋 8.5 GB |
| 작성자 `r3-seq/runs/seq-lf.xml`·`seq-crlf.xml`(junit 직접 집계) | 각 tests 248, failures 0, errors 0, skipped 0. 모듈은 `test_health_deferral_resolution` 58·`test_management_commit_isolation` 27·`test_stg_torn_01_recovery` 29·`test_append_durability_crash` 134 |

- NS-06은 병합 제품에 `_resolve_closing`이 있으므로 B3 갈래 (True, 0, 1)로 돌아 통과한다. CI-TIMING-04-FIX의 G-P08b 갈래가 STG가 들어간 `library.py`에서도 성립한다.
- isolation 27행(D08 포함)은 작성자 LF·CRLF 실행에서 통과했다. D08 순서 단언의 시간 경쟁은 CI-TIMING-OBS-05로 G-P08b 공개 뒤 후속이다(판정 r6, 배정표 행).
- 작성자 CRLF 묶음의 대기 기록(`summary.txt`)에서 04:43~04:53 사이 "others=4"에는 내 이전 실행(약 70 s)도 들었을 수 있다. 그 묶음은 04:53:30에 다른 시험 0으로 시작해 통과했다.

## 5. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- **쓰기:** `build/g-p08b/review-pb-r4/`(보고서, checkpoint, `tools/run.py`, `runs/seq-crlf`)와 scratchpad(끝나고 지움)뿐이다. 이전 확인 폴더 `review-pb-r3seq/`는 그대로 둔다. 작성자 `r3-seq/`는 읽기만 했다.
