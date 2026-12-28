# G-P09a a-2b1 CI 고침 검토 기록

- 단위: a-2b1 공개 commit `ac51d077`과 그 위 G1U-CLS 공개 commit `14f9c9eb`의 CI shard 3(3.11·3.13)이 `tests/unit/test_maintenance.py` 세 시험에서 실패했다. 같은 shard의 앞 시험이 남긴 anchor 6개 가운데 5개는 제품 누수였다: seal이 실패해 abort가 retire를 unhold로 미뤘는데 unhold는 봉인된 capability만 풀어, writer의 library root use와 anchor handle이 process 끝까지 남았다(유지보수 C1·재개·복원이 앱 종료까지 BUSY가 되는 잠재 S2, fail-closed). 나머지 하나는 시험 격리였다. 이제 unhold는 capability 없는 writer를 그 파일 close가 반환된 뒤 retire하고 기다리지 않으며, abort나 seal이 아직 닫는 중이면 그 operation이 use를 retire한다. retire는 writer 등록 lock 아래에서 scope를 가져가므로 한 번만 일어난다. 작성 rcy-claude-pa, 교차 모델 검토 rcy-codex05, 공개 root rcy-claude04.
- 검토 이력: 첫 고침은 rcy-codex05가 S1(abort의 파일 close가 진행 중인데 retire되어 같은 key의 USE X를 얻을 수 있음)을 찾았고, r2에서 두 중간 꼴이 다른 행(readback 중 unhold G17-X-01, 시험 대역)과 맞지 않아 규칙을 다시 봉인한 뒤 세 번째 꼴로 닫았다. 실패한 꼴의 기록은 원문 목록에 그대로 둔다.
- 증거: 고친 tree에서 CI shard 3 전체(49파일, CI 순서·flag, 한 process) 16,606 passed, 실패·오류·건너뜀 0(고침 전 재현 3 failed, 16,592 passed — CI와 같음). `test_maintenance` LF·CRLF 각 66 passed, Codex 탐침 4칸 통과, 변이 CF2M-01~08 모두 KILLED. anchor 탐침은 `test_maintenance` 시작 때 6 → 1이다.
- 같은 run의 다른 실패: `ac51d077` shard 1(3.13)의 `test_seal_backpressure` 두 행과 `14f9c9eb` shard 3(3.13)의 `test_health_checkpoint_thread` 한 행은 a-2b1 이전 tree에서도 같은 꼴로 실패하거나 a-2b1이 root mutex 아래 일을 더하지 않아 일시 실패로 판정됐다(`decision-ci-flake-r21.json`, `-r22.json`). `14f9c9eb` shard 4(3.11)의 `test_seal_mutex` 지연 행은 `decision-ci-flake-r19.json` 행의 두 번째 목격이다. 시간 측정 행의 안정화는 별도 단위에서 진행한다.
- 사슬: 부모는 G1U-CLS 공개 commit `14f9c9eb`(그 아래 a-2b1 `ac51d077`, GF-10 `ae1d14aa`, UI-STALE `7feaaf18`, WRITER `13470007`)다. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮겨 UI-STALE·GF-10·a-2b1·G1U-CLS·이 고침을 함께 올린다. 남은 후속: 시험이 스스로 끝내지 않은 writer 22개(CI를 막지 않음).
- 2파일만 `14f9c9eb` 위에 얹은 tree의 파일별 hash는 공개 준비 기록과 같다. 이 문서를 더한 commit tree는 공개 기록에 적는다.
- 원문 41개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 봉인 | `build/g-p09a/a2b/b1/ci-fix/fix-note.md` | `0afd69f4c38d3597` | 7185 | hash만 | r1 고침 기록(코드 전 봉인) |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix/fix-note-seal.txt` | `a13da58da6f4780c` | 381 | hash만 | r1 봉인 기록 |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note.md` | `c8e1d27d71790a82` | 4805 | hash만 | r2 고침 기록(코드 전 봉인): 물리 close 뒤 retire, CF-03, CF2M |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note-seal.txt` | `8b01f966d2c4be0e` | 387 | hash만 | r2 봉인 기록 |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note-a1.md` | `50c555e9a2559df7` | 4319 | hash만 | r2 보강 1: 첫 꼴이 G17-X-01을 깸, unhold는 기다리지 않음 |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note-a1-seal.txt` | `a760d73b764aacfc` | 421 | hash만 | 보강 1 봉인 기록 |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note-a2.md` | `c4dd99f249513ea0` | 2993 | hash만 | r2 보강 2: lock 시도가 시험 대역과 맞지 않음, _files_closed 표지 |
| 봉인 | `build/g-p09a/a2b/b1/ci-fix-r2/fix-note-a2-seal.txt` | `1b89fd94cafb8290` | 415 | hash만 | 보강 2 봉인 기록 |
| 검토 | `build/g-p09a/a2b/b1/ci-fix/review-codex/review.md` | `3aab39a223ccb217` | 9967 | 아래 원문 | r1 Codex 교차 모델 검토(S1 1: close 중 조기 retire) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/report.md` | `6b159e7d45af8bbd` | 13267 | 아래 원문 | r1 고침 보고(재현·판정·고침) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/tools/anchor_probe.py` | `385f3c6315fc9783` | 3987 | hash만 | 읽기 전용 anchor 탐침 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/tools/writer_probe.py` | `11765c4818d939e1` | 4513 | hash만 | 읽기 전용 writer 생애 탐침 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/work/shard3-plan.json` | `6b4a6d6789555cff` | 2171 | hash만 | shard 3 계획(CI 줄과 같음) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/runs/ci3-repro/summary.json` | `d04c8a79e69b3d42` | 630 | hash만 | ac51d077 shard 3 재현: 3 failed 16592 passed |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/runs/ci3-repro/alive-at-test_maintenance.json` | `b7b3ca8cdad99ad6` | 3354 | hash만 | 재현 중 남은 anchor와 holder |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix/runs/writer-probe/writer-classes.json` | `8dc9f86c0472326f` | 9875 | hash만 | 남긴 writer 생애 분류 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/codex-probe-2c/junit.xml` | `5950723f60962280` | 925 | hash만 | Codex 탐침 원문을 최종 tree에서: 4 passed |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/fix2c-ci3-shard/summary.json` | `92c2e6671a7399b0` | 682 | hash만 | 최종 tree shard 3 전체(CI 순서·flag) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/work/chain-c.txt` | `ddd1dbf7d3bcd8ff` | 317 | hash만 | 최종 tree 직렬 실행 기록(heavy_procs) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/work/mutants.jsonl` | `c31cb3d7a4ef61ac` | 3367 | hash만 | 변이 CF2M-01~08 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/fix2-append-durability/summary.json` | `80d5cc5236b8ab31` | 598 | hash만 | r2 첫 꼴 기록: G17-X-01 1 failed |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/fix2b-append-durability/summary.json` | `c4bb31c247aaf2ce` | 627 | hash만 | 보강 1 꼴 기록: 26 errors(시험 대역) |
| 사후 관찰 | `build/g-p09a/a2b/b1/publish-root/ci-result.json` | `45e4a2e02ccc8e62` | 1469 | hash만 | a-2b1 공개 commit ac51d077 CI 결과 |
| 사후 관찰 | `build/g-p09a/a2b/b1/publish-root/push-record.json` | `0b78f9601955b86b` | 582 | hash만 | a-2b1 공개 push 기록 |
| 판정 | `build/g-p09a/a2b/decisions-r17.json` | `2c85f7c290cbe13e` | 1295 | hash만 | a-2b1 CI 실패 판정과 고침 배정 |
| 판정 | `build/g-p09a/a2b/decisions-r18.json` | `21677ea9898e5aa2` | 1268 | hash만 | r1 수락(S2 잠재), Codex 검토 배정 |
| 판정 | `build/g-p09a/a2b/decisions-r19.json` | `640d9ede7a8ee665` | 1540 | hash만 | Codex S1 채택, r2 배정, a-2b2 풀이 D-3·D-4 |
| 공개 준비 | `build/g-p09a/a2b/b1/publish-root/ci-fail/coreshard34311.log` | `e08811571d0c550c` | 89787 | hash만 | CI shard 3/4 (3.11) log |
| 공개 준비 | `build/g-p09a/a2b/b1/publish-root/ci-fail/coreshard34313.log` | `6a4027c989cddba7` | 89551 | hash만 | CI shard 3/4 (3.13) log |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix/runs/ci3-repro/anchors.jsonl` | `340bbb02f1678c24` | 38928 | hash만 | 재현 anchor 탐침 줄 |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/fix2c-ci3-shard/anchors.jsonl` | `090ea6c417783c3e` | 35391 | hash만 | 최종 tree shard 3 anchor 탐침 줄 |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix-r2/runs/fix2-ci3-shard/junit.xml` | `41df5936a31afc2d` | 2348858 | hash만 | r2 첫 꼴 shard 3 junit(1 failed) |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix-r2/tree-ci-fix-on-14f9c9eb.json` | `5f5a343d9346cd62` | 1082 | hash만 | 정확 tree(14f9c9eb 위) |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix-r2/work/publish-record.json` | `8c8fb091ca1fe63c` | 741 | hash만 | 공개 사슬 기록 |
| 공개 준비 | `build/g-p09a/a2b/b1/ci-fix-r2/ci-fix-publish.diff` | `7274285f8b4692d7` | 12812 | hash만 | 공개 diff |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/ci-fix-r2/report.md` | `5f565b3b70a8c86e` | 9591 | 아래 원문 | CI 고침 r2 보고(shard 3 CI 순서 16606 passed, 변이 CF2M-01~08) |
| 검토 | `build/g-p09a/a2b/b1/ci-fix-r2/review-codex/review.md` | `cc553a31b05d8dd0` | 7448 | 아래 원문 | 교차 모델 재검토 rcy-codex05 ACCEPTABLE S3 0(A2B1-CIF-REV-01 닫힘) |
| 판정 | `build/g-p09a/a2b/decisions-r20.json` | `809526ed4480dc52` | 1232 | hash만 | ci-fix r2 재검토 배정과 a-2b2 병합 풀이 D-5 |
| 판정 | `build/orchestrator-resource/decision-ci-flake-r21.json` | `ba506d8856051b56` | 1015 | hash만 | ac51d077 shard 1 3.13 seal_backpressure 일시 실패 |
| 판정 | `build/orchestrator-resource/decision-ci-flake-r22.json` | `d9263611677fe9bc` | 1233 | hash만 | 14f9c9eb shard 3 3.13 health_checkpoint 일시 실패 |
| 사후 관찰 | `build/g09a-g1u-cls/publish-root/ci-result.json` | `c7daeb0ab8fe2487` | 1066 | hash만 | G1U-CLS 공개 commit CI 결과(같은 shard 3 결함) |

- 공개 파일:
  - `src/recoryn/storage/chunks.py` `994949b8fe667629`
  - `tests/unit/test_maintenance.py` `5c8e3292b5c1f4e0`

## 검토: `build/g-p09a/a2b/b1/ci-fix/review-codex/review.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 1 / S2 0 / S3 0

| ID | 심각도 | 요지 |
|---|---|---|
| A2B1-CIF-REV-01 | S1 | abort의 파일 close가 진행 중인데 unhold가 root use를 retire한다. 실제 close 반환 전에 같은 key의 USE X가 획득된다. |

## 범위와 판정

비작성자 교차 모델 검토다. 보고 `6b159e7d45af8bbd`, 봉인 fix-note `0afd69f4c38d3597`, 판정 a2b r18, CI 실패 기록과 후보 두 파일을 대조했다. 원래 CI 누수와 시험 격리 문제의 분류·순차 경로 수정은 근거와 맞는다. 다만 새 retire 분기의 경쟁에서 물리 종료 전에 use를 해제하므로 현재 후보의 공개 수락을 요청하지 않는다. 심각도·수정 범위·최종 통합은 오케스트레이터가 판단한다.

## A2B1-CIF-REV-01 — 논리 닫힘과 실제 close 반환 사이의 조기 retire

위치: 후보 `src/recoryn/storage/chunks.py:608`의 unhold와 `:736`의 abort, 이어지는 `_close_files`다.

unhold는 `_writers_lock` 아래 capability 없음·`_closed`·seal 진행 중 아님을 읽고, lock 밖에서 `_retire_resource()`를 부른다. 그런데 `_close_files()`는 **파일을 닫기 전에** `_closed = True`를 설정한다. 실제 stream.close는 그 뒤이며, abort는 이 동안 `_operation_lock`을 쥐고 있다. unhold는 그 operation lock이나 물리 close 완료를 확인하지 않는다. 따라서 `_closed`는 이 분기에서 필요한 물리 종료 근거가 아니다.

**재현 순서:**

1. 실제 ChunkWriter를 만들고 PCM을 append한 뒤 hold한다. 실제 root use와 anchor가 있다.
2. 다른 thread에서 abort한다. stream.close 한 곳만 Event에서 멈춘다. `_closed=True`, `_seal_in_progress=False`, 실제 PCM close는 아직 반환하지 않았다.
3. 별도 thread에서 unhold를 부른다. 새 조건이 참이어서 `_resource=None`, use.closed=True가 된다.
4. close를 여전히 멈춘 상태에서 실제 coordination `_try_byte(key, USE_BYTE, exclusive=True)`를 호출하면 X를 획득한다.
5. X를 반환하고 Event를 풀어 실제 close·abort를 끝낸다. 두 thread를 join하고 fixture를 정리한다.

관측: `mode="abort", during_close=true, retired_while_closing=true, exclusive_acquired_while_closing=true, worker_joined=true`다. 이후에는 use도 정상적으로 닫히고 anchor도 시작 사본으로 돌아오므로, 최종 누수 검사만으로는 이 조기 해제 창을 잡을 수 없다.

**독립 분모와 결과:** 종료 동작 abort/seal × unhold 시점 종료 뒤/close 진행 중 = **4칸**이다. 기대는 물리 close가 진행 중이면 use가 살아 있고 X가 실패하며, 종료 후에는 use·anchor를 정리하는 것이다.

| 동작 | unhold 시점 | 결과 |
|---|---|---|
| abort | close 반환 뒤 | PASS |
| seal | close 반환 뒤 | PASS |
| seal | close 진행 중 | PASS: seal_in_progress가 조기 retire를 막고, seal 반환 뒤 capability release가 정리 |
| abort | close 진행 중 | FAIL: use retire·USE X 획득이 close 반환보다 앞섬 |

최종 탐침은 **3 passed, 1 failed, errors/skips 0**이다. 실패는 `unhold retired the root use before the abort close returned` 목표 단언이다. 실제 같은 scope의 birth_close는 모든 칸에서 한 번이었다. 이번 반례는 이중 해제가 아니라 **한 번의 해제가 너무 빠른 것**이다.

원문은 `scratch/test_retire_close_race.py`, 결과는 `scratch/close-race-v2/`와 `scratch/close-race-v2.json`이다. 최초 탐침은 unhold를 주 thread에서 호출했고 같은 실패를 냈다. 안전한 수정이 operation lock에서 기다려도 시험이 막히지 않도록 최종 탐침은 unhold도 별도 thread로 호출한다. 최초 소스는 `_v1.py`, 로그는 `scratch/close-race/`에 보존했으며 중복 집계하지 않았다. 제품 소스 변이가 아니라 실제 파일 close의 지연 주입이다.

**영향·한계:** 원래 결함은 실제 종료 뒤 use가 남는 fail-closed 가용성 문제였다. 이번 반례는 반대로 종료 I/O가 남아 있는데 root use와 참여자가 사라져 배타적 사용 권한이 가능해지는 수명 경계 위반이다. 그래서 S1로 제안한다. 실제 C1/복원 실행이나 데이터 손실은 시험하지 않았다. 현재 recording sealer의 정상 순차 호출에서 같은 overlap이 발생한 것을 증명한 것도 아니다. public writer 수명 API의 abort/unhold 경쟁에서 실제 use와 OS 잠금 보호가 일찍 풀린다는 사실을 검증했다. C1 제품 호출이 아직 없다는 기존 노출 한계도 유지한다.

**수정 요구:** 물리 close가 완료되기 전에는 retire할 수 없도록 writer operation과 동기화하거나 완료 상태를 별도로 검증한다. `_closed`만 완료 근거로 사용하지 않는다. 기다림은 기존 주석의 root/registry lock 아래 대기 금지 규칙을 지킨다. 네 순차 CF 행을 유지하고 위 abort close 경쟁을 회귀 공간에 추가한다.

## 나머지 조건·시험 격리 대조

- CF-01a의 hold→abort→unhold와 CF-01b의 seal 실패→abort→unhold 순차 길은 새 retire 분기로 끝난다. CF-01c의 성공 seal은 기존 capability.release→`_release` 경로가 정리한다. CF-01d의 열린 writer는 `_closed=False`라 unhold에서 retire하지 않고 뒤 abort가 정리한다. 이 네 행을 포함한 후보 유지보수 단위 모듈은 독립 실행에서 62행 모두 통과했다.
- 성공 capability는 `_writers_lock` 아래 `_capability is sealed`를 확인한 승자만 제거·retire한다. 새 분기의 문제는 capability가 없는 abort close 진행 중을 완료로 읽는 데 있다. seal 진행 중 검사는 실제 seal close 경쟁에서는 효과가 있었다.
- 세 시험의 시작 사본 비교는 자체 새 key의 anchor 누수를 여전히 잡는다. 각 시험이 여는 key는 앞 holder와 다른 파일·별도 control 경로이며, 종료 시 전체 key 집합이 시작 사본과 같고 앞 holder key가 남아 있음을 확인한다. 전역을 clear하거나 기존 holder를 대신 정리하지 않는다.
- 작성자 CFM-05 JUnit을 직접 읽어 세 시험 각각 `[alone]`·`[foreign]` **6칸 모두 `assert set(c._anchors) == before`에서 AssertionError**인 것을 확인했다. CF-01 네 칸도 실패해 총 10개 failure, error 0이다. 따라서 사본 비교가 단순히 누수를 무시하도록 약화됐다는 근거는 없다.
- CFM-04의 foreign 세 칸은 전역 비움 가정을 되살리면 실패한다. CFM-01·02·03은 각각 누수 재도입·열린 writer 조기 retire·held abort 조기 retire를 겨눈다. 모두 기록상 목표 failure·error 0이며 이번 검토에서 새 변이는 실행하지 않았다. 이 다섯 변이는 close 진행 중의 `_closed` 창을 직접 겨누지 않는다.

## CI 재현 대표성

CI 원문 coreshard34311.log의 CI-SHARD 줄은 49파일, weight 2276.6, weights `05e9e1189ad53911`, commit ac51d077이다. 작성자 shard 계획과 args 파일이 같은 49개·같은 순서이고 test_maintenance는 41번째임을 대조했다. 실제 CI와 로컬 재현의 실패 세 node도 일치한다.

작성자 원 JUnit은 재현 16595개 중 3 실패·16592 통과, 수정 16602개 전부 통과·error/skip 0이다. 증가 7개는 CF-01 넷과 기존 세 시험의 foreign 매개변수 셋에 대응한다. 시작 anchor가 6→1인 원 JSON도 확인했다. 같은 hold→abort→unhold 제품 누수 다섯과 시험 소유 writer 하나를 분리한 설명은 이 자료와 맞는다.

CF-02의 live foreign holder는 앞 시험 잔류가 있어도 세 단위 시험이 자기 효과만 검증한다는 순서 재현이다. CF-01은 그와 별개로 실제 held writer use 수명을 검증한다. 두 층을 구분하는 구조는 타당하다. 22개 시험 소유 writer의 후속 정리는 이미 판정 r18에 남아 있으므로 이번 범위에서 고치거나 새 지적으로 세지 않았다.

## 변경 범위·정확 tree·독립 실행

- 14f9c9eb의 Git tree를 독립 재계산한 뒤 후보 두 경로의 blob만 바꿔 제출 tree `7a33416aed5800f0a73cc94e1817deb9c497d509`와 같음을 확인했다. 651파일 중 **변경 2개, +91/-7**이며 제품 +6/-1·시험 +85/-6이다. 독립 생성한 unified diff도 ci-fix-publish.diff와 일치한다.
- 해당 두 base 파일은 ac51d077과 bytes가 같다. G1U-CLS 사슬 변경이 이 수정의 바탕을 바꾸지 않았다는 설명도 맞는다. 실제 실행 tree는 14f9c9eb archive + hash 대조한 두 후보 파일이다.
- manifest의 명시 경로 **98개 hash가 모두 일치**한다. 감사는 `scratch/audit.py`·`scratch/audit.json`, 입력은 `scratch/inputs.json`이다. 원 CI·전체 shard·변이 실행은 기록을 읽었고 다시 실행하지 않았다.

| 독립 실행 | 결과 | 시작 커밋 여유 GiB | 경과 초 |
|---|---|---:|---:|
| tests/unit/test_maintenance.py | 62 passed | 22.232 | 2.70 |
| close-race-v2, 네 경쟁·대조 칸 | 3 passed, 1 failed | 22.198 | 1.46 |

모든 pytest는 한 번에 모듈 하나였다. TMP/TEMP·basetemp·LOCALAPPDATA·저장소·로그는 배정 scratch 안이다. 매번 커밋 여유 3 GiB 이상을 확인했고 실행 후 소유 Python 직접 자식 잔류는 0이다. 실제 close·unhold thread도 finally에서 해제·join했다. 정상 62행과 목표 경쟁 실패를 합쳐 성공으로 집계하지 않았다.

## 후속 게이트·운영

수정 후보에서 이 조기 해제 반례를 먼저 닫고, a-2b2 r3의 chunks.py·test_maintenance.py 병합 뒤 정확 쌓기로 HEAVY를 해야 한다는 판정 r18의 조건은 유지한다. 독립 CRLF·전체 shard·3.11 CI·실장비·전원 장애는 이번에 실행하지 않았다. Git 쓰기·네트워크·자동 메모리·제품 수정·다른 세션 제어는 0이며 파일은 지정 경로로 읽고 쓰기는 이 review-codex 안으로 제한했다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/ci-fix/report.md`

REVIEW_READY — a-2b1 CI shard 3 고침(rcy-claude-pa, root 판정·배정 r677 = a2b `decisions-r17.json` `2c85f7c2`, HEAVY 슬롯)

- **입력:** `publish-root/ci-result.json` `45e4a2e0`, CI log `ci-fail/coreshard34311.log`·`34313.log`
- **작성 이력:** a-2b1 작성자다. 자기 최종 승인 아님. 비작성자 검토와 공개 판정은 root가 한다.
- **shard 1(3.13)의 test_seal_backpressure 2:** root 하위 검토자 몫이라 보지 않았다.
- **Git 쓰기 0:** 읽기 전용 `rev-parse`·`ls-tree`·`archive`·`show`·`grep`(commit 대상)·`check-attr`·`merge-base`·`interpret-trailers --parse`만 썼다.

# a-2b1 CI shard 3 고침

## 1. 결론

- **판정: 제품 누수가 주원인이다(제안 S2, 잠재·fail-closed). 시험 격리 결함도 함께 있다.**
- **CI 순서 재현:** test_maintenance 시작 때 남은 anchor 6이 CI와 같다.
  - 그중 5개는 **녹음 sealer 길의 `ChunkWriter`가 close(abort) 뒤에도 library root use를 놓지 않은 제품 누수**다.
  - 1개는 시험이 살아 있는 writer를 버린 시험 격리 결함이다.
- **고침:**
  - 제품 `ChunkWriter.unhold()` +6/−1: hold 중 미뤄진 retire를 마친다.
  - 시험 test_maintenance 세 시험 +85/−6(CF-01 행 포함): 전역 등록부 비움 대신 시험 시작 때 사본과 비교한다.
- **결과:** 고친 tree에서 CI shard 3 전체(49파일, CI 순서·flag)가 **16602 passed, failure·error·skip 0**이다. 고침 전 재현은 3 failed, 16592 passed였다.

## 2. 재현(`ac51d077` 정확 tree, heavy_procs 래퍼, 잔류 0)

- **shard 계획:** 이 tree의 `scripts/ci_shard.py plan --shard 3/4`로 셌다(`work/shard3-plan.json` `6b4a6d67`).
  - 49파일, weight 2276.6, weights `05e9e1189ad53911`다. CI log 246행의 `CI-SHARD 3/4` 줄과 같다.
  - test_maintenance는 41번째다.
- **실행:** 한 pytest process에서 CI flag(`-q -p no:cacheprovider -W error::ResourceWarning --durations=50 --cov=recoryn --cov-branch --cov-report=`)로 돌렸다. 저장소 ini는 그대로다.
- **결과(`runs/ci3-repro`, 1335.5 s):** **3 failed, 16592 passed.** CI(3.11·3.13)와 같은 세 시험, 같은 수다.

## 3. 판정 근거(읽기 전용 탐침)

- `tools/anchor_probe.py`는 시험마다 남은 anchor, holder use, 그 소유 객체 상태를 기록했다.
- `tools/writer_probe.py`는 `ChunkWriter`의 `__init__·_cleanup_failure·abort·hold·unhold·_release·_retire_resource`를 통과형으로 감싸 생애를 기록했다.
- 둘 다 상태 변경 0이다.

| 남긴 시험(shard 순서) | holder | writer 생애 | 판정 |
|---|---|---|---|
| e2e `test_recording_control::test_rotation_failure_releases_writer_for_prefix_recovery` | CHUNK_WRITER, use_closed False, 소유 writer `_closed` True | `hold → abort → unhold`, retire 0 | **제품 누수** |
| integration `test_health_checkpoint_thread::test_a_deletion_close_ends_the_health_thread` | 같음 | 같음 | **제품 누수** |
| integration `test_unfinished_recovery::test_storage_failure_cause_chain[G04-F2-rotation-seal-failure]` | 같음(writer는 이미 수거됨) | 같음 | **제품 누수** |
| ui `test_gsp01b_safe_reads_ui::test_l_accepted_time_label[GSP01B-L08]`·`[L09]` | 같음(g16-policy4) | 같음 | **제품 누수** 2 |
| unit `test_append_durability::test_continuation_owner_close_cannot_reuse_an_open_library_receipt` | CHUNK_WRITER, use_closed False | 호출 0(버림) | 시험 격리 |

- 기록: `runs/ci3-repro/alive-at-test_maintenance.json`, `runs/writer-probe/writer-classes.json`

### 3.1 제품 누수의 길

1. `recording.py:_seal_loop`이 `item.hold()` 뒤 `item.seal()`을 부르고, seal이 실패한다.
2. `except`의 `item.abort()`는 held면 retire를 미룬다(`chunks.py` `abort`: `if not held: _retire_resource()`).
3. `finally`의 `item.unhold()`는 capability가 있을 때만 release(→ retire)했다.
4. 그래서 실패한 seal 뒤 **library root key의 CHUNK_WRITER use(USE byte S)와 anchor handle이 process 끝까지 남았다.**

- 제품에서 `ChunkWriter`를 쓰는 곳은 `recording.py` 하나다. writer 고리의 실패 정리는 hold 없이 `abort()`하므로 retire된다. 결함은 sealer의 hold 길뿐이다.
- **영향:**
  - 녹음 중 chunk seal이 한 번 실패하면(저장 오류, rotation 실패, 봉인 중 삭제) 그 library root key에 S가 남는다.
  - 그래서 X가 필요한 유지보수(C1·재개·복원)는 그 process에서, 다른 process에서도(OS byte lock) 앱을 닫을 때까지 BUSY다.
  - 데이터 손실과 잘못된 권한은 0이다(fail-closed).
  - 지금은 C1 제품 호출이 0이다. 그래서 사용자에게 보이는 영향은 a-3 유지보수가 공개될 때 생긴다.
- **심각도는 S2로 제안한다.** 판정은 root가 한다.

### 3.2 시험 격리(고치지 않고 기록)

- shard 3 안에서 소유자인 시험이 writer를 끝내지 않은 경우가 고친 뒤에도 22개 남는다(세션 끝 기준).
  - test_maintenance 앞: `test_append_durability`의 하나
  - 뒤: `test_seal_phases`·`test_storage`
  - 유형: 실패 뒤 `abort()` 0이 11, 살아 있는 writer를 버림이 13(writer 탐침 부분 실행 기준)
- **계약:** writer use는 seal 해제나 abort로 끝난다. 그래서 이것은 시험 쪽 누락이다.
- 지금 전역 등록부를 단언하는 곳은 test_maintenance 세 시험뿐이고, 그 셋은 F-2로 시험 국소가 됐다. 그래서 CI는 막히지 않는다.
- 그 시험들에 abort·close를 더하는 일은 다른 단위 소유라 후속 정리로 남긴다.

## 4. 고침(`fix-note.md` `0afd69f4`, 08:17:29Z 봉인, 후보 파일을 쓰기 전)

- **`src/recoryn/storage/chunks.py`(+6/−1):** `unhold()`가 hold를 푼 뒤 retire한다.
  - 조건: capability가 없고, 닫혔고(`_closed`), seal이 진행 중이 아니다.
  - 그때 `_retire_resource()`를 부른다(idempotent).
  - 바뀌지 않는 것: hold 없는 abort, hold 중 성공 seal의 capability release, hold 중 abort의 미룸, 열린 writer의 unhold
- **`tests/unit/test_maintenance.py`(+85/−6):**
  - 세 시험(`test_s0_shared_bytes_count_in_one_process`, `test_s1_parent_replaced_before_the_pin_is_busy_without_rebind`, `test_release_all_keeps_releasing_after_an_unlock_failure`)이 시작 때 `set(c._anchors)` 사본을 잡고, 끝에서 사본과 같음을 단언한다.
  - `earlier_holder` fixture(`alone`·`foreign`)가 다른 key의 USE byte S를 시험 내내 쥔다. shard에서 앞 시험이 남긴 live holder의 결정적 대역이고, 순서 재현 행(CF-02)이다.
  - 새 `test_held_writer_retires_at_unhold[CF-01a~d]`
    - a: hold → abort → unhold
    - b: hold → 게시 때 FileExistsError로 seal 실패 → abort → unhold
    - c: hold → seal 성공 → unhold
    - d: 열린 writer의 unhold는 retire 0, 뒤의 abort가 retire
  - 각 칸이 `_resource`, use.closed, participant 제거, 그 root anchor 유무를 단언한다.
- **node:** 55 → 62(+7)

## 5. 정확 tree(`tree-ci-fix-on-14f9c9eb.json` `4d50d80b`, `.md` `bd86106b`, make_unit_publish 형식)

- `base_commit` `14f9c9eb`(G1U-CLS), `base_tree` `12791dcd…`, `method_proven_on_base` true, `overlays[0].dir` = 이 폴더 `candidate`(files 2)
- **`tree` `7a33416aed5800f0a73cc94e1817deb9c497d509`**, 651 files, changed 2, +91/−7
- **사슬 단언(`tools/build_publish.py` `e02ec2c1`):**
  - `14f9c9eb`의 부모는 `ac51d077`이고, 그 부모는 `ae1d14aa`다.
  - 두 파일 blob이 CI commit `ac51d077`과 `14f9c9eb`에서 같다(G1U-CLS는 이 두 경로를 바꾸지 않음).
- 실행 tree(`runs/trees/fix-lf`, `tools/tree.py`)의 tree id도 같다.
- **공개 diff:** `ci-fix-publish.diff` `5b4d2897`(175줄). 기록은 `work/publish-record.json` `325ece7c`다.

## 6. 실행(한 번에 pytest 하나, 모두 heavy_procs 래퍼, 각 시작 commit 여유 ≥ 3 GiB, 매번 `heavy_procs check --owner pa` 0)

| 실행 | tree | 결과(junit) | 시작 여유 | 시간 |
|---|---|---|---|---|
| (탐침 확인) `test_device_policy_ui` + `test_maintenance` | ac51-lf | 387 passed | 21.34 GiB | 32.2 s |
| **CI shard 3 재현**(49, CI 순서·flag, 탐침) | ac51-lf | **3 failed**, 16592 passed | 22.13 | 1335.5 s |
| 순서 부분 재현(남긴 6 node + seal_phases + storage + maintenance, writer 탐침) | ac51-lf | 3 failed, 201 passed | 21.70 | 26.1 s |
| ruff·format·mypy strict | fix-lf | 0 / 311 files / 0(110 files) | 20.79 | 9.0 s |
| `tests/unit/test_maintenance.py` | fix-lf | **62 passed** | 20.86 | 2.8 s |
| 같은 모듈 | fix-crlf | **62 passed** | 20.80 | 3.0 s |
| 순서 부분 재현(같은 node) | fix-lf | **211 passed** | — | 25.1 s |
| `tests/unit/test_storage.py` | fix-lf | 94 passed | 21.27 | 7.5 s |
| `tests/unit/test_seal_phases.py` | fix-lf | 49 passed | 21.35 | 3.4 s |
| `tests/unit/test_append_durability.py` | fix-lf | 52 passed | 21.33 | 2.0 s |
| `tests/e2e/test_recording_control.py` | fix-lf | 7 passed | 21.15 | 2.4 s |
| `tests/integration/test_unfinished_recovery.py` | fix-lf | 63 passed | 21.26 | 192.4 s |
| `tests/integration/test_health_checkpoint_thread.py` | fix-lf | 53 passed | 21.17 | 403.8 s |
| `tests/ui/test_gsp01b_safe_reads_ui.py` | fix-lf | 94 passed | 21.25 | 41.4 s |
| **CI shard 3 전체**(49, CI 순서·flag, 탐침) | fix-lf | **16602 passed** | 21.21 | 1328.1 s |

- 고친 tree의 모든 실행은 failures 0, errors 0, skipped 0이다.
- **남은 anchor(탐침, shard 순서로 자름):**
  - test_maintenance 시작 때: 재현 6 → 고침 **1**(시험 격리 하나)
  - 세션 끝: 27 → 22(제품 누수 5가 사라짐)
- **부분 재현 분류:** 고친 tree에서 `hold → abort → unhold` 누수 0이다. 남은 것은 시험 격리 유형뿐이다(`runs/fix-order-subset/writer-classes.json`).
- `work/chain.txt`의 tail 칸은 summary가 여러 줄 JSON이라 비어 있다. 결과는 각 `runs/<label>/summary.json`·`junit.xml`에 있다.

## 7. 변이(`work/mutants.jsonl` `05128c0a`, 각 변이 tree에서 test_maintenance 한 번, heavy_procs 아래)

| ID | 결함 | 판정 | 죽인 행 |
|---|---|---|---|
| CFM-01 | unhold의 retire 뺌(= `ac51d077`) | KILLED | CF-01a, CF-01b |
| CFM-02 | unhold가 닫힘 검사 없이 retire | KILLED | CF-01d |
| CFM-03 | hold 중 abort도 retire | KILLED | CF-01a, CF-01b |
| CFM-04 | 세 시험 단언을 전역 비움으로 되돌림 | KILLED | 세 시험 `[foreign]` |
| CFM-05 | `_ByteLock.release`가 마지막 holder에도 anchor를 등록부에서 빼지 않음 | KILLED | 세 시험 `[alone]`·`[foreign]`, CF-01a~d |

- 5/5 KILLED, INVALID 0이다.
- CFM-05는 사본 비교로 바꾼 단언이 진짜 anchor 누수를 여전히 잡음을 보인다.
- 변이 tree와 overlay는 끝나고 지웠다.

## 8. 공개 재료

- **`sources.txt`** `e27df31d`(`범주|경로|메모`, `work/sources.json` `ee76dc87`): 23개다.
  - 봉인 2, 구현 2(두 탐침), HEAVY 보고 8, 사후 관찰 2, 판정 1
  - 공개 준비 8(hash만): CI log 둘, 탐침 줄, tree 기록, 사슬 기록, diff
  - tree 파일 사본과 `candidate/`·`trees/` 경로는 도구가 거부한다. 이 보고 자신은 뺐다.
- **`commit-message.txt`** `cc14c560`:
  - 제목 "fix: retire a held chunk writer's root use when it is unheld"(60자)
  - 가장 긴 줄 69자, ASCII, CR 0
  - `interpret-trailers --parse` 0 bytes, 'claude'·'codex'·'rcy-'·Co-authored·Signed-off·generated 0

## 9. root가 볼 것

1. **심각도:** 제품 누수를 S2(잠재, fail-closed 가용성)로 제안한다. a-3 유지보수가 공개되기 전에 고쳐져야 한다.
2. **a-2b2 r3와의 겹침:** a-2b2 r3 후보는 `src/recoryn/storage/chunks.py`(D-2 `_write_batch`)와 `tests/unit/test_maintenance.py`를 바꾼다. 이 고침 commit 위로 a-2b2를 올릴 때 두 파일을 3-way해야 한다.
   - chunks.py는 `unhold`와 `_write_batch`가 떨어져 있어 충돌이 나지 않을 것으로 보인다(아직 실행하지 않음).
   - test_maintenance.py는 a-2b2가 크게 바꾼다. 세 시험과 fixture 자리의 충돌을 확인해야 한다.
3. **시험 격리 22:** 다른 단위의 시험(`test_storage`·`test_seal_phases`·`test_append_durability`)에서 abort·close가 빠졌다. 후속 정리를 권한다. 지금 CI를 막지는 않는다.
4. **3.11 실제 확인:** 이 PC에 3.11 pytest 환경이 없다. 고친 commit의 CI가 실제 확인이다.

## 10. 산출(`build/g-p09a/a2b/b1/ci-fix/`)

| 파일 | 내용 |
|---|---|
| `report.md` | 이 보고 |
| `fix-note.md`·`fix-note-seal.txt` | 고침 기록과 봉인 |
| `candidate/`(2, `files.txt`), `ci-fix-publish.diff`, `tree-ci-fix-on-14f9c9eb.json`·`.md` | 공개 bytes·diff·정확 tree |
| `sources.txt`, `commit-message.txt`, `work/`(shard 계획·args·사슬·변이·chain·sources 기록) | 공개 재료·기록 |
| `tools/` | tree·run·anchor_probe·writer_probe·analyze_probe·classify_writers·mutants·build_publish·sources·chain.sh |
| `runs/` | 실행 기록 스물(재현 셋·고침 열둘·변이 다섯), `trees/ac51-lf`·`fix-lf`·`fix-crlf` |
| `sha256.txt` | sha256 |

- **운영:**
  - Git 쓰기·자동 메모리 쓰기·하위 에이전트·`build/` 재귀 검색 0
  - 임시 파일은 `scratch/`만 썼다(basetemp·TEMP·LOCALAPPDATA·변이 overlay). 모두 지웠다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/ci-fix-r2/report.md`

REVIEW_READY — a-2b1 CI 고침 r2(rcy-claude-pa, root 판정 r695 = a2b `decisions-r19.json` `640d9ede`)

- **입력:** Codex 교차 모델 검토 `b1/ci-fix/review-codex/review.md` `3aab39a2`(S1 1: A2B1-CIF-REV-01)
- **재검토:** 같은 Codex. 자기 최종 승인 아님.
- **Git 쓰기 0:** 읽기 전용 `rev-parse`·`ls-tree`·`archive`·`show`·`check-attr`·`merge-base`·`interpret-trailers --parse`만 썼다.

# a-2b1 CI 고침 r2

## 1. 결론

- **S1(close 진행 중 조기 retire)을 닫았다.**
  - `_close_files()`가 stream close를 **반환한 뒤**(finally) `_writers_lock` 아래에서 `_files_closed`를 세운다.
  - `unhold()`는 `_closed` 대신 이 표지로만 retire한다. 기다리지 않고, operation lock을 건드리지 않는다.
  - close가 진행 중이면 그 operation이 끝난 뒤 retire한다(abort의 기존 hold 없음 retire, seal의 capability release).
  - `_retire_resource()`의 scope 교환은 `_writers_lock` 아래에서 한다. 그래서 이중 retire는 0이다.
- **Codex의 4칸을 결정적 행 CF-03으로 넣었다.** Codex 탐침 원문도 최종 tree에서 4 passed다.
- **고친 tree 결과:**
  - CI shard 3 전체(49, CI 순서·flag): **16606 passed, failure·error·skip 0**
  - 영향 모듈 일곱 모두 통과
  - 변이 CF2M-01~08 모두 KILLED
- **이력(숨기지 않음):** 최종 꼴 전에 두 꼴이 기존 시험을 깼다. 그때마다 규칙을 보강으로 봉인한 뒤 다시 만들었다(§3).

## 2. 봉인

| 봉인 | 시각(UTC) | sha256 | 내용 |
|---|---|---|---|
| `fix-note.md` | 09:10:57 | `c8e1d27d` | R2-1(unhold가 operation lock을 기다림, 원자적 교환), R2-2 CF-03 4칸, R2-3 변이, R2-4 실행 |
| `fix-note-a1.md` | 09:49:08 | `50c555e9` | 첫 꼴이 G17-X-01을 깸. unhold는 기다리지 않음(비차단 lock 시도), CF-03 기대 바꿈, CF2M-07 |
| `fix-note-a2.md` | 09:50:49 | `c4dd99f2` | 보강 1 꼴이 시험 대역과 맞지 않음. `_files_closed` 표지, operation lock 사용 0, CF2M-01·07·08 정의 |

## 3. 지나온 꼴(실행 기록은 지우지 않음)

| 꼴 | 규칙 | 관측 | 기록 |
|---|---|---|---|
| r2 첫 꼴 | unhold가 `with self._operation_lock, _writers_lock:`(기다림) | test_maintenance 66 passed, Codex 탐침 4 passed였다. 하지만 **G17-X-01 `test_unhold_during_readback_keeps_the_inflight_seal_active` 실패**(단독 1 failed·51 passed, shard 3 1 failed·16605 passed). seal 읽기 확인 중 unhold가 seal을 기다려 시험의 5 s 대기가 끝났다 | `runs/fix2-*`, `runs/codex-probe` |
| 보강 1 꼴 | unhold가 `acquire(blocking=False)` 시도 | test_maintenance 66 passed. 하지만 **test_append_durability G17-W 26 errors**(`ObservedLock` 시험 대역에 `acquire` 없음) | `runs/fix2b-*` |
| **보강 2 꼴(최종)** | `_files_closed` 표지, operation lock 사용 0 | 아래 §5 모두 통과 | `runs/fix2c-*`, `runs/codex-probe-2c` |

## 4. 바뀐 것(`candidate/`, r1 대비)

- **`src/recoryn/storage/chunks.py`(`14f9c9eb` 대비 +22/−8)**
  - `__init__`: `_files_closed = False`
  - `_retire_resource`: `with _writers_lock:` 아래에서 scope 교환, `_birth_close`는 lock 밖
  - `unhold`: 한 `_writers_lock` 안에서 hold를 풀고, `_sealing` 재설정(바뀌지 않음), `retire = capability 없음 ∧ _files_closed ∧ not _seal_in_progress`를 정한다. lock 밖에서 release 또는 retire한다.
  - `_close_files`: close 고리를 `try`로 감싸고 `finally`에서 `_writers_lock` 아래 `_files_closed = True`
- **`tests/unit/test_maintenance.py`(`14f9c9eb` 대비 +174/−6):** r1 행(CF-01·CF-02, 세 시험 사본 비교)에 더해 `test_unhold_retires_only_after_the_close_returns[abort|seal × after-close|during-close]`(CF-03)
  - writer의 PCM stream close 한 곳을 Event로 멈춘다. 종료 동작과 unhold를 다른 thread에서 돌린다.
  - **close 진행 중:** unhold는 곧바로 끝나고 use는 살아 있다. 같은 key의 `_try_byte(USE, exclusive=True)`는 None이다.
  - **푼 뒤:** retire되고, 그 scope의 `_birth_close`는 1회다. 다시 abort·unhold해도 1회이고, anchor는 시작 사본과 같다.
  - `threading`은 함수 안에서 import했다. import 묶음은 r1 그대로이고, 판정 r19의 D-3 충돌 꼴은 바뀌지 않는다.
  - node는 62 → 66이다.

## 5. 실행(한 번에 pytest 하나, heavy_procs 래퍼 또는 단일 모듈, 각 시작 commit 여유 ≥ 3 GiB, 매번 잔류 0)

| 실행 | tree | 결과(junit) | 시작 여유 | 시간 |
|---|---|---|---|---|
| ruff·format·mypy strict | fix2c-lf | 0 / 311 files / 0(110 files) | 21.82 GiB | 8.6 s |
| `tests/unit/test_maintenance.py` | fix2c-lf | **66 passed** | 21.88 | 2.1 s |
| 같은 모듈 | fix2c-crlf | **66 passed** | 21.93 | 2.4 s |
| Codex 탐침 원문(`review-codex/scratch/test_retire_close_race.py`, 같은 배치) | fix2c 사본 | **4 passed**(close 중 조기 retire·X 획득 모두 false) | — | 1.0 s |
| `tests/unit/test_append_durability.py` | fix2c-lf | **52 passed**(G17-X-01 포함) | 21.91 | 1.6 s |
| `tests/unit/test_storage.py` | fix2c-lf | 94 passed | 21.97 | 6.9 s |
| `tests/unit/test_seal_phases.py` | fix2c-lf | 49 passed | 21.63 | 2.9 s |
| `tests/e2e/test_recording_control.py` | fix2c-lf | 7 passed | 21.50 | 2.0 s |
| `tests/integration/test_unfinished_recovery.py` | fix2c-lf | 63 passed | 21.66 | 205.3 s |
| `tests/integration/test_health_checkpoint_thread.py` | fix2c-lf | 53 passed | 21.90 | 363.3 s |
| `tests/ui/test_gsp01b_safe_reads_ui.py` | fix2c-lf | 94 passed | 21.59 | 38.0 s |
| **CI shard 3 전체**(49, CI 순서·flag, anchor 탐침) | fix2c-lf | **16606 passed** | 21.92 | 1274.8 s |

- 위 모두 failures 0, errors 0, skipped 0이다(junit을 직접 셌다. 래퍼 rc만 보지 않았다).
- **shard 계획:** 고친 tree에서 다시 셌다. r1·CI와 같은 49파일·같은 순서다.
- **test_maintenance 시작 때 남은 anchor:** 1(r1과 같은 시험 격리 하나)

## 6. 변이(`work/mutants.jsonl` `c31cb3d7`, 각 변이 tree에서 test_maintenance 한 번, heavy_procs 아래)

| ID | 결함 | 판정 | 죽인 행 |
|---|---|---|---|
| CF2M-01 | unhold가 `_closed`로 retire(= r1) | KILLED | CF-03 abort-during |
| CF2M-02 | unhold의 retire 뺌 | KILLED | CF-01a·b, CF-03 abort-after |
| CF2M-03 | unhold가 닫힘 검사 없이 retire | KILLED | CF-01d, CF-03 abort-during |
| CF2M-04 | hold 중 abort도 retire | KILLED | CF-01a·b |
| CF2M-05 | 세 시험 단언을 전역 비움으로 | KILLED | 세 시험 `[foreign]` |
| CF2M-06 | `_ByteLock.release`가 anchor를 빼지 않음 | KILLED | 세 시험 6칸, CF-01 4, CF-03 4 |
| CF2M-07 | unhold가 operation lock을 기다림(= r2 첫 꼴) | KILLED | CF-03 abort-during·seal-during, **G17-X-01** |
| CF2M-08 | `_files_closed`를 close 전에 세움 | KILLED | CF-03 abort-during |

- 8/8 KILLED, INVALID 0이다.
- scope 교환의 원자성은 결정적 행이 없어 변이를 만들지 않았다(봉인 R2-3). CF-03의 "`_birth_close` 1회"가 순차 이중 호출을 가른다.

## 7. 정확 tree(`tree-ci-fix-on-14f9c9eb.json` `5f5a343d`, `.md` `acf0f32f`, make_unit_publish 형식)

- `base_commit` `14f9c9eb`, `base_tree` `12791dcd…`, `method_proven_on_base` true, `overlays[0].dir` = 이 폴더 `candidate`(2)
- **`tree` `c1b39b5afb6969e6f264218eb0784bc2b709e5f9`**, 651 files, changed 2, +196/−14
- 실행 tree(`runs/trees/fix2c-lf`)의 tree id도 같다.
- 두 파일 blob은 CI commit `ac51d077`과 `14f9c9eb`에서 같다.
- **공개 diff:** `ci-fix-publish.diff` `7274285f`(306줄). 기록은 `work/publish-record.json` `8c8fb091`이다.

## 8. 공개 재료

- **`sources.txt` `c0483a52`(`work/sources.json` `b29de3d2`):** 35행이다.
  - 봉인 8(r1 둘, r2 셋과 그 봉인 기록), 검토 1(Codex r1), 구현 3, HEAVY 보고 10(지나온 두 꼴의 실패 기록 포함), 사후 관찰 2, 판정 3(r17·r18·r19), 공개 준비 8(hash만)
  - tree 사본과 `candidate/`·`trees/` 경로는 0이다.
- **`commit-message.txt` `e8b1907c`:**
  - 제목은 r1과 같다. 본문에 "기다리지 않음, 닫는 operation이 retire, 한 번만"을 더했다.
  - 가장 긴 줄 69자, ASCII, CR 0
  - `interpret-trailers --parse` 0 bytes, 금지 낱말 0

## 9. root가 볼 것

1. **G17-X-01 계약:** 이 계약(seal 확인 중 unhold는 곧바로 돌아오고 writer는 활성)이 r2 첫 꼴을 막았다. 최종 꼴은 그 계약과 Codex의 수명 경계를 함께 만족한다.
2. **a-2b2 3-way:** 이 bytes(`candidate/`)로 판정 r19의 D-3·D-4를 적용해 다시 한다(`b2/heavy-r3/tools/build_stack.py`가 r2 후보를 본다).
3. **3.11 실제 확인:** 이 PC에 없다. 고친 commit의 CI다.

## 10. 산출(`build/g-p09a/a2b/b1/ci-fix-r2/`)

| 파일 | 내용 |
|---|---|
| `report.md` | 이 보고 |
| `fix-note*.md`·`*-seal.txt` | 봉인 셋 |
| `candidate/`(2, `files.txt`), `ci-fix-publish.diff`, `tree-ci-fix-on-14f9c9eb.json`·`.md` | 공개 bytes·diff·정확 tree |
| `sources.txt`, `commit-message.txt`, `work/` | 공개 재료·기록 |
| `tools/` | tree·run·anchor_probe·analyze_probe·mutants·build_publish·sources·chain(·chain-c).sh |
| `runs/` | 실행 기록(지나온 꼴 포함), `trees/fix2-lf`·`fix2-crlf`·`fix2b-lf`·`fix2c-lf`·`fix2c-crlf` |
| `sha256.txt` | sha256 |

- **운영:**
  - Git 쓰기·자동 메모리 쓰기·하위 에이전트·`build/` 재귀 검색 0
  - 임시 파일은 이 폴더 `scratch/`만 썼다(Codex 탐침 tree 사본 포함). 모두 지웠다.
  - 처음 사본 삭제는 셸 위치가 그 안이라 실패했고, 위치를 옮겨 지웠다.

## 검토: `build/g-p09a/a2b/b1/ci-fix-r2/review-codex/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

| ID | 심각도 | 재확인 결과 |
|---|---|---|
| A2B1-CIF-REV-01 | S1 → 닫힘 | 물리 close 진행 중에는 use를 유지하고, close 반환 뒤 정리한다. unhold는 진행 중 seal을 기다리지 않는다. |

비작성자 교차 모델 재검토다. 보고 `5f565b3b70a8c86e`, root decisions-r20 `809526ed4480dc52`, 최초 fix-note와 보강 a1·a2, 후보 두 파일·공개 diff·정확 tree·변이 및 실패 이력의 원문을 지정 경로로 대조했다. 새 결함은 발견하지 못했다. 최종 수락·공개·통합은 오케스트레이터가 한다.

`_closed`는 기존처럼 close 전에 서지만 새 `_files_closed`는 PCM·journal의 close 시도 뒤 finally에서 `_writers_lock` 아래 선다. unhold는 같은 lock 아래 hold를 풀고 capability 없음·files_closed·seal 진행 중 아님을 읽는다. operation lock을 기다리거나 비차단 acquire 규약에 의존하지 않는다. 따라서 abort의 물리 close가 아직 진행 중이면 retire하지 않고 바로 돌아온다. 닫는 abort는 뒤에서 풀린 hold를 보고 retire한다. 반대로 abort가 hold를 본 뒤 unhold가 오면 files_closed가 이미 참이라 unhold가 retire한다. 두 쪽이 모두 retire하려 해도 scope를 `_writers_lock` 아래에서 교환하므로 같은 scope를 넘기는 승자는 하나다. `_birth_close`는 lock 밖이다.

seal에서는 파일 close 뒤에도 readback·게시가 남으므로 `_seal_in_progress`가 추가 경계다. 그동안 unhold가 와도 use를 유지하고, 성공하면 capability release가 retire한다. 열린 writer의 unhold는 files_closed가 거짓이라 retire하지 않는다. 실패 seal의 뒤따르는 **소유자 abort 정리 계약은 그대로 필요**하다. 이번 검토는 실패한 seal이 호출자의 정리 없이 자동으로 자원을 모두 반환한다고 확대 해석하지 않았다.

실행 전 분모·독립 기대는 `scratch/case-plan.md`에 적었다. 기존 검토자 네 칸 탐침은 원문 그대로 반복했다. 분모는 {abort, seal} × {close 진행 중, 반환 뒤}이며, close 중의 USE X 획득 불가·use 생존·마지막 scope close 1회·anchor 시작 사본 복원을 본다. 후보 CF-03의 네 칸은 같은 공간에 더해 unholder가 close 해제 전에 끝나는 비차단 계약을 직접 단언한다. 앞의 검토자 탐침은 미래의 blocking 구현도 평가할 수 있도록 별도 unholder를 쓰므로, 비차단 자체의 근거는 CF-03과 G17-X-01을 함께 사용했다.

추가로 기존 탐침에서 막는 stream만 PCM에서 journal로 바꾼 네 칸도 실행했다. 두 번째 stream까지 닫혀야 표지가 서는 경계다. 또 readback Event에서 unhold한 뒤 {성공, readback 실패, 게시 실패} 세 결과를 실제 writer로 확인했다. 대기 중에는 `_files_closed=True`여도 `_seal_in_progress=True`이고 같은 key의 USE X가 거부됐다. 성공은 capability release, 실패 둘은 기존 소유자 abort로 마무리했고, 그 scope의 `_birth_close`는 모두 정확히 한 번이었다. 이어 abort·unhold를 다시 불러도 한 번을 유지했다. 합성 오류와 gate만 주었으며 제품 코드 변이는 실행하지 않았다.

정확 14f9c9eb archive 위에 후보 두 파일만 덮어 독립 실행했다. 각 pytest의 종료 코드와 결과를 수집한 다음 다음 모듈을 시작했다.

| 단일 모듈 실행 | 결과 | 시작 커밋 여유 GiB | 소유 Python 직접 자식 잔류 |
|---|---|---:|---:|
| 기존 close 경합 탐침 | 4 passed | 22.100 | 0 |
| test_maintenance.py(CF-01·02·03 포함) | 66 passed | 22.051 | 0 |
| test_append_durability.py(G17-X-01·ObservedLock 포함) | 52 passed | 22.021 | 0 |
| journal close 경합 | 4 passed | 22.116 | 0 |
| readback 중 unhold 뒤 세 결과 | 3 passed | 22.149 | 0 |

합계 **129 passed, failure/error/skip 0**이다. TMP/TEMP·basetemp·LOCALAPPDATA·tree·로그는 이 review-codex/scratch 안이다. 각 label JSON·JUnit·stdout/stderr에 실행 인자·메모리·PID 근거가 있다.

실패한 두 중간 꼴의 설명도 맞는다. 첫 꼴은 operation lock을 기다리는 동안 시험이 seal readback을 풀 수 없어 G17-X-01 하나가 실패했다. 원문 JUnit에서 단독 모듈 52행 중 failure 1과 shard 3의 16606행 중 failure 1 모두 그 node다. 이것은 실제 기존 계약과의 충돌이며, 마지막 구현에서 G17-X-01은 독립 재실행도 통과했다. 보강 1은 `acquire(blocking=False)`가 없는 ObservedLock 대역에서 AttributeError를 냈다. JUnit error 26개 모두 ObservedLock/acquire를 포함하고, 요약의 52 passed·26 errors와 맞는다. 이는 실제 RLock의 파일 쓰기 실패로 분류할 일이 아니라 기존 시험 대역의 with 규약과의 호환 문제다. 마지막 구현은 operation lock의 별도 acquire를 사용하지 않아 두 문제를 함께 피한다.

작성자 검증은 독립 실행 수와 구별해 원문을 감사했다. manifest의 **141개 hash**, sources의 **35개 hash**가 모두 맞는다. Git blob·tree 규칙으로 651개 파일의 base tree를 재구성하고 후보 둘만 대체한 tree가 **c1b39b5afb6969e6f264218eb0784bc2b709e5f9**임을 확인했다. 변경은 chunks.py +22/−8, test_maintenance.py +174/−6, 합계 두 파일 +196/−14다. 감사 도구의 첫 tree 대조는 core.autocrlf 설정을 빠뜨려 실패했으나, 명시적으로 false를 지정한 재실행에서 archive bytes·모든 blob·base 및 후보 tree가 일치했다. 이 자체 도구 보정은 제품 실패로 세지 않았다.

최종 shard 3 JUnit은 **16606행, failures/errors/skips 모두 0**이다. 계획의 49파일은 이전 CI 고침 계획과 파일·순서·weights가 같고, 실제 JUnit의 모듈 순서도 그 49파일과 같다. 긴 shard 전체는 이번 재검토에서 재실행하지 않았다.

CF2M-01~08의 저장된 JUnit도 각각 읽었다. 여덟 모두 errors 0이고 목표 node에서 AssertionError가 있으며 실패 node 목록이 work/mutants.jsonl과 정확히 맞는다. failure 수는 차례대로 **1·3·2·2·3·14·3·1**이다. 특히 CF2M-01·08은 abort-during의 조기 retire, CF2M-02는 abort 뒤 미retire, CF2M-07은 CF-03의 두 during 칸과 G17-X-01을 겨눈다. CF2M-05는 외부 holder를 포함한 세 칸, CF2M-06은 새로 만든 anchor 누수를 잡는 14칸이므로 시작 사본 비교가 실제 누수 검출을 없앤 것으로 보이지 않는다. **새 변이는 실행하지 않았다.** scope 교환 원자성의 임의 바이트코드 끼어들기 전체를 시험했다는 주장은 하지 않으며, 해당 부분은 lock 아래 단일 scope 교환 코드와 실제 scope close 1회 관측을 근거로 삼았다.

감사 결과와 tree·JUnit 대조는 `scratch/audit.py`·`scratch/audit.json`, 입력은 `scratch/inputs.json`, 공개 bytes 비교는 `scratch/scope.diff`에 있다. 실제 3.11 CI·CRLF·전체 회귀는 이번 독립 실행 범위 밖이다. a-2b2가 더하는 `_work`/finish_effect와 drain ACK의 순서는 이 후보에 없는 통합 변경이며, root D-5가 정한 a-2b2 쌓기 재검토에서 별도로 확인해야 한다.

Git 쓰기·자동 메모리 쓰기·네트워크·제품 수정·build 재귀 검색·새 HEAVY 실행은 하지 않았다. 쓰기는 지정 review-codex 안의 보고서와 scratch뿐이다.
