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
