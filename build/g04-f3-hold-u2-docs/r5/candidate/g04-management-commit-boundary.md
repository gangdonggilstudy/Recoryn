# G04 관리 commit 경계 — HOLD U2

이 문서는 U2의 관리 commit 경계를 설명한다. 공개 범위는 정확25파일 = runtime7 + 시험14 + 문서4다(`fix-r22/spec-exact25-r22.json` e0fd033c…). 시험14는 FIX-R5의 8에 root 범위 개정 U2-AM3의 관측 적응3, U2-AM4의 관측 적응1, root 결정 R20 `3_split`의 `tests/property/test_pending_deletion_case_space.py`(depth-4 분할), R21 `T1`의 `tests/integration/test_append_durability_crash.py`를 더한 수다. 작성자 gate tree는 FIX-R17부터 main `ddbb909` 위에 만들었고, 공개 때 root가 그때의 main HEAD 위에 같은 25파일을 다시 얹는다. root는 25파일이 `ddbb909` 이후 main과 공개 대기 사슬의 어느 변경과도 겹치지 않음을 확인했다(2026-12-23T08:18:08Z). 이 판(r5)의 사실 기준은 그 시점 main `8e4e533`이다. FIX-R15까지의 U2 실행 증거(QA tree, 전체 실행 등)는 `cf1e561` 기준 그대로다.

재확인을 받은 마지막 작성자 제출은 FIX-R22(pA, `fix-r22/report.md` 6ee51542…, 제품 변경0, 시험2·safety 문서)다. 비작성자 재확인 r12(pB, `recheck-r12.md` 1889e999…)가 이를 ACCEPTABLE(조건부) OPEN0으로 판정했다. 조건은 U2P-R-12(S2 성능, 공개 차단)다. r12는 root가 통지한 R20 gate `101b1ea`의 원격 CI success3을 근거로 U2P-R-12를 조건부 CLOSED로 두었고, R22 gate `9135500`의 core3.11이 실패하거나 시간 한도로 취소되면 HOLD로 되돌린다고 적었다. 그 뒤 R22 gate의 core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. root는 U2를 HOLD로 되돌렸다(root 기록 2026-12-23T09:06:27Z). 다음 순서는 root 하위 에이전트의 독립 진단 → pA FIX-R23 초안 → root 결정이고, 결과는 [FIX-R23 결과 대기]다. FIX-R16~R22, r8~r12, gate CI의 경과는 아래 'FIX-R16~R22' 절에 있다.

작성은 단계①~④·FIX-R1~R13·FIX-R16~R22가 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB r1~r6(D04 당시 Codex 세션)과 r7~r12(D06에 따라 같은 pane의 다른 Claude 세션)다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 문서 초안은 p9(final은 같은 pane의 이전 Codex 세션, r3~r5는 D06 새 Claude 세션)·검토 p8, 통합·판정은 root다. final 단계의 문서 1단계(`04362291…`, 조립 전 후보3·행 조각·메시지)와 2단계(`e6daf44a…`, 최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z) ACCEPTABLE OPEN0은 그 판에 한정하며 이 판의 검토를 대신하지 않는다. root가 FIX-R5 후보15를 제품 후보로 인수한 뒤 정확19 QA-R1에서 전체 suite·coverage가 실패해 FIX-R6~R22가 이어졌다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). **G04-F3-HOLD는 OPEN_S2**이고 공개 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 문서 검토·공개 tree CI·공개는 별도 게이트다.

## 문제와 유지 계약

기존 finalize/recover의 최종 SQLite transaction은 공유 connection 때문에 root mutex 안에서 실행됐다. 느린 COMMIT이 다른 녹음 writer를 막는 기전은 앞선 진단에서 확인했지만, 당시 CI 3.54초의 직접 원인이 I/O인지 선점인지는 확정하지 않았다. [G04 경우의 수](../testing/g04-unfinished-session-cases.md) §18의 시간 분리는 측정 oracle 정정이며 제품 경계 수리가 아니었다. U2는 관리 전용 connection·준비/게시 분리를 실제 제품 경로에 적용한다.

PER_BLOCK·synchronous FULL·원 ACK 의미·F3 동시 관리·원 단조 등록 deadline·authority receipt/삭제 우선 검사는 유지한다. seal FIFO만 root 범위 개정 U2-AM2로 `SEAL_CAPACITY` 4→5가 됐다(아래 예산 절). 그 밖의 queue 확대, 기본 BATCHED 전환, 내구성 완화, capture 수 제한은 하지 않는다. G15의 청크 seal root 축소와 이어지지만 writer seal/fsync와 예산 밖 저장 지연은 FIX5 저장 계층 한계로 남는다. G-P17b의 기본값 사용자 결정도 이 단위에서 대신하지 않는다.

## lane·grant·rank

신규 private `storage/_library_db.py`는 canonical DB identity에 결속한 `_WriteCoordinator`와 저장소별 `_DatabaseOwner`를 둔다. L은 기존 연결/호환 접근, M은 관리 쓰기, W는 capture 등록, R은 별도 readonly snapshot lane이다. cursor를 root 보유 구간 밖에서 materialize하고 RAM 검사는 짧은 root 구간에서 한다. root/registry/capture gate/일반 writer 작업 잠금을 보유한 채 native SQL이나 DB permit 대기를 숨기지 않는다. `_sql_outside`의 ROOT_SQL_REENTRY와 rank 검사를 우회하지 않는다.

D(DB write permit) → H(history lease) → K(commit 검증 lease) → C(connection loan)를 순서대로 얻고 역순으로 반환한다. publication의 S(session operation)와 삭제 phase를 포함한 전체 순서는 설계/시험 trace에 결속한다. 삭제 게시에서 S를 얻기 전 H/K/D/C를 정리하며 낮은 자원을 가진 채 D를 기다리지 않는다. capture는 하위 자원을 try-only로 얻고 실패하면 전부 반납한 뒤 **같은 token·ordinal·deadline**으로 대기한다. generic H가 full-audit 권위나 다른 capture 세션 권한을 만들지는 않는다.

arbiter는 요청 등록과 grant 선택을 같은 mutex에서 원자적으로 처리한다. pending capture가 있으면 새 관리/Job/Content 요청은 먼저 D를 얻지 못하며 capture 사이에는 FIFO를 쓴다. 실제 owner/run/capability/thread에 결속한 proof로 capture class 위조를 거부한다. arbiter mutex 안에서 SQL/callback을 실행하지 않는다. 우선 grant는 관리 starvation 부재나 미래 장치의 절대 지연 상한 증명이 아니다.

U2-AM3(`amendment-am3.json` 61f38e0b…)에 따라 유효·최신·fence 없는 capture index의 정상 append는 **append당 SQLite 연결0**을 유지한다. 이것은 G15 성능 계약이며 `tests/unit/test_seal_phases.py`는 byte 그대로다. 별도 readonly R은 session에 fence·불확실성이 있거나 권위가 유효하지 않을 때의 fallback으로만 쓴다. 같은 단계(FIX-R6-AM3)의 AM3P-01은 `_stage_intent`가 prepare I/O 전 예약과 게시 직전 실제 D 소유를 구별하도록 고쳤다. 실제 intent 게시 전에 D 예약이 빠져 있던 결함이다(pB r5 대조).

## 등록 deadline·예산

등록은 준비·D/H/K/C 획득·native BUSY 재시도·dispatch를 기존 단조 deadline 하나에 포함한다. retry마다 시간을 새로 주지 않는다. Library의 register 경계에서만 **permit-origin 만료**를 기존 SQLite BUSY code5 채널로 사상한다. 이것을 native SQLite BUSY가 발생한 관측이라고 쓰지 않는다. 실제 native 오류는 같은 객체/type/args/extended code를 보존하며, 닫힘·삭제·권위·취소를 BUSY로 접지 않는다. Job/Content 등 다른 공개 API에 새 private permit 예외를 유출하지 않는다.

FIX-R10은 GS02의 stale names 원인을 내부 재관측 신호(RetryWriteObservation)로 구분했다. 그러나 실제 stamp 경쟁을 건 공개 `register_chunk`에서 이 private 예외가 그대로 나오는 결정적 반례(FIX-R10-REG01, S2)가 남았다. root 판정에 따라 FIX-R11은 register의 stale names를 원 단일 deadline 안에서 실제로 재관측한다. 최종 COMMIT guard는 같은 native transaction을 유지한 채 read cut만 재관측하며 업무 transaction body를 다시 실행하지 않는다. 만료는 기존 `OperationalError("database is locked")`/code5/origin=permit이고 native BUSY 관측이라고 쓰지 않는다. 재관측 상한은 capture가 3회/10ms(fence 소유)다. register는 admission과 최종 guard 각각 read cut 2개로 4 cut, cut당 ≤3회/10ms, 전체 ≤12 names/40ms에 target R 최대4이며 모든 cut이 원 deadline을 추가 상한으로 쓴다. 이 값은 추가 optimistic 시도 budget이다. 이미 실행 중인 OS/native I/O를 자르는 hard realtime 상한이 아니다. 호출점45개는 `fix-r11/retry-call-audit.md`에 파일:행·caller·callee·처리별로 있다.

target 확인은 실제 readonly child loan과 새 read transaction으로 committed DB version·그 session의 삭제 행·해당 journal entry를 본다. 부모 M/W loan은 교체하지 않고 child 반환 때 정확한 객체로 복원한다. child는 `_active`·coordinator loan·close 실패 정리에 포함돼 Library.close가 실제로 기다린다. target proof는 provider·해당 entry·해당 RAM negative cut에 묶이며 다른 session의 stamp나 global epoch를 전체 권위로 쓰지 않는다. 새 positive receipt나 관리 권위를 만들지 않는다. BASE의 unidentified `.tmp-*` 게시 거부를 보존하려고 fallback에서 names-only negative hint를 1회 읽으며, 그 비용은 directory 크기에 의존한다.

관리 기여 예산은 **Δ≤1.5초**다. 이는 enqueue 당시 진행 중인 관리 D의 남은 기여분이고 전체 등록 시간 상한이 아니다. `E_max = Δ + Γ + s_own + r`, `Γ ≤ n_ahead × s_cap`, `F ≥ b + ceil(λ × E_max)`를 별도로 판정한다. s_cap은 선행 등록 한 건의 profile 서비스 값, Γ는 선행 서비스 누적합이다. 실제 Γ와 Γ_bound를 구분하고 FIFO 예산에는 선언한 Γ_bound를 쓴다. r에는 같은 capability의 seal 시작부터 등록 반환까지의 준비/dispatch/재시도가 포함된다.

실제 sealer당 미완료 등록은 하나이며 다른 활성 sealer 수로 n_ahead를 제한한다. 두 트랙을 sealer 두 개나 FIFO 병렬 등록 여러 개로 세지 않는다. 정상 hold 주입1.0초와 enqueue→선행 관리 D 반환의 **실제 측정 기여분**을 분리한다. Δ gate를 통과한 profile만 식에 선언값1.5를 사용한다. 초과분을 r로 옮기거나 clamp/표본 제거해 통과시키지 않는다.

FIFO 용량은 U2-AM2(`amendment-am2.json` bc49535c…, 2026-12-03T07:14Z)로 4→5가 됐다. 계기는 정확19 QA-R1의 전체 suite+coverage에서 I10이 r=0.542920초·E_max=2.063090초·F_required=5>4를 기록한 것이다(`build/g04-f3-hold-u2-qa/I10-profile-before-gate.json` f0529196…, pA R6-CAP01 `76c7bfca…`). 식·선언 Δ1.5초·r 무clamp·gate는 그대로다. 증분은 서비스당 대기 ChunkWriter 참조1, 마지막 block payload≤MAX_PCM_BLOCK_BYTES(16MiB), 파일 handle≤2의 설계 상한이며 RSS·OS handle peak 실측이 아니다. AM2 근거상 F5는 E_max≤3.0초까지 식을 만족한다. seal 경로 최적화는 하지 않았다.

아래는 이 컴퓨터의 작성자 관측이다. E_max는 선언한 Γ_bound/s_own/r과 같은 capability의 seal을 포함해 계산한 profile 값이다. 표의 선택 기준은 두 가지다. FIX-R5 행은 AM2 이전 F4 당시의 신규89·회귀 실행 이력이다(final과 같은 6행). 나머지는 AM2 이후 작성자 보고에 수치가 있는 **전체 CRLF suite 실행 전부**(FIX-R6-AM3, R7, R9-CONT, R10, R11)다. 신규89만 돌린 실행 행과 FIX-R8·R9(전체 미실행)는 넣지 않았다. QA-R1 I10의 2.063090초는 위 AM2 문단에 따로 적었다. FIX-R12~R22 보고에는 이 형식(Δ·E_max·F)의 전체 CRLF suite profile 수치가 없다(FIX-R16의 isolation I10 강제 순서 변경은 아래 FIX-R16~R22 절). **유한 관측 최대는 미래 장치의 보장 상한이 아니다.**

| 실행/행 | 관측 Δ 최대(s) | E_max(s) | 필요 F / FIFO |
| --- | ---: | ---: | --- |
| FIX-R5 LF 신규89 I09 | 0.667342 | 1.834164 | 2 / 4 |
| FIX-R5 LF 신규89 I10 | 0.663448 | 1.852305 | 4 / 4 |
| FIX-R5 CRLF 신규89 I09 | 0.667534 | 1.838566 | 2 / 4 |
| FIX-R5 CRLF 신규89 I10 | 0.663662 | 1.847930 | 4 / 4 |
| FIX-R5 CRLF 회귀2338 I09 | 0.657366 | 1.853351 | 2 / 4 |
| FIX-R5 CRLF 회귀2338 I10 | 0.666506 | 1.843713 | 4 / 4 |
| FIX-R6-AM3 전체 CRLF I09 | 0.649891 | 1.872087 | 2 / 5 |
| FIX-R6-AM3 전체 CRLF I10 | 0.630686 | 1.894846 | 4 / 5 |
| FIX-R7 전체 CRLF I09 | 0.553086 | 1.966550 | 2 / 5 |
| FIX-R7 전체 CRLF I10 | 0.657738 | 1.868327 | 4 / 5 |
| FIX-R9-CONT 전체 CRLF I09 | 0.645093 | 1.874986 | 2 / 5 |
| FIX-R9-CONT 전체 CRLF I10 | 0.645997 | 1.876930 | 4 / 5 |
| FIX-R10 전체 CRLF I09 | 0.664116 | 1.861654 | 2 / 5 |
| FIX-R10 전체 CRLF I10 | 0.646595 | 1.874828 | 4 / 5 |
| FIX-R11 전체 CRLF I09 | 0.670789 | 1.853743 | 2 / 5 |
| FIX-R11 전체 CRLF I10 | 0.655788 | 1.868891 | 4 / 5 |

I11의 4초 barrier는 예산 밖 한계 실험이다. QUEUE_DROP·거부를 정직하게 기록하고 이미 수락한 payload/sequence 보존·drain 뒤 실제 ACK를 확인한다. 정상 profile·무손실 PASS로 세지 않는다. 더 느린 제품 profile은 예산을 다시 열며 queue/ACK/내구성을 자동 완화하지 않는다.

## 연결 수명·cleanup

Library/JobStore/ContentStore는 같은 canonical DB의 coordinator를 공유해도 **자기 connection pool·close**를 소유한다. owner는 L과 필요 lane을 관리하고 connection loan은 반환까지 추적한다. 새 연결은 FK, WAL 확인, version 검사, writable FULL을 유지한다. R은 `mode=ro`/query_only/timeout0이고 Library의 native wait와 원 등록 예산을 분리한다. Job/Content는 기존 native timeout도 보존한다. 이것은 공개 path inspector의 무쓰기 source cut 구현이 아니다.

FIX-R6(R6-CAP01, 제품 변경0 BLOCKED)이 정확19 QA-R1의 대량 실패를 분류했고, FIX-R6-CONT가 BASE 의미를 복원했다. `:memory:` JobStore는 native 연결1개를 유지하고 physical path coordinator를 만들지 않는다. Job의 초기 `_ensure_open`은 store lock 아래 검사하고, lock을 놓은 뒤 D를 기다리므로 rank를 바꾸지 않는다. 재조정 시계와 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. private `PRAGMA busy_timeout`은 원 legacy L 연결의 설정을 읽고 쓴다. 알려진 RAM health·오류 literal도 BASE로 복원했다. pB r5는 이 가운데 `:memory:` 수명과 시계·Job lock을 독립 대조했다. busy_timeout과 RAM health·오류 literal 복원은 r5 대조 표에 없으며 작성자 보고(`fix-r6-am3/prior-submission/report.md`)에만 근거한다.

owner.close는 새 borrow를 막고 실제 활성 loan/reader 종료와 native close를 root 밖에서 확인한 뒤 refcount를 한 번 반납한다. 마지막 owner에서만 coordinator를 retire한다. Library.close 성공 뒤 살아 있는 Job owner를 함께 닫지 않는다. Library의 authority/OS owner lock 해제는 자신의 native close 성공 뒤다. close 오류가 있는데 소유권을 반환했다고 꾸미지 않는다.

U2P-R-02 정정의 `_closing_cursor`는 body의 원 primary를 bare raise로 보존하고 실제 cursor.close의 secondary는 안전한 type note로만 붙인다. primary 없는 close-only 실패는 원 객체를 전파한다. `_DatabaseOwner._scalar`, `_SQLAccess.materialize`, executemany, coordination durable check와 bootstrap permit 정리를 함께 감사했다. native fetch primary와 주입 close 오류를 구별한 손 반례·재확인은 별도 제품 검토 자료이며 문서 작성자가 재실행한 것이 아니다.

FIX-R2는 U2P-R-03의 **finally 판단에 ambient `sys.exception()`/`sys.exc_info()[1]`을 쓰던 여섯 지점**을 local primary로 고쳤다. 보호 body 전에 None을 두고 그 body의 except에서만 실제 객체를 저장한다. 바깥 except에서 이미 처리 중인 예외는 이 primary가 아니다. 그렇지 않으면 body 성공 뒤 cleanup-only 실패를 note로 삼켜 정상 반환하는 반례가 생긴다. outer-handled named subtrace17과 원 bootstrap 반례를 보존했고 pB r3에서 원01~03 CLOSED를 확인했다. pB r6도 src의 ambient `sys.exc_info`/`sys.exception` 호출0을 확인했다.

## 오류 채널·관측 cut 정정

FIX-R6-AM3의 정확22 전체 CRLF는 31328 중 31200 PASS/126 FAIL/2 skip이었다. root는 진단 묶음별로 다음을 판정했고 FIX-R7이 적용했다(fleet 2026-12-03T09:51Z).

- AM3-R01: 빠른 index 확인과 root 소유 continuation의 실제 OSError를 BASE `ValidationError("Cannot verify writer deletion intent")`로 거부한다. 파일 부재를 정상 부재로 승인하거나 불확실성을 positive로 바꾸지 않는다.
- AM3-R02: capture index의 stale/version을 관리 history receipt 수명과 분리했다. loose/private 쓰기 전에는 capture index만 stale로 만들고 실제 R fallback을 쓴다. 관리 authority를 전역 무효화하거나 임의 재발급하지 않는다.
- AM3-R03: `_live`와 Content fence가 off-root names 관측을 시작할 때 history version·authority epoch/stamp·receipt identity를 잡는다. 실패 뒤에도 같은 cut일 때만 기존 negative invalidation을 한다. 그 사이 게시된 새 receipt는 옛 관측이 취소하지 않는다.
- AM3-R05: 기존 AUTH08의 audit-read fault는 실제 `verify_deletion_history` 안에만 결속했다. health preflight의 실제 읽기 오류 뒤에는 DEFERRED/UNAVAILABLE·finalized=False이며 완료로 세지 않는다.
- AM3-R04/R06: 원 입력·기대로 재검증했다. UI 시험 수정·thread 강제 종료·ACK 위조는 없다. R06은 FIX-R7에서 통과했지만 R04 잔여 2건(START census 행)은 FIX-R7에서도 FAIL이었다(R7-THREAD-01, `fix-r7/remaining-findings.md`). FIX-R8이 그 thread가 GS11-X-UI 시험의 비동기 close에서 생긴다는 것을 찾았고, U2-AM4(R8SCOPE01)의 close ACK 관측 적응으로 해소됐다.

R7-DEAD-01(`decision-r7-dead-01.json` ecf079c4…)은 U2 재구성으로 production 호출자가 없어진 private `Library._set_index`·`Library._indexed_journal`과 `_deletion_history`의 prefetched=None arm의 삭제를 채택한 root 결정이고, 실제 삭제는 FIX-R8이 적용했다. 남은 호출은 모두 observation을 공급한다. 공개 API·fixture·시험·분모·coverage exclude 변경은 없고, 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달은 따로 기록했다. FIX-R8의 R8P-01은 FINALIZED descriptor의 잘못된 항목에서 AttributeError가 새던 경로에 dict guard를 최소로 더했다.

## commit 불명·재조정과 진입 경계

COMMIT 결과 불명·commit 성공 뒤 RAM 게시 실패는 session fence를 남기고 원 호출을 성공으로 바꾸지 않는다. M 연결에 남았을 수 있는 미commit transaction을 근거로 상태를 읽지 않는다. 별도 R transaction이 committed session tuple과 FINALIZED event를 **같은 snapshot**에서 읽고, owner/instance/epoch·삭제·권위·fence stamp를 재검사한 뒤에만 재조정한다. closed가 된 경우는 closed 오류가 먼저다. 새 fence와 동시에 과거 fence를 지우지 않는다. 모호한 재시작 결과를 초기화/원본 부활로 처리하지 않는다.

U2S4-03은 이 재조정을 stop/control 입장 여러 곳에 일관되게 연결한 정정이다. 실제 health COMMIT 뒤 root try 실패로 fence가 생겼는데 stop이 `_live`를 먼저 읽어 실패하던 순서를 수정했다. RecordingService는 같은 run의 실제 source/consumer/sealer drain·ACK를 먼저 확인하고 공통 capture 재조정 경계로 들어간다. Library는 capture_control/scope/session operation/issued context의 최외곽 입장에서 같은 owner/run/권한·S·별도 R·동일 stamp 조건을 적용한 뒤 원 `_live`/admission을 다시 한다. active capture·bounded health/read/register·중첩 SQL/root 안에 새 blocking 재조정을 넣지 않았다. 가짜 ACK·새 deadline·원 오류 성공 변환은 없다.

FIX2-CONT-01의 `chunks()` 거부는 capture 입장 밖에서도 같은 target fence가 남는 반례였다. FIX-R3는 공개 target 진입에 공통 `_reconcile_entry_target`을 연결했다. root와 target S는 **try-only**, 실제 별도 R transaction은 root 밖에서 `busy_timeout=0`으로 읽고 공유1초 monotonic 예산을 쓴다. FIX-R3 당시 재시도는0이었다. root는 r6 판정(fleet 2026-12-03T20:07Z)에서 try-only 경합이 '미확정'이 아니라고 명확히 했다. 이에 따라 FIX-R12부터 비capture target 진입은 실제 root/S try 획득 실패에 한해 root 밖에서 1ms 간격·추가 최대1000회, 원 단일1초 안에서 재시도한다. 실제 R 오류·권위·동시 stamp 변경은 재시도로 바꾸지 않고 capture 기본은 원 단회다. 미확정/초과면 원 거부와 같은 stamp를 유지하며 동시 새 fence를 옛 snapshot으로 지우지 않는다. **1초는 단계별 예산 확인이며 blocking native I/O를 선점 취소하는 hard timeout이 아니다.**

root의 시험 계약 결정①은 P10/P13/P14의 후속 공개 조회를 “무조건 fence 거부”에서 **committed R 재조정 뒤 진행, 미확정이면 거부**로 바꿨다. 같은 실패 COMMIT의 원 primary를 성공으로 바꾸는 것은 아니다. 원 손 tuple/pending/event/media와 P14 restart 단언은 유지하고 P11은 read-error/closed의 부정 경로를 남긴다. 1초 초과·동시 stamp 교체 부정 subtrace도 결속했다. 이것을 단순 관측 적응이나 옛 기대 완전 불변이라고 부르지 않는다. 이 결정의 읽기 쪽 귀결은 아래 R13HAND01이 다시 정했다.

### 비capture 조회의 query-only proof

재확인 r6의 U2P-R-06(S2)은 원 GS02 harness를 3사본×8행으로 돌린 24회 중 1회에서 tick의 `chunks('rec')`가 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`로 거부된 반례다. FIX-R12는 실제 barrier로 하나의 충분 반례를 확인했다. 활성 녹음 중 health COMMIT 반환 뒤 peer root 경합이 fence(stamp1)를 남겼고, 진입 재조정이 drain된 controller ACK(False×3)를 요구해 R 조회 전에 거부했다. 별도 실제 readonly R transaction은 committed facts(version1, RECORDING/v1/g2, 삭제 행 없음)를 읽을 수 있었다. 이것을 pB 자연 발생 건의 내부 raise와 같다고 소급 확정하지는 않았다.

root R12-ACK01(`decision-r12-ack01.json` 460dd1b7…)은 읽기 증명과 제어·쓰기 재조정을 분리했다. 비capture 읽기 전용 공개 조회(get_session, chunks, 목록·page 읽기)는 fence가 걸린 target에서도 별도 readonly R committed snapshot의 query-only proof로 진행한다. drain ACK를 요구하지 않고 fence도 지우지 않는다. 반환값은 R committed snapshot이나 같은 cut에서 그것과 같다고 증명된 RAM에서만 오며, fenced target의 RAM-only 상태를 반환하지 않는다. 같은 owner/run/instance/epoch와 target 삭제를 검사하고, R 읽기 전후 stamp가 다르면 1초 안에서 재시도한 뒤 원 거부로 끝낸다. fence 해제와 모든 제어·쓰기·admission은 기존 엄격 규칙(같은 owner/run·실제 ACK·instance/epoch·삭제 우선·동일 stamp)을 유지한다. R12-ACK01은 capture 경로와 GS02 계약을 바꾸지 않는 것을 조건으로 했다(결정 conditions "Capture paths unchanged", "GS02 contract stays").

r7은 이 조건에 대해 다음을 판정했다. U2P-R-06은 원 GS02 harness 3사본 24행이 모두 PASS해 CLOSED(재확인)다. 그러나 U2P-R-07(S2)이 새로 열렸다. R15에서는 `_sql_section(query_only=True)`가 capture scope와 무관하게 진입 재조정을 건너뛰고, `_query_only_eligible()`은 capture scope에서 proof를 막는다. 그래서 capture scope 안의 최상위 get_session·chunks가 proof도 재조정도 없이 fence에 거부된다. 같은 probe에서 R11 library는 성공했다(`recover_session(capture_control=…)` 포함). r7은 이것이 "Capture paths unchanged"와 어긋난다고 보았다. 원본 손실은 없고 fail-closed 거부·복구 지연으로 나타나며, 전제 조건이 좁아 자연 발생 재현은 관측하지 못했다. root는 이를 수락해 R16에서 재조정 생략 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁히기로 했다. capture scope 안에서는 R11의 원 단회 capture 재조정을 유지하고, 그 조건을 되돌린 변이가 실패해야 한다. FIX-R16이 그 조건을 적용했다. r8은 r7 capture probe를 byte 그대로 R16에서 돌려 3/3 PASS(LF·CRLF, R15는 0/3)를 확인했고, capture에서도 경합 재시도하는 독립 변이(r7 M05와 같은 의미)를 L21이 잡아 U2P-R-07을 CLOSED로 판정했다(`recheck-r8.md` 2b84d217… :23·:40~41).

r7은 그 밖에 S3 셋을 열었다. U2P-R-08: 일반 조회가 거부된 직후 fence가 지워지면 두 번째 proof가 None이 되어, committed이고 fence도 없는 상태에서 원 거부를 다시 던진다(R11 대비 회귀는 아님). root는 같은 1초 예산 안에서 일반 읽기를 한 번 더 하도록 정했다. U2P-R-09: 같은 committed 상태에서 fence 유무에 따라 공개 오류 literal이 두 곳(`user_version=2`, 손상 deletion status) 다르다. root는 proof의 공개 오류를 fence 없는 일반 경로 literal로 정규화하고, R15 손 oracle #8·#10의 기대를 fence 없는 Library와의 차등 비교로 정하도록 했다. U2P-R-10은 아래 시험 절에 있다.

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

정상 중첩은 같은 loan·thread·현재 request token의 명시적인 `transaction_frame` 깊이로만 판정한다. Library/Loan.transaction과 Job/Content가 이 frame을 공유하고 constructor/legacy도 명시 connection/threadlocal 깊이를 쓴다. native `in_transaction`은 정리 필요성의 관측이지 중첩의 근거가 아니다. release는 cursor/rollback 오류를 원 primary note에 남기거나 cleanup-only 오류로 전파하면서 실제 loan/C/active 반환을 시도한다. 부채는 확인된 정리/close만 해소한다. R의 committed health/status 반환이나 논리 fence 해제를 native 청소 ACK로 세지 않는다. L14 repair/refuse/control/nested 네 subtrace의 작성자 통과는 pB의 최종 S1 재확인과 구분한다. query-only proof는 fence를 지우지 않는다(R12-ACK01 "WITHOUT clearing the fence"). FIX-R11의 target 확인 child는 부모의 실제 transaction·tx_depth·native 부채를 유지한 채 committed 값만 읽는다.

pB r4는 원 독립 반례2행을 byte 그대로 새 source에서 실행해 정상/장애 후 새 create 모두 PASS로 확인했다. 추가6행은 Library M/Job L/Content L × rollback 예외/no-effect이며, loan body·업무 SQL0 거부와 원 오류/부채 유지·주입 해제 후 실제 정리/재사용을 확인했다. 이6행을 Job/Content 공개 callback 전체 검증으로 확대하지 않는다. 같은 loan/thread/token의 frame 깊이1→2→1→0과 다른 실제 thread/request의 거부, legacy 같은 connection 중첩·다른 connection 거부/종료 뒤 threadlocal 해제도 확인했다. 잘못된 root 보유 선행조건의 최초 frame 표본은 harness INVALID1(9 PASS/1 FAIL)로 보존했고, 선행조건을 바로잡은 단독1회 PASS를 원 실행10 PASS로 소급하지 않았다. pB r5·r6도 원 native-debt 반례2를 byte 그대로 재실행해 PASS를 확인했다.

## FIX-R16~R22: U2P-R-12 성능·3.11 CI·T1·R22 gate HOLD

FIX-R16(pA, `fix-r16/report.md` a886ca0a…)은 r7의 U2P-R-07~10과 U2P-PERF-01(P1·P2)을 고쳤다. 신규89는 LF·CRLF 89/89, 작성자 변이 묶음은 23/23 KILLED(CONTROL 5/5)였고, isolation I10은 강제 순서로 바꿨다. r8(`recheck-r8.md` 2b84d217…)은 U2P-R-07~10과 PERF-01을 CLOSED로 판정하고 새 S3 U2P-R-11·13·14와 S2 U2P-R-12를 열었다. U2P-R-12는 읽기마다 R 연결을 새로 빌리는 비용이다. r8은 R15 tree `85a16d4`의 CI(run 51079962623) core3.13에서 G05-TRACE depth-4가 시간 한도를 넘은 것(pA `fix-r16/prop-timeout`)을 근거로 이를 열었다. root 결정 R17-RECHECK-R8(`decision-r17-recheck-r8.json` 0cd21d61…)은 R16 gate `2e38575`의 core3.11 FAIL(같은 node timeout)을 입력으로 더해, 이를 공개 차단 S2로 수락하고 읽기당 R 연결 비용을 줄이되 시험 timeout은 올리지 않게 했다. gate는 현재 main 위 정확 tree의 원격 CI다.

FIX-R17(`fix-r17/report.md` 39a336b2…, r9가 인용한 판은 da77bea3… BLOCKED)은 `_library_db.py`에 P-POOL(idle 상한 2)·P-ACQ·P-ID(resolve 생략)를 넣고 U2P-R-11·13·14를 고쳤다. 61 trace 측정에서 BASE 대비 plain은 1.36~1.42배(R16 2.68~2.96배), branch coverage는 1.57~1.9배(R16 2.80~4.11배)였고, identity 확인은 trace당 969회에서 477회로 줄었다. 작성자 변이 24개 중 23 KILLED였고 MP8 1개는 설계상 동치다(r10 수용). FIX-R18(caf4626f…)은 r9의 S3 셋을 고쳤다. `_PLAIN_READ_HEADS`에서 EXPLAIN을 빼 pool 상태 문제를 없앴고(U2P-R-15), 공허한 close 단언(U2P-R-16)과 safety 문서(U2P-R-17)를 고쳤다. R18의 별도 gate는 두지 않았다.

FIX-R19(4d4ab019…, BLOCKED: root 결정 요청 3건)의 (A)는 identity 확인 비용을 줄였다. `_DatabaseIdentity.check`는 DB 파일의 `os.lstat` 1회, 마지막 구성 요소, (dev, ino) 비교만 하고, 조상 전체를 보는 `check_path`는 결속 시점(owner 생성의 `read`와 connect 앞뒤의 `_open`)에만 한다. 의미 변화는 하나다. 같은 파일을 가리키는 조상 junction을 사용 때가 아니라 결속 때만 거부한다. trace당 stat+lstat은 BASE 4,257회, R18 8,656회(×2.03), R19 5,362회(×1.26)였고, `check_path`는 308 / 649 / 375회였다. root 결정 R20(`decision-r20.json` 22d25708…) `1_A`가 이를 수락했다. pB r11은 R18 대비 바뀐 의미가 '조상 junction → 같은 파일' 하나뿐임을 확인했고, 변이 M-A6의 생존은 사실상 동치로 보아 발견으로 세지 않았다.

FIX-R20(678758e6…)의 (P)는 관리 사전 검증(`_health_authority`의 `_journal_prefetch(fresh=True)`)을 기억(`_health_verified`)이 현재일 때 생략한다. 재사용 조건은 같은 세대, 그 뒤 게시 없음, 같은 index 객체, settled, 실패 기억 없음, `memo.journal is not None`, stamp가 `_intent_stamp`·현재 `_journal_stamp()` 둘 다와 같음(stat 오류면 재사용하지 않음), history 있음·열림이다(R22판 `fix-r22/safety.md` §8). 결정 시점 재확인에 실패하면 HISTORY_UNAVAILABLE이다. journal 본문 읽기는 trace당 8.0회에서 2.5회로 줄었지만 HEAVY 합계 시간에는 차이가 보이지 않았다(R19 190.7초, R20 191.3초). 결정 R20 `2_P`가 채택했다. 같은 판의 depth-4 분할(결정 `3_split`)은 한도 증가가 아니라 node당 작업량 조정이다. `DEPTH4_SHARDS = 4`로 depth-4 trace를 4 node(`G05-TRACE-depth-4-shard-{k}of4`)로 나누고, census node가 크기 [601, 600, 600, 600]·합 2,401·중복 0을 단언한다. 선언 trace 분모 2,801과 worker당 600초는 그대로이고 depth node는 5개에서 8개가 됐다. 이 분할 시험 파일이 정확 범위의 24번째 파일이다. 결정 `4_lane`(lane 분리)은 R20 정확 tree CI가 그래도 3.11 한도를 넘을 때만 하기로 미뤘다.

R19 gate `f94c67f`의 core3.11은 depth-4는 통과했지만 G17-C-067~069(2트랙, stage 10, kill·sync-prefix·tear)에서 `blocks.jsonl`이 없어 시험의 `journal.stat()`가 FileNotFoundError로 실패했다(3/31,370). FIX-R21(dfcf3c59…, BLOCKED)의 분석(`fix-r21/analysis.md` d8bee15f…)에 따르면 U2는 생성 순서(mkdir → pcm → journal, `storage/chunks.py`)를 바꾸지 않았다. 바뀐 것은 상대 타이밍이고, checkpoint 뒤에 파일이 생기는 비율이 BASE 0/30, R19·R20 각 18/30이었다. 이 경쟁은 BASE fixture 구조에도 있다(3.11에서 창이 더 길다는 것은 정적 추정이다). 강제 재현에서 원래 oracle은 BASE·R19·R20 모두 FileNotFoundError ×3이었다. root 결정 R21(`decision-r21.json` 4030645f…)은 제품 대안을 채택하지 않고 시험 oracle T1을 채택했다. snapshot 기록이 0건인 writer 폴더에 한해 pcm이나 journal이 없어도 받아들이며, 그 writer는 sequence를 내지 않는다. 분모·손 기대·한도는 그대로이고 이 시험 파일이 25번째 파일이다. stage 14에서 pcm 생성과 journal 생성 사이를 결정적으로 kill하는 6행(T2)은 U2 공개 뒤 별도 단위 G17-C-STAGE14다.

FIX-R22는 r11의 S3 셋을 고쳤다. U2P-R-19는 safety §8 서술의 정밀도다. 조건 목록에 `memo.journal is None`이 빠졌고, 게시 지점 근거(세대 조건, MR20-P4 동치 근거 포함)를 바로잡았으며, '범위 밖' 서술을 고쳤다. U2P-R-20은 (P) 조건 행 P9(`memo.journal is None`)·P10(stamp stat 오류)이다. U2P-R-21은 T1의 음성 대조다. 기록이 있는 writer의 파일이 없으면 거부하는 `T1_REFUSAL`과 상시 행 2개를 더했다(r11 대조에서는 T1 단언이 없으면 마지막 기록 writer의 journal 손실 2/4가 통과했다). 작성자 변이 M-P9·M-P10·M-T1은 3/3 KILLED였고, r12에서 M-T1b·M-T1c까지 KILLED였으며 r11 대조 16행은 R22 tree에서 16/16 PASS였다. root 결정 R22(`decision-r22.json` 421990f4…)는 U2P-R-12를 R20/R21 gate CI 3.11 결과까지 HOLD로 두고, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 갖는다고 정했다. r12는 root 지시(r66)에 따라 R20 결과만으로 U2P-R-12를 조건부 종결했다. 그 뒤의 R21 gate `18f9ca0` core3.11은 G17-C-076의 actor ready timeout 30초(빈 로그)와 C-077·078의 FileExistsError 연쇄로 실패했다.

R22 gate `9135500`의 core3.13은 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. 원본 미디어는 보존됐다(오류 code 이름). root는 U2를 HOLD로 되돌렸고(root 기록 2026-12-23T09:06:27Z), 다음 순서는 root 하위 에이전트의 독립 진단 → pA FIX-R23 초안 → root 결정이다. FIX-R23과 그 재확인·gate 결과는 [FIX-R23 결과 대기]다.

작성자 gate tree의 원격 CI는 다음과 같다(root 기록, 문서 작성자의 원격 조회0).

| gate(작성자 판) | parent | core3.11 | core3.13 | optional |
| --- | --- | --- | --- | --- |
| R16 `2e38575`, run 51139185635 | fb6c500 | FAIL: G05-TRACE depth-4 timeout(1 failed/31,327 passed), coverage 단계 미도달 | success | 기록 없음 |
| R17 `fb55c83`, run 51224546720 | ddbb909 | FAIL: depth-4 node가 10분 한도를 넘음(03:34Z), teardown 연쇄, job 120분에 취소(04:05Z) | success | success |
| R18 | — | 별도 gate 없음(작성자는 R17 CI가 R18에도 해당한다고 보고 재실행 여부를 root에 넘김) | — | — |
| R19 `f94c67f` | ddbb909 | FAIL 3/31,370: G17-C-067~069 FileNotFoundError(depth-4 PASS) | 기록 없음 | 기록 없음 |
| R20 `101b1ea` | ddbb909 | success | success | success |
| R21 `18f9ca0` | ddbb909 | FAIL: G17-C-076 actor ready timeout 30초(빈 로그), C-077·078 FileExistsError 연쇄 | 기록 없음 | 기록 없음 |
| R22 `9135500` | ddbb909 | 결과 미기록 | FAIL: GS06-W-020 `register_chunk` commit의 `_PermitExpired` → 녹음 저장 중단 | 기록 없음 |

R19~R22 gate의 run ID는 root 기록에 없다(R21·R22 결과는 root 기록 2026-12-23T09:06:27Z). R15 tree `85a16d4`의 run 51079962623 core3.13도 G05-TRACE depth-4 subprocess timeout 1건과 UI 영수증 결함 6건(G11-UB-43~48, 뒤의 TEST-UI-RECEIPT-02)으로 실패했다. U2P-R-12는 r8 OPEN(S2) → r9 검증 대기 → r10 CI 대기 → r11 HOLD → r12 조건부 CLOSED로 바뀌었다. 단위 U2는 그 뒤 R22 gate core3.13 실패로 HOLD다.

## DDL·시험·남은 게이트

U2S4-02에서 생성자 DDL을 옮기며 생긴 공백 변화까지 복원했다. 기존 runtime6의 CREATE TABLE/INDEX/TRIGGER SQL literal multiset은 BASE와 **문자열 byte 동일**, 신규 primitive의 DDL 추가0이다. 의미상 같은 DDL이라는 주장으로 G09 FP/읽기 quota의 원 기대를 적응시키지 않았다.

경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이며 FIX-R6~R22에서 formal ID·분모를 바꾸지 않았다(FIX-R16 보고 '새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변'). FIX-R17~R22는 그 밖의 회귀·조건 행을 더했다: R17 RP 28 node와 L21 안의 R-11 52행, R19 6 node, R20 (P) P1~P8·depth-4 census 1·shard 4(선언 trace 분모 2,801 불변, depth node 5→8), R22 4 node(R20-P9·P10, G17 T1 음성 대조 2). 시험 파일은 U2-AM3의 관측 적응3(`test_blocked_reason_flow.py`·`test_publication_case_space.py`·`test_track_health.py`), U2-AM4의 close ACK 관측 적응1(`test_deletion_history_authority.py`), root 결정 R20의 `tests/property/test_pending_deletion_case_space.py`, R21의 `tests/integration/test_append_durability_crash.py`를 더해 14개다. AM3·AM4 적응은 관측 지점만 바꿨고 입력·손 oracle·ID·분모는 그대로다. R20 분할은 depth-4 node ID를 shard 4개와 census로 바꿨고(선언 분모·손 기대·한도 불변), R21 T1은 G17 시험 oracle의 공백을 메웠다(분모·손 기대·한도 불변). FIX-R6~R15에서 root가 채택한 손 기대 변경은 두 종류다. 기존 시험의 손 기대(원 oracle) 변경은 U2-AM2의 F 의존 손 값 재유도(free=5−qsize, I11 warm 조건)와 R13HAND01이다. 새 subtrace·행의 첫 기대 정정은 R8HAND01, R9HAND02, 그리고 R8/R9 새 coverage subtrace의 첫 오류 정정 사전 승인(변경 없는 BASE가 먼저 검사하는 경우, 입력 불변·BASE 행 인용, fleet 2026-12-03T13:47Z)이다. 그 이전의 계약 결정①·FIX3-OBS01 등은 §19 이력에 있다. 신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)은 원 oracle 변경이 아니며, 작성자가 정정하고 원 FAIL을 보존했다. FIX-R5 당시 작성자 실행은 LF/CRLF 신규 각89 PASS, CRLF 회귀2338 중2302 PASS/36 FAIL, 민감4모듈 CRLF 반복1회288 PASS였다. 이력과 결과는 [경우의 수](../testing/g04-unfinished-session-cases.md) §19에 원 실패와 구분해 기록한다.

FIX-R15의 정확23 QA(tree `00665b74a1730fb762564b7a5bfff8226628ca0a`)는 정적3 PASS, 전체 31323 PASS/5 FAIL, coverage7 PASS(storage line95.71%·branch90.12%=1761/1954), offline wheel PASS였다. 5 FAIL(`test_device_policy_ui.py`의 G16-S-176..180)은 작성자 root가 BASE부터 있던 `senv` fixture의 감사 영수증 만료 결함으로 분류했다. fixture가 창 타이머를 멈춰 5초 주기 감사가 돌지 않으므로, S 구간이 영수증 시작 후 30초를 넘는 실행에서는 Job 전이 일부(claim, block_pending, 명시 계속)가 HISTORY_UNAVAILABLE로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다(TEST-G16S-AUDIT-01 검토 AUD-R1-01에 따른 원 기록 정정). 의존 단위 TEST-G16S-AUDIT-01이 그 시험1파일과 사례 문서1파일을 고치며, 정책·Job 동작·입력·ID·분모는 바꾸지 않는다. 그 단위의 비작성자 검토는 pA R1 CHANGES_REQUESTED(S3 3, 문구) → R2 ACCEPTABLE(AUD-R1-01~03 CLOSED)이다. 첫 공개 후보 `0174143`에 대한 문서 검토 p8 R1(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2가 ACCEPTABLE로 판정했고, 그 commit이 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). U2 23과 그 단위 2파일을 합친 정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다. FIX-R16부터는 로컬 정확 tree QA 대신 root가 작성자 gate tree의 원격 CI(core 3.11·3.13·optional, 전체 suite·coverage 단계 포함)를 돌렸다. 결과는 아래 FIX-R16~R22 절의 gate 표에 있다.

U2P-PERF-01: 작성자 root는 FIX-R15 보고에서 이를 정확성 문제가 아닌 관찰로 분류했다. 모듈 단독 cProfile(S 180 case, 수정 시험)은 BASE 11.8초, U2 34.9초였다. 원 보고는 최대 항목을 `_library_db._DatabaseIdentity.read` 30,424회·누적16.3초로 적었다. p8 문서 검토가 같은 profile을 다시 집계해 보니 `read`(`_library_db.py:101`)는 30,424회·cum 16.00초, `check`(`:108`)는 30,415회·cum 16.32초로, 두 함수의 수치가 섞여 있었다(원 기록 정정은 root 몫). r7은 이를 **S2 OPEN 성능 회귀**로 판정했다. 확인은 "lane 진입마다"가 아니라 문장·fetch·커서 행마다 돌고, loan 없는 읽기 구간은 문장마다 새 R 연결을 빌린다. 그래서 `sessions_page`와 삭제 이력 감사의 비용이 세션 수에 선형으로 커진다. r7 측정은 다음과 같다(부하 상태의 측정이라 절대값보다 비율을 본다).
- `list_sessions`(1,000 세션): BASE 0.217초 → U2 2.93초
- 감사(20,000): 0.12초 → 8.9~9.2초
- 8,000 세션에서 생성자 직후 `list_sessions`: U2는 `DELETION_HISTORY_UNAVAILABLE`로 실패

root는 이를 S2로 수락하고 U2 공개 전에 고치기로 했다. DATABASE_REPLACED 탐지는 약화하지 않는다. 감사 행 순회는 `fetchall` 1회(P2)로, `sessions_page`의 행별 `_db_intent`는 페이지당 한 문장(P1)으로 바꾼다. 회귀는 시간 대신 호출 수 단언과 N 확장 probe로 본다. P3·P4·P5는 독립 안전 검토가 붙는 별도 단위로 미룬다. FIX-R16이 P1(`_db_intents`, 페이지당 한 문장)·P2(감사 `fetchall` 1회)를 적용했다. 작성자 측정은 N=8,000 생성자 직후 첫 목록 1.458초 성공(R15는 19.3초 뒤 거부), N=1,000 0.135초(R15 4.44초)였다. r8은 독립 측정 N=8,000 0.693초 성공(R15는 11.2초 뒤 거부)과 DATABASE_REPLACED 탐지 약화 없음을 확인하고 U2P-PERF-01을 CLOSED로 판정했다(root 판정 범위 P1·P2). 남은 읽기당 R 연결 비용은 r8이 U2P-R-12(S2)로 따로 열었다(아래 절). 지원 규모에 따른 S1 상향 임계는 정해지지 않았다.

U2OBS17의 회귀 선택36 FAIL은 순수 BASE 동일 node/위치/E 문구 실패이며 공개 CI 순서 통과와 별도로 남긴다. 원인 해소·이번 U2 CI 통과를 주장하지 않는다. 별도 S3 후속 `TEST-CODEC-ORDER-S3`는 책임 root·기한 v1 release candidate 전으로 제안한 상태를 유지한다.

독립 판정은 r1 S2 원01/02 → r2 원01/02 CLOSED·새03 S2 → r3 원01~03 CLOSED·새04 S1 → r4 `e8a49128…` RECHECKED_ACCEPTABLE OPEN0/새04 CLOSED → r5 `5fbec379…` CHANGES_REQUESTED(원01~04 CLOSED 유지, FIX-R6~R9·AM2~AM4·R7-DEAD-01 독립 대조, 새05 S2: GS02 현재 후보 재현) → r6 `381ee677…` CHANGES_REQUESTED(05의 writer 중단 원인 정정 확인, REG01 상한·child·permit 확인, 새06 S2: GS02 tick 조회 거부) → r7 `92c082d4…` CHANGES_REQUESTED(06 CLOSED, 새07 S2·PERF-01 S2·08~10 S3) → r8 `2b84d217…` CHANGES_REQUESTED(07~10·PERF-01 CLOSED, 새 R-11·13·14 S3·R-12 S2) → r9 `d7f03b69…` CHANGES_REQUESTED(11·13·14 CLOSED, 새 15~17 S3) → r10 `7bed2446…` HOLD(15~17 CLOSED, MP8 동치 수용, 새 18 S3) → r11 `4822b05f…` HOLD(18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19~21 S3) → r12 `1889e999…` ACCEPTABLE(조건부) OPEN0(19~21 CLOSED, R-12 조건부 CLOSED) 순이다. FIX-R5 작성자 보고 `f706ed4e…`/seal `04a27072…`와 r4 판정을 근거로 root가 후보15를 인수했었다. 원 변이 r1 K7/MASKED2/정책1, r2 K3/정책1, r3 K3/MASKED2/INVALID1, r4 K4, r5 K6, r6 K4/MASKED1, r7 K4/SURVIVED1, r8 독립 M05 KILLED, r10 M-a·M-b·M-c KILLED, r11 M-A6 생존(동치 관찰)·M-P9·M-P10 생존(U2P-R-20), r12 M-P9·M-P10·M-T1·M-T1b·M-T1c KILLED는 각각 당시 source 결과이며 합산하지 않는다. r4는 정상 control4와 목표 assertion으로 4 KILLED를 확인했고 별도 harness INVALID1을 변이 INVALID로 세지 않았다. FIX-R5의 M01→D08 직접 검출을 독립 확인했지만 원 r3 P10 MASKED는 보존한다. r6의 M04(외부 register permit adapter 교체)는 내부 adapter가 먼저 정규화해 MASKED로 보존했다. r7의 M05(capture scope에서도 경합 재시도)는 선택 범위에서 SURVIVED다. 작성자 capture-default subtrace가 사적 `_reconcile_entry_target`을 직접 불러 그 분기를 지나지 않는다.

r7의 U2P-R-10(S3)은 시험 충분성 공백이다. M05 생존, R15 부분 경로 1·5·6a·7의 비판별(경로 1은 코드로 확인, 5·6a·7은 정적 추정), 경로 8 미도달(1934–1935), 경로 10의 복원 불완전이 그 내용이다. r7은 R14·R15 시험 적응이 엄격 oracle을 약화하지 않았음을 확인했다. root는 M05를 실제 `_sql_section` 경로로 죽이는 시험, 경로 1·5·6a·7이 목표 분기 제거 변이에서 실패하게 하거나 주장 철회, 경로 8 도달 또는 주장 철회, 경로 10 완전 복원을 요구했다. FIX-R16이 R16-T01·T05·T06a·T07·T08·T10과 R16-M05-A/B/C 행으로 이를 채웠고 r8이 U2P-R-10을 CLOSED로 판정했다. 문서 r5를 포함한 공개 tree의 같은 SHA CI와 실장비·음성·모델·vault·전원 장애 검증은 이 문서 작성 시점 NOT RUN이다. 작성자 gate tree의 원격 CI는 위 FIX-R16~R22 절의 표에 있고, 공개 SHA와 같은 SHA CI는 [공개 대기]다.
