# G-P16b-1 장치 정책 저장·재조회·훑기와 확정(G16R-01~03, 단위 1) 검토

G-P16b 계약 r3의 단위 1이다. `src/recoryn/app/device_policy.py` 전체(store, controller 상태기계, 재조회 일정과 활성화 API, 훑기·확정 API, 문구, 응답 우선순위)와 G16 시험·사례 문서를 바꾼다. load의 읽기 일시 거부는 상한 안에서 다시 시도하고, 넘으면 `UNAVAILABLE/READ_BUSY`로 알린다. 저장·재설정은 요청 전에 관측한 revision(시작 load나 마지막 저장. 창에 보이지 않은 재조회는 세지 않는다)과 맞을 때만 쓰고, 그렇지 않으면 쓰지 않고 `CONFLICT`(revision이 다르면 `REVISION`, 관측이 없으면 `UNOBSERVED`)로 파일 상태를 보여 준다(미관측 맹목 덮기 0, 시작 load 대기 중 선택은 계약 R3-01의 예외). 공개 문서 검토 GP16B1PUB-PB-01 반영. 목록을 훑는 동안의 선택은 확정 전까지 저장하지 않는다. main.py 배선은 단위 2이므로, 이 단위만 공개된 사이에는 `activated`가 훑기 뒤 확정이라 G16과 같이 저장하고 재조회 poller는 붙지 않는다. 녹음·AI guard와 독립이고 네트워크는 0이다. 행은 132개다.

이 문서는 비작성자 검토 셋을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-p9가 했다. ACCEPTABLE이고 S3 1건(GP16B1-P9-01, 그림자에서만 채택된 INVALID 위의 reset 칸)이었다. 판정 decisions-r5 (a)로 동작은 유지하고 행 RR-46을 더했다.
- r2 재확인: root가 배정한 비작성자 하위 에이전트가 했다. RECHECK_PASS이고, r2 범위 밖에서 같은 종류의 S3 GP16B1-RC-01(그림자 RESTORED → revert 칸)을 찾았다. 판정 decisions-r6 (a)로 행 RR-47을 더하고 §11 분모 표를 고쳤다.
- r3 재확인: p9가 main 1366de2에서 했다. RECHECK_PASS이고, RC-3은 RR-47에서만, MP9-6은 RR-46에서만 잡힌다. G16 3파일은 LF·CRLF 각 786/786이다.
- 구현 작성자는 rcy-claude-pa, 계약 작성자는 rcy-claude-pb다. 검토자는 둘 다 아니다. 모두 Claude이므로 D06 예외다. 실제 화면·스크린리더, Credential Manager, 실장비 검증을 대체하지 않는다.

- R1 원문: `build/g-p16b-1/review-p9-r1/report.md`, raw SHA256 `99e66b56b53ea2960502c1d4d837545018250a697ce37f8d69f40e5d3abf094e`.
- r2 재확인 원문: `build/g-p16b-1/r2-recheck-root/report.md`, raw SHA256 `167cdeed4c44a496e330c87e49399c6b93be9fb4d8cba814f2fcc2e4f8564298`.
- r3 재확인 원문: `build/g-p16b-1/r3-recheck-p9/report.md`, raw SHA256 `bda536ea6ed5c34c23ff3c7509bb8c6b9ba44f9030cb0ee1429dbc2995277a2a`.
- 작성자 증거: `report.md` `6955129fc8cda0fc6f97ebd6ded2cc0e1960befd7e198b197debe7edf175215b`, `r2/report.md` `02bbb4e05f761451e7a7ae64e2676366f622489642a0ce23b840ab7d1e3c1341`, `r3/report.md` `602e4c32aad4ba740621581393b28d77fca11284df3cbfea540868af31c691e9`.
- 계약과 판정: `build/g-p16b-contract/r3/contract.md` `8dceda0e8a94dab6f91d606010540fb456f49236a1ed62baf3898b2ca7b83ed9`, `decisions-r4.json` `1179c2111fecd44c37b1aa480e7d8ca43a73b03ef4b8795725d5ee34aa124078`, `decisions-r5.json` `6472ba4c6f743a8401a6c53201eeedcf2c670337dad96d23d0599f9df3570a1b`, `decisions-r6.json` `619ff22638409d1e6d96c90df7b8d3ae2e5e00ea729c62ae4be72ef5c3243da4`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/device_policy.py `ff60a500c71c1571c74d33d9c9b350973f09338370de44b4dd0ccec8c239fbef`
  - tests/unit/test_device_policy.py `81f7a1709a225a4dce0e273f36610532af54688c9a7b0e9f6871ba287d155614`
  - tests/integration/test_device_policy.py `7a9f6d99c9849ec3bc2f1666e94a9af609b8e1814924df52b538f9ea4558bad4`
  - tests/ui/test_device_policy_ui.py `8d0c10664bda88df2fda7dcd09390556d09fb4116ef46683cdb70fc07e5e6f6c`
  - docs/testing/g16-device-policy-cases.md `8aa445b232756de82e78c50e711071a800a2007a5ec1d39001c283748fdb80d1`

## 검토 R1 원문

ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 1. G-P16b-1(계약 r3 + decisions-r1~r4 단위 1)은 판정 r4의 구속 조건을 코드와 행으로 지켰다. 8a11ecf + 후보에서 G16 3파일을 LF·CRLF 각 784/784로 재현했다. 분모 130, BASE FAIL 100(+X-02·X-B1·X-B3), 01b 영향 21건은 계약 §2.3 위치와 정확히 같다. 변이 표본 5개(내 변이 2 포함)가 모두 KILLED다. 새 S3 1건은 R3-03(훑기 중 reset)과 R3-I1(표시 안 된 재조회 채택 되돌림)이 겹치는 칸을 고정하는 행이 없다는 것이다(GP16B1-P9-01). 탐침으로 현재 동작을 실행해 확인했고, 그 칸을 바꾸는 내 변이 MP9-6은 784행을 모두 통과해 생존한다.

# G-P16b-1 비작성자 검토 R1(p9)

## 0. 대상·독립성·방법

- **배정.** root 배정 r72 (2).
- **검토자.** rcy-claude-p9(w5:p9)다. 구현 작성자는 rcy-claude-pa, 계약 작성자는 rcy-claude-pb이고, 검토자는 둘 다 아니다. 모두 Claude이므로 D06 예외다. 인간 전문가, 실제 화면·스크린리더, 실장비 검증을 대체하지 않는다.
- **대상.** `build/g-p16b-1/`
  - report `6955129f…`(REVIEW_READY)
  - case-space `14e5e988…`
  - 후보 5파일(작성자 보고의 hash와 같음): device_policy `ff60a500…`, unit 시험 `81f7a170…`, integration 시험 `398bd1ec…`, ui 시험 `8d0c1066…`, g16 문서 `6ac32043…`
- **기준.** 계약 `build/g-p16b-contract/r3/`(contract `8dceda0e…`, cases `6f9fe2a5…`), decisions-r1~r4(r4 `G-P16b-DECISIONS-R4`), 재확인 R3 `review-root-r3/report.md`(ACCEPTABLE S3 6)
- **방법.**
  - 작성자 BASE `8e4e533` 이후 main(`8a11ecf`까지)의 변경과 겹치는지 확인했다.
  - 실행기는 `tools/run.py`(`tools/setup.py`가 만듦)다. `git archive 8a11ecf` 496파일을 blob id로 대조한 뒤 overlay를 덮어 독립 실행했다. overlay 종류는 cand(후보 5), prod(제품만, BASE 시험), tests(시험 3 + 문서, BASE 제품)다.
  - 각 실행은 1회이고 자동 retry는 0이다. 시험 프로세스는 1개씩 순차로 돌렸다.

## 1. 확인 항목

| 항목 | 결과 | 근거 |
| --- | --- | --- |
| R3-I1 미표시 재조회 채택 되돌림(RR-44) | **맞다** | `_begin_request`(device_policy.py:822-830)가 첫 요청의 `chain.lock` 안에서 `chain.requeried and not self._requery_shown`이면 `chain.revision = None`으로 둔다. 재조회 채택은 `chain.revision is None`이고 요청 표지가 없을 때만 일어나 한 번뿐이다(:736-741). `_requery_shown`은 훑기·ticket·generation 불일치가 없는 표시 경로에서만 참이 된다(:891-908). 그래서 그림자에서만 본 채택은 보수적으로 되돌려진다. RR-41(채택, 미표시, 요청)·RR-44(N1: 그림자에서 RESTORED 뒤 commit)는 끝 결과 CONFLICT/UNOBSERVED와 파일 불변을 단언한다(integration :1174-1205) |
| R3-02 LOADING 중 비훑기 Enter 무동작(KC-18) | **맞다** | `commit`의 `browse is None and self.state == LOADING`이면 저장도 notify도 없이 반환한다(:803-804). KC-18은 작업 수 1(load만)·상태 LOADING·view 수 불변을 단언하고, load 뒤 RESTORED와 파일 불변을 단언한다(:1767-1773) |
| R3-03 BROWSING·그림자 INVALID에서 reset 허용(KC-19) | **맞다** | `_reset_allowed = INVALID or (browse and shadow INVALID)`(:681-683)다. reset은 `_browse = None`으로 훑기를 끝내고 훑은 current를 대상으로 한다(:860-881). KC-19는 INVALID → 훑기 GPU → `reset_allowed` 참·문구 → reset → SAVED GPU·reset 1회·파일 v1(GPU)을 단언한다(:1775-1786). 기존 G16-N reset 12행은 후보에서 PASS다(아래 변이 MP9-3에서 그 12행이 실패해 실제로 이 조건에 기대고 있음을 확인) |
| TX-09·10 | **맞다** | 훑기 중 읽기 상태 INVALID는 "선택 중 · 저장 안 됨 · 설정 파일 손상", 프로그램 훑기 중 FUTURE_VERSION은 "선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존"이다. "저장합니다" 약속이 없다(판정 R3-03의 "no 'will save' promise", unit :504-513) |
| :23 불변식 문장 | **맞다** | g16 문서 :317-319는 "미관측 맹목 덮기 0. 모든 저장은 요청 전에 worker가 만든 관측과 비교하거나, 그렇지 않으면 `UNOBSERVED`"이고, 예외 1(G16 시작 load, `select_load_save`)과 예외 2(KC-01)를 든다. 판정 R3-01 원문과 같다. store `_write_locked`의 `observed is None`·DEFAULT 아님 → UNOBSERVED(:426-429)가 그 근거다 |
| 분모 130 | **맞다** | 수집된 G16B 행 130 = RR 45, KC 19, PF 17, RB 16, UO 15, TX 10, RT 8(내 실행 `runs/base-fail` junit). census 행이 ID 순서를 단언한다 |
| BASE FAIL 100 | **맞다** | BASE 제품 + 후보 시험에서 103 FAIL이다. 새 행은 RB 6, RR 45, UO 5, PF 15, RT 0, TX 10, KC 19 = 100이고, 나머지 3은 X-02 재기대, X-B1, X-B3이다(작성자 보고와 같음) |
| 01b 영향 21건 = 목록 | **정확히 같다** | 새 제품 + 기존 시험에서 21 FAIL이다(내 `runs/prod-old`, 작성자 `runs/prod-oldtests-lf`와 같은 집합). 실패 줄은 계약 §2.3 위치와 1:1이다. R-64~72 9건은 integration :285 저장 직후 :286에서, X-02는 :318, X-04는 :372, X-09는 :498 저장 직후 :499, X-10은 :521, U-65~72 8건은 ui :700에서 실패한다. 계약이 영향 없다고 한 :611은 실패하지 않았다. 후보는 이 위치들이 `store.load().revision`(명시 관측)을 넘기게 바꿨고 행 의도(다른 writer, 잠금, temp 잔여, 대기 저장)를 유지했다 |
| 8e4e533 이후 main과 겹침 | **0** | `git diff --name-only 8e4e533 8a11ecf`는 12파일(content.py, ai_bridge.py, GS-P03b·G11b·G-P12c 시험·문서)이고, 후보 5파일과 겹치지 않는다 |
| 정적 | 통과(후보 위치) | `ruff check`·`ruff format --check`(4 Python 파일) 통과. mypy는 다시 돌리지 않았다(작성자 `runs/static-lf`) |

## 2. 독립 실행(8a11ecf + overlay, 기록 `runs/<label>/`)

| label | overlay | 결과 | 시간 |
| --- | --- | --- | ---: |
| `c-lf` | cand | 784/784 PASS | 38.6초 |
| `c-crlf` | cand, CRLF | 784/784 PASS | 34.1초 |
| `prod-old` | 제품만(BASE 시험) | 650 중 21 FAIL = 01b 목록(§1) | 24.1초 |
| `base-fail` | 시험 + 문서만(BASE 제품) | 784 중 103 FAIL = 새 행 100 + X-02·X-B1·X-B3 | 30.7초 |

- 이 밖에 `m-MP9-1`~`m-MP9-6`(§3)과 탐침 `probe`·`probe-MP9-6`(§4)을 돌렸다. 모두 1개씩 순차였다.
- **L34.** 실행 전 최저값은 RAM 12.6 GB, commit 8.0 GB였다. TEMP 잔여는 0이다.

## 3. 변이 표본(6개, G16 3파일 전체 784 node, `mutants/`)

| ID | 정의(후보 device_policy.py, exact-once) | 기대 | 결과(실패 행) |
| --- | --- | --- | --- |
| MP9-1 | R3-I1 되돌림 제거(작성자 PM-49 독립 재작성) | RR-41, RR-44 | **KILLED**: RR-41, RR-44 |
| MP9-2 | LOADING 중 비훑기 commit이 저장(PM-50 재작성) | KC-18 | **KILLED**: KC-18 |
| MP9-3 | `reset_allowed = INVALID`만(PM-51 재작성) | KC-19, G16-N reset 12 | **KILLED**: G16-N-09~12·21~24·33~36, KC-19, RR-06, RR-18(15) |
| MP9-4(내 변이) | 훑는 동안 도착한 재조회 결과를 알림(`_emit(announce=True)`, R3-04는 announce=False) | 알림 단언 행 | **KILLED**: KC-01·02, RR-02~24 짝수 11, RR-44(15) |
| MP9-5(내 변이) | 그림자에서만 본 재조회 채택을 표시된 것으로 취급(`_requery_shown = True`) | RR-44(N1) | **KILLED**: RR-44만 |
| MP9-6(내 변이, 발견 근거) | reset 경로에서만 R3-I1을 건너뜀(`_begin_request` 전후로 `chain.revision` 보존) | 없음(빈 칸 예상) | **SURVIVED**: 784/784 PASS(`runs/m-MP9-6`). 탐침에서는 첫 reset이 바로 SAVED가 된다(§4) |

- 작성자 변이는 선택 집합(약 520 node)에서 돌았다. 표본 셋은 전체 784에서도 같은 행이 실패했다.
- 표본 수는 KILLED 5 + 발견 근거 1이다. 배정의 "4개 이상, 그중 1개는 내 변이"를 넘는다.
- 전체 필수 변이 재실행은 하지 않았다(배정).

## 4. 발견

### GP16B1-P9-01 · S3 — R3-03 × R3-I1 교차 칸(그림자에서만 채택된 INVALID 위의 reset)을 고정하는 행이 없다

- **경로(제품에서 도달).** 일시적으로 읽지 못한 시작 → 사용자가 훑기 → 재조회가 INVALID 파일을 읽어 채택한다(훑는 중이라 그림자에만 반영되고 `_requery_shown`은 거짓) → `reset_allowed`가 참(R3-03) → 사용자가 reset을 확정한다.
- **현재 코드의 결과(코드 읽기 + 탐침 실행).**
  1. `_begin_request`가 R3-I1로 `chain.revision`을 None으로 둔다(:827-829).
  2. `reset_invalid(observed_revision=None)` → `_write_locked`가 파일이 INVALID(DEFAULT 아님)라 CONFLICT/UNOBSERVED를 낸다(:426-429).
  3. `_write_state`가 관측 INVALID를 INVALID 표시로 바꾸고(:948-949), `_saved`가 관측 revision을 채택한다(:935-937, CONFLICT이면 `chain.adopt`).
  4. 그래서 첫 reset은 파일을 바꾸지 않고 INVALID 표시로 돌아간다. 두 번째 reset에서야 훑은 값으로 저장된다.
- **탐침(검토 증거, 공개 대상 아님).** 실행기는 `probe/test_p9_probe.py`, `tools/run_probe.py`이고, 기록은 `runs/probe`, `runs/probe-MP9-6` stdout의 `P9PROBE` 줄이다. 시험 장치는 후보 integration의 `Rig`·`transient_start`를 그대로 쓴다.

  | 단계 | 후보 | MP9-6 |
  | --- | --- | --- |
  | 재조회 뒤 | BROWSING, `reset_allowed` 참, `chain.revision` = INVALID revision, `requeried` 참, `_requery_shown` 거짓 | 같다 |
  | 첫 reset | CONFLICT/UNOBSERVED, 표시 INVALID(current GPU_ONLY), `reset_allowed` 참, 파일 = INVALID bytes, 알림 `[UNAVAILABLE, INVALID]`, 문구 "… 설정 파일 손상 · 저장 안 됨 … ‘설정 재설정’으로 교체할 수 있습니다 …" | **SAVED**, 파일 = v1(GPU), 알림 `[UNAVAILABLE, SAVED]`, `reset_allowed` 거짓 |
  | 두 번째 reset | SAVED, 파일 = v1(GPU), store 호출 `load, load, reset, reset` | 일어나지 않는다(reset 불가) |

- **판단.** 후보 동작은 맹목 덮기 0이라 안전 측이다. 판정 R3-I1("saves then return CONFLICT/UNOBSERVED")과도 맞는다. 그러나 판정 R3-03의 "target = browsed current, ends BROWSING like an explicit commit"만 읽으면 첫 reset이 바로 저장된다고 기대하게 된다. 두 조건이 겹치는 이 칸의 결과를 정한 문장과 행이 없다. 그래서 반대 동작(MP9-6: 첫 reset이 그림자에서만 본 INVALID revision과 비교해 바로 저장)도 G16 784행을 모두 통과한다.
- **비어 있는 행.**
  - RR-06·RR-18(reason × INVALID × browse)은 `reset_allowed` 참만 단언하고 reset을 실행하지 않는다.
  - KC-19는 시작 load가 INVALID라 R3-I1이 걸리지 않는다.
  - RR-41·RR-44는 commit 경로만 본다.
- **제안(택1).**
  - (a) 행 1개를 더한다(공개 전 단위 1 r2): 일시 시작 → 훑기 → 재조회 INVALID → reset 확정 → CONFLICT/UNOBSERVED와 INVALID 표시, 파일 불변 → 두 번째 reset → SAVED, 파일 = 훑은 값. MP9-6을 이 행이 잡아야 한다. 이 탐침이 그 행의 초안이 될 수 있다.
  - (b) g16 문서 §11에 이 칸의 결과를 적고 행은 단위 2로 넘긴다(root 판정).
  - 첫 reset이 바로 저장되어야 한다고 root가 판정하면(R3-03 우선), 제품 변경이 되므로 계약 재판정이 먼저다.

## 5. 관찰(발견 아님)

- **TX-09 문구.** 훑기 중 INVALID에서 reset이 가능해졌지만, 문구는 "설정 파일 손상"만 말하고 reset 안내는 없다. 판정은 "저장 약속 없음"만 요구했으므로 발견으로 세지 않는다.
- **작성자 해석 I-1.** "표시 = #4 행 적용"과 그림자만 본 경우의 보수적 결과에 동의한다. 위 발견은 그 결과를 reset까지 넓혀 행으로 고정하자는 것이다.
- **R3-06 자기완결성.** g16 문서 §11에 r2·r3 표가 옮겨졌는지는 :317-319 불변식 절과 §11.12 결과 절만 대조했다. 전수 대조는 하지 않았다.
- **ruff 위치.** 후보 위치에서 돌렸다. `tests.` import 분류가 tree 안과 다를 수 있으나, 작성자의 tree 안 정적 실행도 통과다.

## 6. 확인하지 않은 것

- 기존 G16 변이 M01~M19·GM1~GM10, 전체 필수 변이 33·선택 4(작성자 HEAVY `mutants/results.json` 인용)는 다시 돌리지 않았다.
- 정확 tree CRLF 전체 회귀·coverage 7종(root HEAVY)은 돌리지 않았다.
- 회귀 목록 896, mypy는 다시 돌리지 않았다.
- 실제 Qt 신호·닫기 지연·화면(단위 2)과 실제 Credential Manager·네트워크·실장비는 확인하지 않았다.
- GP16B1-P9-01 탐침은 LF 1회만 돌렸다. CRLF와 FUTURE_VERSION 그림자 쪽 교차는 보지 않았다(FUTURE_VERSION에서는 reset이 허용되지 않음).

## 7. 운영

- **하위 에이전트.** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** 이 폴더(`build/g-p16b-1/review-p9-r1/`)와 C: TEMP(실행 뒤 삭제)뿐이다. 같은 배정의 (1)은 `build/g-p13b-cef/publish/docs-review-p9-r1.md` 한 파일이다. Git, 공유 src·tests·docs, 자동 메모리에는 쓰지 않았다.

## r2 재확인 원문

RECHECK_PASS — r2 범위 S0 0 / S1 0 / S2 0 / S3 0. GP16B1-P9-01은 판정 decisions-r5 (a)대로 닫혔다. r2 범위 밖(r1 기존 영역) 새 S3 1건(GP16B1-RC-01: R3-I1 × revert 칸 미고정, 내 변이 RC-3 생존)은 root 판단용으로 따로 적는다.

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `tools/run.py` 4f4a4655…, `mutants/RC-3.json` 762fcfb4…다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/g-p16b-contract/decisions-r6.json`이다.

# G-P16b-1 r2 비작성자 재확인(root 배정)

## 0. 대상·독립성·방법

- **재확인자.** root rcy-claude04가 띄운 비작성자 하위 에이전트다. 구현 작성자(rcy-claude-pa), 계약 작성자(rcy-claude-pb), R1 검토자(rcy-claude-p9)가 아니다. 모두 Claude이므로 D06 예외이며, 인간 검토와 실장비 검증을 대체하지 않는다.
- **대상.** `build/g-p16b-1/r2/`. report.md sha256 `02bbb4e05f761451…`(REVIEW_READY)와 일치한다.
- **근거.** p9 R1 `review-p9-r1/report.md`(GP16B1-P9-01, MP9-6), 판정 `build/g-p16b-contract/decisions-r5.json`(옵션 (a))
- **기준 tree.** `1366de266b4a88d836d3d28e245ece0c4ee0b982`(publish chain top)
  - 단위 5파일은 `8e4e533`(작성자 r1 기준), `8a11ecf`(p9 기준), `1366de2`에서 blob이 같다. 실행기가 매 실행마다 다시 확인한다.
    - device_policy `72a5fc44`, unit `9e5401f7`, integration `87f14992`, ui `3363fdcb`, g16 문서 `094cbecc`
  - LF tree는 `git -c core.autocrlf=false archive`로 만들었다. 508개 member 전부 blob id를 대조했다.
  - CRLF tree는 `git -c core.autocrlf=true archive`로 만들었다.
    - 변환된 444개 member는 CRLF를 LF로 되돌린 뒤 blob id를 대조했다.
    - overlay 5파일도 LF를 CRLF로 바꿨다.
- **실행기.** `tools/run.py`(sha256 `4f4a4655942e9746`)
  - 명령: `python -I -B -m pytest -q -p no:cacheprovider -o "pythonpath=src ."`
  - `-I`를 쓰면 cwd가 sys.path에서 빠진다. ui 시험의 `from tests.e2e…`를 풀기 위해 tree 루트를 pythonpath에 더했다. src가 먼저 온다.
  - 후보 시험이 785 PASS라는 사실이 tree의 후보 제품이 import됐다는 증거다. 저장소 src(BASE 제품)가 import됐다면 103행이 실패한다(p9 `base-fail`).
- **운영 조건.**
  - tree와 TEMP는 `runs/<label>/` 아래에 두었다. 실행 뒤 모두 지웠다(tree·tmp 잔여 0).
  - 시험 프로세스는 1개씩 순차로 돌렸다.
  - 각 실행 전 L34 확인값의 최저치는 RAM 10.8 GB, commit 4.9 GB였다.

## 1. 확인 결과

**(1) r1→r2 diff 범위 — 맞다**
- 내가 직접 뽑은 diff가 작성자 `r2/diffs/*.diff`와 같다(헤더 제외).
- integration 시험에서 바뀐 부분:
  - docstring과 절 주석의 RR 45→46
  - `RR_NAMED`에 `reset_after_shadow_adoption` 추가
  - RR-46 분기(+32줄)
  - census: `len(RR_NAMED) == 12`, `range(1, 47)`
- g16 문서에서 바뀐 부분: 상태 줄의 r2 표시, §11.13 추가
- 아래 세 파일은 r1과 byte가 같다. 제품은 p9가 R1에서 검토한 hash와 같다.
  - 제품 `ff60a500…`
  - unit 시험 `81f7a170…`
  - ui 시험 `8d0c1066…`

**(2) RR-46 순서·결정성 — 맞다.** 아래 §2에 정리했다.

**(3) 1366de2 + r2 후보, G16 3파일 — LF 785/785, CRLF 785/785**
- `runs/lf-g16` 37.9초, `runs/crlf-g16` 29.8초
- 파일별: unit 156, integration 366, ui 263
- G16B 행 131 = RB 16, TX 10, RR 46, UO 15, PF 17, RT 8, KC 19
- 새 integration 파일에 ruff check와 format --check가 통과했다.

**(4) MP9-6과 내 변이 — MP9-6 KILLED(RR-46만), RC-1·RC-2 KILLED(RR-46만).** 아래 §3에 정리했다.

**(5) §11.13 문구와 시험 — 맞다.** 아래 §4에 정리했다. 관찰 O-2가 하나 있다.

## 2. RR-46(`test_requery_orders_with_requests_and_closing[G16B-RR-46]`) 순서 대조

**단계 0 — 일시 시작(LOCK_TIMEOUT)**
- 시험: `Rig(INVALID_BYTES, [lock_timeout])` + `transient_start`. UNAVAILABLE, CPU, 예약 105.0, 알림 [UNAVAILABLE]을 단언한다.
- 제품: 시작 load는 손 스크립트로 답하고, `chain.adopt(None)`이 일어난다.

**단계 1 — 훑기**
- 시험: `browse(GPU, source="user")`
- 제품: `_Browse(gen 0, UNAVAILABLE, CPU)`가 생기고 상태는 BROWSING이다.

**단계 2 — 재조회가 그림자에만 INVALID를 채택**
- 시험: `clock.t = 105.0`, `poll_retry() is True`, `step(1)`. BROWSING, `reset_allowed` 참, 알림 [UNAVAILABLE]을 단언한다.
- 제품:
  - 실제 load가 `b"{"`를 읽어 INVALID를 낸다.
  - `chain.revision = rev`, `requeried = True`가 된다.
  - `_loaded`의 훑기 분기에서 shadow_state가 INVALID가 되고 알림은 없다.
  - `_requery_shown`은 거짓으로 남는다.

**단계 3 — 첫 reset**
- 시험: `reset(confirmed=True)`, `step(2)`. 다음을 단언한다.
  - job 2 결과가 (CONFLICT, UNOBSERVED)
  - 표시가 (INVALID, GPU, `reset_allowed` 참)
  - 파일이 `b"{"` 그대로
  - 알림이 [UNAVAILABLE, INVALID]
  - 손으로 쓴 문구 전체
- 제품:
  - `_begin_request`의 R3-I1이 revision을 None으로 돌린다.
  - `reset_invalid(GPU, None)`이 UNOBSERVED를 낸다.
  - `_write_state`가 INVALID 표시를 고른다.
  - `_saved`가 CONFLICT에서 관측 revision을 adopt한다.

**단계 4 — 두 번째 reset**
- 시험: `reset(confirmed=True)`, `step(3)`. SAVED, (SAVED, GPU), 파일 v1(GPU), store 호출 `["load","load","reset","reset"]`을 단언한다.
- 제품: marker가 이미 섰으므로 R3-I1을 건너뛴다. 채택된 revision과 비교해 SAVED가 된다.

**결정성**
- Manual FIFO worker를 쓴다. 각 job은 thread에서 돌고 join으로 끝을 기다린다.
- 시계는 손으로 정하는 `Now`다. sleep, 실시간, 난수에 기대지 않는다.
- 실제 파일 I/O는 경합 없는 TEMP 한 곳뿐이다.
- RR-46은 세 번 PASS했다: LF 전체, CRLF 전체, LF RR 이름 행 + census 13 node(`runs/lf-rr46-alone`).
- 변이 3개 아래에서는 매번 같은 줄에서 FAIL했다.

**p9 탐침과의 대조:** p9 탐침의 후보 기록값과 이 행의 단언이 1:1로 같다.

## 3. 변이(G16 3파일 전체 785 node, 1366de2 LF)

**MP9-6(p9 변이) — KILLED**
- 정의: `reset()`에서 `_begin_request()` 앞뒤로 `chain.revision`을 보존한다.
- 적용 결과가 p9 `MP9-6.py`(`083811cd…`)와 byte가 같다는 것을 확인했다.
- 실패 행은 RR-46 하나다. `:1266`에서 `('SAVED','') == ('CONFLICT','UNOBSERVED')`가 깨진다(첫 reset).

**RC-1(내 변이) — KILLED**
- 정의: `_loaded`의 훑기 분기에서 `adopted and result.state == INVALID`이면 `_requery_shown = True`로 둔다.
- 의미: R3-03의 reset 제안을 "사용자가 본 것"으로 잘못 읽은 경우다. INVALID에만 걸리므로 MP9-5와 다르다.
- 실패 행은 RR-46 하나다. `:1266`, 첫 reset에서 실패한다.

**RC-2(내 변이) — KILLED**
- 정의: R3-I1 되돌림을 첫 요청 한 번이 아니라 요청마다 반복한다(marker 뒤 `elif`).
- 실패 행은 RR-46 하나다. `:1279`에서 `'CONFLICT' == 'SAVED'`가 깨진다(두 번째 reset).

**해석**
- MP9-6과 RC-1은 첫 reset 칸을 친다. RC-2는 두 번째 reset 칸을 친다.
- 세 변이 모두 RR-46에서만 실패하고, 실패한 단언이 각 변이의 의미와 맞는다.
- RC-2를 잡는 행이 RR-46뿐이라는 것은 "R3-I1은 한 번만"의 효과를 지키는 행이 RR-46뿐이라는 뜻이다. RR-45는 lock 획득 수만 본다. r2가 더한 가치다.

## 4. §11.13 문구 대조

- **일시 시작 → 훑기 → 그림자 INVALID 채택(#4 아님), `reset_allowed` 참:** 맞다. 채택 자체는 단언하지 않는다(O-1).
- **첫 reset:** 맞다.
  - 문서: `reset_invalid(None)`, CONFLICT/UNOBSERVED, INVALID 표시(current = 훑은 값, `reset_allowed` 참), 파일 그대로, 알림 [UNAVAILABLE, INVALID], 관측 revision 채택
  - None 전달은 UNOBSERVED로 간접 확인된다. 채택은 두 번째 reset이 SAVED라는 데서 간접 확인된다.
- **두 번째 reset:** SAVED, 파일 v1, store 호출 4개. 맞다.
- **INVALID 문구 + NOTE:** `said(GPU, …)`와 일치한다.
- **행 위치 "RR ⑥ 이름 행 뒤":** `RR_NAMED`의 12번째이고, `enumerate(…, 35)`이므로 46번이다. 맞다.
- **분모:** RR 45→46, 단위 1 130→131, G16 예정 829→830이다. 수집된 행이 131이고, 636 + 131 + 63 = 830이다. 맞다.
- **MP9-6 KILLED, RR-46만 실패, 같은 메시지:** 맞다. 작성자는 RR 이름 행만, 나는 785 전체에서 확인했다.
- **실측 integration 366, G16 785:** 맞다. 기준 commit은 다르지만 5파일 blob이 같다.
- **TX-09 변경 없음:** 문구 diff가 0이다. 맞다.

## 5. 관찰(발견 아님)

**O-1. 그림자 채택 자체는 단언하지 않는다.**
- 단계 2는 `reset_allowed` 참만 보고, `chain.revision`과 `read_state`는 보지 않는다.
- 현재 코드에서는 그림자 채택이 첫 요청에서 항상 R3-I1로 되돌려진다. 그래서 "훑는 중에는 채택하지 않음" 변이는 관측상 동등하다.
- 판정 r5가 요구한 고정에는 영향이 없다.

**O-2. §11 분모 표가 r1 값 그대로다.**
- 문서 :557 RR "45", :563 합 "130", :567 "829"가 r1 봉인 값으로 남아 있다.
- r2 변경은 §11.13과 상태 줄에만 덧붙였다. 모순은 아니지만, 표만 읽으면 130으로 보인다.
- 공개 때 표를 고칠지 덧붙이기를 유지할지는 root가 정한다.

**O-3. 단언하지 않는 세부가 있다.**
- "쓰기 0"은 파일 bytes 불변으로만 단언하고, temp 잔여(`leftovers`)는 보지 않는다.
- 두 번째 reset 뒤의 알림과 `second.reason`은 단언하지 않는다.
- 판정 범위 밖이고, store 쪽은 다른 UO 행이 덮는다.

## 6. r2 범위 밖 새 S3 — GP16B1-RC-01: R3-I1 × revert 칸을 고정하는 행이 없다

해당 칸은 "그림자 채택 → Escape → 요청" 순서다.

- **RC-3 변이**(`mutants/RC-3.json`)
  - 정의: `revert()`가 그림자를 표시할 때 `chain.requeried`이면 `_requery_shown = True`로 둔다. 작성자 해석 I-1의 반대 동작이다.
  - 결과: G16 785/785 PASS로 생존했다(`runs/m-RC-3`).
- **경로(코드 읽기)**
  1. 일시 시작 → 훑기 → 재조회 RESTORED가 그림자에 채택된다.
  2. Esc → `revert`가 RESTORED를 표시하고 알린다. 그래도 `_requery_shown`은 거짓이다.
  3. 다음 선택의 첫 요청에서 R3-I1이 revision을 None으로 둔다. 결과는 CONFLICT/UNOBSERVED다. 사용자가 방금 본 파일인데도 첫 저장이 거절되고, 두 번째에야 저장된다.
  4. RC-3 아래에서는 첫 저장이 바로 SAVED가 된다.
- **판단**
  - 후보 동작은 안전 측이다(맹목 덮기 0). §11.2 I-1에 적혀 있고 p9 R1도 동의했다.
  - 그러나 GP16B1-P9-01과 같은 종류다. 칸을 고정하는 행이 없어서 반대 동작도 모든 행을 통과한다.
  - KC `revert_then_requery`는 재조회가 revert 뒤에 #4로 표시되는 경우라서 이 칸이 아니다.
- **r2와의 관계:** decisions-r5가 다룬 범위(reset 칸)는 닫혔다. 이 건은 r1 기존 영역이므로 RECHECK 판정에 넣지 않았다.
- **선택지(root 판정)**
  - (a) 공개 전 RR 이름 행 1개를 더한다. 순서는 그림자 RESTORED → revert → select → CONFLICT/UNOBSERVED·파일 불변 → 재선택 → SAVED다. RC-3이 이 행에서 잡혀야 한다.
  - (b) 단위 2로 넘기고 §11에 칸을 기록한다.
  - (c) I-1 문장으로 충분하다고 보고 행 없이 둔다.

## 7. 산출(`build/g-p16b-1/r2-recheck-root/`)

- `tools/run.py`: `4f4a4655942e9746`
- `mutants/MP9-6.json`: `b0b8d533762f8c56`. 작성자 r2 사본이며, p9 `.py`와 byte가 같다는 것을 확인했다.
- `mutants/RC-1.json`: `f25535c9…`
- `mutants/RC-2.json`: `ff3ddfdc…`
- `mutants/RC-3.json`: `762fcfb4…`
- `runs/{lf-g16, crlf-g16, lf-rr46-alone, m-MP9-6, m-RC-1, m-RC-2, m-RC-3}/`: 각각 summary.json, junit.xml, pytest.log
- archive sha256: LF `6de4a2f3…`(6회), CRLF `c9b2db98…`(1회)

## 8. 확인하지 않은 것

- mypy와 전체 정적 3종은 돌리지 않았다. 새 integration 파일에 ruff check와 format만 돌렸다.
- 정확 tree CRLF 전체 회귀, coverage 7종, 회귀 목록 896, 작성자의 필수 변이 33·선택 4는 다시 돌리지 않았다.
- RC-3 칸은 탐침으로 실행하지 않았다. 코드 읽기와 변이 생존으로만 판단했다.
- 실제 Qt·화면·스크린리더, Credential Manager, 네트워크, 실장비는 확인하지 않았다.

## 9. 운영

- 하위 에이전트, Workflow, herdr, 네트워크, Git 쓰기, 자동 메모리 쓰기는 모두 0이다.
- 쓰기는 이 폴더에만 했다. 예외가 하나 있다: 초기 diff 대조 때 Git Bash `/tmp`에 임시 diff 2개를 썼고, 같은 명령에서 바로 지웠다. 잔여 0을 확인했다.
- `git status --short`는 시작 때와 같다(untracked 4개, 내 변경 0).

## r3 재확인 원문

RECHECK_PASS — G-P16b-1 r3(GP16B1-RC-01, decisions-r6 (a)). 새 OPEN: S0 0 / S1 0 / S2 0 / S3 0. r2→r3 diff는 RR-47·census·§11.4 분모 표(RR 47, 단위 1 132, G16 예정 831)와 그에 딸린 수 표기뿐이다. 제품 `device_policy.py`는 r1·r2와 bytes가 같다(`ff60a500…`). RR-47은 그림자 RESTORED → revert → select(CONFLICT/UNOBSERVED, 파일 불변) → 다시 select(SAVED)를 결정적으로 단언한다. main `1366de2` + r3 후보에서 G16 3파일이 LF·CRLF 각 786/786이다. RC-3은 RR-47에서만, MP9-6은 RR-46에서만 KILLED다.

# G-P16b-1 r3 재확인(p9)

## 0. 대상·독립성

- **배정.** root 배정 r88이다.
- **검토자.** rcy-claude-p9다. 이 단위의 R1 비작성자 검토자이고, 구현 작성자(pA)도 계약 작성자(pB)도 아니다. 모두 Claude이므로 D06 예외다.
- **대상.** `build/g-p16b-1/r3/`(report `602e4c32…`, case-space-r3 `3650892e…`)
- **판정.** `build/g-p16b-contract/decisions-r6.json`(GP16B1-RC-01 option (a), O-2)
- **방법.** 실행기는 `tools/run.py`다(`tools/setup.py`가 p9 R1 실행기에서 상수 3개만 바꿔 만듦).
  - `git archive 1366de2` 508파일을 blob id로 대조한 뒤 r3 후보 5파일을 덮는다.
  - 각 실행은 1회이고 자동 retry는 0이다. 시험 프로세스는 1개씩 돌렸다.

## 1. 확인 항목

| 항목 | 결과 | 근거 |
| --- | --- | --- |
| r2→r3 diff 범위 | **맞다** | integration: `RR_NAMED`에 `"select_after_shadow_revert"`, RR-47 분기(+28줄), census(`len(RR_NAMED) == 13`, ID 1~47), docstring·구획 주석의 "re-query 46"→"47". 문서: §11.4 RR 칸에 ⑦ RR-46·RR-47과 수 47, 합 130→132, 합계 문장(132 + 63 = 195, 636 + 195 = 831), §11.13 분모 줄을 r3 값으로 고침, 상태 줄에 §11.14, §11.14 추가. 그 밖의 변경은 없다 |
| O-2(덧붙이지 말고 표를 고침) | **맞다** | §11.4 표와 합계 문장 자체를 r3 값으로 바꿨다. §11.13의 옛 분모 줄도 "r3에서 다시 고쳤다"로 고쳤다 |
| 제품 bytes | **같다** | `device_policy.py` r1(`candidate/`)·r2·r3 모두 `ff60a500c71c1571`. unit `81f7a170…`·ui `8d0c1066…`도 r1·r2와 같다 |
| RR-47 순서와 단언 | **맞다** | 시험 `:1284-1311`. (1) 일시 시작 → 훑기(AUTO) → 재조회 step 뒤 BROWSING, `file_policy` GPU(`_loaded`가 RESTORED일 때만 채움), 알림 [UNAVAILABLE] (2) `revert()` → RESTORED·GPU, 알림 [UNAVAILABLE, RESTORED] (3) `select(CPU)` → job 2 결과 CONFLICT/UNOBSERVED, 상태 CONFLICT·current CPU, 문구 `t_unobserved(CPU, GPU)`, 알림 끝 CONFLICT, 파일 v1(GPU) (4) 다시 `select(CPU)` → job 3 SAVED, 파일 v1(CPU), store 호출 `load, load, save, save` |
| RR-47 결정성 | **결정적** | manual worker의 index 단위 `step`, 손 시계(`rig.clock.t = 105.0`)만 쓴다. sleep·실제 시간 대기가 없다 |
| RR-47 oracle | **손 literal** | `t_unobserved`(`:814-816`)는 손으로 쓴 문장 조각과 `said`다. 제품 `status_text`를 기대에 쓰지 않는다(파일 import에 `status_text` 없음) |
| RC-3 | **KILLED(RR-47만)** | 786 node 중 RR-47 1개만 실패. `:1302` `('SAVED', '') == ('CONFLICT', 'UNOBSERVED')`(첫 선택이 바로 저장됨). RC-3 JSON은 r2 재확인 원본과 byte가 같다 |
| MP9-6 | **KILLED(RR-46만)** | 786 node 중 RR-46 1개만 실패. `:1267` 같은 단언. r3 JSON으로 만든 변이 파일이 p9 R1의 MP9-6 파일과 byte가 같다(`083811cd…`) |
| G16 3파일, `1366de2` + r3 후보 | **LF 786/786, CRLF 786/786** | `runs/c-lf`(35.0초), `runs/c-crlf`(32.6초). 수집 RR 47개(RR-46·47 포함), skip 0 |

## 2. 실행(기록 `runs/<label>/`)

| label | 내용 | 결과 |
| --- | --- | --- |
| `c-lf` | 후보 LF | 786 passed |
| `c-crlf` | 후보 CRLF | 786 passed |
| `m-RC-3` | RC-3(`mutants/RC-3.py` `c4290ab7…`) | 1 failed(RR-47) |
| `m-MP9-6` | MP9-6(`mutants/MP9-6.py` `083811cd…`) | 1 failed(RR-46) |

- **L34.** 실행 전 최저값은 RAM 12.8 GB, commit 8.3 GB였다. TEMP 잔여는 0이다.

## 3. 관찰(발견 아님)

- **docstring 수 갱신.** 배정 문구의 "새 행과 census, §11.4 분모 표"에 더해, integration docstring과 구획 주석의 RR 수(46→47)도 바뀌었다. 같은 사실의 수 표기이므로 범위 안으로 본다.
- **"그림자 RESTORED"의 관측 방식.** 그림자 상태를 직접 읽지 않는다. 대신 `view().file_policy == GPU`(RESTORED일 때만 채워짐)와 "알림 없음"으로 본다. 제품 `_loaded`의 조건과 맞아 충분하다.

## 4. 확인하지 않은 것

- r3 보고의 integration 367 LF·CRLF와 정적 3종은 다시 돌리지 않았다(G16 3파일 실행이 integration 전체를 포함한다).
- 회귀 목록 896, 필수 변이 전체, 정확 tree CI·coverage는 범위 밖이다.
- 실제 Qt·실장비는 범위 밖이다(단위 2).

## 5. 운영

- **하위 에이전트.** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** `build/g-p16b-1/r3-recheck-p9/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 자동 메모리에는 쓰지 않았다.
