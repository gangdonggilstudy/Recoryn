**REVIEW_READY r2 — TEST-G16S-AUDIT-01 / pA 검토 R1(CHANGES_REQUESTED, S3 3건: 문서·보고 문구만) 정정 반영, 재확인 대기. 시험 code는 r1과 같다. 이전 첫 줄: 작성자 게이트 통과(정확 code tree CRLF 전체 31239 PASS·0 FAIL, coverage 7종·정적 3종·wheel PASS). 비작성자 검토 대기(D06: 작성자가 아닌 Claude 세션)**

작성 rcy-claude04(root, D05 ①로 직접 작성) / 비작성자 검토 미정 / 자기 최종 승인 0. BASE cf1e561. 계기: G04-F3-HOLD-U2 FIX-R14/R15 정확 23 QA의 UI 실패 분류(`build/g04-f3-hold-u2-implementation/fix-r15/report.md` "UI 실패 분류" 절).

## 목적

`tests/ui/test_device_policy_ui.py`의 모듈 범위 S fixture(`senv`)는 결정적 tick을 위해 `window.timer.stop()`을 한다. 그런데 그 타이머의 tick은 창의 `HistoryAuditCoordinator`에 5초 주기(REQUEST_INTERVAL_NS) 삭제 이력 감사를 요청하는 일도 한다. 그래서 fixture 안에서는 초기화 때 만든 영수증(LIFETIME_NS 30 s) 하나만 남는다. S 구간이 영수증 시작 후 30초를 넘기면 Job 전이(claim, block_pending, 명시 계속)가 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다(fail은 acknowledgement 경로라 거부되지 않는다. AUD-R1-01 정정). 이 결함은 BASE부터 있었고, 느린 실행(U2, 부하)에서 드러났다.

## 변경(정확 code 1 + 문서 1, 공개 때 검토 문서와 assignments 행 추가 예정)

|파일|LF bytes|LF SHA256|BASE 대비|
|---|---:|---|---|
|`tests/ui/test_device_policy_ui.py`|41108|`910a06e04819f2072e05431ae4d2bb0fc9ae11d326a318875e7240bcf0b5ed28`|+14/−0|
|`docs/testing/g16-device-policy-cases.md`|46217|`c80c0f733919aea5da5dd3ad69ebc7b73fb45f57a9d9b5ab93cddbaaed31ca39`|+1(§10.4 fixture 해석 항목, r2 정정판. r1은 46015/22119b83…)|

BASE LF 원본(`base/`)은 시험 40265 bytes / b30016cf…, 문서 45224 bytes / c7600109…다. 시험 diff는 `delta.diff`(8e1da338…)에 있다. 편집 스크립트 `apply_audit.py`(a7b67679…)와 `apply_doc.py`(9b0e6315…)는 정확히 1회 치환을 assert한다.

- `SEnv.audit()`은 창의 `_request_history()`를 그대로 부른다. 감사가 due인지는 창 coordinator가 정한다. 감사가 시작됐으면 `_history_tasks`가 빌 때까지, 즉 응답이 전달될 때까지 `spin`한 뒤 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
- `test_a_saved_choice_reaches_only_new_snapshots`는 시작할 때 `env.audit()`를 한 번 부른다. 정책 선택, 요청, Job 동작이 아니므로 입력, ID, 분모(S180, 파일 263 node), oracle은 그대로다.
- 같은 fixture를 쓰는 `test_a_restore_never_starts_ai_work`는 Job authority를 보지 않으므로 바꾸지 않았다.

## 검증

수명 단축 기제 시험에는 시험 전용 plugin을 쓴다. `short_lifetime.py`(77754100…)는 `HistoryClockSample.within`의 기본 수명 인자만 줄이고, 5초 요청 간격과 다른 명시적 수명은 그대로 둔다. `trace_audits.py`(490aa1c7…)는 감사 호출 지점과 job_authority 값을 기록한다. 실행기는 `run_module.py`(d0fc8ac2…)이고, `mech-*-8s` 두 실행은 trace 옵션을 더하기 전 판이다. tree는 BASE tar(469) 위에 overlay를 얹었고 `U2` overlay는 `fix-r15/spec-exact23-r15.json`의 23파일이다.

|label|수명|tree|시험|결과|job_authority|감사 호출|
|---|---|---|---|---|---|---|
|mech-base-old-6s|6 s|BASE|원본|**26 FAIL**/154 PASS|VALID 124, UNAVAILABLE 26|초기화 1|
|mech-base-fix-6s|6 s|BASE|수정|180 PASS|VALID 164|초기화 1 + 창 1|
|mech-u2-fix-6s|6 s|U2|수정|180 PASS|VALID 164|초기화 1 + 창 4|
|mech-base-old-8s / trace-base-old-8s|8 s|BASE|원본|180 PASS(junit S 합 7.71/8.14 s. 마지막 권한 행 시점의 영수증 나이가 8 s 미만이었다고 보지만 직접 측정은 없다. AUD-R1-03 정정)|VALID 164|초기화 1|
|mech-u2-old-8s / trace-u2-old-8s|8 s|U2|원본|**78 FAIL**/102 PASS|VALID 46, UNAVAILABLE 78|초기화 1|
|mech-base-fix-8s, mech-u2-fix-8s|8 s|BASE/U2|수정|180/180 PASS|—|—|
|mod-base-fix-lf, mod-base-fix-crlf|정상|BASE|수정, 모듈 전체|263/263 PASS|—|—|
|mod-u2-fix-crlf|정상|U2|수정, 모듈 전체|263 PASS|—|—|

정적 검사: ruff check와 ruff format은 PASS다. 시험 파일은 CI mypy 범위(`src/recoryn scripts packaging`) 밖이다. 단독 mypy를 돌리면 이 파일에서 BASE 116건이 수정 후 117건이 된다. 늘어난 1건은 기존 `spin(self.app, …)` 및 `settle(self.app, …)` 호출과 같은 QCoreApplication/QApplication arg-type 종류다.

정확 code tree QA(`qa_crlf_tree_v2`, `spec-exact1.json` 20da6d46…, `qa-exact1-r1/`, 2026-12-08 완료)의 기본 정보는 다음과 같다.

- tree 2239303c489b7f1339bac3c86f0b65d839735662, QA commit 60dc8905878e76044538de3763f65e911fa30485, 공유 저장소 쓰기 0

결과는 모두 통과다.

- 정적 3종: ruff check PASS, ruff format 239 files PASS, mypy 100 source files PASS
- 전체 suite(coverage 포함): **31239 PASS / 0 FAIL**, 2702.8 s
- coverage 7종 모두 PASS: storage line 95.20%·branch 90.16%, jobs 98.95%·94.92%, all 93.82%·87.62%
- offline wheel PASS
- 증거 hash: qa.json 8a56a460…, junit.xml c25cf168…, coverage.json eb45c086…

문서 1과 공개 때 더할 검토 문서, assignments 행을 넣은 정확 tree QA-R2는 공개 전에 따로 실행한다. U2와 합친 정확 25 tree(U2 23 + 이 단위 2) QA는 `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`에서 진행 중이다(2026-12-22T13:52Z 재부팅 뒤 새로 시작, FIX-R15 작성자 게이트용).

## 남은 위험·미검증

- 다른 UI 모듈에도 타이머를 멈추고 모듈 범위 Library를 쓰는 fixture가 여럿 있다(blocked_reason, pending_deletion, resource_policy 등). R15 전체 실행에서는 모두 통과했지만, 같은 수명 단축 검사로 훑지는 않았다. QA가 끝난 뒤 tests/ui 전체를 수명 6초로 훑는 진단을 따로 돌릴 예정이다.
- 실제 감사 비용(U2에서 `_DatabaseIdentity.read` 반복 비용)은 이 단위 범위 밖이다. U2P-PERF-01 관찰로 넘긴다.
- mutation 실행은 0이다. 기제 시험이 원본 fixture의 실패와 수정본의 통과를 직접 대조한다.
