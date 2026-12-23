ACCEPTABLE — G09a-D28-G1U-PRODUCT-REVIEW-R2 / OPEN S0 0 · S1 0 · S2 0 · S3 0. R1의 S3 4건(P9G-01~04)은 모두 CLOSED다. r5는 제품 `schema.py`·fixture·property가 r4와 bytes가 같고, 시험에 감사 결속 단언 2개(+11줄)만 늘었다. P9G-04 결속 변이는 r5에서 새 단언에서만 실패하고, r4에서는 검출되지 않았다(직접 실행).

# G09a-D28-G1U 비작성자 재확인 R2(p9)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root r20(대기 입력) G09a-D28-G1U 재확인 R2 |
| 검토자 | rcy-claude-p9(w5:p9, Claude). R1 검토자이고, 구현 작성자 pB·범위 작성자 p8이 아니다. D06 예외(같은 모델)이며 인간 전문가·실장비 검증을 대체하지 않는다 |
| 대상 | 작성자 r5 `impl/r5/report.md` raw `f40ab41eab57ff5a…`(REVIEW_READY), `impl/r5/response.md` `dcf0a9e941d50e00…`, 후보 `impl/r5/candidate/` 6파일 |
| 기준 | R1 `review-p9-r1/report.md` `4f3ae914…`(CHANGES_REQUESTED S3 4), AM0 봉인 `am0-seal.json` `dc052c30…`, 범위 r3 `r3/scope.md` `cf3acdb6…` |
| 방법 | 정적 대조와 소규모 실행 1건이다. 결속 변이를 r5·r4 시험에 대해 대조와 변이로 각 1회, 26노드씩 돌렸다. 무거운 실행은 하지 않았다. 하위 에이전트는 쓰지 않았다(짧은 재확인이라 직접 했다) |
| 쓰기 범위 | `build/g09a-d28-g1u/review-p9-r2/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git 쓰기·자동 메모리·공유 파일 쓰기는 0이다 |

## 1. r4 대비 바뀐 범위

- **같은 파일:** `cmp`로 r4와 bytes가 같음을 확인했다.
  - `schema.py` `da01c7a7…`
  - fixture `0d16599b…`
  - property `2697734f…`
- **바뀐 시험:** `diff`가 감사 함수 안 r5 57265~57275행 추가 11줄뿐이다. 시험 sha256은 `18068429…`에서 `d2604d08…`로 바뀌었다.
  - 결속 단언 2개: `set(_D28_HAND["AM1"]) == {"PRIVATE-LS016"}`, 그리고 `_D28_AM1_LS016 ==` 봉인 AM1(components만 tuple)
  - 같은 감사의 `_D28_HAND_SHA256` 단언(57254행)이 `_D28_HAND`를 코드 전 봉인 canonical hash `51ec8942…`에 묶는다.
- **바뀐 문서:** cases `0c85b948…`(+25/−11), v1-gap-plan `09f2f4da…`(+4/−4).

## 2. 발견 판정

| ID | R1 내용 | r5 | 판정 |
| --- | --- | --- | --- |
| P9G-01 | 두 문서 4곳이 비작성자 검토와 변이 담당을 pA로 적음 | cases D28 절 66행(2404행)과 195행, v1-gap-plan 394행이 rcy-claude-p9(root r17)를 적는다. pA는 cases 2404행의 이력 문장("r8 배정은 이 검토를 pA에게 둘 예정이었고 … 대체됐다")에만 남는다. v1-gap-plan D28 절에는 pA가 없다(직접 검색) | **CLOSED** |
| P9G-02 | "모든 행이 usage를 비교"가 과장 | D28 절 100행이 실제 범위를 적는다. query별·누적 usage와 shape 읽기 수(64)는 QUOTA 4행에서만, 첫 실패 `LIMIT`은 1부족 2행에서만 단언한다. 단계별 query 수는 SQL 정확 일치로 24행 모두에서 고정된다. 97행은 usage 객체의 단계별 분리를 적는다. R1에서 확인한 시험 구조(`test_private_legacy_g1u`, QUOTA 분기·usage 동일성 단언)와 맞다 | **CLOSED** |
| P9G-03 | "D26 26행·D27 17행 prefix 모두 재현"이 과장 | D28 절 81행이 실제 대조 범위를 적는다: security 3 component shape SQL 프로그램, D26 26행 중 24행(LS021·LS022 제외)의 두 번째 inventory와 d22, D27 17행 전부의 두 번째 inventory. 행별 shape·version prefix는 대조하지 않았다고 밝혔다. 내가 BASE 4d7b297 시험의 손 literal을 `ast.literal_eval`로 직접 셌다: D26 26행 중 inventory2가 빈 행은 LS021뿐이고 LS022는 `prepare-hand.py:225`에서 명시 제외된다(=24). D27 17행은 모두 inventory2가 있다(=17) | **CLOSED** |
| P9G-04 | `_D28_AM1_LS016`이 봉인 hash된 `_D28_HAND["AM1"]`과 묶이지 않음 | 결속 단언 2개를 더했다(§1). 아래 §3 실행으로 결속이 실제로 작동함을 확인했다 | **CLOSED** |

S0·S1·S2·S3 OPEN은 0건이다.

## 3. P9G-04 결속 변이(직접 실행, 소규모)

- **실행 정보**
  - 시각: 2026-12-23T00:59:33Z~00:59:54Z(KST 09:59)
  - 메모리: 각 실행 직전 RAM 8.4~8.8 GB, 커밋 여유 4.4~4.7 GB
  - 무거운 실행 슬롯은 쓰지 않았다(root의 r5 B1112가 쓰는 중이었다).
- **변이:** 시험 파일의 `_D28_AM1_LS016 = {` 바로 아래에 키 `"p9_binding_probe": 1`을 하나 더한다. 단일 span이고 제품은 바꾸지 않는다.
  - LS016 행은 그 literal의 `dto`·`prefix`만 읽으므로, 이 변이는 결속 단언만 검출할 수 있다.
- **사본:** `git archive 4d7b297`을 blob id로 대조한 뒤, r5 schema·fixture·property를 덮고(sha256 고정), 각 판의 시험을 덮었다.
- **노드:** `-k "test_private_legacy_g1u or PRIVATE-LS016"` 26노드(G1U 24행 + 감사 + LS016 행)다.

| 실행 | 시험 판 | 결과 |
| --- | --- | --- |
| r5-control | r5 `d2604d08…` | 26 PASS |
| r5-binding | r5 + 변이 `11e98006…` | 25 PASS / 1 FAIL: `test_private_legacy_g1u_literal_audit`, `test_schema_catalog.py:57270`. 변이로 한 줄이 밀렸으므로 r5 원본 57269행의 새 단언 `assert am1 == {…}`이다. 메시지는 "Left contains 1 more item: {'p9_binding_probe': 1}"다 |
| r4-control | r4 `18068429…` | 26 PASS |
| r4-binding | r4 + 같은 변이 `6a8e3023…` | 26 PASS. r4에서는 이 표류가 검출되지 않았다 |

결론: 새 단언만이 이 변이를 검출한다. 작성자 기록(`impl/r5/runs/MP9G04-new25-r5`, 57270행 FAIL)과 같다. 기록은 `run/summary.json`(`67e86bce…`)과 실행별 `stdout.log`·`junit.xml`에 있다. 사본 tree와 TEMP는 지웠다.

## 4. root의 r5 HEAVY 결과(직접 집계)

- **세 모듈 B1112(`gate/b1112-r5/`):** LF 1112 PASS / CRLF 1112 PASS, failure·error·skip 0, G1U 25노드 포함이다. `junit-lf.xml` `bc2f6adbd7783a79…`, `junit-crlf.xml` `03947ce66f08fbe3…`다.
- **실행 tree:** 실행 tree의 시험은 r5(`d2604d08…`, CRLF는 LF 정규화 뒤 같음)이고 schema는 `da01c7a7…`이다.
- **원격 CI:** 정확 tree commit `1d4c93a`의 원격 CI 결과는 아직 받지 못했다(미확인).

## 5. 관찰(OPEN 아님)

- R1 관찰 O-1~O-6은 작성자 `response.md` §2가 처리했다.
  - O-1: 수치 인정
  - O-2·O-3: 이 단위 밖으로 기록
  - O-4: 기능 노드 판정
  - O-5: root 확인 사항
  - O-6: 선례
- 나는 이 처리에 이견이 없다. O-2(catalog FK 파일의 None→INVALID 전환)와 O-3(M6·M8 보강 단언)은 다음 단위의 후보로 남는다.

## 6. 한계

- 결속 변이는 1종이다. 정확 tree 전체 suite·coverage·wheel, 실 3.11, 원격 CI, 실장비는 실행하지 않았다.
- 나는 이 재확인을 최종 승인하지 않는다. 종결은 root가 판단한다.
