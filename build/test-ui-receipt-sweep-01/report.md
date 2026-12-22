**FOUND — 영수증 만료 잠복 결함이 1개 모듈(`test_resource_policy_ui.py` `env`)에서 추가로 확인됐다. U2 정상 수명에서 17 FAIL이 재현됐고(이 기계, 실재), BASE에서는 잠복해 있다. 나머지 10개 모듈은 위험이 낮다(실측 여유 25 s 이상). `test_basis_a11y_ui.py`는 동적 측정을 하지 않았다(HEAVY 요청). 수정은 하지 않았다.**

TEST-UI-RECEIPT-SWEEP-01이다. 작성은 rcy-claude-pb(w5:pB)이고, 이 pane에서 앞서 일한 세션과는 다른 세션이다. 같은 모델(Claude) 사이의 검토·QA이므로 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 자기 결과를 최종 승인하지 않는다.

## 대상과 결함 형태

TEST-G16S-AUDIT-01과 같은 결함을 찾는다. 결함 형태는 다음과 같다.
- fixture가 창 타이머를 멈춘다(`window.timer.stop()`).
- 그래서 창 `HistoryAuditCoordinator`의 5 s 주기 감사가 돌지 않는다.
- 마지막 영수증(LIFETIME 30 s)이 만료되면 `job_authority`나 `_require_history`가 실행 시간만으로 HISTORY_UNAVAILABLE을 낸다.

대상은 `tests/ui`에서 `timer.stop()`을 쓰는 12개 모듈이다. 이 시험 파일들은 정확 23에 없으므로 BASE와 U2에서 bytes가 같다. device_policy만 정확 25(감사 수정)에서 다르다.

## 방법

1. **tree.**
   - BASE: `base.tar` 469개(git blob 일치 확인됨).
   - U2: BASE에 `fix-r15/spec-exact25-r15-audit.json`(`cbc6436b…`)의 시험·코드 24개를 얹었다.
   - spec의 문서 `docs/testing/g16-device-policy-cases.md`는 출처 bytes가 spec hash와 달라(아래 관찰 O-1) BASE bytes로 두었다. 시험 동작과는 무관하다.
   - LF로 만들었다. `trees-manifest.json`에 기록했다.
2. **시험 전용 plugin**(`plugins/`).
   - `receipt_trace.py` r2는 `DeletionHistoryIndex.valid()`의 영수증 나이와 결과를 노드별로 센다. 함께 `job_authority` state, `_require_history` 거부, `verify_deletion_history` 호출 위치를 기록한다. 원 결과는 바꾸지 않는다.
   - `short_lifetime.py`는 TEST-G16S-AUDIT-01 원 bytes(`77754100…`) 사본으로, 기본 수명 인자만 6 s로 줄인다.
3. **여유의 세 근거.**
   - (a) **실측**: U2 정상 수명 trace에서 True를 낸 `valid()`의 최대 나이. 여유 = 30 s − 이 값.
   - (b) **이력 상한**: 기존 정상 전체 실행 junit 3개로 계산했다(`junit_margins.py`, 스트리밍 파싱). BASE+감사수정(qa-exact1-r1), U2 R14, U2 R15다. 모듈 범위 fixture는 첫 사용 시험부터 각 사용 시험 끝까지의 junit 시간 합의 최대를 상한으로 본다(pA OBS-01과 같은 규칙). 함수 범위는 시험 1개의 최대 시간이다.
   - (c) **기제 확인**: 6 s 수명에서 실패가 나면 그것이 영수증 만료 때문인지 trace로 확인한다.
4. **운영 규칙.**
   - 실행은 한 번에 1프로세스(중간에 잠시 2개)였다.
   - 각 실행 직전 사용 가능 메모리 3 GB 이상을 확인했다(`memory-gate.json`).
   - TEMP와 basetemp는 C: 아래에 두고 실행 뒤 지웠다(C: 정리 완료).
   - 전체 suite는 돌리지 않았다.

## 결과 표

수치 출처: 실측은 `measured-u2-normal-r5.json`과 각 `runs/*/receipt-trace.json`, 이력 상한은 `junit-margins.json`, 6 s 확인은 `runs/*-r4/`. 이력 상한은 BASE / U2 R14 / U2 R15 순서다.

|모듈|Library 범위(위치)|U2 정상 실측: 최대 나이 → 여유|이력 상한|6 s 기제|위험|
|---|---|---|---|---|---|
|`test_resource_policy_ui.py`|**모듈** `env`(`Window`, `:87–91` Library+MainWindow+timer.stop)|**실패**: 169개 통과 뒤 31.6 s에서 True 최대 29.76 s, False 최소 30.01 s. `job_authority`=HISTORY_UNAVAILABLE 17 = FAIL 17(UB-20~)|7.15 / 26.69 / 23.61 s(여유 22.9 / 3.3 / 6.4)|U2: UA-035/036/039 FAIL, 나이 ≥6.03 s, `job_authority` 3. BASE: UB-03~05 FAIL, 나이 ≥7.23 s, 같은 기제|**실재(U2, 이 기계)** / BASE 잠복|
|`test_device_policy_ui.py`(대조)|모듈 `senv`/`uenv`/`closed`|U2 감사 수정본은 이번에 실행하지 않음(TEST-G16S-AUDIT-01 QA에서 PASS)|`senv` 17.44 / 39.01 / 36.12(U2 실제 FAIL 17 / 5). `uenv`·`closed` 5.4 / 5.9 / 5.4|BASE 원본 S: G16-S-075~077 FAIL, 나이 ≥6.01 s, `job_authority` 3 → 도구 사슬 양성 대조|`senv`는 수정 완료(별도 단위), `uenv`·`closed` 낮음|
|`test_manual_model_ui.py`|모듈 `env`·`world`|2.02 s → 28.0|`env` 10.26 / 11.69 / 10.13, `world` 0.6~1.6|U2·BASE PASS(332), 소비 최대 2.6 s|낮음(현재 소비가 모듈 초반에만 있음)|
|`test_basis_a11y_ui.py`|모듈 `env`(timer.stop은 개별 시험 `:1571`)|**미측정**(1254개 모듈, HEAVY)|모듈 시간 61.9 / 203.9 / 175.0. 3회 실행 모두 0 FAIL|미실행|낮음(정적 근거·이력), 동적 미확인|
|`test_blocked_reason_ui.py`|함수(`:97, 297, 775`)|2.90 → 27.1|최장 시험 0.66 / 2.23 / 11.61|최장 노드 G07-F-13: 6 s PASS, 나이 2.9|낮음|
|`test_capture_start_ui.py`|함수|1.97 → 28.0|최장 1.68|—|낮음|
|`test_gpu_runtime_ui.py`|함수|4.86 → 25.1|최장 3.87|—|낮음|
|`test_live_ui.py`|함수(`ui`)|3.34 → 26.7|최장 3.09|—|낮음|
|`test_pending_deletion_ui.py`|함수(모듈은 template·app만)|2.29 → 27.7|최장 4.79|—|낮음|
|`test_recovery_ui.py`|함수(`opened`)|2.56 → 27.4|최장 1.44|—|낮음|
|`test_secret_lifetime_ui.py`|함수(모듈 autouse는 저장소 준비뿐)|1.50 → 28.5|최장 1.12|—|낮음|
|`test_track_health_ui.py`|함수|2.37 → 27.6|최장 1.09|—|낮음|

- U2 정상 실측 10개 모듈 가운데 resource_policy만 실패했다. 나머지는 모두 PASS다.
- capture_start(거부 8), live(1), pending_deletion(40)의 `_require_history` 거부는 모두 `receipt=False`였다. 영수증이 아직 없거나 무효화된 상태(지연 감사의 초기 렌더링 등)에서 난 것이므로 나이 만료 기제가 아니다. 시험도 모두 통과했다.

**이력 상한과 실측의 관계.** 대조군 device_policy `senv`는 상한이 30 s를 넘는 U2 실행에서만 실제로 실패했다. 따라서 junit 합 규칙은 실제와 맞는다. 다만 영수증을 늦게 소비하지 않는 모듈에서는 과대평가한다. manual_model(상한 10 s, 실측 2 s)과 a11y가 그 예다.

## 모듈별 수정 방향(수정하지 않음)

|모듈|수정 방향|수정 파일|
|---|---|---|
|resource_policy|**필요.** TEST-G16S-AUDIT-01과 같은 방식이다. `Window`에 `audit()`을 추가한다. 창의 `_request_history()`를 그대로 불러 coordinator의 5 s 판단을 따르고, 감사가 시작됐으면 `_history_tasks`가 빌 때까지 spin한 뒤 `deletion_history_status() == {"status":"READY","code":""}`를 단언한다. 이것을 `env`를 쓰는 UA·UB 시험이 시작할 때 부른다. 입력·ID·분모·oracle은 바꾸지 않는다. 다른 방법인 함수 범위 전환은 비용이 크다|`tests/ui/test_resource_policy_ui.py`, `docs/testing/g11-resource-policy-cases.md`(fixture 해석 1항)|
|device_policy|`senv`는 TEST-G16S-AUDIT-01에서 수정했다. `uenv`·`closed`는 상한이 약 6 s라 지금은 필요 없다. 같은 helper로 맞출지는 선택이다|(선택) `tests/ui/test_device_policy_ui.py`|
|manual_model|지금은 필요 없다. 다만 `env`에서 늦게 소비하는 시험이 추가되면 상한이 약 12 s까지 열려 있다. 예방하려면 같은 `audit()` helper를 둔다|(선택) `tests/ui/test_manual_model_ui.py`, `docs/testing/g13-manual-model-cases.md`|
|basis_a11y|Job claim 전에 `_prepare_fixture_history`(fresh 감사)를 부르는 선례가 이미 있다(`:647–651`, 호출 `:664, 1124, 2234`). 동적 확인 전에는 수정 근거가 없다|— (HEAVY 요청 결과로 판단)|
|나머지 8개|Library가 시험마다 새로 생기고 실측 여유가 25 s 이상이라 필요 없다|—|

## 위험과 영향

resource_policy는 이 기계의 현재 부하에서 U2 정상 실행 1회가 17 FAIL이었다. 영수증이 만료된 뒤에는 실패한 시험마다 UI 대기로 30~60 s가 걸려 모듈 시간이 약 880 s로 늘었다.

앞서 메모리 압박이 클 때의 U2 실행(`runs/u2-normal-resource_policy-r2`)도 74% 이후 같은 형태로 실패했고, 1500 s 제한에 걸렸다. 같은 시점 BASE는 같은 모듈을 19.0 s에 통과했다(최대 나이 9.77 s).

따라서 U2의 전체 suite QA(정확 25 등)는 부하에 따라 이 모듈에서 HISTORY_UNAVAILABLE 실패와 큰 시간 증가를 겪을 수 있다. **U2 공개 게이트 전에 resource_policy 시험 단위를 처리할 것을 권한다.** 결함은 BASE부터 있었고, U2의 감속(U2P-PERF-01)이 이를 드러낸다.

## HEAVY 요청

- **무엇:** `tests/ui/test_basis_a11y_ui.py`(1254개)를 U2 정상 수명 + `receipt_trace`로 1회 실행한다. 이 폴더의 `sweep.py`·`plugins` 그대로 쓰며, 대략 3~4분이다.
- **왜:** 이 모듈만 동적 최대 영수증 나이가 없다. 이력상 모듈 시간이 62~204 s인데 실패 0인 것이 중간 fresh 감사 덕분인지 실측으로 닫기 위해서다. root가 시작 여부를 정한다.

## 관찰(이 단위의 발견이 아님)

- **O-1.** `fix-r15/spec-exact25-r15-audit.json`이 고정한 문서 `docs/testing/g16-device-policy-cases.md`(LF `22119b83…`, 46015 B)의 출처 `build/test-g16s-audit-01/candidate/...`가 2026-12-22 23:44에 바뀌었다(현재 `c80c0f73…`, 46217 B). 정확 25 spec을 다시 쓰기 전에 재결속이 필요하다.
- **O-2. 무효·중단 실행(원본 보존).**
  - `runs/u2-normal-resource_policy`(plugin r1): 관측 오버헤드로 무효다(`INVALID.json`). r1이 hot path에서 stack을 추출해 모듈 자체를 느리게 했다.
  - `runs/u2-short6-resource_policy-r2`, `runs/u2-normal-device_policy-r2`: 운영 공지(메모리)로 중지했다(STOPPED).
  - `runs/u2-normal-resource_policy-r2`: TIMEOUT(1500 s, 메모리 압박 중)이었다. 결과로 세지 않고 위 영향 서술의 참고로만 썼다.
  - 메모리 부족으로 죽은 실행(RESOURCE)은 없다.

## 미실행·한계

- 각 조건은 1회 실행이고 여유는 측정값이다. 이 기계의 부하(다른 세션 동시 실행)에 따라 달라지므로 보장이 아니다.
- U2 정상 실측에서 device_policy(감사 수정본)와 basis_a11y는 실행하지 않았다. BASE 정상 실측은 resource_policy 1개뿐이다.
- CRLF, 3.11, 전체 suite·coverage, 원격 CI, 실장비는 하지 않았다.
- trace는 `valid()` 호출 시점의 나이다. 영수증을 소비하지 않는 시간 구간은 위험에 넣지 않는다.

## 기록

쓰기는 이 폴더와 C: TEMP(정리 완료)뿐이다. 공유 src·tests·docs, 후보 원본, 배정표, Git, 자동 메모리에는 쓰지 않았다. HEAD는 `cf1e561`이고 `git status`는 시작과 같다(미추적 보류 4). 결과는 `final-check.json`에 있다.

산출물:
- `plan.md`
- `sweep.py`, `junit_margins.py`, `analyze.py`
- `plugins/`(r1 사본 `receipt_trace_r1.py.txt` 포함)
- `trees-manifest.json`, `junit-margins.json`, `measured-u2-normal-r5.json`
- `runs/*`(spec, launch, memory-gate, audit, receipt-trace, results.xml, log)
- `seal.json`(296개 파일, trees 제외)
