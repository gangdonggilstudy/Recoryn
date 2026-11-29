# G09a-EMPTY-INSPECTION-D22 제품 독립 검토

이 문서는 비작성자 w5:pB의 D22 제품 독립 검토 보고를 바이트 그대로 싣는다. 작성자는 w5:pA이고, 범위 작성·root companion·검토 활성화·인수는 오케스트레이터 rcy-claude04다. 오케스트레이터는 보고 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.

- 범위: root 제안 r2 `build/g09a-empty-inspection-d22-scope/proposal-r2.md` raw SHA256 `7b1ad31965f7d155d67b783cb67d7522827e807f924c372a221274c7a55e5466`와 채택 기록 `adopted.json` `25cfa5f85504f15c48a2cfac790f0b4a7f74c908d94f3adb83c128db3b912d04`이다. 범위 검토는 pB R1 CHANGES_REQUESTED(S2 3건, report `d0fd35660b8781d900bd102cefc47d3f89ab68c0163d84ac80ce84ae1aa2bcb7`) 뒤 r2 재확인 ACCEPTABLE(지적 3건 해소, 새 OPEN 0, `1d83d25d8fc26d4304402b82446c9f34ce09133ce10f4300db50998375333e8c`)이다.
- 작성자 증거: `build/g09a-empty-inspection-d22-implementation/report.md` raw SHA256 `9c3b53c62aa673f14e249246a8133103f5cef7c1eba1bf23475f03e27fb17f1c`. 후보 LF SHA256은 source `f5eba4ce4a0100d1fcfd56cfabc509036555befd3ea93b3d3fc988c5ed10acf8`, unit `853d5421f8c90221aec1dcbe855fb5298381c6f95e78127c91ee5ce3535f2b5a`, fixture `8fd488b43186b928cd7b42295bf5944bf37dae6892a0b79bf90e4fb5bd5502e2`이다. root companion은 `acf0729a5a20a26ff517e0cebb5ac6eebe4f8fd5bb56ae4221d68f402117f66c`이다.
- R1 원문: 아래 구분선 다음부터 끝까지다. 원 파일 `build/g09a-empty-inspection-d22-product-review/report.md` raw SHA256 `05e22343c8e3c9396974e847802c27d1d9683358500100983df2e98e87ba4f0b`. 결론은 ACCEPTABLE, S0~S3 OPEN 0, 단일 변이 KILLED 8이다.

build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 private helper delta에 한정되며 public CURRENT·EMPTY 초기화 권위·owner/ACK나 Windows 실장비 완료를 뜻하지 않는다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — S0/S1/S2/S3 OPEN 0.**

G09a-D22-PRODUCT-REVIEW-R1、pB 비작성자 검토. 제품·시험 발견 및 수정 요청은 없다. 기준은 `53f40239308b4ecf8693f3a025abe1c8a2889992`, r2/adopted만 적용했다. BASE CI3 성공은 root 통지에 귀속하며 직접 재조회0이다. 최종 통합·공개 인수는 root 소관이다.

## 계약·시험·재결속

- `schema.py:3622,3637`: **BASE LF135260B 전체 prefix와 기존 AST 불변**이다. 네 budget 선검사→count①로 empty/D21을 나누며, empty는 같은 usage로②③을 읽은 뒤 future→EMPTY→INVALID 순서로 판정한다. EMPTY physical0/profile·pointer None/components() 및 kind6/reason5 Literal은 계약과 맞는다. 정확 type/singleton args의 closed5만 INDETERMINATE로 옮긴다. 나머지는 bare raise, D21 호출은 handler 밖이므로 D21 오류를 재분류하지 않는다. D21 결과6필드도 그대로 옮기며 새 쓰기·트랜잭션·초기화 허가는 없다.
- unit `:18919,19191`: **EMPTY10/READ17/DELEGATE8/BUDGET4=39+감사1**, N26/P13이다. 결과39를 r2의 별도 손 목록으로 재대조했고 component 기대를 golden의 F2_J 앞3칸과 확인했다. 제품 D21 반환은 expected 생성에 쓰지 않고, 독립 기대 검사 뒤 실제 전달 identity를 추가 확인한다.
- 계획 `4af8cb59…`의 E/D 단계·첫 오류·위임 prefix와 직접 실행39행을 전부 대조했다. empty②③0은 D21 내부 user_version을 금지하지 않는다. 위임 read는 current95/registry mismatch94/future93/LIMIT93/driver94, foreign·sequence·stat1 각각6이다. BUDGET4는 정상 생성 후 한 객체만 무효화하며 실제 호출의 정확 ValueError·cursor/read/D21call0을 검사한다. 전파6행은 실제 원 객체와 `is`를 검사한다.
- 누적 text 손 산술은 **8+12+14=34B**다. text34/rows3은 `[3,34]` EMPTY, text33/rows2는 `[2,34]` LIMIT이며 text33은③ header 거부·fetch0이다. closed2의 P 주입은 자연 SQLite 오류라고 주장하지 않는다. actual cursor close1, caller transaction/factory/total_changes·연결 재사용, write authorizer/I/O 거부, 최종 native close 단언도 통과했다.
- fixture 변경은 metadata4곳뿐이며 역치환 시 **D21 전체183259B / `da3f86e2016f663dd47cdb7898bcf4b06e2fd8f563cb1b53917b202201591d87`**가 복원된다. 기존 unit 정의 중 변경은 허용 loader 하나뿐이다. D21 역복구를 추가하고 기존 D20·D19 전체 역복구·최초 D18 historical raw/원 binding·effective5·current 좌표·예산을 유지했다. 동일 후보의 기존 native 회귀도 통과했다.
- root companion은 함수 `_private_schema_facts_nodes`와 union 한 항만 추가했다. 기존 guard/선택은 그대로이며 신규 **40 node 전부**가 실제 session 선택에 포함됐다. 생성기 `1e60256c…`도 요청값과 일치한다.

## 독립 실행

작성자 PASS와 아래 직접 실행을 구분한다. archive **462개 전체를 BASE Git blob과 대조**하고 후보3+companion을 overlay했다. LF 사본과 모든 `.py`가 실제 CRLF인 별도 사본을 materialize했으며 canonical JSON은 원 bytes다. Git clone/checkout 명령은 사용하지 않았다.

| 조건 | property / schema / API 수집·PASS | failure/error/skip | child / pytest 시간 |
| --- | --- | --- | --- |
| LF | 3 / 651 / 285 = **939/939** | 각각0 | 7.078 / 6.428초 |
| source·시험 CRLF | 3 / 651 / 285 = **939/939** | 각각0 | 6.876 / 6.259초 |

각 setup/call/teardown939 PASS, 완결 XML·고유 ID939이며 두 조건의 ID 순서도 같다. **899+40=939**는 해당 선택 실행 수이며 formal 분모 증분0이다. physical Python3.13.1 직접 spawn/PPID 단일 hop, copy module/code/globals/find_spec·cwd/rootdir/config/PYTHONPATH·명시 venv 경로를 기록했다. 부모 제품 import/DB0, offscreen/offline/no-bytecode/no-cacheprovider/고유 TEMP/ResourceWarning error다. 모든 사본의 비소유 **458개 raw 전후 동일**, 후보4 및 작성자 seal45파일의 실행 전후 불변을 다시 확인했다.

## 단일 변이8

실행 전 source 한 연속 span·정역 patch·control·target을 고정했다. 각 새 LF 사본에서 원 시험/입력/expected를 유지해 **신규40을 한 번씩** 실행했다. 표는 `test_private_schema_facts[PRIVATE-SF…]`의 목표 call AssertionError와 고정 unit 행 번호다.

| site | 변경 | 목표 첫 실패 | 결과 |
| --- | --- | --- | --- |
| M01 | version>=3→4 | SF005 :19096 UNSUPPORTED 불일치 | KILLED |
| M02 | freelist 조건 제거 | SF007 :19096 INVALID 대신 EMPTY | KILLED |
| M03 | count SQL에서 engine 이름 제외 | SF034 :19064 `D22_HAND_EMPTY_PHASE_PREFIX` | KILLED |
| M04 | count==0→count>=0 | SF028 :19064 empty phase prefix | KILLED |
| M05 | EMPTY physical=None | SF001 :19128 None!=0 | KILLED |
| M06 | registry budget 검사에 empty 인자 전달 | SF039 :19064 read0 prefix 위반 | KILLED |
| M07 | exact error type 필터 제거 | SF025 :19074 `D22_ACTUAL_PROPAGATED_OBJECT_IS` | KILLED |
| M08 | 위임 pointer=None | SF028 :19120 FreshPointer 타입 위반 | KILLED |

**KILLED8/MASKED0/SURVIVED0/실행 INVALID0**, 재분류·재실행0이다. control은 M01/02/04/07=SF001, M03/06=SF036, M05=SF005, M08=SF029이며 각 literal 감사와 함께 PASS했다. 모든 mutant XML 고유40·setup/teardown40 PASS·error/skip0이고 실패는 call AssertionError다. 정역 patch와 actual SHA도 재검사했다. M03/06의 전체 첫 실패는 SF001이나 고정 목표도 실제로 실패했다. M03은 SQL 계약 단언으로 검출됐고 뒤쪽 engine 분류 단언은 미도달이다. M06은 작성자의 검사 삭제 제안 대신 **검사 인자 교체**를 채택했으며 삭제 변이는 실행하지 않았다. child 합계17.662초다.

## 고정 입력·한계

| LF raw 입력 | SHA256 |
| --- | --- |
| candidate schema.py | `f5eba4ce4a0100d1fcfd56cfabc509036555befd3ea93b3d3fc988c5ed10acf8` |
| candidate unit | `853d5421f8c90221aec1dcbe855fb5298381c6f95e78127c91ee5ce3535f2b5a` |
| candidate native fixture | `8fd488b43186b928cd7b42295bf5944bf37dae6892a0b79bf90e4fb5bd5502e2` |
| root companion | `acf0729a5a20a26ff517e0cebb5ac6eebe4f8fd5bb56ae4221d68f402117f66c` |
| proposal-r2 | `7b1ad31965f7d155d67b783cb67d7522827e807f924c372a221274c7a55e5466` |
| adopted.json | `25cfa5f85504f15c48a2cfac790f0b4a7f74c908d94f3adb83c128db3b912d04` |

작성자 report/seal/plan 및 root SQLite facts2의 요청된 전체 raw SHA도 확인해 `inputs.json`에 고정했다. root SQLite 사실은 읽기 재사용만 했고 독립 재측정으로 세지 않았다. 세부 근거는 `static-audit.json`, `final-audit.json`, 각 XML/log/origin이다. 기존 비작성자 하네스의 일반 실행부만 재사용했다.

제품 실행 전 reviewer가 author seal의 key를 `raw_sha256`로 가정해 KeyError가 난 정적 preflight1은 원 script와 원인 전사 `preflight-history.json`에 보존했다. 실제 key `sha256`에 맞춘 새 runner로 진행했으며 이때까지 제품 import/pytest0, 후보/기대 변경0이었다. 작성자의 별도 준비 INVALID1도 원 seal 안에서 보존 확인했다.

full/coverage7/wheel/실3.11/새 원격 CI는 실행하지 않았다. EMPTY는 선택된 schema 관측일 뿐 history-free·새 DB 초기화 허가가 아니며 witness/floor/history·legacy/foreign/public inspector·owner/ACK는 후속이다. 공유 src/tests/docs/배정표·원 제출/companion·Git 쓰기, 네트워크·사용자 DB·실장비·다른 pane 입력·위임은0이다. 소유 폴더의 결과를 동결하고 root 인수를 기다린다.
