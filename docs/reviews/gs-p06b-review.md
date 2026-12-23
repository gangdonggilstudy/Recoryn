# GS-P06b 불완전한 단일 capture 블록 거부 검토

녹음 입구는 fragment 묶음(tuple)은 완전한 packet인지 검사했지만, 단일 `PCMBlock`은 검사하지 않았다. 그래서 fragment 하나를 낱개로 넘기면 queue가 받아들였고 뒤에서 writer나 sealer가 거부해 모든 트랙의 녹음이 멈췄다. 16 MiB를 넘는 단일 블록은 queue 예산에 따라 손실로 계수되거나 같은 방식으로 녹음을 멈췄다(GS06R-01). 이 단위는 규칙 R을 넣는다: 단일 블록은 완전한 K=1 packet(fragment 0/1, payload 16 MiB 이하)이어야 하고, 아니면 `capture/queue.py`의 helper 하나가 gate·누계·health보다 먼저 `ValidationError`를 내며 회계는 0이다. 같은 트랙과 다른 트랙의 이후 유효 블록은 그대로 받는다. 운영 producer(WASAPI, synthetic)는 이 규칙에 걸리는 블록을 내지 않는다. fragment를 낱개로 넘기던 기존 시험 둘은 같은 블록을 tuple 하나로 넘기도록 바꿨고 기대는 그대로다.

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 계약 검토 R1: rcy-claude-p9가 계약 r1을 검토했다. ACCEPTABLE, S3 2건(helper 하나로 이중 검사 가림 해소와 변이 검출 행 정정, RI-4 범위 좁힘)이다. 작성자는 두 건을 경우의 수 봉인에서 닫았다.
- 구현 검토 R1: root가 띄운 비작성자 하위 에이전트가 구현을 검토했다. ACCEPTABLE이고 열린 발견 0이다. main과 U2 R24 tree에서 `submit`·`_observe_block` 소스가 같음을 확인했고, 한 프로세스 재현에서 후보 46/46, BASE 등가 21 FAIL이었다.
- 작성자는 rcy-claude-pb이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 실제 WASAPI 장치와 실음성 검증은 하지 않았다.
- U2가 이 단위보다 먼저 공개되면 녹음·capture 행을 U2 tree에서 다시 돌린다는 조건이 있었다. 이 commit은 U2보다 먼저 공개된다.

- 계약 검토 R1(rcy-claude-p9, ACCEPTABLE S3 2): `build/gs-p06b-contract/review-p9-r1/report.md` SHA256 `af32083a1cded30e0598fa56b234f2d50beaea87ad57b75360d5caf1dc893b1e`.
- 구현 검토 R1(root 하위 에이전트, ACCEPTABLE 열린 발견 0): `build/gs-p06b/review-root-r1/report.md` SHA256 `7466613e7bb95f53b65a5ac6c054af2fda920196cd4f1e60260fe716f0911bff`.
- 작성자 증거와 판정: `build/gs-p06b/report.md` `912322b376cc5a508d70e5bbb22dff7bfb3ee713c67d94f51a4a16d1891955df`, `build/gs-p06b/case-space.md` `b3513771e769b41ca6bca298c6b0a901abae7fe82c13dcadfeb938635622be5d`, `build/gs-p06b/case-space-seal.txt` `eee94548718b8a20036a8cb613941dff74fbc38a74b19deb9b113a02e7acf07f`, `build/gs-p06b-contract/r1/contract.md` `b36eb8902241e65dc02af58038d4b5bf8c64b90529544826cb6d9be87d5a47a9`, `build/gs-p06b-contract/decisions-r1.json` `11cce5ef99b2d482bc379b1b1fbf56bcdbde65abe3bbeb37e4924ab30d94af63`, `build/gs-p06b-contract/decisions-r2.json` `d62e4e6be7d56182716e8310f8f51d0a8f57d5248ec1a193f275345a29ac66b5`.
- 사례 문서는 부모 commit 문서 bytes 뒤에 이 단위의 절만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/capture/queue.py `b3f90b7ae56455e70eccc380ae5ba36071b473b91cc5229904206f6d0894a93c`
  - tests/unit/test_gsp06b_single_block_entry.py `38dcd0abe3a1319ec3d8d214a6ba4388e085370433fb1af56d69e84ac2b937a5`
  - tests/e2e/test_recording_control.py `645ee7cf0cad9728a5f358844c736009f41faff3419f8683b48b3d317a74450a`
  - tests/integration/test_app_service.py `d7546cf33830eab3e6d35c4304b5184d1d41d35a56edd5e66f7dee88330d809f`
  - docs/testing/gs06-capture-packet-split-cases.md `177db4dca0afee48f6c66268442094349c3fb1c6eed0bcab7edfda8e20e04b0c`

## 계약 검토 R1(rcy-claude-p9, ACCEPTABLE S3 2) 원문

ACCEPTABLE — GS-P06B-CONTRACT-R1-REVIEW(비작성자). OPEN: S0 0 / S1 0 / S2 0 / S3 2. 원 발견 GS06R-01, 규칙 R(단일 블록은 K=1 완결 packet만, `validate_fragments((item,))`로 `ValidationError`·회계 0), 거부 위치(gate·누계·health 앞)와 녹음 경로 불변식은 맞다. `4998604` 줄 근거도 표본으로 대조해 맞다. 작성자 probe A·C0·D를 다시 돌려 같은 결과를 얻었다. 지적은 둘이다. ① 변이 계획이 이중 검사(`packet_blocks`와 `offer`)의 가림 효과를 놓쳐 MB-1·MB-9의 검출 행을 넓게 적었다. MB-9는 지금 행으로는 잡히지 않는다(P9-01, probe로 확인). ② RI-4가 §2.5(범위 밖 상태 오류)보다 넓게 적혔다(P9-02). 둘 다 구현 계약 전에 고치면 된다.

# GS-P06b 계약 r1 비작성자 검토 R1(p9)

## 0. 대상·독립성·방법

- **배정.** root 배정 r101 (1)이다.
- **검토자.** rcy-claude-p9다. 작성자(rcy-claude-pb)가 아니다. 모두 Claude이므로 D06 예외다. 실제 WASAPI 장치·실음성은 대체하지 않는다.
- **대상.** `build/gs-p06b-contract/r1/`
  - report `568f23a3…`(DRAFT_READY), contract `b36eb890…`(202줄), cases-plan `bec7915f…`(92줄), probe `46aca859…`
- **기준.**
  - 원 발견 GS06R-01: `docs/reviews/gs06-capture-packet-split-review.md:182-201`
  - U2 R23 gate tree `4998604`
- **방법.**
  - 줄 근거는 `git show 4998604:<path>`로 대조했다.
  - probe는 `git archive 4998604 src`를 scratchpad에 풀어 경우마다 새 프로세스(`python -I -B`)로 돌렸다. 처음 실행에서 MSYS 경로를 넘겨 `origin`이 거짓(설치 패키지 import)이었다. Windows 경로(`cygpath -w`)로 다시 돌려 모든 기록이 `origin: true`다(관찰 O-2).
  - 기록은 `probe/probe-4998604.jsonl`(`d81b3e93…`, 7건)과 `probe/probe-masking-4998604.jsonl`(`9267753f…`, 4건)이다. 내 스크립트는 `tools/probe_p9.py`(`dcb60be8…`)다. 풀어 둔 tree와 library는 지웠다.

## 1. 사실 대조(`4998604`)

| 계약 주장 | 대조 |
| --- | --- |
| `packet_blocks`가 단일 블록을 검증 없이 통과(`queue.py:39-44`) | 맞다. `isinstance(item, PCMBlock)`이면 `(item,)` |
| `validate_fragments`의 검사(`:19-36`) | 맞다. 같은 identity·sequence·format, index 0..K−1, count = K, fragment마다 `len(payload) ≤ MAX_PCM_BLOCK_BYTES`. `validate_fragments((item,))`는 기본 `minimum=1`로 정확히 "index 0, count 1, ≤ 16 MiB"가 된다 |
| `offer`는 타입만 본다(`:84-88`), `_offer`는 호출마다 여유를 따로 본다(`:95-117`) | 맞다 |
| 예산 `max(16 MiB, min(128 MiB, 2 × 200 ms))`(`:47-54`) | 맞다. 빠른 포맷에서 16 MiB 초과 단일 블록이 queue를 통과할 수 있다 |
| `MAX_PCM_BLOCK_BYTES = 16 MiB`(`domain:22`), `PCMBlock`에 크기 상한 없음, index ≤ count − 1(`:137`) | 맞다 |
| 입구 둘이 gate·lock 밖에서 `packet_blocks`를 먼저 부른다 | 맞다. `recording.py:621-622`(gate는 `:624`), `desktop.py:143-144`(lock은 `:146`) |
| 단일 블록은 `self._queue.offer(block)`(`recording.py:637-641`) | 맞다 |
| writer 거부가 모든 트랙을 멈춘다(`_fail`) | 맞다. `_consume`의 `except Exception` → `self._fail(error)` → `pending.close()` → writer abort |
| writer 방어(`chunks.py:149-173·451-457·616-619`) | 맞다(첫 fragment 0, 같은 sequence의 연속, 크기, 봉인 완결) |
| 제품 producer는 도달하지 않는다 | 맞다. `wasapi.py:469-475`는 K=1이면 단일, K≥2면 tuple. `:496-500`은 submit 예외를 그 장치의 `CAPTURE_FAILED`·health `error`로 끝낸다 |
| 기존 시험 두 곳이 fragment를 낱개로 넘긴다 | 맞다. `test_recording_control.py:184-195`(count 2 → chunk 1개·960 frame), `test_app_service.py:295-`(count 3) |
| 원 발견의 권고 | 규칙 R과 같다(`fragment_count==1`, `≤ MAX_PCM_BLOCK_BYTES`, 위반이면 회계 0으로 `ValidationError`) |

## 2. probe 재실행(`4998604` src, `origin: true`)

| 경우 | 입력 | 결과 | 작성자와 |
| --- | --- | --- | --- |
| A | mic fragment 0/2 단일 → 다음 packet | 수락 True, mic accepted 480 → `storage_failed` True, `accepting` False, sys 제출 False, stop `STOP_REQUIRES_ACTIVE_SESSION` | 같다 |
| C0 | 16 MiB + 2 bytes 단일, 기본 예산 | 거부 False, mic `dropped_frames` 8,388,609, 녹음 계속, FINALIZED(960 frame) | 같다 |
| D | A + 규칙 R(service) | `ValidationError("Invalid packet fragment identity, order or size")`, 회계 0, 두 트랙 계속, FINALIZED(960) | 같다 |
| **V16**(내 것) | 규칙 R, 정확 16 MiB(8,388,608 frame) K=1, queue 64 MiB | 수락, chunk mic 8,388,608 frame, FINALIZED | V ② 기대와 같다 |
| **SPRE**(내 것) | start 전 service에 fragment 0/2 단일 | 오늘 `False`, 규칙 R `ValidationError` | S ① 기대와 같다 |
| **TUPLE**(내 것) | 규칙 R, 유효 count 2 tuple | 수락, chunk mic 960, FINALIZED | tuple 경로 불변 |

- C(64 MiB 예산)는 다시 돌리지 않았다. A·C0로 두 갈래가 재현됐다.

## 3. 발견

### P9-01 · S3 — 이중 검사가 서로를 가려 MB-1·MB-9의 검출 행이 틀렸고, MB-9는 지금 행으로 잡히지 않는다

- **구조.** 규칙 R은 같은 검사를 `packet_blocks` 단일 갈래와 `offer` 두 곳에 둔다(contract §2.2). service의 단일 블록 경로는 `packet_blocks` → gate → `self._queue.offer(block)`이다. 그래서 한 곳의 검사가 빠져도 다른 곳이 같은 `ValidationError`와 회계 0을 낸다. 빠진 결과는 **검사 순서**에서만 드러난다.
- **probe(내 것, `probe-masking-4998604.jsonl`).** accepting service에 fragment 0/2 단일을 넣었다.

  | 적용 | 결과 |
  | --- | --- |
  | 두 곳(규칙 R) | `ValidationError`, mic 회계 (0, 0) |
  | `offer`만(= MB-1 형: `packet_blocks` 검사 제거) | **같다**: `ValidationError`, (0, 0) |
  | `packet_blocks`만(= MB-4 형) | **같다** |
  | `offer`만 + start 전 | `False`(S ①이 잡음) |

- **계획과의 차이.**
  - cases-plan §4는 MB-1을 "E service·desktop 8, S ①~③, X 2, P"가 잡는다고 적었다. 실제로는 **S ①~③만** 잡는다. E·X·P는 `offer` 검사가 같은 결과를 내므로 통과한다.
  - MB-9(desktop이 `packet_blocks` 대신 `(item,)`)는 desktop이 `recorder.submit(item)`으로 넘기므로, service의 `packet_blocks`(규칙 R)가 같은 예외를 낸다. desktop의 순서 차이는 `recorder is None`·generation 불일치에서 `False`가 먼저 나오는 경우뿐이다(`desktop.py:146-155`). S 가족에 desktop 행이 없어 **MB-9는 생존한다**[추론, 실행하지 않음].
  - MB-2·3·5·8(부분 검사)은 어느 곳에 넣는지 정하지 않았다. 한 곳에만 넣으면 다른 곳의 정상 검사가 가린다(service·desktop E 행). queue E 행(직접 `offer`)만 `offer` 쪽 변이를 본다.
- **제안.**
  1. 규칙 R을 한 helper(예: `_whole_single_block(block)`)로 구현하고, `packet_blocks`와 `offer`가 그것을 부르게 한다. 부분 검사 변이(MB-2·3·5·8)는 그 helper에 넣는다. 그러면 E 행 전체가 검출면이 된다.
  2. 자리 제거 변이의 검출 행을 고친다: MB-1 → S ①~③, MB-4 → E queue 4·S ④.
  3. **desktop 순서 행 S ⑤를 더한다**: 녹음 중이 아닌 desktop(`recorder is None`) 또는 generation 불일치에 잘못된 단일 블록 → `ValidationError`(오늘은 `False`). 이 행이 MB-9를 잡는다.
  4. 선택: `packet_blocks(item)` 직접 unit 행(입구 순서와 무관한 자리 귀속). 계약 §4의 신규 시험 파일 안에서 된다.

### P9-02 · S3 — RI-4가 §2.5보다 넓게 적혔다

- **문장.** contract §3 RI-4 "한 트랙의 입력 오류가 다른 트랙을 멈추지 않는다 … 잘못된 단일 블록으로 `storage_failed`가 되는 경로가 0이 된다".
- **사실.** §2.5가 밝힌 대로, 모양·크기는 맞지만 sequence가 역행·중복인 단일 블록은 여전히 writer `_next`(`chunks.py:162-173`)에서 거부되어 모든 트랙이 멈춘다. 이 단위는 그 축을 다루지 않는다.
- **제안.** RI-4를 "packet 모양·크기가 틀린 단일 블록이 다른 트랙을 멈추지 않는다"로 좁히고, 상태 오류는 범위 밖(§2.5, D-5)이라고 붙인다.

## 4. 결정 요청 의견

| ID | 작성자 권고 | 의견 |
| --- | --- | --- |
| D-1 | (가) 단일은 K=1 완결만, 시험 2개 tuple로 적응 | **동의.** fragment마다 `_offer`가 여유를 따로 보므로 낱개 전달은 부분 수락으로 I2를 깬다(`queue.py:95-117`). 적응 시험의 기대(chunk 수·frame·bytes)를 그대로 두는 것도 맞다. 적응 전 원 시험이 규칙 R 아래 `ValidationError`로 실패함을 기록하는 계획(cases-plan §2)도 좋다 |
| D-2 | (i) `ValidationError`·회계 0 | **동의.** tuple 경로·원 발견 권고와 같다. 다만 관찰 O-1의 문장을 계약에 더하기를 권한다 |
| D-3 | (A) U2와 독립 진행·공개 | **동의.** 제품 변경이 U2 밖 `queue.py` 하나이고, `submit` 본문이 main과 U2에서 같다. X 행은 소비자·sealer를 거치므로 FIX-R24(capture 등록 대기) 뒤 U2 공개 HEAD에서 다시 돌리는 조건을 유지한다 |
| D-4 | 사례 문서 append | **동의.** 같은 I2의 후속이다. GS-P06 §3.3 "기존 단일 block 호출 불변"을 완결 packet으로 좁히는 문장도 append 절에 둔다 |
| D-5 | 상태 오류는 관찰로 기록 | **관찰 기록에 동의하되, 별도 S3 행 개설을 권한다.** 같은 실패 부류(한 트랙의 호출자 오류가 모든 트랙을 멈춤)이고 영향이 같다. 입구 상태(트랙별 마지막 sequence)가 필요하므로 이 단위와 나누는 판단은 맞다 |

## 5. 관찰(발견 아님)

- **O-1 거부된 frame의 드러남.** 거부된 블록의 frame은 accepted·dropped 어디에도 들어가지 않는다(D-2). 드러남은 호출자 예외뿐이다. WASAPI는 그 장치의 `CAPTURE_FAILED`와 health `error`, 위치를 싣는 producer는 다음 packet의 G-P08 위치 점프(P 행)다. 위치 없는 producer가 예외를 삼키고 계속하면 그 frame은 어떤 계수에도 나타나지 않는다. 제품 producer에는 도달하지 않지만, 계약 §2.3에 이 한 문장을 적어 두면 RI-3(손실은 실제 손실만 센다)의 경계가 분명해진다.
- **O-2 probe의 import 출처.** probe는 `origin`을 출력만 한다. Windows에서 MSYS 경로를 넘기면 `origin`이 거짓이 되고 설치된 패키지를 import한다(내 첫 실행에서 실제로 그랬다). 구현 단계의 probe·시험 실행기는 `origin`을 assert하기를 권한다. 작성자 기록의 결과는 내 `origin: true` 재실행과 같다.
- **O-3 queue 직접 사용 시험.** `tests/unit/test_capture.py`, `tests/property/test_queue_model.py`, `tests/property/test_append_durability_model.py`의 `offer` 호출은 모두 K=1 작은 블록이다(`test_capture.py:69-74`의 `too_large`도 4 bytes). 규칙 R의 `offer` 검사와 충돌하지 않는다.
- **O-4 hot path.** 단일 블록마다 길이 1 tuple 검사 한 번이다. 계약의 "무시할 수준" 추론에 동의한다(계측하지 않음).

## 6. 확인하지 않은 것

- MB-9 생존은 코드 경로로 추론했고 변이를 실행하지 않았다.
- probe C(64 MiB 예산), desktop 입구의 실제 구동, P 행의 G-P08 값은 돌리지 않았다.
- 실제 WASAPI 장치·실음성, 원격 CI는 범위 밖이다.

## 7. 운영

- **하위 에이전트.** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** `build/gs-p06b-contract/review-p9-r1/`(report, checkpoint, tools, probe 기록)와 scratchpad(probe tree, 실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 자동 메모리에는 쓰지 않았다.
- probe는 한 번에 한 프로세스였다. 메모리는 16 MiB 블록 2개 수준이라 L34에 걸리지 않았다.

## 구현 검토 R1(root 하위 에이전트, ACCEPTABLE 열린 발견 0) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 전문을 저장했다. 증거 hash를 root가 대조했다(`run.log` 5e186ef0…, `cand.xml` a5e4ed73…, `basequ.xml` 783e56f8…, `rotmut.xml` f84d293c…, `tools/drive.py` 3fc61c56…). 아래 본문은 반환 전문 그대로다.

GS-P06b 구현 비작성자 검토 R1(root 배정, 작성자 rcy-claude-pb 아님)의 결론이다. `capture/queue.py` diff는 규칙 R만 구현한다. helper 하나가 tuple 경로와 같은 `validate_fragments((block,))`를 부르고, gate·누계·health보다 앞에서 실행되며, tuple 경로는 바이트 단위로 그대로다. `RecordingService.submit`·`_observe_block`은 main `ad4a7b1`과 U2 R24 `e7d0aa5`에서 AST 소스 해시가 같다. 두 tree 모두에서 `ValidationError`는 gate 밖에서 호출자에게 그대로 올라가고, 회계는 0이며, 녹음은 계속된다. 제품 producer(WASAPI, synthetic) 가운데 규칙 R에 걸리는 단일 블록을 내는 것은 없다. 적응한 시험 둘은 규칙 R의 직접 결과이고 oracle은 약해지지 않았다. 한 프로세스 재현에서 후보는 46/46이었다. helper를 no-op으로 바꾼 BASE 등가에서는 21 FAIL / 4 PASS에 적응 2 PASS였다. 소비자 회전 guard를 지운 변이에서는 적응 2개가 모두 FAIL이었다. 관찰 여섯 개는 차단 사유가 아니다.

# GS-P06b 구현 비작성자 검토 R1(root)

## 0. 대상·독립성·방법

- **검토자.** root가 띄운 비작성자 하위 에이전트다. 작성자(rcy-claude-pb)가 아니다. 모두 Claude이므로 D06 예외에 해당한다. 실제 WASAPI 장치와 실음성 검증을 대체하지 않는다.
- **대상(sha256 대조 일치).**
  - report `912322b3…` REVIEW_READY, case-space `b3513771…`, candidate.diff `9072b9db…`
  - 후보 파일: queue.py `b3f90b7a…`(blob `95a5c5a`), 신규 시험 `38dcd0ab…`(`c35d4aa`), e2e `645ee7cf…`(`6511b23`), integration `d7546cf3…`(`a53f6a8`), 사례 문서 `177db4dc…`(`143f4fe`)
- **근거.** 계약 `b36eb890…`, 계획 `bec7915f…`, p9 검토 `af32083a…`, 판정 r1 `11cce5ef…`·r2 `d62e4e6b…`, main `ad4a7b1`(HEAD와 같음), U2 R24 `e7d0aa5`
- **방법.**
  - 코드는 `git show`로 직접 읽었다.
  - main과 U2 함수 본문은 AST 소스 구간의 sha256으로 비교했다(`tools/ast_compare.py`).
  - 작성자 runs의 log·xml은 전부 읽고 대조했다.
  - 재현은 프로세스 하나다(§8). `git -c core.autocrlf=false archive ad4a7b1`에 `git -c core.autocrlf=false apply candidate.diff`를 적용한 사본을 썼다. 적용 결과 다섯 파일은 후보와 bytes가 같았고, `.py` 245개의 CR은 0이었다.
- **L34.** 실행 직전 RAM 7.95 GB, 커밋 4.29 GB였다.

## 1. queue.py diff: 규칙 R만, 정확히

- **helper.** `_whole_single_block(block)`의 본문은 `validate_fragments((block,))` 한 줄이다.
  - 기본 `minimum=1`에서 length-1 tuple이 통과하는 조건은 정확히 셋이다: `fragment_index == 0`, `fragment_count == 1`, `len(payload) ≤ MAX_PCM_BLOCK_BYTES`.
  - 순수 함수이고 부수효과는 없다. 메시지는 tuple 경로와 같다.
- **`packet_blocks`.** `isinstance(item, PCMBlock)` 갈래에서 helper를 부른 뒤 `(item,)`을 돌려준다.
  - tuple 갈래 `validate_fragments(item, minimum=2); return item`은 BASE와 같다. diff는 단일 갈래 한 줄과 docstring뿐이다.
- **`offer`.** 타입 검사, helper, `_offer` 순서다. helper는 닫힘 판정과 모든 누계(`_offer` 안)보다 앞이다. `offer_packet`·`_offer`·`get`·`snapshot`은 바뀌지 않았다.
- **service 경로.** `submit`의 첫 문장이 `packet_blocks(item)`이다(main `:567`, U2 `:622`). gate·`_accepting`·identity·DEVICE_LOST·queue·`_observe_block`이 모두 그 뒤다.
  - gate 안 `offer`의 helper 재호출은 같은 술어를 다시 보는 것이다. `PCMBlock`은 `frozen=True, slots=True`이고 payload는 `bytes`만 허용하므로 결과가 갈릴 수 없다.
- **desktop 경로.** `_submit`의 첫 문장이 `packet_blocks(item)`이다(`desktop.py:144`, lock은 `:146`). meter와 `_accepted_frames` 갱신은 그 뒤다.
- **크기.** numstat +18/−2를 확인했다. 제품 파일은 queue.py 하나이고 새 import는 0이다.

## 2. 녹음 불변식: ValidationError의 행방, main과 U2, producer

- **main과 U2 동일성(AST 소스 해시).**

  | 함수 | 해시 | main 줄 | U2 줄 |
  | --- | --- | --- | --- |
  | `submit` | `70d2235a738c66b3` | 566–596 | 621–651 |
  | `_observe_block` | `62614c188abf047c` | 598–670 | 653–725 |

  - `_gap`·`_track_event`·`_close_observation_gap`·`observe_health`·`_consume`·`_fail`도 해시가 같다.
  - `git diff ad4a7b1 e7d0aa5`는 `app/desktop.py`·`capture/`·`domain/`·`cli.py`에서 0줄이다. U2 25파일에는 queue.py, 적응 시험 둘, 사례 문서가 없으므로 rebase 충돌도 0이다.
- **ValidationError가 가는 곳(두 tree 같음).**
  - `packet_blocks`는 `with self._gate` 밖이다. `submit`의 `try/except Exception`은 `_observe_block`만 감싸므로 예외는 `submit` 호출자에게 그대로 올라간다.
  - `_accepting`·`_health_deferred`·queue·`_track_health`·`_last_positions`·writer는 건드리지 않는다. 같은 트랙과 다른 트랙의 이후 유효 블록은 그대로 수락된다(E 행의 후속 submit, X 행).
  - 호출자가 WASAPI worker이면 그 장치만 끝난다: `except Exception` → `CAPTURE_FAILED`, health `error` → desktop `_on_health` → 그 트랙 DEVICE_LOST(`wasapi.py:496-500`).
  - 이 결과는 오늘 identity 불일치 `ValidationError`(gate 안)와 tuple 경로 위반이 이미 따르는 경로와 같다. 새로운 실패 부류가 아니다. 오늘 결과(모든 트랙 중단, 또는 손실로 계수)보다 좁다.
- **실제 producer 가운데 규칙 R에 걸리는 것: 없다.**
  - **UI.** `ui/main.py:258-261` `_source_factory`가 `WasapiSource`만 만든다. `split_packet`은 운영 호출에서 `max_block_bytes=None`(`wasapi.py:472`)이므로 한도가 `MAX_PCM_BLOCK_BYTES`다. `frames ≤ limit // frame_bytes`이므로 K=1 결과는 `fragment_index=0`, `fragment_count=1`, payload ≤ 16 MiB다. 64 MiB 이하 packet의 K≥2는 tuple로 넘긴다(`:474`).
  - **CLI.** `cli.py:155-189` `_simulate`는 `SyntheticSource(block_frames=sample_rate // 100)`(10 ms) 기본 fragment 0/1 블록만 넘긴다.
  - **그 밖.** `app/media.py:183`의 `PCMBlock`은 `energy_vad` 입력이고 capture queue에 들어가지 않는다. `split_packet` 호출처는 `wasapi.py:472` 하나다.
  - 결론: 규칙 R은 운영 녹음을 퇴행시키지 않는다.
- **시험 쪽 파급(grep).**
  - 저장소 시험에서 `fragment_count`·`fragment_index`를 쓰는 파일 가운데 입구(`submit`·`_submit`·`offer`·`packet_blocks`)를 거치는 것은 관련 13모듈과 적응 2개뿐이다. `test_audio`·`test_audio_case_space`·`test_domain`·`test_storage`는 정렬 함수, 생성자, writer를 직접 부른다.
  - PCM을 쓰는 시험 53개 가운데 16 MiB를 넘는 단일 블록을 입구에 넣는 곳은 `integration/test_packet_split.py`(관련 모듈, 통과)뿐이다. U2가 바꾼 시험 14개에도 해당이 없다.

## 3. 적응한 기존 시험 둘

| 시험 | 변경 | 판정 |
| --- | --- | --- |
| e2e `test_rotation_does_not_split_a_fragmented_packet` | `submit(first)`·`submit(second)` → `submit((first, second))`. 기대(chunk 1개, `frame_count == 960`)는 그대로 | 규칙 R의 직접 결과 |
| integration `test_rotation_waits_for_the_complete_fragment_group` | fragment 셋의 낱개 submit → 같은 세 블록의 tuple 하나. 기대(frame 6, chunk 1개, bytes `01×4 02×4 03×4`)는 그대로 | 규칙 R의 직접 결과 |

- **직접 결과라는 근거.** 작성자 `cand-origtests.log`에서 적응하지 않은 원 시험 둘이 후보 제품에서 첫 낱개 submit 때 실패한다. 트레이스는 `queue.py:52 → :45 → :36 ValidationError: Invalid packet fragment identity, order or size`다.
- **oracle이 약해지지 않았다는 근거.** 두 시험의 대상은 소비자의 회전 guard다(`_consume`의 `frames ≥ chunk_frames and fragment_index + 1 == fragment_count`). `offer_packet`도 fragment를 queue에 하나씩 넣으므로 소비자가 보는 순서는 같다. 사라진 것은 "fragment 사이에 소비자가 idle"인 경로뿐이고, 이 경로는 규칙 R 뒤로 공개 입구에서 도달할 수 없다.
- **재현(§8).** `rotmut`(회전 guard의 `and fragment_index + 1 == fragment_count` 제거)에서 두 시험 모두 FAIL이다(writer `Prefix must start at first fragment`, sealer `Cannot seal incomplete packet fragments`, `RecordingError STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`). `basequ`(BASE 등가)에서는 두 시험 모두 PASS다.

## 4. 독립 oracle

- **손 literal만 쓴다.** 메시지 문자열, `SMALL 480`·`EXACT 8_388_608`·`OVER 8_388_609`, 바이트 16,777,216, `bytes([5, 0]) * 480` 같은 저장 bytes, `device_lost_frames 480`·`loss_ranges [[480, 960]]`가 모두 그렇다. 제품에서 import하는 것은 시험 대상과 도메인 타입뿐이다.
- **측정 방식.** 회계는 시험이 전후를 직접 잰다(queue `snapshot()`, `health_snapshot()["tracks"]`, desktop `current_accepted_frames`와 meter sequence). writer 진실은 파일 시스템으로 잰다. X 행은 `threading.Barrier(2, timeout=10)`로 같은 구간을 강제하고 sleep은 없다.
- **P-01 기대 재계산.** 손 계산이 `_observe_block`의 위치 규칙과 맞다. 거부된 packet은 관측되지 않으므로 `_last_positions`는 480에 머물고, 다음 위치 960에서 `DEVICE_DISCONTINUITY`가 `start=480, end=960, frames=480`으로 난다.

## 5. 변이 9: 의도한 행에서 죽었다

- **방법(`tools/build_tree.py`).** 정확 치환이고, 치환 전 `count(old) == 1`을 단언한다. 모든 log의 `origin=`은 그 변이 tree의 `src`다(19개 log 전수 대조). 실패는 모두 FAILED이고 ERROR나 timeout은 0이다.

| ID | 봉인한 잡는 행 | 실제 실패 | 판정 |
| --- | --- | --- | --- |
| MB-1 | S-01~03, U-01 | S-01·02·03·05, U-01 | ⊇ 봉인 |
| MB-2 | E 모양 9 | E 모양 9 + S 5, X 2, P, U | ⊇ |
| MB-3 | E-04·08·12 | 같음 | = |
| MB-4 | E-09~12, S-04 | 같음 | = |
| MB-5 | V-01·02 | 같음 | = |
| MB-6 | S-01·02 | 같음 | = |
| MB-7 | S-03 | S-01·02·03 | ⊇ |
| MB-8 | E-01·05·09 | 같음 + S 5, X 2, P, U | ⊇ |
| MB-9 | S-05 | S-05 | = |

- **p9 P9-01 가림 효과.** helper 하나로 해소됐다. 부분 검사 변이 MB-2·3·5·8이 세 입구의 E·V 행 모두에서 죽고, 자리 제거 변이 MB-1·4·9는 S·U 행에서 죽는다.
- **등가 변이.** "index와 count 모두" 대 "count만"은 생성자 제약 때문에 등가다. 실행하지 않았다는 기록도 맞다.

## 6. 사례 문서 = main bytes + 절 하나

- BASE blob `21ed8f1`(51,541 bytes)이 후보(55,167 bytes)의 접두와 `cmp -n` 기준으로 같다. 덧붙인 3,626 bytes는 `\n## GS-P06b. …`로 시작하고, `## ` 머리는 하나, 그 아래 `###` 다섯이며 CR은 0이다.
- 내용은 규칙 R, §3.3 약속의 범위, 거부된 frame의 드러남(p9 O-1), 범위 밖(D-5), 행 25다. §3.3 원문 "기존 source, fake, 시험의 단일 block 호출은 바뀌지 않는다"(`:107`)를 완결 packet으로 좁힌다고 적었다.

## 7. p9 S3 둘의 봉인 반영

- 봉인 2026-12-23T17:58:11Z가 첫 후보 파일(queue.py 02:59:14 KST)보다 앞선다. 신규 시험의 마지막 수정(03:09:19)은 ruff format 줄바꿈이고, 그 뒤 base-new, cand×4, 변이 9, mods LF·CRLF를 모두 다시 돌렸다(mtime 확인).
- P9-01 ①~④, P9-02 RI-4 좁힘, O-1 드러남 문장, O-2 import 출처가 모두 봉인과 구현에서 닫혔다.

## 8. 재현(프로세스 1개, `tools/drive.py` `3fc61c56…`)

- 프로세스 안에서 `recoryn.__file__`, `recoryn.capture.queue.__file__`, `recoryn.app.recording.__file__`이 사본 `src` 아래인지 단언했다. `pytest.main`을 세 번 연이어 돌렸고, 변이는 그 프로세스 안에서 속성을 바꿔 넣고 끝나면 복원했다(복원도 단언). 로그는 `run.log` `5e186ef0…`이다.

| run | 대상 | 결과 | junit |
| --- | --- | --- | --- |
| `cand` | 신규 25 + 적응 파일 둘 전체(e2e 7, integration 14) | **46 passed** | `cand.xml` `a5e4ed73…` |
| `basequ` | helper를 no-op으로, 신규 25 + 적응 2 | **21 failed / 6 passed**. 실패 21 ID는 작성자 base-new와 같음 | `basequ.xml` `783e56f8…` |
| `rotmut` | `_consume` 회전 guard 제거, 적응 2 | **2 failed** | `rotmut.xml` `f84d293c…` |

- 정적 검사(사본): `ruff check` 통과, `ruff format --check` 4 files already formatted, `mypy queue.py` 0 issue. 신규 시험 파일에는 Optional 경고 4건이 있다(관찰 O-2).

## 9. 관찰(발견 아님)

- **O-1 E 행 health 비교 범위.** "회계 불변"은 queue `snapshot()` 전체와 `health_snapshot()["tracks"]`만 비교한다. 실제 위험은 낮다. 파일을 다시 손볼 일이 있으면 `track_health` 전체의 전후 비교를 더하기를 권한다.
- **O-2 시험 파일 mypy.** union-attr·arg-type 4건이다. CI의 mypy 범위 밖이고 기존 관례와 같다.
- **O-3 MB-1 추가 검출.** MB-1이 봉인 행 밖의 S-05에서도 죽는다. 봉인 표보다 넓게 잡힌 것이라 문제는 아니다.
- **O-4 origin 단언 위치.** 작성자 `run.sh`는 origin을 pytest와 다른 Python 프로세스에서 단언한다. 이 재현은 같은 프로세스 안에서 단언했고 결과가 같다.
- **O-5 U2 재실행 조건.** 판정 r2의 조건이다. U2가 먼저 공개되면 gate 전에 녹음·capture 행을 U2 tree에서 다시 돌린다. E·S·U·V 행은 동일성 때문에 결과가 바뀔 수 없고, X·P 행과 `test_track_health.py`(U2가 바꿈)는 root gate에 넘긴다.
- **O-6 WASAPI 파급.** 잘못된 단일 블록을 내는 producer가 생기면 그 장치는 `CAPTURE_FAILED`로 멈춘다. 오늘(모든 트랙 중단)보다 좁다. 운영 producer는 여기에 도달하지 않는다.

## 10. 확인하지 않은 것

- 전체 시험 모음, 원격 CI, 관련 13모듈 LF·CRLF 재실행(작성자 log만 대조), CRLF 사본 재현
- U2 tree에서 실행한 행. 이 검토는 정적 동일성까지만 확인했다.
- 실제 WASAPI 장치와 실음성, hot path 비용 계측
- `mypy src/recoryn scripts packaging` 전체 재실행(작성자 `mypy.txt`: 101파일 0 issue)
