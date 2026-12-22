**REVIEW_READY — TEST-UI-RECEIPT-02 / `test_resource_policy_ui.py`의 `env` fixture가 행마다 창 coordinator로 삭제 이력 감사를 구동한다. 기제 시험은 원본 FAIL / 수정본 PASS(BASE·U2), 정상 모듈은 200 PASS(BASE·U2 × LF·CRLF), 호출 지점 변이 2/2 kill. 제품 변경 0.**

작성: rcy-claude-pb(w5:pB, 이 단위의 작성자). 이 pane에서 앞서 일한 세션과는 다른 세션이다. 자기 최종 승인은 하지 않으며, 비작성자 검토는 다른 세션이 맡는다. 작성자와 검토자가 모두 Claude이면 D06 예외로, 인간 전문가나 실장비 검증을 대체하지 않는다.

D07에 따라 하위 에이전트 1개가 작성자 쪽 정적 자기 점검을 했다. 이 점검은 시험을 실행하지 않았고 독립 검토가 아니다. 그 지적 가운데 내가 코드와 증거로 확인한 것만 반영했다(아래 "자기 점검 반영").

BASE는 `fb6c500`이다. `git cat-file`로 원 blob 470개를 받아 `base-fb6c500-blobs.tar`(`e219149e…`)를 만들고 blob과 일치함을 단언했다. `git archive`는 Windows 줄끝 변환으로 3개 파일이 달라 쓰지 않았다.

U2는 R16이 BLOCKED라 R15 spec(`fix-r15/spec-exact23-r15.json`, `c154fca8…`, 23개 LF hash 일치)을 overlay했다.

## 후보(정확 2파일)

|파일|BASE LF|후보 LF|변경|
|---|---|---|---|
|`tests/ui/test_resource_policy_ui.py`|35241 B `e9d57ecf…`|36167 B `89aca20bc841c22aa52da8f7c20905ae5bd1b6923dbd7f74ddd16d07958c1eca`|+15/−0(833→848줄)|
|`docs/testing/g11-resource-policy-cases.md`|117736 B `183e6c85…`|119843 B `5b5c0eec475ca404b2fac102e133d12c0fef1fcaa2784d7941c866dc7843567a`|+6/−0(945→951줄, 끝에 절 1개 추가)|

후보는 `candidate/`에, diff는 `diffs/test_resource_policy_ui.py.diff`·`diffs/g11-resource-policy-cases.md.r2.diff`에, hash는 `candidate-pin-r2.json`에 있다. 편집 스크립트 `apply_candidate.py`와 `revise_doc.py`는 정확 1회 치환을 단언한다. 문서 r1은 `history/`에 보존했다.

시험 변경 내용:
- `Window.audit()`을 추가했다. 공개된 `SEnv.audit()`(fb6c500 `test_device_policy_ui.py:264–275`)과 본문 3줄이 같다.
  - 창의 `_request_history()`를 부른다.
  - `_history_tasks`가 빌 때까지 이 모듈의 `spin`(30 s, 끝에서 조건을 단언)으로 기다린다.
  - `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
- `test_ua_policy_display_and_gate`(후보 `:230`)와 `test_ub_owned_resource_display`(후보 `:572`)는 row 해석 직후, monkeypatch 전에 `env.audit()`을 1회 부른다.

입력·ID·분모(Ua 144, Ub 48, 모듈 200 node)와 oracle은 바꾸지 않았다. 함수 범위 `lone`을 쓰는 6개 시험도 그대로다. 제품 source 변경은 0이다. 경우의 수는 `cases.md`(구현 전 작성, r2 개정 포함)에 있다.

문서 변경: G11 문서는 기존 절을 고치지 않고 `## §…(단위, 기준)` 절을 뒤에 붙이는 관례라서, `## §시험 fixture 해석(TEST-UI-RECEIPT-02, fb6c500 기준)` 1절(항목 3개)을 끝에 더했다. 내용은 G16 §10.4와 같은 틀이다.

## 실행 결과

실행 조건:
- 각 실행 1회, 자동 retry 0.
- 부모 프로세스는 제품을 import하지 않는다. 자식은 직계이고 import 출처는 각 사본 src다. 실행 전후 시험 파일과 핵심 src는 바뀌지 않았다.
- `-I -B`, offscreen, 소켓 audit 차단, no:cacheprovider.
- 실행 직전 사용 가능 메모리 3 GB 이상 확인, 동시 시험 프로세스는 2개 이하.
- TEMP와 basetemp는 `C:\…\recoryn-pb-receipt02\` 아래에 두고 실행 뒤 지웠다.

시험 전용 plugin(`plugins/`):
- `short_lifetime.py`: TEST-G16S-AUDIT-01 원 bytes(`77754100…`). 기본 수명 인자만 6 s로 줄인다.
- `receipt_trace.py`: sweep r2(`e77478e0…`). `valid()`의 영수증 나이, `job_authority`, `verify` 호출 위치를 기록한다.
- `slow_rows.py`(신규): Ua·Ub 행 본문 직전에 고정 지연만 넣는다. 제품, Qt, 감사, 시험 값은 건드리지 않는다.

**기제(수명 6 s, `env` 192행 선택).** "coord 감사"는 창 coordinator 감사(`verify` fresh=false) 횟수다.

|ID|tree·조건|수집|결과|`job_authority`|영수증 나이|coord 감사|
|---|---|---:|---|---|---|---:|
|K1b|BASE 원본 + 40 ms/행(103행 4.12 s), maxfail 5|103|**5 FAIL**: UA-095·096·099·100·103(active·blocked), `DELETION_HISTORY_UNAVAILABLE`|VALID 50, HISTORY_UNAVAILABLE 5|True 최대 5.93 s, False 최소 6.08 s|0|
|K2b|BASE 수정 + 40 ms/행(192행 7.68 s)|192|**192 PASS**|VALID 178, HISTORY_UNAVAILABLE 0|True 최대 5.14 s|**2**|
|K3b|U2 원본, maxfail 5|80|**5 FAIL**: UA-072·075·076·079·080, 같은 원인|VALID 39, HISTORY_UNAVAILABLE 5|False 최소 6.05 s|0|
|K4|U2 수정|192|**192 PASS**|VALID 178, HISTORY_UNAVAILABLE 0|True 최대 5.58 s|**4**|

**호출 지점 변이(U2, 192행 전체, 6 s, maxfail 5).**

|ID|변이|결과|
|---|---|---|
|V1b|Ub 호출만 제거|**KILLED**: Ua 행은 PASS, Ub 행 UB-22(active)·23·24(ack_wait)·35·36(blocked) FAIL(`spin` 대기 `assert False`). HISTORY_UNAVAILABLE 6, 부모 231 s|
|V2b|Ua 호출만 제거|**KILLED**: UA-071·072·075·076·079 FAIL, `DELETION_HISTORY_UNAVAILABLE`|

**정상 수명(모듈 전체).**

|ID|tree|줄끝|수집|결과|coord 감사|부모 wall|
|---|---|---|---:|---|---:|---:|
|N1|BASE 수정|LF|200|200 PASS|0|7.91 s|
|N2|BASE 수정|CRLF(.py 전부)|200|200 PASS|1|9.25 s|
|N3|U2 수정|LF|200|200 PASS|4|34.34 s|
|N4|U2 수정|CRLF|200|200 PASS|5|36.92 s|

참고로 같은 기계에서 U2 원본 정상 수명은 sweep `runs/u2-normal-resource_policy-r5`에서 17 FAIL이었다(나이 30.01 s 이상, 1:1). 원격 CI core 3.13(root 통보)에서도 UB-43~48이 6 FAIL이었다.

**정적 검사.**
- 후보 시험 파일: `ruff check` PASS, `ruff format --check` PASS.
- mypy는 CI 범위(`src/recoryn scripts packaging`) 밖이라 참고로만 비교했다. BASE 138건 → 수정본 139건이다. 늘어난 1건은 기존 `spin(self.app, …)` 호출과 같은 QCoreApplication/QApplication arg-type이며, TEST-G16S-AUDIT-01(116→117)과 같은 양상이다(`static/`).

## 1차 실행과 무효·중지 기록(원본 보존)

1차 계획 K1·K2·V1·V2·N1·N2는 모두 PASS였다. 이 가운데 다음은 판별 근거로 세지 않는다.
- **K1(BASE 원본, 6 s)**: 192 PASS. 이 기계가 지금은 빨라 `env` 구간(최대 나이 3.93 s)이 6 s보다 짧았다. 기대와 불일치하므로 재현 불가로 기록한다.
- **K2**: coordinator 감사 0회라 수정 경로가 실행되지 않았다.
- **V1·V2**: 일부 행만 고르면 `env`가 새로 만들어져 영수증도 새것이므로 원리상 실패할 수 없다. 설계 결함이다.

그래서 r2로 다시 설계했다(`cases.md` r2 개정 절). K1b·K2b(BASE에 지연 모사), K3b(maxfail), V1b·V2b(U2에서 192행 전체)다.

**K3(U2 원본, 6 s, maxfail 없음)**은 75%에서 내가 중지했다. 실패한 Ub 행이 30~60 s씩 기다려 시간 제한을 넘을 것이었다. 부분 출력에는 기대한 F 패턴이 있었다(`runs/K3-u2-orig/INVALID.json`). 메모리 부족으로 끊긴 실행(RESOURCE)은 없다.

N1·N2는 무회귀 증거로 유효하다.

BASE 원본의 실기 재현도 있다. sweep `runs/base-short6-resource_policy-r4`는 부하 중 UB-03~05가 같은 기제로 FAIL했다. 이 시험 파일과 제품 bytes는 cf1e561과 fb6c500에서 같다.

## 자기 점검 반영(하위 에이전트, 내가 확인한 것만)

- `Window.audit()`과 `SEnv.audit()`이 동작상 같다. `Window`의 `app`·`library`(`__enter__` 결과)·`window` 속성도 있다.
- `env` 사용처는 Ua와 Ub뿐이다. `getfixturevalue`, `usefixtures`, autouse로 쓰는 곳은 없다.
- 감사 경로(`HistoryAuditCoordinator.request` → `verify_deletion_history`, 창 `_inventory_pool`)는 UB가 monkeypatch하는 `service.scheduler`·`runner.held`에 닿지 않는다.
- 문서 문구 정정:
  - "표시가 아니므로" → "G11 oracle이 읽는 작업 표시(`job_status`)를 바꾸지 않음". 감사 완료는 `history_status` 라벨을 바꾼다(`main.py:636–641`).
  - Ua와 Ub의 실패 경로를 구분해 적었다(위 K1b·V1b 실패 행으로 확인).
  - BASE 재현 조건(지연 모사)을 명시했다.
  - 잔여 위험(감사 일시 오류나 suspend 시 READY 단언 실패, 원래 영수증과 무관하던 행의 노출)을 적었다.
- `cases.md`의 Ub 행 번호(BASE `:476`·`:482` → 수정본 `:490`·`:496`)와 나머지 8 node 서술을 고쳤다(r2 개정 절).

## 남은 위험·미검증

- **잔여 위험(G16과 같은 설계):** 창 감사가 일시 I/O 오류로 실패하거나 suspend로 무효화되면 READY 단언이 정직하게 실패한다. 원래 영수증과 무관하던 Ua prepare·queued, Ub queued·refused 행(약 90행)도 이 단언을 거친다.
- **private 접근:** `_request_history`·`_history_tasks`를 쓴다. 이름이 바뀌면 AttributeError로 크게 실패하므로 가림은 아니다.
- **긴 단일 행:** 한 행이 약 25 s를 넘는 실패 경로에서는 수정본도 만료될 수 있다(추정, 정상 경로에서는 해당 없음).
- **미실행(HEAVY 또는 범위 밖):** 정확 tree 전체 CRLF suite, 전체 coverage, wheel, Python 3.11, 원격 CI, 실장비.
- **판별력 주입 미실행:** G16 검토처럼 감사 불가를 주입해 비가림을 보이는 실행(예: `audit_unavailable`)은 하지 않았다. 대신 V1b·V2b와 원본 FAIL / 수정 PASS 대조를 근거로 삼는다.
- **문서와 실행 tree:** 실행 tree의 문서는 r1이다. 문서는 시험에 쓰이지 않는다. 최종 후보 문서는 r2다.

## 기록

쓰기는 이 폴더와 C: TEMP(정리 완료)뿐이다. 공유 `tests/ui/test_resource_policy_ui.py`와 `docs/testing/g11-resource-policy-cases.md`는 BASE hash 그대로다. 배정표, Git, 자동 메모리 쓰기는 0이다. HEAD는 `fb6c500`이고 `git status`는 시작과 같다(미추적 보류 4).

산출물:
- `cases.md`, `apply_candidate.py`, `revise_doc.py`, `build_runs.py`, `build_runs2.py`, `runner.py`(sweep 실행기 사본, TEMP 경로만 변경), `summarize.py`
- `plugins/`, `trees-manifest.json`, `result-audit.json`, `runs/*`(spec, launch, memory-gate, audit, receipt-trace, results.xml, log), `static/`
- `seal.json`(170개 파일, trees와 cache 제외), `final-check.json`
- `trees/`(8벌)는 비작성자 재현을 위해 남겨 두었다.

## 정정(RCP2-R-01, 비작성자 검토 `review-root-r1/report.md` 58053b48… 반영, 2026-12-23)

- "후보(정확 2파일)" 표의 변경 줄 수를 고쳤다. 후보 파일 bytes와 hash는 바꾸지 않았다.
  - `tests/ui/test_resource_policy_ui.py`: `+14/−0` → **`+15/−0`(833→848줄)**
  - `docs/testing/g11-resource-policy-cases.md`: `+4/−0` → **`+6/−0`(945→951줄)**
- 원인: 원 수치는 diff에서 빈 줄을 뺀 추가 줄(`^+[^+]`)만 셌다. 시험은 빈 줄 2줄, 문서는 빈 줄 2줄이 빠졌다(diff 파일 자체는 그대로다).
- 정정 전 report.md raw SHA256: `2894f7d2341cc4a9c9172195a29883b261e06f4accace6c399449f334c9725aa`
- 정정 후 report.md의 raw SHA256은 파일이 자기 hash를 담을 수 없으므로 옆 파일 `report-correction-r1.json`에 기록한다.
