**DRAFT_READY — G09a-D28-G1U-SCOPE-R2 / root 판정 G09a-D28-DECISIONS-R1의 조건 4건, 평가 사실 정정 6건(FI-1~6), 경우의 수 보완(기능 24 + 감사 1 = 25, B 1112)을 반영한 범위 r2. 남은 선행은 AM0 문안 봉인(root 채택 hash)과 p8이 아닌 세션의 범위 재검토다. 코드 변경 0, 자기 최종 승인 0.**

- **배정:** root r7c. 작성자는 rcy-claude-p8(w5:p8, Claude)이다.
- **산출(`build/g09a-d28-g1u/r2/`):**
  - `scope.md`: 범위 r2 본문
  - `response.md`: 평가·판정 발견별 대응표. 반영 30건, 기록 2건, 미반영 0
  - `hand-wires.json`: 손 wire 2개 전문, 길이, FP
  - 이 `report.md`
- r1(`scope-draft.md`, `report.md`)은 고치지 않았다.

## 핵심

1. **AM0 문안(append 전용, 봉인 대상):**
   - 변형 key `G1U_TYPED8_FIRST3_PK`. 30703fe `consent.py`(blob `be085f2c…`) 65~76행 DDL이 출처다.
   - G1U 표 component는 `security.grants_legacy` v1을 유지한다. CONS2_LOCAL3 선례처럼 FP로 변형을 구별한다. 690 B, `recoryn-shape-v1:33ae4fbb…`.
   - T component는 `security.consent.legacy` v1. 1047 B, `recoryn-shape-v1:3510b4e7…`.
   - profile_id 4개(`LEGACY_SECURITY_G1U_TYPED_ONLY` 외 3개)와 role 대응(consent1-legacy / consent).
   - 공개 S1 tokenizer 영향(FI-4).
   - X-G1U-01~07 입력 불변.
   - golden과 C:804·C:1229~1235 원문은 고치지 않는다.
2. **손 FP 도출의 독립성:**
   - golden 직렬화 방식(sort_keys·compact·ensure_ascii=False)이 golden G1U와 security.consent wire를 byte 그대로 재현함을 먼저 확인했다.
   - 같은 방식으로 golden 모델의 type 칸만 바꿔 GR-T를 만들었다. T는 golden 3표를 다시 감쌌다.
   - **GR-T 손 FP가 분석 probe의 제품 관측 FP와 정확히 같다**(교차 확인일 뿐 oracle 아님).
3. **용어(FI-2):** G1U 표를 **GR**로 바꿨다. G는 C:802대로 g09.management다.
4. **D18 제약(Q5):**
   - 3390줄 이전은 `_IDENTIFIERS`에 줄 수를 지키는 inline literal 토큰 1개만 더한다. 뒤 상수는 import 순서상 참조할 수 없다.
   - 새 상수와 루프, tuple은 3390줄 뒤에 둔다.
   - `known` 불변, version 판정 줄 byte 동일.
   - 이렇게 하면 fixture는 metadata 4값만 바뀐다. 불가능하면 멈추고 root가 다시 결정한다.
5. **경우의 수:** PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4 + 감사 1.
   - 새 행 GU013: 혼합 profile의 legacy FP 비교(M9)
   - 새 행 GU020: R309, current + GR-T가 CURRENT로 오분류되지 않음(M10)
   - GU001과 GU015는 30703fe SQL literal 재생이다(FI-3).
   - GU012는 중립 collation 변이다.
   - QUOTA와 SQL trace는 동결 DDL과 PRAGMA 응답 모델로 손 합산해 plan에 봉인한다.
6. **파일:** 7개(D26·D27 패턴에서 배정표 제외). U2 중첩은 배정표뿐이다(U2 19 = 7 + 8 + 4, FI-6).
7. **후속 관측:**
   - C05(T+GR+V1)는 D28 뒤에도 규범상 미지원(None)이다.
   - P1 `proposal-r2:51` 문구 재기준.
   - gap plan :369의 순서는 G1U-ORDER-01이 대체했다고 D28 절에 적는다.

## 확인 방법(이 세션 직접)

- `decisions-r1.json`, `root-eval/eval.md` 전문
- golden JSON parse와 직렬화 재현
- 손 wire 2개 도출과 sha256
- 분석 probe 관측 FP 대조
- `git show 30703fe:src/recoryn/security/consent.py` 60~90행과 blob hash, `ledger.py`@30703fe executescript 행과 blob hash
- `ca-fix1-recheck.md:19-24`
- `schema.py:678`(`_mb_ROLES`), 3771~3786행
- native-memory fixture 4341행(D18 좌표 표)
- `test_schema_catalog.py`: LS009 준비(:44698), `_D26_HAND`(:40210), `_D27_HAND`(:45288), D27 감사(:52643)

평가에만 근거한 것(직접 재확인하지 않음):
- golden sha 결속 11곳
- U2 spec 19파일 구성
- CI workflow의 shallow checkout(`.github/workflows/core.yml:24,56`)
- B 1087 기준치(D27 기록)
- LS016·LS017 외에 non-v2 `security_grants`가 없다는 grep

## 실행·규칙

- 이 단위에서는 시험, 하위 에이전트, 네트워크 실행이 없다. golden JSON parse와 손 wire sha256 계산(python `-I`, 읽기 전용)만 했다.
- 쓰기는 `build/g09a-d28-g1u/r2/` 안에서만 했다. 공유 src/tests/docs, 배정표, Git, 메모리 쓰기는 0이다.

## root에게

1. AM0 문안(`scope.md` §4)을 범위 재검토와 함께 검토한 뒤 채택 hash로 봉인해야 한다. 봉인 전에는 구현을 시작하지 않는다.
2. r2의 비작성자 범위 재검토를 배정해야 한다(p8이 아닌 세션, 예: p9).
3. GU020의 정확한 기대(private None)는 D22 current 규칙에 근거한 손 기대다. 재검토자에게 확인을 요청한다(`scope.md` §13).
4. 세 모듈 B 1112 LF/CRLF 실행은 HEAVY다.
