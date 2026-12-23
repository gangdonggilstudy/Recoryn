# G-P13b-a 대기 봉인 사본의 해제 조건(G13R1-01~03) 검토

G-P13b 계약 r2의 단위 a다. 임시 볼륨의 여유가 예비량 − 256 MiB 아래로 내려가면 UI 정리 tick이 그 볼륨의 대기 봉인 사본을 닫고, 그다음 정리 대기 수를 센다(판정 O-1). 모든 볼륨 조회가 닫기보다 먼저이고, 사용 중 사본은 어떤 해제 경로도 닫지 않는다. 재사용 직전에는 사본 폴더의 이름 목록을 소유 이름과 대조한다. 불일치이면 대기 사본은 retire하고 새로 복제하며, 쓰는 중인 사본이면 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(판정 R2-01). 예비량 식은 `_reserve_bytes` 한 벌을 복제와 해제가 함께 쓴다. 행은 22개다(계약 21 + r2의 A-22).

이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-pb가 기준 8e4e533에서 했다. ACCEPTABLE이고 S3 1건(GPA-PB-01, O-1 순서를 고정하는 행 없음)이었다. 제품 2파일과 unit 시험은 root gate 167ceb5와 bytes가 같고, 그 gate에서 CI 3개 job이 모두 성공했다. ui 시험은 r2에서 A-22를 더해 gate 판과 다르며, 그 판은 작성자 r2와 root 재확인의 로컬 실행(8a11ecf, 1172/1172)으로 돌았다. 공개 commit의 원격 CI가 A-22를 포함해 다시 돈다(p8 공개 문서 검토 S3-1 반영).
- r2 재확인: 작성자 r2가 A-22를 더했다. root가 배정한 다른 비작성자 하위 에이전트가 main 8a11ecf에서 다시 확인했고, RECHECK_PASS(GPA-PB-01 CLOSED)다.
- 재확인의 새 S3 GPA-RC-01(정리 대기가 있을 때 tick 해제를 고정하는 행 없음, 제품 결함 아님)은 판정 decisions-r5에 따라 같은 파일을 쓰는 다음 단위 G-P13b-b의 첫 행으로 넘겼다. 담당은 p9이고, 기한은 b 공개 전이다.
- 작성자 rcy-claude-p9는 G-P13b 계약의 작성자이기도 하다. 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실제 디스크·실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p13b-a/review-pb-r1/report.md`, raw SHA256 `a0b775a88f18af3b3495e55b32f76af67e707974f0fbf9a8a5dd0e99497b1b8d`.
- r2 재확인 원문: 원 파일 `build/g-p13b-a/r2-recheck-root/report.md`, raw SHA256 `afe450b4b5aef4ebae26fde910730e2e0cbd7807eccd68f79563caffc593cfc1`.
- 작성자 증거: `build/g-p13b-a/report.md` `5de439da1c62dd5f1dbe0a71e89bda3c0c1e1faa79c3a5ebf5aef31210cda1e1`, `build/g-p13b-a/r2/report.md` `533a316f70dd66fe8dd0e3bc241f7a45b6c11cdae821960581f88ee5b8dd4218`.
- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff`, `decisions-r2.json` `afd89e5d1b7e3404d3d9235bdb5f4674972d5d09a89f0fede580dad68a50335d`, `decisions-r5.json` `1c34d005ece88093599c89950ae3de8661828ba7dd8c62af4bbccfad425be83d`.
- 사례 문서는 앞 단위(c-f)까지의 문서 bytes 뒤에 이 단위의 절만 덧붙였다. 절 bytes는 작성자 r2 문서의 절과 같다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/models/_artifact_io.py `332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c`
  - src/recoryn/ui/models.py `5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6`
  - tests/unit/test_manual_models.py `d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca`
  - tests/ui/test_manual_model_ui.py `cfc9eecd6808ddd7102fa17dcbee3c457af0a764100651c3a3fc4d45bc2acbd2`
  - docs/testing/g13-manual-model-cases.md `67a97763a2f31cdde1678f4adc4f9cca52dd1f74e5500f40995ff9e0d51cd8d4`

## 검토 R1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

# G-P13b-a 비작성자 검토 R1(rcy-claude-pb, root r69)

- **역할:** 작성자는 rcy-claude-p9다. pB는 작성자가 아니다. 같은 Claude 사이의 검토(D06 예외)이고, 인간 전문가나 실장비 검증을 대체하지 않는다. 자기 최종 승인이 아니며, 최종 판정은 root가 한다.
- **기준:** main `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`. 추가로 G11b `8a11ecf` 위 1회.
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 0. 입력(sha256)

| 입력 | 값 |
|---|---|
| 작성자 보고 | `build/g-p13b-a/report.md` `5de439da…`(REVIEW_READY) |
| case-space | `c1c77183…`. 봉인 기록상 2026-12-23T07:11:28Z, 후보 0. §A는 계약 cases r2 단위 a 절(11,111 B)을 bytes 그대로 담는다(대조함) |
| 후보 | `_artifact_io.py` `332b1d30…`, `ui/models.py` `5687c894…`, `test_manual_models.py` `d5ead0c6…`, `test_manual_model_ui.py` `5004b0ee…`, 사례 문서 `2b700104…` |
| root gate | `167ceb5`(parent 8e4e533). 코드·시험 4파일이 후보와 bytes가 같다(사례 문서는 gate에 없음) |
| 계약·판정 | 계약 r2 `contract.md` `ea769387…` §3.1, `cases.md` `79b38c94…` 단위 a, `decisions-r1.json`, `decisions-r2.json`(R2-01, O-1, O-3, O-5) |

## 1. 판정 요약

| 점검 | 결과 |
|---|---|
| R2-01 판정과 표 제거 | **맞음.** 한 `_LOCK` 구간에서 `same = _BUNDLES.get(record) is use`를 본다. 불일치이면서 `users == 0 and same`일 때만 `del`한다. 닫기는 lock 밖이다. 그 밖은 `BUNDLE_CHANGED` 거부다 |
| 해제 임계와 공용 식 | **맞음.** `free < _reserve_bytes(total) − RELEASE_MARGIN`(256 MiB, 엄격 `<`)이다. `_reserve`도 같은 `_reserve_bytes`를 쓰고, 식은 한 벌이다 |
| 낮은 볼륨 일괄 해제 | **맞음.** ① lock 안에서 목록, ② lock 밖에서 전부 조회, ④ lock 안에서 재확인과 제거, ⑤ lock 밖에서 닫기 순서다. 조회가 모두 닫기보다 먼저다(A-16, MLA-15 KILLED) |
| 해제 → `cleanup_pending` 순서 | **코드는 맞음.** 다만 고정하는 행이 없다 → **GPA-PB-01(S3)** |
| A-17·A-18 경쟁 | **결정적이다.** hook(첫 `disk_usage`, 감싼 Guard의 첫 `release`) 안의 획득은 별도 스레드에서 `join(5)`로 기다린다. sleep이 없다. 내 MLA-10·MLA-17이 각각 A-17·A-18에서만 KILLED다 |
| 독립 재현 | 8e4e533 + 후보, 두 모듈 전체 LF 1171/1171, CRLF 1171/1171. G11b `8a11ecf` + 후보 LF 1171/1171. 신규 ID 21개 |
| 변이 표본 | 6개(작성자 정의를 독립 재작성한 4개 + 내 변이 2개). 5개는 의도한 행에서만 KILLED, PB-O1 1개는 생존(GPA-PB-01) |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS. `mypy src/recoryn scripts packaging` 100파일 0 issue |

## 2. 코드 대조

### 2.1 재사용 경로(C-a4, R2-01)

- 원본 재검사(`_recheck_source`) 뒤 lock 밖에서 `_exact_listing(use.bundle.directory, set(use.bundle.names), io)`를 한다. io는 획득의 io다. `listdir` OSError도 불일치다(`_exact_listing` 625-626행).
- 한 `_LOCK` 구간:
  - 일치이면 `sealed and same`일 때 `users += 1`로 재사용한다(일치이지만 sealed가 아니거나 다른 객체이면 HEAD처럼 아래에서 새로 복제).
  - 불일치이고 `users == 0 and same`이면 표에서 빼고, lock 밖에서 `_close_now` 뒤 새로 복제한다(ⓐ).
  - 그 밖이면 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`다(ⓑ, 판정 (가)·D14 A).
- `_close_now`는 정리에 실패하면 lock을 잡고 `_PENDING`에 넣는다. 그래서 lock 밖에서 부르는 지금 구조가 필요하다. `_LOCK`은 재진입이 안 된다.

### 2.2 `release_low_space()`(C-a1~a3, C-a6)

- 조회는 사본 자신의 io(`bundle._io`)로 사본 폴더(`bundle.directory`)에 한다(D2 A, A-10~13이 조회 경로 `[bundle.directory]`를 단언).
- 조회 OSError는 해제한다(D4 A, A-15).
- `bundle.close()`는 OSError를 삼키고 False를 돌려준다. 그래서 해제 경로는 디스크 조회·삭제 예외를 밖으로 내지 않는다(I4).
- 사용 중 사본은 ①에서 빠지므로 조회조차 하지 않는다(A-14가 `queried == []` 단언).
- **hysteresis(C-a7):** 해제가 일어나는 조건(`free < reserve − 256 MiB`)이면 `_reserve`의 복제 조건(`free ≥ size + reserve`)은 반드시 거짓이다. 해제와 재복제가 되풀이되지 않는다(A-19).
  - 이 관계 때문에 CI runner의 실제 TEMP 공간 때문에 대기 사본이 tick에 닫히는 환경이라면, 그 환경에서는 처음부터 복제가 거부된다. 기존 시험에 새로 생기는 환경 의존은 없다.

### 2.3 `refresh_cleanup`(O-1)과 tick 결선

- `release_low_space()` → `cleanup_pending()` 순서다.
- `ui/ai_bridge.py`는 바뀌지 않았다.
  - HEAD `tick()`이 `refresh_cleanup`을 부른다.
  - G11b `8a11ecf`에서도 `_selected_tick()`(1372행) 안 세션 구간 앞에서 부른다(1375행).
  - 그래서 A-20·21의 `bridge.tick()` 구동은 G11b 뒤에도 같은 경로를 탄다.
  - 8e4e533 → 8a11ecf 사이에 a의 파일 4개는 바뀌지 않았다.

## 3. 독립 실행(시험 프로세스 한 번에 1개)

- **tree:** `git archive` 488파일을 blob id와 대조하고, 후보 5파일(sha 단언)을 얹었다.
- **실행기:** `review-pb-r1/tools/runner.py` `1f18b432…`, `prepare.py` `d3732fc0…`
- **실행기 방식:** 제품을 import하지 않는 부모, 정확 node 대조, 실행 전후 파일 불변, 소켓 audit 차단, `-W error::ResourceWarning`

| label | tree | 결과 | wall |
|---|---|---|---|
| `head-lf` | 8e4e533 + 후보, LF | **1171 passed**(G13B-A 21행 포함) | 24.5 s |
| `head-crlf` | 같음, `.py` 전부 CRLF | **1171 passed** | 21.3 s |
| `g11b-lf` | 8a11ecf + 후보, LF | **1171 passed** | 23.1 s |

- 메모리 gate: 시작 RAM 13.8 GB, 커밋 여유 9.7 GB
- **실행 기록 정정:** `probe-o1-head`·`probe-o1-PB-O1`은 준비 스크립트 수정이 단언에서 멈춘 상태로 돌아갔다. 그래서 probe 없이 두 모듈 전체(각 1171 passed)를 다시 돈 실행이다. 진짜 probe 실행은 `probe2-*`다.

## 4. 변이(정확 문자열 치환, count == 1, 두 모듈 전체)

| ID | 주입(내 문장) | 실패 | 실패 단언 | 판정 |
|---|---|---|---|---|
| MLA-10 | ④를 `_BUNDLES.pop(record, None)`로 바꿔 재확인 없이 모두 제거 | A-17만 | `users(evidence)`가 KeyError: 조회 중 Job이 가져간 사본(users 1)을 ④가 표에서 빼고 닫았다(I1 위반) | KILLED |
| MLA-17 | ④에서 `del` 없이 닫기 목록에만 넣음 | A-18만 | 획득이 닫히는 사본 객체를 받음(`got[0] is not bundle` 실패) | KILLED |
| MLA-15 | ④를 `low[:1]`로(한 번에 하나만) | A-16만 | 둘째 사본이 닫히지 않음 | KILLED |
| MLA-13 | 임계를 `RESERVE_MINIMUM − RELEASE_MARGIN`으로(공용 식 대신 바닥값 복제) | A-13만 | 100 GiB 볼륨에서 닫히지 않음 | KILLED |
| PB-L1(내 변이) | 재사용 불일치 제거 조건을 `elif same:`로(사용 중이어도 retire) | A-07만 | 사용 중 사본 거부가 일어나지 않음("DID NOT RAISE"). I1(사용 중 사본 불가침) 위반을 잡는다 | KILLED |
| PB-O1(내 변이) | `refresh_cleanup`에서 `cleanup_pending()`을 `release_low_space()`보다 먼저 | 없음(1171 passed, 재실행도 같음) | — | **SURVIVED → GPA-PB-01** |

- MY8·MY1·MLA-1~9·11·12·14·16·19는 다시 돌리지 않았다. 작성자 HEAVY 결과(`runs/mutants-summary.json`, 필수 19/19 KILLED)를 인용한다. 그중 MLA-10·13·15·17은 위 표에서 내 문장으로 독립 재현했다.

## 5. 발견

### GPA-PB-01 · S3 — 판정 O-1의 순서(해제 → 정리 대기 집계)를 고정하는 행이 없다

- **사실:**
  - 코드는 O-1대로 `release_low_space()`를 먼저 부른다.
  - 순서를 뒤집은 PB-O1은 두 모듈 1171행을 모두 통과한다. A-20의 사본은 깨끗이 지워지므로, 집계가 해제 앞이든 뒤든 0이기 때문이다.
- **영향:** 순서가 뒤집혀도 정리 대기 수가 한 tick 늦게 보일 뿐이다(안전 영향 없음). 그래도 판정 O-1이 정한 동작이 회귀로 사라져도 알 수 없다.
- **재현 가능한 행(검토 probe, 제출물 아님, `tools/test_pb_o1_probe.py` `9462f59e…`):**
  1. 외부 파일(`stray.tmp`)이 든 대기 사본을 만들고, 낮은 공간에서 `world.bridge.tick()` 1회를 돈다.
  2. 사본이 `CLEANUP_PENDING`이고 `cleanup_status`가 같은 tick에 "임시 모델 사본 정리 대기 1개 — 다음 정리 때 다시 시도합니다"인지 단언한다.
  3. stray를 지운 뒤 `release_idle() == 0`, 다음 tick의 문구가 빈 문자열인지 단언한다.

| tree | 결과 |
|---|---|
| 후보 | 1 passed |
| PB-O1 | 1 failed(`'' == '임시 모델 사본 정리 대기 1개 …'`) |

- **제안:** A-20에 stray 갈래를 더하거나 행 1개를 더한다(시험만). 또는 root가 O-1을 행 없는 관찰로 둘지 정한다.

## 6. 관찰(발견 아님)

- **재사용 경로의 "불일치이고 다른 객체" 갈래.** 판정 R2-01 원문("otherwise branch (b) rejects")대로 거부한다.
  - 이 갈래는 다른 획득이 그 record를 retire하고 폴더를 지운 직후 이름 목록을 읽는 좁은 경쟁에서 생긴다.
  - HEAD라면 이 경우 새로 복제했다. 후보는 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 이번 Job을 거부한다.
  - 안전 측이고 재시도로 풀리지만, 실제로 바뀐 것이 없는데 checksum code가 나온다. 결정적 트리거가 없어 행도 없다.
- **MLA-10b 생존(O-3).** 작성자 설명(같은 record에 다른 `_Use`가 끼려면 retire와 재복제가 그 사이에 끝나야 함, 결정적 트리거 없음)에 동의한다.
- **I4의 범위.** 해제 경로가 잡는 것은 `disk_usage`의 OSError다. `shutil.disk_usage`가 내는 것은 OSError이고, 나머지 예외는 MainWindow의 AI tick 격리(`_SAFE_READ_ERRORS`, X1)가 다시 감싼다.
- **사례 문서 절 상태 줄.** "비작성자 검토 대기"는 공개 때 낡는다. 공개 문서 검토에서 확인하면 된다.
- **반환값.** `release_low_space()`의 닫은 수를 시험에서 단언하지 않는 이유(같은 프로세스의 다른 대기 사본)는 타당하다.

## 7. 미검증·한계

- CI core 전체(CRLF checkout + coverage 예산)는 root gate `167ceb5`의 원격 CI가 맡는다.
- 관련 4모듈(598행), 필수 변이 전수, MLA-18은 다시 돌리지 않았다(작성자 HEAVY 인용).
- 수 GB 사본 해제의 UI 스레드 시간(D5 A), 실제 NTFS 할당 여유, TEMP와 녹음 볼륨이 다른 경우(OBS-13b-4)는 측정하지 않았다.
- **쓰기 범위:** `build/g-p13b-a/review-pb-r1/`와 C: TEMP(`recoryn-pb-p13ba`, 정리함)뿐이다. 공유 src/tests/docs, 배정표, Git, 자동 메모리에는 쓰지 않았다. 미추적 보류 4건은 그대로다.

## r2 재확인 원문

RECHECK_PASS — GPA-PB-01 CLOSED · 신규 OPEN S0 0 / S1 0 / S2 0 / S3 1(GPA-RC-01: 내 변이 RC-SKIP 생존, r2 범위 밖, 비차단)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 실제 산출(`tools/recheck.py`, `predictions.md`, `runs/*`)은 이 폴더에 있다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/g-p13b-contract/decisions-r5.json`이다(GPA-RC-01은 G-P13b-b의 첫 행으로 넘김).

# G-P13b-a r2 비작성자 재확인(root 위임)

- **역할.** 작성자는 rcy-claude-p9, R1 검토자는 rcy-claude-pb다. 이 재확인은 둘 다 아닌 세션이 root(rcy-claude04) 위임으로 했다. 같은 Claude 사이의 확인이다(D06 예외). 인간 전문가나 실장비 검증을 대신하지 않는다. 최종 판정은 root가 한다.
- **기준.** main `8a11ecf1c45e804c5082c29add30bee4d969d938` + r2 후보 5파일
- **하위 에이전트·Workflow·herdr·네트워크·Git 쓰기·자동 메모리.** 모두 0이다.

## 0. 입력(sha256 확인함)

| 입력 | 값 |
| --- | --- |
| 작성자 보고 r2 | `build/g-p13b-a/r2/report.md` `533a316f…`(REVIEW_READY) |
| 응답·경우의 수 | `response.md` `bd256c51…`, `case-space-r2.md` `c4e65888…`(봉인 09:08:03Z, UI 시험 mtime 09:08:15Z) |
| R1 검토 | `review-pb-r1/report.md` `a0b775a8…`, probe `tools/test_pb_o1_probe.py` `9462f59e…`, `tools/prepare.py` `d3732fc0…`(PB-O1은 58-63행이 맞다) |
| 판정 | `build/g-p13b-contract/decisions-r2.json` observations "O-1 release before cleanup_pending aggregation", 계약 r2 §3.1 C-a1 |

## 1. 판정 요약

| 점검 | 결과 |
| --- | --- |
| (1) r2 diff 범위 | **맞음.** 5파일 중 바뀐 것은 UI 시험(A-22 함수 1개 +23행)과 사례 문서(`§G-P13b-a` 절 안)뿐이다. 제품 2파일과 unit 시험은 r1과 bytes가 같다. `git show 167ceb5:<path>`와도 같다(`_artifact_io.py` `332b1d30…`, `ui/models.py` `5687c894…`, `test_manual_models.py` `d5ead0c6…`; r1 UI 시험 `5004b0ee…`도 167ceb5와 같다). 시험 코드에는 분모나 census 변경이 없다. A 행 수를 단언하는 시험이 원래 없기 때문이다. `test_declared_ui_denominators`는 C·U 집합만 본다 |
| (2) A-22가 순서를 고정하는가 | **맞음.** 단계는 probe와 같다. 남의 파일이 든 대기 사본을 낮은 free에 두고 `world.bridge.tick()` 1회를 돈다. 그러면 `CLEANUP_PENDING` 상태이고 stray bytes는 그대로다. 같은 tick의 `cleanup_status`는 `PENDING_TEXT`다. `finally`에서 stray를 지우면 `release_idle() == 0`이고, 다음 tick 문구는 `""`다. sleep, `spin`, 시간 의존은 없다. tick은 동기이고 `request_attestation_check`는 fixture가 막는다. free는 가짜 `Space.disk_usage`가 정한다. 단독 실행해도 PASS이고, PB-O1에서는 단독으로도 FAIL이다(앞 행 상태에 기대지 않는다) |
| (3) 두 모듈 LF·CRLF | **LF 1172/1172, CRLF 1172/1172.** skip은 0이다. 수집 ID는 G13B-A-01~22이고 각각 정확히 1회다 |
| (4) 변이 | **PB-O1은 A-22에서만 KILLED다**(1171 PASS). 내 변이 RC-NOPEND도 A-22에서만 KILLED다. 내 변이 RC-SKIP은 **SURVIVED**다(1172 PASS) → GPA-RC-01 |
| (5) 사례 문서 | **맞음.** 절 제목은 "A 22: 계약 cases r2 a.3의 21행 + r2의 A-22"이고, ui 3(A-20~22)과 A-22 설명은 시험과 같다. r2 게이트 표 1172/1172(ID 01~22)와 PB-O1 행(A-22에서만)도 내 재현과 같다. 문서 BASE compose `483be12a…`(113,488 B)는 r1·r2 문서의 접두로 bytes 그대로 남아 있다 |
| 정적(보조) | r2 UI 시험 파일에 repo `pyproject.toml`(8a11ecf와 같음)로 ruff check와 format --check를 돌렸고 PASS다. mypy는 다시 돌리지 않았다(작성자 tree 안 PASS 인용) |

## 2. 독립 실행(시험 프로세스는 한 번에 1개, 실행 전마다 L34 확인)

- **실행기.** `tools/recheck.py` `223fa428…`(작성자·검토자 실행기를 쓰지 않음)
  - LF tree는 `git -c core.autocrlf=false archive 8a11ecf`로 만들었다. 496파일 모두 blob id가 맞았다.
  - CRLF tree는 `git -c core.autocrlf=true archive`로 만들었다. CRLF로 바뀐 432파일은 LF로 되돌리면 blob과 같았다. 나머지(`-text` 등)는 verbatim으로 blob과 같았다. 후보 파일은 sha를 확인한 뒤 CRLF로 바꿔 덮었다.
  - 실행은 `python -I -B`, `-W error::ResourceWarning`, `-p no:cacheprovider`로 했다. TEMP와 basetemp는 내 폴더 안이고, 실행 뒤 tree와 temp를 삭제했다.
  - CRLF 검증 분기는 첫 시도에서 `packaging/notices/ct2/spdlog/LICENSE`(blob 자체가 CRLF인 `-text` 파일)에서 단언이 멈췄다. 시험은 실행되지 않았다. 분기를 고쳐 다시 돌렸다. LF 경로는 고치지 않았다.
- **메모리.** 실행 전 최저값은 RAM 12.96 GB, commit 8.29 GB였다.

| label | tree | 결과 | 비고 | wall |
| --- | --- | --- | --- | ---: |
| `g-lf` | 8a11ecf + r2 후보, LF | **1172 passed**, skip 0 | ID 01~22 | 15.6 s |
| `g-crlf` | 같음, autocrlf=true | **1172 passed**, skip 0 | UI 시험 tree sha `c13df794…`, `_artifact_io` `81422cfc…`(작성자 CRLF tree와 같음) | 18.0 s |
| `iso-A22-lf` | LF, A-22만 | 1 passed | 순서 독립 | 3.4 s |
| `m-PB-O1` | LF + PB-O1(`d97b3e72…`, 작성자 변이 파일과 같음) | 1171 passed / **1 failed = A-22** | `'' == '임시 모델 사본 정리 대기 1개 — …'`(같은 tick 단언) | 16.0 s |
| `iso-A22-PB-O1` | 같은 변이, A-22만 | **1 failed** | 단독으로도 검출 | 3.5 s |
| `m-RC-NOPEND` | LF + RC-NOPEND(`a661e9b3…`) | 1171 passed / **1 failed = A-22** | 같은 단언 | 17.0 s |
| `m-RC-SKIP` | LF + RC-SKIP(`76a701cd…`) | **1172 passed** | 생존 | 18.0 s |

## 3. 변이(정확 문자열 치환, count == 1, 두 모듈 전체)

예측은 실행 전에 `predictions.md`(09:27:58Z)에 적었고, 세 결과 모두 예측과 같았다.

| ID | 주입 | 죽인 행 | 판정 |
| --- | --- | --- | --- |
| PB-O1(검토자 정의) | `refresh_cleanup`에서 `count = cleanup_pending()`을 `release_low_space()` 앞으로 옮김 | **A-22만** | KILLED(r1에서는 1171행 생존) |
| RC-NOPEND(내 변이) | `release_low_space` ⑤에서 `_close_now(bundle)` 대신 `bundle.close()`를 부름. 해제 중 정리에 실패한 사본이 `_PENDING`에 들어가지 않는다 | **A-22만** | KILLED. A-22는 순서뿐 아니라 "해제 정리 실패 → 대기 집계" 결선도 고정한다. r1 시험(A-22 없음)에서는 생존했을 변이다. r2 UI 모듈은 r1에 A-22만 더했기 때문이다 |
| RC-SKIP(내 변이) | `refresh_cleanup`이 `if not cleanup_pending():`일 때만 `release_low_space()`를 부름 | 없음 | **SURVIVED → GPA-RC-01** |

- 이중 호출 변이(해제 2회)는 만들지 않았다. 두 번째 호출은 표에서 이미 빠진 사본을 다시 보지 않으므로 등가 변이다.
- `refresh_cleanup`과 `release_low_space`를 부르는 시험은 8a11ecf 전체에서 이 두 모듈뿐이다(`git grep`). 그래서 RC-SKIP은 전체 suite에서도 생존한다고 본다. 이것은 추론이고 실행하지 않았다.

## 4. 발견

### GPA-PB-01 · S3 — CLOSED

- A-22가 판정 O-1의 순서를 결정적으로 고정한다.
- PB-O1은 A-22에서만 검출된다. 전체 실행에서도, 단독 실행에서도 그렇다.
- 사례 문서와 경우의 수 갱신분(A-T 2 → 3, A 21 → 22)은 시험과 맞는다.

### GPA-RC-01 · S3(신규, r2 범위 밖, 비차단) — 정리 대기가 남아 있을 때 tick 해제가 일어나는지 고정하는 행이 없다

- **사실.**
  - 제품 코드는 맞다. `refresh_cleanup`은 대기 수와 무관하게 `release_low_space()`를 먼저 부른다(C-a1, O-1).
  - 그런데 "대기가 있으면 해제를 건너뛰는" 변이 RC-SKIP이 두 모듈 1172행을 모두 통과한다.
  - 해제를 거치는 tick 행 A-20·21·22는 모두 시작할 때 `_PENDING`이 비어 있다. 대기가 있는 tick 행 G13-X-21에는 낮은 볼륨의 대기 사본이 없다.
- **영향.** 이런 회귀가 생기면 정리 대기가 풀리지 않는 동안(예: 다른 프로세스가 파일을 잡음) 낮은 볼륨의 대기 사본이 닫히지 않는다. G13R1-01이 좁은 상태에서 되살아나는 것이다. 지금 제품에는 결함이 없다. 시험 충분성의 공백이다.
- **제안(root 판단).** 행 1개를 더할 수 있다(시험만). 순서는 다음과 같다.
  1. `pending_bundle(tmp)`로 정리 대기 1개를 만든다.
  2. `idle_copy_on(tmp)`로 대기 사본을 만들고 `low_at`을 준다.
  3. `world.bridge.tick()` 1회 뒤 대기 사본이 `CLOSED`이고 폴더가 없으며, 문구가 `PENDING_TEXT`(대기 1개)인지 단언한다.
  4. `stuck.fail = False`로 두고 `release_idle() == 0`, 다음 tick 문구가 `""`인지 단언한다.

  RC-SKIP에서는 3단계의 `CLOSED` 단언이 실패할 것이다(예상이고 실행하지 않았다). root가 보류로 받아들이는 것도 가능하다. 그때는 이유·담당·기한을 기록한다.

## 5. 관찰(발견 아님)

- **unit 모듈 주석.** `tests/unit/test_manual_models.py:1370`의 "Rows G13B-A-01..19 (A-20/21 drive the tick …)"는 A-22를 빠뜨려 낡았다. unit 파일을 r1(167ceb5 gate) bytes로 유지하려고 고치지 않은 것으로 보인다. 공개 때 고칠지는 root가 정한다.
- **A-22의 환경 가정.** `release_low_space()`는 프로세스의 모든 대기 사본을 본다. 실제 TEMP 볼륨이 낮은 환경에서 다른 시험이 남긴 대기 사본이 같은 tick에 정리 실패하면, 문구가 "2개"가 될 수 있다. R1 §2.2의 hysteresis 논리대로 그런 환경에서는 처음부터 복제가 거부되므로 실제 위험은 낮다.

## 6. 미검증·한계

- r2 tree의 CI core 전체(coverage 예산 포함)는 root 원격 CI 몫이다. r1 gate `167ceb5`는 success다(root 통지, 직접 확인하지 않음).
- 관련 4모듈 598행, 필수 변이 19개, mypy는 다시 돌리지 않았다. 제품 bytes가 r1과 같으므로 작성자와 R1 결과를 인용한다.
- GPA-RC-01 제안 행이 RC-SKIP을 잡는지는 실행하지 않은 예상이다.
- 수 GB 사본 해제 시간, 실제 NTFS 여유, TEMP와 녹음 볼륨이 다른 경우는 측정하지 않았다.
- **쓰기 범위.** `build/g-p13b-a/r2-recheck-root/`(`tools/recheck.py`, `predictions.md`, `runs/*`)뿐이다. tree와 temp는 삭제했고, `git status`는 시작 때와 같다(미추적 4건).
