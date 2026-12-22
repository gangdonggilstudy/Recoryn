**조사·순위 제안만 담았다. 범위 채택, 배정, 구현 허가가 아니다. 채택과 배정은 root(rcy-claude04)가 한다.**

# 다음 작업 단위 조사: D06/D07 작업자 4명 대기 방지 (2026-12-22)

작성: rcy-claude04가 띄운 읽기 전용 조사 하위 에이전트. 쓰기는 이 파일 하나다. 시험, 제품 import, 네트워크, Git 쓰기는 하지 않았다.

## 0. 기준과 방법

- HEAD = origin/main = `cf1e561`이다(git log 최상단, `build/orchestrator-current.json` base.head와 같음). 작업 트리에는 미추적 보류 4건만 있다(시작 시 git status).
- 읽은 자료
  - `docs/implementation/v1-gap-plan.md` 전체 절 구조와 §후속 push 단위, D22~D27
  - `docs/collaboration/assignments.md`의 해당 행. 줄 번호는 HEAD 기준이다
  - `docs/implementation/product-results.md`, `docs/implementation/s3-bundle-plan.md` §4~§6
  - `build/orchestrator-current.json`
  - `build/g04-f3-hold-u2-implementation/fix-r15/report.md`
  - `build/v1-next-survey/{memo.md,root-decision.json}`
  - `build/g09a-public-inspector-*`
  - `build/test-g16s-audit-01/report.md`
  - `build/g04-f3-hold-u2-docs/final/*`(미공개 U2 문서 후보)
  - `build/d06-onboarding/{assign-r1-sent,d07-supplement-sent}.jsonl`
  - 미추적 보류 문서는 읽기만 했다.
- `orchestrator-current.json` 일부는 Codex 시대 그대로라 stale이다. 해당 키는 `status`("D04 codex-only"), `in_progress`의 G04-F3-HOLD "PAUSED (Codex usage limit…)", `next[0]`("pB recheck-r2 …")다. 현재 상태로는 `directive_D06` 블록과 배정 전송 기록을 썼다.

## 1. 모든 후보에 적용되는 제약

1. **소유 잠금.**
   - U2(G04-F3-HOLD-U2)가 23파일을 공개 때까지 소유한다.
   - TEST-G16S-AUDIT-01이 `tests/ui/test_device_policy_ui.py`와 `docs/testing/g16-device-policy-cases.md`를 소유한다.
   - 미추적 보류 4건은 건드리지 않는다.
2. **배정표(`docs/collaboration/assignments.md`)는 U2 소유다.** 새 단위의 배정표 행은 U2가 공개된 뒤에 쓴다. 다만 작은 단위를 코드와 review 문서만으로 공개하고 배정표 행은 나중 문서 commit에 기록한 선례가 있다(`3ef592a`, `56160e7` → `449006d`, `git show --stat`로 확인).
3. **공개 순서.** U2는 BASE cf1e561 + 정확 25(AUDIT 2 포함)로 작성자 QA 중이다(`directive_D06.running`). U2보다 먼저 다른 단위를 공개하면 U2의 BASE가 바뀌어 재기준과 재QA가 필요하다. U2 앞 공개는 AUDIT만 계획돼 있다(D05 checkpoint `next`). 그래서 아래 후보는 **구현과 검토는 지금, 공개는 U2 뒤**를 기본으로 권고한다. 최종 판단은 root가 한다.
4. **실행 자원.** root의 정확 25 QA(`fix-r15/qa-exact25-r1`)가 끝났다는 알림 전에는 전체 suite와 전체 coverage를 돌리지 않는다. 하위 에이전트를 포함해 동시 시험 프로세스는 3개 이하로 둔다(`d07-supplement-sent.jsonl`). 그 전에는 모듈이나 선택 실행만 한다.
5. **같은 파일을 쓰는 단위는 직렬로 진행한다.**
   - `schema.py`·`tests/unit/test_schema_catalog.py`: G1U, CODEC-ORDER(제품 쪽 수정을 고를 때), 보류 중인 public inspector P1, 잔여 legacy(`root-decision.json`: "same schema.py, serialized")
   - `ui/main.py`: PRIV-QTIMER, GS-P01, G-P16b
   - `ui/content.py`: G-P12c, GS-P03, 장래 GS-P09
6. **U2 흐름이 먼저다.** pB r7 재확인 → p9 문서 r3 → p8 문서 검토 → 정확 tree QA → 공개 → CI3 → 다음 단위에서 G04-F3-HOLD 종결 기록 순서다(`orchestrator-current.json` next[0]의 순서를 현재 역할로 바꿔 읽음). 이 단계로 부르면 그쪽을 먼저 한다.

## 2. 순위 요약

순위 기준은 (지금 착수 가능 여부) 다음 (v1.0 완료에 주는 가치)다.

| 순위 | 제안 ID | 지금 착수 | 첫 역할 | 규모 | U2/AUDIT 소유 충돌 | 핵심 선행 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | G09a-D28-G1U (G1U 투영 확장) | 예 (범위 초안) | p9 초안 → p8 검토 | M~L | 수정 파일 충돌 없음. 배정표 행만 U2 뒤 | root의 순서 재결정(P1 보류 중 G1U 먼저) |
| 2 | TEST-UI-RECEIPT-SWEEP-01 (UI 영수증 수명 단축 훑기) | 예 (준비 지금, 실행은 root QA 뒤) | pB QA 진단 | S~M | 없음 (쓰기는 build/만) | root 정확 25 QA 종료 |
| 3 | PRIV-QTIMER-S3 | 예 | pA 구현 | S | 없음 | 없음 |
| 4 | G-P12c | 예 | pA 구현 (경우의 수 먼저) | S | 없음 | 없음 |
| 5 | TEST-CODEC-ORDER-S3 (U2OBS17) | 예 (진단) | pB 재현·원인 격리 → pA 수정 | S | 없음 | 제품 쪽·시험 쪽 수정 결정, G1U와 직렬 |
| 6 | G-P13b | 예 (계약) | p9 계약 초안 | M | 없음 | 없음 (G13R-08과 TEMP 고아 정리는 제외) |
| 7 | GS-P01 | 예 (재감사·계약) | p8 재감사 → p9 계약 | M | 없음 | PRIV-QTIMER 뒤 (`ui/main.py`) |
| 8 | GS-P03 | 예 (경로 계약) | p9 계약 | M | 없음 | G-P12c 뒤 (`ui/content.py`), G-P10 계약과 대조 |
| 9 | G09a-LEGACY-REMAINDER-SURVEY | 예 | p9 조사 | S | 없음 | 없음 (1번 범위 초안의 부록으로 합칠 수 있음) |
| 10 | G-P16b | **아니오** | pA | S | **AUDIT 소유 2파일** | AUDIT 공개 |
| 11 | U2P-PERF-01 후속 | **아니오** | pA | S~M | **U2 소유 `_library_db.py`** | U2 공개와 pB r7 판정 |
| 12 | G-P08b | **아니오** | p9 계약 → pA | M | **U2 소유(storage/recording, 추정)** | U2 공개 |

## 3. 후보 상세

### 1. G09a-D28-G1U: 구 consent G1U 투영 확장 (M~L, 범위 초안은 지금)

- **목표.** D16 inventory 투영은 구 consent G1U 이름을 모른다. G1U는 무타입 8열·앞 3열 PK의 `security_grants`와 execution/sessions/local-endpoints로 이뤄진다. 그래서 실제 과거 security 파일인 C04(U, user_version 0)와 C05(U+V1)가 투영 단계에서 None으로 떨어진다. 이번 단위는 투영과 shape 계약을 확장해 규범의 G1U 명명 범위를 private legacy 분류에 결속한다.
  - 결속 대상: `G09a-X-G1U-01~07`. L/LJ/LC/LJC+G1U-only는 물리 1, standalone G1U+CONS2(+cost2)는 물리 0이다. CONS2 없는 G1U+cost는 미지원이다.
  - 보존할 것: old grant 승계 0, 물리 0/1 구별.
  - 범위 밖: 옛 표 정리, 재동의 migration.
- **근거**
  - `v1-gap-plan.md:311`(D23 절: "G1U는 D16 투영이 그 이름을 모르므로 투영 확장 설계가 먼저 필요")
  - `v1-gap-plan.md:369`(D27 절의 후속 순서)
  - `build/v1-next-survey/root-decision.json` decisions[2], memo §1 G1U 행("중~대")
  - `docs/testing/g09-migration-backup-cases.md:804-806`(명명형과 G1U B안), `:1229-1235`(G1U-01~07 행)
  - `build/g09a-legacy-mixed-research/report.md`의 C04/C05 행(투영 None)
  - `orchestrator-current.json` next[3]("open follow-ups: PRIV-QTIMER-S3, G1U projection")
  - 현재 `src/recoryn/schema.py`에는 "G1U" 문자열이 없다(grep).
- **수정 파일.** D26/D27과 같은 정확 8 구성이다(`git show --stat 0c3bcaf`, `cf1e561`).
  - `src/recoryn/schema.py`
  - `tests/unit/test_schema_catalog.py`
  - `tests/fixtures/g09_inventory_native_memory_literals_v1.json`
  - `tests/property/test_management_wire_case_space.py`
  - `docs/testing/g09-migration-backup-cases.md`
  - `docs/implementation/v1-gap-plan.md`
  - `docs/reviews/g09a-…-review.md`(신규)
  - `docs/collaboration/assignments.md` ← **U2 소유. 공개할 때만 U2 뒤**
  - 투영 확장이라 schema.py 안의 D16 투영 helper를 바꿔야 할 수 있다. 그러면 지금까지의 "끝에 행 추가" 패턴보다 커진다. 범위안에서 확정한다.
- **선행.** root가 순서를 다시 정해야 한다. 원 결정은 "public inspect_schema 설계/격리 입증 → G1U"였다. 그런데 P1은 UD-INSPECTOR-01로 보류돼 있다(`build/g09a-public-inspector-u0-review/root-verdict.json`). G1U는 private 투영이라 P1 기능에 기대지 않는다. 같은 schema.py를 쓰므로 직렬로 하고, G1U가 먼저 들어가면 나중에 P1을 재기준한다. U2는 schema.py를 바꾸지 않는다. 그래서 구현은 cf1e561 위에서도 가능하지만, 공개는 U2 commit 위에서 재대조한다.
- **역할.** p9 범위 초안 → p8 범위 검토 → root 채택 → pA 구현·property → pB 제품 검토(변이 포함) → p9 문서 → p8 문서 검토 → QA.
- **지금 착수.** 범위 초안은 예. 구현은 채택 뒤다.

### 2. TEST-UI-RECEIPT-SWEEP-01: tests/ui 수명 단축 잠복 결함 훑기 (S~M, 정식 ID 없음)

- **목표.** `test_device_policy_ui.py`에서 드러난 BASE 잠복 결함이 다른 UI 모듈에도 있는지 찾는다.
  - 결함 기제: fixture가 `window.timer.stop()`을 하면 창 HistoryAuditCoordinator의 5 s 감사가 돌지 않는다. 그러면 30 s 영수증이 만료되고 job_authority가 HISTORY_UNAVAILABLE이 된다.
  - 방법: AUDIT 단위의 `build/test-g16s-audit-01/short_lifetime.py`(수명 6 s)와 `trace_audits.py`, `run_module.py`로 tests/ui 모듈을 BASE와 U2 overlay에서 하나씩 돌려 실패를 분류한다.
  - 의미: U2는 이 경로를 약 2.5배 느리게 한다(fix-r15 report UI 분류 4). 느린 CI 러너에서 U2 공개 뒤 터질 실패를 미리 찾는 일이다. 수정은 별도 단위로 한다.
- **근거.**
  - `build/test-g16s-audit-01/report.md` "남은 위험·미검증" 첫 항목: "QA가 끝난 뒤 tests/ui 전체를 수명 6초로 훑는 진단을 따로 돌릴 예정"
  - `fix-r15/report.md` UI 실패 분류 1~4
  - `window.timer.stop()`을 하는 모듈 12개(grep): basis_a11y, blocked_reason, capture_start, device_policy, gpu_runtime, live, manual_model, pending_deletion, recovery, resource_policy, secret_lifetime, track_health. 모듈 범위 fixture도 여럿이다.
- **수정 파일.** 저장소 0. 쓰기는 `build/test-ui-receipt-sweep-01/`만이다.
- **선행.** root 정확 25 QA 종료(자원 제약 4). root가 직접 돌릴 예정이라고 적어 뒀으므로 위임 여부는 root가 정한다.
- **역할.** pB(QA). 분류의 독립 확인은 root 판정 또는 p8이 한다.
- **지금 착수.** 준비(대상 모듈과 실행 명세)는 지금, 실행은 QA 종료 뒤.

### 3. PRIV-QTIMER-S3: 종료 callback의 삭제된 QTimer 접근 (S)

- **목표.** 기존 현상이다. Task success(`ui/main.py` 468행 부근) 뒤 closeEvent의 `closed` callback(현재 소스 1481~1482행 `self.timer.stop()`)이 이미 삭제된 QTimer에 접근해 RuntimeError를 stderr에 남긴다. 원인은 미정이다.
  - 할 일: 실제 MainWindow 종료 순서와 늦은 callback을 결정적 event로 재현한다. 파괴 뒤 접근 0, 닫힌 창 조회 0, worker 종료 ACK 불변을 oracle로 고정한 뒤 수정한다.
  - 금지: 예외를 catch해 stderr만 지우는 수정, sleep이나 timeout 증대로 끝내는 수정(memo §3-3).
- **근거.**
  - `assignments.md:118`(OPEN_S3_OBSERVATION, 미배정)
  - `docs/reviews/priv-flaky-02-review.md:15, 54-60`
  - memo §2·§3-3
  - `root-decision.json` decisions[3]: "later small independent unit; not started now to limit concurrent Codex usage". 보류 이유는 Codex 사용량이었다. D06/D07에서 그 전제가 바뀌었으므로 root가 다시 결정해야 한다.
- **수정 파일.**
  - `src/recoryn/ui/main.py`
  - tests/ui 신규 시험 1개(또는 `test_desktop_ui.py`, 착수 시 확정)
  - `docs/reviews/priv-qtimer-s3-review.md`(신규, priv-flaky-01/02 선례)
  - 배정표 행은 나중 문서 commit에 넣는다. U2/AUDIT 충돌은 없다(ui/main.py의 마지막 변경은 `494342a`).
- **선행.** 없음.
- **역할.** pA 구현(재현 먼저) → pB 제품 검토.
- **지금 착수.** 예.

### 4. G-P12c: 삭제 의도 StateConflict의 Qt slot 밖 전파 (S3, S)

- **목표.** 아래 세 경로에서 삭제 의도 StateConflict가 Qt slot 밖으로 나가 `focus.restore`를 건너뛴다.
  - 요약 후보 선택 완료 콜백(`ui/content.py:603` `_refresh_candidates()`)
  - 전사 버전 콤보 `_version_changed`(`:674-676`, 예외 처리 없이 `store.transcript` 호출)
  - poll의 `load`
  - 할 일: slot 경계에서 이를 안내 문구로 바꾸고 초점 복원을 유지한다. 콜백을 분리한 fake와 실제 DesktopAI 스레드 풀 경쟁 시험을 둔다.
- **근거.**
  - `assignments.md:532`(PLANNED)
  - `docs/reviews/g12-basis-a11y-review.md:357, 365`(G12R-11 S3 OPEN)
  - `ui/content.py`는 `de27a81` 뒤로 변경이 없다(git log). 그래서 아직 열려 있다고 판단했다. 실행 재현은 하지 않았다.
- **수정 파일.**
  - `src/recoryn/ui/content.py`
  - `tests/ui/test_basis_a11y_ui.py`(또는 `test_content_ui.py`)
  - `docs/testing/g12-basis-a11y-cases.md`(절 추가)
  - 검토 문서(신규, 또는 g12 review에 절 추가)
  - 충돌은 없다.
- **선행.** 없음. GS-P03, GS-P09와는 같은 파일이라 직렬로 한다.
- **역할.** pA 구현 → pB 검토. pA가 PRIV-QTIMER을 맡으면 그다음 구현 단위로 둔다.

### 5. TEST-CODEC-ORDER-S3: codec lazy import와 no-I/O guard의 선택 순서 상호작용 (S)

- **목표.** U2 회귀 선택 순서에서 36 FAIL이 나온다(`test_schema_catalog.py` 13, `test_management_wire_api.py` 23). 순수 BASE에서도 같은 node, 같은 assertion 위치에서 실패한다.
  - 관측된 오류: `MANAGEMENT_IO_ATTEMPT:os.stat`
  - 원인 후보: `schema.py:933`의 `encode("utf-16-le")`가 시험 `_management_no_io` guard 안에서 codec을 처음 import하는 것
  - 공개 CI 순서에서는 통과한다.
  - 할 일: 선택 순서 의존을 없앤다. 먼저 두 방법 중 하나를 고른다. (a) 제품이 import 시점에 codec을 고정해 no-I/O 계약을 스스로 보장한다. (b) 시험이 guard에 들어가기 전에 codec을 prewarm한다.
  - 금지: PASS, xfail, skip으로 바꾸는 것(`cases-u2.md:53`).
- **근거.**
  - `build/g04-f3-hold-u2-docs/final/candidate/assignments.md:45`(OPEN_S3_PROPOSED_ID, 기한 v1 RC 전). 이 ID는 아직 미공개인 U2 문서 후보에만 있다.
  - `build/g04-f3-hold-u2-docs/final/cases-u2.md:53`
  - `build/g04-f3-hold-u2-implementation/stage-4-r2/failure-classification-r2.json`(U2OBS17 36행, 모듈별 집계는 직접 확인; not_proven: "whether explicit prewarming of stdlib utf16 codec is sufficient")
  - `orchestrator-current.json` next[1]
- **수정 파일.**
  - 시험 쪽으로 고치면: `tests/unit/test_schema_catalog.py`, `tests/unit/test_management_wire_api.py`, 같은 guard 사본이 있는 `tests/property/test_management_wire_case_space.py:35`
  - 제품 쪽으로 고치면: 위에 `src/recoryn/schema.py`가 더해진다.
  - U2/AUDIT 충돌은 없다. G1U와 같은 파일이므로 직렬로 한다.
- **선행.** 정식 ID 등록은 U2 문서가 공개될 때다. 진단은 순수 BASE에서 지금 할 수 있다.
- **역할.** pB 재현·원인 격리(build/만) → root가 a/b 결정 → pA 수정 → 진단·수정 작성자가 아닌 세션(p8 등)이 검토.

### 6. G-P13b: 수동 로컬 모델 후속 묶음 (S3, M)

- **목표.**
  - G13R1-01: 대기 봉인 사본이 녹음 볼륨을 계속 점유하지 않게, 여유 공간이 부족하면 `release_idle`
  - G13R1-02: 재사용 직전에 사본 폴더 이름 목록을 검사
  - G13R1-03: 생존 변이 MY8·MY1을 잡는 시험
  - G13R1-04: 문서 정정
  - G13R-09 (e) 실제 모달 Esc·세션 변경, (f) T27 공개 경로, (g) 화자 응답 bundle digest 결속, (i) MX1 guard identity 변이 seam
  - 제외: G13R-08(G-P09로 인계), crash 뒤 TEMP 고아 정리(G-P14와 조율)
- **근거.** `assignments.md:534`(PLANNED), `docs/reviews/g13-manual-model-review.md:153, 236-237, 245-251`.
- **수정 파일(추정, 계약에서 확정).**
  - `src/recoryn/models/_artifact_io.py`
  - `src/recoryn/ui/ai_bridge.py`
  - `src/recoryn/ui/models.py`
  - `src/recoryn/providers/contracts.py`((g) 항목)
  - `tests/unit/test_manual_models.py`
  - `tests/ui/test_manual_model_ui.py`
  - `docs/testing/g13-manual-model-cases.md`
  - `docs/reviews/g13-manual-model-review.md`
  - 충돌은 없다.
- **선행.** 없음.
- **역할.** p9 경우의 수·계약 → p8 검토 → pA 구현 → pB 검토.

### 7. GS-P01: GUI 상태·경고·안전 선택 묶음 (S3 묶음, M)

- **목표.** S3 묶음 계획에서 권장 1순위였는데 아직 미착수다. 포함 항목은 G02B-01(세션 전환 뒤 '동의 활성' 문구 잔류), G05R-07, G-P05b R2-O1/O2, G01BR-12 잔여, G01BR-16(b)(c) 시험이다. C00 결정 ②를 적용한다(장치 alert 우선과 결과 별도 표시, 선택 slot 실패는 안전한 read model).
- **근거.**
  - `s3-bundle-plan.md` §4 P01 행, §5 ui/main.py 행
  - `assignments.md:543`(GS 계획 APPROVED ②)
  - 배정표에 GS-P01 단위 행도 커밋도 없다(grep, git log). 그래서 미착수로 판단했다.
  - **다만 계획 뒤 G-P16, GS-P04a, GS-P05, `494342a`가 `ui/main.py`와 `privacy.py`를 바꿨다.** 각 항목이 지금도 열려 있는지는 확인하지 못했다. 착수 전에 재감사해야 한다.
- **수정 파일.**
  - `src/recoryn/ui/main.py`, `src/recoryn/ui/privacy.py`
  - 필요한 app 읽기 모델
  - `tests/ui/test_consent_scope_ui.py`, `test_pending_deletion_ui.py`, `test_capture_start_ui.py`
  - 경우의 수 문서(신규)
  - 충돌은 없다.
- **선행.** PRIV-QTIMER-S3 뒤(ui/main.py 직렬). G-P16b와도 직렬이다.
- **역할.** p8 읽기 전용 재감사 → p9 계약 → p8이 아닌 세션 검토 → pA 구현 → pB 검토.

### 8. GS-P03: 안전한 전사 export와 CLI 출력 회귀 (S3 묶음, M)

- **목표.** G01BR-15와 GF-18의 잔여(default root, 반복 export, 일반 CLI 오류)를 다룬다. 기존 파일을 기본 거부할지, 명시적 원자 교체를 허용할지는 계약에서 정한다(§6-4). G-P10의 완료 marker·분할 정책과 G-P09 backup 경로 정책을 대조해 exporter를 이중으로 만들지 않는다.
- **근거.** `s3-bundle-plan.md` §4 P03, §5 ui/content.py 행, §6-4. 미추적 보류 `docs/testing/g10-export-split-cases.md`는 읽기만 한다.
- **수정 파일.**
  - app 안전 export 모듈(신규 가능)
  - `src/recoryn/ui/content.py`, `src/recoryn/cli.py`
  - tests/ui 실제 dialog 경로 시험, tests/e2e CLI·export 시험
  - 경우의 수 문서
  - U2/AUDIT 충돌은 없다. `cli.py`는 G-P10 계약 11파일과 겹친다. G10 착수 전에 공개하거나 계약을 조정한다.
- **선행.** G-P12c 뒤(ui/content.py). 계약 초안은 지금 가능하다.
- **역할.** p9 경로 계약 → p8 검토 → pA → pB.

### 9. G09a-LEGACY-REMAINDER-SURVEY: 남은 명명 legacy 대조 (S, 조사)

- **목표.** 규범 §2.2의 명명 legacy 목록과 현재 private 22행(D23~D27)을 대조한다.
  - 규범 목록: CONS2 local3/current4, cost1/cost2 meta8/meta9, Library-backed Content summary0/1, G1U 등
  - 정리할 것: 남은 명명형, 각 형식의 관측 여부, public inspector fallback(INVALID/UNSUPPORTED)에 닿는 경로를 표 하나로
  - powerset은 만들지 않는다.
  - 쓰임: "public 전체 지원 판정 전에 잔여를 닫는다"는 root 결정의 입력이다.
- **근거.**
  - memo §1 "다른 명명 legacy·foreign 마감 — 중, 선택 의존"
  - `g09-migration-backup-cases.md:804`
  - `v1-gap-plan.md:355`(D26: "U/C05·local3/meta8·cost-only·Library 동거 … 완료하지 않았다")
  - `build/g09a-public-inspector-scope/proposal-r2.md:54`
- **수정 파일.** build/만.
- **역할.** p9 조사 → p8 검토. 1번 범위 초안의 부록으로 합치면 검토가 한 번으로 줄어든다.

### 10. G-P16b: 정책 저장 읽기 재시도·충돌·키보드 저장 시점 (S3, S, 대기)

- **목표.** G16R-01~04를 처리한다.
  - 시작 시 일시 읽기 실패가 상한 재시도 뒤에도 계속되면 나중에 다시 읽기를 시도한다.
  - revision을 관측하지 못한 상태의 저장은 덮어쓰지 않고 CONFLICT로 재확인한다.
  - 설정 폴더 자리에 파일이 있으면 UNAVAILABLE로 둔다.
  - replace 재시도가 상한 안에 풀리는 행을 시험한다.
  - 닫힌 콤보에서 화살표로 훑는 것과 확정 선택을 구분한다(낭독기).
- **근거.** `assignments.md:541`(PLANNED, 쓰기 범위 "app/device_policy.py, ui/main.py, G16 시험, g16 문서").
- **수정 파일.** `src/recoryn/app/device_policy.py`, `src/recoryn/ui/main.py`, **`tests/ui/test_device_policy_ui.py`·`docs/testing/g16-device-policy-cases.md`(AUDIT 소유 → 대기)**.
- **선행.** AUDIT 공개. ui/main.py는 PRIV-QTIMER, GS-P01과 직렬이다.

### 11. U2P-PERF-01 후속: DB 동일성 재확인 비용 (S~M, 대기)

- **목표.** U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인)가 lane에 들어갈 때마다 `check_path`, `resolve(strict=True)`, `stat`을 한다. S 180 case 기준 30,424회 호출, cProfile 누적 16.3 s(전체 34.9 s)였다. BASE의 같은 측정은 11.8 s다.
  - 할 일: 정확성(교체 감지)을 유지하면서 비용을 줄일지 판단한다. 예를 들어 같은 transaction이나 같은 cut 안에서는 재사용하는 방식이 있다.
- **근거.** `fix-r15/report.md` "UI 실패 분류" 4. pB r7 배정문 (4)에서 이 항목을 받아들일지, 후속 단위가 필요한지를 판정한다.
- **수정 파일.** **`src/recoryn/storage/_library_db.py`(U2 신규, 소유)**와 `tests/unit/test_library_db_lanes.py`(U2 소유).
- **선행.** U2 공개와 pB r7 판정. 판정이 "후속 필요"일 때만 단위를 연다.

### 12. G-P08b: 건강 쓰기 busy_timeout과 연기 해소 (S2, M, 대기)

- **목표.**
  - G17R-03(S2): 외부 SQLite 잠금 중 건강 checkpoint가 연기된 경우, 정상 stop(FINALIZED) 뒤에도 정확 누계를 최종 기록하지 않아 has_unknown=True로 남는다. 이를 해소한다.
  - G08R-13(S3): 시험되지 않은 busy_timeout=0을 시험으로 고정한다.
- **근거.** `assignments.md:524`(PLANNED). memo §2는 이 항목이 U2의 health debt, 등록, ACK와 겹친다고 본다.
- **수정 파일.** 정확한 목록은 미정이다. 건강 기록 경로가 `storage/library.py`와 `app/recording.py`에 걸쳐 있다고 추정해 **U2 소유**와 충돌로 분류했다.
- **선행.** U2 공개 뒤 남은 oracle을 다시 대조한다.

## 4. 그 밖의 대기·후순위 (순위 밖)

| 항목 | 상태와 근거 | 막는 것 |
| --- | --- | --- |
| GS-P06b 단일 PCMBlock 입구 검증 (S3) | `assignments.md:546` PLANNED. 재현 경로는 `RecordingService.submit`(GS06 review:182~196) | 입구가 `app/recording.py`(U2 소유)일 수 있다(memo §2). `capture/queue.py`만으로 닫히면 지금 가능하다. 범위 확인 전에는 U2 뒤 |
| G04-F3-HOLD 종결 기록 | U2 문서 후보 `assignments.md:80`: "정확 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록" | U2 공개와 CI3 |
| G09a 실제 프레임 / G09b backup·restore·import | memo §1 "매우 큼". U2와 Library/coordination/Job/Content가 직접 겹친다. readiness 두 문서(미추적 보류)는 b77cc10 기준이라 재기준이 필요하다 | U2 공개. G-P10, G-P14, GS-P07~P09의 선행이다 |
| G-P10 4GiB 분할 / G-P14 보존·진단 | `assignments.md:526, 536` APPROVED. 구현 순서는 G-P09a/b 뒤(G10), G10 뒤(G14). 계약 문서는 미추적 보류다 | G09a/b. G10은 `storage/library.py`(U2)도 수정한다 |
| GF-06 clock domain과 미확정 세션 재개 | `v1-gap-plan.md:78` "이후"(G-P04에서 분리) | 계약이 필요하다. `app/recording.py`, `storage`(U2)와 겹친다 |
| GS-P04b 실제 metadata probe(335행) | `assignments.md:544`: "정본 route·비용 정책 승인과 GS-P05 합의 뒤". GS-P05는 `5dda553`으로 공개됐다 | route·비용 정책 승인(root/C00 결정). 생산 route registry가 비어 있다 |
| 실제 유료 가격 catalog | `v1-gap-plan.md:78`(G06R-07/08 게이트, 공식 출처 고정) | 공식 출처 조사와 네트워크가 필요하다(이번 조사 범위 밖) |
| GS-P07~P10 | `s3-bundle-plan.md` §4 P07~P10 | G09a 프레임, G-P10, P01/P03 뒤 |

## 5. 사용자 결정 대기 (작업으로 제안하지 않음)

- **G-P17b 녹음 sync 기본값**(PER_BLOCK 유지 또는 BATCHED로 변경). 근거는 memo "사용자 결정·외부 입력", `orchestrator-current.json` user_decisions_pending[0]이다.
- **G4 외부 게이트**: Microsoft 약관, Qt source hosting, 서명, 법률, clean VM.
- **Git 이력 삭제**(hold).
- **UD-INSPECTOR-01**: public path inspector의 쓰기 입장 간섭(A owner-lock 권고 / B maintenance-only / C defer). 출처는 `build/g09a-public-inspector-u0-review/root-verdict.json`이다. 다음이 함께 묶여 보류돼 있다.
  - G09a-PUBLIC-INSPECTOR P1 구현·공개(정확 9파일)
  - U0 보고의 S3 문구 정정 U0R-01/02(다음 inspector 회차로 미룸)
  - S1 ValueError 분류. P1 범위의 "S1 출처 seam"과 U0 게이트 B에 포함돼 있다(proposal-r2:15, 125, 129).
  - A안을 고르면 비생성 lock 입증이 추가로 필요하다.

## 6. 불확실하거나 stale한 사항

- `assignments.md:527`의 G11 부모 행은 WORKING이지만 G-P11a~d는 모두 공개됐다(`b925520`, `8ca52f8`, `dffb730`, `f4f94b7`). 행이 stale한 것으로 보이며 후보에서 뺐다.
- PRIV-QTIMER-S3를 "지금 시작하지 않음"으로 둔 근거는 Codex 사용량 제한이었다(`root-decision.json`). D06/D07 뒤에는 root가 다시 결정해야 한다.
- TEST-CODEC-ORDER-S3는 미공개 U2 문서 후보에만 있는 제안 ID다. U2 문서가 바뀌면 ID나 문구도 바뀔 수 있다.
- GS-P01 각 항목이 지금도 열려 있는지는 확인하지 못했다(§3-7).
- G-P12c는 코드 정적 읽기로 열림을 추정했고, 재현 실행은 하지 않았다.
- G-P08b가 U2와 파일이 겹친다는 판단은 경로 추정이다. 정확한 파일 목록은 계약에서 정한다.

## 7. 즉시 배정 제안

작성자는 자기 결과를 검토하지 않는다. U2 흐름의 다음 단계로 부르면 그쪽이 먼저다(§1-6).

| 세션 (역할) | 지금 배정을 끝낸 뒤 다음 단위 | 대안 / 독립성 |
| --- | --- | --- |
| **pA (구현)** | **PRIV-QTIMER-S3 구현.** 먼저 결정적으로 재현하고 oracle을 고정한 뒤 수정한다. 산출 후보는 `ui/main.py`, tests/ui 1개, review 문서. 공개는 U2 뒤를 권고 | 다음은 G-P12c. 두 단위 모두 pB가 제품 검토한다. pA의 AUDIT 검토와는 무관하다 |
| **pB (검토·QA)** | U2 r7 재확인 뒤 U2 정확 tree QA로 부르지 않으면 **TEST-UI-RECEIPT-SWEEP-01**을 한다. root 정확 25 QA가 끝난 뒤 실행하고, 쓰기는 build/만이다 | 대안은 TEST-CODEC-ORDER-S3 재현·원인 격리 진단. pA가 구현을 내면 PRIV-QTIMER와 G-P12c를 검토한다. sweep 분류의 독립 확인은 p8 또는 root |
| **p9 (문서·조사 초안)** | U2 문서 r3 초안 뒤 **G09a-D28-G1U 범위 초안 r1**을 쓴다. 9번 잔여 명명 legacy 대조를 부록으로 합친다. 경로 예: `build/g09a-g1u-projection-scope/proposal.md` | root가 G1U와 P1의 순서를 먼저 다시 정해야 한다. 그 결정이 늦어지면 G-P13b 경우의 수·계약 초안을 먼저 쓴다 |
| **p8 (문서 검토)** | watchdog 점검 뒤 ① p9의 U2 문서 r3 검토(U2 흐름) → ② p9의 G1U 범위 초안 검토 | p9 산출을 기다리는 동안에는 GS-P01 항목의 열림 여부를 읽기 전용으로 재감사한다. 이 경우 GS-P01 계약 검토는 p8이 아닌 세션이 맡는다 |
