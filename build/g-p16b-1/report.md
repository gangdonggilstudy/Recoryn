**REVIEW_READY — G-P16b-1(단위 1): 계약 r3 + decisions-r1~r4 구현. 새 행 130(BASE FAIL 100 → 후보 PASS), G16 3파일 784 LF×3·CRLF×1, 회귀 목록 896, 정적 통과, 필수 변이 33/33·선택 4/4 KILLED(HEAVY 승인 r71). main.py는 바꾸지 않았다. 자기 최종 승인 아님.**

# G-P16b-1 구현 보고(rcy-claude-pa, 구현 작성자)

- **배정:** root 대기 입력(조사 02 다음). 계약 작성자는 rcy-claude-pb이고, 검토는 다른 세션이 한다.
- **기준:** main `8e4e533`. 계약 r3(contract `8dceda0e…`, cases `6f9fe2a5…`), decisions-r1~r4, 재확인 R3 ACCEPTABLE S3 6
- **하위 에이전트·Workflow:** 0. **Git 쓰기:** 0. **interpreter:** 프로젝트 `.venv` 3.13.1
- **실제 자원:** Credential Manager·네트워크·실장비는 쓰지 않았다.

## 1. 산출(`build/g-p16b-1/`)

| 파일 | sha256(앞 16) | 내용 |
|---|---|---|
| `case-space.md` | `14e5e988f2a003f1` | 경우의 수 봉인본. 코드 0인 상태에서 썼다 |
| `candidate/src/recoryn/app/device_policy.py` | `ff60a500c71c1571` | 제품(+333/−62) |
| `candidate/tests/unit/test_device_policy.py` | `81f7a1709a225a4d` | RB 16, TX 10, census |
| `candidate/tests/integration/test_device_policy.py` | `398bd1ec8af015bd` | RR 45, UO 15, PF 17, RT 8, KC 19, X-B1·X-B3, census, 01b 5곳, X-02 재기대 |
| `candidate/tests/ui/test_device_policy_ui.py` | `8d0c10664bda88df` | :700 01b 한 곳 |
| `candidate/docs/testing/g16-device-policy-cases.md` | `6ac3204379511855` | 상태 줄 + 자기완결 §11(봉인본 본문 + §11.12 구현 결과) |
| `diffs/*.diff` | | BASE 대비 diff |
| `mutants/*.json`, `mutants/results.json` | results `11d2b8ca5430fe52` | 변이 37 span과 판정 |
| `heavy-request.md` | `6215d9e1d6666fc8` | 승인된 HEAVY 요청 |
| `tools/` | | run.py(archive + overlay 실행기), make_mutants.py, run_mutants.py, make_doc.py |
| `runs/*/summary.json`, `pytest.log` | | 모든 실행의 증거 |

- **파일 집합:** 계약 §2와 같다. `main.py`·`ai_bridge.py`·다른 시험 파일은 바꾸지 않았다.
- **문서 시점:** g16 문서는 게이트 뒤에 결과 절만 갱신했다. 코드·시험 4파일은 모든 게이트·변이 실행의 overlay와 byte가 같다(대조 확인).

## 2. decisions-r4 조건 반영(구속, 봉인 전 사례 문서에 기록)

| 조건 | 구현과 행 |
|---|---|
| R3-I1 | 첫 요청 lock 안에서, 재조회가 채택했지만 #4로 표시되지 않은 revision을 None으로 되돌린다(`_begin_request`). RR-41 기대 CONFLICT/UNOBSERVED, N1 = RR-44, PM-49. PM-42는 RR-36이 검출 |
| R3-I2 | SpyLock으로 요청 호출 동안의 GUI 획득만 센다. RR-36 = 1, 요청 2회 RR-45 = 1, PM-53 |
| R3-I3 | 단위 2 범위(§11.10에 수명 정의) |
| R3-01 | :23을 "미관측 맹목 덮기 0"과 예외 2개(G16 시작 load, KC-01)로 바꿨다 |
| R3-02 (i) | LOADING 중 비훑기 명시 commit은 무동작이다(notify 0). KC-18, PM-50 |
| R3-03 (i) | `reset_allowed` = INVALID 또는 (BROWSING이고 그림자 INVALID). G16-N reset 12행은 그대로 PASS다. KC-19, TX-09·10, PM-51·52 |
| R3-04 6건 | 진입 generation(증가 전), origin(진입 직전 current), 닫힌 뒤 무동작, BROWSING 응답 notify(announce=False), 입력 표지 수명(단위 2), `_Chain` 임계 구역 직접 대입 |
| R3-05 6건 | RR-36·45 spy, KB-46·Escape 저장 0 정의와 U 재기대 문장(§11.10, 단위 2), PM-27 정정과 PM-48 분리, RR-40 Tick 주입, X-B1 약 8 s(실측 8.2 s) |
| R3-06 | g16 문서 §11이 r2·r3 표와 정의를 모두 담는다. 회귀 목록을 단위 1에서 실행했다 |

## 3. 실측

| 항목 | 결과 | 증거 |
|---|---|---|
| 영향(새 제품 + 기존 시험) | 21 FAIL, 모두 계약 01b 목록(R-64~72, X-02, X-04, X-09, X-10, U-65~72) | `runs/prod-oldtests-lf` |
| BASE FAIL(BASE 제품 + 후보 시험) | RB 6, RR 45, UO 5, PF 15, RT 0, TX 10, KC 19 = **100**. 손 예상(§11.8)과 같다. X-02·X-B1·X-B3도 FAIL | `runs/basefail-lf-2` |
| G16 3파일 LF | 784 passed ×3(32.08 / 32.39 / 31.58 s) | `runs/cand-g16-lf-2·3·4` |
| G16 3파일 CRLF | 784 passed(31.79 s) | `runs/cand-g16-crlf-1` |
| 회귀 목록(resource_policy_ui, gpu_runtime_ui, integration resource_policy, deletion_history_authority) | 896 passed | `runs/regress-lf` |
| ruff check · format --check · mypy | 0 · 0(244) · 0(100 source files) | `runs/static-lf` |
| 시간 | BASE 650 / 23.54 s → 후보 784 / 약 32 s. X-B1 8.18 s, 나머지 새 행 약 0.4 s | `runs/cand-g16-lf-2`(durations) |
| 변이(HEAVY A) | CONTROL 520 passed. 필수 33/33, 선택 4/4 KILLED. 기대 검출 행 누락 0, error 0, 약 11.5분 | `mutants/results.json` |

- **작성 중 정정 1건:** 첫 BASE 실측에서 UO-13~15가 시험 장치의 `monotonic=` 전달 때문에 TypeError로 실패했다. 시계는 poller가 있을 때만 넘기게 고쳐 의미 실패로 드러냈다. UO-15는 예상대로 BASE PASS다.
- **L34:** 최저 RAM 10.0 GB, 커밋 4.8 GB(HEAVY 직전 10.3 / 7.7). 동시 시험은 1개였다. TEMP(`recoryn-pa-gp16b1-runs`)는 정리했다.

## 4. 검토자 확인 요청(작성자 해석, §11.2)

- **I-1:** R3-I1의 "표시"는 #4 행 적용만 뜻한다. 결과는 보수적이다(그림자에서만 본 재조회 결과 뒤의 첫 저장은 CONFLICT/UNOBSERVED, 덮기 0).
- **I-2:** TX-09·10 문장은 작성자가 정했다.
- **I-3:** REFUSED 채택과 revert의 그림자 CONFLICT 채택도 GUI가 `chain.lock`을 잡는다(G16 CONFLICT 채택과 같은 성질).
- **I-4:** `_saved(ticket, result, generation=None)`. 기존 UI 시험이 2인자로 직접 부르므로 호환을 유지했다.
- **I-5:** 자리 판정은 `path()` 안 drive 판정 뒤, `check_path` 앞에 둔다. 파일 조상 아래의 lstat이 FileNotFoundError(winerror 3)라 `check_path`가 건너뛰기 때문이다.
- **I-6:** PM-27(문장)과 PM-48(대기 reason)을 나눴다.
- **I-7:** `select(user=True)`는 정책을 먼저 검사한다.
- **I-8:** R3-02 무동작은 notify도 0이다.

## 5. 남는 것

- **기존 G16 변이 M01~M19·GM1~GM10 재실행:** root 판정 r71에 따라 정확 tree QA 때 정한다.
- **정확 tree CRLF 전체 회귀 + coverage 7종:** root HEAVY
- **공개 순서:** 단위 1 공개는 지금의 main.py 사슬이 오른 뒤다(decisions-r1). 단위 2는 GS-P01c와 G-P16b-1 공개 뒤다.
- **Qt 신호 사실과 닫기 지연 실측:** 단위 2
- **기준 주의:** main이 8a11ecf로 올라갔다(r71 알림). 후보 5파일은 8e4e533 기준이다. 8a11ecf가 바꾼 파일(content.py, ai_bridge.py 등)은 후보 파일 집합과 겹치지 않는다. 정확 tree는 root가 공개 시점 HEAD 위에서 다시 맞춘다.
