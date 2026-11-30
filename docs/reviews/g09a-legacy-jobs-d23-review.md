# G09a-LEGACY-JOBS-D23 제품 독립 검토

이 문서는 비작성자 w5:pB의 D23 제품 독립 검토 보고를 바이트 그대로 싣는다. 작성자는 w5:pA이고, 범위 작성·root companion·검토 활성화·인수는 오케스트레이터 rcy-claude04다. 오케스트레이터는 보고 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.

- 범위: root 제안 r2 `build/g09a-legacy-jobs-d23-scope/proposal-r2.md` raw SHA256 `5c3974f1ded25e217fca0ec79bcdb3514cdcf894d8ba1e5787ebc41438f20562`와 채택 기록 `adopted.json` `ec894e6c11cd37de4bfef63d7b1908e813cfe13614d89b83c7bad6d9956ac1e2`이다. 범위 검토는 pB R1 CHANGES_REQUESTED(S2 2건, report `46b3761176ad5ca03e6551cc5d60d311e0cb38c59cb02f18f37f17daa28d9caa`) 뒤 r2 재확인 ACCEPTABLE(지적 2건 해소, 새 OPEN 0, `8dd17377e801f91abf49fcc861fc2b8107b111910a85061cb44d070c061a6866`)이다.
- 작성자 증거: `build/g09a-legacy-jobs-d23-implementation/report.md` raw SHA256 `5c141e83f89af8672ec6a825149a48f97909c38486915493ad4415d5f6823369`. 후보 LF SHA256은 source `e619a84c8009f396fcb13e77bd656eb5da6fba5ad12dfa69bfa92cf426764c63`, unit `94bde83783059721b7e73562916c4994b8763d0f29fbda24f1af3e915803c062`, fixture `793b012cb97c8c74c62cbc64199d60e3ec771d9d0437763ed37d0d41f344ed73`이다. root companion은 `ca66d599268b2330dd484542dede11e04338b686a516442cb355d8f5cd6afa7b`이다.
- R1 원문: 아래 구분선 다음부터 끝까지다. 원 파일 `build/g09a-legacy-jobs-d23-product-review/report.md` raw SHA256 `f66ebdaefd4b21dfd6faceae843cedd213ecf4a04cd86855237f3690261f1036`. 결론은 ACCEPTABLE, S0~S3 OPEN 0, 단일 변이 KILLED 8이다.

build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 private helper delta에 한정되며 public CURRENT·migration 권위·owner/ACK나 Windows 실장비 완료를 뜻하지 않는다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — S0/S1/S2/S3 OPEN 0.**

G09a-D23-PRODUCT-REVIEW-R1, pB 비작성자 검토. 제품·시험 수정 요청은 없다. 기준 `eaacff05ea8cf4965be1a93e423ad28a1ee3250b`의 r2/adopted만 적용했다. CI success3은 root 통지에 귀속하며 원격 재조회0이다. 최종 통합·공개 인수는 root 소관이다.

## 계약·독립 oracle

- source 변경은 **3634행 pointer annotation 한 줄 + append**뿐이다. 그 줄의 AbsentPointer 추가를 되돌리고 append를 제외하면 **BASE LF138536B 전체와 AST/좌표가 복구**된다. 전체 prefix 불변으로 표현하지 않는다. 기존 D22의 실제 생성/반환 동작 및 D18 좌표는 유지된다.
- `schema.py:3717,3725`: 다섯 budget 선검사→D22 한 번→non-None 객체 그대로 반환/오류 그대로 전파→두 번째 inventory→catalog4의 logical 객체 exact match→component shape/고정 FP→physical 순서다. 0/1은 KNOWN_LEGACY·정렬 ComponentFact·AbsentPointer, 2/음수는 INVALID, future는 UNSUPPORTED다. legacy exact type/singleton args의 closed5만 INDETERMINATE로 옮기며 그 밖과 S1 ValueError는 동일 객체로 전파한다. 쓰기·트랜잭션·migration 허가를 추가하지 않는다.
- `_profile_id`(:3746)의 loop 밖 사용은 안전하다. match에서 break한 경로만 아래로 진행하고, 무매치/빈 반복은 for-else에서 반환하므로 선택값 정의가 보장된다. underscore는 무사용 변수처럼 보여 **선택된 profile이라는 이름이 더 읽기 쉽지만 필수 수정은 아니다**. 이를 제품 OPEN으로 세지 않는다.
- unit `:22917,23245`: **PASS8/VERSION4/SHAPE4/MATCH4/DELEGATE4/READ13/BUDGET5=42+감사1**, N30/P12다. 결과42를 r2의 별도 손 목록과 비교했고, component3의 FP/version/객체 목록을 golden으로 검증했다. inline hand와 사전 hand-oracle 전체/canonical hash도 일치한다. 제품 `_CP_COMPONENTS`·D22 실제 반환을 expected 생성에 쓰지 않는다. D22 반환 identity는 독립 기대 뒤 추가 검사다.
- plan `ca762c81…`의 단계별 prefix와 직접 실행42행의 **전체 SQL 배열**이 일치한다. SHAPE3는 jobs.result_ref/job_create_receipts.job_id/job_checkpoints.attempt_id의 정확 한 span만 NOCASE로 바꾼다. 두 투영 성공·candidate None·전체 logical 일치 뒤 지정 component의 actual FP 불일치에 도달했고 shape read38/45/7·version0이다. MATCH management는 physical2·빈 registry의 D22 INVALID이며 legacy read0이다. 두 번째 inventory stamp/header/virtual은 각각 SCHEMA_CHANGED/CAPABILITY/UNSUPPORTED_ENGINE이다. 이는 두 inventory 사이의 안정 view를 입증하지 않는다.
- BUDGET5는 정상 생성 뒤 하나를 무효화해 실제 helper ValueError·cursor/read/D22call0을 본다. 전파7행은 제품 경계에서 포착한 실제 예외와 `is`를 비교한다. legacy text12는 `[1,12]` 성공, text11은 `[0,12]` LIMIT/fetch0이다. 실제 close1·caller 재사용/transaction/factory/total_changes·write authorizer/I/O0·최종 native close 단언도 통과했다.
- fixture 차이는 metadata4곳뿐이다. 역치환하면 직전 **D22 전체183259B / `8fd488b43186b928cd7b42295bf5944bf37dae6892a0b79bf90e4fb5bd5502e2`**가 복원된다. 기존 unit 정의의 변경은 허용 loader뿐이다. D22 역복구 추가와 기존 D21/D20/D19 역복구·최초 D18 raw/binding·effective5·current 좌표·예산 보존을 확인했고 기존 native 회귀도 통과했다.
- root companion은 legacy 선택 함수1·union1만 추가했다. 새 **43 node 전부**가 실제 선택/감사에 포함됐고 기존 guard는 유지된다. 생성기 `8db9bf94…`도 요청값과 일치한다.

## 독립 실행

작성자 attempt2 결과와 아래 직접 결과를 구분한다. archive **463개 전체를 BASE Git blob과 대조**하고 canonical 후보3+companion을 overlay했다. canonical3은 attempt2/candidate3과 byte동일이다. LF와 모든 `.py`가 실제 CRLF인 별도 사본을 materialize했고 canonical fixture bytes는 유지했다. Git clone/checkout 명령은 사용하지 않았다.

| 조건 | property / schema / API 수집·PASS | failure/error/skip | child / pytest 시간 |
| --- | --- | --- | --- |
| LF | 3 / 694 / 285 = **982/982** | 각각0 | 6.968 / 6.436초 |
| source·시험 CRLF | 3 / 694 / 285 = **982/982** | 각각0 | 6.454 / 5.909초 |

각 setup/call/teardown982 PASS, 완결 XML·고유 ID982이며 두 조건의 ID 순서도 같다. **939+43=982**는 선택 실행 수이고 formal 증분0이다. physical Python3.13.1 직접 spawn/PPID 단일 hop, copy module/code/globals/find_spec·cwd/rootdir/config/PYTHONPATH·명시 venv 경로를 기록했다. 부모 제품 import/DB0, offscreen/offline/no-bytecode/no-cacheprovider/고유 TEMP/ResourceWarning error다. 모든 사본의 비소유 **459개 raw 전후 동일**과 후보4·작성자 seal84파일의 실행 전후 불변을 재검사했다.

## 단일 변이8

실행 전 span·정역 patch·control·target을 고정했다. 각 새 LF 사본의 source 한 연속 span만 바꾸고 원 시험/입력/기대를 유지해 신규43을 각 한 번 실행했다. 표는 `test_private_legacy_jobs[PRIVATE-LJ…]`의 목표 call AssertionError와 고정 unit 행 번호다.

| site | 변경 | 목표 첫 실패 | 결과 |
| --- | --- | --- | --- |
| M01 | R0K1 catalog 행 제거 | LJ003 :23090 shape prefix 미도달 | KILLED |
| M02 | FP 비교 생략 | LJ015 :23090 shape prefix 추가 read | KILLED |
| M03 | physical1 거부 | LJ002 :23115 KNOWN_LEGACY 불일치 | KILLED |
| M04 | physical2를 legacy로 허용 | LJ009 :23115 INVALID 불일치 | KILLED |
| M05 | AbsentPointer→None | LJ001 :23139 pointer 타입 | KILLED |
| M06 | facts 역순 | LJ007 :23136 component 순서 | KILLED |
| M07 | exact error type 제거 | LJ035 :23099 실제 전파 객체 identity | KILLED |
| M08 | D22 non-None 반환 분기 무시 | LJ022 :23090 inventory2 추가 read | KILLED |

**KILLED8/MASKED0/SURVIVED0/실행 INVALID0**, 오분류 정정·재실행0이다. control은 M05=LJ009, 나머지=LJ001이며 각 literal 감사와 함께 PASS했다. 모든 mutant XML 고유43·setup/teardown43 PASS·error/skip0이고 실패는 call AssertionError다. actual mutant SHA와 정역 patch도 재검사했다. M02/M06/M08의 전체 첫 실패는 각각 LJ013/LJ003/LJ020이나 고정 목표도 실제로 실패했다. M01/M02/M08은 계획한 prefix 단언의 검출이며 뒤쪽 결과 단언까지 도달했다고 주장하지 않는다. child 합13.832초다.

## 고정 입력·한계

| LF raw 입력 | SHA256 |
| --- | --- |
| candidate schema.py | `e619a84c8009f396fcb13e77bd656eb5da6fba5ad12dfa69bfa92cf426764c63` |
| candidate unit | `94bde83783059721b7e73562916c4994b8763d0f29fbda24f1af3e915803c062` |
| candidate native fixture | `793b012cb97c8c74c62cbc64199d60e3ec771d9d0437763ed37d0d41f344ed73` |
| root companion | `ca66d599268b2330dd484542dede11e04338b686a516442cb355d8f5cd6afa7b` |
| proposal-r2 | `5c3974f1ded25e217fca0ec79bcdb3514cdcf894d8ba1e5787ebc41438f20562` |
| adopted.json | `ec894e6c11cd37de4bfef63d7b1908e813cfe13614d89b83c7bad6d9956ac1e2` |

작성자 report/seal/plan·root facts2의 요청 full raw SHA도 확인해 `inputs.json`에 고정했다. 세부 근거는 `static-audit.json`, `final-audit.json`, 조건별 XML/log/origin이다. static-r1·준비 INVALID1/2·원 실패 도구/로그는 작성자 seal 안에서 보존 확인했고 정상 근거로 혼용하지 않았다. 이번 reviewer 실행의 제품/pytest 실패·INVALID는0이다. 기존 비작성자 하네스의 일반 실행부만 재사용했으며 root jobs-facts는 재실행하지 않았다.

full/coverage7/wheel/실3.11/새 원격 CI는 실행하지 않았다. 네 private legacy 분류가 D13 local OUTPUT 외의 wire 지원·migration 허가·caller view 소유를 추가로 인증하지 않는다. 다른 legacy·public inspector·driver 분류·witness/floor/history·owner/ACK는 후속이다. 공유 src/tests/docs/배정표·원 제출/companion·Git 쓰기, 네트워크·사용자 DB·실장비·다른 pane 입력·위임은0이다. 결과를 소유 폴더 안에서 동결하고 root 인수를 기다린다.
