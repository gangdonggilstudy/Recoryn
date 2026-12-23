# G04-F3-HOLD U2 제품 검토 기록

이 단위는 D27 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 runtime7·시험8·문서4=19파일이다. 구현 pA·비작성자 제품 검토 pB·문서 초안 p9/검토 p8·최종 판정/공개 root(D04)다. 원 r1과 재확인 r2/r3/r4는 서로 다른 후보 hash의 기록이며 원 S1/S2 발견·실패를 후속 판정으로 덮지 않는다. G04-F3-HOLD의 OPEN_S2는 정확 tree·새 CI 성공 뒤 다음 단위의 종결 기록 전까지 유지한다.

설계·선행 근거(모두 로컬 증거 경로는 inline code):

- 선택지 `build/g04-f3-hold-options/memo.md` 4cfe5f98…·root 결정 0f355ce2…: 관리 전용 connection/준비·게시 분리 방향 채택. 단순 상한 확대·내구성 완화가 아니다.
- 설계 `build/g04-f3-hold-design/design-r3.md` 7e29c700…·adopted cc33868e…: p9 작성, pB r1 7495ada8… HOLDD-01 → root 판정080c2086…/d3e2422f…의 전체 상한 표현 정정 → pB c4a16d01… RECHECKED. Δ 관리 기여와 전체 E_max 구분.
- U1 `build/g04-f3-hold-u1/report.md` 558ceddc… PARTIAL(pA), 비작성자 p8 `build/g04-f3-hold-u1-review/report.md` bd599b09… ACCEPTABLE, root 판정53a719f2…: F01/우선 grant/F02 두 순서/M9 수용·Δ1.5초, 전수 runtime/ACK/오류 입증은 후속.
- 범위 `build/g04-f3-hold-u2-scope/proposal-r2.md` 29eff15f…·adopted57c9d84e…: p9 작성, p8 r1 64f5e163… U2R-01 → fd49e2da… RECHECKED. U2-AM1은 기존 private 접점 관측 적응을 허용해 시험 파일 수를 늘린 root 결정이다.
- plan `build/g04-f3-hold-u2-plan-review/report.md`와 `recheck-r3.md` 0a0084ab…: pB 비작성자 검토, U2P-01 계획상 정정. plan r3 e00cb4f8…/r4 ed4a4f30…, U2PLAN04·U2OBS10의 BASE 손식 정정은 원 자료와 함께 보존했다.
- 최종 작성자 `build/g04-f3-hold-u2-implementation/report.md` f706ed4e…·seal04a27072…·후보 `fix-r5/candidate/`15파일: LF/CRLF 신규89 PASS, CRLF 회귀2302 PASS/36 BASE 동일 FAIL, 민감4모듈CRLF1회288 PASS. 자기 최종 승인0이다. FIX-R1~R4 제출과 각 실패·원문은 fix-r2~r5의 prior-submission 및 원 경로에 남아 있다.
- root의 두 시험 계약 결정은 `build/orchestrator-watchdog/fleet-events.log`의 `2026-12-03T02:32Z`와 `02:59Z` U2 VERDICT다. P10/P13/P14의 후속 조회는 재조정 후 진행/미확정 거부, P11 부정은 유지한다. 전역 진입은 target 단위 none/best_effort 명시 정책으로 하고 다른 target fence 때문에 전체 진입을 거부하지 않는다. 단순 관측 적응과 구별했다.
- 문서1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0은 당시 후보3건·행·메시지에 한정하며 이번 계약/제품 delta와 검토 원문4건 조립의 재검토를 대신하지 않는다.

## 제품 판정과 root 최종 제품 후보 인수

| 원문 | 해당 시점 판정·요지 |
| --- | --- |
| r1 report `4a59a42e…` | CHANGES_REQUESTED, U2P-R-01 CRLF loader·02 native fetch primary S2 두 건. 원 K7/MASKED2/정책1·CRLF collection ERROR 보존 |
| recheck-r2 `ced07782…` | CHANGES_REQUESTED, 원01/02 CLOSED·새03 S2(ambient handled exception이 cleanup-only 오류를 삼킴). 별도 K3/정책1·원 bootstrap 반례FAIL |
| recheck-r3 `8122358f…` | CHANGES_REQUESTED, 원01~03 CLOSED·새04 S1(native transaction 잔존의 미저장 성공). 두 시험 계약 결정과 양립함을 확인했지만 전체수락은 불가. K3/MASKED2/INVALID1 보존 |
| recheck-r4 `e8a49128…` | RECHECKED_ACCEPTABLE OPEN0, 원04 CLOSED·새발견0. 원반례2·owner별6행·frame 소유/중첩·LF/CRLF89·KILLED4. 최초 frame 표본 harness INVALID1과 올바른 선행조건의 단독PASS를 구분 |

root는 이 마지막 판정과 pA report f706ed4e…/seal04a27072…를 근거로 `fix-r5/candidate/`15파일을 이 단위 최종 제품 후보로 인수했다(이번 G04-F3-HOLD-U2-DOCS-FINAL 배정). root의 앞선 계약 결정① P10/13/14 재조정 후 진행·P11 부정 유지, 결정② 전역 target 단위 none/best_effort 원칙은 fleet의 원 판정대로 기록하며 신규01~04의 수정을 단순 관측 정정으로 축소하지 않는다. 제품 후보 인수는 문서/정확 tree/새 CI·공개 승인이나 G04-F3-HOLD 종결을 대신하지 않는다.

네 원문의 raw SHA256은 순서대로 `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e`, `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`, `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`, `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다. 마지막 경로는 `build/g04-f3-hold-u2-product-review/recheck-r4.md`이며 생성기에 명시 인자로 전달해 확인한다. 각 원문을 byte 그대로 결속하고 build Markdown 링크를 만들지 않는다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.


게시 재확인: `build/g04-f3-hold-u2-product-review/recheck-r4.md` / raw SHA256 `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` / 첫 상태 RECHECKED_ACCEPTABLE.



## Product review R1 - verbatim

**CHANGES_REQUESTED — S2 OPEN 2건(U2P-R-01/02), S0·S1·S3 OPEN 0건.**

pA 작성 최종 `stage-4-r4/candidate/`의 비작성자 검토다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`이며, 공유 파일·Git·배정표·다른 pane·제품 후보는 수정하지 않았다. root의 최종 채택과 G04-F3-HOLD 종결을 대신하지 않는다. 아래 `build/` 증거는 로컬 보존 자료이며 공개 저장소 링크가 아니다.

**U2P-R-01 / S2 OPEN — LF raw 해시를 강제해 CRLF에서 신규 모듈 수집이 중단된다.**

근거: `tests/integration/test_management_commit_isolation.py:37`. `_load_publish_hand`가 형제 `test_commit_publish_races.py`의 `read_bytes()`를 LF 해시 `d810bd64a3b9d129df4c920ee6bd7745d2ee7536b925bec384c8d21cc7364432`와 대조한다. 같은 파일의 CRLF raw는 32249B / `d8a4b7e083ef0761bc6bf2842a5ce9503928fa0cd5cf55494ba3ff3c1bbf652f`이고, CRLF→LF 뒤에는 원 31430B/해시와 정확히 같다. CRLF 신규·회귀 실행 모두 이 단언의 실제 collection ERROR였다. 기대·후보를 고치거나 수집 성공으로 처리하지 않았다.

최소 정정안: 이 텍스트 모듈의 LF canonical bytes를 해시하고 물리 raw 출처는 별도로 기록한다. 원 LF blob에 CR이 없음을 선고정하여 내용 변경 검출을 유지한다. 프로젝트 전체 줄끝 정책 변경은 필요하지 않다. 수정 뒤 CRLF 수집/실행은 별도 재배정이 필요하다. 증거: `crlf-new89/`, `crlf-regression2338/`, `crlf-hand-binding-static.json`.

**U2P-R-02 / S2 OPEN — cursor cleanup이 실제 native fetch primary를 덮는다.**

근거: `src/recoryn/storage/_library_db.py:984`의 `_SQLAccess.materialize`, 특히 `:990`의 무조건적인 `finally: cursor.close()`. 실제 stdlib SQLite memory 연결에서 둘째 행의 식 평가가 native `OperationalError("user-defined function raised exception")`, code1을 발생시키게 했다. 투명 cursor wrapper는 원 fetch를 그대로 호출하고, 실제 cursor.close 완료 뒤에만 명시적인 보조 `OSError`를 주입했다. 정상 close 대조는 원 native 객체를 전파했지만, 이중 장애에서는 보조 OSError가 전파되어 `NATIVE_FETCH_PRIMARY_MUST_SURVIVE_SECONDARY_CLOSE`가 실제 call FAIL했다. native primary가 `__context__`에 남는 것으로 같은 객체/오류 채널 보존을 대신할 수 없다. 주입한 보조 오류를 production에서 관측한 native close 오류라고 주장하지 않는다.

최소 정정안: fetch primary를 보관하여 close 오류는 primary의 보조 정보로만 남기고, primary가 없는 close-only 실패만 전파한다. 같은 모양의 `_DatabaseOwner._scalar`(`:727~732`) 등도 함께 감사하고 동일한 결정적 이중 장애 회귀를 결속한다. `_scalar`의 이중 장애는 이번에 직접 실행하지 않았다. 이는 U2-D06 및 손 CLEAN의 primary/cleanup 우선순위 위반이다. 증거: 코드 전 `cleanup-probe-plan.md`, `cleanup-counterexample/`(control PASS / target assertion FAIL, 3.821초), `retained-observations/cleanup-counterexample/`.

**실행과 BASE 대조**

독립 runner로 물리 Python3.13.1을 직접 spawn하고 PPID=parent, cwd/rootdir/pyproject/PYTHONPATH, 사본 src import와 raw 해시를 확인했다. 부모 product import0, offscreen, `-I -B`, ResourceWarning error, cacheprovider 차단, 전용 basetemp, socket audit 거부를 적용했다. BASE archive 469개는 먼저 raw 동일성을 확인했다. 후보는 기존11+신규4, 비overlay458이다. LF는 archive raw를 유지했고 별도 CRLF 조건에서만 Python 파일 줄끝을 바꿨다. fixture·LICENSE 등은 변환하지 않았다. 각 사본의 입력 raw 전후 동일, 자동 retry0이다.

| 독립 실행 | 실제 수집 | call PASS/FAIL | XML failure/error/skip | 부모 wall 초 |
|---|---:|---:|---:|---:|
| LF 신규 | 89 | 89/0 | 0/0/0 | 103.749 |
| LF 회귀 | 2338 | 2302/36 | 36/0/0 | 508.746 |
| CRLF 신규(예정89) | 62 | 실행0 | 0/1/0 | 4.032 |
| CRLF 회귀(예정2338) | 2311 | 실행0 | 0/1/0 | 5.629 |
| 순수 BASE 공통 | 2282 | 2246/36 | 36/0/0 | 241.350 |

CRLF XML은 수집 오류 testcase 하나를 담은 완결 문서이며, 예정 시험이 실행된 것이 아니다. 정상 LF·BASE는 setup/teardown 전부 PASS다. LF의 36 FAIL은 순수 BASE 및 작성자 R4와 **node 집합·최종 assertion 위치가 전부 동일**했다. 이들을 PASS/xfail/skip으로 바꾸지 않았다. 그 밖 LF 선택의 신규 실패는 없었다. 신규89와 회귀2338은 56개 중복, 고유 합2371이며 회귀에서 신규를 뺀 집합이 순수 BASE2282와 같다. 원 86기능+감사3 및 formal 분모를 늘리지 않는다. `selection-audit.json`, `evidence-summary-r2.json`에 집합·phase·XML·출처와 raw SHA를 보존했다.

**설계·시험 정적 대조**

`_WriteCoordinator.try_acquire`의 같은 mutex 안 capture 우선 선택, D 선행 H/K/C try-only와 역반납·같은 request/deadline 재대기, register adapter만의 permit-origin code5 변환을 확인했다. Job/Content는 자기 owner/연결의 close를 유지하고 공개 method signature는 유지한다. AST 비교의 `Library.register_chunk.attempt` 이동 표시는 중첩 private 함수의 이동이며 공개 signature 변경이 아니다. 별도 R transaction의 committed tuple/event 관측, closed 우선과 instance/epoch·삭제·fence stamp 재검사, 실제 drained controller의 ACK 기반 진입 재조정을 읽기 대조했다. generic H를 full-audit/capture 권위로 승격하지 않는다. unknown commit의 원 호출을 자동 성공으로 바꾸는 경로는 확인하지 못했다.

기존 runtime6의 CREATE TABLE/INDEX/TRIGGER literal multiset은 BASE와 byte 동일했고 신규 primitive에 새 DDL은 없다. PER_BLOCK payload→journal sync와 FIFO 등록·drain 뒤 ACK를 신규 I·기존 G17/F4 선택에서 확인했다. F03 318 multiset/307 고유 map·구조85·authorizer2의 정적/유한 guard 감사는 모든 interleaving의 동적 입증과 구분한다. U2S4-03의 작성자 결정적 전후 barrier 증거는 읽기로 감사했고, 같은 observer 전후 실험을 다시 실행한 것은 아니다.

새 L24/A12/D12/I14/P24와 감사3의 ID를 손 분할과 대조했다. payload·CHUNK·event/state 기대는 손 literal 및 표준 hash 식이고 제품 반환으로 expected를 생성하지 않는다. U2PLAN04의 direct FIN v3/g4→v4/g5와 U2OBS10의 health-aware FINALIZED v4/g6은 BASE `library.py:1554~1563,1994~2344,2794~2851`의 전이/health generation 증가와 맞는다. 원 plan/hand의 당시 기대를 현행 결과로 소급하지 않는다. D05는 실제 production 설정 BUSY5·code6 부재, D06은 명시 주입 extended LOCKED262의 원 identity 보존으로 분리돼 있다.

U2-AM1의 변경 기존 함수12개를 AST로 대조했다. 달라진 assertion5곳은 원 timeout 정책 3, 별도 readonly의 미래 version 관측1, 실제 초기 native BadClose 출처1이다. 나머지 원 assertion은 유지된다. native M authorizer·supplied publisher connection, 재귀 RLock의 acquire 반환/timeout, close 실패 후 재호출 등도 대조했다. 관측 적응을 입력·결과 oracle 변경으로 사용한 새 사례는 확인하지 못했다. 범위는 runtime7+시험8이며 문서4는 이번 제품 후보가 아니다.

**독립 profile 재계산**

enqueue/grant/return 원 event에서 관리 잔여 Δ, 선행 capture 서비스 Γ, 자기 서비스, seal 시작→등록 반환 E와 잔여 r을 다시 계산했다. Δ≤1.5와 FIFO는 독립 조건이며 clamp하지 않는다. 각 표본에서 선행 capture≤1, 관리 추월0이다.

| LF 신규 실행 | Δ 최대 | Γ 상한=s_cap | s_own 상한 | r 상한 | E_max | 필요 F / 실제 F |
|---|---:|---:|---:|---:|---:|---:|
| I09 | 0.672614 | 0.005887 | 0.005887 | 0.329080 | 1.840854 | 2/4 |
| I10 | 0.655121 | 0.006036 | 0.006036 | 0.341637 | 1.853709 | 4/4 |

정확 중간값은 `independent-profile-arithmetic.json`이 정본이다. 별도 LF 회귀에서도 Δ 최대 I09 .668811/I10 .673241, E_max 1.866212/1.850195, F2/4로 통과했다. 작성자 Δ 약 .61~.66·E_max 약1.85~1.90과 모순되지 않는다. I11 4초는 한계 관측이며 무손실/정상 profile 수락으로 세지 않는다. 이 컴퓨터의 유한 관측이고 임의 fsync 지연·부하·sealer 수의 상한 보장이 아니다.

**단일 변이 10건**

매번 별도 사본·단일 연속 span, 정역복구 byte 동일, 원 기대 불변이다. 모든 control은 setup/call/teardown PASS이고 target setup PASS다. 다음은 raw pytest 실패 수가 아닌 **목표 도달 기준 분류**다.

| 변이 | 목표·최초 call 실패 | 분류 |
|---|---|---|
| RM01 capture 우선 제거 | A01, lane 시험:433 `not queue.try_acquire(late)` | KILLED |
| RM02 deadline >=→> | A09, lane:505 `_PermitExpired` DID NOT RAISE | KILLED |
| RM03 foreign thread 검사 제거 | L16, lane:95 actor의 `_LaneError` 미발생 | KILLED |
| RM04 control health flush 제거 | 기존 F4 LIVE recover, unfinished:178 gap frame 합0≠4800 | KILLED |
| RM05 owner count 무시 | Library close가 먼저 실패하고 Job cleanup이 덮음, Job:205 | MASKED |
| RM06 post-R closed 우선 제거 | P11, publish:361 ValueError 대신 ValidationError | KILLED |
| RM07 COMMIT root 밖 실행 제거 | isolation I06 준비 중 library:4812 ROOT_SQL_REENTRY | MASKED |
| RM08 uncertainty fence 기록 제거 | P13, publish:402 `old in _sql_fenced` | KILLED |
| RM09 permit를 LOCKED로 오분류 | D10, isolation:418 native code6≠5 | KILLED |
| RM10 DDL 공백 하나 변경 | 독립 BASE literal 감사:7 | 정책 감사만 검출 |

KILLED7 / MASKED2 / 정책 감사1 / SURVIVED0 / INVALID0 / CONTROL_BROKEN0. RM05는 close 뒤 정상 Job 사용, RM07은 실제 held-root COMMIT/PCM 목표에 도달하지 못했다. 해당 위험의 목표 kill로 확대하지 않는다. RM01/02는 목표 call FAIL 뒤 pending request가 남아 teardown ERROR도 발생했다. pytest XML이 같은 node를 call/teardown testcase 둘로 기록하므로 중복 수집/새 ID가 아니며 원 XML/error를 보존했다. `mutation-classification.json`에 실제 node·첫 실패·모든 raw SHA가 있다.

집계기의 최초 XML 단일 testcase 가정과 후속 메타데이터 준비 인용 오류는 `metadata-audit-invalid1.json`에 남겼다. 집계기만 새 이름으로 정정했으며 시험·제품·mutant 재실행0이다. 이 집계 오류를 제품 mutation INVALID나 제품 PASS로 세지 않는다.

**고정 입력·한계**

원 작성 report `a275284c2586a032ffd4dbbb15958755ca986f39cf65b31e4c0db1cdf997881c`, seal `9de4bd59d128d483b9ce8c8e0fb240ee05e810a3f68a3e173864ba6986b13230`, scope `29eff15f77b882e584f06b207f08f1f22e302fe37f6932ac5e89e20adeefc098`, adopted `57c9d84e00d1627e3ffff3068fffea597d2463c91f1648d3004355bb18da53c7`, plan-r3 `e00cb4f893354d2ffc2288157efd12e8b348ddfdacf5fc77e8e67ce4f18ced7d`, plan-r4 `ed4a4f30a282569c21f917efc3178597b1f5f8ddb8a1fed23489e85b11e343b0`을 고정했다. adopted의 옛 BASE0c3는 당시 기록이며 현재 명시 배정의 BASE cf1e archive/member-map을 사용했다.

후보15의 full raw SHA, 독립 archive/member-map과 계획은 `inputs.json` SHA `548a01422f436145d063027bff4bde4e424f7e270b452c0ff7dc8fe50029312f`에 모두 있다. 핵심 runtime은 `_library_db.py` `4562d19df394e6f891a4ef3e030ad108d3019ea2007d2901397190ffec90e5c2`, `library.py` `53fcffb6f0bc58a4589598f50f68f67bc14e50110a8e91565aa3c72057b07de9`, `recording.py` `773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`이다. 원 후보·입력 pin을 마지막에도 다시 대조한다.

독립 정적 AST/hand 대조, LF/CRLF 시도·BASE·profile·변이는 위 범위만 수행했다. 작성자 단계별 원 FAIL/INVALID, U2OBS/U2S/U2PLAN04/U2LIFE/U2TOOLS 이력은 고치지 않았으며 중간 PASS를 최종 후보의 독립 실행으로 소급하지 않았다. CRLF 본문·수정 뒤 검증, 정확 공개 tree/full/coverage7/wheel, 실제3.11·원격 CI, 실장비·음성·모델·vault·전원 장애 검증은 NOT_RUN이다. 새로운 공학/사용자 정책을 채택하지 않는다. 두 OPEN의 수정·재검토와 이후 정확 tree QA/CI 전에는 최종 공개·S2 종결 근거로 사용할 수 없다.


## Product review R2 - verbatim

**CHANGES_REQUESTED — S2 OPEN 1건(U2P-R-03), S0·S1·S3 OPEN 0건.**

pA `fix-r1/candidate/`의 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 원 R1 보고·후보·봉인과 공유 source/시험/Git는 변경하지 않았다. 최종 채택은 root다.

| 원 항목 | 재확인 상태 |
|---|---|
| U2P-R-01 | CLOSED. LF/CRLF 신규89가 모두 수집·실행됨. 고정 hand의 CRLF→LF, 잔여 CR0·31430B·원 SHA 단언과 물리 raw 출처 분리가 내용 변경 검출을 유지함 |
| U2P-R-02 | 원 cursor 반례 CLOSED. 원 독립 반례2를 bytes 그대로 새 source에서 실행해 FAIL→PASS, native fetch primary `is` 보존. 추가 scalar 정상/이중 장애/close-only와 bootstrap body-primary/finish-only도 PASS. 다만 아래 새 bootstrap 경계 때문에 전체 cleanup 수락은 불가 |
| 원 RM05 | MASKED 유지, production 보호 재확인. 같은 span을 새 source에 적용하자 열린 Job owner가 남은 `retire()`의 무조건 owner-count guard가 먼저 거부. 정상 L18의 실제 Library close→같은 Job get/create는 신규89에서 PASS |
| 원 RM07 | MASKED 유지, production 보호 재확인. 같은 span에서 실제 loan `_check()`→bound `owner.outside()`→`ROOT_SQL_REENTRY`가 native commit 호출 전에 거부. 해당 보호는 시험 observer에만 있는 것이 아님. 정상 I06은 PASS |

위 MASKED를 원 목표 KILLED로 바꾸지 않는다. 이 **동일 span·정상 production binding 경로**의 보호를 인정하며, raw 연결을 먼저 보유한 뒤 새 root 획득을 추가하는 다른 프로그램 전체까지 차단한다고 일반화하지 않는다.

**U2P-R-03 / S2 OPEN — 바깥에서 처리 중인 예외가 bootstrap close-only 오류를 삼키게 한다.**

근거: `src/recoryn/storage/_library_db.py:969~976`, `_bootstrap_write`의 `cleanup_primary = sys.exception()`. 이 값은 해당 body에서 발생한 primary에 한정되지 않는다. 정상 bootstrap을 이미 다른 예외를 처리하는 `except ValueError` 안에서 호출하면 그 바깥 예외를 가져온다. 따라서 body 성공 뒤 finish-only 오류도 note로 삼켜 버린다.

독립 정상 대조의 동일 helper·입력·기대(`test_bootstrap_finish_cleanup(False, ...)`)를 다음 호출 맥락에서 실행했다.

```python
try:
    raise prior_value_error
except ValueError:
    exercise_finish_only_with_same_oracle()
```

실제 SQLite 연결과 실제 coordinator의 finish를 끝낸 뒤 명시 OSError를 주입했다. queue가 비고 real-finish가 한 번 완료된 것까지 확인했지만, 호출자에게 전달된 예외는 `None`이었다. `BOOTSTRAP_PRIMARY_OR_CLOSE_ONLY_IDENTITY`가 실제 call FAIL했고, 원 바깥 ValueError에는 `secondary SQL cleanup error: OSError` note가 붙었다. setup/teardown은 PASS다. native finish 장애나 production incident를 관측했다는 주장은 아니다. **정의된 close-only 오류 채널이 정상 반환으로 바뀌는 결정적 반례**다.

최소 정정안: 보호 body 진입 전에 local primary를 `None`으로 두고, 그 body의 `except BaseException`에서만 실제 객체를 저장한다. finally는 이 local 값으로 primary/close-only를 구분해야 한다. `sys.exc_info()[1]`로 단순 교체해도 바깥 handled exception을 가져오는 문제를 해결하지 못한다. 같은 호출 맥락의 반례를 보강하고 실제 body-primary·close-only·정상 성공을 재확인한다. 후보는 수정하지 않았다. 원자료는 `recheck-r2-evidence/bootstrap-handled-outer/`에 있다.

**범위·정적 대조**

R4→FIX1 변경은 `_library_db.py`, `_coordination.py`, isolation 시험 loader, lane 시험 L14/L18의 정확4파일이며 나머지11은 raw 동일하다. 제품 변경은 `_closing_cursor`, cursor 사용4곳, bootstrap의 primary 보호/변수명 정정과 필요한 import뿐이다. 기존 lane assertion·decorator와 DDL literal은 그대로다. L14/L18은 기존 ID에 named subtrace를 추가했다.

나머지 cleanup 표본은 readonly rollback/close, loan release/borrow, Library reservation, Job transaction의 primary 전달과 RAM rank 반납을 구분해 보았다. 네 cursor 지점은 새 helper로 닫히지만 bootstrap에는 위 OPEN이 있다. 원 hash 식9개의 분류와 신규 raw 출처 기록2식을 구분했다. 같은 LF 고정파일 pin 문제는 loader 한 곳이다. embedded 프로그램6개는 호스트4파일이 R4와 byte 동일함으로 원 감사를 연결했으며, 여섯 개를 새로 모두 복원·실행했다고 주장하지 않는다.

**직접 실행**

동일 archive469+후보15, 부모 product import0·물리 interpreter 직접 spawn/PPID·사본 src origin·cwd/rootdir/설정/PYTHONPATH·raw 전후 동일성을 확인했다. offline, offscreen, no-bytecode, ResourceWarning error, no:cacheprovider, 별도 basetemp를 유지했다. CRLF 조건은 별도 사본의 Python 줄끝만 바꾸었으며 fixture/라이선스는 보존했다. 자동 retry0이다.

| 실행 | PASS / FAIL | error / skip | 부모 wall 초 |
|---|---:|---:|---:|
| Ruff / format / mypy(새 cache) | 모두 exit0 | 해당 없음 | .239 / .157 / 5.267 |
| LF 신규89 | 89 / 0 | 0 / 0 | 102.383 |
| CRLF 신규89 | 89 / 0 | 0 / 0 | 105.030 |
| 원 cleanup2 + scalar3 + bootstrap2 | 7 / 0 | 0 / 0 | 3.532 |
| 독립 loader/AST 정상 대조 | 2 / 0 | 0 / 0 | 3.393 |
| bootstrap 바깥 handled-exception 반례 | 0 / 1 | 0 / 0 | 3.593 |

LF/CRLF 신규89는 수집·setup/call/teardown 각각89 PASS, XML 완결·ID 중복0이다. 추가 probe를 formal 분모에 더하지 않는다. 원 RM05/RM07 재적용은 각각 control1 PASS/target1 call FAIL, setup/teardown PASS이며 위 MASKED 보호 확인으로만 센다.

**변경 코드 단일 변이4개**

| 변이 | 첫 목표 실패 | 판정 |
|---|---|---|
| N01 primary 대신 close secondary 전파 | 원 독립 cleanup:40, native primary identity | KILLED |
| N02 secondary note 누락 | L14 lane:259, `[]`≠원 note 목록 | KILLED |
| N03 loader raw hash 경로 복귀 | CRLF 실제 loader 호출 isolation:41, CR0/길이 단언 | KILLED |
| N04 CR0 단언만 제거 | 독립 AST 계약:20 | 정책 감사만 검출 |

각 사본 단일 연속 span·정역복구, control의 세 phase PASS 및 target setup PASS를 확인했다. N03은 수집 오류를 kill로 센 것이 아니라 정상 caller 대조가 PASS한 동일 loader 호출의 실제 assertion FAIL이다. N04는 고정 SHA 자체도 CR 없는 정본을 결속하므로, 중복된 명시 CR0 조건의 제거를 동적 의미 kill로 주장하지 않는다. 신규 변이 KILLED3 / 정책감사1 / MASKED·SURVIVED·INVALID·CONTROL_BROKEN0. 원 MASKED 재확인2는 이 수와 별도다.

**고정 입력·미검증**

작성 report `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`, seal `51a2cb098fe6f0222a8f41255242c013235f6f11753f5f9b18bfd212851cb083`, 변이 제안 `13664513ddff0a4e9d44170b47ea60037b3cf73bbaeb6809763bf015101aeb15`을 고정했다. 후보 runtime pin은 `_library_db.py` `4155c7334e435941784b70a1250e6d2d4087adbb5d6460076031b9982b830718`, `_coordination.py` `9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`다. 원 보고·봉인과 후보15·전체 읽기 pin은 `recheck-r2-evidence/inputs.json` SHA `b5f3ca39c63165bf5c2f46bf97569b66c8c1e840a5a1b8d1934be902512d6085`에 있다. phase/XML/log·원 assert 및 정역 patch는 같은 폴더의 최종 evidence/seal로 결속한다.

정적 scanner가 literal 프로그램만으로 6개를 세려던 준비 가정은 보존하고, 변경 없는 호스트 byte 대조로 좁혀 정정했다. 집계의 코드 escape 정규화도 raw excerpt로 정정했다. 이 메타데이터 정정으로 제품·시험을 재실행하지 않았다. 원 R1 이력은 유지한다.

회귀2338·전체 suite·coverage/wheel·실3.11·새 원격 CI는 이번에 실행하지 않았다. 작성자의 회귀2302/36 보고를 독립 R2 결과로 소급하지 않는다. 실사용자 DB·서비스·장치·음성·모델·vault·네트워크·공유/Git 쓰기0이다. 새 OPEN 정정·재확인과 이후 정확 tree QA는 별도 gate다.


## Product review R3 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 1 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R3 비작성자 독립 재확인이다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 작성자 `fix-r4/candidate/` 정확 15파일이다. 이전 report와 recheck-r2 및 실패 이력은 변경하지 않았다. 제품 후보를 고치지 않았으며 최종 채택은 오케스트레이터 소관이다.

U2P-R-01(CRLF 해시), U2P-R-02(cursor primary 보존), U2P-R-03(외부 handled exception을 local primary로 오인)은 이번 입력에서 CLOSED다. LF·CRLF 신규 89건, 원 bootstrap 반례와 scalar/cursor/cleanup·독립 Job/Library 표본 12건이 모두 PASS했다. 원 R2의 outer-handled bootstrap FAIL은 이번 동일 반례에서 PASS다. 소유 source 전체 AST의 `sys.exc_info`·`sys.exception` 호출은 0개다. M06은 아래와 같이 검증용 recipe 자체가 무효이므로 이 종결 근거에 더하지 않았다.

U2P-R-04 · **S1 OPEN — 실패한 native rollback의 transaction이 다음 새 요청으로 넘어가 미저장 성공을 반환한다.** 근거는 후보 `src/recoryn/storage/_library_db.py:652`의 loan 반환, `:670`의 실패 rollback 처리, `:793`의 새 loan 수락과 `src/recoryn/storage/library.py:933`의 `nested = connection.in_transaction`이다. transaction 잔존과 정당한 같은 요청의 중첩을 구별하지 않는다. 오류는 notes/cleanup_errors에 남지만 M slot은 다음 요청에서 재사용된다.

독립 합성 DB 실험 `recheck-r3-evidence/native-debt/`에서 실제 native Connection의 commit·rollback을 두고, 선택한 M connection에만 두 호출의 **native effect 전 OSError**를 명시 주입했다. 정상 control은 반환한 세션과 독립 readonly R 행이 일치한다. 장애 입력의 순서는 다음과 같다.

1. `old`를 생성하고 별도 native readonly 연결에서 `CREATED/0`을 확인했다.
2. transition의 COMMIT과 뒤따르는 두 rollback 시도를 effect 전에 실패시켰다. 원 COMMIT primary 객체는 그대로 전파됐고, M의 `in_transaction=True` 및 target fence가 남았다.
3. 주입을 해제한 다음 `get_session('old')`는 별도 R의 committed `CREATED/0`으로 재조정해 fence를 해제했다. **M의 native transaction은 여전히 True였다.**
4. `create_session('later')`는 오류 없이 `Session(CREATED,0)`을 반환했으나 별도 native readonly R에는 `later` 행이 없었다. 그 뒤 M transaction은 False가 됐다. 원 작업뿐 아니라 새 작업도 rollback된다는 소스 흐름과 일치한다.

첫 실패는 독립 probe `test_review_native_debt.py:53`의 `RETURNED_SESSION_MUST_HAVE_COMMITTED_ROW`다. 후보는 정상 1 PASS / 장애 1 FAIL, ERROR·SKIP 0이다. 순수 BASE archive에 같은 전제·주입·공개 호출을 적용한 counterpart는 2 PASS다. BASE 장애 경로는 다음 쓰기를 `OperationalError`로 거부하고 행도 없으므로 거짓 성공을 내지 않았다. BASE에서 이전 조회가 미커밋 상태를 보이는 별도 한계도 관측 파일에 보존했으며 이를 후보의 장점이나 새 발견으로 바꾸어 세지 않았다. 이는 **현재 U2 후보 대 공개 BASE의 회귀**이고, FIX-R3/R4가 처음 도입했다는 bisect 결론은 아니다. 실디스크 장애·사용자 DB·실제 녹음 손실을 관측한 실험도 아니다.

최소 정정은 target의 논리 fence와 native transaction/cleanup 부채를 분리하는 것이다. 새 loan/새 request에서 이전 transaction을 중첩으로 인정하지 말고 **업무 SQL 전** 해당 쓰기 연결을 안전하게 정리·격리하거나 거부해야 한다. 정리에 실패하면 원 오류와 부채를 유지해야 한다. 동일 loan·동일 token의 정상 중첩은 보존한다. 모든 전역 진단을 다시 엄격 fence로 막는 방식은 이 소유 문제의 해법이 아니다. 기존 P12의 실제 native rollback 완료 뒤 예외 주입과 이번 effect 전 실패를 구별해, 후속 새 요청의 성공이면 독립 committed 행이 반드시 있어야 한다는 손 oracle를 고정할 것을 권고한다. 코드 수정은 하지 않았다.

계약 판단: FIX3-CONT의 “후속 명시 호출이 별도 R committed snapshot으로 확인한 뒤 진행, 미확정이면 원 거부”와 FIX-R4의 target별 fence 원칙은 채택 설계·BASE 공개 조회 의도와 양립한다. 원 실패 COMMIT의 반환을 성공으로 고치는 동작은 아니다. 다만 R이 확인한 논리 상태가 native 쓰기 연결의 정리 완료를 증명하지는 않으므로 U2P-R-04를 닫기 전 전체 수락은 불가하다.

`_reconcile_entry_target`(:1489), `_sql_section`(:5200), `_reconcile_sql_target`(:5444)을 읽었다. 재조정 R SQL은 root 밖이며 write permit을 받지 않고, R busy timeout은 0이다. root·target S는 try-only, 단조시계 1초 예산을 공유하고 자동 retry는 없다. owner/run/등록된 ACK와 capture binding, instance/epoch·삭제 우선 검사를 진입 전후에 적용하고, 마지막 `discard_when`(:5539)은 캡처한 동일 stamp와 대조한다. capture/full-history 권위를 generic loan으로 대체하지 않는다. 이 예산은 native I/O를 선점 취소하는 hard timeout 보장이 아니다. profile의 관리 기여 Δ 수락과도 별도다.

전역 정책은 9함수·16지점으로 일치했다. none 11지점은 `deletion_history_status` 1, `invalidate_deletion_history` 1, `_verify_deletion_history_impl` 7, `check_local_catalog` 1, `check_management_history` 1이다. best_effort 5지점은 `sessions_page` 1, `pending_deletions` 2, `_inventory` 1, private `_transaction` compatibility 진입 1이다. strict target 진입은 이 선택과 별개로 유지된다. `_reconcile_global_targets`는 Exception만 격리하고 BaseException은 전파한다. 목록의 durable state/version 등은 실제 SQL 결과를 사용하며 실패한 optional repair를 RAM tuple로 대체하지 않는다. live/claim과 같은 기존 transient 표시를 durable 사실로 계산하지 않았다. 기존 `_live` AST와 12호출 및 DDL literal은 fix-r1 대비 그대로다.

fix-r1 이후 변경은 15파일 중 6개(jobs, _library_db, library, publish-race 시험, isolation 시험, lane 시험)이고 나머지 9개는 raw 동일하다. 6곳 local-primary 정정, OBS01/02의 `sqlite3.Row`를 tuple로 관측하는 정정, BASE `_seal_loop`/`_mark_interrupted`에 따른 INTERRUPTED/v2 손 기대 정정, P10/P13/P14의 채택된 계약 적응, P11 read-error 부정 보존, 전역 정책 추가를 각 중간 diff와 root 판정 스냅샷에 연결했다. P10의 stamp 경쟁은 실제 peer COMMIT 후 명시 오류로 새 fence를 만드는 입력이며 단순 set 삽입으로 대신하지 않았다. 새 사용자 동작 변경을 별도로 수락하지 않았다.

독립 실행은 다음과 같다. 시간은 부모 physical child 완료까지의 wall 초이며, 각 선택은 자동 retry 없이 한 번이다. ERROR·SKIP는 모든 표 행에서 0이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|신규89 LF|89|89|0|106.744|
|신규89 CRLF|89|89|0|107.858|
|회귀2338 CRLF|2338|2302|36|536.187|
|fence 민감4모듈 CRLF 추가1회|288|288|0|381.909|
|원반례·cleanup·local 표본|12|12|0|3.997|
|독립 native-debt 후보|2|1|1|4.144|
|동일 장애 순수 BASE counterpart|2|2|0|4.172|

회귀 36 FAIL은 기존 독립 순수 BASE 2282선택의 36 FAIL과 **ID 집합·최종 실패 assertion 위치·E 문구가 전부 동일**했다. 이를 PASS로 바꾸지 않았다. BASE 기록의 2246 PASS와 후보의 2302 PASS 차이는 이 선택에 포함된 새 56건이다. 신규89와 회귀2338의 교집합56, 고유 합집합2371이며 별도 288 반복은 추가 의미행 분모가 아니다. Ruff check·format --check·mypy는 모두 exit0(0.875/0.170/7.859초), mypy는 새 cache를 썼다.

archive 고정 사본+정확15 overlay를 사용했다. LF와 CRLF raw는 각 newline-map에 따로 기록했고 실행 후 모든 선언 파일 raw가 입력과 같았다. 부모의 product import는 0, child는 physical base interpreter로 직접 spawn해 PPID를 부모 PID와 동일하게 단언했다. cwd/rootdir/pytest 설정·PYTHONPATH와 실제 recoryn import가 해당 사본 src에 속함을 확인했다. `-I -B`, `-p no:cacheprovider`, `-W error::ResourceWarning`, offscreen, owned TEMP/basetemp/cache 및 네트워크 거부 guard를 사용했다. 모든 XML은 완결, node 중복0·정확 선택 일치, 실패는 call 단계이고 setup/teardown PASS다. 실험 파일 DB는 전부 소유 build 사본 안의 합성 DB다.

I09/I10은 enqueue/grant/return 원시 event에서 interval을 다시 만들고, Δ·앞선 capture Γ·자기 서비스·잔여 r을 clamp 없이 재합산했다. 두 sealer의 앞선 미완료 등록 상한1을 사용한 `E_max=1.5+s_cap+s_own+r` 및 `b+ceil(λE_max)`를 독립 재계산했다. 모든 실행에서 capture pending 동안 관리 추월은 0이었다.

|선택|I09 Δ / E_max / 필요F|I10 Δ / E_max / 필요F|실제F|
|---|---|---|---|
|lf89|0.662114 / 1.847725 / 2|0.644011 / 1.867239 / 4|4|
|crlf89|0.667095 / 1.857256 / 2|0.653384 / 1.854481 / 4|4|
|crlf2338|0.658993 / 1.852817 / 2|0.676620 / 1.853580 / 4|4|
|crlf-sensitive288|0.671410 / 1.841538 / 2|0.675581 / 1.849635 / 4|4|

Δ는 독립 gate 1.5초 이하, FIFO는 2/4·4/4로 이전의 약0.67초·약1.85초와 일치한다. 이 컴퓨터의 유한 관측이며 native I/O 전체 최대시간이나 구현 전체의 무손실 보장이 아니다. I11의 4초 한계 실험을 정상 보장에 쓰지 않았다.

새 코드의 단일 span 변이는 최대6으로 마쳤다. 무관 control L01은 6건 모두 PASS이고 정역 patch로 원 raw 완전 복구를 확인했다. 결과에 맞추어 실행을 다시 만들지 않았다.

|변이|실제 target과 첫 실패|분류|
|---|---|---|
|M01 target 공개 입장 repair 생략|P10 call FAIL, `test_commit_publish_races.py:131`의 peer wait 실패 집계. 앞선 negative의 R 도달 barrier가 성립하지 않아 뒤의 의도한 positive assertion 미도달|MASKED(node FAIL을 목표 kill에 합산0)|
|M02 global none을 strict로|D08, `test_management_commit_isolation.py:495`, error열 index0이 StateConflict|KILLED|
|M03 best_effort repair 실패 재송출|D08, 같은 :495, error열 index2가 StateConflict|KILLED|
|M04 captured stamp를 최신stamp로 교체|P10, `test_commit_publish_races.py:573`, `DID NOT RAISE StateConflict`|KILLED(pytest의 거부 oracle 실패)|
|M05 마지막 publication deadline 비교 제거|P10 PASS. R 반환 후 시계 초과를 독립 `_reconciliation_root(deadline)` guard가 먼저 거부|MASKED(최종 비교 단독 검출 미입증)|
|M06 ambient exception으로 되돌리는 recipe|원 bootstrap 반례 PASS. 내 patch가 미사용 `primary`에 대입하고 실제 소비하는 `cleanup_primary`를 바꾸지 않았음|INVALID(검증자 recipe 오류, SURVIVED/kill 모두0)|

3 KILLED·2 MASKED·1 INVALID다. runtime은 target4 FAIL/2 PASS, control6 PASS로 분류와 node FAIL 수를 구별했다. M06은 source 실파일을 고치지 않고 무효 patch·로그·XML을 보존했다. 추가 site·정정 recipe 재실행은0이며 이 변이로 원03의 감도를 새로 주장하지 않는다. 준비 중 PowerShell 인용·불재 경로 읽기 오류도 metadata-read-errors에 남겼으며 제품 실험 INVALID에 섞지 않았다.

고정 입력(raw SHA256, LF 후보는 raw=LF)은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `9d5442bfc6cd4961c560db6fcec91efef386edf9dcdf81ac7bde41e1c0dccb86`
- `build/g04-f3-hold-u2-implementation/seal.json`: `6cddb68e1c84a4a8366d435ec01d05d931ac01b23063451f714f0b4c3e8c6167`
- `build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json`: `447d2b6c448ee90108d15e8cef13a383d7b09d8eeaaf644190d34d42a8744faf`
- `build/g04-f3-hold-u2-implementation/fix-r4/candidate.diff`: `585efc5a55e869185188f81d693bdc28805183c9a7b708e193e222ce5b6609bd`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table.json`: `5b500bfc3f92bb158d4e8a2cf790e7930f4000f9e16eb80df0900028fb1f4130`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table-BASE-alias.json`: `0f2052ec97c1f0c20a4d3d11ec47152d7933432b79b9c26bdff448533159b56e`
- `build/g04-f3-hold-u2-product-review/recheck-r2.md`: `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `build/g04-f3-hold-u2-product-review/recheck-r2-evidence/seal.json`: `8a498a1450b03ddc68cf558e8ac3a0ef7ec9d59ce6fce3bfcf54b6317a778ec3`
- `build/g04-f3-hold-u2-product-review/recheck-r3-plan.md`: `713a3a75291f37a2245c474679e790a967db1fa6559e981e9b955b57c7d4c31a`

|候補path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`138a834538a336c1afc9abc864cc9d179e71cc20a4e9d3e34fe33bfc8d7cedc6`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`1e4c716dd7005a6de5edd08b56d0358503fd5b689090933686d027a6d013f6f9`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`fdceaf5e9d12117bb2e6876e6f1eae090236d9deba5f9a350182ff6038e7bedb`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

원자료·root 판정의 읽은 시점은 `recheck-r3-evidence/inputs.json`, `root-verdict-snapshot.json`, `static-review.json`에 고정했다. 선택·출처·XML·실패 대조는 `normal-audit.json`, 변이 정역 patch와 첫 실패는 `mutation-audit.json`, profile은 `independent-profile-arithmetic.json`에 남겼다. 관측 JSON도 `retained-observations/`에 복사했다. 원 R1/R2 봉인 자료와 후보15·작성자 입력의 최종 일치는 `final-input-check.json`, 이번 신규 자료는 `seal.json`으로 결속한다.

미실시: 전체 suite, coverage/wheel, 실제 Python3.11, 원격 CI, 실장비 음성·실제 vault·외부 서비스, 비협조 OS 장애의 전수 검증, native I/O의 hard preemption, 수정 후 S1 종결. R1/R2 당시 전체 결과를 이번 성공으로 옮기지 않았다. 공유 source/unit/계약/배정표/Git 쓰기, 다른 pane 조작, 위임은 0이다. 이번 제품 판정은 U2P-R-04 때문에 CHANGES_REQUESTED이며 자기 최종 승인이 아니다.


## Product review R4 - verbatim

**RECHECKED_ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R4 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 `fix-r5/candidate/` 정확15다. U2P-R-04는 이번 입력에서 CLOSED이고 새 제품 발견은 없다. 원 R3의 S1 FAIL과 R1/R2/MASKED/INVALID를 보존한다. 이 판정은 이번 정정 범위이며 정확 tree 전체 QA·최종 통합 승인은 root의 별도 gate다.

변경은 `_library_db.py`, `library.py`, `test_library_db_lanes.py` 세 파일뿐이며 다른12는 R4 raw와 같다. Library의 기존 메서드 중 변경은 `_transaction` 하나, 추가는 `_transaction_depth` 하나이고 다른168 메서드는 AST 동일하다. lane의 변경은 `_Slot.native_debt`, 알려진 private 오류 두 값, loan/frame/borrow/release/close의 지정 경계다. unit은 L14에서 새 subtrace를 부르는 한 줄과 그 helper append를 되돌리면 R4 bytes가 완전히 복구된다. 기존 DDL literal·권위/삭제/재조정 코드·Job/Content source는 불변이다. source 전체의 ambient `sys.exc_info/sys.exception` 호출은0이다.

U2P-R-04 종결 근거: 원 독립 probe `recheck-r3-evidence/native-debt/tree/test_review_native_debt.py`를 **bytes 그대로** 새 사본에 복사했다. 원 기대 “성공 반환이면 별도 native readonly R에 CREATED/0 행 존재”와 실제 native effect 전 COMMIT/rollback 주입을 유지했다. 정상 control과 장애→R 재조정→새 create 두 행이 모두 PASS했다. R이 논리 fence를 없앤 뒤에도 M의 transaction이 남는 cut을 그대로 지나지만, 새 요청이 먼저 실제 rollback을 완료하고 새 BEGIN/COMMIT한 뒤에만 성공한다. 이전 원 FAIL을 새 결과로 덮지 않았다. 주입은 명시 합성 오류이며 실제 디스크 장애 실측이 아니다.

독립 추가 표본은 Library M / Job L / Content L × rollback 예외·정상반환/no-effect의6행이다. 실제 native Connection에 BEGIN하여 transaction을 남기고 해당 rollback만 명시 주입했다. 모두 loan body 진입0·업무 SQL0으로 거부했다. 예외는 같은 OSError 객체, no-effect는 정확 `_LaneError('TRANSACTION_CLEANUP_PENDING')`였다. 실제 `in_transaction=True`·부채True를 확인했고, 주입 해제 뒤 **실제 정리 후** 같은 slot을 정상 transaction으로 재사용했다. 이는 각 실제 owner의 공통 진입에 대한 직접 실행이다. Job/Content 공개 callback 전체를 이6행으로 대체 검증했다고 주장하지 않는다. 두 공개 경로가 같은 owner.borrow(L, request)와 loan.transaction을 사용하고 실제 native connection을 공급하는 것은 source로 별도 대조했다.

동일 loan/thread/current/request token의 frame은 깊이1→2→1→0을 유지했다. 다른 실제 thread는 SQL 전에 SQL_LOAN_OWNER_INVALID로, 다른 실제 pending request identity는 TRANSACTION_OWNER_MISMATCH로 거부했고 기존 frame/token을 복구했다. Library legacy bookkeeping은 같은 connection이면 중첩, 다른 실제 connection이면 거부, 종료 후 threadlocal None임을 확인했다. unpublished constructor의 `_bootstrap_write` 본문은 AST 불변이며 실패 연결을 caller에 공급하지 않는다. constructor의 모든 실패 조합을 새로 실행한 것은 아니다.

검증자 harness 이력은 별도다. 처음 frame 표본은 root 아래에서 coordinator.request를 만들어 기존 ROOT_SQL_REENTRY에 막혔다. 원 실행은 **9 PASS/1 call FAIL(harness INVALID1)**로 보존했다. 요청 생성·finish만 `_without_root()`로 옮긴 새 사본에서 같은 frame 소유 단언을 단독1회 실행해 PASS했다. 입력·손 기대·source를 바꾼 것이 아니며, 원 실행을10PASS로 소급하지 않는다. 자동 retry는0이고 올바른 선행조건의 새 표본1회로 구분한다.

안전성 읽기 근거는 후보 `src/recoryn/storage/_library_db.py:623`(frame), `:646`(transaction), `:676`(release), `:823`(fresh loan), `:926`(실제 close)와 `src/recoryn/storage/library.py:923`(명시 depth), `:943`(BEGIN/COMMIT)다. fresh M/W/L은 C·slot을 소유한 뒤 native 상태를 검사하고 rollback 후 다시 검사한 다음에만 `_local.current`를 공개한다. native_debt bool만을 허가 증거로 쓰지 않는다. 정리가 실패하면 slot은 부채를 유지하고 실패한 취득의 C/active를 회수한다. 다음 요청도 같은 검사를 거치므로 부채를 지운 척한 재사용이 없다. 정상 반환한 rollback의 no-effect도 재확인으로 거부한다. release는 원 primary와 cleanup-only 오류 우선순위를 유지하며 실제 close 성공 때만 해당 쓰기 slot을 해소한다. 논리 target fence 해제는 native cleanup ACK가 아니다. 전역 none/best_effort나 capture 우선·원 Δ gate를 바꾸지 않았다.

실행 수치(각 선택1회, 부모 wall 초)는 다음과 같다. 모든 XML은 완결·고유 선택 일치이며 ERROR/SKIP0, setup/teardown PASS다.

|선택|수집|PASS|call FAIL|구분|초|
|---|---:|---:|---:|---|---:|
|신규89 LF|89|89|0|제품FAIL0|106.228|
|신규89 CRLF|89|89|0|제품FAIL0|107.212|
|원반례2+추가8|10|9|1|harness INVALID1 포함|3.812|
|올바른 frame 선행조건 단독|1|1|0|제품FAIL0|3.617|

정적3은 새 cache로 Ruff check·format --check·mypy 모두 exit0이다. 시간은 0.301/0.179/5.641초다.

부모 product import0, child는 physical base interpreter 직접 spawn·PPID 단일 hop이다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 archive+overlay 사본 src이며, 모든 선언 파일의 실행 전후 raw 동일을 확인했다. LF/CRLF는 별도 raw와 LF map으로 대조했다. `-I -B`, `-p no:cacheprovider`, offscreen, `-W error::ResourceWarning`, 네트워크 거부 guard를 유지했다. cache/TEMP/basetemp는 모두 `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/` 아래다. 사본은 기존 봉인 raw BASE archive에서 만들었고 Git 쓰기0이다.

변이는 단일 연속span·한사본한site이며 control L01→target 순서다. 전4 control PASS, target은 아래 첫 실제 call assertion FAIL이다. 정역 patch로 원 raw 복구·예측 mutant SHA 일치를 직접 확인했다. 4 KILLED, MASKED/감사만 검출/SURVIVED/변이INVALID는 모두0이다. 위 harness INVALID1과 변이 분류를 섞지 않는다.

|변이|target·첫 assertion|판정|
|---|---|---|
|M01 공개 target entry repair 생략|D08 `test_management_commit_isolation.py:350`, 첫 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS|KILLED|
|M02 fresh-loan actual rollback 생략, 뒤 재확인 유지|L14 `test_library_db_lanes.py:1018`, transient fault 해제 후 repair 양성의 error None·outcome 존재 불일치|KILLED(안전한 거부지만 필요한 회복 양성을 잃음)|
|M03 rollback 뒤 native 재확인 제거|독립 library/noop `test_review_debt_r4.py:44`, CLEANUP_BEFORE_LOAN_BODY|KILLED|
|M04 fresh write-loan debt guard 전체생략|같은 독립 library/noop :44, CLEANUP_BEFORE_LOAN_BODY|KILLED|

M01은 pA 주장과 같은 source 문장 제거·D08 oracle를 독립 실행해 직접 확인했다. 내 pass 주석은 pA의 주석과 달라 mutant raw SHA를 별도로 남겼다(실행문·목표는 같다). R3 M01/P10의 앞선 barrier MASKED를 이 D08 kill로 고쳐 쓰지 않았다. M03/M04는 rollback이 정상 반환했지만 native transaction이 남는 경우를 구별하므로 단순 OSError 거부만으로 통과하지 않는다.

고정 입력 raw SHA256은 다음과 같다. 후보 LF bytes는 raw=LF다.

- `build/g04-f3-hold-u2-implementation/report.md`: `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`
- `build/g04-f3-hold-u2-implementation/seal.json`: `04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9`
- `build/g04-f3-hold-u2-implementation/fix-r5/candidate.diff`: `896253fcec9ca6b3680baff8a71ceb9d61e0a76a52c1e7a26854e99b7b5ab2b8`
- `build/g04-f3-hold-u2-implementation/fix-r5/plan.md`: `308c19b0cf555d43374fa70253b5783b7b04880501e5fd3bf2c78d7c5a60bb6f`
- `build/g04-f3-hold-u2-product-review/recheck-r3.md`: `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `build/g04-f3-hold-u2-product-review/recheck-r3-evidence/seal.json`: `4d2ceeb4450983f58daaa96f46ab108419fd05496df867c26ca48e113d43da69`
- `build/g04-f3-hold-u2-product-review/recheck-r4-plan.md`: `d113355ef7de3d96ab1b01f82dbba306dc4cba61311a33cfc45c6ccd7d389395`

|후보 path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`8d9b4879337c2ef46907d324186a24f867f610c6e38bcda382fa22709dbcaff4`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`96568f5492db410450f01220b75356715e717a818074c357515464533f92a320`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`ba37d5ba19262e5e3000ca39f0451f6450a21e3c9c44cbb3b7a2b23193280da7`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

계획은 `recheck-r4-plan.md`, 정확 입력은 `recheck-r4-evidence/inputs.json`·`probe-inputs.json`, 독립 delta·AST는 `delta.patch`·`static-review.json`, 실행·변이 첫 실패는 `result-audit.json`과 각 XML/phase/log에 있다. 원/정정 probe bytes는 `hand-probes/`, 판정에 필요한 합성 관측은 `retained-observations/`에 복사했다. 원 R1/R2/R3 봉인 자료·후보15·입력 불변 확인은 `final-check.json`, 신규 자료의 hash 결속은 `seal.json`이다.

미실행: 회귀2338·288 반복·전체 suite·coverage/wheel·실제3.11·원격CI·실장비/음성/모델/vault·native I/O hard timeout·모든 rollback/close 장애의 전수 검증. 이전2302/36을 이번 후보의 실행 수치로 옮기지 않았다. 원 R1~03 종결은 유지되지만 그 전체 증거를 새로 반복하지 않았다. 제품/시험/공유문서/배정표/Git 수정·다른 pane 조작·위임0. 본 보고는 원 결함 정정의 독립 재확인이고 최종 공개 승인이나 설계 전체 보장이 아니다.
