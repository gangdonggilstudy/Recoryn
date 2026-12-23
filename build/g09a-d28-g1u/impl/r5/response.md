# G09a-D28-G1U r5 — 비작성자 검토 R1(p9) 발견별 대응

대상 검토: `build/g09a-d28-g1u/review-p9-r1/report.md`(raw sha256 `4f3ae914b5766a5d4fc46ea3b83a120b86dc19a7b16fa4550ade0097dbe26d02`, CHANGES_REQUESTED, OPEN S3 4).

작성자 rcy-claude-pb다. 아래 처리는 작성자 주장이고, 종결은 비작성자 재확인과 root가 정한다. 위치는 r5 후보 기준이다.

## 1. 발견(S3 4)

| ID | 지적 | 처리 | r5 위치와 확인 |
| --- | --- | --- | --- |
| P9G-01 | cases D28 절과 v1 gap plan 절이 비작성자 검토·변이 담당을 pA로 적었다. 실제로는 p9가 했다(root 배정 r17) | **FIXED** | cases 역할 문단: "비작성자 제품 검토와 단일 span 변이 10개는 root 배정 r17에 따라 rcy-claude-p9(w5:p9)가 했다". r8 배정이 pA를 예정했던 사실과 범위 §12 문구 대체는 이력으로만 남겼다. cases '미검증·남은 gate'에 검토 R1 결과(S3 4, 변이 8 KILLED·2 동치)와 r5 대응을 적었다. gap 절 역할 문장과 남은 gate 문장도 같은 내용으로 고쳤다. r5 조각에서 pA가 나오는 곳은 cases 역할 문단의 이력 서술 2곳뿐이다(`docs-boundary-check.json` `count_pA`) |
| P9G-02 | cases 2430행 "비교 항목은 … 첫 실패, 단계별 SQL·usage …"가 실제 단언 범위보다 넓다 | **FIXED** | '경우의 수' 첫 단락을 실제 단언 목록으로 바꿨다. 24행 공통 항목은 네 단계 SQL 정확 일치, 결과(MATCH None, 그 밖 kind·reason, KNOWN_LEGACY 전체 DTO, 나머지 빈 DTO), 두 번째 inventory 투영 여부와 logical 집합, legacy shape component 순서와 FP 불일치 component, usage 객체의 단계별 분리(inventory마다 새 usage, shape 단계는 공유), cursor 1회 close, I/O·쓰기 0, caller 트랜잭션 유지다. 따로 적은 문장은 두 가지다.
- "query별 usage 값(행 수·header·cell bytes), 누적 usage, usage 기준 shape 읽기 수(64)는 QUOTA 4행에서만 단언한다. 단계별 query 수 자체는 SQL 정확 일치로 24행 모두에서 고정된다."
- "첫 실패 예외 `LIMIT`은 QUOTA의 1부족 2행에서만 단언한다."

작성자 측 문서 대조(`docs-check.md`)가 처음 문안의 "query 수는 QUOTA에서만"이 틀렸다고 지적해 고쳤다. 근거는 r5 시험 `test_private_legacy_g1u` 판정부(후보 시험 파일의 `for phase in (...)`부터 함수 끝까지)다 |
| P9G-03 | cases 2419행 "D26 26행과 D27 17행의 손 prefix를 모두 재현"이 `prepare-hand.py`의 실제 대조보다 넓다 | **FIXED** | 실제 대조 범위로 줄였다: security 3 component의 shape SQL 프로그램, D26 26행 가운데 24행(LS021·LS022 제외)의 두 번째 inventory와 d22, D27 17행 전부의 두 번째 inventory. 행별 shape·version prefix는 대조하지 않았다고 명시했다. 행 수는 `prepare-hand.py` 216~235행의 조건을 BASE 손 literal에 적용해 직접 셌다. LS021은 두 번째 inventory가 비어 있어 빠지고, LS022는 명시적으로 뺀다. "이 대조는 생성 규칙 확인이며 D28 기대값의 출처가 아니다"를 덧붙였다 |
| P9G-04 | 감사에서 `_D28_AM1_LS016`과 봉인 `_D28_HAND["AM1"]`이 묶여 있지 않다 | **FIXED** | `test_private_legacy_g1u_literal_audit`에 두 단언을 넣었다(시험 파일 +11줄): `set(_D28_HAND["AM1"]) == {"PRIVATE-LS016"}`, 그리고 `_D28_AM1_LS016 == {**봉인 AM1, "dto": {**dto, "components": tuple(components)}}`. `_D28_HAND`는 같은 감사의 `_D28_HAND_SHA256`(`51ec8942…` = 코드 전 봉인 hand의 canonical hash)으로 봉인에 묶여 있다. 그래서 LS016 oracle이 봉인까지 이어진다. **결속 확인:** LS016 literal에 키 하나를 더한 시험 변이는 이 단언(57269~57270행)에서만 실패했다(감사 1 FAIL, 나머지 24 PASS, `runs/MP9G04-new25-r5`) |

## 2. 관찰(O-1~O-6)

| ID | 처리 |
| --- | --- |
| O-1 `native-coordinates.json`의 줄 수가 1씩 큼 | 인정한다. `split("\n")`이 끝 빈 요소를 셌다. 실제는 BASE 3921줄, 후보 3988줄이다(r4·r5 `diffs*/summary.json`의 줄 수가 맞다). 좌표 판정에는 영향이 없고 공개 파일도 아니므로 증거 파일은 고치지 않았다. r5 보고에 정정을 적었다 |
| O-2 catalog 표 SQL이 `security_grants`를 참조하는 파일은 None에서 catalog FP INVALID로 바뀔 수 있음 | 동의한다. AM0 6항 범위 안이고 승인 쪽으로 열리는 경우가 아니다. 이 전환을 고정하는 행은 없다. 공개 때 검토 문서 위험 항목에 한 줄 넣기를 권한다(검토 문서는 검토자 소관). r5 보고의 미검증 목록에 넣었다 |
| O-3 M6·M8 동치 | 시험 결함이 아니라는 판단에 동의한다. 제안한 단언 2줄(무타입 DDL의 parser 거부, `_legacy_expected` 객체 목록 = 손 wire 객체 목록)은 이번 배정의 4건 밖이라 r5에는 넣지 않았다. 다음 단위 후보로 root에 넘긴다 |
| O-4 hash 고정 시험 5개 | 작성자 자기 변이 판정도 기능 노드로 했다. r4 보고 §4의 변이 표는 신규 25 선택에서 실패한 노드만 적었다 |
| O-5 AM1·AM2의 채택 hash 없음 | root 확인 사항이다. 문서에도 그 사실을 적었다 |
| O-6 `build/` 경로 인용 | D26·D27 선례를 따랐다. 결과·증거 문장과 G1U-ORDER-01 결정 파일 1곳뿐이다 |

## 3. 바뀌지 않은 것

- `src/recoryn/schema.py`, native-memory fixture, property 시험은 r4와 bytes가 같다. 그래서 D18 native-memory 결속, 손 oracle, 코드 전 봉인은 그대로다.
- r4 후보(`impl/candidate/`)와 r4 보고는 고치지 않았다.
