# G09a-REGISTRY-D20 제품 독립 검토

이 문서는 비작성자 w5:pB의 D20 제품 독립 검토 보고를 바이트 그대로 싣는다. 작성자는 w5:pA이고, 범위 작성·검토 활성화·인수는 오케스트레이터 rcy-claude04다. 오케스트레이터는 보고 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.

- 범위: root 제안 r2 `build/g09a-registry-d20-scope/proposal-r2.md` raw SHA256 `262fc3b79c3c03acbede9c361f2b87afe51fe7682bc49453d18fa1e62f265c81`와 채택 기록 `adopted.json` `1f94954d939988a5a43e9392b1bd3561d14c44db078fa0b09a1c0d5ad3ed43d1`의 root 보정 A1이다. A1은 native-memory fixture 재결속과 append-only 원본 변경이다. 범위 검토는 pB R1 CHANGES_REQUESTED(S2 3건, report `781fb13e94f30d84509151780c6c24438f179c7563405ef431f8882dd90210bd`) 뒤 r2 재확인 ACCEPTABLE(OPEN 0, `2f847eb29f29b43e5fd9a3797ce197af05ea78b8a462acadae8e96f3f795251c`)이다.
- 작성자 증거: `build/g09a-registry-d20-implementation/report.md` raw SHA256 `494f7de9e139851e3ad75d09f6b04b263f52b688b673b554bfffb0a253fe9b2a`. 후보 LF SHA256은 source `2ad56feb2ff4f6a141f7b7076447ab618a78fe15f3a866278746e8cbd27b4052`, unit `aa9b68e8da46dc6f581b5ceddd56d8cf3b6b523678446199d4503abd55db1bc6`, fixture `cc4fa7e3debae43668d4e35ad117a869177776ec179939624bc5418462856e31`이다.
- R1 원문: 아래 구분선 다음부터 끝까지다. 원 파일 `build/g09a-registry-d20-product-review/report.md` raw SHA256 `b07c7a149a3175a652edecfd7f8ffe3ad370f126d5dc90093112317225920737`. 결론은 ACCEPTABLE, S0~S3 OPEN 0, 단일 변이 KILLED 8이다.

build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 private helper delta에 한정되며 public CURRENT·owner/ACK 권위나 Windows 실장비 완료를 뜻하지 않는다.

<!-- R1 원문 시작 -->

# G09a-D20-PRODUCT-REVIEW-R1

판정: **ACCEPTABLE — S0~S3 제품·시험 발견 OPEN 0.** pA 작성 후보에 대한 pB의 비작성자 검토다. 이 판정은 D20 private helper와 지정 회귀 범위에 한정하며 통합·full·공개 승인이 아니다.

기준은 `449006d2eb0456bb815e8908e7510f1317b4a7cc`, 채택 범위는 proposal-r2 `262fc3b7…`와 adopted A1 `1f94954d…`다. 입력 전체 SHA/크기는 `inputs.json`, 독립 정적 계산은 `static-audit.json`, 실행 후 재대조는 `final-audit.json`에 고정했다. 후보 source `2ad56feb…`, unit `aa9b68e8…`, fixture `cc4fa7e3…`, root companion `7a5949a9…`는 요청값과 같다. 작성자 seal 61파일을 실행 전후 모두 다시 해시했고 변경은 없다.

## 코드·oracle·A1

- `schema.py:3463` 이후만 추가됐다. 기존 LF 129283B 전체와 모든 기존 top-level AST가 BASE와 동일하다. 기존 `_read`·S1·D14~D19·public API·D18 실제 좌표는 바뀌지 않았다.
- `schema.py:3475` helper는 세 budget을 read 전에 검사하고 D19를 그대로 호출한다. None/원 오류를 유지한다. registry SQL 3개는 새 usage 하나를 공유하고 inventory·shape의 usage와 분리된다. reader의 header/타입/한도/driver 오류가 선행하며 physical→전체 registry 목록→pointer 순서로 멈춘다. 중복을 지우는 set 비교가 아니다.
- pointer는 exact singleton/int epoch와 소문자 ASCII hex32/64를 자체 fullmatch로 검사한다. NORMAL의 NULL·epoch0, DB_COMMITTED의 양수 signed64 범위를 확인했다. 반환은 frozen/slots DTO다. BEGIN/commit/close/쓰기·권한 부여·public inspector 배선은 추가하지 않는다. 같은 연결의 안정 view는 caller 전제이고 FreshPointer는 실제 fresh/owner/ACK 증거가 아니다.
- unit `:17320`의 기능43행은 PASS4/VERSION6/REGISTRY9/POINTER13/STAGE3/BUDGET7/DRIVER1, N39/P4다. 각 음성행은 정확 오류 class/args 또는 원 driver 객체와 SQL prefix를 함께 단언한다. N은 실제 memory SQLite이고 P만 2행 version·registry 중복·inventory/registry driver 오류를 합성한다. CHECK 무시로 만들 수 없는 PK 중복을 native라고 주장하지 않는다. reader가 먼저 거부하는 REAL/BLOB은 INVALID_RESPONSE다.
- `:17542` 감사는 golden 306337B/`8b361190…`, 손 literal SHA `078ea325…`, 각 profile 행 전체, 43 literal ID·가족·N/P·선택44·skip/xfail0을 확인한다. 제품 catalog/parser로 expected를 만들지 않는다. 별도 AST literal 읽기와 golden 비교도 일치했다.
- 독립 재계산: header `12+34+69=115B`; J registry `52+4×81+4×4=392B`; NORMAL `32+6=38B`, COMMIT `32+32+12+64=140B`이므로 **545/647B**다. LJC registry는 `181+12×81+12×17=1357B`로 **1510/1612B**다. J 행수6, row5의 `[5,507]`, text544의 `[6,545]`, header11의 `[0,12]`/fetch0 단언과 맞는다. 같은 budget 객체의 세 usage 분리도 실제 관측한다.
- A1 fixture 차이는 source binding1·rebinding SHA3·prior_line5의 **정확9개**다. 이 값만 역치환하면 **183259B / `60d821ec770f44d9601b43384620f73512c67f315a469fb2ffe979011b6b895b`** 전체가 복원된다. current 좌표·DDL·SQL·입력·expected·quota·effective call5는 그대로다. 기존 unit 정의 중 변경은 `_native_memory_fixture` 하나뿐이다. historical raw2/original_binding5 검사는 유지하고 직전 D19 prior_effective5 및 전체 fixture 역복구 검사를 추가했다. 최초 D18 historical과 직전 D19를 혼동하지 않는다.

## 직접 실행

작성자 결과를 아래 실행으로 소급하지 않았다. 작성자 base.tar의 CRLF 표현 396경로를 포함해 **460개 전부를 BASE의 실제 Git blob과 독립 대조**했다. LF 실행 사본은 정확 blob bytes에 후보4를 overlay했다. CRLF 사본은 모든 `.py`를 CRLF로 materialize하고 canonical fixture bytes를 보존했다. Git clone/checkout 명령은 사용하지 않았다.

| 조건 | property / schema / API | setup·call·teardown | child 시간 / pytest 시간 |
| --- | --- | --- | --- |
| LF | 3 / 553 / 285 = **841 PASS** | 각841 PASS, failure/error/skip0 | 6.223초 / 5.607초 |
| source·시험 CRLF | 3 / 553 / 285 = **841 PASS** | 각841 PASS, failure/error/skip0 | 6.468초 / 5.859초 |

두 XML은 완결됐고 전체 ID가 순서까지 동일하며 각각 고유841개다. XML SHA는 LF `22d93d29ebf68ce803712e148dffbddb7f8181e67d0046c78aa64a6d980dd866`, CRLF `ab6617e1e7d463829c1e65b79f3369e12948ee8748212f9077ae6ad2187a7974`다. CRLF source의 raw SHA는 `34734d24…`, LF 정규화 SHA는 동일한 `2ad56feb…`다.

부모는 제품 import/DB 0이고 실제 child는 physical Python 3.13.1을 직접 실행했다. PPID=parent PID, 실행파일 SHA·venv site-packages·module/code/globals/find_spec·사본 cwd/rootdir/pytest 설정/PYTHONPATH를 각 `origin.json`에 기록했다. offscreen/no-bytecode/offline/no-cacheprovider/고유 basetemp/ResourceWarning error를 적용했다. 각 사본의 비소유456파일 raw는 전후 동일하다. 시험 자체의 native write-authorizer·I/O guard·transaction/factory 보존·실제 cursor close·caller 후속 SELECT·최종 연결 close 단언도 통과했다. DB는 격리 시험의 합성 memory 및 기존 S1의 소유 TEMP 파일에 한정한다.

## 단일 변이8

작성자 미채택 DM01~08을 이번 검토에서 채택해 계획과 정역 span을 먼저 고정했다. 새 사본마다 source 한 연속 span만 바꿨고 unit/expected/fixture는 변경하지 않았다. 각 **원43+감사1**을 한 번 실행했다. 정상44의 대조는 앞의 LF 정상 실행에 포함된다. 모든 mutant XML은 고유44, setup/teardown 각44 PASS, 오류·skip0이며 실패는 전부 call의 AssertionError다. 정역 patch·mutant SHA·정확 실패 전문은 `mutation-plan.json`, 각 `runtime.json`, `final-audit.json`에 남겼다.

표의 행 번호는 고정 candidate unit의 실제 첫 실패 위치다. RG는 `test_private_registry_facts[PRIVATE-RG…]`를 줄인 것이다.

| site | 변경 | 전체 실행의 첫 FAIL | 계획 target의 첫 FAIL | 판정 |
| --- | --- | --- | --- | --- |
| DM01 | registry entry budget 검사 생략 | RG001 :17436 `D20_THREE_ENTRY_BUDGETS_FIRST` | RG036 :17436 같은 단언 | KILLED |
| DM02 | pointer 전 registry usage 초기화 | RG001 :17471 손 total `[1,107] != [6,545]` | RG039 :17500 LIMIT 대신 오류 없음 | KILLED |
| DM03 | future version을 MISMATCH로 낮춤 | RG008 :17500 UNSUPPORTED 대신 MISMATCH | RG008 동일 | KILLED |
| DM04 | 목록을 set equality로 비교 | RG017 :17434 SQL prefix가 ②에서 멈추지 않음 | RG017 동일 | KILLED |
| DM05 | dataset hex 대신 길이만 검사 | RG023 :17500 MISMATCH 대신 오류 없음 | RG025 :17500 동일 | KILLED |
| DM06 | NORMAL operation/digest NULL 검사 제거 | RG026 :17500 MISMATCH 대신 오류 없음 | RG027 :17500 동일 | KILLED |
| DM07 | COMMIT epoch0 허용 | RG030 :17500 MISMATCH 대신 오류 없음 | RG030 동일 | KILLED |
| DM08 | registry driver 예외를 새 오류로 덮음 | RG043 :17490 `D20_ORIGINAL_DRIVER_IDENTITY` | RG043 동일 | KILLED |

최종 읽기 판정은 **KILLED8 / MASKED0 / SURVIVED0 / 실행 INVALID0**이다. DM01의 뒤쪽 ValueError 단언은 entry-validation 단언에서 먼저 실패해 미도달이다. 이를 별도의 ValueError assertion kill로 세지 않는다.

초기 기계 분류기는 모든 변이에서 RG001을 무관 control로 가정해 DM01/02를 INVALID로 기록했다. 실제로 RG001은 두 변경의 validation/누적 usage에 직접 영향을 받으므로 그 가정이 잘못됐다. 이 원 summary/result는 그대로 보존했다. 새 실행 없이 기존44 결과를 읽어, literal 감사 PASS와 DM01의 RG042 PASS·DM02의 RG005 PASS, 목표 AssertionError 및 완전한 phase/XML을 확인해 분류만 정정했다. 이 두 product control의 선택은 사후 읽기 확인임을 `final-audit.json`에 명시했다. mutant 8회 child 시간 합계는 15.943초다.

## 한계와 인계

제품 실행 전 archive raw=blob 가정과 JSON pointer 경로 가정의 정적 preflight 실패, inline 명령 quoting 오류, 실행 후 span의 문자/byte offset 혼동에 따른 감사 도구 오류를 보존했다. 모두 제품 pytest 밖의 도구 오류이며 원본·기대 변경이나 정상/변이 재실행으로 덮지 않았다. 최종 감사에서는 UTF-8 문자 span 정역 적용과 실제 raw SHA를 함께 검증했다.

공유 src/tests/docs/배정표·author/companion·Git 쓰기, 네트워크·사용자 DB·실서비스·위임은 0이다. full/coverage7/wheel/실3.11/원격 CI는 이번에 실행하지 않았다. 실제 공개와 전체 회귀·새 원격 성공은 오케스트레이터의 별도 gate다. 추가 수정 요청은 없다.
