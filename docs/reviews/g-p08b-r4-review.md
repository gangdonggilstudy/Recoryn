# G-P08b r4 외부 잠금 행 G17-R-02 간헐 실패의 두 원인 수정 검토

이 문서는 비작성자 검토 하나를 바이트 그대로 싣는다(원문 LF). 실린 검토(제품 diff 검토, `build/g-p08b/review-root-r4/report.md`)는 root가 저장한 사본이다. 하네스가 root 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·지적·수치는 반환 본문 그대로이며 §1·§3 세부 서술은 요지만 옮겼다(원문 머리의 'root 저장 메모'). 실린 bytes는 판정 r8이 입력으로 적은 sha(`b707bed3…`)와 같다.

이 commit은 G-P08b 공개 commit `c8b9833` 위에 쌓인 stack의 맨 위(`97a584f`)에 얹는 후속 commit이다. `c8b9833`을 다시 자르지 않는다(판정 r7, stack 판정 r1). 판정 r7·r8과 stack 판정 r1은 stack 맨 위가 `d1b0ffa`일 때 쓰였다. 그 commit은 GS-P09a-FU 검토 문서의 문구 정정만을 위해 `97a584f`로 다시 잘렸고(두 tree의 차이는 `docs/reviews/gs-p09a-fu-review.md` 한 줄뿐), r4 파일에 관한 사실은 바뀌지 않는다. 종결 후보 `bb1192a`의 CI에서 외부 잠금 행 G17-R-02가 3.11·3.13 모두 `assert persisted["has_unknown"] is False`에서 True로 실패했고, 판정 `decision-ci-flake-r3`은 이를 G-P08b 귀속 간헐 실패로 보고 공개 전에 r4를 요구했다. 작성자 rcy-claude-p8(root 배정 r213)은 원인을 둘로 찾았다.

원인 1은 미기록 사건 상한 256이다. recorder는 거부 block 하나마다 `QUEUE_DROP` 사건 하나를 쌓는다. 두 트랙이 함께 쓰는 이 목록은 건강 쓰기가 성공할 때만 빈다. 건강 쓰기가 성공하지 못하는 창(외부 잠금의 연기 창, 멈춘 소비자)에서 거부가 256을 넘으면 recorder는 사건 세부를 버리고 메모리 `detail_complete`를 False로 두며, 그 뒤 기록은 `has_unknown` True다. 이것은 정당한 보수 결과이므로 제품은 그대로 두고 G17-R-01·02의 판정을 조건부로 바꿨다(`test_append_fencing.py`). 시험이 센 거부 수와 영속된 이 세션의 `QUEUE_DROP` 사건 수를 비교하는 독립 oracle이다. (1) 저장 사건 ≤ 거부, (2) `has_unknown`은 '저장 사건 < 거부'(세부 손실)와 같음, (3) 메모리 `detail_complete`가 모두 True인 것은 손실 없음과 같음, (4) 손실이면 거부 > 256이고 영속 `detail_complete` False, (5) 관측 unknown run 0을 단언한다. 연기 키 없음, 트랙별 계수 정확, OBSERVED는 그대로 단언하고, 실패하면 거부·저장 사건·메모리 상태·관측 unknown run을 단언 메시지에 남긴다.

원인 2는 G-P08b의 제품 결함이다. 소비자의 건강 쓰기는 capture 권위 확인(`_health_input` → `_health_authority` → `_writer_intent`)을 지난다. 그 의도 조회 안의 `_without_root`가 root를 다시 잡을 때 sealer가 root를 쥐고 있으면, health try-only bound 자신이 `_HealthDeferred`를 낸다. `_HealthDeferred`는 `StateConflict`, 곧 `ValueError`라서 `_writer_intent`와 `_health_authority` capture 갈래의 넓은 except가 이를 `DELETION_HISTORY_UNAVAILABLE`로 바꿨다. 이 예외는 recorder의 닫힌 허용 목록(계약 §3.2) 밖이라 run이 관측 unknown이 되고, 그 연기는 끝까지 해소되지 않아 `has_unknown` True로 남았다. 거부 0에서도 생긴다. `storage/library.py`의 세 hunk가 이를 고친다. 새 술어 `_health_bound()`(이 thread의 SQL bound가 health kind인가)를 두고, 두 넓은 except 바로 앞에 `except _HealthDeferred` 갈래를 더한다. health bound 안에서는 그 예외를 그대로 다시 던지고, bound 밖에서는 넓은 except와 같은 결과(공개 ValidationError, `HISTORY_UNAVAILABLE`)를 낸다. 계약 §3.2의 허용 목록과 `app/recording.py`는 바뀌지 않는다. 더한 제품 줄에 SQL 문·네트워크·파일 쓰기·로그·잠금 조작은 없다. 새 결정적 행 G08B-C-5a·5b·5c·5e·5d(6 node)를 `test_health_deferral_resolution.py`에 더했다. 5a·5b·5c·5e는 health bound 안의 거부가 쓰기 연기로 분류되어 B1이 해소하는지 보고, 5d(none·register)는 bound 밖에서 공개 ValidationError가 남는지 본다. 사례는 g08 문서 §19.6과 g17 문서 §26.1에 덧붙인다.

- 앞 검토 문서: 공개된 `docs/reviews/g-p08b-review.md`는 쓴 그대로 둔다(덧붙이기만 하는 기록, 판정 r7). 그 머리말의 시험 설명(`test_health_deferral_resolution.py` '57행, 노드 58', G17-R-01·02 '트랙별 정확 판정')은 `c8b9833` 시점의 것이다. 이 commit 뒤 그 모듈은 64 node(새 C 행 6 node)이고, G17-R-01·02의 `has_unknown` 판정은 위의 조건부 판정이다(트랙별 계수 정확은 그대로). 이 문서가 그 변화를 기록한다.
- 경우의 수 봉인: p8이 시험 수정 전에 `build/g-p08b/r4/case-space.md`(`9be64180…`, 2026-12-24T07:03:26Z)를 봉인했다. 추록 AD-1~3은 oracle(독립 oracle로 강화)·변이·probe를 고쳤다. 원인 2와 그 행을 적은 AD-4·AD-5는 제품 수정 전에 기록됐다(08:56:46Z, 정정 08:57:01Z, `case-space-seal.txt`). AD-6은 그 뒤 AD-4의 분모를 3/80에서 3/70으로 고쳤다. 지금 추록에서 AD-6 행을 빼면 봉인 기록의 정정 hash(`2cf661f1…`)와 같다.
- 작성자 실행(rcy-claude-p8, `git archive c8b9833` tree, 가벼운 실행·한 번에 pytest 하나, 묶음 시작 때 다른 작업자 Recoryn 시험 0~12개): 원인 1 probe(원 시험 함수 + 잠금 안 소비자 정지)에서 정지 3초면 원 시험은 R02가 4/4 실패하고(CI와 같은 서명, 거부 369~378), r4 시험은 통과한다(저장 사건 < 거부라 `has_unknown` True 허용). 원인 2는 원 제품 + r4 시험의 G17-R-02 70회 가운데 3회 실패(거부 0, 관측 unknown)였고, 진단 tree(sealer 보유 +30 ms)에서 원 제품 11/30 → 고친 제품 0/30이었다. C 행은 후보 6/6 ×3, BASE(`c8b9833` 제품 + r4 시험) 4 실패(5a·5b·5c·5e) / 2 통과로 추록 AD-5 예상과 같다. 변이 7/7 KILLED(`verdicts.json`): TM1(원 시험), RM1~3(recorder 해소 끔·표시 없는 세부 버림·상한 8), MP-I·MP-C(library hunk 하나씩 제거)·MP-B(술어가 아무 bound)다. RM과 TM1은 library 수정 전에 돌았다. G-P08b 모듈 LF·CRLF 64/64, `test_append_fencing` LF·CRLF 183/183, G17-R-01·02 ×10 20/20, 회귀 LF(isolation 27, `test_track_health`+`test_health_crash` 425, `test_append_durability_crash` 134, `test_seal_mutex` 104, unit `test_library_db_lanes` 86) 통과, ruff check·format(275파일)·mypy(103) 통과다.
- 판정 r7(`b2d25168`): 범위를 받았다. r4는 `library.py` 세 hunk(원인 2, G-P08b 제품 결함)를 포함한다. 시험만 고치는 대안은 실제 해소 실패를 가리므로 버렸다. D08(CI-TIMING-OBS-05)은 G-P08b에 넣지 않고 별도 단위 CI-TIMING-05-FIX(pB)로 둔다. r4는 `c8b9833`의 재절단이 아니라 기존 stack 맨 위(지금 `97a584f`) 위 후속 commit으로, 자기 검토 문서(이 문서)와 함께 공개한다. 원래 지정 재확인자 pB가 다른 단위에 있어, 비작성자 제품 diff 검토를 root 하위 검토자가 맡았다.
- 제품 diff 검토(root 하위 검토자, r4 대상): ACCEPTABLE S3 1이다. 세 hunk가 맞다. `_health_bound()`는 이 thread·이 Library의 health bound 안에서만 참이고, 두 except에서 `_HealthDeferred`만 다르게 다루며, bound 밖은 BASE와 같은 결과다. 새 hunk는 잠금을 잡지도 놓지도 않는다. 동적 탐지에서 health 호출 안에서 만든 `_HealthDeferred`가 다른 클래스로 recorder에 닿은 경우는 후보 0건(만든 횟수 103), BASE 1건(5b)이었다. 시험 판정은 필요한 만큼만 풀렸고, 변이 판정은 로그와 맞으며, 검토자 변이 M-ALL(술어 늘 True)도 5d-none·5d-register 2 실패로 죽었다. 재실행은 BASE 제품 + r4 시험 C 행 4 실패 / 2 통과, 후보 C 행 6 passed, LF·CRLF `test_health_deferral_resolution` 64·`test_append_fencing` 183, LF G17-R ×3 6/6, isolation 27·`test_seal_mutex` 104, ruff·mypy 통과다. 사례 문서 둘이 BASE bytes가 앞부분인 순수 추가임도 확인했다.
- R4R-02(S3, 판정 r8 `017c0fa6`): g08 §19.6은 'health bound 밖(bound 없음, register·read bound)은 예전과 같다'고 적고 작성자 보고도 'health bound 밖은 예전과 같다'고 적지만, 5d 행은 none·register만 본다. 그래서 술어를 `kind in {health, read}`로 바꾸는 변이가 산다. 판정 r8은 r5 없이 이를 등가 변이로 받았다. 이 제품에서 `_HealthDeferred`는 health kind에서만(`_defer_sql_bound`) 만들어지고, read bound는 `RetryWriteObservation`만 내기 때문이다. 따라서 read bound에서 같다는 것은 판독으로 확인한 것이고, 행이 고정하지 않는다. g08 §19.6의 문구는 고치지 않았다. 이 생성기는 후보 `library.py`에서 `_HealthDeferred(...)` 생성이 `_defer_sql_bound`의 `register`·`read` 갈래 뒤 한 곳뿐임을 AST로 확인했다.
- 관찰(판정 r8에 따라 기록): 원인 1의 빈도로, 소비자 정지 없이 sealer 보유 +30 ms만 둔 실행 15회 가운데 5회가 상한을 넘었다(거부 261~376). CI에서도 상한 초과가 흔할 수 있고, 그때 `has_unknown` True는 정당하게 통과한다. 상한 256을 늦추는 일은 범위 밖이다. 또 r4 밖의, BASE 그대로인 변환 둘(`_writer_target`의 `RetryWriteObservation` → ValidationError, `_sql_reservation_impl`의 `_LaneError` → `SESSION_OPERATION_IN_PROGRESS`)은 `_HealthDeferred`가 아니며, 이 commit은 바꾸지 않는다. 원문의 다른 관찰(R4R-01 닫음, 작성자 실행 4건의 시작 때 commit 여유 5.55~5.93 GB(L34 기준), g17 §26.1 '결과(이 PC)' 뒤 빈 줄 표기)도 원문 그대로이고, 사례 문서 bytes는 고치지 않았다.
- DEF-G15-R1: 이 commit의 세 hunk는 DEF-G15-R1 후보(`library.py` `1426ba94`)의 P와 같은 코드다(검토자 비교로는 코드 줄이 같고 주석 접두와 docstring만 다르다). R1은 이 commit 위로 재정렬할 때 같은 P hunk를 뺀다. R1의 F5a~F5d 행은 남고, 변이 MP1·MP2는 앵커를 다시 맞춘다(판정 r7).
- 검토자와 작성자: 실린 검토자는 r4 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 부모 대조: 바꾸는 5파일의 부모 blob은 `c8b9833` blob과 같다(`library.py` `82804f4e71`, `test_append_fencing.py` `3bfaf6d83d`, `test_health_deferral_resolution.py` `7151534c89`, `g08-track-health-cases.md` `da0e081a0c`, `g17-append-durability-cases.md` `bb970015ca`). `c8b9833` 뒤 부모까지의 commit 3개(`9793644`, `bb1192a`, `97a584f`)는 14경로를 바꿨고, 이 5파일, `app/recording.py`, `docs/reviews/g-p08b-review.md`는 그 안에 없다. 이 검토 문서는 부모에 없다. 작성자 `candidate.diff`(`d13e6671`)는 부모 blob에 그대로 적용되어 후보 5/5를 내고, index 줄의 blob id도 부모와 후보 bytes와 같다. 제품 diff는 +13/−0줄, hunk 3개이고, 더한 두 except 갈래와 새 메서드를 빼면 AST가 부모와 같다. 시험은 `test_append_fencing.py` +38/−4, `test_health_deferral_resolution.py` +147/−1줄이다. 사례 문서 둘은 부모 bytes 뒤에 덧붙이기만 한다(g08 §19 아래 §19.6 +31줄, g17 §26 아래 §26.1 +52줄, 지운 줄 0). 작성자 실행은 `git archive c8b9833` tree 위였고, 검토자도 부모 `97a584f` 위 실제 tree는 돌리지 않았다(검토 §7). 그래서 이 정확 tree의 실행은 이 commit의 CI가 처음이다. stack 판정 r1의 chain-top 확장에 따라, 같은 push chain에서 `c8b9833`부터 `97a584f`까지의 commit은 기록된 결함 G17-R-02로 CI에서 실패할 수 있다. 그 조건은 이를 고치는 이 commit이 검토되었고 chain 맨 위 실행이 모두 green인 것이다.
- 실행 범위: 위 실행은 모두 가벼운 실행(모듈 1~2개, 한 번에 pytest 하나)이었고, 작성자 실행 다수는 다른 작업자의 Recoryn 시험과 함께 돌았다. 반복 통과(G17-R ×10, 진단 0/30)는 간헐 결함이 없다는 증명이 아니다. 로컬 전체 suite·coverage는 돌리지 않았다(L35, 정확 commit CI가 맡는다).
- 미검증: CI 실패 두 건이 원인 1·2 가운데 어느 것이었는지(CI 로그에 진단이 없고 CI 산출물은 받지 않았다. 고친 판정은 다음 실패에서 둘을 가르는 진단을 남긴다), read bound에서의 같음(판독만, R4R-02), 검토자의 정지·진단 probe 재실행, DEF-G15-R1 실행, `97a584f` 위 실제 tree, 실제 장치·느린 디스크·백신, 원격 CI. 소비자 정지와 sealer 보유 연장은 sleep 모형이다. 미기록 사건 상한 256은 그대로 남는다.

- 제품 diff 검토(root 하위 검토자, r4 대상, ACCEPTABLE S3 1, root 저장 사본): `build/g-p08b/review-root-r4/report.md` SHA256 `b707bed3e103d51888e5d2e8a7e306a63e4fd47380ef74055f351041dd12e314`.
- 작성자 증거와 판정: `build/orchestrator-resource/decision-ci-flake-r3.json` `99edff3c8d9848135dc9fad7cbfa9616154b1a6acff7da3e1ff7a2dad7da51ac`, `build/g-p08b/r4/case-space.md` `9be6418005c810ddea17c101a04063b49ea2fd4852423024dd58ea2b202262c4`, `build/g-p08b/r4/case-space-seal.txt` `66c447f993995c8520d9236ece387871f63a44811ea7bac8fc9b59008746800e`, `build/g-p08b/r4/case-space-addenda.md` `20e48debc0d07ffba655ea28292ad35accb7f55a1894d7fb49d1e0aa3fd61f41`, `build/g-p08b/r4/report.md` `dec414287620b247727cacd91eb3d8bf18784f2e3cc747565bd48540e6601ae2`, `build/g-p08b/r4/sha256.txt` `7e9f9875937df69420ee49f2c6cf9e071bd8338bee0396d11e2b4fc66fdf9212`, `build/g-p08b/r4/candidate.diff` `d13e6671201d579763b3f21bd4f969d6994cc9da81ad6fab9b1022411c906bd1`, `build/g-p08b/r4/verdicts.json` `6a0a79ce104430590fcd0429414b828765293c9256b6a28bcd3523346bf80e3e`, `build/g-p08b/review-root-r4/runs/summary.txt` `50bba93a329d2be2bc522036797bcd8afe5cf2451f450d0807281660bde978e2`, `build/g-p08b-contract/decisions-r7.json` `b2d25168702f5f5852ceacb14376bf107b0d12e1ba4e3d5bea160ead6a5b651d`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/g-p08b-contract/decisions-r8.json` `017c0fa6a689974ab1d4435cf888c20126d2a7c19765474c845e2e86ca9a6e18`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/storage/library.py `85ba5ef2ce5b3896fb9f090f54e39361148ee1021903eecba8c9cc0474070b99`
  - tests/integration/test_append_fencing.py `eae2fddca30110f39024cfbca01cf637076c8103b7fe68cec3121d89e7971ff0`
  - tests/integration/test_health_deferral_resolution.py `c3e3230d739e66bbc8928ac3f64a89d71550d77530e8a81754f27af91d0bd6e4`
  - docs/testing/g08-track-health-cases.md `3ba312ede5bff17154b0d0b7466c5c7005be65dfba38b37b1935bd185d6d521c`
  - docs/testing/g17-append-durability-cases.md `1854f7a6a435260c783253b1b7014a78cb71c120320a38c0534b20755428a1ea`

## 제품 diff 검토(root 하위 검토자, r4 대상, ACCEPTABLE S3 1, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§3 세부 서술은 요지만 옮겼다. 실행 기록은 같은 폴더의 `runs/`(`batch.sh`, `run_tree.py`, `summary.txt`, 로그·xml·정적 검사 출력)다. root 판정은 `build/g-p08b-contract/decisions-r8.json`이다.

# G-P08b r4 비작성자 검토(root 하위 에이전트, D06, 최종 승인 아님)

- 대상: rcy-claude-p8 G-P08b r4(root r213), 보고 `build/g-p08b/r4/report.md`, 기준 `c8b98332254e0b5d7cb6de39cbb293246cc25a78`.
- 결론: 제품 세 hunk는 맞다. `_health_bound()`는 이 thread, 이 Library의 health bound 안에서만 참이고, 두 except에서 `_HealthDeferred`만 다르게 다루며 bound 밖은 BASE와 같은 결과를 낸다. 재실행에서 health 호출 안에서 만들어진 `_HealthDeferred`가 다른 클래스로 recorder에 닿은 경우는 0이었고, BASE에서는 같은 탐지기가 그 변환을 잡았다. 시험 판정은 필요한 만큼만 풀렸고 변이 판정은 로그와 맞다.

## 0. 입력

- 후보 5파일 `library.py` `85ba5ef2`, `test_append_fencing.py` `eae2fddc`, `test_health_deferral_resolution.py` `c3e3230d`, g08 문서 `3ba312ed`, g17 문서 `1854f7a6`(모두 `sha256.txt`와 같음). BASE `library.py` `b1bb00cc`. `candidate.diff` `d13e6671`을 BASE에 적용하면 후보 5/5와 같다.
- 봉인 `case-space.md` `9be64180`. 추록 AD-1~5는 08:57:01Z 뒤 바뀌지 않았다(AD-6 행을 뺀 hash가 봉인 기록의 정정 hash와 같음). 후보 `library.py` 08:57:09Z, C 행 시험 08:59:49Z.
- `c8b9833..d1b0ffa`에서 후보 5파일과 `recording.py`는 바뀌지 않았다. 후보를 덮어써도 다른 변경을 되돌리지 않는다.

## 1. 제품 diff(요지)

- 술어: thread-local `self._sql_bounds.current`만 읽는다. 중첩 bound 안에서 kind는 늘 health다. 제품의 `_HealthDeferred`는 `_defer_sql_bound`에서 health kind로만, 늘 `failed=True`로 만들어진다. 부작용 없음.
- except 순서: `_writer_intent`의 `ValidationError`·`RetryWriteObservation` 절 뒤 새 절에 처음 닿는다. bound 밖은 같은 메시지·`from None`·상태. 분류되지 않은 채 새는 경로 없음.
- health bound에서 닿는 넓은 except는 `:1288`, `:3289` 둘뿐이다(판독). 동적 탐지: 후보 0건(만든 횟수 103), BASE 1건(5b).
- recorder 분류와 B1: `_resolvable`이 `_HealthDeferred`를 먼저 본다(계약 §3.2-1). 거부는 COMMIT 앞에서만 일어나 fence가 생기지 않는다. 해소 때 권위를 다시 확인하고 삭제 의도가 있으면 `DELETE_PENDING`. `has_unknown` 계산과 take 복원은 바뀌지 않았다.
- 잠금: 새 hunk는 잠금을 잡지도 놓지도 않는다. `_without_root` 재획득 순서 불변, 새 대기·순환 없음.

## 2. DEF-G15-R1 P와의 비교

- 코드 줄은 같고 주석 접두("G-P08b r4:" / "DEF-G15-R1 P:")와 docstring만 다르다. R1 재정렬 때 같은 자리에서 충돌하며 r7대로 R1 쪽을 버린다. 술어 형은 R1 계약 r2 §5.5·R2R-01의 최종 형과 같다.

## 3. 시험(요지)

- G17-R-01·02: (2) `has_unknown is (저장 QUEUE_DROP < 거부)`가 요구와 정확히 같고, (1) 저장 ≤ 거부, (3) RAM `detail_complete` ⇔ 손실 없음, (4) 손실이면 거부 > 256이고 영속 `detail_complete` False, (5) 관측 unknown 0을 더 건다. oracle은 시험이 센 거부 수와 DB 행 수로 독립이다.
- C 행: arming은 시험 쪽이 하고 결과 판정은 제품 밖(읽기 전용 별도 연결, 손으로 센 수 × 480, 파일 bytes)에서 한다.
- 변이 TM1·RM1~3·MP-I/C/B: 로그 대조로 모두 KILLED, error 0. 추가 변이 M-ALL(술어 늘 True)도 5d-none·5d-register 2 failed로 KILLED.
- 문서 두 파일은 BASE bytes가 앞부분인 순수 추가, CR 0, 수치는 로그와 같다.

## 4. 재실행

| 실행 | 결과 |
|---|---|
| BASE 제품 + r4 시험 C 행 | 4 failed(5a·5b·5c·5e) / 2 passed, 탐지 1 |
| 후보 LF C 행 | 6 passed |
| M-ALL | 2 failed(KILLED) |
| LF `test_health_deferral_resolution` / `test_append_fencing` | 64 / 183 passed, 탐지 0 |
| LF G17-R ×3 | 6/6 |
| CRLF res / fen | 64 / 183 passed |
| LF isolation / seal_mutex | 27 / 104 passed |
| ruff check · format / mypy | 통과 · 275 files / 103 source files 0 issue |

- 한 번에 pytest 하나, 시작마다 RAM·commit ≥ 6 GB(RAM 11.6~12.4 / commit 6.5~7.4 GB), 합계 약 12분.

## 5. 지적

| ID | 등급 | 내용 | 제안 |
|---|---|---|---|
| R4R-02 | S3 | g08 §19.6·보고는 "health bound 밖(bound 없음, register·read bound)은 예전과 같다"고 적지만 5d는 none·register만 본다. 술어를 `kind in {"health","read"}`로 바꾸는 변이는 살아남는다. 제품의 read bound는 `RetryWriteObservation`만 만들므로 실제 위험은 없다 | 5d에 `read` 매개변수를 더하거나, 문구를 "read는 판독으로 확인"으로 바꾼다 |

## 6. 관찰(집계하지 않음)

- R4R-01(닫음): ruff·mypy 출력이 작성자 `runs/`에 없었으나 이 검토가 같은 수치를 재현했다.
- 원인 1의 빈도: 정지 없이 sealer 보유 +30 ms만으로 15회 중 5회가 상한을 넘었다(거부 261~376). CI에서도 `has_unknown` True 통과가 흔할 수 있다. 상한 256을 늦추는 일은 범위 밖.
- 작성자 실행 4건이 commit 5.55~5.93 GB에서 시작했다(L34 기준). 결과 영향 없음.
- r4 밖, BASE 그대로인 변환 둘(`_writer_target`의 `RetryWriteObservation` → ValidationError, `_sql_reservation_impl`의 `_LaneError` → `SESSION_OPERATION_IN_PROGRESS`)은 `_HealthDeferred`가 아니다.
- §26.1 "결과(이 PC)" 뒤 빈 줄이 목록을 끊는다(표기).

## 7. 확인하지 않은 것

- 전체 suite·coverage(L35, CI), `d1b0ffa` 위 실제 commit tree, 정지·진단 probe 재실행, DEF-G15-R1 실행, 실장치·느린 디스크·백신·원격 CI, CI 실패 두 건의 원인 판별.
