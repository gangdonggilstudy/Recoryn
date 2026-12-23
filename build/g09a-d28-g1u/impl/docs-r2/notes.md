# D28 문서 append 조각 r2 — 결정 반영·남은 질문

작성: rcy-claude-pb의 하위 에이전트. 이 단위는 문서 조각만 만들었다. 쓰기는 `impl/docs-r2/` 안에서만 했다. Git 쓰기, pytest·ruff·mypy, 제품 import는 0이다. 쓴 스크립트는 둘이다. `build.py`와 `check.py`이며, 둘 다 표준 라이브러리만 쓰고 `python -I -B`로 돌렸다. check.py는 읽기 전용 `git ls-tree`/`git cat-file`만 쓴다. 자기 결과를 최종 승인하지 않는다.

## 1. 산출과 조립 방법

- `parts/cases-head.md`, `parts/cases-tail.md`, `parts/gap.md`는 손으로 쓴 부분이다.
- `build.py`가 조각을 조립한다.
  - 봉인 `r3/am0.md`의 크기(7904)와 sha256을 먼저 확인한다.
  - `"\n" + head + "\n\n" + am0 bytes + "\n" + tail + "\n"` 순서로 bytes를 이어 붙인다.
  - AM0은 손으로 옮기지 않았다.
- `check.py`는 4d7b297 blob에 조각을 붙여 31개 항목을 기계로 확인한다. 결과는 `check.json`이며 PASS 31/31이다.
- 구분자는 D27 선례를 따랐다.
  - check.py가 0c3bcaf→cf1e561 blob으로 선례를 확인했다. 이전 blob은 LF 하나로 끝나고, 새 절은 `\n## G09a D27`로 시작했다.
  - D28 조각도 `\n## G09a D28: `로 시작한다. BASE blob은 LF 하나로 끝난다.
- BASE blob(`git ls-tree`)은 fb6c500과 4d7b297에서 같다.

| 파일 | blob |
|---|---|
| cases | `0e41c2826a1d723db35dc4feeaa8d2bfb67ea62d` |
| v1 gap plan | `3217307cda6894ff3fe6990ef7cc933a3668a7e2` |

  - 두 blob은 cf1e561(D27)이 만든 것과도 같다.
  - D28 대상 기존 4 runtime 파일과 golden도 두 commit에서 blob이 같다.

## 2. 결정 반영(코디네이터 1~8)

1. **X-G1U 위치:** 조립안 §10.2로 두었다. AM0 3행 문구와 같다.
2. **AM0 정본 항목:** profile 표, 비권위, 공개 S1 영향, formal 대응, X-G1U-05/06 표현을 본문에서 지웠다. 그 자리는 "D28-AM0 n항"으로 가리킨다.
   - 4항: profile·physical
   - 5항: 비권위
   - 6항: 공개 S1
   - 7항: formal
   - 8항: 해석 한계, C05

   본문에 남긴 것은 시험 대응 한 문장뿐이다(GU003/007/016/017이 어떤 formal 행의 분류 전제를 고정하는지).
3. **역할:** "root 배정 r8: 구현 작성자 pB, 비작성자 제품 검토·변이 10개는 pA. 범위 r3 §12 문구는 이 배정으로 대체"라고 적었다.
4. **AM1·AM2:** 범위 r3 §7이 정의하고 r2 비작성자 재검토가 범위 본문을 CLOSED로 판정했다고 적었다. "별도 채택 hash는 없다"도 명시했다.
5. **build 경로:** 결과·증거 문장에만 썼다(아래 §4-2).
6. **범위 밖 수치:** "N24/P0"과 "173"을 지웠다. 분모는 r3 §8 문장을 따랐다. check.py가 두 문자열이 0건인지 확인한다.
7. **공개 S1 거부:** 감사가 두 legacy 이름에 대해 `expected_shape_wire`와 `component_shape_wire` 모두 ValueError("Unsupported component shape")를 단언한다고 적었다. 유형 지정 `security_grants`+CONS2 local3 None은 미검증 관찰로 두 문서에 남겼다.
8. **읽기 순서(R2-09):** 감사가 26 profile 모두에서 component 읽기 순서가 profile tuple 이름순(catalog+legacy 병합)임을 단언한다고 적었다.

- 결과 수치는 지시대로 자리표시 없이 썼다. 결과 문장은 "작성자 게이트(비작성자 검토 전)"로 시작한다.
- 도입 단락에는 AM0 봉인 sha(`5715116…` 전문)와 봉인 기록 `dc052c30…`를 적었다. 비작성자 재확인 N-2 권고와 D26-AM1 선례를 따랐다.

## 3. 남은 질문·주의

1. **[중요] 게이트 수치와 후보가 어긋난다.** 게이트 수치는 fb6c500 BASE 사본의 **r3 후보** 결과다(checkpoint.md 기준). 그런데 결정 8의 "26 profile 읽기 순서 단언"은 지금 추가 중이므로 r3 후보에는 없다.
   - 조각 본문은 이미 그 단언이 있는 후보 감사를 서술하고 있다.
   - 새 후보로 새 25·영향 55·감사 199·정적·변이를 다시 실행해야 한다.
   - 4d7b297 재실행 결과가 다르면 cases 조각의 "작성자 게이트 결과" 소절과 gap 조각의 게이트 문단을 고친다.
   - "대상은 r3 후보이며 fb6c500 BASE 사본" 문구도 최종 후보 이름과 BASE로 고친다.
2. **build 경로 3곳.** 판단을 구한다.
   - `build/g09a-d28-g1u/impl/runs/`(결과 증거)
   - `build/g09a-public-inspector-scope/proposal-r2.md`(P1 재기준 후속 관측. 결과 문장이 아니라 근거 문장이다)
   - `build/g09a-g1u-order-decision.json`(gap 조각. D27의 `build/v1-next-survey/root-decision.json` 인용 선례와 같은 성격)

   P1 경로가 결정 5의 허용 범위를 넘는다고 보면 지운다. 문장은 경로 없이도 성립한다.
3. **행번호.** cases 조각의 행번호는 두 종류다. HEAD 행번호는 없다.
   - blob 고정 범위: consent 65~77·78~85·86~89, ledger 38~47. AM0과 같은 방식이다.
   - 게이트 결과의 좌표 사실: 3390, 90행, 3771~3787→3776~3792
4. **손 oracle 값을 인용했다.** 아래 값은 코디네이터 지시 목록에는 없고 작성자 봉인 파일에서 가져왔다. 직접 재계산한 것은 precode-seal·plan·hand-oracle의 sha256과 hand-oracle 안 LS016 prefix뿐이다.
   - QUOTA: 64 query, 행 261, text 30567B
   - component별 합
   - 각 GU 행의 손 prefix
   - LS016 prefix: 16/15/0/0→16/15/21/1
   - `_D26_HAND` `3f08ee49…`
   - 해시: pre-code seal `d2bb5c1c…`, plan `a267b506…`, hand-oracle `4ebe98de…`

   AM0 literal은 r2와 같으므로(r3 재확인이 손 wire를 재계산했다) 값은 그대로라고 보았다. 4d7b297 재실행 뒤에도 유효한지는 작성자가 확인해야 한다.
5. **GU017 문장.** "GU017(X-G1U-01~04 쪽 L 계열 None)"은 AM0 7항의 "대응 없음(L 계열 밖)"과 충돌하지 않는다. 대응을 주장하지 않고 L+C04가 None임을 고정한다는 뜻이다. 그래도 문서 검토자가 정본 재서술로 볼 수 있다. 그러면 그 괄호만 지운다.
6. **제품 검토 원문 경로.** `docs/reviews/g09a-legacy-g1u-d28-review.md`는 아직 없다. 그래서 링크 없이 경로만 적었다. 원문이 생기면 D27처럼 `[제품 검토 원문](../reviews/…)` 링크와 hash로 바꾸고 결과 문장을 갱신한다.
7. **"붙인 위치는 기계로 확인했다"(gap 조각).** 이 check.py 결과를 가리킨다. 정확 tree QA에서 최종 조립 tree로 다시 확인해야 한다. 조각이 바뀌면 check.py를 다시 돌린다.
8. **배정표.** V1-NEXT-SURVEY 행에도 원 순서 문구가 있다. U2 소유이므로 U2 뒤 별도 문서 commit에서 다룬다고만 적었다.

## 4. 확인하지 못한 것

- 4d7b297 BASE에서의 작성자 게이트 재실행 결과(코디네이터가 진행 중)
- 읽기 순서 단언을 넣은 새 후보의 hash와 실행 결과
- 비작성자 제품 검토(pA)와 변이 10개, 세 모듈 B 1112, 정확 tree QA
- fb6c500·4d7b297의 원격 CI 결과. 조각에는 CI를 적지 않았다.
- 문서 조각의 비작성자 문서 검토. 이 조각은 작성자 측 산출이다.
