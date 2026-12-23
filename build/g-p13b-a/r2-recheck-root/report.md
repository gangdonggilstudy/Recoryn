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
