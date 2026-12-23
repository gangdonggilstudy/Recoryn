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
