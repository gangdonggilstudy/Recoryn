# G04 관리 commit 경계 — HOLD U2

이 문서는 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 U2의 현재 작성 후보 FIX-R15(`fix-r15/candidate/` runtime7+시험12, root 제품 후보 인수 전)를 설명한다. 정확 공개 범위는 runtime7+시험12+문서4=23파일이다. 시험12는 FIX-R5의8에 root 범위 개정 U2-AM3의 관측 적응3과 U2-AM4의 관측 적응1을 더한 수다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1)을 더한 정확25 QA는 별도다. 작성은 단계①~④와 FIX-R1~R13이 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB r1~r6(D04 당시 Codex 세션)이고, r7은 D06에 따라 작성자가 아닌 Claude 세션 pB가 맡는다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 문서 초안은 p9(final은 같은 pane의 이전 Codex 세션, 이 판은 D06 새 Claude 세션)·검토 p8, 통합·판정은 root다. root가 FIX-R5 후보15를 제품 후보로 인수한 뒤 정확19 QA-R1에서 전체 suite·coverage가 실패해 FIX-R6~R15가 이어졌다. 재확인 r5·r6은 각각 새 S2(U2P-R-05·06)로 CHANGES_REQUESTED였고, **현재 후보의 제품 판정은 [r7 판정 대기]**다. **G04-F3-HOLD는 OPEN_S2**이고 정확 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 문서 검토·정확 tree QA·공개는 별도 게이트다.

## 문제와 유지 계약

기존 finalize/recover의 최종 SQLite transaction은 공유 connection 때문에 root mutex 안에서 실행됐다. 느린 COMMIT이 다른 녹음 writer를 막는 기전은 앞선 진단에서 확인했지만, 당시 CI 3.54초의 직접 원인이 I/O인지 선점인지는 확정하지 않았다. [G04 경우의 수](../testing/g04-unfinished-session-cases.md) §18의 시간 분리는 측정 oracle 정정이며 제품 경계 수리가 아니었다. U2는 관리 전용 connection·준비/게시 분리를 실제 제품 경로에 적용한다.

PER_BLOCK·synchronous FULL·원 ACK 의미·F3 동시 관리·원 단조 등록 deadline·authority receipt/삭제 우선 검사는 유지한다. seal FIFO만 root 범위 개정 U2-AM2로 `SEAL_CAPACITY` 4→5가 됐다(아래 예산 절). 그 밖의 queue 확대, 기본 BATCHED 전환, 내구성 완화, capture 수 제한은 하지 않는다. G15의 청크 seal root 축소와 이어지지만 writer seal/fsync와 예산 밖 저장 지연은 FIX5 저장 계층 한계로 남는다. G-P17b의 기본값 사용자 결정도 이 단위에서 대신하지 않는다.

## lane·grant·rank

신규 private `storage/_library_db.py`는 canonical DB identity에 결속한 `_WriteCoordinator`와 저장소별 `_DatabaseOwner`를 둔다. L은 기존 연결/호환 접근, M은 관리 쓰기, W는 capture 등록, R은 별도 readonly snapshot lane이다. cursor를 root 보유 구간 밖에서 materialize하고 RAM 검사는 짧은 root 구간에서 한다. root/registry/capture gate/일반 writer 작업 잠금을 보유한 채 native SQL이나 DB permit 대기를 숨기지 않는다. `_sql_outside`의 ROOT_SQL_REENTRY와 rank 검사를 우회하지 않는다.

D(DB write permit) → H(history lease) → K(commit 검증 lease) → C(connection loan)를 순서대로 얻고 역순으로 반환한다. publication의 S(session operation)와 삭제 phase를 포함한 전체 순서는 설계/시험 trace에 결속한다. 삭제 게시에서 S를 얻기 전 H/K/D/C를 정리하며 낮은 자원을 가진 채 D를 기다리지 않는다. capture는 하위 자원을 try-only로 얻고 실패하면 전부 반납한 뒤 **같은 token·ordinal·deadline**으로 대기한다. generic H가 full-audit 권위나 다른 capture 세션 권한을 만들지는 않는다.

arbiter는 요청 등록과 grant 선택을 같은 mutex에서 원자적으로 처리한다. pending capture가 있으면 새 관리/Job/Content 요청은 먼저 D를 얻지 못하며 capture 사이에는 FIFO를 쓴다. 실제 owner/run/capability/thread에 결속한 proof로 capture class 위조를 거부한다. arbiter mutex 안에서 SQL/callback을 실행하지 않는다. 우선 grant는 관리 starvation 부재나 미래 장치의 절대 지연 상한 증명이 아니다.

U2-AM3(`amendment-am3.json` 61f38e0b…)에 따라 유효·최신·fence 없는 capture index의 정상 append는 **append당 SQLite 연결0**을 유지한다. 이것은 G15 성능 계약이며 `tests/unit/test_seal_phases.py`는 byte 그대로다. 별도 readonly R은 session에 fence·불확실성이 있거나 권위가 유효하지 않을 때의 fallback으로만 쓴다. 같은 단계의 AM3P-01은 `_stage_intent`가 prepare I/O 전 예약과 게시 직전 실제 D 소유를 구별하도록 고쳤다. 실제 intent 게시 전에 D 예약이 빠져 있던 결함이다.

## 등록 deadline·예산

등록은 준비·D/H/K/C 획득·native BUSY 재시도·dispatch를 기존 단조 deadline 하나에 포함한다. retry마다 시간을 새로 주지 않는다. Library의 register 경계에서만 **permit-origin 만료**를 기존 SQLite BUSY code5 채널로 사상한다. 이것을 native SQLite BUSY가 발생한 관측이라고 쓰지 않는다. 실제 native 오류는 같은 객체/type/args/extended code를 보존하며, 닫힘·삭제·권위·취소를 BUSY로 접지 않는다. Job/Content 등 다른 공개 API에 새 private permit 예외를 유출하지 않는다.

FIX-R10은 GS02의 stale names 원인을 내부 재관측 신호(RetryWriteObservation)로 구분했다. 그러나 실제 stamp 경쟁을 건 공개 `register_chunk`에서 이 private 예외가 그대로 나오는 결정적 반례(FIX-R10-REG01, S2)가 남았다. root 판정에 따라 FIX-R11은 register의 stale names를 원 단일 deadline 안에서 실제로 재관측한다. 최종 COMMIT guard는 같은 native transaction을 유지한 채 read cut만 재관측하며 업무 transaction body를 다시 실행하지 않는다. 만료는 기존 `OperationalError("database is locked")`/code5/origin=permit이고 native BUSY 관측이라고 쓰지 않는다. 재관측 상한은 capture가 3회/10ms(fence 소유)다. register는 admission과 최종 guard 각각 read cut 2개로 4 cut, cut당 ≤3회/10ms, 전체 ≤12 names/40ms에 target R 최대4이며 모든 cut이 원 deadline을 추가 상한으로 쓴다. 이 값은 추가 optimistic 시도 budget이다. 이미 실행 중인 OS/native I/O를 자르는 hard realtime 상한이 아니다. 호출점45개는 `fix-r11/retry-call-audit.md`에 파일:행·caller·callee·처리별로 있다.

target 확인은 실제 readonly child loan과 새 read transaction으로 committed DB version·그 session의 삭제 행·해당 journal entry를 본다. 부모 M/W loan은 교체하지 않고 child 반환 때 정확한 객체로 복원한다. child는 `_active`·coordinator loan·close 실패 정리에 포함돼 Library.close가 실제로 기다린다. target proof는 provider·해당 entry·해당 RAM negative cut에 묶이며 다른 session의 stamp나 global epoch를 전체 권위로 쓰지 않는다. 새 positive receipt나 관리 권위를 만들지 않는다. BASE의 unidentified `.tmp-*` 게시 거부를 보존하려고 fallback에서 names-only negative hint를 1회 읽으며, 그 비용은 directory 크기에 의존한다.

관리 기여 예산은 **Δ≤1.5초**다. 이는 enqueue 당시 진행 중인 관리 D의 남은 기여분이고 전체 등록 시간 상한이 아니다. `E_max = Δ + Γ + s_own + r`, `Γ ≤ n_ahead × s_cap`, `F ≥ b + ceil(λ × E_max)`를 별도로 판정한다. s_cap은 선행 등록 한 건의 profile 서비스 값, Γ는 선행 서비스 누적합이다. 실제 Γ와 Γ_bound를 구분하고 FIFO 예산에는 선언한 Γ_bound를 쓴다. r에는 같은 capability의 seal 시작부터 등록 반환까지의 준비/dispatch/재시도가 포함된다.

실제 sealer당 미완료 등록은 하나이며 다른 활성 sealer 수로 n_ahead를 제한한다. 두 트랙을 sealer 두 개나 FIFO 병렬 등록 여러 개로 세지 않는다. 정상 hold 주입1.0초와 enqueue→선행 관리 D 반환의 **실제 측정 기여분**을 분리한다. Δ gate를 통과한 profile만 식에 선언값1.5를 사용한다. 초과분을 r로 옮기거나 clamp/표본 제거해 통과시키지 않는다.

FIFO 용량은 U2-AM2(`amendment-am2.json` bc49535c…, 2026-12-03T07:14Z)로 4→5가 됐다. 계기는 정확19 QA-R1의 전체 suite+coverage에서 I10이 r=0.542920초·E_max=2.063090초·F_required=5>4를 기록한 것이다(`build/g04-f3-hold-u2-qa/I10-profile-before-gate.json` f0529196…, pA R6-CAP01 `76c7bfca…`). 식·선언 Δ1.5초·r 무clamp·gate는 그대로다. 증분은 서비스당 대기 ChunkWriter 참조1, 마지막 block payload≤MAX_PCM_BLOCK_BYTES(16MiB), 파일 handle≤2의 설계 상한이며 RSS·OS handle peak 실측이 아니다. AM2 근거상 F5는 E_max≤3.0초까지 식을 만족한다. seal 경로 최적화는 하지 않았다.

아래는 이 컴퓨터의 작성자 관측이다. E_max는 선언한 Γ_bound/s_own/r과 같은 capability의 seal을 포함해 계산한 profile 값이다. FIX-R5 행은 AM2 이전 F4 당시 이력이다. FIX-R12~R15 보고에는 profile 수치가 없다. **유한 관측 최대는 미래 장치의 보장 상한이 아니다.**

| 실행/행 | 관측 Δ 최대(s) | E_max(s) | 필요 F / FIFO |
| --- | ---: | ---: | --- |
| FIX-R5 LF 신규89 I09 | 0.667342 | 1.834164 | 2 / 4 |
| FIX-R5 LF 신규89 I10 | 0.663448 | 1.852305 | 4 / 4 |
| FIX-R5 CRLF 회귀2338 I09 | 0.657366 | 1.853351 | 2 / 4 |
| FIX-R5 CRLF 회귀2338 I10 | 0.666506 | 1.843713 | 4 / 4 |
| FIX-R9-CONT 전체 CRLF I09 | 0.645093 | 1.874986 | 2 / 5 |
| FIX-R9-CONT 전체 CRLF I10 | 0.645997 | 1.876930 | 4 / 5 |
| FIX-R11 전체 CRLF I09 | 0.670789 | 1.853743 | 2 / 5 |
| FIX-R11 전체 CRLF I10 | 0.655788 | 1.868891 | 4 / 5 |

I11의 4초 barrier는 예산 밖 한계 실험이다. QUEUE_DROP·거부를 정직하게 기록하고 이미 수락한 payload/sequence 보존·drain 뒤 실제 ACK를 확인한다. 정상 profile·무손실 PASS로 세지 않는다. 더 느린 제품 profile은 예산을 다시 열며 queue/ACK/내구성을 자동 완화하지 않는다.

## 연결 수명·cleanup

Library/JobStore/ContentStore는 같은 canonical DB의 coordinator를 공유해도 **자기 connection pool·close**를 소유한다. owner는 L과 필요 lane을 관리하고 connection loan은 반환까지 추적한다. 새 연결은 FK, WAL 확인, version 검사, writable FULL을 유지한다. R은 `mode=ro`/query_only/timeout0이고 Library의 native wait와 원 등록 예산을 분리한다. Job/Content는 기존 native timeout도 보존한다. 이것은 공개 path inspector의 무쓰기 source cut 구현이 아니다.

FIX-R6(R6-CAP01, 제품 변경0 BLOCKED)이 정확19 QA-R1의 대량 실패를 분류했고, FIX-R6-CONT가 BASE 의미를 복원했다. `:memory:` JobStore는 native 연결1개를 유지하고 physical path coordinator를 만들지 않는다. Job의 초기 `_ensure_open`은 store lock 아래 검사하고, lock을 놓은 뒤 D를 기다리므로 rank를 바꾸지 않는다. 재조정 시계와 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. private `PRAGMA busy_timeout`은 원 legacy L 연결의 설정을 읽고 쓴다. 알려진 RAM health·오류 literal도 BASE로 복원했다. pB r5가 이 정정들을 독립 대조했다.

owner.close는 새 borrow를 막고 실제 활성 loan/reader 종료와 native close를 root 밖에서 확인한 뒤 refcount를 한 번 반납한다. 마지막 owner에서만 coordinator를 retire한다. Library.close 성공 뒤 살아 있는 Job owner를 함께 닫지 않는다. Library의 authority/OS owner lock 해제는 자신의 native close 성공 뒤다. close 오류가 있는데 소유권을 반환했다고 꾸미지 않는다.

U2P-R-02 정정의 `_closing_cursor`는 body의 원 primary를 bare raise로 보존하고 실제 cursor.close의 secondary는 안전한 type note로만 붙인다. primary 없는 close-only 실패는 원 객체를 전파한다. `_DatabaseOwner._scalar`, `_SQLAccess.materialize`, executemany, coordination durable check와 bootstrap permit 정리를 함께 감사했다. native fetch primary와 주입 close 오류를 구별한 손 반례·재확인은 별도 제품 검토 자료이며 문서 작성자가 재실행한 것이 아니다.

FIX-R2는 U2P-R-03의 **finally 판단에 ambient `sys.exception()`/`sys.exc_info()[1]`을 쓰던 여섯 지점**을 local primary로 고쳤다. 보호 body 전에 None을 두고 그 body의 except에서만 실제 객체를 저장한다. 바깥 except에서 이미 처리 중인 예외는 이 primary가 아니다. 그렇지 않으면 body 성공 뒤 cleanup-only 실패를 note로 삼켜 정상 반환하는 반례가 생긴다. outer-handled named subtrace17과 원 bootstrap 반례를 보존했고 pB r3에서 원01~03 CLOSED를 확인했다. pB r6도 src의 ambient `sys.exc_info`/`sys.exception` 호출0을 확인했다.

## 오류 채널·관측 cut 정정

FIX-R6-AM3의 정확22 전체 CRLF는 31328 중 31200 PASS/126 FAIL/2 skip이었다. root는 진단 묶음별로 다음을 판정했고 FIX-R7이 적용했다(fleet 2026-12-03T09:51Z).

- AM3-R01: 빠른 index 확인과 root 소유 continuation의 실제 OSError를 BASE `ValidationError("Cannot verify writer deletion intent")`로 거부한다. 파일 부재를 정상 부재로 승인하거나 불확실성을 positive로 바꾸지 않는다.
- AM3-R02: capture index의 stale/version을 관리 history receipt 수명과 분리했다. loose/private 쓰기 전에는 capture index만 stale로 만들고 실제 R fallback을 쓴다. 관리 authority를 전역 무효화하거나 임의 재발급하지 않는다.
- AM3-R03: `_live`와 Content fence가 off-root names 관측을 시작할 때 history version·authority epoch/stamp·receipt identity를 잡는다. 실패 뒤에도 같은 cut일 때만 기존 negative invalidation을 한다. 그 사이 게시된 새 receipt는 옛 관측이 취소하지 않는다.
- AM3-R05: 기존 AUTH08의 audit-read fault는 실제 `verify_deletion_history` 안에만 결속했다. health preflight의 실제 읽기 오류 뒤에는 DEFERRED/UNAVAILABLE·finalized=False이며 완료로 세지 않는다.
- AM3-R04/R06: 원 입력·기대로 재검증했다. UI 시험 수정·thread 강제 종료·ACK 위조는 없다.

R7-DEAD-01(`decision-r7-dead-01.json` ecf079c4…)은 U2 재구성으로 production 호출자가 없어진 private `Library._set_index`·`Library._indexed_journal`과 `_deletion_history`의 prefetched=None arm을 삭제했다. 남은 호출은 모두 observation을 공급한다. 공개 API·fixture·시험·분모·coverage exclude 변경은 없고, 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달은 따로 기록했다. FIX-R8의 R8P-01은 FINALIZED descriptor의 잘못된 항목에서 AttributeError가 새던 경로에 dict guard를 최소로 더했다.

## commit 불명·재조정과 진입 경계

COMMIT 결과 불명·commit 성공 뒤 RAM 게시 실패는 session fence를 남기고 원 호출을 성공으로 바꾸지 않는다. M 연결에 남았을 수 있는 미commit transaction을 근거로 상태를 읽지 않는다. 별도 R transaction이 committed session tuple과 FINALIZED event를 **같은 snapshot**에서 읽고, owner/instance/epoch·삭제·권위·fence stamp를 재검사한 뒤에만 재조정한다. closed가 된 경우는 closed 오류가 먼저다. 새 fence와 동시에 과거 fence를 지우지 않는다. 모호한 재시작 결과를 초기화/원본 부활로 처리하지 않는다.

U2S4-03은 이 재조정을 stop/control 입장 여러 곳에 일관되게 연결한 정정이다. 실제 health COMMIT 뒤 root try 실패로 fence가 생겼는데 stop이 `_live`를 먼저 읽어 실패하던 순서를 수정했다. RecordingService는 같은 run의 실제 source/consumer/sealer drain·ACK를 먼저 확인하고 공통 capture 재조정 경계로 들어간다. Library는 capture_control/scope/session operation/issued context의 최외곽 입장에서 같은 owner/run/권한·S·별도 R·동일 stamp 조건을 적용한 뒤 원 `_live`/admission을 다시 한다. active capture·bounded health/read/register·중첩 SQL/root 안에 새 blocking 재조정을 넣지 않았다. 가짜 ACK·새 deadline·원 오류 성공 변환은 없다.

FIX2-CONT-01의 `chunks()` 거부는 capture 입장 밖에서도 같은 target fence가 남는 반례였다. FIX-R3는 공개 target 진입에 공통 `_reconcile_entry_target`을 연결했다. root와 target S는 **try-only**, 실제 별도 R transaction은 root 밖에서 `busy_timeout=0`으로 읽고 공유1초 monotonic 예산을 쓴다. FIX-R3 당시 재시도는0이었다. root는 r6 판정(fleet 2026-12-03T20:07Z)에서 try-only 경합이 '미확정'이 아니라고 명확히 했다. 이에 따라 FIX-R12부터 비capture target 진입은 실제 root/S try 획득 실패에 한해 root 밖에서 1ms 간격·추가 최대1000회, 원 단일1초 안에서 재시도한다. 실제 R 오류·권위·동시 stamp 변경은 재시도로 바꾸지 않고 capture 기본은 원 단회다. 미확정/초과면 원 거부와 같은 stamp를 유지하며 동시 새 fence를 옛 snapshot으로 지우지 않는다. **1초는 단계별 예산 확인이며 blocking native I/O를 선점 취소하는 hard timeout이 아니다.**

root의 시험 계약 결정①은 P10/P13/P14의 후속 공개 조회를 “무조건 fence 거부”에서 **committed R 재조정 뒤 진행, 미확정이면 거부**로 바꿨다. 같은 실패 COMMIT의 원 primary를 성공으로 바꾸는 것은 아니다. 원 손 tuple/pending/event/media와 P14 restart 단언은 유지하고 P11은 read-error/closed의 부정 경로를 남긴다. 1초 초과·동시 stamp 교체 부정 subtrace도 결속했다. 이것을 단순 관측 적응이나 옛 기대 완전 불변이라고 부르지 않는다. 이 결정의 읽기 쪽 귀결은 아래 R13HAND01이 다시 정했다.

### 비capture 조회의 query-only proof

재확인 r6의 U2P-R-06(S2)은 원 GS02 harness를 3사본×8행으로 돌린 24회 중 1회에서 tick의 `chunks('rec')`가 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`로 거부된 반례다. FIX-R12는 실제 barrier로 하나의 충분 반례를 확인했다. 활성 녹음 중 health COMMIT 반환 뒤 peer root 경합이 fence(stamp1)를 남겼고, 진입 재조정이 drain된 controller ACK(False×3)를 요구해 R 조회 전에 거부했다. 별도 실제 readonly R transaction은 committed facts(version1, RECORDING/v1/g2, 삭제 행 없음)를 읽을 수 있었다. 이것을 pB 자연 발생 건의 내부 raise와 같다고 소급 확정하지는 않았다.

root R12-ACK01(`decision-r12-ack01.json` 460dd1b7…)은 읽기 증명과 제어·쓰기 재조정을 분리했다. 비capture 읽기 전용 공개 조회(get_session, chunks, 목록·page 읽기)는 fence가 걸린 target에서도 별도 readonly R committed snapshot의 query-only proof로 진행한다. drain ACK를 요구하지 않고 fence도 지우지 않는다. 반환값은 R committed snapshot이나 같은 cut에서 그것과 같다고 증명된 RAM에서만 오며, fenced target의 RAM-only 상태를 반환하지 않는다. 같은 owner/run/instance/epoch와 target 삭제를 검사하고, R 읽기 전후 stamp가 다르면 1초 안에서 재시도한 뒤 원 거부로 끝낸다. fence 해제와 모든 제어·쓰기·admission은 기존 엄격 규칙(같은 owner/run·실제 ACK·instance/epoch·삭제 우선·동일 stamp)을 유지한다. capture 경로와 GS02 계약은 바꾸지 않았다.

FIX-R13은 get_session/chunks/sessions_page와 이를 쓰는 list_sessions에 이 proof를 결속했다. 같은 readonly R transaction의 session/chunk/page·삭제 행에서 반환하고 page의 기존 history·cursor 계약을 지킨다. proof는 write/control API·nested SQL·capture·등록에 들어가지 않는다. 그 결과 기존 시험의 읽기 쪽 기대 5곳(L14, P10, P13, P14, D08)이 계약과 충돌했고, root R13HAND01(`decision-r13-hand01.json` 986ef0c0…)이 귀결을 승인했다.

1. query-only 읽기 뒤 fence stamp는 유지된다.
2. stamp0은 실제로 fence를 정리하는 엄격 제어/쓰기 재조정 뒤에만 요구한다.
3. 읽기는 stamp가 한 번 바뀐 뒤 새 stable R cut이면 성공한다. '옛 snapshot은 새 fence를 지우지 못한다'는 oracle은 엄격 진입에서 유지한다.
4. R12 경합 subtrace는 query-only와 엄격 진입 변형으로 나눈다.

FIX-R14가 이 기대를 적용했다. 제품 src 변경은 없고 입력·ID·분모와 엄격 제어/쓰기 기대는 그대로다.

### 전역 진입은 target 단위로 처리

root의 계약 결정②(ADAPT-REG-01)는 다른 target의 fence 때문에 상태 조회·권위 무효화/검증·전체 목록을 함께 거부하지 않는 것이다. FIX-R4는 `global_reconciliation: none|best_effort`를 호출점에 명시한다. purpose 문자열로 정책을 추론하지 않는다. FIX-R4 당시 총9함수·16지점(compatibility private 진입 포함)을 다음처럼 분류했다.

| 정책 | 함수와 지점 수 | 의미 |
| --- | --- | --- |
| none: 11 | deletion_history_status1, invalidate_deletion_history1, _verify_deletion_history_impl7, check_local_catalog1, check_management_history1 | target S/ACK 재조정을 전역 선행조건으로 삼지 않음. verify의 자체 committed 검증과 원 권위/오류 채널 유지 |
| best_effort: 5 | sessions_page1, pending_deletions2, _inventory1, private _transaction compatibility1 | 공유1초 예산·try-only root/S·별도 R로 선택적 target 재조정. 한 target repair 실패가 전체 목록을 거부하지 않음 |

FIX-R13 이후 sessions_page는 위 query-only proof로 읽고 엄격 재조정을 시도하지 않는다(FIX-R14 D08 관측 `query_page_repair_attempts == [0]`). FIX-R15 후보 source의 best_effort 호출은 pending_deletions2·_inventory1·private _transaction compatibility1이고 none 11지점은 그대로다.

best_effort는 optional repair의 Exception만 격리하고 BaseException을 삼키지 않는다. 실제 목록 SQL/journal 검증은 catch 밖에서 원 오류를 전파한다. 미재조정 target을 RAM tuple이나 빈 결과로 대체하지 않는다. durable state/version은 committed SQL에서 오며 기존 live/claim transient 표시는 durable 사실이 아니다. target이 정해진 진입의 strict 원칙과 `_live` 자체의 거부는 유지한다.

### 논리 fence와 native 부채의 분리

U2P-R-04(S1)는 별도 R이 target fence를 풀어도 M의 실패 rollback transaction이 남아, 다음 `create_session`이 committed 행 없이 성공을 반환한 독립 반례다. 실제 Connection의 native effect **전** COMMIT/rollback 오류를 명시 주입했고 같은 공개 BASE counterpart는 다음 쓰기를 거부했다. 실디스크 사고를 관측한 것은 아니다. 기존 P12는 실제 rollback 완료 **후** 오류 주입이므로 다른 cut이다.

FIX-R5는 `_Slot.native_debt`를 논리 target fence/과거 cleanup_errors와 구별한다. 새 M/W/L loan은 C와 slot을 소유한 뒤 **업무 SQL·caller 연결 전달 전** 실제 native transaction을 rollback하고 상태를 재확인한다. 실패하면 원 오류·부채를 유지해 거부하고, 정상 반환했어도 transaction 잔존이면 알려진 TRANSACTION_CLEANUP_PENDING을 기존 공개 채널로 매핑한다. 자동 연결 폐기/재개방은 도입하지 않았다. 실제 정리가 확인된 때만 새 BEGIN과 업무 SQL을 허용한다.

정상 중첩은 같은 loan·thread·현재 request token의 명시적인 `transaction_frame` 깊이로만 판정한다. Library/Loan.transaction과 Job/Content가 이 frame을 공유하고 constructor/legacy도 명시 connection/threadlocal 깊이를 쓴다. native `in_transaction`은 정리 필요성의 관측이지 중첩의 근거가 아니다. release는 cursor/rollback 오류를 원 primary note에 남기거나 cleanup-only 오류로 전파하면서 실제 loan/C/active 반환을 시도한다. 부채는 확인된 정리/close만 해소한다. R의 committed health/status 반환이나 논리 fence 해제를 native 청소 ACK로 세지 않는다. query-only proof도 fence와 부채를 정리하지 않는다. FIX-R11의 target 확인 child는 부모의 실제 transaction·tx_depth·native 부채를 유지한 채 committed 값만 읽는다.

pB r4는 원 독립 반례2행을 byte 그대로 새 source에서 실행해 정상/장애 후 새 create 모두 PASS로 확인했다. 추가6행은 Library M/Job L/Content L × rollback 예외/no-effect이며, loan body·업무 SQL0 거부와 원 오류/부채 유지·주입 해제 후 실제 정리/재사용을 확인했다. 이6행을 Job/Content 공개 callback 전체 검증으로 확대하지 않는다. 같은 loan/thread/token의 frame 깊이1→2→1→0과 다른 실제 thread/request의 거부, legacy 같은 connection 중첩·다른 connection 거부/종료 뒤 threadlocal 해제도 확인했다. 잘못된 root 보유 선행조건의 최초 frame 표본은 harness INVALID1(9 PASS/1 FAIL)로 보존했고, 선행조건을 바로잡은 단독1회 PASS를 원 실행10 PASS로 소급하지 않았다. pB r5·r6도 원 native-debt 반례2를 byte 그대로 재실행해 PASS를 확인했다.

## DDL·시험·남은 게이트

U2S4-02에서 생성자 DDL을 옮기며 생긴 공백 변화까지 복원했다. 기존 runtime6의 CREATE TABLE/INDEX/TRIGGER SQL literal multiset은 BASE와 **문자열 byte 동일**, 신규 primitive의 DDL 추가0이다. 의미상 같은 DDL이라는 주장으로 G09 FP/읽기 quota의 원 기대를 적응시키지 않았다.

경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이며 FIX-R6~R15에서 formal ID·분모를 바꾸지 않았다. 시험 파일은 U2-AM3의 관측 적응3(`test_blocked_reason_flow.py`·`test_publication_case_space.py`·`test_track_health.py`)과 U2-AM4의 close ACK 관측 적응1(`test_deletion_history_authority.py`)을 더해 12개다. 관측 지점만 바꿨고 입력·손 oracle·ID·분모는 그대로다. FIX-R6~R15에서 root가 채택한 손 기대 변경은 U2-AM2의 F 의존 손 값 재유도(free=5−qsize, I11 warm 조건), R8HAND01, R9HAND02와 R8/R9 새 coverage subtrace의 첫 오류 정정 사전 승인(변경 없는 BASE가 먼저 검사하는 경우, 입력 불변·BASE 행 인용, fleet 2026-12-03T13:47Z), R13HAND01이다. 그 이전의 계약 결정①·FIX3-OBS01 등은 §19 이력에 있다. 이력과 결과는 [경우의 수](../testing/g04-unfinished-session-cases.md) §19에 원 실패와 구분해 기록한다.

FIX-R15의 정확23 QA(tree `00665b74a1730fb762564b7a5bfff8226628ca0a`)는 정적3 PASS, 전체 31323 PASS/5 FAIL, coverage7 PASS(storage line95.71%·branch90.12%=1761/1954), offline wheel PASS였다. 5 FAIL(`test_device_policy_ui.py`의 G16-S-176..180)은 작성자 root가 BASE부터 있던 `senv` fixture의 감사 영수증 만료 결함으로 분류했다. 비작성자 검토(pA TEST-G16S-AUDIT-01-REVIEW-R1, 2026-12-22 배정)는 별도다. fixture가 창 타이머를 멈춰 5초 주기 감사가 돌지 않고, 초기화 때 만든 30초 영수증이 만료되면 Job 전이가 HISTORY_UNAVAILABLE로 거부된다. 의존 단위 TEST-G16S-AUDIT-01이 그 시험1파일과 사례 문서1파일을 고치며, 정책·Job 동작·입력·ID·분모는 바꾸지 않는다. U2 23과 그 단위 2파일을 합친 정확25 QA 결과는 [정확25 QA 결과 대기]다.

관찰 U2P-PERF-01: 모듈 단독 cProfile(S 180 case, 수정 시험)에서 BASE 11.8초, U2 34.9초였다. 최대 항목은 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인)로 30,424회·누적16.3초다. 정확성 결함으로 분류하지 않았다. lane 진입마다 DB 동일성을 다시 확인하는 비용을 제품 수준에서 받아들일지는 비작성자 검토와 PM이 판단할 항목이며, r7의 의견은 [r7 판정 대기]다.

U2OBS17의 회귀 선택36 FAIL은 순수 BASE 동일 node/위치/E 문구 실패이며 공개 CI 순서 통과와 별도로 남긴다. 원인 해소·이번 U2 CI 통과를 주장하지 않는다. 별도 S3 후속 `TEST-CODEC-ORDER-S3`는 책임 root·기한 v1 release candidate 전으로 제안한 상태를 유지한다.

독립 판정은 r1 S2 원01/02 → r2 원01/02 CLOSED·새03 S2 → r3 원01~03 CLOSED·새04 S1 → r4 `e8a49128…` RECHECKED_ACCEPTABLE OPEN0/새04 CLOSED → r5 `5fbec379…` CHANGES_REQUESTED(원01~04 CLOSED 유지, FIX-R6~R9·AM2~AM4·R7-DEAD-01 독립 대조, 새05 S2: GS02 현재 후보 재현) → r6 `381ee677…` CHANGES_REQUESTED(05의 writer 중단 원인 정정 확인, REG01 상한·child·permit 확인, 새06 S2: GS02 tick 조회 거부) → r7 [r7 판정 대기] 순이다. 원 변이 r1 K7/MASKED2/정책1, r2 K3/정책1, r3 K3/MASKED2/INVALID1, r4 K4, r5 K6, r6 K4/MASKED1은 각각 당시 source 결과이며 합산하지 않는다. r6의 M04(외부 register permit adapter 교체)는 내부 adapter가 먼저 정규화해 MASKED로 보존했다. 문서 r3을 포함한 정확 공개 tree의 full/coverage7/wheel·실제3.11·새 같은 SHA CI·실장비·음성·모델·vault·전원 장애 검증은 이 문서 작성 시점 NOT RUN이다.
