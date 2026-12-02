# G09a-LEGACY-LIBRARY-D24 제품 독립 검토

이 문서는 비작성자 w5:pB의 제품 검토 보고를 아래부터 byte 그대로 싣는다. 작성자는 w5:pA이며 D04 이후 property 선택도 pA가 썼다. 문서 초안은 w5:p9, 문서 검토는 w5:p8, 최종 판정·공개는 rcy-claude04다. 원문의 상태는 검토 당시 기준이고, 이 머리말은 제품 재승인이나 D24 정확 tree QA/CI 완료 판정이 아니다.

- 범위: D04 이전 root 작성 `build/g09a-legacy-library-d24-scope/proposal-r2.md` raw SHA `3deec9addfdc4cfcda3f7978afffd16bb3b698c04655eb80f3ad655a59c98594`, 채택 `b42237035fd3bee9e0439ad1f3ab392a632ee99b68335973c1c993bec4a25b98`. 원 r1 `c80cc786…`는 보존됐다. pB 범위 R1 `5e98c311…`의 S2 D24R-01은 r2 재확인 `cab50ae6…`에서 CLOSED1/새 OPEN0이었다.
- 작성자 report raw SHA `6db399979e53af04246ee0176aa200db5db8ba889b306b5b56d3d518adef7150`, seal `fdde71af82781c9a0bce5832df986ee10f3abadd6568c33af648ba35b0dff30f`, plan `79041188fec9da9c9adceb2c4c7385a08f39426984423b4427c5333a8fc897ab`. 최초 URI 실행기 call FAIL16/감사 PASS1과 최종 attempt2 신규17·회귀714 PASS를 구분한다.
- 후보 LF SHA: source `b50bdcb8ce5c8a57666818e6ba86fa6c3f9bf796666b53882c5437ac4c336719`, unit `9e58517c179afb383d5d8570085dd95f69344fd64bd07ca13e62d25cabe2f3a7`, native fixture `a4aa147491ca822023f522ec7fd0d7bf484d7e0655aa2c0ae1ee82515bcb40b8`, property `d2dbcdb7420536ec2b520c8201fc673487a2ec2e7f49b89910311b370ae317d3`.
- D04 이전 root companion은 사용하지 않는다는 root 결정이다. pA는 읽지 않았다고 보고했고 pB는 같은 규칙으로 candidate bytes 전체를 재구성했다. 동일 bytes만으로 열람 이력을 증명하지 않는다. 이력 조사도 D04 이전 root의 빈 Library 생성 조사이며 독립 oracle가 아니다.
- 원문 `build/g09a-legacy-library-d24-product-review/report.md` raw SHA `5b11a6f28c79c34e7254f5bef66e5b40aa39fad4756868b0bc506bd6ea4c1131`: ACCEPTABLE/OPEN0, LF·CRLF 각999 PASS, 단일 변이 KILLED6. docstring의 `without authority` 복원은 권고 수준이며 필수 제품 수정이나 반영 완료로 쓰지 않는다.

build/TEMP는 로컬 증거 위치이며 Git 정본이 아니다. 보고 본문은 수정하지 않았고 schema 사실 외의 migration·초기화·caller view 소유·history 권위·owner/ACK·실장비 보장은 별도다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — S0/S1/S2/S3 OPEN 0.**

G09a-D24-PRODUCT-REVIEW-R1, pB 비작성자 검토. 제품·시험 필수 수정 요청은 없다. D04를 읽고 BASE `5ab85343f392d1c09bc388e71109f564fa5c2ac5`의 r2/adopted만 적용했다. CI46327376030 success3은 root 통지에 귀속하며 원격 재조회0이다. 최종 인수 및 이후 정확 tree QA는 별도다.

## 코드·oracle·준비

- source는 D23 helper의 **docstring/for/physical predicate 세 줄 + 7행 표 append**뿐이다. 세 줄을 되돌리고 append를 제외하면 **BASE LF142134B 전체와 AST/좌표가 복구**된다. 옛 Jobs 상수는 raw 불변이며 새7행은 Jobs4 `(0,1)`·Library3 `(1,)`로 독립 손 표와 정확히 일치한다. 기존 검사/위임/오류 순서를 바꾸지 않는다. Library0/2/음수 INVALID·future UNSUPPORTED, D23 동작 보존은 실행에서도 확인했다.
- docstring에서 `without authority`가 빠져 명시성은 약해졌다. 그러나 helper는 같은 caller stable view의 schema 사실을 읽을 뿐 소유/허가 동작이나 권위 타입을 추가하지 않는다. 규범의 비권위 계약도 유지된다. **문구 복원은 권고 수준이며 필수 수정/제품 OPEN은 아니다.** 이 판정은 migration·초기화·owner/ACK 인증을 포함하지 않는다.
- 신규 **PASS3/VERSION7/SHAPE3/MATCH3=16+감사1**, N16이다. 결과16을 r2의 별도 손 목록과 재대조했다. Library FP/version/객체는 golden과 비교하고, 실제7행 표 전체도 독립 손 literal과 대조한다. 제품 표/반환값으로 expected를 생성하지 않는다. 기존 D23 literal·helper·decorator 포함 시험 **8블록 raw와 기존 top-level AST 전부(loader 제외)**가 보존됐고 D23의43 node가 같은 후보에서 통과했다.
- 사전 plan `79041188…`의 단계별 prefix와 실제16행의 SQL 배열이 전부 일치했다. 각 행은 사본의 Library를 한 번 생성·close한 뒤 준비하고 생성자를 다시 부르지 않는다. 제거 대상은 golden의 전체 객체이며 trigger→index→table 순서를 확인했다. 준비 쓰기와 helper 경계의 write/I/O0을 구분한다.
- SHAPE3는 sessions.state/capture_health_runs.payload/storage_catalog_meta.version의 정확1개 span만 바꾸고, 다른 schema SQL·원행·관련 index·trigger5를 복구하도록 실제 단언한다. 특히 catalog singleton `(1,0)`을 보존했다. 두 inventory의 투영/논리 집합 일치 뒤 지정 FP 불일치까지 도달했고 shape read38/19/52·version0이었다. MATCH는 H0G3, H3G0에서 tracks만 제거, H3G3+Jobs core/receipts로 고정돼 모두 None이다.
- fixture 차이는 metadata4값뿐이다. 역치환 시 **직전 D23 전체183259B / `793b012cb97c8c74c62cbc64199d60e3ec771d9d0437763ed37d0d41f344ed73`**가 복구된다. 허용 loader에 D23 역복구를 추가하고 D22/D21/D20/D19 및 최초 D18 raw/binding·effective5·current 좌표·예산을 유지했다. 기존 native 회귀도 통과했다.
- D04 이후 배정된 pA candidate property를 검토했다. **BASE에 손으로 선택 함수1+union1을 적용해 candidate raw bytes 전체를 재구성**했고 신규17 선택·기존 guard 보존을 확인했다. 미사용 root 후보는 읽지 않았다. 같은 규칙으로 같은 bytes가 나오는 것은 확인했지만 작성자의 파일 열람 이력 자체를 검증한 것은 아니다. 과거 adopted의 root 작성 표시는 현재 작성자 진술과 구분한다.

## 독립 실행

작성자 attempt2와 아래 직접 결과를 구분한다. archive **464개 전체를 BASE Git blob과 대조**해 후보4를 overlay했다. LF와 모든 `.py`가 실제 CRLF인 별도 사본을 materialize했으며 canonical JSON은 원 bytes다. Git clone/checkout 명령은 사용하지 않았다.

| 조건 | property / schema / API 수집·PASS | failure/error/skip | child / pytest 시간 |
| --- | --- | --- | --- |
| LF | 3 / 711 / 285 = **999/999** | 각각0 | 7.815 / 7.184초 |
| source·시험 CRLF | 3 / 711 / 285 = **999/999** | 각각0 | 7.868 / 7.296초 |

각 setup/call/teardown999 PASS, 완결 XML·고유 ID999이며 두 조건의 ID 순서도 같다. **982+17=999**는 선택 실행 수이고 formal 증분0이다. 신규17 및 기존 D23의43이 모두 포함됐다. physical Python3.13.1 직접 spawn/PPID 단일 hop, copy module/code/globals/find_spec·cwd/rootdir/config/PYTHONPATH·명시 venv 경로를 기록했다. 부모 제품 import/DB0, offscreen/offline/no-bytecode/no-cacheprovider/고유 TEMP/ResourceWarning error다. 비소유 **460개 raw 전후 동일**, 후보4·작성자 seal78파일의 실행 전후 불변을 재검사했다.

로컬 file URI를 실제 경로로 해석해 SQLite 연결을 소유 폴더 안으로 제한하고 network를 거부했다. 각 정상 실행에서 file52/memory178/local-file-URI16, 거부0이었다. 신규16 DB별 connect3회(총48)를 확인했고 Library main/lock close 단언과 caller 실제 close 뒤 사용 거부가 통과했다. **48 handle 각각의 close event를 계측한 것은 아니다.** helper cursor close1·transaction/factory/total_changes·재사용·write/I/O0은 시험 경계에서 확인했다.

## 단일 변이6

실행 전 단일 연속 span·정역 patch·control·target을 고정하고 원 시험/입력/기대를 유지했다. 각 새 사본에서 신규17을 한 번, **M03만 기존 LJ005/006을 더한19개**를 실행했다. 표의 행은 고정 candidate unit의 목표 call AssertionError 위치다.

| site | 변경 | 목표 첫 실패 | 결과 |
| --- | --- | --- | --- |
| M01 | H3G0 행 제거 | LL002 :25710 shape prefix | KILLED |
| M02 | H3G0에0 허용 | LL010 :25717 INVALID 불일치 | KILLED |
| M03 | Jobs R1K0에서1 제거 | LJ006 :23175 KNOWN_LEGACY 불일치 | KILLED |
| M04 | physical predicate를 (0,1)로 고정 | LL004 :25717 INVALID 불일치 | KILLED |
| M05 | H3G3 행에서 health 제거 | LL014 :25710 shape prefix | KILLED |
| M06 | H0G0 집합을 (0,)로 | LL001 :25717 KNOWN_LEGACY 불일치 | KILLED |

**KILLED6/MASKED0/SURVIVED0/실행 INVALID0**, 오분류 정정·재실행0이다. 고정 control은 순서대로 LL001/LL002/LJ005/LL003/LL001/LL002이며 모두 PASS했다. 모든 XML이 완결·고유17 또는19, setup/teardown 전부 PASS·error/skip0이고 실패는 call AssertionError다. 실제 mutant SHA와 정역 patch도 재검사했다. catalog 변이5개는 exact7 감사도 FAIL했고 M04 감사는 PASS다. **감사 실패를 제거하거나 INVALID로 접지 않았다.** M03의 전체 첫 실패는 literal 감사지만 LJ006도 실제로 실패했고, M05는 LL003이 먼저 실패했지만 LL014도 도달했다. M01/M05는 계획한 prefix 단언의 검출이며 뒤쪽 결과 단언까지 도달했다고 주장하지 않는다. child 합13.802초다.

## 고정 입력·미검증

| LF raw 입력 | SHA256 |
| --- | --- |
| candidate schema.py | `b50bdcb8ce5c8a57666818e6ba86fa6c3f9bf796666b53882c5437ac4c336719` |
| candidate unit | `9e58517c179afb383d5d8570085dd95f69344fd64bd07ca13e62d25cabe2f3a7` |
| candidate native fixture | `a4aa147491ca822023f522ec7fd0d7bf484d7e0655aa2c0ae1ee82515bcb40b8` |
| candidate property | `d2dbcdb7420536ec2b520c8201fc673487a2ec2e7f49b89910311b370ae317d3` |
| proposal-r2 | `3deec9addfdc4cfcda3f7978afffd16bb3b698c04655eb80f3ad655a59c98594` |
| adopted.json | `b42237035fd3bee9e0439ad1f3ab392a632ee99b68335973c1c993bec4a25b98` |

작성자 report/seal/plan 및 이력 조사2의 요청 full raw SHA도 확인해 `inputs.json`에 고정했다. 원 첫 XML17의 failure16/error0/skip0과 OUTSIDE_SYNTHETIC_FIXTURE_DB 문구를 직접 읽어 보존 확인했다. 이는 Library 생성자의 ro URI 해석에서 발생한 실행기 INVALID 이력이며 helper 판정 실패와 분리한다. 이번 검토는 처음부터 URI를 해석하는 새 소유 실행기로 진행했고 초기 결과를 PASS로 소급하거나 작성자 도구를 수정하지 않았다. 이력 조사는 읽기 재사용만 했다.

근거는 `static-audit.json`, `final-audit.json`, 각 XML/log/origin이다. full/coverage7/wheel/실3.11/새 CI·원격·정확 tree QA는 실행하지 않았다. schema 사실 외의 history·migration·초기화·reader view 소유·owner/ACK는 후속이다. 공유 src/tests/docs/배정표·원 후보·Git 쓰기·네트워크·사용자 DB·모델/vault/실장비·다른 pane 입력·위임은0이다. 결과를 동결하고 root 인수를 기다린다.
