ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — GS-P01a(G02B-01) root 비작성자 재확인 R2. R1의 GPA-R1-01~04와 RM-5 메모가 모두 CLOSED다.
- **새 node 판별력.** 최종 helper로는 BASE ddbb909판과 후보판 모두 PASS다. attempt1과 attempt1b로는 두 판 모두 고정 단언 `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW`에서 FAIL했다. 걸린 시간은 0.16~0.71 s로 timeout이 아니다. 3회씩 반복해도 같았다.
- **bytes와 변경 범위.** privacy.py와 신규 모듈은 r1과 bytes가 같다. 시험 파일은 869행 한 줄과 새 node 하나만 바뀌었다(재구성 대조와 AST 대조).
- **입력 hash.** 사례 문서 입력 hash 11개를 다시 계산했고 모두 일치했다.

# GS-P01a root 비작성자 재확인 R2

- **검토자.** 오케스트레이터 rcy-claude04가 띄운 하위 에이전트다. 작성자 rcy-claude-pa와 rcy-claude-p9 어느 쪽도 아니다. 같은 모델이라 D06 예외이고, 단독 최종 승인이 아니다.
- **저장.** 하위 에이전트의 .md 쓰기를 하네스가 막았다. root가 증거 hash를 대조한 뒤 이 본문을 저장했다.
  - `evidence/static-check.json` 481c47c0…
  - `evidence/runs-summary.json` 0bb4a99a…
  - `work/rv2_run.py` dd5c4ee7…
- **대상.** 작성자 r2 `build/gs-p01a/r2/report.md` `13c70c2b…`(REVIEW_READY)와 `response.md` `0db54e26…`다. 작성자 §6 산출 hash 14개를 다시 계산했고 모두 일치했다.
- **입력.** R1 검토 `review-root-r1/report.md` `38cc4cee…`, 판정 `decisions-r2.json` `948b9d2a…`.
- **BASE.** main `ddbb909`. 4d7b297과 다른 3파일 중에 privacy.py와 시험 파일은 없다.
- **쓰기 범위.** `build/gs-p01a/review-root-r2/`(work/, runs/, evidence/)만 썼다. 저장소 편집, Git 쓰기, herdr, 네트워크, 자동 메모리는 모두 0이다. `git status --short`는 시작 때와 같다.

## 1. R1 발견과 메모의 상태

| ID | 상태 | 근거 |
| --- | --- | --- |
| GPA-R1-01(S2) | **CLOSED** | 판정 (a)대로 처리했다. 869 node는 유지하고, 새 node `test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view`를 그 바로 뒤(r2 890~946행)에 더했다. 판별력 회복은 §3에서 독립 재현했다. "목적 유지" 문장은 사례 문서 §1 범위(47~53행)와 §9 869 표 아래에서 판별력 손실과 보완으로 고쳐졌다 |
| GPA-R1-02(S3) | **CLOSED**(단위 범위) | §2.1 표 아래에 "C-G2의 명시 예외" 문단이 있다(82~85행). 후보 `privacy.py:1570` `setText(self._status_errors.get(kind) or status)`와 맞고, §10.2 서술과도 모순이 없다. 계약 문구 수정은 판정대로 다음 계약 판으로 이월된다 |
| GPA-R1-03(S3) | **CLOSED** | ① 머리말이 r2이고 E = Ω = 276이다. §4.1 E 열은 168/90/10/8/276이다. ② 입력 hash 4개를 정정했다(§4 표 참조). ③ §7은 helper `settle_privacy`·`spin_privacy`, fixture `panel`·`seed`로 바뀌었고, 신규 모듈 26~27행의 실제 import와 같다. ④ 머리말 변경 파일에 `test_secret_lifetime_ui.py`가 들어갔다 |
| GPA-R1-04(S3) | **CLOSED** | §6.2 "GD-23 A의 부수 결과"에 reset_clock 항목이 있다. 생략되는 두 처리, 다른 kind의 이전 표시 잔류, 권한 영향 0(정적 추론)을 적었다. 후보 `:1631-1635`가 balance 표시와 전 kind `_request_view`임을 확인했다. 행 추가는 0이다 |
| RM-5 메모 | **CLOSED** | §10.1 (3)에 적혀 있다. 신규 모듈에서는 생존하고, 관련 6모듈(1335 PASS)에서 55건 KILLED다. 즉 검출은 suite 수준에서 이뤄진다 |

## 2. bytes 동일성과 시험 파일 변경 범위(`evidence/static-check.json`)

| 파일 | r1 = r2 | sha256 | git blob |
| --- | --- | --- | --- |
| privacy.py | 같음 | `ba778379…` | `dfee75dc…` |
| test_gsp01a_consent_status_ui.py | 같음 | `ac83599c…` | `673ae418…` |
| test_secret_lifetime_ui.py | 다름(의도) | `29e3282c…` → `89007a69…` | `aa73994c…` → `b8b0f76d…` |
| 사례 문서 | 다름(의도) | `d147db49…` → `1bfcfb97…` | `7f1893f0…` → `d8c36389…` |

네 파일 모두 LF이고 CR은 0이다.

- **BASE 재구성.** r2 시험 파일에서 새 함수와 그 앞 빈 줄 2개를 빼고 869행을 원래 줄로 되돌리면, ddbb909 파일(`859555b9…`, blob `6d175a1c…`)과 bytes가 같다. 새 함수만 빼면 r1 파일과 bytes가 같다.
- **AST 대조.** 함수 수는 18에서 19가 됐다. 추가 1, 삭제 0이고, 바뀐 것은 `…_cannot_mask_rejected_scope` 하나다(869행). 새 함수는 그 바로 뒤에 있고 helper는 바뀌지 않았다.
- **R1 변형과의 차이.** 새 node를 R1 검토 변형 `test_rv869_refresh.py`(`121c1c2c…`)와 diff했다. 다른 곳은 이름, docstring, 고정 메시지뿐이고 준비, 구동, 회복 단언은 같다.
- **ruff.** r2 시험 파일에 대해 `ruff check`와 `ruff format --check` 모두 PASS다.

## 3. 새 node 독립 실행(`work/rv2_run.py`, `evidence/runs-summary.json`)

**실행 조건**
- 실행기는 검토자 소유다. tree는 `git archive ddbb909`로 만들고 blob id로 대조했다.
- 제품은 두 판이다. base는 privacy.py `186e3cf7…`, cand는 `ba778379…`다.
- helper 변형은 독립으로 만들었다(AST로 `settle_privacy` 범위를 찾아 교체).
  - attempt1: `build/priv-flaky-01/candidate-attempt1.py`(`70601593…`)의 helper다.
  - attempt1b: attempt1에 첫 대기 전 명시 retry를 더했다.
  - 결과 bytes는 작성자 변형과 같다(`75bee1cc…`, `f02aff60…`).
  - helper 블록은 R1 변형 `test_rv869_refresh_attempt1(b).py`와도 같고, helper 밖은 r2 파일과 같다.
- 판정 기준은 실패 행이다. 고정 단언 `assert not returned, "…REFRESHED_STALE_VIEW"`가 attempt1에서는 897행, attempt1b에서는 901행이다. 이 행에서 실패했는지 traceback으로 확인했다.

**1회 실행 결과(LF, 두 node를 한 프로세스에서)**

| 제품 | helper | 869 node | 새 node |
| --- | --- | --- | --- |
| BASE | final | FAIL(채택 줄, 예상) | **PASS** 0.27 s |
| 후보 | final | PASS | **PASS** 0.26 s |
| BASE | attempt1 | FAIL(채택 줄) | **FAIL 고정 단언** 0.18 s |
| 후보 | attempt1 | FAIL(회복 단계 bounded gate timeout, 5.6 s) | **FAIL 고정 단언** 0.16 s |
| BASE | attempt1b | FAIL(채택 줄) | **FAIL 고정 단언** 0.17 s |
| 후보 | attempt1b | **PASS(놓침, R1 재현)** | **FAIL 고정 단언** 0.17 s |

**추가 실행**
- **반복(LF, 새 node만).** 6조합 × 3프로세스를 돌렸다. final은 6/6 PASS다. attempt1과 attempt1b는 두 판 모두 3/3 고정 단언 FAIL이다(0.40~0.71 s).
- **timeout 여부.** 새 node의 FAIL 21건 중 timeout으로 난 것은 0건이다.
- **CRLF 표본.**
  - 후보 + final: 두 node 모두 PASS다.
  - 후보 + attempt1b: 869 node는 PASS(놓침), 새 node는 고정 단언 FAIL이다.
  - BASE + attempt1b: 새 node가 고정 단언 FAIL이다.
- **모듈 맥락.** 후보 + final로 `test_secret_lifetime_ui.py` 전체를 LF로 1회 돌렸다. 132/132 PASS, 49.0 s다.
- **작성자 결과와 대조.** 작성자 response §1.2와 사례 문서 §9 표와 일치한다.

**판별 원리(정적)**
- `_action("stt","refresh")`는 `_request_view`를 부른다. 이때 새 nonce가 생기고, sent와 desired는 같은 intent다. capacity가 포화라 submit이 거부된다. 그러면 pending이 False가 되고 `_scope_retry.start()`가 돌며, 낡은 캐시 `_views["stt"]`는 남는다.
- PRIVR-01 helper는 "캐시 있음 + sent == desired + 다른 kind CHECKING"을 완료로 센다. 그래서 즉시 반환하고 `returned = True`가 되어 고정 단언에서 FAIL한다.
- 최종 helper는 영수증 nonce가 새 nonce와 맞지 않는다. 그래서 0.03 s 경계에서 "bounded fixture gate"로 끝나고, except에 잡혀 PASS한다.

## 4. 사례 문서 입력 hash 재계산(모두 일치)

| 입력 | 문서 값 | 실제 sha256 |
| --- | --- | --- |
| build/gs-p01a/case-space.md | `cf128cc1…` | `cf128cc13b7ecc54…`(봉인 파일과도 같음) |
| build/gs-p01-contract/r4/contract.md | `cc36dc48…` | `cc36dc486c8ae2cc…` |
| build/gs-p01-contract/r4/cases.md | `4df90e70…` | `4df90e708bce0594…` |
| build/gs-p01-contract/cases-draft.md | `9db1d73a…` | `9db1d73adb93c1b1…` |
| build/gs-p01-contract/contract-draft.md | `2cf88689…` | `2cf88689a0775295…` |
| build/gs-p01-contract/decisions-r1.json | `512c4d51…` | `512c4d517271464c…` |
| build/gs-p01-contract/decisions-r2.json | `cc12dc1f…` | `cc12dc1f3413cf7e…` |
| build/gs-p01a/work/privacy.diff | `60da3d3f…` | `60da3d3f3304d9b3…` |
| build/gs-p01a/p9/takeover-notes.md | `dda65c1f…` | `dda65c1f80886311…` |
| build/gs-p01a/review-root-r1/report.md | `38cc4cee…` | `38cc4ceeae04956c…` |
| review-root-r1/work/variants/test_rv869_refresh.py(§1) | `121c1c2c…` | `121c1c2c2252d080…` |

- `build/gs-p01a/decisions-r2.json`은 문서에 "(판정 원문)"으로만 적혀 있고 hash가 없다. 실제 값은 `948b9d2a…`다.
- §9 후보 값도 맞다.
  - 줄 수: privacy.py 1778, 신규 모듈 453, 시험 파일 993
  - 크기와 sha256도 문서 값과 같다.

## 5. 관찰(발견 아님, 비차단)

- **O-1.** 사례 문서 머리말의 BASE는 `4d7b297`이고, R1과 판정은 `ddbb909`다. 두 커밋 사이 차이 3파일은 privacy.py, 시험 파일, 관련 모듈 밖이며 §9에 기록돼 있다. 공개 때 머리말을 현재 main으로 맞출지는 root가 정한다.
- **O-2.** C-G2 명시 예외(GPA-R1-02)와 X4 문구는 다음 계약 판으로 이월된다. 단위 파일 밖이며 판정과 같다.

## 6. 한계와 운영

**실행하지 않은 것**
- 다시 돌리지 않음: 신규 277, 관련 12+1모듈, HEAVY. 제품과 신규 모듈이 r1과 bytes가 같고, 신규 277은 R1에서 이미 독립 재현했다.
- 처음부터 실행 안 함: 실제 GUI, 실장비, Python 3.11, 원격 CI, 전체 suite·coverage.
- GPA-R1-04의 영향은 여전히 정적 추론이다.
- 결정성은 조합마다 3회만 돌렸다. 스트레스 시험은 하지 않았다.

**운영**
- **L34.** 매 pytest 프로세스 전에 실행기 안에서 확인했다.
  - 시작 시: RAM 12.47 GB, 커밋 여유 7.37 GB
  - 최저: RAM 10.77 GB, 커밋 여유 5.97 GB
  - pytest 프로세스 28개를 한 번에 1개씩 돌렸고, HEAVY 실행은 0이다.
- **사고(공개).** 초기 출력 명령 하나가 `python3` 스텁에서 멈춰 TaskStop으로 중지했다. 그 명령이 쓴 파일은 없다.
- **임시 파일.** tree와 TEMP는 `review-root-r2/{trees,tmp}`에 두었고 실행 뒤 삭제했다.
- **하위 에이전트.** 0개다.

**증거 파일**
- `build/gs-p01a/review-root-r2/evidence/static-check.json` `481c47c0…`
- `build/gs-p01a/review-root-r2/evidence/runs-summary.json` `0bb4a99a…`
- `build/gs-p01a/review-root-r2/work/check_static.py` `de11c896…`
- `build/gs-p01a/review-root-r2/work/rv2_run.py` `dd5c4ee7…`
- `build/gs-p01a/review-root-r2/work/summarize.py` `cb868404…`
- `build/gs-p01a/review-root-r2/work/variants/test_secret_lifetime_ui.{final,attempt1,attempt1b}.py`
- `build/gs-p01a/review-root-r2/runs/<label>/`
