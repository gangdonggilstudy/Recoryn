# TEST-UI-RECEIPT-02 경우의 수(구현 전 작성, 2026-12-23)

작성: rcy-claude-pb(w5:pB, 이 단위의 작성자). 기준 BASE는 `fb6c500`이다. U2는 R16이 BLOCKED라 R15 spec(`fix-r15/spec-exact23-r15.json`, `c154fca8…`) overlay를 쓴다.

## 요구사항과 위험

G11 Ua·Ub 행은 정책·접수·표시의 oracle로만 판정해야 한다. `env` fixture가 만들어진 뒤 흐른 실행 시간이 판정에 끼면 안 된다.

결함:
- 제품에서는 창 타이머 tick이 창 `HistoryAuditCoordinator`에 5 s 주기(REQUEST_INTERVAL_NS) 삭제 이력 감사를 요청한다.
- 모듈 범위 `env`는 결정적 tick을 위해 `window.timer.stop()`을 한다(`:91`). 그래서 Library 초기화 때 만든 영수증(LIFETIME_NS 30 s) 하나만 남는다.
- `env` 구간이 30 s를 넘으면 Job claim과 block_pending이 실행 시간만으로 HISTORY_UNAVAILABLE이 된다.
- 증거:
  - sweep `build/test-ui-receipt-sweep-01`: U2 정상 수명에서 17 FAIL, 나이 30.01 s 이상, `job_authority` 17과 1:1.
  - 원격 CI core 3.13: G11-UB-43~48 6 FAIL(`build/ci-evidence/u2-85a16d4-core313.log`, root 통보).

## 입력·분모·ID (변경 0)

|차원|정의(시험 파일)|값|
|---|---|---|
|Ua|`UA = product(POLICIES, KINDS, BACKENDS, STAGES)`(`:41`), 단언 `:52`|3×3×4×4 = **144**, ID `G11-UA-001`~`144`|
|Ub|`UB = product(POLICIES, UB_PATHS, UB_STAGES, (known, unknown))`(`:476`), 단언 `:482`|3×2×4×2 = **48**, ID `G11-UB-01`~`48`|
|모듈 node|Ua144 + Ub48 + manifest 2 + T29·T30·T31 + 보조 3(GATE2·NOCAPTURE·DIARIZE)|**200**|

`env`를 쓰는 행은 Ua와 Ub를 합친 **192**행이다. 나머지 6개 시험은 행마다 새 창을 만드는 함수 범위 `lone`을 쓰고, 이번에 바꾸지 않는다. 새 ID, 새 parametrize, 분모 변경은 없다.

## 바꾸는 것

- `Window.audit()`을 추가한다. 공개된 `SEnv.audit()`(fb6c500 `tests/ui/test_device_policy_ui.py:264–275`)과 같은 동작이다.
  1. 창의 `_request_history()`를 그대로 부른다. 제품 `_tick`의 첫 동작과 같은 메서드이고, 감사가 due인지는 창 coordinator가 정한다.
  2. 감사가 시작됐으면 `_history_tasks`가 빌 때까지, 즉 응답이 전달될 때까지 기다린다.
  3. `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
- `test_ua_policy_display_and_gate`와 `test_ub_owned_resource_display`의 시작(row 해석 직후, monkeypatch 전)에서 `env.audit()`을 1회 부른다.
- 정책 선택, 준비, 접수, Job, 표시 동작이 아니므로 oracle(`expected`, `note`, `ub_expected`, 각 단언)은 바꾸지 않는다.
- 제품 source 변경은 0이다.
- G11 사례 문서에는 기존 절을 고치지 않고 끝에 fixture 해석 절 1개를 덧붙인다.

## 이 변경의 oracle과 실행 분모

수명 단축 기제는 TEST-G16S-AUDIT-01 `short_lifetime.py`(`77754100…`) 사본으로 만든다. 기본 수명 인자만 6 s로 줄이고 5 s 요청 간격은 그대로 둔다. 실행마다 `receipt_trace` r2 사본으로 `job_authority` state와 `valid()` 영수증 나이를 기록한다.

|ID|tree|시험 파일|수명|선택|기대(손 판정)|
|---|---|---|---|---|---|
|K1|BASE|원본|6 s|`env` 192행(`-k "test_ua_policy or test_ub_owned"`)|FAIL ≥ 1. 실패 행은 `job_authority`=HISTORY_UNAVAILABLE, `valid()` False 나이 ≥ 6 s. 개수는 실행 속도에 따라 다르다|
|K2|BASE|수정|6 s|같은 192행|192 PASS, HISTORY_UNAVAILABLE 0, 행마다 READY|
|K3|U2(R15)|원본|6 s|같은 192행|FAIL ≥ 1, 기제는 K1과 같음|
|K4|U2(R15)|수정|6 s|같은 192행|192 PASS, HISTORY_UNAVAILABLE 0|
|N1|BASE|수정|정상|모듈 200, LF|200 PASS|
|N2|BASE|수정|정상|모듈 200, CRLF(`.py`)|200 PASS|
|N3|U2(R15)|수정|정상|모듈 200, LF|200 PASS. 원본은 이 기계에서 17 FAIL이었다(sweep r5)|
|N4|U2(R15)|수정|정상|모듈 200, CRLF|200 PASS|
|V1|BASE|수정에서 Ub 호출만 제거|6 s|Ub 48행|FAIL ≥ 1. 두 호출 지점이 각각 필요한지 확인|
|V2|BASE|수정에서 Ua 호출만 제거|6 s|Ua 144행|FAIL ≥ 1|

판정 규칙:
- FAIL 개수는 실행 속도에 좌우되므로 "있음/없음"과 기제(trace)로 판정한다.
- 수정본의 PASS는 같은 실행에서 HISTORY_UNAVAILABLE 0이고, 영수증 최대 나이가 6 s 미만일 때만 기제 해소로 센다.
- V1·V2에서 import 실패, 수집 실패, timeout은 kill로 세지 않는다.
- 정적 검사: 수정 파일에 `ruff check`와 `ruff format --check`. CI mypy 범위(`src/recoryn scripts packaging`) 밖이므로 mypy는 참고로만 BASE와 수정본의 오류 수를 비교한다.

## 실행 규칙

- 사본은 이 폴더 아래에 두고, TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-receipt02\` 아래에 두며 실행 뒤 지운다.
- 동시 시험 프로세스는 2개 이하이고, 실행 직전에 사용 가능 메모리 3 GB 이상을 확인한다.
- 전체 suite, 정확 tree QA, 전체 coverage는 하지 않는다(root HEAVY).
- 결과는 각 1회 실행이고 자동 retry는 0이다.

## 범위 밖·한계

- `lone` 시험: 함수 범위라 영수증이 시험마다 새로 생긴다(sweep 실측 최대 나이 2~5 s).
- device_policy: 이미 공개됐다.
- 다른 UI 모듈: sweep 판정이 낮음이다.
- basis_a11y: 동적 확인이 HEAVY 요청 상태다.
- 감사가 일시 I/O 오류로 실패하면 READY 단언이 정직하게 실패한다. 이것은 TEST-G16S-AUDIT-01 OBS-02와 같은 잔여 위험이다.

## r2 개정(1차 실행과 작성자 정적 자기 점검 뒤, 2026-12-23)

1차 실행 결과(`result-audit.json`):
- **K1(BASE 원본, 6 s)이 192 PASS였다.** 이 기계가 지금은 빨라 `env` 구간이 약 4~5 s였기 때문이다. 영수증 최대 나이 3.93 s로 6 s보다 짧았다.
- **K2 PASS는 창 coordinator 감사가 0회였다.** 수정 경로가 실행되지 않았으므로 기제 해소 증거로 세지 않는다. N1도 0회였고, N2는 1회(READY)였다.
- **V1·V2는 설계 결함이다.** 일부 행만 고르면 그 행을 위해 `env`가 새로 만들어지고 영수증도 새것이다. 구간이 짧아 원리상 실패할 수 없다. 결과는 보존하고 판별 근거로 세지 않는다.
- **K3(U2 원본)은 75%에서 작성자가 중지했다.** 기대대로 F 패턴이 나왔지만, 실패한 Ub 행이 30~60 s씩 기다려 시간 제한을 넘을 것이었다(`runs/K3-u2-orig/INVALID.json`).
- 수명은 요청 간격 5 s보다 짧게 줄일 수 없다(plugin 단언). 그래서 BASE에서는 시험 전용 `slow_rows`(Ua·Ub 행 본문 직전에 고정 지연만 넣음)로 느린 기계를 모사한다.
- BASE 원본의 실기 재현은 sweep `runs/base-short6-resource_policy-r4`에도 있다. 이 시험 파일과 제품은 cf1e561과 fb6c500에서 bytes가 같고, 부하 중 UB-03~05가 `job_authority`=HISTORY_UNAVAILABLE로 FAIL했다.

추가 판정 규칙: 수정본 PASS를 기제 해소로 세려면 두 조건이 모두 필요하다. 그렇지 않은 PASS는 무회귀 증거로만 센다.
- 같은 tree(또는 같은 지연)의 원본 실행이 FAIL이다.
- 수정본 trace에 창 coordinator 감사(`verify` fresh=false)가 1회 이상 있다.

|ID|tree|수정|조건|기대|
|---|---|---|---|---|
|K1b|BASE|원본|6 s + slow_rows 40 ms/행, 192행, maxfail 5|FAIL ≥ 1(기제 trace)|
|K2b|BASE|수정|같음, 192행 전부|192 PASS, coordinator 감사 ≥ 1, HISTORY_UNAVAILABLE 0|
|K3b|U2(R15)|원본|6 s, 192행, maxfail 5|FAIL ≥ 1(기제 trace)|
|K4|U2(R15)|수정|6 s, 192행|192 PASS, coordinator 감사 ≥ 1, HISTORY_UNAVAILABLE 0|
|V1b|U2(R15)|수정에서 Ub 호출만 제거|6 s, 192행 전체, maxfail 5|Ub 행에서 FAIL ≥ 1|
|V2b|U2(R15)|수정에서 Ua 호출만 제거|6 s, 192행 전체, maxfail 5|Ua 행에서 FAIL ≥ 1|
|N3·N4|U2(R15)|수정|정상, 모듈 200, LF·CRLF|200 PASS|

문구 정정(자기 점검 반영):
- Ub 정의 행 `:476`·`:482`는 BASE 기준이다. 수정본에서는 `:490`·`:496`이다.
- 모듈 200에서 192를 뺀 나머지 8 node는 manifest 2개(창 없음)와, `lone`을 쓰는 6개 시험이다.
- K1의 선택은 실제 spec에서 `-k "test_ua_policy_display_and_gate or test_ub_owned_resource_display"`다.
