CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 0 / S3 2. 공개 후보 cbd4d23의 commit 메시지, tree 3파일, 검토 R1 원문의 바이트 보존, G11 사례 문서 추가 절은 모두 원 기록과 맞다. 다만 새 검토 문서 머리말의 두 문장을 고쳐야 한다. ① RCP2-R-01이 "닫혔다"는 단정에 누가 확인했는지가 없다. ② 작성자 증거 요약에서 BASE 기제 FAIL의 지연 조건이 빠졌다.

# TEST-UI-RECEIPT-02-PUBLISH-DOCS-R1 문서 검토(p9)

## 0. 대상·독립성·방법

- **검토자:** rcy-claude-p9(w5:p9, D06 Claude 세션). 배정은 root r11이다.
  - 이 단위의 작성자는 rcy-claude-pb다. 비작성자 검토 R1은 root 하위 에이전트가 했다. 공개 묶음은 root가 조립했다(`publish/make_publish.py` `c5ec1aab…`).
  - 나는 이 단위의 시험·문서·검토·공개 묶음 어디에도 관여하지 않았다.
  - 같은 모델 사이의 검토라 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.
- **대상**
  - commit `cbd4d23af3d49a79ae4e1fdbec2c3c3a79cb3266`(parent `4d7b29756915d7a9b3be243be53d34a90f6e2546`, tree `978b7fc431518470775786c73191ed1487fa0c89`)
  - 메시지 `publish/message.txt` `b12d1043…`
  - 새 검토 문서 `publish/candidate/docs/reviews/test-ui-receipt-02-review.md`(15809 B, `d43fa097…`)
  - G11 사례 문서 946~951행
- **방법**
  - Git 읽기만 했다: `git cat-file`, `git show`, `git diff`, `git interpret-trailers --parse`, `git merge-base --is-ancestor`, `git rev-parse`.
  - 원 기록과 저장소 코드를 정적으로 대조했다.
  - 원격 조회와 시험 실행은 0이다.
  - 커밋 여유를 쟀을 때 2.9 GB여서 하위 에이전트를 쓰지 않았다.
  - 쓰기는 이 파일 하나다.
- **원 기록(raw sha256)**

| 기록 | hash |
| --- | --- |
| 작성자 report | `7b0204498ae6c846…`(정정 후), 정정 기록 `report-correction-r1.json`(before `2894f7d2…`) |
| 검토 R1 | `review-root-r1/report.md` `58053b4822d64a10…` |
| sweep | `build/test-ui-receipt-sweep-01/report.md` `aee66f9e…` |
| CI 로그 | `build/ci-evidence/u2-85a16d4-core313.log` `9480b68d…` |
| 선례 | `fb6c500:docs/reviews/test-g16s-audit-01-review.md` `c391a821…` |
| 공개 기록 | `publish/publish-spec-result.json`(PUSHED_VERIFIED), `publish/publish-spec.json` `049606a6…` |

## 1. 확인한 것(MATCH)

### 1.1 tree와 blob(대상 ④)

- `git diff --name-status 4d7b297 cbd4d23`은 정확히 3파일이다. A `docs/reviews/test-ui-receipt-02-review.md`, M `docs/testing/g11-resource-policy-cases.md`, M `tests/ui/test_resource_policy_ui.py`. numstat은 165/0, 6/0, 15/0으로 추가만 있다.
- commit blob의 sha256은 검토 대상 후보와 같다. 세 blob 모두 CR 0이다.

  | 파일 | sha256 | 크기 | 일치 대상 |
  | --- | --- | ---: | --- |
  | 검토 문서 | `d43fa097…` | 15809 B | `publish/candidate`의 파일 |
  | G11 문서 | `5b5c0eec…` | 119843 B | `candidate/`의 파일, R1의 기준판 |
  | 시험 | `89aca20b…` | 36167 B | `candidate/`의 파일, R1의 기준판 |

  `publish-spec-result.json`의 bytes 171819는 세 파일 크기의 합과 같다.
- parent 쪽 두 파일은 `4d7b297`과 `fb6c500`에서 같다. 시험은 `e9d57ecf…`, 문서는 `183e6c85…`다. 그래서 R1이 `fb6c500` 기준으로 본 diff가 이 commit diff와 같다.
- 줄 수는 시험 833→848, 문서 945→951이다.
- `fb6c500`은 `cbd4d23`의 조상이다. `fb6c500` 대비로는 QTIMER 4파일을 포함해 7파일이 다르다(관찰 O-4).
- 로컬 `task/test-ui-receipt-02-publish`는 `cbd4d23`이다. 원격 상태는 기록(`PUSHED_VERIFIED`, `remote_head_after`)만 보았고 새로 조회하지 않았다.

### 1.2 commit 메시지(대상 ①)

- **본문 일치:** `git cat-file commit`의 본문 sha256이 `message.txt`와 같다(`b12d1043…`). 17줄이고 공개 기록의 `message_sha_lines` 17과 맞다.
- **trailer·귀속:** `git interpret-trailers --parse`의 출력은 비어 있어 trailer가 0이다. `co-authored|signed-off|generated|claude|anthropic`은 0건이다. author와 committer는 저장소 사용자 하나다.
- **형식:** 모든 줄이 72자 이하이고, subject는 71자다(관찰 O-3).
- **사실 대조**

| 메시지 문장 | 근거 | 판정 |
| --- | --- | --- |
| resource-policy UI 모듈도 창 타이머를 멈춰 모듈 범위 환경에서 주기 감사가 돌지 않음 | 후보 시험 `:91` `self.window.timer.stop()`, `:170` `@pytest.fixture(scope="module")` `env` | MATCH |
| 30 s 영수증을 넘기면 claim·block_pending이 `DELETION_HISTORY_UNAVAILABLE`로 거부되고 owned-resource 행이 상태 대기에서 시간 초과됨 | `LIFETIME_NS = 30_000_000_000`(`storage/deletion_history.py:34`), R1 §2 실패 형태, 작성자 K1b·K3b | MATCH |
| 느린 tree의 원격 CI가 그 행 중 6개를 실패시킴 | CI 로그 `:1983`~`:1993` `test_ub_owned_resource_display[G11-UB-43..48]` `assert False` 6건. tree는 `85a16d4`(`:88`~`:94`) | MATCH. 같은 실행의 7번째 실패는 무관한 G05-TRACE 시간 초과다(O-1) |
| 각 행이 창 coordinator를 구동하고, 시작된 감사를 기다리고, READY를 단언함. device-policy 모듈과 같음 | 후보 `:140`~`:142`, 호출 `:230`(Ua)·`:572`(Ub). 선례 `fb6c500 test_device_policy_ui.py:264–275`와 `diff` 0(직접 확인) | MATCH |
| 입력·ID·분모·oracle·제품 불변 | numstat −0, src 변경 0(3파일 모두 docs/tests) | MATCH |
| 수명 단축 harness에서 원 fixture는 FAIL, 수정본은 PASS | 작성자 K1b·K2b·K3b·K4, R1 §2 | MATCH(조건 생략은 일반 문장 수준이라 허용) |
| G11 사례 문서와 검토 문서를 기록함 | tree 3파일 | MATCH |

### 1.3 검토 R1 원문의 바이트 보존(대상 ②)

- 검토 문서는 머리말 2778 B 뒤에 `## 검토 R1 원문\n\n`을 두고, 그 뒤 13031 B를 붙였다. 이 13031 B는 `review-root-r1/report.md` 원 bytes와 같고(`==` 참), sha256은 `58053b4822d64a10605f3458837dece3547b123afc4c87400f142390767fb426`이다.
- 2778 + 13031 = 15809 B로 파일 전체 크기와 같다. 머리말이 인용한 raw SHA256도 이 값과 같다.
- 형식은 선례(TEST-G16S-AUDIT-01 검토 문서)와 같다: 머리말, 원문 위치·hash·판정 목록, `## 검토 R1 원문`, 원문.

### 1.4 검토 문서 머리말 사실(대상 ②)

| 머리말 문장 | 근거 | 판정 |
| --- | --- | --- |
| 모듈 범위 `env`가 타이머를 멈춰 `HistoryAuditCoordinator`의 5초 주기 감사가 안 돎 | 후보 `:91`·`:170`. `REQUEST_INTERVAL_NS = 5_000_000_000`(`deletion_history.py:35`)을 `app/history.py:14`·`:61`이 사용 | MATCH |
| 30 s 수명을 넘기면 claim·block_pending 거부, fail은 acknowledgement라 거부 안 됨 | R1 §3 첫 행(jobs `:230–244`·`:318–321`·`:808`) | MATCH |
| owned-resource 행이 `spin`에서 시간 초과 | R1 §2(`:613`·`:626`), CI `assert False` | MATCH |
| TEST-G16S-AUDIT-01과 같은 잠복 결함이고 pB의 UI 영수증 sweep에서 찾음 | sweep report 첫 줄 "FOUND — … `test_resource_policy_ui.py` `env` …", 대상 형태가 AUDIT와 같다고 명시 | MATCH |
| U2 tree 원격 CI에서 G11-UB-43..48 6건이 같은 형태로 실패 | CI 로그(위 1.2). 원인 귀속이 형태 일치에 근거한 추론이라는 점은 R1 §2가 밝힘 | MATCH |
| 행마다 `_request_history()`, 시작된 감사의 응답을 기다림, 행마다 READY 단언, `audit()`은 G16 선례와 바이트 단위로 같음 | 후보 `:131`~`:142`, 직접 `diff` 0 | MATCH |
| 입력·ID·분모(모듈 200 node)·oracle 불변, G11 문서 끝에 절 1개, 제품 변경 0 | 시험 함수 10개(Ua 144 + Ub 48 + manifest 2 + `lone` 6 = 200 node), numstat −0, src 0 | MATCH |
| 작성자 pB, 비작성자 검토는 root 하위 에이전트, D06 예외 | R1 §0 | MATCH(관찰 O-2) |
| R1 판정 ACCEPTABLE, S3 1건(RCP2-R-01) | R1 첫 줄과 §4 | MATCH |
| 정정된 작성자 보고 raw SHA256 `7b0204498ae6c846…` | `report-correction-r1.json` after와 현재 파일 hash 일치 | MATCH |
| 정상 모듈 200 node BASE·U2 × LF·CRLF PASS, 호출 지점 변이 2/2 kill, 후보 LF hash 두 개 | 작성자 report 첫 줄·변이 표, blob hash | MATCH |
| RCP2-R-01은 닫혔다 | 정정 내용 자체는 맞다(아래 §2 P9R-01). 닫은 주체가 없다 | **P9R-01** |
| 기제 시험에서 원본은 BASE·U2 모두 FAIL | BASE 원본 FAIL은 행 지연 조건(K1b 40 ms/행, R1 d25)에서만 나왔다 | **P9R-02** |

### 1.5 G11 사례 문서 추가 절(대상 ③, 946~951행)

| 문장 | 근거 | 판정 |
| --- | --- | --- |
| `env`는 Ua 144·Ub 48행이 함께 쓰는 창이고 `timer.stop()`을 함 | 후보 `:91`·`:170`, `test_ua_policy_display_and_gate`·`test_ub_owned_resource_display`가 `env` 사용 | MATCH |
| `HistoryAuditCoordinator` 5초 요청 간격, 행 시작에서 `_request_history()`로 구동 | `deletion_history.py:35`, 호출 `:230`·`:572`(row 해석 직후) | MATCH |
| due 판단은 창 coordinator가 하고, 시작된 감사는 응답 전달까지 기다리며, 행마다 READY 단언 | `history.py:54–74`, 후보 `:141`~`:142` | MATCH |
| `job_status`를 바꾸지 않고, 감사 완료는 창의 삭제 이력 표시만 바꿈 | `main.py:630–646`: READY이고 `_history_needs_refresh`가 거짓이면 `history_status` 라벨만 바뀐다. R1은 행 안 `refresh_sessions`가 0회임을 확인했다 | MATCH(관찰 O-5) |
| 분모 Ua 144·Ub 48·모듈 200, `lone` 시험(T29·T30·T31·보조 3)은 그대로 | `lone`을 쓰는 시험 6개: `t31`·`t30`·`aux_second_gate`·`aux_blocked_policy_job…`·`t29`·`aux_diarize…`. 시험 diff −0 | MATCH |
| 30초를 넘는 실행에서 만료되고, Ua active·blocked는 claim·block_pending이 바로 실패, Ub blocked·active·ack_wait는 worker claim 거부로 QUEUED에 남아 `spin`(30초)이 시간 초과 | `spin` 기본 `timeout=30`(`:55`), R1 §2·§3 | MATCH |
| 6초 기제에서 원 fixture FAIL(U2 overlay, 그리고 행마다 40 ms 지연을 넣은 BASE, 개수는 속도에 따름) | 작성자 K1b·K3b | MATCH(조건이 정확하다) |
| 수정본 192행 PASS, coordinator 감사 4회·2회 READY | 작성자 K4(U2, 4)·K2b(BASE, 2). 문장의 나열 순서와 맞다 | MATCH |
| 잔여 위험(I/O 오류·suspend 때 READY 단언이 정직하게 실패, 원래 무관하던 행도 단언을 거침) | R1 §1 I1 주입 실측, §3 마지막 행 | MATCH |
| 절 제목 "fb6c500 기준" | 두 파일은 `fb6c500`과 `4d7b297`에서 같다 | MATCH |

R1 §3이 이미 이 절의 AUD-R1 대응 5항목과 분모를 확인했다. 나는 위 문장들을 코드와 작성자 표에 다시 대조했고, 새 문제는 없었다.

## 2. 발견(OPEN)

| ID | 심각도 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- |
| P9R-01 | S3 | 검토 문서 13행(머리말 "검토 R1 원문" 항목) | "작성자가 보고서를 +15/−0, +6/−0으로 정정했으므로 RCP2-R-01은 닫혔다"고 쓴다. 그런데 닫은 주체와 근거 기록이 없다. 아래에 실린 R1 원문은 RCP2-R-01을 OPEN으로 적고 있다. 선례(TEST-G16S-AUDIT-01)는 R1의 S3를 검토자 R2가 CLOSED로 확인한 뒤 머리말에 적었다. 작성자 정정만으로 "닫혔다"고 쓰면 작성자 쪽이 스스로 종결한 것처럼 읽힌다. 정정 내용 자체는 맞다: commit numstat 15/0·6/0, 줄 수 833→848·945→951, `report-correction-r1.json`(후보 2파일 불변), 현재 report 15·16행과 125·126행 | 종결을 확인한 비작성자와 근거를 적는다. 예: "작성자가 `report-correction-r1.json`으로 +15/−0, +6/−0으로 정정했고, root(또는 이 공개 문서 검토)가 commit numstat과 대조해 닫았다." 종결 확인 전이라면 "정정됨, 재확인 대기"로 쓴다 |
| P9R-02 | S3 | 검토 문서 15행(머리말 "작성자 증거" 첫 항목) | "기제 시험(수명 단축)에서 원본은 BASE·U2 모두 FAIL, 수정본은 PASS였다"고 쓴다. 그러나 BASE 원본 FAIL은 행마다 지연을 넣은 조건에서만 나왔다(작성자 K1b 40 ms/행, R1 L6-base-orig-d25 25 ms/행). 지연 없는 BASE 원본은 192 PASS(R1 L6-base-orig-d0, "판별 불가")였고, 이 사실이 같은 문서 아래 R1 원문에 있다. 같은 commit의 G11 문서와 작성자 report("BASE 재현 조건(지연 모사)을 명시했다")는 이 조건을 적었으므로, 머리말만 조건이 빠졌다 | 조건을 넣는다. 예: "기제 시험(수명 6 s)에서 원본은 U2와 행 지연을 넣은 BASE에서 FAIL, 수정본은 같은 조건에서 PASS였다." |

두 건 모두 머리말을 만드는 `make_publish.py`의 문자열만 고치면 된다. 시험, G11 문서, R1 원문 bytes, commit 메시지에는 영향이 없다. 다만 검토 문서의 blob이 바뀌므로 tree와 commit을 다시 만들어야 한다.

## 3. 관찰(OPEN 아님)

- **O-1(CI 로그 전체):** CI 로그의 같은 실행(`85a16d4`, core 3.13)은 "7 failed, 31321 passed"다(`:1995`). 7번째 실패는 `tests/property/test_pending_deletion_case_space.py::…[G05-TRACE-depth-4]`의 `subprocess.TimeoutExpired`이고 이 단위와 무관하다. 머리말과 메시지의 "6건"은 G11 행만 센 것이므로 맞다. 추적성을 위해 머리말에 로그 근거(tree `85a16d4`, core 3.13)를 적는 것은 선택 사항이다.
- **O-2("오케스트레이터는 본문을 고치지 않았다"):** 내가 확인할 수 있는 것은 공개 bytes가 `build/test-ui-receipt-02/review-root-r1/report.md`(`58053b48`)와 같다는 것뿐이다. R1 §0에 따르면 하위 에이전트의 .md 쓰기가 막혀 root가 이 파일을 저장했다. 그래서 하위 에이전트 출력에서 이 파일로 가는 단계는 내가 따로 검증하지 못한다. 이 사실은 실린 원문 §0에 공개돼 있어 요청하지 않는다.
- **O-3(subject 길이):** subject는 71자로, 최근 main 8개 subject(47~67자)보다 길지만 72자 이하다.
- **O-4(스택 공개):** parent는 main이 아니라 QTIMER 후보 `4d7b297`이다. `fb6c500` 대비로는 7파일이 다르다(QTIMER 4 + 이 단위 3). 이 commit을 main에 fast-forward하려면 QTIMER가 같은 SHA `4d7b297`로 먼저 들어가야 한다. QTIMER 후보가 바뀌면 이 commit도 다시 만들어야 한다.
- **O-5(G11 "삭제 이력 표시만"):** `main.py:630–646`에서 감사 완료 callback은 READY가 아니면 `_inventory_loading`을 바꾸고, `_history_needs_refresh`가 참이면 `refresh_sessions()`를 부른다. 이 모듈의 행 경로에서는 둘 다 일어나지 않았으므로(R1 §1) 문장은 시험 맥락에서 맞다.

## 4. 한계

- 시험·probe 실행은 0이다. 기제·정상 실행 결과는 작성자 report와 R1의 기록을 인용했다.
- 원격 브랜치·CI 상태는 새로 조회하지 않았다. 로컬 ref와 `publish-spec-result.json`만 보았다.
- 비작성자 검토이지만 같은 모델이다(D06 예외). 나는 이 검토를 최종 승인하지 않으며, 통합·공개는 root가 판단한다.
