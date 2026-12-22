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
