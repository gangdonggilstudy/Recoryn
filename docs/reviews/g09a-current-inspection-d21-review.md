# G09a-CURRENT-INSPECTION-D21 제품 독립 검토

이 문서는 비작성자 w5:pB의 D21 제품 독립 검토 보고를 바이트 그대로 싣는다. 작성자는 w5:pA이고, 범위 작성·root companion·검토 활성화·인수는 오케스트레이터 rcy-claude04다. 오케스트레이터는 보고 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.

- 범위: root 제안 r2 `build/g09a-current-inspection-d21-scope/proposal-r2.md` raw SHA256 `3fbc09f1075069593c0164b1d6706701cce9a775ad4e71b6be42ec86f453cb7a`와 채택 기록 `adopted.json` `406b37b464f1748130d4ec33adc6dd890b5f15b72772c6ec1bd308a3b23d22d3`이다. 범위 검토는 pB R1 CHANGES_REQUESTED(S2 3건, report `774c13c1ef7e5743a6dc8eae04e9aa73c37bda160a6e0e4a3805803994ecda53`) 뒤 r2 재확인 ACCEPTABLE(지적 3건 해소, 새 OPEN 0, `12ce9d2f02e995ba24c261d9f5f1d4415f22435f258d9fb4abd5f16bfe16d4e2`)이다.
- 작성자 증거: `build/g09a-current-inspection-d21-implementation/report.md` raw SHA256 `acf2937afcdcd1e0e7cf03060abdbb559b0d9e65abcddbc257d72b60094d1d39`. 후보 LF SHA256은 source `e476503ea340932aeeef73d0fe7fed616f7bedae2b860db2969abe909ca622e3`, unit `00d9a038d88dca5d74defa555b4d3a949e7ba981fa1ba86168013f17e8ccc443`, fixture `da3f86e2016f663dd47cdb7898bcf4b06e2fd8f563cb1b53917b202201591d87`이다. root companion은 `78e899a2dc770b3169636f70a4eb82445ae899fb1ec12aa87ee9b4f25be3e067`이다.
- R1 원문: 아래 구분선 다음부터 끝까지다. 원 파일 `build/g09a-current-inspection-d21-product-review/report.md` raw SHA256 `cc7cfc8bfbce858e9f87d8840982902503823ba4e09dbeb2aa261ebc7398de2a`. 결론은 ACCEPTABLE, S0~S3 OPEN 0, 단일 변이 KILLED 8이다.

build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 private helper delta에 한정되며 public CURRENT·owner/ACK 권위나 Windows 실장비 완료를 뜻하지 않는다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — S0/S1/S2/S3 OPEN 0.**

G09a-D21-PRODUCT-REVIEW-R1, pB 비작성자 검토. 발견·수정 요청은 없다. 기준은 `2b5d9ba06afebe9230885542f8349489f205e745`, 채택 r2 `3fbc09f1…`·adopted `406b37b4…`다. BASE CI3 성공은 root 통지에 귀속하며 원격 재조회0이다. 이 판정은 지정 private 증분의 검토이며 최종 통합/공개 승인은 root 소관이다.

## 정적 대조

- `schema.py:3560~3618`: 기존 **132858B 전체 prefix와 기존 AST 불변**이다. budget 선검사3→D20 위임1회→분류4쌍/None으로 옮긴다. exact type·`args==(code,)`만 매핑하며 그 밖은 bare raise다. S1 ValueError·driver·unknown/subclass/args2·TypeError를 접지 않고 추가 read/쓰기/트랜잭션은 없다. CURRENT의 ComponentFact 순서·정확 pointer 객체, 비CURRENT의 빈 사실, frozen/slots/repr=False는 계약과 맞는다.
- unit `:17803~18123` 및 REUSE 본문: REUSE43/CODES4/PASSTHROUGH10=57, 감사1이다. N39/P8/S10을 실행 기록에서도 확인했다. r2에서 손으로 고정한 오류→분류표로 REUSE43 전체를 별도 재계산해 일치했다. components는 golden에서 전사한 D20 손 literal의 앞3칸이며 제품 catalog/분류기로 expected를 만들지 않는다. golden·전사 hash·선택 ID·skip/xfail0 감사도 유지된다.
- CODES의 사전 plan `dc8f177a…`는 작성자 실행 입력/preview와 같고, 손 I37/S55 SQL 전체를 candidate literal과 별도 비교했다. 직접 실행에서 ① inventory37→SCHEMA_CHANGED(:3389), ② 첫 read1/fetch0→CAPABILITY(:3284), ③ inventory3→UNSUPPORTED_ENGINE(:3351), ④ inventory37+shape55→실제 S1 ValueError(:657)를 확인했다. 모두 registry0이며 예상 phase·첫 오류·SQL prefix와 일치한다. ④는 실제 D20 위임이 잡아 재전파한 **제품 생성 예외**와 최종 오류를 `is`로 비교했고, source traceback과 identity 기록도 읽어 확인했다. 기대 예외 stub이 아니다.
- fixture 차이는 source binding 및 rebinding SHA의 **metadata4곳뿐**이다. 역치환하면 D20 원본 **183259B / `cc4fa7e3debae43668d4e35ad117a869177776ec179939624bc5418462856e31`** 전체가 복원된다. 기존 unit 정의 중 바뀐 것은 허용된 `_native_memory_fixture`뿐이다. D21→D20 역복구를 더하고 D20→D19 전체 역복구·최초 D18 raw/binding·effective call5·current 좌표·예산/의미 단언은 유지했다. 기존 native 회귀도 같은 후보에서 통과했다.
- root companion도 함께 검토했다. BASE 대비 `_private_current_inspection_nodes` 한 함수와 selected-scope union 한 항만 추가됐다. 새57+감사1의 **58 node 전부**가 정상 session의 선택/감사에 포함됐고 기존 선택·fixture guard는 그대로다. 생성기 raw `f83a8a10…`도 요청값과 일치한다.

## 독립 실행

작성자 PASS를 아래 직접 결과로 소급하지 않았다. 작성자 archive의 **461개 전체를 BASE Git blob과 대조**한 뒤 후보3+companion을 얹었다. LF 사본과 모든 `.py`가 실제 CRLF인 사본을 각각 materialize했으며 canonical JSON fixture는 원 bytes다. Git clone/checkout 명령은 실행하지 않았다.

| 조건 | property / schema / API 수집·PASS | failure/error/skip | child / pytest 시간 |
| --- | --- | --- | --- |
| LF | 3 / 611 / 285 = **899/899** | 각0 | 7.218 / 6.583초 |
| source·시험 CRLF | 3 / 611 / 285 = **899/899** | 각0 | 7.193 / 6.541초 |

각 setup/call/teardown899 PASS, 완결 XML·고유 ID899이며 두 조건의 ID 순서도 같다. 신규58이 추가된 **841+58=899**이고 formal 분모 증분0이다. physical Python3.13.1 직접 child·PPID 단일 hop, copy module/code/globals/find_spec·cwd/rootdir/config/PYTHONPATH, 명시 venv site-packages를 기록했다. 부모 제품 import/DB0, offscreen/offline/no-bytecode/no-cacheprovider/고유 TEMP/ResourceWarning error다. 모든 사본의 비소유 **457개 raw 전후 동일**과 원 후보/작성자 seal54파일의 실행 전후 불변을 재검사했다.

## 단일 변이8

CM01~08을 채택해 실행 전 span·정역 patch·control·target을 `mutation-plan.json`에 고정했다. 각 새 LF 사본의 source 한 연속 span만 바꾸고 원 unit/fixture/기대를 유지해 **신규58을 각 한 번** 실행했다. 아래 행 번호는 고정 candidate unit의 실제 목표 call AssertionError 위치다.

| site | 변경 | target / 첫 목표 assertion | 결과 |
| --- | --- | --- | --- |
| CM01 | RuntimeError 전체 catch | CI056 :18054 `D21_UNEXPECTED_EXACT_OBJECT_PASSTHROUGH` | KILLED |
| CM02 | inventory exact type→isinstance | CI051 :18054 동일 객체 전파 | KILLED |
| CM03 | singleton args→앞1개 비교 | CI054 :18054 동일 객체 전파 | KILLED |
| CM04 | UNSUPPORTED→INVALID | CI008 :17851 kind 불일치 | KILLED |
| CM05 | unknown code→INDETERMINATE | CI048 :18054 동일 객체 전파 | KILLED |
| CM06 | S1 ValueError→INVALID | CI047 :17968 실제 제품 예외 identity | KILLED |
| CM07 | 비CURRENT profile_id=F2_J | CI005 :17860 빈 사실 위반 | KILLED |
| CM08 | CURRENT pointer=None | CI001 :17838 FreshPointer 타입 위반 | KILLED |

**KILLED8 / MASKED0 / SURVIVED0 / INVALID0**, 오분류 정정·자동 재실행0이다. control은 CM08의 CI005, 나머지 CI001 및 각 literal 감사가 PASS했다. 각 XML 고유58·setup/teardown58 PASS·error/skip0이며 실패는 call AssertionError다. CM01의 전체 첫 실패는 CI005지만 CI056도 별도로 실제 목표 assertion에 도달했다. 목표와 전체 첫 실패를 혼동하지 않았으며 정역 patch/actual mutant SHA·실패 전문을 보존했다. 변이 child 시간 합20.462초다.

## 입력과 미검증

| 고정 LF raw 입력 | SHA256 |
| --- | --- |
| candidate schema.py | `e476503ea340932aeeef73d0fe7fed616f7bedae2b860db2969abe909ca622e3` |
| candidate test_schema_catalog.py | `00d9a038d88dca5d74defa555b4d3a949e7ba981fa1ba86168013f17e8ccc443` |
| candidate native fixture | `da3f86e2016f663dd47cdb7898bcf4b06e2fd8f563cb1b53917b202201591d87` |
| root companion | `78e899a2dc770b3169636f70a4eb82445ae899fb1ec12aa87ee9b4f25be3e067` |
| proposal-r2 | `3fbc09f1075069593c0164b1d6706701cce9a775ad4e71b6be42ec86f453cb7a` |
| adopted.json | `406b37b464f1748130d4ec33adc6dd890b5f15b72772c6ec1bd308a3b23d22d3` |

작성자 report/seal/plan의 요청된 full raw SHA도 직접 대조했으며 `inputs.json`에 고정했다. 세부 근거는 `static-audit.json`, `semantic-audit.json`, `final-audit.json`과 조건별 XML/log/origin이다. 이전 D20 리뷰의 일반 실행 하네스만 재사용했고 이번 제품 oracle/실행 결과는 별도로 검증했다.

full/coverage7/wheel/실3.11/새 원격 CI는 실행하지 않았다. 실제 public inspector·안정 cut 소유·driver 분류·legacy·journal/floor/identity·owner/ACK는 미구현/별도 범위다. 공유 src/tests/docs/배정표·원 후보/companion·Git 쓰기, 네트워크·실사용자 DB·실장비·다른 pane 입력·위임은0이다. 모든 결과를 소유 폴더 안에서 동결해 root 인수를 기다린다.
