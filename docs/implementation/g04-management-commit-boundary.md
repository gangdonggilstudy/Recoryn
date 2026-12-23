# G04 관리 commit 경계 — HOLD U2

이 문서는 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 U2 FIX-R5 제품 수정 후보를 설명한다. 작성 pA, 제품 검토 pB, 문서 초안 p9·검토 p8, 통합·판정 root(D04)다. 정확 공개 범위는 runtime7+시험8+문서4=19파일이다. pB r1·재확인 r2·r3의 실패 이력과 마지막 r4를 구별한다. **r4는 RECHECKED_ACCEPTABLE OPEN0, U2P-R-04(S1) CLOSED이며 root가 FIX-R5 후보15를 제품 후보로 인수했다. G04-F3-HOLD는 OPEN_S2**이고 정확 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 문서 최종 검토·QA·공개는 별도 게이트다. 1단계 문서 검토 ACCEPTABLE OPEN0은 당시 초안3건에 한정한다.

## 문제와 유지 계약

기존 finalize/recover의 최종 SQLite transaction은 공유 connection 때문에 root mutex 안에서 실행됐다. 느린 COMMIT이 다른 녹음 writer를 막는 기전은 앞선 진단에서 확인했지만, 당시 CI 3.54초의 직접 원인이 I/O인지 선점인지는 확정하지 않았다. [G04 경우의 수](../testing/g04-unfinished-session-cases.md) §18의 시간 분리는 측정 oracle 정정이며 제품 경계 수리가 아니었다. U2는 관리 전용 connection·준비/게시 분리를 실제 제품 경로에 적용한다.

PER_BLOCK·synchronous FULL·원 ACK 의미·F3 동시 관리·원 단조 등록 deadline·authority receipt/삭제 우선 검사는 유지한다. queue/FIFO 확대, 기본 BATCHED 전환, 내구성 완화, capture 수 제한은 하지 않는다. G15의 청크 seal root 축소와 이어지지만 writer seal/fsync와 예산 밖 저장 지연은 FIX5 저장 계층 한계로 남는다. G-P17b의 기본값 사용자 결정도 이 단위에서 대신하지 않는다.

## lane·grant·rank

신규 private `storage/_library_db.py`는 canonical DB identity에 결속한 `_WriteCoordinator`와 저장소별 `_DatabaseOwner`를 둔다. L은 기존 연결/호환 접근, M은 관리 쓰기, W는 capture 등록, R은 별도 readonly snapshot lane이다. cursor를 root 보유 구간 밖에서 materialize하고 RAM 검사는 짧은 root 구간에서 한다. root/registry/capture gate/일반 writer 작업 잠금을 보유한 채 native SQL이나 DB permit 대기를 숨기지 않는다. `_sql_outside`의 ROOT_SQL_REENTRY와 rank 검사를 우회하지 않는다.

D(DB write permit) → H(history lease) → K(commit 검증 lease) → C(connection loan)를 순서대로 얻고 역순으로 반환한다. publication의 S(session operation)와 삭제 phase를 포함한 전체 순서는 설계/시험 trace에 결속한다. 삭제 게시에서 S를 얻기 전 H/K/D/C를 정리하며 낮은 자원을 가진 채 D를 기다리지 않는다. capture는 하위 자원을 try-only로 얻고 실패하면 전부 반납한 뒤 **같은 token·ordinal·deadline**으로 대기한다. generic H가 full-audit 권위나 다른 capture 세션 권한을 만들지는 않는다.

arbiter는 요청 등록과 grant 선택을 같은 mutex에서 원자적으로 처리한다. pending capture가 있으면 새 관리/Job/Content 요청은 먼저 D를 얻지 못하며 capture 사이에는 FIFO를 쓴다. 실제 owner/run/capability/thread에 결속한 proof로 capture class 위조를 거부한다. arbiter mutex 안에서 SQL/callback을 실행하지 않는다. 우선 grant는 관리 starvation 부재나 미래 장치의 절대 지연 상한 증명이 아니다.

## 등록 deadline·예산

등록은 준비·D/H/K/C 획득·native BUSY 재시도·dispatch를 기존 단조 deadline 하나에 포함한다. retry마다 시간을 새로 주지 않는다. Library의 register 경계에서만 **permit-origin 만료**를 기존 SQLite BUSY code5 채널로 사상한다. 이것을 native SQLite BUSY가 발생한 관측이라고 쓰지 않는다. 실제 native 오류는 같은 객체/type/args/extended code를 보존하며, 닫힘·삭제·권위·취소를 BUSY로 접지 않는다. Job/Content 등 다른 공개 API에 새 private permit 예외를 유출하지 않는다.

관리 기여 예산은 **Δ≤1.5초**다. 이는 enqueue 당시 진행 중인 관리 D의 남은 기여분이고 전체 등록 시간 상한이 아니다. `E_max = Δ + Γ + s_own + r`, `Γ ≤ n_ahead × s_cap`, `F ≥ b + ceil(λ × E_max)`를 별도로 판정한다. s_cap은 선행 등록 한 건의 profile 서비스 값, Γ는 선행 서비스 누적합이다. 실제 Γ와 Γ_bound를 구분하고 FIFO 예산에는 선언한 Γ_bound를 쓴다. r에는 같은 capability의 seal 시작부터 등록 반환까지의 준비/dispatch/재시도가 포함된다.

실제 sealer당 미완료 등록은 하나이며 다른 활성 sealer 수로 n_ahead를 제한한다. 두 트랙을 sealer 두 개나 FIFO4 병렬 등록 네 개로 세지 않는다. 정상 hold 주입1.0초와 enqueue→선행 관리 D 반환의 **실제 측정 기여분**을 분리한다. Δ gate를 통과한 profile만 식에 선언값1.5를 사용한다. 초과분을 r로 옮기거나 clamp/표본 제거해 통과시키지 않는다.

FIX-R5의 이 컴퓨터 관측은 다음과 같다. 아래 E_max는 선언한 Γ_bound/s_own/r과 같은 capability의 seal을 포함해 계산한 profile 값이다. **유한 관측 최대는 미래 장치의 보장 상한이 아니다.**

| 실행/행 | 관측 Δ 최대(s) | E_max(s) | 필요 F / FIFO |
| --- | ---: | ---: | --- |
| LF 신규89 I09 | 0.667342 | 1.834164 | 2 / 4 |
| LF 신규89 I10 | 0.663448 | 1.852305 | 4 / 4 |
| CRLF 신규89 I09 | 0.667534 | 1.838566 | 2 / 4 |
| CRLF 신규89 I10 | 0.663662 | 1.847930 | 4 / 4 |
| CRLF 회귀2338 I09 | 0.657366 | 1.853351 | 2 / 4 |
| CRLF 회귀2338 I10 | 0.666506 | 1.843713 | 4 / 4 |

I11의 4초 barrier는 예산 밖 한계 실험이다. QUEUE_DROP·거부를 정직하게 기록하고 이미 수락한 payload/sequence 보존·drain 뒤 실제 ACK를 확인한다. 정상 profile·무손실 PASS로 세지 않는다. 더 느린 제품 profile은 예산을 다시 열며 queue/ACK/내구성을 자동 완화하지 않는다.

## 연결 수명·cleanup

Library/JobStore/ContentStore는 같은 canonical DB의 coordinator를 공유해도 **자기 connection pool·close**를 소유한다. owner는 L과 필요 lane을 관리하고 connection loan은 반환까지 추적한다. 새 연결은 FK, WAL 확인, version 검사, writable FULL을 유지한다. R은 `mode=ro`/query_only/timeout0이고 Library의 native wait와 원 등록 예산을 분리한다. Job/Content는 기존 native timeout도 보존한다. 이것은 공개 path inspector의 무쓰기 source cut 구현이 아니다.

owner.close는 새 borrow를 막고 실제 활성 loan/reader 종료와 native close를 root 밖에서 확인한 뒤 refcount를 한 번 반납한다. 마지막 owner에서만 coordinator를 retire한다. Library.close 성공 뒤 살아 있는 Job owner를 함께 닫지 않는다. Library의 authority/OS owner lock 해제는 자신의 native close 성공 뒤다. close 오류가 있는데 소유권을 반환했다고 꾸미지 않는다.

U2P-R-02 정정의 `_closing_cursor`는 body의 원 primary를 bare raise로 보존하고 실제 cursor.close의 secondary는 안전한 type note로만 붙인다. primary 없는 close-only 실패는 원 객체를 전파한다. `_DatabaseOwner._scalar`, `_SQLAccess.materialize`, executemany, coordination durable check와 bootstrap permit 정리를 함께 감사했다. native fetch primary와 주입 close 오류를 구별한 손 반례·재확인은 별도 제품 검토 자료이며 문서 작성자가 재실행한 것이 아니다.

FIX-R2는 U2P-R-03의 **finally 판단에 ambient `sys.exception()`/`sys.exc_info()[1]`을 쓰던 여섯 지점**을 local primary로 고쳤다. 보호 body 전에 None을 두고 그 body의 except에서만 실제 객체를 저장한다. 바깥 except에서 이미 처리 중인 예외는 이 primary가 아니다. 그렇지 않으면 body 성공 뒤 cleanup-only 실패를 note로 삼켜 정상 반환하는 반례가 생긴다. outer-handled named subtrace17과 원 bootstrap 반례를 보존했고 pB r3에서 원01~03 CLOSED를 확인했다. FIX-R5 신규 source에도 ambient 호출0이다.

## commit 불명·재조정과 진입 경계

COMMIT 결과 불명·commit 성공 뒤 RAM 게시 실패는 session fence를 남기고 원 호출을 성공으로 바꾸지 않는다. M 연결에 남았을 수 있는 미commit transaction을 근거로 상태를 읽지 않는다. 별도 R transaction이 committed session tuple과 FINALIZED event를 **같은 snapshot**에서 읽고, owner/instance/epoch·삭제·권위·fence stamp를 재검사한 뒤에만 재조정한다. closed가 된 경우는 closed 오류가 먼저다. 새 fence와 동시에 과거 fence를 지우지 않는다. 모호한 재시작 결과를 초기화/원본 부활로 처리하지 않는다.

U2S4-03은 이 재조정을 stop/control 입장 여러 곳에 일관되게 연결한 정정이다. 실제 health COMMIT 뒤 root try 실패로 fence가 생겼는데 stop이 `_live`를 먼저 읽어 실패하던 순서를 수정했다. RecordingService는 같은 run의 실제 source/consumer/sealer drain·ACK를 먼저 확인하고 공통 capture 재조정 경계로 들어간다. Library는 capture_control/scope/session operation/issued context의 최외곽 입장에서 같은 owner/run/권한·S·별도 R·동일 stamp 조건을 적용한 뒤 원 `_live`/admission을 다시 한다. active capture·bounded health/read/register·중첩 SQL/root 안에 새 blocking 재조정을 넣지 않았다. 가짜 ACK·새 deadline·원 오류 성공 변환은 없다.

FIX2-CONT-01의 `chunks()` 거부는 capture 입장 밖에서도 같은 target fence가 남는 반례였다. FIX-R3는 공개 target 진입에 공통 `_reconcile_entry_target`을 연결했다. root와 target S는 **try-only**, 실제 별도 R transaction은 root 밖에서 `busy_timeout=0`으로 읽고, 재시도0·공유1초 monotonic 예산을 쓴다. 미확정/초과면 원 거부와 같은 stamp를 유지하며 동시 새 fence를 옛 snapshot으로 지우지 않는다. **1초는 단계별 예산 확인이며 blocking native I/O를 선점 취소하는 hard timeout이 아니다.**

root의 시험 계약 결정①은 P10/P13/P14의 후속 공개 조회를 “무조건 fence 거부”에서 **committed R 재조정 뒤 진행, 미확정이면 거부**로 바꿨다. 같은 실패 COMMIT의 원 primary를 성공으로 바꾸는 것은 아니다. 원 손 tuple/pending/event/media와 P14 restart 단언은 유지하고 P11은 read-error/closed의 부정 경로를 남긴다. 1초 초과·동시 stamp 교체 부정 subtrace도 결속했다. 이것을 단순 관측 적응이나 옛 기대 완전 불변이라고 부르지 않는다.

### 전역 진입은 target 단위로 처리

root의 계약 결정②(ADAPT-REG-01)는 다른 target의 fence 때문에 상태 조회·권위 무효화/검증·전체 목록을 함께 거부하지 않는 것이다. FIX-R4는 `global_reconciliation: none|best_effort`를 호출점에 명시한다. purpose 문자열로 정책을 추론하지 않는다. 총9함수·16지점(compatibility private 진입 포함)을 다음처럼 분류했다.

| 정책 | 함수와 지점 수 | 의미 |
| --- | --- | --- |
| none: 11 | deletion_history_status1, invalidate_deletion_history1, _verify_deletion_history_impl7, check_local_catalog1, check_management_history1 | target S/ACK 재조정을 전역 선행조건으로 삼지 않음. verify의 자체 committed 검증과 원 권위/오류 채널 유지 |
| best_effort: 5 | sessions_page1, pending_deletions2, _inventory1, private _transaction compatibility1 | 공유1초 예산·try-only root/S·별도 R로 선택적 target 재조정. 한 target repair 실패가 전체 목록을 거부하지 않음 |

best_effort는 optional repair의 Exception만 격리하고 BaseException을 삼키지 않는다. 실제 목록 SQL/journal 검증은 catch 밖에서 원 오류를 전파한다. 미재조정 target을 RAM tuple이나 빈 결과로 대체하지 않는다. durable state/version은 committed SQL에서 오며 기존 live/claim transient 표시는 durable 사실이 아니다. target이 정해진 진입의 strict 원칙과 `_live` 자체의 거부는 유지한다.

### 논리 fence와 native 부채의 분리

U2P-R-04(S1)는 별도 R이 target fence를 풀어도 M의 실패 rollback transaction이 남아, 다음 `create_session`이 committed 행 없이 성공을 반환한 독립 반례다. 실제 Connection의 native effect **전** COMMIT/rollback 오류를 명시 주입했고 같은 공개 BASE counterpart는 다음 쓰기를 거부했다. 실디스크 사고를 관측한 것은 아니다. 기존 P12는 실제 rollback 완료 **후** 오류 주입이므로 다른 cut이다.

FIX-R5는 `_Slot.native_debt`를 논리 target fence/과거 cleanup_errors와 구별한다. 새 M/W/L loan은 C와 slot을 소유한 뒤 **업무 SQL·caller 연결 전달 전** 실제 native transaction을 rollback하고 상태를 재확인한다. 실패하면 원 오류·부채를 유지해 거부하고, 정상 반환했어도 transaction 잔존이면 알려진 TRANSACTION_CLEANUP_PENDING을 기존 공개 채널로 매핑한다. 자동 연결 폐기/재개방은 도입하지 않았다. 실제 정리가 확인된 때만 새 BEGIN과 업무 SQL을 허용한다.

정상 중첩은 같은 loan·thread·현재 request token의 명시적인 `transaction_frame` 깊이로만 판정한다. Library/Loan.transaction과 Job/Content가 이 frame을 공유하고 constructor/legacy도 명시 connection/threadlocal 깊이를 쓴다. native `in_transaction`은 정리 필요성의 관측이지 중첩의 근거가 아니다. release는 cursor/rollback 오류를 원 primary note에 남기거나 cleanup-only 오류로 전파하면서 실제 loan/C/active 반환을 시도한다. 부채는 확인된 정리/close만 해소한다. R의 committed health/status 반환이나 논리 fence 해제를 native 청소 ACK로 세지 않는다. L14 repair/refuse/control/nested 네 subtrace의 작성자 통과는 pB의 최종 S1 재확인과 구분한다.

pB r4는 원 독립 반례2행을 byte 그대로 새 source에서 실행해 정상/장애 후 새 create 모두 PASS로 확인했다. 추가6행은 Library M/Job L/Content L × rollback 예외/no-effect이며, loan body·업무 SQL0 거부와 원 오류/부채 유지·주입 해제 후 실제 정리/재사용을 확인했다. 이6행을 Job/Content 공개 callback 전체 검증으로 확대하지 않는다. 같은 loan/thread/token의 frame 깊이1→2→1→0과 다른 실제 thread/request의 거부, legacy 같은 connection 중첩·다른 connection 거부/종료 뒤 threadlocal 해제도 확인했다. 잘못된 root 보유 선행조건의 최초 frame 표본은 harness INVALID1(9 PASS/1 FAIL)로 보존했고, 선행조건을 바로잡은 단독1회 PASS를 원 실행10 PASS로 소급하지 않았다.

## DDL·시험·남은 게이트

U2S4-02에서 생성자 DDL을 옮기며 생긴 공백 변화까지 복원했다. 기존 runtime6의 CREATE TABLE/INDEX/TRIGGER SQL literal multiset은 BASE와 **문자열 byte 동일**, 신규 primitive의 DDL 추가0이다. 의미상 같은 DDL이라는 주장으로 G09 FP/읽기 quota의 원 기대를 적응시키지 않았다.

경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이다. FIX-R5 LF/CRLF 신규 각89 PASS, CRLF 회귀2338 중2302 PASS/36 FAIL, 민감4모듈 CRLF 반복1회288 PASS를 [경우의 수](../testing/g04-unfinished-session-cases.md) §19에 원 이력과 구분해 기록한다. 36건은 U2OBS17의 순수 BASE 동일 node/위치/E 문구 실패이며 공개 CI 순서 통과와 별도로 남긴다. 원인 해소·이번 U2 CI 통과를 주장하지 않는다. 별도 S3 후속 `TEST-CODEC-ORDER-S3`는 책임 root·기한 v1 release candidate 전으로 제안한 상태를 유지한다.

독립 판정은 r1 S2 원01/02 → r2 원01/02 CLOSED·새03 S2 → r3 원01~03 CLOSED·새04 S1 → **r4 e8a49128… RECHECKED_ACCEPTABLE OPEN0/새04 CLOSED** 순이다. FIX-R5 작성자 보고 `f706ed4e…`/seal `04a27072…`와 r4 판정을 근거로 root가 후보15를 인수했다. 원 변이 r1 K7/MASKED2/정책1, r2 K3/정책1, r3 K3/MASKED2/INVALID1은 각각 당시 source 결과다. r4는 정상control4와 목표 assertion으로4 KILLED를 확인했고, 별도의 harness INVALID1을 변이 INVALID로 세지 않았다. FIX-R5의 M01→D08 직접 검출을 독립 확인했지만 원 r3 P10 MASKED는 보존한다. 정확 공개 tree/full/coverage7/wheel/실제3.11·새 같은 SHA CI·실장비·음성·모델·vault·전원 장애 검증은 이 문서 작성 시점 NOT RUN이다.
