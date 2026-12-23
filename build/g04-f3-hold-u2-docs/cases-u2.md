## 19. G04-F3-HOLD U2 — 관리 commit 경계 재설계

기준은 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`다. root 저장 공개 기록의 CI `46933008670 success3`를 읽었으며 문서 작성자의 원격 조회는0이다. runtime7+시험8+문서4=정확19파일 후보로, 구현 pA·제품 검토 pB·문서 초안 p9/검토 p8·공개 root다. 이 절은 BASE 뒤 append이고 §16 FIX5·§18 B안 및 원 실패를 소급 고치지 않는다.

### 계약·손 oracle

관리 SQLite transaction을 root 밖의 소유 connection/lane으로 분리하고 capture 우선 arbiter를 적용한다. PER_BLOCK/FULL·원 ACK·F3 동시 관리·단일 단조 등록 deadline·authority receipt는 유지한다. [관리 commit 경계](../implementation/g04-management-commit-boundary.md)에 lane/rank/연결 수명·commit 불명 fence·별도 R snapshot·진입 재조정을 설명했다. G15 선행 결과와 구별하며 예산 밖 저장 지연은 FIX5 저장 계층 한계다. G04-F3-HOLD는 **OPEN_S2**, 해소 후보 공개/같은 SHA CI 성공 뒤 다음 기록 단위에서 종결한다.

| 분할 | 기능 수 | 독립 기대/핵심 입력 |
| --- | ---: | --- |
| L lane | 24 | 소유·thread/identity·중첩/rollback/readonly/close·실제 store 연결 수명. L14 fetch-primary/cleanup, L18 owner 수명 subtrace 포함 |
| A arbiter | 12 | capture 우선/FIFO·같은 token/deadline·rank/하위 try 실패 역반납·foreign owner/run/capability 거부 |
| D deadline | 12 | prepare/D/H/K/C의 단일 원 deadline, permit/native 출처, 실제 production BUSY5와 명시 주입 extended LOCKED262 분리 |
| I isolation | 14 | BEGIN/UPDATE/COMMIT barrier 동안 PCM·readonly 진행, 실제 worker ACK/health debt, 1·2트랙 profile 및 4초 한계 |
| P publication | 24 | TTL/epoch/삭제/COMMIT 전후·RAM 반영/close·crash cut·별도 R committed tuple/event 재조정 |
| 감사 | 3 | 손 literal/선택 목록, F03 map·rank/밖 양성 관측, BASE 회귀·기존 API/DDL/원 oracle 대조 |

합계 **기능86+감사3=89**다. 파일별37/27/25와 formal 분모는 유지하고 named subtrace·내부 call·phase를 새 고유 ID로 세지 않는다. 신규89와 최종 회귀2338은56개 중복, 고유합2371이다. 회귀에서 신규를 뺀 순수 BASE 공통 집합은2282다. 선택 수를 단순 더해2427개의 독립 검증이라고 쓰지 않는다.

기대는 채택 설계 r3·scope r2·선고정 plan/손 literal·BASE 상태 전이/표준 hash 식에서 온다. 제품 반환을 역생성하지 않는다. 최초 `hand-oracle.json`의 HISTORY_R1_ONLY 기대와 plan r1~r4/후속 손 자료는 계보별로 보존한다. **U2PLAN04**는 BASE의 필수 FINALIZING 전이를 복원해 direct FIN v3/g4→v4/g5로 정정했다. **U2OBS10**은 direct FIN(I01~06), health의 g+1(I07), 실제 health-aware finalize_unfinished(I09~11)의 FINALIZED v4/g6을 BASE 전이로 손 유도했다. pB는 BASE `library.py:1554~1563,1994~2344,2794~2851`로 대조했다. 원 손식 실패를 현재 기대로 소급하지 않았다.

U2-AM1은 root가 허용한 Library private 접점 관측 적응이다. 전수 목록에서 A=실제 production connection으로 충실한 private 위임, B=같은 입력/원 예외·상태 oracle를 유지한 observer 적응을 나눴다. BadClose·authorizer·내장 child hook·RootHoldMeter 등이 해당하며 Job/Consent의 unrelated private 접점을 함께 바꾸지 않았다. 최종 기존 함수12개 적응과 추가 시험3개 때문에 원16에서 **19파일**이 됐다. 공개 API/분모/기대 약화 허가가 아니다.

### 단계별 이력과 실패 보존

| 단계/발견 | 정정과 보존 경계 |
| --- | --- |
| 설계 HOLDD-01 | 단일 관리 Δ와 전체 E를 분리. root의 과한 `≤Δ+자기 서비스` 표현을 정정한 r3·pB 재확인 뒤 채택 |
| U1 PARTIAL | F01 readonly 진행/우선 grant/F02 두 순서/M9는 수용, F03은318 multiset/307 고유 map 정적 증거. root Δ를1.5초로 채택. 제품 통합·모든 interleaving 완료 아님 |
| ① primitive | production BASE native BUSY5 선행 probe, private lane/arbiter와 손 unit 준비. 원 archive/정적 INVALID 보존 |
| ② 연결·권위 | U2-AM1/수명·별도 R 재조정·closed 우선·BASE 손식 정정. 중간1224 PASS는 해당 당시 후보의 결과 |
| ③ 실제 capture | 단일 deadline/health try-only·RAM QUEUE_DROP의 원 CAS/event 저장·충실 RLock observer·실제 seal 포함 profile. 원1251의8 FAIL과 r7 신규27/중간1251 PASS를 별도 보존 |
| U2S4-01 | health COMMIT 뒤 root try 실패 fence의 control 재조정. 실제 committed 결과와 미확정 원 호출을 구별 |
| U2S4-02 | Library/JobStore 생성자 DDL SQL bytes 복원. 의미상 동등한 공백 변경도 FP/quota 기대 변경으로 덮지 않음 |
| U2S4-03 | stop/control 입장 경계 일관화. 실제 fence 뒤 drain·ACK→S/R 재조정→원 `_live`/admission. 정정 전 실제 call FAIL/후 실제 PASS, 초기 barrier 미도달 실험은 반례로 세지 않음 |
| U2P-R-01 | pB r1 CRLF loader hash로 collection ERROR. FIX-R1은 고정 LF 정본31430B·CR0·SHA d810bd64…와 실제 raw 출처를 분리. 원 CRLF ERROR 보존 |
| U2P-R-02 | pB의 실제 native fetch primary가 close secondary에 덮인 call FAIL. FIX-R1은 scalar/materialize/executemany/durable-check·bootstrap 정리의 primary 보존을 감사/정정. 실제 native 오류와 주입 close 오류 분리 |
| FIX1-STATIC01/META01 | 초기 mypy 변수 충돌은 실행 전 정정, L14/L18을 회귀에도 있다고 잘못 센 후단 집계 오류는 원본 보존 뒤 범위별 감사만 정정. 제품 재실행으로 집계 오류를 덮지 않음 |

원 단계별 FAIL/INVALID XML·source/plan/hand·도구 준비/인용/집계 오류는 해당 build 폴더에 보존했다. 현재 성공을 옛 실패의 PASS로 확대하지 않는다. 최종 작성자 보고는 `build/g04-f3-hold-u2-implementation/report.md` raw `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`, 최종 후보는 `fix-r1/candidate/`의15파일이다.

### 최종 작성자 실행과 원 독립 검토

| FIX-R1 실행 | 수집/고유 | PASS / FAIL | failure/error/skip | child wall / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규 | 89 | 89 / 0 | 0/0/0 | 102.311383 / 102.622877 |
| LF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 564.859601 / 565.592779 |
| CRLF 신규 | 89 | 89 / 0 | 0/0/0 | 102.341818 / 102.655084 |
| CRLF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 546.297369 / 546.860758 |

각 run setup/call/teardown은 각각 수집 수와 같으며 실패36은 call 단계다. LF·CRLF 각각 새 사본에서 한 번 실행했고 정적 Ruff/format/mypy PASS다. Python 파일의 CRLF 조건과 fixture/LICENSE 등 비Python 원 bytes를 구분했다. 동일 LF 정본15해시·부모 product import0·실spawn PPID·사본 origin·cwd/config·no network를 확인한 작성자 증거의 전사다. 문서 작성자가 다시 실행한 수치가 아니다.

**U2OBS17: 회귀36 FAIL은 순수 BASE에서도 같은 node·최종 assertion 위치로 실패한 선택 순서 의존 환경 상호작용**이다. codec lazy import가 no-I/O guard 안에서 발생했다. 독립 r1의 순수 BASE 공통2282도2246 PASS/36 FAIL이었다. 제품 U2의 새 회귀가 아니며 공개 CI 순서에서는 통과했다는 사실만 기록한다. 원인 해소·대상 codec 의미 목표 도달을 주장하지 않고 PASS/xfail/skip으로 바꾸지 않는다. 후속 `TEST-CODEC-ORDER-S3`(제안 ID), 책임 root/후속 Codex 배정, 영향=특정 선택 순서36 FAIL·공개 CI 순서 통과, 기한=v1 release candidate 전을 등록한다.

pB 원 r1 `4a59a42e…`는 LF 신규89 PASS/회귀2302 PASS+36 FAIL, CRLF는 각각 예정89/2338 중 collection ERROR1로 실행0이었다. raw 수집62/2311을 예정 시험 PASS로 쓰지 않는다. 원 r1의 cleanup 반례와 변이·profile은 당시 후보의 독립 증거다. FIX-R1 작성자 정정과 pB 재확인 결과는 별개이며, 재확인 원문 도착 전에는 검토 문서 후보를 만들지 않는다.

### profile·변이·수락 경계

관리 기여 Δ≤1.5초와 capture 우선, `E_max=Δ+Γ+s_own+r`, `Γ≤n_ahead×s_cap`, `F≥b+ceil(λE_max)`를 각각 판정한다. 정상 주입1.0초와 실제 D 반환을 구분하며 r은 seal 시작부터의 준비를 포함한다. FIX-R1 최종 회귀의 관측 Δ 최대는 LF I09/I10 0.667231/0.615480초, CRLF 0.681757/0.667876초였다. E_max는 각1.847749/1.904811·1.829763/1.854353초, 필요F는1트랙2/2트랙4이고 실제FIFO4였다. **이 컴퓨터의 유한 profile이며 미래 장치/부하의 상한 보장은 아니다.** I11 4초는 예산 밖 저장 계층 한계·정직한 QUEUE_DROP/거부·수락 데이터 보존·drain 뒤 ACK를 보는 별도 실험이다. 무손실·정상 예산 통과로 쓰지 않는다.

원 pB r1 단일 변이10건은 **KILLED7/MASKED2/정책 감사1/SURVIVED0**이었다. RM05(owner count)는 독립 retire guard, RM07(root 안 COMMIT)은 ROOT_SQL_REENTRY guard가 먼저 막아 원 목표에 미도달했다. 두 건을 목표 KILLED로 올리지 않는다. RM10은 DDL byte 감사만의 검출이다. RM01/02는 목표 call FAIL 뒤 teardown ERROR도 원 XML에 보존했다. FIX-R1은 L18의 실제 Library close 뒤 Job 사용, L14 native fetch/close subtrace를 보강했지만 작성자 변이 실행0이며 과거 kill을 새 source에 소급하지 않는다. 재확인 변이 결과는 도착한 원문으로만 추가 결속한다.

작성 시점 미완료: pB 재확인·p8 문서 검토·정확19 tree QA/full/coverage7/wheel·실제3.11/새 CI·실장비·음성·모델·vault·전원 장애 검증. **G04-F3-HOLD OPEN_S2 유지**다. 공개 inspector는 별도 U0 PARTIAL·UD-INSPECTOR-01 사용자 결정 대기/P1 HOLD이며 이 제품 경계 수정으로 대신 승인하지 않는다.
