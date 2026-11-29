# G09a-PROFILE-SHAPE-D19 제품 독립 검토

이 문서는 비작성자 w5:pB의 D19 제품 독립 검토 보고 두 편을 바이트 그대로 싣는다. 작성자는 pA, 검토 활성화와 인수는 오케스트레이터 rcy-claude04다. 오케스트레이터는 보고 본문을 고치지 않았다. 각 보고의 "인수 대기"·"BLOCKED" 표현은 작성 당시 상태다.

- R1 원문: 아래 첫 구분선 다음부터 두 번째 구분선 전까지. 원 파일 `build/g09a-profile-shape-d19-product-review/review-r1/report.md` raw SHA256 `7be0ca039b5db6d323e7d4498ece765e5da8d09009dc367162d08cbe25d26624`. 정적 코드 대조·D18 metadata 역복구·작성자 native 증거 감사는 OPEN 0이었고, 검토 실행기의 출처 검사 INVALID(D19PR-RUN-01, S3)로 BLOCKED였다.
- R2 원문: 두 번째 구분선 다음부터 끝까지. 원 파일 `build/g09a-profile-shape-d19-product-review/review-r2/report.md` raw SHA256 `89fd66313e382783381b23108a7ee4a880acab63bf3dca245067a7b23d19501d`. 실제 interpreter 직접 실행으로 D19PR-RUN-01을 해소했고, 독립 입력 7 PASS와 단일 변이 A·B의 목표 assertion FAIL 2건으로 ACCEPTABLE(제품 OPEN 0)이다.

두 보고의 build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 private helper delta에 한정되며 전체 observer·CURRENT·owner/ACK 권위나 Windows 실장비 완료를 뜻하지 않는다.

<!-- R1 원문 시작 -->

# G09a-PROFILE-SHAPE-D19-PRODUCT-REVIEW-R1

**D19-PRODUCT-REVIEW-R1 REVIEW_READY / 결론 BLOCKED.** w5:pB 비작성자 검토이며 활성화자는 rcy-claude04(w5:pC)다. 제품 정적 발견 OPEN0, 검증 harness S3 OPEN1(D19PR-RUN-01)이다. 필수 독립 protocol7이 실제 시험 전에 출처 preflight에서 중단됐으므로 ACCEPTABLE로 승인하지 않는다. 작성자 정상96을 pB 직접 실행 결과로 대체하지 않는다.

## 1. 고정 입력과 소유

BASE는 `643830e5883773e852dd2b9ab1c3e0b11492b154`이고 archive `4558b589ffa635bcff67046a8843685a247ec2fe26feb4d8906a2e9911f3ed24` / member-map raw `a46a9a4360eb5e7cfd145c02766f5578a6e63305089cc9f570e556dcf9b8a932`이다. 시작 공유 HEAD `1ca309f6e67b89ea41255fda5bdaa877961ce5db`를 실행 BASE로 사용하지 않았다. 시작 status의 미추적 보류4(g09 리뷰2/g10/g14)는 쓰지 않았다. Git ignore 읽기 Permission denied 경고는 제품 실패와 구분한다.

H04의 rcy-claude04 권한, AGENTS/onboarding/workflow/quality/case-space/push-units 및 자신의 현재 배정·동결 계획을 확인했다. 진행 중 다른 작업 폴더·CI/원격에는 접근하지 않았다. 소유 쓰기는 이 review-r1 아래 신규 파일 및 새 OS TEMP뿐이다. 원 plan/prep2는 그대로다.

읽은 assignments에는 원 PRODUCT-REVIEW-PREP 행이 남아 있고 이번 PRODUCT-REVIEW-R1 exact ID 행은 없었다. 실행 권한은 최신 rcy-claude04 명시 활성화 메시지에서 인수했으며, 옛 PREP 행을 실행 완료로 소급하지 않았다. 배정표는 수정하지 않는다.

| 입력 | bytes | raw=LF SHA256 |
| --- | ---: | --- |
| pA source | 129283 | `9dc967aa1a20ba859693f64d889a034aba5d9abe65d0112a5c09dee43006b8bb` |
| pA unit | 2127307 | `d57eabf2eaa74b1db224f64fb21fe0c4114c450cd33139dbd65df2eaaf5fdd9d` |
| pA D18 fixture | 183259 | `60d821ec770f44d9601b43384620f73512c67f315a469fb2ffe979011b6b895b` |
| root companion | 12145 | `f5f11756cdb5b6f3303363c93a8f2241c721b86a52870808d351ce589c6efe00` |
| 원 plan | 18257 | `561f3919199fb9d3747795403bd7d074ca1323f7ed866c1065787313a3b95537` |
| 원 prep-inputs | 416906 | `db8a1f1b3921832552d23f5d4ae23154da60c1daa26a2317f6970e70ee107b44` |

approved scope `127c47fe…`/scope-decision/FIX2와 독립 손 baseline에 대조했다. 원 fixture/golden에서 기대를 읽되 제품 parser/enum/catalog/TEMPLATES로 expected를 생성하지 않았다. IR07의 손 wire936d는 이번 명시 활성화 입력으로 인수했으며 pB 자신의 oracle에 최종 승인권을 부여하지 않았다.

## 2. 발견 및 최소 해소

| ID | 심각도·상태 | 직접 근거 | 최소 후속 |
| --- | --- | --- | --- |
| D19PR-RUN-01 | **S3 OPEN / harness INVALID** | `run_review.py:48`의 실제 child PPID == parent PID 단일 hop assertion이 실패. 원 stderr/parent-origin/pre-run/run-result 보존. child의 source import 뒤, pytest import 이후이지만 pytest.main·collection·제품 helper 호출 전이다. child-origin dump가 assertion 뒤여서 실제 child PID/PPID JSON은 생성되지 않았고 수치를 추측하지 않는다 | Windows venv launcher를 포함한 실제 계보를 기록하거나 base executable 직접 spawn과 venv dependency 경로를 명시해 출처 계약을 정한 후, root가 같은 source/손7의 새 실행을 명시 활성화. 원 guard를 완화해 PASS로 만들거나 자동 retry하지 않음 |

제품 S0/S1/S2/S3 발견은 현재 없다. 이는 실행 검토 종결이 아니다. 단일-hop 실패가 Windows venv launcher 때문일 가능성은 **가설**이다. 실제 intermediate PID는 측정하지 못했으며 다른 프로세스를 조회하거나 조작하지 않았다. 원 오류는 제품 결함·제품 ASSERT FAIL·MASKED로 세지 않는다. 실패한 preflight 자체를 INVALID1로 남기고 IR01~07은 NOT_RUN이다.

## 3. 독립 코드 읽기

`source-base-to-candidate.patch`, `static-source-audit.json`, `seam-route-audit.json`에 근거를 고정했다.

| 계약 | 후보 source 위치와 판정 |
| --- | --- |
| budget 선검사 | `schema.py:3437` inventory→`:3438` shape 순서, collector는`:3439` 이후. exact budget class·positive exact-int/nonbool/max64 validator는 BASE와 동일(`:3239`). None 판단 전에 두 검사를 수행함 |
| stage 분리·누적 | inventory usage는 원 collector`:3324`, shape usage는`:3445`. alias budget을 같은 counter로 쓰지 않음. shape usage는 component for`:3454` 밖에 하나이며 read closure가 계속 같은 ref를 전달함 |
| read8/edge3 | `_index_keys:525`, `_verify_table:541`, `_component_shape_wire_read:597`의 IfExp runtime `_read if reader is None else reader` read8을 AST로 열거. optional reader 전달 edge3도 열거. default None 경로는 중첩 호출에 reader keyword를 넣지 않아 old positional2 host를 유지함 |
| header6 | `_profile_shape_header:3403`에서 schema version/schema rows의 exact SQL 및 xinfo/FK/index-list/index-xinfo의 canonical quoted-name 형식만 분류. FK8 등 literal header6는 독립 손과 일치. arbitrary SQL 지원·public API 추가 아님 |
| 기존 public/default 보존 | BASE 기존 정의 중 수정은 위 private3뿐. `_read:496`와 `component_shape_wire:663` 및 나머지 기존 top-level 함수·class 본문 AST 동일. default `_read`를 entry에서 고정하지 않고 read마다 lookup함 |
| E/F·close | 원 `_inventory_read_rows:3261`의 cursor try/finally close`:3309` 본문은 BASE AST 동일. closure는 이 함수를 직접 위임하며 새 try/except로 identity를 바꾸지 않음. public wrapper`:670~673`는 기존 SQLite Error→ValueError 의미를 유지하지만 private helper는 이 wrapper를 호출하지 않음 |
| FP만의 오류 | 실제 기술 wire 반환 뒤`:3456` SHA/fixed 비교, mismatch만`:3458` `_ProfileShapeError('SCHEMA_COMPONENT_MISMATCH')`. 기술 ValueError·collection RuntimeError·unrelated catalog 예외를 새 오류로 catch하지 않음 |
| DTO·권위 | `_ProfileShapeFacts:3394`는 frozen/slots/repr=False, profile_candidate와 shape_facts 정확2. return은 전체 component 완료 후`:3460`. None은 projection/profile 미일치. 이 사실은 caller stable-view 조건부이며 CURRENT·registry 실제 row·owner/ACK/admission/내구성 권위를 발급하지 않음 |

이 읽기는 새 helper/연결 delta의 정적 검토다. pB가 예전에 작성한 collector/seam/손 본문 전체를 자기 최종승인하지 않는다. caller 안정 view 사이 gap, 실제 운영 registry, OS ABA/프로세스 exclusion을 해결했다는 주장은 없다.

## 4. 직접 protocol7: 한 번의 preflight INVALID / 실제 0건

새 TEMP `recoryn-d19-pB-review-r1-tcuumpvc/tree`에 archive456을 raw 검증 후 overlay4를 얹었다. 비소유452와 overlay4의 전후 raw가 모두 동일했고 파일 수456이다. harness는 별도 review 폴더에 있어 제품 map을 늘리지 않았다. parent는 copy cwd/src에서 find_spec을 확인했고 product import0이었다. child는 copy source SHA9dc를 읽은 다음 PPID assertion에서 중단됐다. actual child origin JSON·rootdir/pytest 선택 검증은 **미도달**이다.

실행 명령·환경은 `pre-run.json`/`parent-origin.json`에 기록했다. `-B -W error::ResourceWarning -X utf8`, copy/src PYTHONPATH, offscreen, no-bytecode, plugin autoload off/offline을 설정했다. pytest의 copy config/rootdir·고유 basetemp·no cacheprovider·선택7 감사는 runner에 준비됐지만 실제 pytest.main에 도달하지 않아 증명으로 세지 않는다.

| 손입력 | 결과 | 기존95와 관계·변경 없음 |
| --- | --- | --- |
| IR01 | NOT_RUN | PS001과 같은 정상 control, 127/6661 + 198/19402·wire4/facts2field |
| IR02 | NOT_RUN | candidate-None + shape text bool, collector/cursor0 교차 full tuple |
| IR03 | NOT_RUN | 같은 tight budget198/19402와 live usage2 별개 |
| IR04 | NOT_RUN | q17 header cut [68,8845]→[68,8859], 마지막 fetch0/close1 |
| IR05 | NOT_RUN | q4 FK 성공/EOF 후 fresh F identity, [29,4233]·F가 generic counter보다 첫 assertion |
| IR06 | NOT_RUN | old2 + A6/B22/C3 default lookup·독립 jobs.core wire3911 |
| IR07 | NOT_RUN | 실제 첫 management 기술 wire1607B/936d 뒤 fixed a9e mismatch·q10/[37,4516] |

copy/hash·spawn을 포함한 **중단 attempt 시간3.7748436초**, returncode1, timeout 아님, 자동 retry0이다. 이 시간은 성공한7의 시간이나 전체 문서/하네스 작성 시간이 아니다. precode/하네스 작성까지의 전체60초 목표는 충족했다고 주장하지 않는다. normal7 XML은 pytest 미진입으로 **MISSING_PRETEST_INVALID**이며 가짜 XML을 생성하지 않았다. helper 호출0, pB native 실행0/DB 작업0이다. child startup 자체의 전체 I/O audit는 미도달이며 관리 I/O0 성공 gate로 소급하지 않는다.

## 5. IR08: 작성자 실제 native2 읽기 감사만

`author-native-audit.json`, 사본 `author-new96.xml`, author parent/child origin 사본을 남겼다. report `36b6f629…`, final `7e32474d…`, seal `5811baf7…`, XML `f972496e…`가 전달 pin과 일치했고 seal78개 모두 raw/LF/size를 재확인했다. 원 XML96 고유각1·failure/error/skip0, audit selected96/phase288 PASS를 확인했다. 작성자의 기존 r1 감사FAIL/XML INVALID와 r2 실행 전 BLOCKED, r3 aggregation INVALID1은 이력으로 보존되며 pB 성공으로 바꾸지 않는다.

PS074 direct / PS075 forward 각각 새 :memory:1, CREATE12·close1, 실제 helper/collector/D16/matcher 각1, component4·facts constructor1이다. native C-event는 각 cursor92/execute92/fetchmany176/close92, fetchall0이며 bounded read inventory37+shape55를 로그와 대조했다. stage usage127/6661·198/19402, default_read0, cursor factory None184를 확인했다. direct는 cursor 개별 list가 비어 있으므로 C-event 합계176은 실측, stage71/105 분해는 exact query/rows와의 도출임을 분리한다. forward는 실제 cursor92/close완료 기록이 있다.

동일 native node의 call PASS에는 실제 Row/text/transaction 보존·before/after SELECT·trace/progress·finally rollback/close와 close 뒤 ProgrammingError 단언이 포함돼 있다. source code/globals의 copy origin과 parent→actual child PPID는 작성자 기록에서 일치한다. 작성자 native 증거의 이 한정 읽기 감사에서 결손은 발견하지 못했으므로 **IR08 추가 직접 실행을 요청하지 않는다**. pB native PASS를 주장하거나 원 default fetchall predecessor로 새 bounded 동작을 대체하지 않는다.

## 6. D18 metadata와 unit pin

`d18-metadata-inverse.json` 및 `unit-and-effective-binding-audit.json`을 생성했다. historical raw2와 observability 전체(original_binding5 포함)를 원형 보존한다. 새 rebinding exact6·coordinate ordered5 각exact3·effective map5를 확인했다. 현재 source SHA9dc와 함수 range4·raise2의 실제 AST/physical line이 일치한다. canonical SHA5를 직접 JSON/hash로 재계산했고 달라진 whole call은 empty-row2/r08-text33 둘뿐이다.

허용 metadata17 delta를 역복구해 원 fixture **181424B/a728 전체 raw byte 동일**임을 확인했다. unit 기존 함수 중 변경은 metadata 소비자 `_native_memory_fixture` 하나뿐이다. 이 명시 loader delta만 BASE span으로 역복구한 뒤 원unit 전체 prefix raw와 비교했고 일치했다. 원a728 pin도 회복된다. 나머지 unit old body를 편의상 대체하거나 새 source expected로 재생성하지 않았다. 새 D19 body append는 별도이며 원D18 오류·SQL·budget·반환 의미의 변경0이다.

## 7. 단일 span 제안 A·B — 실행0

`independent-site-proposals.json`과 정역 patch4를 **작성자 site manifest 내용 읽기 전에** 고정했다. 앞선 author seal 조회는 site 파일 이름/해시 목록만 읽었고 실제 old/new/span 내용은 열지 않았다. 이후 site manifest를 열어 겹침을 기록했다.

| 축 | 동결 source의 span·정역 | control→target·첫 assertion | 작성자와 중복 |
| --- | --- | --- | --- |
| A | source`:3454` for 한 span에 `shape_usage[:] = [0, 0]` 삽입; mutant `16e08b59…`·정역 byte 동일 | IR02→IR04, q17/[68,8859]의 첫 quota cut. 같은 다른 시점 LIMIT는 목표 검출 아님 | M06과 **동일 mutant bytes**, root PS009와 다른 독립 q17 full tuple |
| B | source`:3455` private call 표현식을 public `component_shape_wire(connection, component)`로 한 span 교체; mutant `215b3afc…`·정역 byte 동일 | IR02→IR05, surviving F의 동일 객체 identity 먼저. fake fetchall 지원으로 앞 AttributeError/default bomb을 피하도록 준비 | M16과 **동일 mutant bytes**, root PS014와 다른 FK close cut |

각 proposal은 AST syntax만 확인했고 mutant 파일 import/실행0이다. 원20+2로 새 count를 만들지 않는다. 아직 정상7의 직접 결과가 없으므로 control/target 적합성·실제 kill·MASKED 여부는 **NOT_RUN**이다. 향후 앞 parser/None/quota guard로 목표가 미도달하면 MASKED, 선택/import/driver/timeout/origin 오류는 INVALID로 구분해야 한다. 실제 site 실행은 별도 명시 승인 대상이다.

## 8. 결론과 미검증

정적 계약·D18 metadata·작성자 native 증거의 연결에서 제품 수정 요구는 없다. 다만 pB 독립 IR01~07을 완료하지 못해 **BLOCKED / S3 harness OPEN1**을 유지한다. 원 runner/log/정확 TEMP·동결 source4를 보존하고 자동 재시도·후보/기대 수선은 하지 않았다. root가 launcher 출처 계약과 새 실행을 명시하면 같은 입력7을 이어 검증할 수 있다.

combined797/원701/full/coverage/wheel/실3.11/새CI/원격·운영CURRENT/실제registry/owner·reader ACK·OS 동시성/실서비스/모델/장치·파일DB는 검증하지 않았다. 공유/Git·배정표·원 제출·원 plan/prep2 쓰기, 위임·새 pane·승인 UI 입력0이다. 봉인 후 rcy-claude04의 명시 지시까지 대기하며 자기 결과를 최종 승인하지 않는다.

<!-- R2 원문 시작 -->

# D19-PRODUCT-REVIEW-R2

**D19-PRODUCT-REVIEW-R2 REVIEW_READY / ACCEPTABLE / 제품 OPEN0·잔여 harness OPEN0.** w5:pB의 비작성자 제품 검토이며 rcy-claude04(w5:pC)의 R2 명시 활성화 범위에서 수행했다. 새 source/helper는 pA 작성물이다. pB의 옛 source/collector/손 oracle 전체를 자기 승인하거나 root의 최종 통합·공개를 대신하지 않는다.

동일 정상 source의 IR01~IR07 **7 PASS**, 각 변이 사본의 IR02 control **2 PASS**, 실제 목표 assertion **2 FAIL/kill**, 변이 MASKED0/INVALID0이다. 별개의 R2 초기 **preflight INVALID1(제품 시험0)**과 R1 원 INVALID를 모두 보존한다. 기대/source/oracle를 결과에 맞춰 바꾸지 않았다.

## 1. 입력과 원 이력 보존

BASE643/archive456/member-map·작성3+root1은 R1과 같다. 현재 공유 HEAD를 runtime BASE로 바꾸지 않았다. 새 TEMP3 각각에서 archive raw를 검증한 뒤 overlay4만 적용했고 비소유452·파일456을 전후 대조했다.

| 입력 | SHA256(raw=LF) |
| --- | --- |
| source129283B | `9dc967aa1a20ba859693f64d889a034aba5d9abe65d0112a5c09dee43006b8bb` |
| unit2127307B | `d57eabf2eaa74b1db224f64fb21fe0c4114c450cd33139dbd65df2eaaf5fdd9d` |
| fixture183259B | `60d821ec770f44d9601b43384620f73512c67f315a469fb2ffe979011b6b895b` |
| companion12145B | `f5f11756cdb5b6f3303363c93a8f2241c721b86a52870808d351ce589c6efe00` |
| 원 손 prep-inputs | `db8a1f1b3921832552d23f5d4ae23154da60c1daa26a2317f6970e70ee107b44` |
| 원 plan | `561f3919199fb9d3747795403bd7d074ca1323f7ed866c1065787313a3b95537` |
| 독립 probe byte 동일 사본 | `3d7bac08181ea04b012272b6d553f70fd41885455bc2e4f21faa4cfde1cbeb52` |
| 실제 성공 실행 runner FIX1 | `790ad5dfb3f4023d8e982a71cc318bbdfd9a4bcce7a0778375807f79ffd4c055` |

원 R1 seal28 전체 raw/LF/size와 원 plan/prep를 재대조했다. R1 runner/log/TEMP/INVALID는 변경0이다. R1의 정적 source 대조·read8/edge3/header6·public/default AST 보존·D18 metadata exact inverse·unit pin 복구·작성자 native2 읽기 감사는 같은 source4/원 증거 hash에 한정하여 연결하며 pB가 다시 실행했다고 하지 않는다.

## 2. D19PR-RUN-01 출처 재확인과 별도 setup 이력

R1은 Windows venv launcher로 child를 띄워 PPID 단일 hop guard가 실패했다. R2는 명시 결정대로 **sys._base_executable 직접 spawn**을 사용하며 `child.ppid == parent.pid` 단언을 그대로 유지했다. 실제 정상/변이3 모두 같은 parent47248에 대해 아래 actual child를 기록했다.

| 실행 | parent PID → actual child PID | PPID·실 interpreter·pytest |
| --- | --- | --- |
| 정상7 | 47248 → 44904 | exact PASS |
| A | 47248 → 35376 | exact PASS |
| B | 47248 → 3820 | exact PASS |

physical interpreter는 `C:/Users/gangd/AppData/Local/Programs/Python/Python313/python.exe`, 실제 Python **3.13.1**, raw SHA `03573716a7fcbd8b7fed8fe0163bbfbd3a852546920d6a666123f307c8dac7d9`다. `.exe`의 LF 가공 hash는 출처 판단에 쓰지 않았다. child origin에 실제 executable raw·version·script raw·venv site 경로·sys.path·실제 pytest file/version/raw·stdlib sqlite3 위치/raw·copy source/code/globals·cwd/PYTHONPATH를 기록했다. 실제 pytest는 `.venv/Lib/site-packages/pytest/__init__.py`이며 expected와 raw/path가 같다.

**R2 초기 preflight INVALID1도 숨기지 않는다.** 최초 새 runner `a429686a…`는 venv site를 append했다. PPID guard는 이미 통과했으나 pytest 실제 경로 == venv 기대 경로 단언에서 pytest.main 전에 중단됐다. initial child origin은 기대 pytest 파일 pin만 기록하고 실제 imported pytest 파일을 기록하지 않아 그 실제 경로는 미측정이다. 저장된 sys.path는 global site가 venv보다 앞선다. 이 검색 순서가 원인이라는 설명과 맞지만 미기록된 경로를 추측해 사실로 채우지 않는다.

그 runner/log/TEMP를 보존하고 `setup-fix1/physical_review_r2_fix1.py`라는 **새 이름/hash**로 수동 점검한 setup 최소보정을 했다. copy/src 다음에 venv site를 우선하도록 명시하며 실제 imported pytest 경로/raw도 기록한다. PPID/source/pytest guard는 유지했다. 원 probe·입력·기대는 byte 동일하다. 초기 preflight의 제품 call/collection0이었고, FIX1에서 정상7을 처음 실제 실행했다. 자동 retry loop0이며 초기 실패를 덮거나 동일 제품 정상7을 중복 실행하지 않았다. 이 수동 setup 보정은 `setup-fix1/pre-run-inputs.json`에 실행 전 이력으로 고정했다.

따라서 D19PR-RUN-01의 physical interpreter/strict PPID 요구는 새 실제 출처 증거로 재확인 해소됐다. 원 R1 OPEN/INVALID snapshot과 원 보고는 그대로이며 최종 종결·인수는 오케스트레이터 소관이다.

## 3. 정상7의 실제 결과

`setup-fix1/normal7/result.xml`은 고유 testcase7·failure/error/skip0이다. setup/call/teardown **21 phase 전부 PASS**이고 선택7의 literal 순서·중복0·skip/xfail0을 실제 collection에서 감사했다. copy config/rootdir·copy cwd/src·실제 helper/code/globals source SHA9dc가 일치한다.

| 입력 | 직접 결과와 관측 |
| --- | --- |
| IR01 | PASS. collector/D16/matcher 각1, inventory37/[127,6661], shape55/[198,19402], bounded fetch71/105, 독립 wire4/facts2field·frozen/slots/reprFalse·default0 |
| IR02 | PASS. exact ValueError `INVALID_INVENTORY_READ_BUDGET`, validation inventory→shape, collector/D16/matcher/cursor0. None 앞 입장 검사 |
| IR03 | PASS. same budget198/19402, live usage2 별개·각 초기[0,0], 실제 stage 최종127/6661·198/19402, budget 불변 |
| IR04 | PASS. exact collection LIMIT, shape query17 header에서 [68,8845]→[68,8859], 마지막 fetch0/close1, component1 wire만 완료 |
| IR05 | PASS. 실제 FK close F와 surviving error **동일 객체**, query4/[29,4233]·fetch1/close시도1/완료0, component wire0 |
| IR06 | PASS. public 기본 old2 core1/verify6/index8, per-read A6/B22/C3, fetchall31/fetchmany0·독립 jobs.core3911B |
| IR07 | PASS. management 실제 wire1607B/SHA936d 뒤 fixed a9e mismatch, exact `_ProfileShapeError('SCHEMA_COMPONENT_MISMATCH')`, inventory127/6660·shape q10/[37,4516], 다음 component0 |

정상7의 copy 준비 포함 **3.3815645초**, 실제 helper call을 포함한 개별 call 시간은 verified-evidence에 있다. IR01은 기존PS001과 중복 control이고 IR02~07은 가족은 겹치되 원95와 다른 full tuple6이다. 정식 ID·분모 증분0이며 새 제품의 전수검증을 뜻하지 않는다.

product phase audit에서 DB connect/socket/subprocess/file I/O 이벤트0, parent product import/DB0이다. protocol driver는 실제 제품 함수를 감싸 원 호출에 위임했고 Projection/wire/fingerprint 결과 stub0이다. 원 함수 복원은 모든 정상·변이 node에서 확인했다. 오류 cursor의 고의 close 실패는 정상 close완료처럼 세지 않는다.

## 4. 단일 변이 A·B — 정상7 gate 뒤 실제 실행

정상7의 return0·완결 XML PASS7과 raw copy 보존을 실제 확인한 뒤에만 각 축의 새 OS TEMP를 만들었다. R1에 먼저 고정한 before/after 한 contiguous span을 적용했고 역 patch로 원 source bytes가 정확히 회복됨을 확인했다. 수정은 TEMP source 한 span뿐이고 unit/probe/prep/oracle/나머지 overlay3/비소유452는 그대로다. mutant import도 이 gate 뒤에만 했다.

| 축 | source와 실제 순서 | 첫 assertion·결과 |
| --- | --- | --- |
| A: component마다 usage reset | mutant `16e08b593daa7d0c9dd0785fc287f923bc7760c2e6723b51f87db0b67ebe8bd5`; **IR02 control PASS → IR04 target FAIL** | `test_independent.py:258` **FIRST_QUOTA_ERROR**: 원 LIMIT 대신 actual error=None. 실제 shape55·wire4까지 정상 반환했고 usage reset 시작 query가1/11/18/49였다. 첫 quota 목표의 첫 하위단언에서 검출. **kill1/MASKED0/INVALID0** |
| B: private→public wrapper | mutant `215b3afc4fd0f3589123cfc182623c3b0824318d044fd2421a862114a56df9d0`; **IR02 control PASS → IR05 target FAIL** | `test_independent.py:251` **FIRST_F_IDENTITY**: 동일 F 대신 ValueError `Unsupported component shape`. 실제 q4 FK fetchall1·close시도1/완료0에 도달했고 public/default read4. 앞 AttributeError·driver 실패가 아님. **kill1/MASKED0/INVALID0** |

A에서는 더 좁은 뒤 단언 `FIRST_QUOTA_CUT_Q17` **자체는 미도달**이다. 직전의 동결된 첫 quota-error 단언이 actual None을 검출했기 때문이다. 이를 그 뒤 q17 단언의 FAIL이라고 기록하지 않는다. 실제 query17의 변경 usage는[31,4328]→[32,4342]였고, 전체55 완료/wire4와 component 경계 reset을 관측했다. 이는 목표 누적 예산 제한이 사라진 직접 반사실이며 다른 선행 guard가 목표를 가린 MASKED가 아니다.

B는 원 driver가 fetchall도 지원하므로 단순 미구현 method로 죽지 않았다. 같은 fresh F가 실제 FK cursor close에서 발생한 뒤 public SQLite wrapper가 ValueError로 바꾼 것이 첫 identity assertion FAIL에 연결된다. generic default/fetchmany 계수보다 이 assertion을 먼저 실행하는 원 probe를 바꾸지 않았다.

각 XML은 control/target 고유2·failure1/error0/skip0이고 setup/teardown4 PASS·call control PASS/target FAIL이다. A copy 포함3.3971424초, B3.3339248초, 성공 runner의 copy/검사/실행 전체는 **10.5842036초**다. 초기 preflight3.8926054초는 이 성공 실행 시간과 별도다. 문서·harness 작성시간까지 포함한60초 달성을 주장하지 않는다.

A/B는 작성자 M06/M16과 **동일 mutant bytes**인 두 site의 독립 실행 증거다. 별도 변이2를 신규 count로 더하거나 다른18개 의도/실제 mutation을 검증했다고 하지 않는다. 정상7+변이4의 실행 testcase는11개(9PASS/목표2FAIL)이나 중복 IR02 control을 새 semantic ID로 세지 않는다.

## 5. 판정 범위와 미검증

R1 정적 검토와 같은 source4에 대해 새 helper의 budget 입장·usage 분리/누적·bounded 연결·default runtime lookup/old2·FP/error/F identity의 독립 교차 입력7을 직접 확인했다. 신규 제품 발견 OPEN0이고 요구된 두 single-site 실제 목표 assertion FAIL도 확인해 **이 private helper delta는 ACCEPTABLE**로 보고한다. 자신의 옛 source 의미/독립 hand 자체에 대한 최종 승인과 구분한다.

IR08은 명시 제외대로 실행0이다. 작성자 PS074/075 native2 읽기 감사의 귀속과 한계는 R1 그대로다. native DB 신규0·파일DB0, combined797/원701/full/coverage/wheel/실3.11/새CI/원격/실서비스·모델·실장비는 실행하지 않았다. caller stable-view·CURRENT·registry 실제 row·owner/admission/ACK 권위는 확인 대상이 아니다.

원 R1·R2 initial preflight를 동결 보존하며 최초 setup INVALID를 성공 테스트로 바꾸지 않는다. 공유 source/unit/fixture·배정표·공용문서·Git쓰기·위임/새 pane·승인 UI0이다. report/inputs/seal 및 모든 XML/log/origin/실제 관측은 review-r2에 두고, root 인수 후 별도 지시까지 대기한다.
