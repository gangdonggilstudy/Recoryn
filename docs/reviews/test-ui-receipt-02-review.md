# TEST-UI-RECEIPT-02 resource-policy UI fixture 삭제 이력 감사 구동 검토

`tests/ui/test_resource_policy_ui.py`의 모듈 범위 `env` fixture도 결정적 tick을 위해 창 타이머를 멈춘다. 그래서 창의 `HistoryAuditCoordinator`가 하던 5초 주기 삭제 이력 감사가 돌지 않는다. 행들이 초기화 영수증의 수명(30 s)을 넘기면 다음과 같이 실패한다.
- claim·block_pending이 `DELETION_HISTORY_UNAVAILABLE`로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다.
- owned-resource 행은 상태 대기 `spin`에서 시간 초과로 실패한다.

이 결함은 이미 공개된 TEST-G16S-AUDIT-01(`docs/reviews/test-g16s-audit-01-review.md`)과 같은 잠복 결함이며, rcy-claude-pb의 UI 영수증 sweep에서 찾았다. U2 tree의 원격 CI에서는 `test_ub_owned_resource_display[G11-UB-43..48]` 6건이 같은 형태로 실패했다.

수정은 행마다 창 자신의 `_request_history()`를 부르는 것이다. 감사가 시작됐으면 응답 전달까지 기다리고, 행마다 `deletion_history_status()`가 READY임을 단언한다. `audit()`은 G16 선례와 바이트 단위로 같다. 입력·ID·분모(모듈 200 node)·oracle은 바꾸지 않았고, G11 사례 문서 끝에 fixture 해석 절을 하나 더했다. 제품 source 변경은 0이다.

작성자는 rcy-claude-pb(w5:pB)다. 비작성자 검토는 오케스트레이터 rcy-claude04 세션의 하위 에이전트가 했다. 그 하위 에이전트는 작성자 세션과 산출물 생성에 관여하지 않았다. 아래에 그 검토 보고 R1을 바이트 그대로 싣고, 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 검토 R1 원문: 원 파일 `build/test-ui-receipt-02/review-root-r1/report.md`, raw SHA256 `58053b4822d64a10605f3458837dece3547b123afc4c87400f142390767fb426`. 판정은 ACCEPTABLE, S3 1건(RCP2-R-01: 작성자 보고의 diff 줄 수 표기)이다. 아래 원문에는 RCP2-R-01이 OPEN으로 남아 있다. 작성자가 보고서를 +15/−0, +6/−0으로 정정했다(`report-correction-r1.json`, 후보 2파일 불변). 이 공개 문서 검토(p9 R1, 비작성자)가 이 commit의 numstat 15/0·6/0과 줄 수 833→848·945→951로 정정 내용을 확인했고, 오케스트레이터가 그 확인에 따라 RCP2-R-01을 종결했다. 정정된 작성자 보고는 raw SHA256 `7b0204498ae6c846a4bffe7f84208a94d924c5ce68950ceb9a653706174b1ae3`다.
- 작성자 증거:
  - 기제 시험(수명 6 s)에서 원본은 U2와, 행마다 지연을 넣은 BASE에서 FAIL했고, 수정본은 같은 조건에서 PASS였다. 지연 없는 BASE 원본은 판별되지 않았다(192 PASS).
  - 정상 모듈 200 node는 BASE·U2 × LF·CRLF 모두 PASS였다.
  - 호출 지점 변이는 2/2 kill이었다.
  - 시험 후보 LF SHA256은 `89aca20bc841c22aa52da8f7c20905ae5bd1b6923dbd7f74ddd16d07958c1eca`, 사례 문서 LF SHA256은 `5b5c0eec475ca404b2fac102e133d12c0fef1fcaa2784d7941c866dc7843567a`다.

## 검토 R1 원문

**ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — TEST-UI-RECEIPT-02 root 비작성자 검토 R1. 시험 code와 사례 문서 추가를 수용한다. OPEN S3 1건(RCP2-R-01)은 작성자 `report.md`의 diff 줄 수 표기다.**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 단위 | TEST-UI-RECEIPT-02. 작성자는 rcy-claude-pb(w5:pB)다 |
| 검토자 | root 세션(rcy-claude04)의 하위 에이전트다. 작성자가 아니며, 작성자 세션의 내용이나 산출물 생성에 관여하지 않았다. 하위 에이전트의 .md 쓰기를 하네스가 막아서, 이 본문은 root가 증거 hash(`runs/summary.json` 0746ff45…, `tools/rv_harness.py` 0bad1de2…, 실행 13개)를 대조한 뒤 저장했다 |
| 독립성 한계 | D06 예외. 작성자와 검토자가 같은 모델(Claude)이다. 인간 전문가 검토나 Windows 실장비 검증을 대체하지 않는다. 하위 에이전트 재위임은 0이다 |
| 기준판 | 작성자 `report.md` raw SHA256 `2894f7d2341cc4a9…`(REVIEW_READY). 후보 시험 LF 36167 B `89aca20bc841c22a…`(CR 0), 후보 문서 LF 119843 B `5b5c0eec475ca404…`(CR 0). BASE는 main `fb6c500`이다. 공유 작업 트리의 두 파일은 BASE hash(`e9d57ecf…`, `183e6c85…`) 그대로였고, 검토 전후로 바뀌지 않았다 |
| 환경 | Windows 11 10.0.26300, `.venv` Python 3.13.1, ruff 0.15.22, offscreen Qt |
| 실행 규칙 | 매 실행 직전에 여유 메모리 ≥ 3 GB를 확인했다(14.6~16.9 GB). 동시 시험 프로세스는 최대 2개, 모듈 단위만 돌렸다. 전체 suite·coverage 0, 자동 retry 0, 조건마다 1회다 |
| 쓰기 범위 | 이 폴더만 썼다. TEMP·basetemp는 scratchpad(C:)에 두고 지웠다. 저장소 편집, Git 쓰기, herdr, 네트워크, 자동 메모리 쓰기는 0이다. `git status`는 시작과 같다(미추적 4) |

## 1. fixture 변경은 선례와 같고 제품 실패를 가리지 않는다

**선례와 바이트 단위로 같다.**
- 후보 `Window.audit()`(:131–142, docstring 포함 12줄)은 fb6c500 `test_device_policy_ui.py:264–275`의 `SEnv.audit()`과 바이트 단위로 같다(`diff` 0).
- 두 모듈의 `spin` 정의도 같다(G11 :55–61, G16 :69–75).
- 호출문과 주석은 G16 :388과 같다. 위치는 Ua :230과 Ub :572이며, 둘 다 row 해석 직후, monkeypatch·정책 선택·접수보다 앞이다.

**감사 경로는 제품과 같다.**
- 제품 `_tick`(main.py:1411–1412)의 첫 동작이 `_request_history()`이고, 시험도 같은 메서드를 기본 인자(fresh=False, force=False)로 부른다.
- 감사 due는 `HistoryAuditCoordinator.request`(app/history.py:54–74)의 5 s 간격이 정한다.
- 감사는 창 `_inventory_pool`에서 돈다(main.py:623–650). 완료 콜백이 `_history_tasks`를 비우고, 뒤따르는 감사(`following`)는 같은 콜백 안에서 다시 등록한다. 따라서 `spin(not _history_tasks)`는 뒤따르는 감사까지 기다린다.
- READY 단언은 매 행 조건 없이 실행되며, `library.py:398–404`의 반환 형식과 같다.

**변경은 추가뿐이고, 입력·ID·분모·oracle은 그대로다.**
- 시험 diff는 +15/−0이다(833→848줄: 메서드 13줄과 호출 2줄). `UA`·`UB`·ID·`expected`·`note`·`ub_expected`와 단언 줄은 바뀌지 않았다.
- 수집은 BASE 원본, BASE+후보, U2+후보 모두 200 node였다. node 목록 hash(`86efb053…`)와 순서가 같고, Ua 144, Ub 48이다(`runs/collect/`).

**제품 호출은 감사뿐이다(§2의 모든 수정본 실행 trace).**
- 행 안의 `verify_deletion_history`는 모두 coordinator 경로(fresh=False, can_publish 있음)였고 결과는 모두 READY였다.
- `_start_history` 수는 coordinator 감사 수와 같다.
- `refresh_sessions()`를 부를 수 있는 조건(`_history_needs_refresh`, main.py:641)은 한 번도 성립하지 않았고, 행 안의 `refresh_sessions`는 0회다.
- 감사는 UB가 patch하는 `service.scheduler`·`runner.held`·`runner.submit`에 닿지 않으며, 그 patch보다 앞서 일어난다.

**결함 주입으로 확인한 비가림.** 작성자가 미실행으로 남긴 판별력 주입을 실행했다. 조건은 U2+후보, 수명 6 s, 192행, maxfail 5다.

| ID | 주입(이 프로세스 안에서만) | 결과 | 실패 위치 |
| --- | --- | --- | --- |
| I1 | `audit_io_error`: non-fresh coordinator 감사가 영수증을 버리고 UNAVAILABLE로 답함 | **KILLED**, 5 FAIL / 61 PASS | UA-062(첫 주입 감사)와 이후 4행 모두 `env.audit()`(:230)→READY 단언(:142) |
| I2 | `never_due`: coordinator 요청 간격을 도달 불가로 | **KILLED**, 5 FAIL / 66 PASS | UA-067은 시작 시 READY(5993 ms)였으나 행 중 만료로 claim(:269)이 `DELETION_HISTORY_UNAVAILABLE`. 이후 4행은 :230→:142 |

수정본은 coordinator가 실제로 감사하고 READY를 받을 때만 통과한다. `_tick`→`_request_history` 배선 자체는 이 모듈이 검증하지 않는다. 다만 BASE도 타이머를 멈췄으므로 검출력이 줄지는 않았다.

**정적 검사.** 내 LF·CRLF tree에서 `ruff check`와 `ruff format --check`가 PASS였다. mypy는 CI 범위 밖이라 재실행하지 않았다.

## 2. 기제의 독립 재현

작성자 자료를 쓰지 않고 다음을 직접 준비했다.

- **tree(`tools/build_trees.py`).**
  - LF: `git -c core.autocrlf=false archive fb6c500`, 470/470이 blob id와 일치했다.
  - CRLF: `git -c core.autocrlf=true archive`, 407파일이 CRLF이고 LF 정규화 내용은 470/470 같다.
  - U2: `spec-exact23-r15.json`(`c154fca8…`)의 23파일을 LF hash 대조 뒤 overlay했다.
- **harness(`tools/rv_harness.py`).** 작성자 plugin 3종은 쓰지 않았다.
  - 수명 단축은 `HistoryClockSample.within.__defaults__ = (6e9,)`로 기본 인자만 바꾼다.
  - 실제 30 s 조건은 제품 patch 없이 env 행 본문 앞에 0.2 s sleep만 넣는다.
- **runner(`tools/rv_run.py`).** 메모리 확인, 사본 src import 단언, 실행 전후 핵심 6파일 hash를 기록한다.
- 모든 실행에서 `recoryn`은 사본 `src`에서 import되었고, 외부 네트워크 시도는 0이었다.

**선택 192행**(`-k "test_ua_policy_display_and_gate or test_ub_owned_resource_display"`)

| ID | tree | 조건 | 결과 | coord 감사(READY) | job_authority | 영수증 나이 |
| --- | --- | --- | --- | ---: | --- | --- |
| L6-base-orig-d0 | BASE 원본 | 6 s, 지연 없음 | 192 PASS(구간 4.35 s, 판별 불가) | 0 | VALID 174 | ≤ 4856 ms |
| L6-base-fix-d0 | BASE 후보 | 6 s, 지연 없음 | 192 PASS(무회귀 증거로만 셈) | 0 | VALID 174 | ≤ 4316 ms |
| **L6-base-orig-d25** | BASE 원본 | 6 s, 25 ms/행, maxfail 5 | **5 FAIL**(UB-03·04 blocked, 05·06 active, 07 ack_wait) | 0 | VALID 74, **HU 5** | 실패 시작 ≥ 5987 ms |
| **L6-base-fix-d25** | BASE 후보 | 같음 | **192 PASS** | 1 | VALID 174 | ≤ 5142 ms |
| **L6-u2-orig-d0** | U2 원본 | 6 s, maxfail 5 | **5 FAIL**(UA-063·067·071 claim :255, 064·068 block_pending :259) | 0 | VALID 30, **HU 5** | 실패 시작 ≥ 6085 ms |
| **L6-u2-fix-d0** | U2 후보 | 6 s | **192 PASS** | 4 | VALID 174 | ≤ 5657 ms |
| **RT-base-orig-d200** | BASE 원본 | **실제 30 s**, 0.2 s/행, maxfail 5 | **5 FAIL**(UA-139·143 claim, 140·144 block_pending, UB-03 spin) | 0 | VALID 68, **HU 5** | 실패 시작 ≥ 30337 ms |
| **RT-base-fix-d200** | BASE 후보 | **실제 30 s**, 0.2 s/행 | **192 PASS**(env 구간 42.35 s) | 8 | VALID 174 | ≤ 5012 ms |

(HU = HISTORY_UNAVAILABLE)

**판정 근거.**
- 원본은 세 조건에서 모두 FAIL이었다. 실패 15건은 모두 행 안의 `job_authority` HU였고, coordinator 감사는 0회였다.
- 같은 조건에서 후보는 모두 PASS였다. 감사가 1·4·8회 READY였고 HU는 0이다. 최대 영수증 나이는 5.0~5.7 s로, 실제 수명 30 s 대비 여유가 24 s 이상이다.
- 실패 형태는 문서와 같다.
  - Ua는 active·blocked 행에서 claim·block_pending이 즉시 `StateConflict`로 실패했다. 만료 뒤의 prepare·queued 행은 통과했다.
  - Ub는 진입(:613)이나 BLOCKED(:626) 대기 `spin`이 30 s 뒤 `assert False`로 실패했다.
- 이 형태는 원격 CI 로그(`build/ci-evidence/u2-85a16d4-core313.log`)의 G11-UB-43~48과 같다(:613·:626·:652, `assert False`). 다만 CI 로그에는 HU 문자열이 없으므로, 원인 귀속은 형태 일치와 이 재현에 근거한 추론이다.

**정상 수명 모듈 200 node**

| ID | tree | 줄끝 | harness | 결과 | coord 감사 | 최대 나이 |
| --- | --- | --- | --- | --- | ---: | --- |
| N1-base-fix-crlf | BASE 후보 | CRLF | trace만 | **200 PASS**(9.32 s) | 1 | 5176 ms |
| P1-base-fix-crlf-pure | BASE 후보 | CRLF | **없음**(순수 pytest, `-W error::ResourceWarning`) | **200 PASS**(8.76 s) | — | — |
| N2-u2-fix-crlf | U2 후보 | CRLF | trace만 | **200 PASS**(31.02 s) | 3 | 5632 ms |
| N3-u2-orig-lf | U2 원본 | LF | trace만 | 200 PASS(30.39 s, 참고 대조) | 0 | **26387 ms** |

N3에서 U2 원본은 이번에 통과했지만, 30 s까지 여유가 3.6 s뿐이었다. 정상 수명 PASS는 무회귀 증거이고, 판별 증거는 기제 실행이다.

## 3. 사례 문서 추가의 정확성(후보 문서 946–951행, +6/−0)

| 점검 | 판정 | 근거 |
| --- | --- | --- |
| fail은 acknowledgement 경로(AUD-R1-01) | **맞음** | 거부 목록이 claim·block_pending·runner claim뿐이고 `fail`은 넣지 않았다. claim과 block_pending은 비-acknowledgement(jobs/__init__.py:230–244, :318–321)이고 `fail`은 `acknowledgement=True`(:808)다. runner의 claim 거부는 `_record_admission_refusal`→`_admission_refused`로 이어져 Job이 QUEUED에 남는다 |
| 만료 조건(AUD-R1-02 a) | **맞음** | "30초를 넘는 실행에서" 조건문으로 적혀 있다 |
| READY 매 행(AUD-R1-02 b) | **맞음** | "행마다 READY 단언"이며 코드 :140–142와 맞다 |
| FAIL 수의 성격(AUD-R1-02 c) | **맞음** | "개수는 실행 속도에 따라 다르다"를 명시했다 |
| 측정 근거(AUD-R1-03) | **맞음** | "4회·2회 READY"가 작성자 K4·K2b trace와 일치한다 |
| 분모·`lone` | **맞음** | Ua 144, Ub 48, 모듈 200이고, `lone` 6개는 그대로다 |
| 잔여 위험 | 맞음 | I/O 오류나 suspend 때 READY 단언이 정직하게 실패한다(I1 실측) |

문서 정정 요청은 없다.

## 4. 발견 사항

| ID | 심각도 | 상태 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- | --- |
| RCP2-R-01 | S3 | OPEN | 작성자 `report.md` "후보(정확 2파일)" 표의 변경 열 | 시험 "+14/−0", 문서 "+4/−0"로 적었다. 실제는 시험 **+15/−0**(833→848줄, `git diff --no-index --numstat` 15/0), 문서 **+6/−0**(945→951줄)이다. 후보 파일에는 영향이 없다 | 인용 전에 +15/−0, +6/−0으로 고치거나, 빈 줄을 빼는 등 기준을 밝힌 수로 정정한다 |

S0·S1·S2는 0건이다.

## 5. 관찰(OPEN 아님)과 한계

- **OBS-01:** `audit()` docstring의 "Without it the initial 30 s receipt expires mid-module"은 조건 없이 단정한다. 다만 공개된 G16 선례와 바이트 단위로 같고 문서는 조건을 정확히 적었으므로 변경을 요청하지 않는다. 고친다면 두 모듈을 함께 고친다.
- **OBS-02:** 행 도중에 만료되는 경계 행이 있다(d25 UB-03, I2 UA-067). 실제 수명에서는 여유가 24 s 이상이다.
- **OBS-03:** private `_request_history`·`_history_tasks` 접근은 G16 선례의 관례와 같다. 이름이 바뀌면 시험이 크게 실패하므로 결함을 가리지 않는다.
- **참고:** 작성자의 "`git archive` 3개 파일 다름"은 재현되지 않았다(autocrlf=false 470/470 일치). 판정에는 영향이 없다.
- **한계:**
  - 각 조건은 1회 실행이고, maxfail 5로 멈춘 실행이 있다.
  - 주입은 2종뿐이고, 소스 사본 변이는 작성자 V1b·V2b에 의존한다.
  - 미실행: mypy, 정확 tree 전체 CRLF suite, coverage, wheel, Python 3.11, 원격 CI, 실장비.
- 나는 이 검토를 최종 승인하지 않는다. 통합·공개는 root가 판단한다.

## 6. 증거(이 폴더)

| 경로 | SHA-256(앞 16) | 내용 |
| --- | --- | --- |
| `tools/build_trees.py` | 94118adeb7abc2bf | tree 6벌 생성과 hash 대조 |
| `trees.json` | 8a4ecd2932a1de56 | blob 470/470, CRLF 407, tree별 hash |
| `tools/rv_harness.py` | 0bad1de250edce07 | 수명 `__defaults__`, 행 지연, 주입 2종, trace |
| `tools/rv_run.py` | ce627b43d7faf633 | 실행기 |
| `tools/rv_summarize.py` | c8a7bbc0e68dd059 | 요약 |
| `runs/summary.json` | 0746ff455ad9983d | 13개 실행 요약 |
| `runs/<label>/` | — | `run.json`, `trace.jsonl`, `junit.xml`, stdout, stderr |
| `runs/collect/*.txt` | 37095b14… / 14f6b33d… / e71ceb04… | 수집 목록 |

`trees/`(약 102 MB)는 재현용 사본이며 공개 대상이 아니다. 실행 합계는 pytest 14회(선택 10, 모듈 4)와 수집 3회다. 기대 FAIL은 25건(원본 15, 주입 10)이고, 후보 비주입 실행은 7/7 PASS였다.
