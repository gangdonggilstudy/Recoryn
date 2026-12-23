# G09a-D28-G1U 구현 체크포인트(root r10 지시로 일시 중단, 2026-12-23)

작성자 rcy-claude-pb(w5:pB). U2 recheck-r8을 먼저 하라는 root r10 지시에 따라 여기서 멈춘다. 상태는 **작성자 게이트 중 실행분 완료, 보고서·문서 미완**이다. REVIEW_READY를 선언하지 않았다.

## 끝난 것

- **pre-code seal.** `precode-seal.json`(`d2bb5c1c…`)이 다음 5개를 봉인했다.
  - `plan.md`(`a267b506…`)
  - `hand-oracle.json`(`4ebe98de…`)
  - `prepare-hand.py`
  - `base-fb6c500-blobs.tar`(`e219149e…`, git blob 470개와 일치)
  - `crosscheck/quota-engine.json`
- **손 oracle.** 표준 라이브러리만 썼고 제품·SQLite는 0이다.
  - 생성 규칙은 D26 26행과 D27 17행의 손 prefix를 모두 재현한 뒤에 썼다.
  - QUOTA: COST2_META9 + `security_grants` shape 64 query, R=261, T=30567 B. 표준 sqlite3 교차 확인(oracle 아님)에서 64 query 모두 일치했다.
- **후보 r3**(`candidate/`). 스크립트는 `build-candidate.py`(`6355f4a3…`), 템플릿은 `d28_tests_template.py`(`be3f49c9…`)다.
  - `src/recoryn/schema.py`: `da01c7a7…`, +66/−3(빈 줄 제외 기준). 90행 토큰 1개, legacy 루프 2곳, profile 4행, 파일 끝 legacy 전용 표·생성기.
  - `tests/unit/test_schema_catalog.py`: `591d2864…`. loader 사슬 d27 추가, D28-AM1(LS016), D28-AM2(`[:22]`), D28 블록. `_D28_HAND_SHA256` = `51ec8942…`.
  - fixture: `0d16599b…`. 값 4개만 바뀌었다.
  - property: `2697734f…`. 선택 함수 1개와 union 1줄.
  - r1(B007 ruff 실패)과 r2(공개 S1 거부 단언 추가 전) 후보는 `history/`에 보존했다.
- **실행(r3, 각 1회).**
  - 새 25: LF 25 PASS, CRLF 25 PASS.
  - 영향 55(D26 security 전부, D27 lcprefix 전부, D25 LD017~020·LD030, native-memory 4, property 범위): LF 55 PASS.
  - 감사 4계열 전체 199: PASS.
  - 정적 3종: ruff check, format(239 files), mypy(100 files) PASS.
- **r1 무효 기록.** 영향 r1의 감사 4건 FAIL은 계열 전체를 요구하는 감사를 일부만 골라 생긴 선택 오류다. 계열 전체 199 실행으로 대체했다.
- **native-memory 좌표.** `native-coordinates.json`(`3eefe85b…`)에 기록했다.
  - 3390줄 이전에서 달라진 줄은 90행뿐이다.
  - 좌표 코드는 같고, fixture leaf는 4개만 바뀌었다.
  - version 블록(BASE 3771~3787)은 후보 3776~3792에서 내용이 같다.
- **자기 변이 5**(r3, `mutation-results-r3.json` `6c0646b7…`). 모두 단언 실패로 KILLED다.
  - M01: 23행 + 감사
  - M02: GU002 + 감사
  - M07: MATCH 제외 17행
  - M09: GU013만
  - M10: GU020만
- **문서 초안.** 하위 에이전트가 `docs-draft/`에 만들었다. 후보로 채택하지 않았고 검증하지 않았다.
- **정리.** 운영 공지 ⑤에 따라 실행 사본 tree를 지웠다(`runs/*/tree`). spec·log·XML·audit은 남겼다. 다시 실행하려면 `build_runs.py <label>`로 tree를 다시 만든다.

## 다음 할 일(재개 시)

1. **AM0.** p8의 r3 `am0.md` 봉인 hash를 확인한다. literal(변형 key, component 이름·version·FP, profile_id 4개, 손 FP)이 r2와 다르면 `prepare-hand.py` → seal → `build-candidate.py`를 다시 돌린다. 같으면 후보는 그대로다.
2. **문서 후보 2개.** `docs-draft/`를 검토해 결과 수치와 AM0 bytes를 채운다. 초안 메모의 질문(X-G1U-05/06 범위 축소 표현, "계열 173" 같은 범위 밖 수치)은 확인 전 채택하지 않는다. 그다음 `docs/testing/g09-migration-backup-cases.md`와 `docs/implementation/v1-gap-plan.md` 끝에 붙인 후보를 만든다.
3. **report.md.** 첫 줄을 REVIEW_READY 또는 BLOCKED로 쓴다. HEAVY 요청(세 모듈 B 1112 LF·CRLF, 정확 tree QA)을 적는다. 역할 기재 차이(범위 §12는 pA 구현·pB 검토, root r8은 pB 구현·pA 검토)도 적는다.
4. **남은 공백(초안 메모가 지적).** 유형 지정 GR + CONS2_LOCAL3 None을 고정하는 행이 없다. 25행 설계 밖이므로 관찰로 보고한다.
5. 비작성자 제품 검토(pA, 변이 10)는 별도다. 자기 최종 승인은 하지 않는다.

## root 알림(r8 진행 중 수신, 2026-12-23)

- AM0 봉인: `build/g09a-d28-g1u/am0-seal.json`(`dc052c30…`). 대상은 `build/g09a-d28-g1u/r3/am0.md`(7904 B, raw sha256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`).
- 범위 정본은 이제 r3(`build/g09a-d28-g1u/r3/scope.md`)다. r2에서 바뀐 literal이 있으면 구현을 맞춘다.
- 사례 문서에 붙일 때는 봉인 기록의 위치·경계 4규칙을 따른다: 문서 LF blob 안에 정확히 1회, 앞은 빈 줄, 뒤는 `### ` 또는 파일 끝, git blob 기준으로 대조.
- G1U BASE는 main `4d7b297`(PRIV-QTIMER-S3 공개, schema.py 무관)이다. 재개하면 base blob tar를 4d7b297 기준으로 다시 만들고, 후보 4파일의 BASE 대비 diff를 다시 확인한다.

## 재개 r16 진행(2026-12-23 이후)

- AM0 봉인(`571511…`)과 범위 r3를 대조했다. literal(변형 key, component 2개·FP, profile_id 4개, physical (0,1))은 r2와 같다. 그래서 손 oracle·plan seal은 그대로 유효하다.
- BASE를 4d7b297로 다시 결속했다(`rebase-4d7b297.py`, `base-rebind.json`, tar `b3a84b51…`). 바뀐 4파일(ui/main.py, test_desktop_ui.py, priv-qtimer 문서 2)은 후보·손 입력·D28 문서와 겹치지 않는다.
- 후보 r4: 감사에 R2-09 단언(26 profile 읽기 순서 = 이름순)을 더했다. 시험 파일만 바뀌었다(`18068429…`). 나머지 3파일은 r3와 같다. r3 후보는 `history/candidate-r3`.
- 문서: 하위 에이전트 a0633ea89e5c9e5e1에게 `docs-r2/` 최종 조각(AM0 bytes 포함, 경계 4규칙 기계 확인)을 맡겼다. 결과는 대기 중이다.
- 다음: r4 게이트(정적 3, 새 25 LF·CRLF, 영향 55, 감사 199, 변이 5) → 문서 조립·경계 확인 → report.md(HEAVY 요청 포함).
- r4 게이트 완료(BASE 4d7b297): 정적 3 PASS, 새 25 LF·CRLF 25/25, 영향 55/55, 감사 199/199, 자기 변이 5/5 KILLED(`mutation-results-r4.json`).
- diff 줄 수(빈 줄 포함, BASE 4d7b297): schema +70/−3, fixture +4/−4, unit +4588/−11, property +8/−0(`diffs-r4/summary.json`).
- 세 모듈 B 수집(실행 0): 1112, 신규 25 포함(`heavy-request/nodes-b1112.txt` `d09e0d24…`). HEAVY 요청서는 `heavy-request/request.md`.
- 커밋 여유가 1.9 GB까지 내려가 새 실행은 보류 중이다. 문서 하위 에이전트(a0633ea89e5c9e5e1)의 `docs-r2/` 결과를 기다린다.
- 남은 일: 문서 조각 검토 → `candidate/docs/` 2파일 조립과 경계 4규칙 확인 → report.md(첫 줄 REVIEW_READY/BLOCKED).

## 마감(REVIEW_READY 제출)

- `report.md` raw sha256 `16d47cb290dfe09d39fb5beae38844fa49cbe9896fe2f7cd1ee99f159f553f16`. 첫 줄은 REVIEW_READY다.
- 문서 후보 2개를 `candidate/docs/`에 조립했다. AM0 경계 4규칙은 `docs-boundary-check.json`에서 PASS다.
- HEAVY 요청: `heavy-request/request.md`(세 모듈 B 1112 LF·CRLF, 정확 tree QA).
- 다음: root의 HEAVY 결과와 pA 비작성자 검토를 기다린다. 지적이 오면 후보를 r5로 만들고 이 파일에 이어서 기록한다.
- 이어질 다른 배정: G04-F3-HOLD-U2 recheck-r9(pA FIX-R17 뒤 root가 배정).
