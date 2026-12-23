**REVIEW_READY — G09a-D28-G1U 작성자 게이트 충족(최종 후보 r4, BASE main 4d7b297).** 정적 3종 PASS, 새 25 LF·CRLF 각 25/25, 영향 55/55, 감사 4계열 199/199, 자기 변이 5/5 KILLED, 문서 2개의 AM0 경계 4규칙 PASS다. 남은 것은 세 모듈 B 1112 LF·CRLF와 정확 tree QA(root HEAVY, `heavy-request/request.md`), 비작성자 제품 검토와 변이 10개(pA)다.

## 0. 정보

| 항목 | 내용 |
|---|---|
| 배정 | G09a-D28-G1U 구현(root r8). 재개 r16에서 AM0 봉인, 범위 r3, BASE 4d7b297을 반영했다 |
| 작성자 | rcy-claude-pb(w5:pB). 자기 최종 승인은 하지 않는다 |
| 예정 비작성자 | rcy-claude-pa(w5:pA): 제품 검토와 단일 span 변이 10개(범위 r3 §12 후보). 범위 §12의 "구현 pA, 검토 pB" 문구는 root 배정 r8로 대체됐다 |
| 독립성 한계 | D06 예외(같은 모델 Claude). 인간 전문가와 실장비 검증을 대체하지 않는다 |
| 정본 입력 | AM0 봉인 `../am0-seal.json`(`dc052c30…`). 대상 `../r3/am0.md`는 7904 B, `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`. 범위 `../r3/scope.md`(`cf3acdb6…`), root 판정 `../decisions-r1.json`(`84ab7bbf…`), r2 재검토 `../root-eval/r2-review.md`(`ece1b817…`) |
| BASE | main `4d7b29756915d7a9b3be243be53d34a90f6e2546`(tree `8fe22de2…`). fb6c500에서 다시 결속했다(`base-rebind.json` `d8f6ec90…`) |
| 하위 에이전트(D07) | 1개(a0633ea89e5c9e5e1)를 이 세션의 일부로 썼다. 맡긴 일은 문서 append 조각 작성이다(`docs-draft/`, 이어서 `docs-r2/`). 결론은 아래 §5에서 내가 직접 확인한 것만 반영했다. 이 에이전트는 이 작성물의 비작성자 검토자가 아니다 |

## 1. 후보(정확 6파일 + 리뷰 문서는 공개 때)

`candidate/`에 있다. 모두 LF이고 CR, BOM은 0이다. 줄 수는 BASE 4d7b297 blob 대비이며 빈 줄을 포함한다(`diffs-r4/summary.json` `edbf987a…`, 문서는 `docs-boundary-check.json` `1b132e7c…`).

|파일|bytes|LF sha256|BASE 대비|
|---|---:|---|---|
|`src/recoryn/schema.py`|148299|`da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb`|+70/−3(3921→3988줄)|
|`tests/fixtures/g09_inventory_native_memory_literals_v1.json`|183259|`0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34`|+4/−4(값 4개)|
|`tests/unit/test_schema_catalog.py`|4398030|`18068429863053b8227729b46f9c0a06cca34d7e39d857cfd2d6020f69dce32a`|+4588/−11(52694→57271줄)|
|`tests/property/test_management_wire_case_space.py`|15055|`2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83`|+8/−0|
|`docs/testing/g09-migration-backup-cases.md`|524935|`b75efcb90aabbf80dea9d67b8a0101523c5ae63182490b1d60ed6b9ce6e8f953`|+195/−0(끝에 D28 절 1개)|
|`docs/implementation/v1-gap-plan.md`|73694|`77811b38a48cfdc087088ac0e5df92a25a2ede603c541906d5c4fb8b03d053d4`|+25/−0(끝에 D28 절 1개)|

- 배정표는 범위 r3 §11에 따라 D28 집합에서 빠진다(U2 공개 뒤 별도 문서 commit).
- 리뷰 문서(`docs/reviews/`)는 비작성자 검토 뒤 공개 때 만든다.
- diff는 `diffs-r4/`에 있다.

## 2. 구현과 AM0 대응

| AM0 / 범위 | 후보 |
|---|---|
| AM0 1·6항: S1 등록 식별자에 `security_grants` 하나 | `_IDENTIFIERS` 닫는 줄(90행)에 inline 토큰 추가(줄 수 보존). 감사가 식별자 증분 = `{"security_grants"}`를 단언한다 |
| AM0 2·3항: legacy component 2개와 손 FP | 파일 끝에 `_LEGACY_COMPONENTS`(이름·version·FP·객체), `_LEGACY_COMPONENT_DDL`, `_legacy_expected()`를 둔다. FP는 690 B `33ae4fbb…`, 1047 B `3510b4e7…`이다. 감사가 손 wire에서 FP를 다시 계산해 대조한다 |
| AM0 4항: profile 4개, physical (0, 1), 이름순 | `_LEGACY_INSPECTION_PROFILES`에 4 tuple을 추가했다(22→26) |
| AM0 6항: 두 이름은 공개 S1에서 ValueError | 감사가 `expected_shape_wire`와 `component_shape_wire` 모두 `ValueError("Unsupported component shape")`, 쓰기 0을 단언한다 |
| 범위 §6 S2·S4·S7 | legacy 루프는 component를 `_CP_COMPONENTS + _LEGACY_COMPONENTS`에서 찾는다. legacy 이름이면 `_legacy_expected`를 쓴다. `known`, `_inv_parse_table`·`_table` 문법, `_CATALOG`, `_expected`는 그대로다. version 판정 블록(BASE 3771~3787)은 후보 3776~3792에서 bytes가 같다 |
| 범위 §9 4항(R2-09): 읽기 순서 = profile tuple 이름순 | 연결 순서가 26 profile 모두에서 이름순과 같다. 이것을 r4 감사가 26행 전체에 대해 단언한다(r3 대비 추가) |
| D18 native-memory 좌표 | 3390줄 이전 차이는 90행 1줄뿐이다. 좌표 코드는 같고, fixture는 source/prior 4값만 다시 결속했다(`native-coordinates.json` `3eefe85b…`) |
| 범위 §7 D28-AM1·AM2 | LS016 기대만 `LEGACY_SECURITY_G1U_TYPED_ONLY` 손 DTO로 대체했다. 원 literal과 `_D26_HAND_SHA256`은 보존했다. D27 감사는 `[:22]`로 바꾼 한 곳만 적응했다 |

## 3. 손 oracle과 봉인

- 코드 전 봉인: `precode-seal.json`(`d2bb5c1c…`)이 다음을 봉인했다.
  - `plan.md`(`a267b506…`)
  - `hand-oracle.json`(`4ebe98de…`)
  - `prepare-hand.py`
  - BASE blob tar(fb6c500)
  - 교차 확인 `crosscheck/quota-engine.json`(`e5bd9b73…`)
- 손 oracle은 표준 라이브러리만 썼다(제품·SQLite 0).
  - 생성 규칙은 D26 26행과 D27 17행의 손 prefix를 재현한 뒤 D28에 적용했다.
  - 30703fe SQL(consent blob `be085f2c…` 65~77·78~85, ledger blob `5eb103cf…` 38~47)은 시험 literal로 동결했다.
- QUOTA(`…_COST2_META9`): 64 query, R 261, text 30567 B. 1부족은 마지막 `schema_version`에서 걸린다(R은 행, text는 header). 표준 sqlite3로 교차 확인한 64 query는 모두 일치했다(oracle 아님).
- **BASE 재결속:** 손 oracle은 BASE에서 `schema.py`, golden, 시험 파일 3개만 읽는다. 4d7b297이 바꾼 4파일(ui/main.py, test_desktop_ui.py, priv-qtimer 문서 2)은 이 셋, 후보 4파일, D28 문서 2개 어디와도 겹치지 않는다(`base-rebind.json`). 그래서 봉인은 그대로 유효하다.
- **AM0 literal 대조:** 변형 key, component 이름·version·FP, profile_id 4개, physical은 범위 r2와 같다. 그래서 다시 봉인하지 않았다.

## 4. 실행 결과

**실행 방식.**
- 실행기는 `runner.py`다.
  - 부모는 제품을 import하지 않고, 물리 interpreter를 직접 자식으로 띄운다.
  - 선택 노드를 정확히 대조하고, 실행 전후 파일 불변을 확인한다.
  - `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단을 쓴다.
  - TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-d28`이다.
- 사본은 BASE 4d7b297 raw blob 472개에 후보 4파일을 덮은 새 tree다. CRLF 사본은 `.py`만 바꿨다.
- 각 실행은 1회이고 자동 retry는 0이다.

**r4(최종)**

|실행|결과|
|---|---|
|정적 3종(r4 LF 사본, 새 cache)|ruff check PASS, ruff format 239 files PASS, mypy(src/recoryn scripts packaging) 100 files PASS|
|new25-lf-r4 / new25-crlf-r4|25/25 / 25/25|
|impact55-lf-r4|55/55: D26 LS001~026+감사, D27 LC 1·2·3·4·8~20+감사, D25 LD017~020·LD030, native-memory 4, property `test_management_wire_selected_scope`|
|impact2-lf-r4|199/199: desktop·library·jobs·profile shape 감사 4계열 전체|
|collect-b-r4(수집만, 실행 0)|세 모듈 1112 node, 신규 25 포함(`heavy-request/nodes-b1112.txt` `d09e0d24…`)|
|자기 변이 5(r4 사본, `mutation-results-r4.json` `b166e402…`)|모두 단언 실패로 KILLED: M01 토큰 제거 → GU 23행+감사, M02 TYPED_ONLY physical (0,) → GU002+감사, M07 legacy component 무시 → 17행, M09 혼합 profile legacy FP 생략 → GU013, M10 current 후보가 `security_grants` 무시 → GU020|

**이력(실패 포함 보존, `history/`, `runs/`)**
- r1: ruff B007로 실패. 감사 루프 변수 미사용이었고, 객체 목록 대조를 추가했다.
- r2: 공개 S1 거부 단언 추가 전 상태다.
- r3: fb6c500에서 같은 게이트(정적 3, 25 LF·CRLF, 55, 199, 변이 5)를 모두 통과했다.
- 영향 r1: 감사 4건 FAIL. 계열 전체를 요구하는 감사를 일부만 고른 선택 오류였고, 계열 전체 199 실행으로 대체했다.
- 실패를 PASS로 소급하지 않는다.

## 5. 문서(D28 절 2개)

- **작성 방식.** 하위 에이전트가 손 부분(`docs-r2/parts/`)을 쓰고 `docs-r2/build.py`로 조립했다. 조립은 봉인 `am0.md` bytes를 크기·sha 확인 뒤 그대로 잇는다.
- **내가 직접 확인한 것.**
  - 손 prefix 24행과 QUOTA 수치(R·text·query 수·−1 지점)는 `hand-oracle.json`과 일치한다.
  - 기존 node 갈래 인용(LD032/033, LJ025~037 등)은 범위 r3 §7·§8 원문과 일치한다.
  - '§2.2 powerset 금지'는 cases 문서 802행이 `### 2.2 static shape와 명명 profile` 안에 있음을 확인했다.
  - BASE tree hash를 확인했다.
- **내가 고친 것.**
  - 게이트 결과를 r3/fb6c500 수치에서 r4/4d7b297 실측으로 바꿨다.
  - 결과 증거가 아닌 곳의 build 경로 1곳(P1 범위안)을 지웠다.
  - 이름을 추정한 리뷰 경로를 `docs/reviews/`로 바꿨다.
  - 하위 에이전트 원 조립본은 `history/docs-r2-sub/`에 보존했다.
- **경계 4규칙(봉인 기록).** 하위 에이전트 `check.py` 31/31 PASS와 별개로, 내 스크립트로 4d7b297 git blob(LF)에 조각을 붙여 다시 확인했다.
  - AM0 bytes 1회
  - 앞 2 bytes `\n\n`
  - 뒤 `\n###`
  - AM0이 D28 절의 첫 하위 절(절 제목과 AM0 사이에 `###` 0)
  - CR·BOM 0, 끝 LF 1개
  - 구분자는 D27 선례와 같다(BASE는 LF 하나로 끝나고 조각은 `\n## G09a D28: `로 시작).
- **남은 것.**
  - 비작성자 문서 검토가 없다.
  - 정확 tree QA에서 최종 조립 tree로 경계를 다시 확인해야 한다.
  - 리뷰 원문 링크는 공개 때 넣는다.
  - D27 gap plan의 `build/…` 인용 선례처럼 G1U-ORDER-01 결정 파일 경로 1곳은 남겼다.

## 6. HEAVY 요청(root)

`heavy-request/request.md`(`a2921fa7…`)에 정리했다.
1. 세 모듈 B 1112를 LF와 CRLF로 각 1회 실행한다. 기대는 1112 PASS다.
2. 정확 tree QA(전체 CRLF suite, coverage, wheel)를 한다.

작성자는 실행하지 않았다.

## 7. 미검증·한계·관찰

- 세 모듈 B 1112 실행과 정확 tree QA는 아직 없다(HEAVY).
- 비작성자 제품 검토와 변이 10개(범위 §12 M1~M10, 그중 M3~M6·M8은 작성자가 돌리지 않음)도 아직 없다.
- 유형 지정 `security_grants` + CONS2 local3이 None인지 고정하는 행은 없다. 25행 설계 밖이므로 관찰로 남긴다.
- 다음은 확인하지 못했다.
  - CONS2 결합 3 family의 실제 업그레이드 관측(코드 추론, 관측 0)
  - physical 1 실제 파일
  - X00의 G1U_ONLY 원 의도
- 실 3.11, 원격 CI, 실사용자 DB·장치는 다루지 않았다.
- 로컬 Python 3.13.1 결과를 다른 환경으로 넓히지 않는다.

## 8. 쓰기 범위와 운영

- **쓰기 범위.** `build/g09a-d28-g1u/impl/`와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 배정표, 범위·봉인 원본, 자동 메모리에는 쓰지 않았다. git은 읽기(`ls-tree`, `cat-file`, `rev-parse`, `show`)만 썼다.
- **메모리 규칙 L34.** 각 실행의 `memory-gate.json`에 RAM과 커밋 여유를 기록했다. 마지막 수집 직후 커밋 여유가 1.9 GB로 2 GB 아래로 내려갔고, 그 뒤 새 실행과 새 하위 에이전트는 시작하지 않았다.
- **정리.** 끝난 실행의 사본 tree와 TEMP는 지웠다. spec, 로그, results.xml, phases.jsonl, audit.json은 남겼다. 다시 실행하려면 `build_runs.py`(BASE tar + 후보)로 tree를 다시 만든다.
- **체크포인트.** `checkpoint.md`에 단계마다 기록했다.
