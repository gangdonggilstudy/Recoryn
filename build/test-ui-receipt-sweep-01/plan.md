TEST-UI-RECEIPT-SWEEP-01 / rcy-claude-pb(w5:pB). 실행 전 손 계획(2026-12-22). 수정은 하지 않는다.

## 질문

`tests/ui`에서 `window.timer.stop()`을 쓰는 12개 모듈에 TEST-G16S-AUDIT-01과 같은 잠복 결함이 있는지 본다. 결함 형태: fixture(주로 모듈 범위)가 창 타이머를 멈춰 창 `HistoryAuditCoordinator`의 5 s 주기 감사가 돌지 않는다. 그러면 마지막 감사 영수증(LIFETIME_NS 30 s)이 만료된 뒤 `job_authority`나 `_require_history`가 실행 시간만으로 HISTORY_UNAVAILABLE을 낸다.

대상: test_basis_a11y_ui, test_blocked_reason_ui, test_capture_start_ui, test_device_policy_ui(알려진 양성 대조), test_gpu_runtime_ui, test_live_ui, test_manual_model_ui, test_pending_deletion_ui, test_recovery_ui, test_resource_policy_ui(OBS-01, 먼저), test_secret_lifetime_ui, test_track_health_ui.

## 독립 oracle과 측정

1. **영수증 나이 trace(정상 수명).** 시험 전용 plugin `receipt_trace`가 `DeletionHistoryIndex.valid()`를 감싸 호출마다 영수증 나이(monotonic)와 결과, 노드를 기록한다. 함께 기록하는 것: `job_authority`의 state, `_require_history`의 거부와 호출 위치, `verify_deletion_history` 호출 위치(누가 영수증을 갱신하는지). 모듈 여유 = 30 s − (True를 낸 `valid()`의 최대 나이). 실패 행이 있으면 그 나이도 기록한다.
2. **수명 단축(6 s).** `short_lifetime`(TEST-G16S-AUDIT-01 원 bytes 77754100… 사본)은 `within`의 기본 수명 인자만 줄이고, 5 s 요청 간격과 명시 수명 인자는 그대로 둔다.
   - 예측: 1의 trace에서 나이가 6 s를 넘는 `valid()`를 소비하는 노드는 거부될 수 있다. 단, 자동 재감사 경로(만료 뒤 `verify_deletion_history`)가 있으면 거부가 아닐 수 있다.
   - 관측: 단축 실행의 실패 노드와 그 trace(`job_authority`=HISTORY_UNAVAILABLE 또는 `_require_history` 거부)로 기제를 확인한다. 영수증 기제가 아닌 실패는 따로 분류한다.
3. **BASE와 U2.**
   - BASE `cf1e561`: base.tar 469(git blob 일치 확인됨).
   - U2: BASE + `fix-r15/spec-exact25-r15-audit.json` 25파일. root QA tree 9380c0fa의 내용이다.
   - UI 시험 bytes는 device_policy 외에 두 tree가 같다. device_policy는 BASE 원본(결함 있음)과 U2 감사 수정본을 비교하는 대조군이다.

실행은 모듈 단위다(정상+trace, 6 s+trace) × (BASE, U2) = 12 × 4 = 48회, 각 1회, 자동 retry 0. LF tree. 동시 시험 프로세스는 3 이하(내 큐 3, 하위 에이전트는 실행 0)다. 전체 suite는 돌리지 않는다. TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-sweep01\` 아래에 둔다.

## 하위 에이전트(D07)

정적 분석 1개를 둔다. 모듈별로 timer.stop 위치, fixture scope, fixture 안에서 Job authority나 history를 소비하는 호출, 현재 감사 구동 여부, 수정 방향 후보(창 `_request_history()` 구동 등)와 수정 파일을 정리한다. 시험은 실행하지 않는다. 결론은 내가 trace와 코드로 확인한 것만 넣는다.

## 판정 규칙

위험 등급:
- **실재:** 정상 수명에서 이미 실패.
- **높음:** 여유 < 10 s.
- **중간:** 10~20 s.
- **낮음:** > 20 s, 또는 영수증 소비가 모듈 범위 Library에 없음.

부하 상태의 단일 측정이므로 여유는 측정값으로만 적고 보장으로 쓰지 않는다. 수명 단축 실패를 정상 수명 결함으로 바로 옮기지 않는다(기제 확인용).
