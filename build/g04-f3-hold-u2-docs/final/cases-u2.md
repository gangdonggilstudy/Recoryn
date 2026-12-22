## 19. G04-F3-HOLD U2 — 관리 commit 경계 재설계

기준은 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`다. root 저장 공개 기록의 CI `46933008670 success3`를 읽었으며 문서 작성자의 원격 조회는0이다. runtime7+시험8+문서4=정확19파일 후보로, 구현 pA·제품 검토 pB·문서 초안 p9/검토 p8·공개 root다. 최종 작성자 입력은 FIX-R5 `fix-r5/candidate/`15파일과 report `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`다. 이 절은 BASE 뒤 append이고 §16 FIX5·§18 B안 및 원 실패를 소급 고치지 않는다. 문서1단계는 p8 `04362291…` ACCEPTABLE OPEN0이지만 이후 제품·계약 delta와 원문 조립은 별도2단계 검토 대상이다.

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

원 단계별 FAIL/INVALID XML·source/plan/hand·도구 준비/인용/집계 오류는 해당 build 폴더에 보존했다. 현재 성공을 옛 실패의 PASS로 확대하지 않는다. 위 FIX-R1 당시 작성자 보고 `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`와 후보는 후속 제출의 prior-submission에 보존돼 있으며 현재 FIX-R5 해시로 옮기지 않는다.

### FIX-R1 당시 실행과 원 독립 검토

| FIX-R1 실행 | 수집/고유 | PASS / FAIL | failure/error/skip | child wall / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규 | 89 | 89 / 0 | 0/0/0 | 102.311383 / 102.622877 |
| LF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 564.859601 / 565.592779 |
| CRLF 신규 | 89 | 89 / 0 | 0/0/0 | 102.341818 / 102.655084 |
| CRLF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 546.297369 / 546.860758 |

각 run setup/call/teardown은 각각 수집 수와 같으며 실패36은 call 단계다. LF·CRLF 각각 새 사본에서 한 번 실행했고 정적 Ruff/format/mypy PASS다. Python 파일의 CRLF 조건과 fixture/LICENSE 등 비Python 원 bytes를 구분했다. 동일 LF 정본15해시·부모 product import0·실spawn PPID·사본 origin·cwd/config·no network를 확인한 작성자 증거의 전사다. 문서 작성자가 다시 실행한 수치가 아니다.

**U2OBS17: 회귀36 FAIL은 순수 BASE에서도 같은 node·최종 assertion 위치로 실패한 선택 순서 의존 환경 상호작용**이다. codec lazy import가 no-I/O guard 안에서 발생했다. 독립 r1의 순수 BASE 공통2282도2246 PASS/36 FAIL이었다. 제품 U2의 새 회귀가 아니며 공개 CI 순서에서는 통과했다는 사실만 기록한다. 원인 해소·대상 codec 의미 목표 도달을 주장하지 않고 PASS/xfail/skip으로 바꾸지 않는다. 후속 `TEST-CODEC-ORDER-S3`(제안 ID), 책임 root/후속 Codex 배정, 영향=특정 선택 순서36 FAIL·공개 CI 순서 통과, 기한=v1 release candidate 전을 등록한다.

pB 원 r1 `4a59a42e…`는 LF 신규89 PASS/회귀2302 PASS+36 FAIL, CRLF는 각각 예정89/2338 중 collection ERROR1로 실행0이었다. raw 수집62/2311을 예정 시험 PASS로 쓰지 않는다. 원 r1의 cleanup 반례와 변이·profile은 당시 후보의 독립 증거다. FIX-R1 작성자 정정과 pB 재확인 r2/r3/r4의 입력·결과는 각각 구분한다.

### FIX-R1 당시 profile·변이

관리 기여 Δ≤1.5초와 capture 우선, `E_max=Δ+Γ+s_own+r`, `Γ≤n_ahead×s_cap`, `F≥b+ceil(λE_max)`를 각각 판정한다. 정상 주입1.0초와 실제 D 반환을 구분하며 r은 seal 시작부터의 준비를 포함한다. FIX-R1 최종 회귀의 관측 Δ 최대는 LF I09/I10 0.667231/0.615480초, CRLF 0.681757/0.667876초였다. E_max는 각1.847749/1.904811·1.829763/1.854353초, 필요F는1트랙2/2트랙4이고 실제FIFO4였다. **이 컴퓨터의 유한 profile이며 미래 장치/부하의 상한 보장은 아니다.** I11 4초는 예산 밖 저장 계층 한계·정직한 QUEUE_DROP/거부·수락 데이터 보존·drain 뒤 ACK를 보는 별도 실험이다. 무손실·정상 예산 통과로 쓰지 않는다.

원 pB r1 단일 변이10건은 **KILLED7/MASKED2/정책 감사1/SURVIVED0**이었다. RM05(owner count)는 독립 retire guard, RM07(root 안 COMMIT)은 ROOT_SQL_REENTRY guard가 먼저 막아 원 목표에 미도달했다. 두 건을 목표 KILLED로 올리지 않는다. RM10은 DDL byte 감사만의 검출이다. RM01/02는 목표 call FAIL 뒤 teardown ERROR도 원 XML에 보존했다. FIX-R1은 L18의 실제 Library close 뒤 Job 사용, L14 native fetch/close subtrace를 보강했지만 작성자 변이 실행0이며 과거 kill을 새 source에 소급하지 않는다. 재확인 변이 결과는 도착한 원문으로만 추가 결속한다.

### FIX-R2~R5와 root의 시험 계약 결정

| 이력/발견 | 실제 정정·독립 판단·원본 보존 |
| --- | --- |
| U2P-R-03 → FIX-R2 | pB r2 `ced07782…`: 원01/02 CLOSED, 새03 S2. 바깥 except의 ambient exception이 정상 body 뒤 cleanup-only 실패를 삼킴. root가 같은 여섯 지점을 local primary로 정정하도록 판정. outer-handled17 subtrace, 원 반례 FAIL→PASS와 원 source/예외 보존 |
| FIX2-OBS01/02 | BASE JobStore의 row_factory=sqlite3.Row와 Library의 같은 설정/loan 상속을 근거로 새 관측을 `tuple(row)`로 정정. OBS01은 실제 새 시험 FAIL, OBS02는 실행 전 정적 지적이므로 실패 재현으로 세지 않음. hand 상태/제품 반환을 역생성하지 않음 |
| FIX2-CONT-01 → FIX-R3 | CRLF 회귀에서 `chunks()`가 남은 target fence에 거부된 새 D08 실패. U2S4-03 이후 capture 외 공개 입장에도 공통 try-only root/S·별도 R·1초 예산/재시도0 재조정을 결속 |
| FIX3-OBS01 | 상태 기대를 BASE `_seal_loop`/`_mark_interrupted`의 INTERRUPTED/v2 전이로 정정. 제품 관측 결과에 기대를 맞춘 것이 아니며 `fix-r3/base-state-proof.json`의 BASE source 근거·원 FAIL 보존 |
| FIX3-CONT-01 / 계약 결정① | LF 신규89의 P10/P11/P13/P14 네 실패에서 root가 후속 공개 호출 계약을 재판정. P10/13/14는 재조정 후 진행, 미확정이면 거부로 적응. P11은 원 read-error/closed 부정 유지 |
| ADAPT-REG-01 / 계약 결정② → FIX-R4 | 다른 target fence가 전역 권위 무효화/검증·목록을 막는 새 S2. root가 target 단위 원칙·명시 none/best_effort를 채택.9함수16지점과 durable SQL·원 오류 채널 보존. blanket strict 재조정으로 되돌리지 않음 |
| R4OBS01 | 실제 목록 SQL이 _SQLAccess.materialize를 통해 실행되는 후보의 실제 호출 근거로 observer만 정정. 원목표 통과 뒤 관측 누락 FAIL을 보존하고 정상 함수/SQL/결과 위임 |
| pB r3 / U2P-R-04 S1 → FIX-R5 | 원01~03 CLOSED, 새04: COMMIT/rollback effect 전 오류 뒤 M transaction 잔존을 다음 요청 중첩으로 오인해 committed 행 없는 성공 반환. 순수 BASE counterpart는 다음 쓰기를 거부. 논리 fence와 native debt·명시 frame 분리, 새 loan 전 rollback/recheck 또는 업무 SQL0 거부 |
| FIX5-OBS01 | repair의 committed 행 단언 뒤 빈 coordinator snapshot tuple을 list와 비교한 관측 오류. snapshot 원 구현/annotation 근거로 `[]` 두 곳만 `()`로 정정. 정정 전 false-success oracle·원 FAIL/XML 보존 |

**계약 결정①**의 근거는 fleet `2026-12-03T02:32Z` U2 VERDICT다. 원 실패 COMMIT primary identity와 FINALIZED/v4/g5·pending1·event/media/CAS 손 기대는 유지하되, P10/P13/P14의 후속 `get_session`은 R committed snapshot·권위/owner/instance/epoch/삭제·동일 stamp를 확인하면 진행한다. P14는 restart/fresh identity/멱등 후속까지 확인한다. P11은 실제 R read-error와 close-after-R의 원 부정 기대를 유지한다. P10에1초 초과·동시 새 fence stamp의 부정 subtrace를 추가했다. 무조건 거부 기대를 바꾼 **명시 계약 적응**이지 “기존 모든 단언 무수정”이 아니다.

**계약 결정②**의 근거는 fleet `2026-12-03T02:59Z` U2 VERDICT다. target이 없는 전역 진입에서 다른 target의 S/ACK 재조정을 강요하지 않는다. none11지점(상태1·무효화1·verify7·catalog1·management history1), best_effort5지점(sessions_page1·pending_deletions2·inventory1·private transaction compatibility1)으로 총9함수/16지점이다. optional repair의 Exception만 격리하고 BaseException·원 목록 SQL/journal 오류는 전파한다. 미재조정 target의 durable 값을 RAM-only tuple/빈 값으로 만들지 않는다.

공통 target 재조정은 root/S try-only·R timeout0·공유1초 monotonic 예산·재시도0이며 초과/미확정이면 원 거부와 stamp를 유지한다. 이 예산은 **native I/O를 선점 취소하는 hard timeout이 아니다.** native debt는 별도다. R이 committed tuple로 논리 fence를 풀어도 native cleanup 완료가 아니다. FIX-R5의 L14 repair/refuse/control/nested는 성공 반환이면 독립 R 행 존재, 정리 실패면 같은 원 오류·업무 SQL0/행 없음, 같은 loan/token 정상 중첩의 BEGIN/COMMIT 각1을 손 oracle로 삼았다. 원 P12의 rollback 완료 후 주입과 새 effect 전 주입을 구분한다.

위 계약 판단은 pB r3에서도 채택 설계·BASE 공개 조회 의도와 양립한다고 확인했지만, 그때 새 U2P-R-04 S1 때문에 전체 판정은 CHANGES_REQUESTED였다. 작성자 FIX-R5만으로 S1 CLOSED를 선언하지 않는다. ADAPT-TOOL-CACHE01의 공유 Ruff cache 쓰기는 root가 별도 인수한 범위 이탈 기록이며 이후 정적 cache는 소유 폴더로 고정했다. 문서 작성자의 공유 쓰기는0이다. ADAPT 회귀의 미종결 자식 process 종료·원 XML/returncode도 원 보고에 남아 있고 정상 종료/ACK로 소급하지 않는다.

### FIX-R5 최종 작성자 실행

| 실행 | 수집/고유 | PASS / FAIL | error/skip/xfail | child wall / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규89 | 89 | 89 / 0 | 0/0/0 | 103.667444 / 103.977467 |
| CRLF 신규89 | 89 | 89 / 0 | 0/0/0 | 103.073141 / 103.378394 |
| CRLF 회귀2338 | 2338 | 2302 / 36 | 0/0/0 | 558.113267 / 558.883526 |
| CRLF 민감4모듈 반복1회 | 288 | 288 / 0 | 0/0/0 | 370.083384 / 370.554888 |

FAIL36은 call failure36이며 error0와 구분한다. 순수 BASE 동일 ID·최종 assertion 위치·E 문구 대조가 유지된다. 신규89/회귀2338 교집합56·고유합2371, 반복288과 named subtrace는 formal 분모86+감사3를 늘리지 않는다. FIX-R4의 민감4모듈 CRLF 반복3회 각288 PASS는 당시 R4 결과이고 위 R5 반복1회로 소급하지 않는다. 현재 R5의 LF 회귀2338은 실행하지 않았으며 과거 R1의 LF 성공/실패 수치를 옮기지 않는다.

같은 R5의 Ruff/format/mypy(src/scripts/packaging)는 LF·CRLF 각각PASS다. archive469+후보15/비소유458·Python-only 줄끝 변환·사본 origin/실spawn/PPID/cwd/config·전후 raw/LF를 작성자 증거로 결속했다. 문서 작성자가 제품이나 probe를 실행한 결과는 아니다. before-debt-r1은0 PASS/1 FAIL, 정정 후 after-debt-r1은 관측 오류0/1, 순수 관측 정정 후 after-debt-r2는1/0이었다. 원 FAIL을 지우지 않는다.

| R5 run/행 | 관측 관리 Δ 최대(s) | E_max(s) | 필요/실제 F |
| --- | ---: | ---: | --- |
| LF 신규 I09/I10 | 0.667342 / 0.663448 | 1.834164 / 1.852305 | 2/4 · 4/4 |
| CRLF 신규 I09/I10 | 0.667534 / 0.663662 | 1.838566 / 1.847930 | 2/4 · 4/4 |
| CRLF 회귀 I09/I10 | 0.657366 / 0.666506 | 1.853351 / 1.843713 | 2/4 · 4/4 |
| CRLF 민감4모듈 I09/I10 | 0.640867 / 0.673850 | 1.868626 / 1.837788 | 2/4 · 4/4 |

주입hold1.0과 실제 기여Δ≤1.5/FIFO·capture 추월0을 별도로 판정했다. 같은 capability의 seal 포함 E_max와 Γ_bound/s_own/r를 clamp하지 않았다. 유한 로컬 관측이며 미래 부하/장치·native I/O의 보장 상한이 아니다. I11 4초 한계/거부·QUEUE_DROP·수락 데이터/ACK 경계는 정상 무손실 보장이 아니다.

### 독립 재확인과 변이 계보

| 판정/대상 | 실제 검증과 변이 | 한계·원 결과 |
| --- | --- | --- |
| r1 `4a59a42e…` / R4 최초 | KILLED7·MASKED2·정책감사1, LF89/2338 실행·CRLF 수집 ERROR | 원01/02 S2 CHANGES_REQUESTED. RM05/RM07 원 목표 미도달 |
| recheck-r2 `ced07782…` / FIX-R1 | LF/CRLF89 PASS, 원cleanup·scalar/bootstrap7 PASS·handled-outer 반례FAIL. 새 변이 KILLED3·정책감사1, 원MASKED 보호2 재확인은 별도 | 원01/02 CLOSED·새03 S2. 회귀2338은 이 재확인에서 미실행 |
| recheck-r3 `8122358f…` / FIX-R4 | LF89/CRLF89 PASS, CRLF2338=2302/36, CRLF 민감288 PASS·cleanup12 PASS. 변이 KILLED3/MASKED2/INVALID1 | 원01~03 CLOSED·새04 S1. M01(P10) barrier 미도달 MASKED, M05 독립deadline guard에 MASKED, M06 잘못된 ambient recipe는INVALID |
| FIX-R5 작성자 M01 / D08 | 원 단일 span·L01 control PASS→D08 공개 target 재조정 생략 assertion 직접FAIL, KILLED1 | 원 P10 MASKED 보존. 승인된 이1건만 실행했고 독립 pB r4의 결과로 쓰지 않음 |
| recheck-r4 `e8a49128…` / FIX-R5 | LF/CRLF 신규89 PASS, 원반례2+추가8의 최초실행9 PASS/1 harness INVALID·올바른frame 단독1회PASS. 단일변이4 KILLED | RECHECKED_ACCEPTABLE OPEN0·U2P-R-04 CLOSED. root 후보15 인수. 회귀2338/288·전체QA/CI는 이 재확인에서 미실행 |

각 변이는 단일 span/정역복구·정상 control·실제 첫 실패와 목표 도달을 구별했다. 과거 서로 다른 source의 kill 수를 최종 source의 합계로 쓰지 않는다. pB r3의 M06 INVALID를 SURVIVED/kill로 바꾸지 않으며 원 runtime target FAIL 수와 의미 kill 수는 별도다.

### 재확인 r4의 종결 근거와 관측 한계

원 독립 native-debt 반례2행의 bytes와 성공 반환→독립 R의 committed 행 존재 oracle를 유지했다. 추가6행은 Library M / Job L / Content L × rollback 원 예외·정상반환/no-effect다. 모두 실제 transaction을 남긴 연결에서 loan body/업무 SQL0 거부, 같은 OSError 또는 정확 TRANSACTION_CLEANUP_PENDING, native 부채 유지와 주입 해제 후 실제 rollback/재사용을 확인했다. 공개 Job/Content callback 전체를 이6행으로 대체한 검증은 아니다.

frame은 같은 loan/thread/request token의 깊이1→2→1→0, 다른 실제 thread의 SQL_LOAN_OWNER_INVALID·다른 pending request의 TRANSACTION_OWNER_MISMATCH를 확인했다. legacy 같은 connection 중첩/다른 실제 connection 거부·종료 후 threadlocal None도 확인했다. 최초 frame 표본은 root 안 coordinator.request로 ROOT_SQL_REENTRY에 막혀 **9 PASS/1 call FAIL(harness INVALID1)**이었다. 요청 생성/finish만 root 밖의 올바른 선행조건으로 바꾼 새 사본에서 단독1회 PASS했다. 원 실행을10 PASS로 바꾸지 않았고 자동 retry로 세지 않는다.

r4 LF89/CRLF89는 각각89 PASS·error/skip0, 부모 wall106.228/107.212초였다. 최초10행 표본3.812초와 올바른frame 단독3.617초를 구별한다. 정적 Ruff/format/mypy는 모두exit0이다. 다음4변이는 control L01 PASS→실제 목표 call assertion FAIL이고 정역복구/원 raw를 확인했다.

| r4 변이 | 목표/검출 의미 | 판정 |
| --- | --- | --- |
| M01 target entry repair 생략 | D08 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS | KILLED. 원 r3 M01/P10 barrier MASKED 이력은 그대로 |
| M02 fresh-loan 실제 rollback만 생략 | L14 repair 양성 실패. 재확인이 남아 안전하게 거부해도 필요한 회복을 잃음 | KILLED |
| M03 rollback 뒤 native 재확인 제거 | 독립 library/no-effect, CLEANUP_BEFORE_LOAN_BODY | KILLED |
| M04 fresh write-loan debt guard 전체 생략 | 같은 no-effect 목표, loan body 진입 금지 | KILLED |

4 KILLED·MASKED/감사만/SURVIVED/변이INVALID0이며 앞선 harness INVALID1과 섞지 않는다. source 전체 ambient 호출0과 DDL/권위·전역 정책/Δ gate 불변을 확인한 범위다. 실제 디스크 장애·모든 rollback/close 실패 전수·native I/O hard timeout 보장은 아니다.

마지막 원문 raw SHA256은 `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다. root가 FIX-R5 후보15를 제품 후보로 인수했고 U2P-R-01~04는 독립 검토 이력상 CLOSED다. 작성 시점 미완료: p8 최종 문서 검토·정확19 tree QA/full/coverage7/wheel·실제3.11/새 CI·실장비·음성·모델·vault·전원 장애 검증. **G04-F3-HOLD OPEN_S2 유지**, 해소 후보 이 단위 공개 예정이며 정확 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 공개 inspector는 별도 U0 PARTIAL·UD-INSPECTOR-01 사용자 결정 대기/P1 HOLD다.
