# G09a-LEGACY-SECURITY-D26 제품 독립 검토

아래는 비작성자 w5:pB의 제품 검토 원문을 byte 그대로 수록한다. 구현·property는 w5:pA, 범위/문서 초안은 w5:p9, 범위·문서 검토는 w5:p8, 최종 판정/공개는 rcy-claude04다(D04). 원문은 검토 당시의 한정 판정이며 이 머리말이 정확 tree QA·D26 공개/CI·운영 안전 전체를 승인하지 않는다.

- BASE D25 공개 `248586f454cf93803d0fc0aa473f4fb15d18b5d7`/tree `d141649a529f6916e37b79d1c3415679cbc1bef0`, 저장 선행 CI46871245747 success3다. 범위 r1 `d946d1987cfbe4ac51c474b1cf9c209337e085cdf8f1b0589181a9b183e206cf`, p8 검토 `6eb441ef…`, root결정 `18572e4d…`와 AM1 포함 adopted `a3438b7b5604e8e06d8fcef6fa717d65d1f104d8a26b71bd59e0175ebf821520`에 결속한다.
- 작성자 report `6ad38776519afb3c4e620bb67c0e4383e4bd1c23fa209ae2e37475054e2d95aa`/seal `650ed7ba9442db5785cf429e365c568858020a1a6aa9fd557a25dc4cf7fb1376`/최종 plan `0e62486a826c49ec6436051b1bf8e1dbe0d9585ebc3ef5ccc0d27e637dda4c99`: attempt4 신규27·세 모듈1069·정적3 PASS. attempt1~3의 출처 감사 FAIL26/recorder IndexError1/LD030 정책 충돌 FAIL1은 별도 보존했다.
- 후보 LF SHA: schema `f78c67f6f986cab0b58e105d3efce59d7e02faa2eb72eb7e072b6540cd28c587`, unit `863ac5b9cb7093b3b600eea83d4dd32ed7334b3568f7827c8c59fba55b260a03`, native fixture `6131d4a2c6b390014df30f4fafa6016387d86d7935ad29849226448a1be1f3e9`, property `42e3636ccde3466fb30889c9fa7869110994766696e95830d6762f3a1b9846f7`.
- **D26-AM1:** D25 LD030의 동일 ID·입력/physical0·분모는 그대로, None/shape0 기대 한 행만 새 CONS2-only KNOWN_LEGACY로 대체했다. golden/손 자료의 DTO·FP·19/18/22/1 prefix를 사용하며 scope의 ID 보존을 단언 전체 무수정으로 확대하지 않는다. D25 원문은 보존하고 cases의 D26 절이 기대 대체를 명시한다.
- 원문 `build/g09a-legacy-security-d26-product-review/report.md` raw SHA `51bf088c8f450f970d349f93d49c5e85b4a1a465dc2cbe71a5ee7b4bc6c20805`: ACCEPTABLE/OPEN0, LF·CRLF 각1069 PASS, 동적 KILLED6·감사 단독 검출0. 제품 변이 INVALID0과 검토 하네스 준비/읽기 오류 이력을 구별한다. LF child 성공 후 감사 정정은 읽기만 했고 LF 전수 재실행은 하지 않았다.

build/TEMP는 로컬 근거 위치이며 Git 정본 링크 대상으로 취급하지 않는다. 원문의 링크 형식·문장·수치는 변경하지 않는다. 금융·동의·witness/owner 권위·migration/실사용 DB/실장비·public inspector·최종 QA/CI/공개는 별도다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 0 OPEN**

G09a-D26-PRODUCT-REVIEW-R1. 작성 pA, 비작성자 검토 pB. 채택 범위와 D26-AM1 안에서 수락 가능하며 제품 수정 요청은 없다. 최종 인수·정확 tree 전체 QA·공개는 root의 별도 게이트다. BASE는 `248586f454cf93803d0fc0aa473f4fb15d18b5d7`이며, 원격 CI success3는 root 통지로만 인수했다.

**제품·시험 대조**

- `src/recoryn/schema.py:3892`부터 security 표 3항목만 추가됐다. 이를 제거하면 BASE LF 전체 bytes가 복원된다. 기존 15항목의 값·순서·version과 모든 기존 함수의 AST·행 좌표·docstring이 동일하다. `_inspect_schema_with_legacy_jobs`(3725행), D22 EMPTY 및 current 후보 분기도 불변이다. 신규 profile은 `LEGACY_SECURITY_CONS2_LOCAL4`, `LEGACY_SECURITY_CONS2_LOCAL4_COST1`, `LEGACY_SECURITY_CONS2_LOCAL4_COST2_META9`이며 component 집합과 `(0, 1)`이 채택 표와 정확히 같다. 이 private 사실 판정은 복원·쓰기·운영 허가가 아니다.
- `tests/unit/test_schema_catalog.py:44522`의 기능 26행은 PASS6·VERSION2·SHAPE3·MATCH10·READ1·QUOTA4, 입력 N25/P1이다. literal 감사 1을 더한 선택은 27이다. 고정 golden의 component/version/객체/FP와 손 literal을 독립 대조했으며 제품 catalog나 실행 반환값으로 기대를 생성하지 않는다. 45066행 감사는 제품 18항목 전체를 손 표와 정확히 비교한다. 기존 D25 감사의 변경은 `[:15]` 한 곳뿐이다. plan의 원 prefix 165744B 및 SQL prefix 26개도 그대로 대조했다.
- 생성자 출처 정정 D26P-01(44525행)은 `inspect.unwrap`으로 실제 정의 위치를 확인하면서 기존 wrapper 관계도 검사한다. 호출 자체는 실제 `ConsentStore`·`CostLedger` 생성자이고 각각 close하며, 준비 뒤 생성자를 다시 호출하지 않는다. D26P-02(44702행)의 recorder는 실제 registry 함수를 호출하고 반환값을 그대로 돌려주며, 예외를 기록한 뒤 bare `raise`한다. 반환·예외 identity·SQL·순서를 바꾸는 stub이 아니다.
- D26-AM1은 같은 `PRIVATE-LD030`·원 입력·원 D25 손자료를 유지한 채 해당 ID의 기대만 명시적으로 적응한다(`test_private_legacy_desktop`, 39726행; 별도 손 literal 45116행). consent 5객체와 golden FP `recoryn-shape-v1:6a9f50c4185781c91dace5df925d6f4977d6c17499502db0b5531861dc5996e0`에 근거한다. 새 기능 분모를 더하지 않는다. D23 43·D24 17 및 D25 나머지 42의 원 ID·입력·단언은 보존됐다.
- fixture JSON 차이는 승인된 metadata 4경로뿐이다. 역치환으로 D25 fixture 전체 183259B, SHA `10895cd4b8801659e44534e89a6a6caacbeebf5d19a7c348417f821a33673b83`를 복원했다. `_native_memory_fixture`(5572행)는 D25 역복구를 추가하고 D24~D19 사슬, 최초 D18 historical raw·original binding, effective call5·좌표·예산 단언을 유지한다. property 파일은 신규 선택 함수와 union 한 항만 추가됐고 역패치하면 BASE 전체 bytes가 복원된다.

**직접 실행**

BASE archive 467파일에 후보4만 overlay했다. 각 사본의 비소유 463파일은 실행 전후 raw 동일하다. LF/CRLF 각각 한 번 실행했으며 CRLF 사본은 Python 239파일 전체를 CRLF로 구성했다. 실제 physical Python 3.13.1을 직접 spawn했고 PPID 단일 hop, 사본 source/code/globals/find_spec·cwd·rootdir·pytest 설정·PYTHONPATH 출처를 기록했다. `-I -B -W error::ResourceWarning`, `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, 고유 소유 TEMP/`--basetemp`, 자동 플러그인 비활성 및 offline 환경을 사용했다. SQLite는 memory 또는 이 검토 사본 내부 합성 파일만 허용했고 외부 DB·socket 시도는 없었다.

| 조건 | 수집 / PASS | failure / error / skip | setup / call / teardown PASS | pytest 시간 |
|---|---:|---:|---:|---:|
| LF | 1069 / 1069 | 0 / 0 / 0 | 각 1069 | 10.483초 |
| CRLF | 1069 / 1069 | 0 / 0 / 0 | 각 1069 | 11.054초 |

두 조건 모두 기존 1042개와 신규 27개의 정확한 합집합이다. D23 43·D24 17·D25 43·D26 27을 확인했고 신규 27은 property 선택에 모두 포함된다. CRLF parent 실행 시간은 11.739초다. LF parent 시간은 실행 뒤 감사 오류 전에 저장되지 않아 미기록이며 child 시간만 보고한다.

LS020/021은 정적 추정이 아닌 두 실행의 XML 관측과 실제 단언으로 확인했다(44971~44991행). LS020은 두 inventory 모두 current 후보가 없고 read prefix가 44/43/0/0, 결과 `None`이다. LS021은 `F2_S_CONS_COST2` 후보와 실제 current shape4에 도달한 뒤 registry가 실제 `_RegistryFactsError("SCHEMA_COMPONENT_MISMATCH")`를 내고 D22의 동일 `INVALID` 결과를 반환했다. prefix는 115/0/0/0이며 legacy shape·version을 실행하지 않았다.

QUOTA는 실행 비용을 기대값으로 복사하지 않고 손 metadata의 header·primitive rows를 합산했다. 세 component 누적은 **57 query / R214 / T22612B**, 마지막 stamp 직전은 R213/T22598이다. 실제 LS023·025는 정확 예산에서 KNOWN_LEGACY, LS024·026은 각각 한도 1 부족에서 LIMIT·INDETERMINATE와 version read0을 단언했다(45012행). LD030도 실제 prefix 19/18/22/1과 KNOWN_LEGACY를 확인했다. 신규 26행은 cursor close·native close·helper I/O/write0을 함께 검증했다.

**단일 변이**

원 후보·unit·기대는 고정하고 각 새 사본에 source 연속 span 하나만 적용했다. 정역 패치·예측 SHA·사본 실제 SHA를 대조했다. 각 27개 선택의 setup/teardown은 모두 PASS이고 아래 control의 call도 PASS다. 표의 행 번호는 후보 unit의 실제 목표 첫 AssertionError다. 감사만 검출한 변이는 없다.

| 변이 | 단일 변경 | control → target | 목표 첫 assertion | 판정 |
|---|---|---|---|---|
| M01 | 첫 security profile 제거 | LS003 → LS001 | 44881: `D26_HAND_PHASE_PREFIX:shape` | KILLED |
| M02 | 두 번째 profile의 physical1 거부 | LS003 → LS004 | 44903: INVALID ≠ KNOWN_LEGACY | KILLED |
| M03 | 세 번째 profile의 physical2 허용 | LS005 → LS007 | 44903: KNOWN_LEGACY ≠ INVALID | KILLED |
| M04 | exact 객체 집합을 subset으로 완화 | LS001 → LS012 | 44881: `D26_HAND_PHASE_PREFIX:shape` | KILLED |
| M05 | legacy FP 불일치 검사 생략 | LS005 → LS009 | 44881: `D26_HAND_PHASE_PREFIX:shape` | KILLED |
| M06 | component마다 shape usage 초기화 | LS005 → LS024 | 44881: `D26_HAND_PHASE_PREFIX:version` | KILLED |

결과는 KILLED6·MASKED0·SURVIVED0·제품 변이 INVALID0이다. M04/M06은 변이가 영향 주지 않는 정상 control로 독립 선택했다. 각 목표는 정상 LF에서 PASS했고 변이에서는 import/setup 오류가 아닌 call AssertionError로 실패했다. control/target의 표시는 비교 쌍이며 실행 순서를 뜻하지 않는다. 실제 pytest 순서·추가 실패·정책 감사 실패도 원 XML/log에 보존했다.

**실패 이력과 검토 한계**

작성자 봉인 227파일을 실행 전후 재검증했다. 원 attempt1의 생성자 출처 FAIL26, attempt2의 LS021 IndexError1, attempt3의 LD030 prefix FAIL1을 보존하고 최종 정상 결과와 분리했다. 이 원 실패를 검토자가 재실행하거나 PASS로 바꾸지 않았다.

검토 하네스의 INVALID 이력도 삭제하지 않았다. 정적 준비 2건은 편집 대조 범위와 plan 표제 파싱 오류다. LF child 1069 PASS 뒤 선택 감사에서 `PRIVATE-LS` 대신 `PRIVATE-LD`를 기대한 오류 1건은 원 runner·XML·runtime을 보존하고 새 runner로 **읽기 감사만** 정정했다. LF 전수는 재실행하지 않았다. 마지막 읽기 감사에서 author seal의 mapping을 list로 취급한 메타데이터 오류 1건도 원 script와 함께 보존한 뒤 형식만 바로잡았다. 따라서 검토 전체의 INVALID 이력이 0이라는 주장은 하지 않는다. 어느 정정도 제품·손 기대·원 입력 변경이나 추가 정상 시험 실행을 수반하지 않는다.

증거는 `build/g09a-legacy-security-d26-product-review/`의 `static-audit.json`, `results.json`, `evidence.json`, `observations.json`, LF/CRLF 및 M01~06별 XML·origin·runtime·stdout/stderr에 있다. `evidence.json` SHA256은 `e99e50d8c2c2d956a5b075a87916896007a93d461c7138c77d4888c3cdb684bf`, `inputs.json`은 `6fce6ea3148b8af6f2d91d0a112ebf2885485d9df81a59446387030ebcfd11e6`이다.

고정 입력 raw SHA256:

| 입력 | SHA256 |
|---|---|
| scope proposal | `d946d1987cfbe4ac51c474b1cf9c209337e085cdf8f1b0589181a9b183e206cf` |
| adopted (AM1 포함) | `a3438b7b5604e8e06d8fcef6fa717d65d1f104d8a26b71bd59e0175ebf821520` |
| root decision | `18572e4d3426e435f819caa82638b17af44de9225a442acda747000f25331f87` |
| 작성자 report | `6ad38776519afb3c4e620bb67c0e4383e4bd1c23fa209ae2e37475054e2d95aa` |
| 작성자 seal | `650ed7ba9442db5785cf429e365c568858020a1a6aa9fd557a25dc4cf7fb1376` |
| 최종 plan | `0e62486a826c49ec6436051b1bf8e1dbe0d9585ebc3ef5ccc0d27e637dda4c99` |
| LD030 hand | `e135b720f54ecb525bec0aa990ad6ec96e091d24049aa36d5e9bd95a3e466f60` |
| 후보 schema | `f78c67f6f986cab0b58e105d3efce59d7e02faa2eb72eb7e072b6540cd28c587` |
| 후보 unit | `863ac5b9cb7093b3b600eea83d4dd32ed7334b3568f7827c8c59fba55b260a03` |
| 후보 fixture | `6131d4a2c6b390014df30f4fafa6016387d86d7935ad29849226448a1be1f3e9` |
| 후보 property | `42e3636ccde3466fb30889c9fa7869110994766696e95830d6762f3a1b9846f7` |

전체 full·coverage7·wheel·Python 3.11·새 원격 CI·실사용 DB/장비/vault는 실행하지 않았다. 공유 source/unit/fixture/docs·Git·배정표는 수정하지 않았다. 이 검토는 후보4의 한정 제품 검토이며 통합 tree나 운영 안전성 전체를 승인하지 않는다.
