# G04-F3-HOLD U2 제품 수정 범위안 r2

## r1→r2 변경 표

r1 `b49befd69e1820cfcfab9c1bcff2ec500ea0b6e3c2f044e11a8a27129ebee162`는 보존했다. p8 범위 검토 `build/g04-f3-hold-u2-scope-review/report.md` raw `64f5e1633de088f0f5c4fd24cfad157f58b010b05eef56ac227fe58ef714e4ac`의 CHANGES_REQUESTED(S3 U2R-01)와 이번 root 명시 판정1~5를 반영했다. 아래 결정은 scope 재확인 대상이며 제품/시험 PASS나 S2 종결을 뜻하지 않는다. 이번 재확인자는 p8, 채택은 root다.

| 항목 | r2 정정/고정 |
| --- | --- |
| U2R-01 | s_cap=선행 등록 한 건의 profile 서비스 상한(유한 관측의 개별 최대), Γ=선행 등록 서비스 합·Γ≤n_ahead×s_cap. FIFO budget은 상한 Γ를 기본 사용하고 actual Γ 계산은 별도 label로 기록 |
| 단위 | 정확16파일 한 통합 공개를 root가 채택. primitive 선행 공개0, 내부4단계 사본·각 단계 중간 보고 필수 |
| permit-only | register adapter에만 매핑 허용. native 원 객체/type/args/extended code·오류 우선 보존, permit origin 분리, 닫힘/삭제/권위/취소→BUSY 오접기0·다른 공개 API private 예외 유출0 |
| plan 수락 조건 | A07/D11의 단계별 실패·lease/token/deadline 손 trace 및 capture 위조/foreign owner/run/capability 부정 입력 결속. production과 같은 연결/cache/SQL의 실제 BUSY/LOCKED recipe 선고정·재현 불가 시 root 재채택 |
| 분모 | 기능86+감사3=89 유지. 동일 입력/경로/첫 오류·정리/oracle 행이 드러나면 근거 보고→root가 병합 재결정, 임의 축소0 |

**SCOPE_DRAFT — r2 재확인/최종 채택 대기·제품 코드/시험 실행0. G04-F3-HOLD(S2)는 OPEN.** 작성 p9, 이번 비작성자 범위 검토/재확인 p8, 채택 root, 구현 pA다(D04). **G09a D26 관련 배정 우선**이며 그 신호가 오면 이 범위안을 저장하고 전환한다. 쓰기는 이 proposal뿐, 공유/Git·다른 pane·네트워크·실제 음성/모델/계정 호출0이다.

## 1. 근거·BASE·통합 경계

- 채택 설계 r3 `7e29c700d7bf3a06d9d8778bc3427817548dcab85943cf3f4363de117af1cb1c`, adopted `cc33868e…`; 설계 검토 `7495ada8…` HOLDD-01→root `080c2086…`→정정 `d3e2422f…`→pB 재확인 `c4a16d01…`을 따른다. Δ만으로 전체 대기를 묶은 옛 표현은 쓰지 않는다.
- U1 report `558ceddc8599d186e8e03158cf21ea29e9a939dfb01bc2b6c9d5b7cde0f469c6`는 **PARTIAL**, plan `36e219ccb9349b18801a4e177b618aa9aab1eb87a4802fe915b58ca7b70d1c12`, 최종 map `da23559b558d5388f5f4eebd8e593f03ed7806674ce90382f73fc3095663d1b0`다. 실제 독립 검토자는 재배정된 **p8**, report `bd599b09d25a630952619b81659f74c74a178855332b8c822b6e4fc2832d4d8a` ACCEPTABLE이다. 원 plan의 예정 pB는 당시 기록으로 보존한다.
- root verdict `53a719f2cc143d8e4f48bfcd3a196feb3969cd14264425f1afbb459691693ae6`의 Δ1.5초 결정을 따른다. 파일의 당시 provisional 문구와 후속 p8 검토·이번 명시 인수를 구별한다. 수용된 것은 F01 control/target6·우선 grant2·삭제 두 순서·prototype M9 검출 자료다. **전체 runtime7·실제 RecordingService ACK·BUSY/TTL/모호 commit/crash·F03 동적 이행이 통과한 것이 아니다.**
- 진단 `178942df…`, 선택지 메모 `4cfe5f98…`, g04 cases §16 FIX5/§18, G15/G17 배정·g17 내구성 계약을 유지한다. 원 CI3.54초의 직접 원인은 I/O/선점 사이 미확정이며 이번 범위가 그 과거 원인을 단정하지 않는다.

**BASE는 D26 공개 commit(현재 미정)**이다. root가 공개 전체 SHA/tree·같은 SHA CI3 실제 성공·runtime 기존6/시험 기존2/계약 문서의 Git blob 및 LF hash를 고정·통지한 뒤 U2를 배정한다. 현재248586f나 D26 후보를 공개 BASE로 대신 쓰지 않는다. 기존6 source가 U1의248586f LF pin과 같은지 직접 대조하고, 다르면 map/회귀/fixture 차이를 재검토한다. U1의 raw CRLF와 Git LF pin을 혼동하지 않는다. 착수 예외는 root의 별도 명시 판정이 필요하다.

**공개 단위는 runtime7+시험5+문서4=정확16파일 한 연결 단위로 root가 채택했다.** Library만 풀면 root-held Job lease/Content 재진입과 writer admission/health/등록이 관리 지연을 다시 전달한다. D만 넣고 기존 root yield를 남기면 ABBA/숨은 대기가 생기며, writer만 옮기면 삭제/close/권위 직렬화가 맞지 않는다. import/호출하지 않는 완성 primitive의 안전한 준비 공개가 기술적으로 불가능해서가 아니라, 이번에는 독립 사용자 효과·제품 통합 증거가 없고 검토 비용만 늘어 root가 채택하지 않았다. `_library_db.py` primitive만 먼저 공개하는 준비 단위0이다. **내부4단계 사본 작업·단계별 중간 보고는 필수, 불완전 중간 상태의 commit/push0**이며 최종 후보는 전체 이행·회귀·독립 검토가 닫힌 뒤 한 번의 연결 단위로 공개한다.

## 2. 결정 표 — 채택 요청 경계

| ID | 유지/변경 계약 |
| --- | --- |
| U2-D01 내구성·ACK | PER_BLOCK payload sync→journal sync 뒤 append 완료, FULL/FK/WAL·원 source ACK/consumer drain/seal/catalog 등록 후 pause/stop ACK 유지. async enqueue·파일 생성·RAM token을 저장 완료로 바꾸지 않음. F3 다른 세션 녹음과 관리 동시 계약 유지 |
| U2-D02 lane/수명 | 기존 Library owner 아래 L/M/W와 bounded readonly R을 명시 임대. 같은 token/thread의 중첩은 같은 connection/transaction만 사용. borrower/cursor·PRAGMA·rollback·close 수명 전수 감사. 두 번째 Library/새 schema/table/물리 DB/공개 API/worker thread 추가0. standalone permit과 Library 권위는 별개 |
| U2-D03 rank | 관리 S→D admission→H→K→C→root→guard/registry, Job/Content도 D 선행. capture O→readonly C 종료→root fence→write, O→root→registry 유지. root/gate/registry 아래 SQL·DB/lease 대기0. D 대기 중 H/K/C 선점0, try 실패는 전부 반환·같은 token/deadline/queue 위치 유지. 삭제 게시 phase의 H/K/D/C를 모두 정리한 뒤 제거용 S 획득 |
| U2-D04 arbiter | 실제 capture owner/run/capability에 결속한 waiter가 있으면 새 관리/Job/Content grant0. enqueue/grant 선택은 같은 arbiter mutex의 원자 transition. 선행 관리 요청도 미grant면 capture 뒤, 관리 nested token 연장 우회0. capture FIFO/한 sealer의 미완료 등록≤1·후발 token 추월0. arbiter mutex 안 SQL/root/외부 callback0 |
| U2-D05 권위/게시 | generic H는 권위 발급자가 아님. capture 자기 sid/run/intent cut과 관리 full-audit receipt/instance/epoch/TTL을 분리. 최종 COMMIT 직전 expiry·claim·generation/intent 재검사, 실패 시 자기 transaction rollback·원 오류/삭제 우선 유지. K-exclusive의 관리 commit과 실제 delete intent 게시를 정렬하고 stale positive0. immutable chunk 목록/manifest pending 의미 유지 |
| U2-D06 deadline/오류 | 최초 등록의 원 monotonic deadline 하나에 D/H/K/C·BUSY/LOCKED·retry/preparation 대기 포함. busy_timeout0을 원 예산0으로 쓰거나 재시도마다 초기화0. 원 native 예외는 **같은 객체/type/args/extended code**를 보존하며 비busy 오류 즉시 전파. register adapter에 한해 아래 permit-only 매핑 허용, origin=permit을 증거에서 구분·native BUSY 발생 주장0. 닫힘/삭제/권위/취소 오류를 BUSY로 접지 않음. Job/Content 등 다른 공개 API로 private coordinator 예외 유출0. primary/rollback/close 우선순위는 손 고정. commit 중 clock 만료를 강제 성공/취소로 바꾸지 않음·실패 ACK0 |
| U2-D07 commit/close | commit 성공 전 positive0. commit 예외 후 모호 상태는 별도 readonly 관측으로 재조정하되 원 호출의 예외를 지우고 자동 성공으로 바꾸지 않음. 다음 명시 idempotent 호출은 정본 state/event로 확인. RAM 반영 실패는 target fenced/성공 차단. close는 CLOSING→root 밖 drain/C close→retire→owner lock 해제, 미완료 ACK·owner 조기 해제0 |
| U2-D08 health | opportunistic checkpoint/defer-marker는 전체 try-only, 불가하면 기존 bounded RAM DEFERRED/UNKNOWN·debt를 남겨 PCM으로 복귀. RAM debt≠durable marker. 실제 OPEN run/미완료 checkpoint recovery와 마지막 flush/ACK를 시험. 자기 metadata commit/자기 file I/O 지연은 무제한 제거했다고 하지 않음 |
| U2-D09 예산 | **관리 기여 Δ≤1.5초**는 enqueue 때 이미 진행 중인 관리 보유 잔여1회, 이후 관리 추월0. 전체 E_max=Δ+Γ+s_own+r, Γ≤n_ahead×s_cap, FIFO F≥b+ceil(λ×E_max). 단일 D 보유 시간으로 전체를 대체0. profile 재측정/기준은 §4 |
| U2-D10 비범위 | queue/FIFO 크기·byte 예산 확대, BATCHED/동기화 완화, C안(녹음 중 관리 쓰기 금지), D안(기본 내구성 완화), capture 수 제한0. G17b/watermark·schema migration/public inspector·보안/비용 DB·실장비/전원 차단은 별도. 범위 밖 receiver/기존 observer 적응이 필요하면 먼저 영향/대안 보고·재배정 |

**permit-only 만료 매핑(root 채택):** native SQL 오류가 아직 없는데 D에서만 deadline이 지난 경우의 coordinator-origin 실패를 **register adapter에 한정**해 `sqlite3.OperationalError("database is locked")`/`sqlite_errorcode=SQLITE_BUSY`로 매핑한다. 증거 event의 origin=permit을 native origin과 구분한다. native BUSY가 실제 발생했다고 하지 않으며 기존 native 오류가 있으면 객체/type/args/extended code를 정규화하거나 새 예외로 덮지 않는다. 닫힘/삭제/권위/취소를 시간 초과로 바꿔 BUSY로 접는 것은 금지한다. Job/Content 등 다른 공개 API는 이 매핑의 수혜자가 아니며 private coordinator 예외가 새로 유출돼서는 안 된다. caller별 기존 실패 채널·원 오류·primary/rollback/close의 우선순위와 cleanup을 **코드 전 plan의 손 오류 표**에 고정한다. 충돌하거나 기존 채널로 정의할 수 없는 접점은 실행/구현 전 root에 보고하며 임의 API 변경을 하지 않는다. deadline을 넘긴 D 우회·예외 성공 처리·거짓 ACK0이다.

## 3. 경우의 수 — 기능86+감사3=신규 선택89 제안

이 수는 **root가 유지한 로컬 제품 증분 제안**이며 기존 formal G04 분모/ID를 임의로 바꾸지 않는다. 코드 전에 전체 입력·동치류·기대·첫 오류·단계/cleanup·명령을 plan/손 literal에 고정한다. 새 기능군 L24+A12+D12+I14+P24=86, 감사3을 더해89다. 같은 실행을 두 선택에서 재확인해 고유 수를 늘리지 않는다. helper 내부 플래그를 그대로 oracle로 복제하지 않는다. plan에서 **동일 입력·동일 제품 경로·동일 첫 오류/정리·동일 oracle**인 행이 드러나면 동치 근거와 영향/원 ID를 보고해 root가 병합을 재결정한다. 지금89를 줄이거나 새 부정 trace를 고유 test ID 증가로 합산하지 않는다.

| 파일/군 | 고정할 입력 분할·개별 ID | 독립 판정 |
| --- | --- | --- |
| 새 unit/lane **L01~24** | L01~04 L/M/W/R 역할4; L05~10 정상 종료/active lease close/closing 뒤 borrow/close 오류/open 오류/owner 재획득6; L11~16 동시 thread·같은 token 중첩·foreign token·자기 rollback·미commit 관측 금지·남의 rollback 금지6; L17~20 Library 없음 fallback/owner 교대/DB 교체/미지원 header4; L21~24 Job supplied callback/Content 같은 연결/callback 예외/authorizer 설정·해제4 | 실제 PRAGMA/readonly 거부·committed SQL row·자기 예외 identity·owner lock·복구 결과. 한 logical owner만 SQL, 누수·교차 transaction·stale 허가0. callback은 실제 store 경로 사용 |
| 새 unit/arbiter **A01~12** | 선행 enqueue 관리/후발 관리/Job/Content보다 capture 우선4; W0/W1 FIFO·W0 다음 등록은 W1 뒤2; 하위 lease 실패 전부 반환1; 취소/만료 pending 정리2; spurious wake deadline 불변1; nested 관리 연장 금지1; delete phase→S 전 rank 정리1 | 손으로 정한 REQUEST/GRANT/RELEASE trace·가상 clock 상태 모델. capture class 위조/재시도 ticket 유실·ABBA0, 미확정 token을 성공 취급0. 실제 제품 동시성은 I/D에서도 검사 |
| 새 isolation/deadline **D01~12** | permit-only 만료·deadline 내 grant2; 실제 외부 BUSY 해제/만료·LOCKED 해제/만료4; 비busy IOERR 즉시 전파1; D 대기+native retry 총 deadline 불변1; close 중 queued 요청1; deadline 뒤 late grant 거부1; retry 동안 모든 lease/root 해제1; caller별 원 timeout 설정 격리1 | 실제 SQLite 연결/barrier·단조 시계·원 driver 오류 identity/code. D/H/K/C 시간이 deadline에서 빠지지 않음, 재시도 전체 snapshot/권위 재검사, rollback/반납·capability/ACK 보존 |
| 새 isolation/진행·ACK **I01~14** | 실제 finalize transaction BEGIN/UPDATE/COMMIT barrier 각각 control/target=I01~06; 실제 recover commit I07; write_manifest pending-clear commit I08; 다중 관리+Job/Content+W0/W1 1트랙/2트랙 profile I09~10; 4초 limit I11; 실제 RecordingService pause ACK I12·source/consumer/sealer stop ACK I13; health defer-marker/누계 불완전 표시 I14 | release **전** 실제 readonly·PER_BLOCK append/손 payload/journal 진행, 이후 grant/등록·원본 보존. source ACK·등록 전 pause/stop ACK0. 실험용 drain witness로 대체0. profile·FIFO·정직한 QUEUE_DROP는 §4 |
| 새 publish-race **P01~08** | 관리 우선/삭제 우선2; TTL 직전 만료/직전 유효 뒤 native commit 중 경과2; epoch/instance 교체2; delete+TTL 동시 fault 우선1; final generation stale1 | 실제 authority receipt/clock/intent와 S/K/H 예약. 원 거부 순서와 commit 직전 guard 의미를 BASE 계약에서 손 고정. TTL을 멈추거나 나중의 expiry로 과거 전이를 재해석0. stale이면 rollback, 삭제 뒤 원본 게시0 |
| 새 publish-race **P09~14** | commit 호출 전 오류/실제 commit 성공 뒤 wrapper 오류/commit 결과 재조회 불가/rollback도 오류4; commit 성공 뒤 RAM 반영 실패/새 owner 재시작 재조정2 | 원 예외를 잃지 않음·target fenced·거짓 성공/ACK0, actual old/new DB+event 원자성·중복 전이0. 재호출은 명시한 idempotent 동작이고 자동 pytest retry 아님 |
| 새 publish-race **P15~20** | BEGIN 전/UPDATE 후/commit entry-return 불명 구간/성공 후 RAM 전/manifest rename 후 pending-clear 전/close-drain cut6 | 별도 process의 원자적 old 또는 new 손 결과 집합·삭제 journal 우선·재시작 cleanup·불변 원본/metadata. commit-entry kill을 실제 native fsync 중 power-loss라 부르지 않음 |
| 새 publish-race **P21~24** | 실제 Job↔Content atomic publication 정상/authorizer 또는 callback 오류2; standalone Job 별도 DB1; Content stale CAS1 | 공급된 같은 SQL connection만 사용, 원 CAS/결과·실패 원자성·등록/owner 경계 유지. standalone permit 공유를 Library 권위로 승격0 |

감사3도 각각 고유 시험으로 센다: **AUD01**(unit: 독립 손 role/PRAGMA/token·오류 계약 표), **AUD02**(isolation: F03 전체 매핑·root 안 SQL/대기0 및 밖 양성 호출), **AUD03**(publish: 신규89 선택/ID 중복·누락0와 기존 회귀 선택 보존). 파일별 신규 수는 unit37(L24+A12+감사1), isolation27(D12+I14+감사1), publish25(P24+감사1), 합89다. ID 예시는 `G04-HU2-L01` 등으로 다른 formal ID와 분리한다. 최종 수집 문자열은 코드 전 plan에 봉인한다. 축약/추가가 필요하면 입력 갈래·근거·영향을 보고해 재검토한다.

### 구현 전 plan의 필수 수락 조건

1. **A07/D11 단계별 실패:** H/K/C의 어떤 acquire/try 단계가 실패하는지와 그 직전 실제 보유 lease를 명시한다. 각 attempt의 손 trace에 `(요청 ID/ordinal, D/H/K/C 보유 전후, 실패 지점, 반납 순서, 동일 pending token·queue 위치·원 deadline, SQL/ACK 금지 구간, 다음 허용 grant, primary/cleanup 오류)`를 결속한다. H 실패/K 실패/C 실패를 결과 label 하나로 덮거나 lease를 가진 채 D 재대기를 허용하지 않는다. stateful 재시도 시나리오의 substep/call 수와 top-level ID 수를 구분하며86+3을 유지한다.
2. **capture 부정 binding:** capture class 위조·foreign owner·foreign run·foreign capability를 L/A의 원 입력과 손 trace에 명시한다. 한 번에 여러 field가 틀려 뒤 guard가 가려지는 입력만 두지 말고, 나머지 조건은 유효한 부정 시도를 구분해 무권한 grant/SQL/ACK0과 원 거부/정리를 검사한다. 기존 row의 stateful trace 안에서 각 시도 전후 상태를 고정하고, 독립 행이 필요하거나 기존 행과 동치가 드러나면 근거를 보고해 root가 분모를 재결정한다. private flag를 바꿔 위조 검사를 생략하지 않는다.
3. **실제 BUSY/LOCKED recipe:** D03~06의 연결 수·DB identity·WAL/cache/shared-cache/timeout·SQL/transaction/cursor 소유·장벽·예상 native code/extended code와 원 오류 관측 위치를 먼저 고정한다. production과 다른 연결/cache/SQL 설정을 몰래 추가해 native 재현이라고 하지 않는다. 기존 G17의 code 주입 retry 시험은 native LOCKED 발생 증거가 아니다. driver/production 조건에서 재현 불가하면 원 recipe·환경·출력·실제 관측 code와 최소 대안을 보고하고 **root가 분할/분모·대체 증거를 재채택한 뒤에만** 이어간다. 주입 결과를 native로 개명하지 않는다.

위3항과 primary/rollback/close 손 오류 표·정확 node/명령·시간 예산의 수락 전에는 U2 구현/실행으로 넘어가지 않는다. 이 조건들은 추가 테스트 실행이나 현재 PASS 판정이 아니다.

### F03 전수 적용·기존 oracle

U1 map의318은 **SQL/connection/fetch/close 후보 multiset**이고 media close도 포함한다. library184/jobs79/content40/coordination7/recording5/chunks2/_safe1,9파일이다. line/text 고유 key는307이므로 set으로318을 재현했다고 하지 않는다. with-item connect2 누락을 보완한 U1-MAP01 원316/정정 map을 보존한다. 제품 BASE의 실제 AST/receiver/context와 각 후보의 “실제 DB→목표 lane/권위/rank” 또는 “비DB→제외 근거”를 결속하고, 신규 `_library_db.py`와 새 호출도 전체 감사한다. 단순히318개를 모두 기계적으로 수정하지 않는다. runtime7 밖 `_safe.py`의 close 후보 등은 먼저 receiver를 분류하며 실제 추가 DB 이행이 필요하면 재배정을 받는다. 구조/authority/delete/close85·Job authorizer2도 체크리스트로 연결한다.

기존 `test_unfinished_recovery.py`의 PERF3/LOCK3·claim competitors/failure release·final-commit generation·manifest capture admission·H1~H4·authority coherent-expiry, `test_append_fencing.py`의 strict sync/삭제 fence·busy family/deadline/new-intent·FIFO/final ACK를 반드시 보존한다. **기존 시험 두 파일의 변경은 새 connection/lane의 투명 observer·직접 안전 조회 접점 적응만** 허용하고 기존 ID/입력/분모/결과 oracle·PER_BLOCK·F3 A=T−S<0.5 및 구조/양성 대조를 약화하지 않는다. 실제 제품 root 지연 제거는 새 진행 시험으로 추가 입증하며 시간 측정기 명칭/범위를 혼동하지 않는다. U1 prototype PASS를 이 제품 실행으로 세지 않는다.

G05 `test_pending_deletion_restart.py`·`test_deletion_history_authority.py`·`test_deletion_history_races.py`, G15 `test_seal_mutex.py`·`test_seal_phases.py`, G17 `test_append_durability_crash.py`·`test_process_crash.py`·`test_health_crash.py` 및 `test_append_durability_model.py`·PCM oracle는 **읽기/회귀 실행 대상**이며 이번 작성 목록 밖이다. Job/Content의 기존 상태/CAS/publication·권위 회귀도 같은 방식으로 결속한다. 실제 기존 node 집합 B는 D26 공개 BASE에서 확정해 신규89와 서로소/정확 합집합을 봉인한다. full 전체나 단독/모듈의 중복을 고유 입력으로 더하지 않는다. 밖의 기존 observer가 부정확해지면 원 oracle 보존의 정확 추가 배정을 먼저 받는다.

## 4. 손 oracle·barrier·제품 profile 재측정

정상 pipeline은 **실제 제품 RecordingService/Library/JobStore/ContentStore**로 실행한다. U1 LaneProxy/H/K 모델·실험 ACK를 제품 구현 대신 주입하지 않는다. fault hook은 지정 call/phase의 Event·가상 권위 clock·투명 forwarding에 한정하며 실제 SQL/append/sync/seal/예외를 그대로 수행한다. socket/실장비0·소유 TEMP 합성 파일, 출처/PPID·다른 파일 bytes 불변을 기록한다. 직접 base interpreter(`sys._base_executable`)·실제 부모와 한 hop PPID·사본 src/cwd/PYTHONPATH를 결속하고 crash child의 별도 부모/argv도 숨기지 않는다. 최소 합성 입력의 새 경계 시험과 기존 F3의7200/900 원 부하 입력 회귀를 구분하며 후자를 줄여 시간 예산을 맞추지 않는다. UI/native 승인 화면을 대신 누르지 않는다.

손 기대는 U1 코드/관측 반환에서 역생성하지 않는다. 고정 PCM `11 00`×480 같은 literal·독립 JSON/hash 식, original sequence/packet/accepted 목록, DB state/version/generation/event·immutable chunk 목록·intent 우선·ACK 순서에서 만든다. 각 오류에 전이 전후·첫 예외/type/args/identity·뒤 SQL0·cursor/connection/lease/OS owner cleanup을 코드 전에 고정한다. P04 TTL 경과·P09~14 모호 오류의 **반환/원 예외와 재호출 구분**도 문서상 계약에서 고정하고 실제 결과에 맞춰 바꾸지 않는다.

다중 barrier는 M1 grant→M2 선행 enqueue(미grant)→W0/W1 pending→M3/실제 Job/Content 요청→**M1 release 전 PCM_END**→W0/W1 grant/등록 완료→나머지 관리 순서다. retry/하위 lease 실패에도 같은 token/queue 위치가 남아야 한다. 전역 ordinal/monotonic event로 REQUEST·deadline·grant·lease/SQL/commit/release/complete·PCM·ACK를 구분한다. wait/join은 유한하고, timeout은 안전 종료이지 mutation kill oracle가 아니다. 원 반복·추가 실패·실험 준비 오류를 모두 보존하며 자동 retry0이다.

**Δ1.5는 U1에서 새로 실험한 hold 값이 아니다.** U1의 실제 정상 관리 hold 입력은0.25초였고 두 profile의 Γ/s_own/r은 각각 약0.06/0.06/0.0003초다. Δ2를 넣으면 두 트랙 필요F5>4였으며, root가 Δ1.5를 선언하면 U1 profile에서 E_max 약1.6202/1.6199초, 필요F는1트랙2/2트랙4다. 이는 산술·로컬 profile 자료이지 제품 상한이 아니다.

U2는 실제 제품의1/2트랙·실제 활성 sealer 구성을 선언하고 `n_ahead≤N_other(t₀)` 및 sealer당 outstanding≤1을 재확인한다. **s_cap은 선행 등록 한 건의 profile 서비스 상한(유한 관측에서는 개별 서비스 최대 관측값), Γ는 선행 등록 서비스의 누적합이며 Γ≤n_ahead×s_cap이다.** s_own은 자기 서비스, r은 같은 deadline 안 retry/preparation/dispatch의 누락 없는 구간으로 측정한다. event partition을 독립 대조해 잔여 r을 임의 padding하거나 Δ/Γ/자기 구간을 중복하지 않는다. 개별 서비스 최대 관측값을 미래 장치/부하의 보장 상한으로 승격하지 않는다.

**FIFO 기록 규칙:** case/profile마다 선행 등록별 service 값·`n_ahead`(실제/예산 값과 그 근거)·`s_cap_profile`·`Γ_actual=Σ선행 service`·`Γ_bound=n_ahead_budget×s_cap_profile`·자기 서비스/r의 profile 값을 나눠 기록한다. 계획/정상 profile의 보수적인 FIFO 예산은 기본적으로 **Γ_bound**로 `E_FIFO_bound=1.5+Γ_bound+s_own_profile+r_profile`, `F_required_bound=b+ceil(λ×E_FIFO_bound)`를 계산한다. 실제 Γ를 쓴 `E_actual_Γ`/필요F도 보고할 수 있지만 **관측 설명용** label을 달고 상한 Γ의 예산 판정과 섞지 않는다. 상한 계산에 쓰는 n_ahead_budget·s_own/r의 profile 범위/선택은 plan에 명시하며 실제보다 작게 잡거나 사후 선택하지 않는다. 새 measured profile·준비/실행 시간·peak FIFO free/byte·lambda/burst와 어느 Γ를 사용했는지를 봉인한다. 정상 profile과 queue/code/입력을 바꾼 mutant/limit을 섞어 상한을 맞추지 않는다.

제품의 더 느린 profile에서 FIFO4 식이 부족하면 **예산을 다시 열어 root에 보고**한다. correctness PASS와 성능 충분성을 구분하고 그 부족을 무손실 PASS로 닫지 않는다. Δ 초과·4초 limit은 FIX5 저장 계층 한계 입력으로 accepted payload/journal·rejected/QUEUE_DROP·stop/등록 ACK 대기를 정직하게 확인한다. U1의 warm FIFO4/free0·800packet/655수락145거부는 이력으로 보존하되 U2 actual이 같은 숫자라고 가정하지 않는다. 손 입력에서 실제 accepted 집합을 추적해 accepted=stored·중복/폐기0과 rejected 회계를 검사한다. queue/FIFO/byte 확대·BATCHED·FULL/ACK 완화·capture 수 제한0, 일반 장치 loss0/전원 차단 내구성 완료0이다.

**단일 변이 최대10 제안/현재 실행0:** M1 관리 commit을 root로 복귀, M2 capture 우선 grant 무력화(U1 M9의 제품 counterpart), M3 retry 중 capture pending token 제거, M4 capture readonly를 L/D 대기에 결속, M5 직전 TTL/epoch 검사 생략, M6 최종 intent/generation 검사 생략, M7 commit 예외를 무조건 성공으로 변환, M8 등록 전 stop ACK, M9 RAM debt를 durable marker 완료로 표시, M10 active lease 중 OS owner 조기 해제. 정상 control PASS와 실제 제품 call 뒤 지정 assertion FAIL로 검출하고 감사/timeout/다른 guard 실패는 MASKED/INVALID로 구분한다. 실제 span·control·target·독립 추가 site/시간 한도는 root/pB 후속 배정에서 고정한다. U1 KILLED1을 제품 kill에 합산하지 않는다.

## 5. 정확 파일·D04·gate

| 구분 | 정확 파일 | 허용 범위 |
| --- | --- | --- |
| runtime7 | `src/recoryn/storage/library.py`; `src/recoryn/storage/_coordination.py`; `src/recoryn/storage/_library_db.py`(신규); `src/recoryn/storage/chunks.py`; `src/recoryn/app/recording.py`; `src/recoryn/jobs/__init__.py`; `src/recoryn/content/store.py` | lane/arbiter/rank·권위 게시/삭제/close·capture/read/health/register 연결. 동일 canonical schema/SQL 상태 의미 유지·권한/정책 추가0 |
| 시험5 | `tests/unit/test_library_db_lanes.py`(신규); `tests/integration/test_management_commit_isolation.py`(신규); `tests/integration/test_commit_publish_races.py`(신규); `tests/integration/test_unfinished_recovery.py`; `tests/integration/test_append_fencing.py` | 새89·기존 두 observer 접점의 제한 적응. 기존 oracle/분모 약화0 |
| 문서4 | `docs/implementation/g04-management-commit-boundary.md`(신규); `docs/testing/g04-unfinished-session-cases.md` append; `docs/reviews/g04-f3-hold-review.md`(신규); `docs/collaboration/assignments.md` | 실제 결과·원 실패·예산 한계·남은 S2 및 독립 검토. 새 commit/tree·CI를 실행 전 발명0 |

p9 범위→이번 root 재배정의 p8 검토/재확인→root 채택/BASE·CI3 확정→pA 코드 전 plan/oracle 수락·구현→pB 제품/변이 검토→p9 문서/메시지 초안→p8 문서 검토→root 정확16 tree 조립→지정 Codex QA→root 인수·commit/push·동일 SHA CI3 순서다. 작성자 자기 최종 승인0이다. U1의 실제 p8 검토와 예정 pB·U2 r1의 예정 검토자를 소급 혼동하지 않고 역할 변경은 root 명시 배정으로만 한다.

내부 사본은 **①lane/수명·arbiter primitive와 손 unit 모델 ②Library/삭제/Job/Content root-yield 전체 제거 ③ChunkWriter/RecordingService 관측·health·등록·ACK 연결 ④전체 map/회귀/프로파일·문서의4단계로 작업하고 단계별 중간 보고를 필수**로 한다. 각 단계의 source hash/변경 경계·검증/남은 통합 위험을 root에 보고하며 **공개는 정확16파일 한 통합 단위 하나**, primitive 선행 공개0이다. 신규89의 author 실행은 각1회·준비 포함 누적600초를 **초기 예산 제안**으로 두며 코드 전 plan의 정확 입력/명령·child 수·전체 wall 근거를 root가 채택한다. 기존 회귀 B/정적3(Ruff check/format CI 범위·mypy)도1회, full/coverage7/offline wheel·지원 Python/CI는 정확 최종 tree gate다. 필요한 예산이 달라지면 실행 전 보고하고 oracle/분모를 줄이거나 실패 뒤 자동 반복하지 않는다.

규모는7 runtime의318 후보·신규 private module·5시험을 연결하는 **중대 규모**이며318개 모두가 SQL 수정 대상이라는 뜻은 아니다. G09a D26 공개가 우선이고, G17a/G15의 기존 동작을 재사용한다. G17b의 mode/watermark·migration/내보내기·제품 기본값 선택을 이 단위로 끌어오지 않는다. 새 file receiver·observer 추가나 canonical DDL 변화가 필요해지면 scope를 다시 닫고 root 재배정을 받는다.

**미검증/종결 조건:** BASE·CI3·기존 B node·새89의 실제 수집/실행·새 native pool/전 lease·원 BUSY/deadline 오류 매핑·TTL/epoch/모호 commit·RAM/close/crash·실제 ACK·F03 전체 적용·제품 profile·변이/full/coverage/wheel/실3.11/새CI는 NOT_RUN이다. U1 수용/이 범위안은 제품 수정 인수나 S2 종결이 아니다. owner/삭제/원본/거짓 ACK의 S0/S1 후보는 즉시 보고·중단한다. G04-F3-HOLD의 책임 root·기한 G3 성능 예산 게이트/v1 RC 전은 유지하고, 구현·독립 검토·정확 tree/CI 및 예산 한계 판정이 닫힌 뒤 root가 종결한다. Codex 한도 화면은 나타나지 않았다.
