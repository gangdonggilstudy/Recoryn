# G09a-D28-G1U 범위 r2 — 평가·판정 대응표

- 대상 평가: `build/g09a-d28-g1u/root-eval/eval.md`(EVAL — AGREE 6 / DISAGREE 0 / factual issues 6)
- 판정: `decisions-r1.json`(G09a-D28-DECISIONS-R1)
- r2 본문: `r2/scope.md`. r1(`scope-draft.md`, `report.md`)은 고치지 않았다.
- 처리 구분: **반영**은 r2에 넣었다는 뜻이다. **기록**은 r2에 사실로 남기고 다른 단위로 넘겼다는 뜻이다.

## 1. 결정 조건

| 출처 | 조건 | 처리 | r2 위치 |
|---|---|---|---|
| Q1 (a) | AM0은 root 명시 채택(hash)과 비작성자 문서 검토가 필요한 규범 개정이며, 코드 전에 문안을 봉인 | 반영. AM0 문안 초안과 봉인 절차, 봉인 전 code 금지 | §4 끝 단락, §13 R1 |
| Q1 (b) | C:804·C:1229~1235 원문 불변, append로 한정 | 반영 | §4 머리, §11 문서1 |
| Q1 (c) | X-G1U-01~07 입력 `UNTYPED8_FIRST3_PK` 불변 명시 | 반영 | §4 AM0 7, §10 |
| Q2 | golden 불변. AM0에 변형 key, component 이름·version·wire·길이·FP 손 고정, 손 wire sha256(제품 parser 금지), T도 같은 방식 | 반영. key `G1U_TYPED8_FIRST3_PK`. `security.grants_legacy` v1, 690 B, `33ae4fbb…`(CONS2_LOCAL3 선례대로 FP로 변형 구별). 손 wire 전문은 `r2/hand-wires.json` | §4 AM0 1~2, §5 |
| Q3 | T component 이름·version·FP와 profile_id 4개 확정, "T+GR"은 작성자 해석·X00 의도 미검증 표기 | 반영. `security.consent.legacy` v1, 1047 B, `3510b4e7…`. profile_id 4개와 role 대응 | §4 AM0 3~5 |
| Q4 | D28 절에 X-G1U-01~07 대응 | 반영 | §10 |
| Q5 ① | 3390줄 이전은 `_IDENTIFIERS`의 줄 수 보존 편집만 | 반영. 줄 수를 지키는 inline literal 토큰. 뒤 상수는 import 순서상 참조할 수 없다는 점 명시 | §6 S1 |
| Q5 ② | 새 legacy 상수, expected 생성기, 4 tuple은 3390줄 뒤 | 반영 | §6 S2·S5·S6 |
| Q5 ③ | S4: `known`(:3116) 불변 | 반영 | §6 S4 |
| Q5 ④ | version 판정 줄(:3771~3786) byte 동일. 불가능하면 R2 재결정 | 반영 | §6 S7과 끝 단락, §7 전제 |
| Q6 | GR-T+CONS2* 3 family를 "규범 명명 + 코드 추론, 관측 0"으로 표기. 호환 주장 0 | 반영 | §3 Q6, §4 AM0 5, §13 R4 |

## 2. 사실 정정(FI)

| ID | 평가 지적 | 처리 | r2 위치 |
|---|---|---|---|
| FI-1 | LS017은 physical 0이다(`1`은 profile index) | 반영 | §7 유지 행 |
| FI-2 | G = `security_grants`라는 표기가 C:802 G(g09.management)와 충돌 | 반영. G1U 표를 **GR**(GR-T/GR-U)로 쓰고 G는 g09.management로만 쓴다 | §2 |
| FI-3 | GU001의 30703fe 실제 생성은 CI에서 불가(shallow checkout, `build/` 무시) | 반영. `consent.py`@30703fe(blob `be085f2c…`) 65~76행 executescript와 79~85행 조건부 ALTER를 출처와 함께 literal로 동결해 TEMP에서 재생. INSERT 생략을 명시. binary fixture는 쓰지 않는다. C05(GU015)도 `ledger.py`@30703fe(blob `5eb103cf…`) 38~46행 재생 | §8 GU001·GU015 |
| FI-4 | 공개 S1 tokenizer 영향 누락 | 반영. AM0 6에 S1 등록 식별자화, FP01~08 회귀 확인, 토큰 1개 감사 | §4 AM0 6, §8 감사, §13 R3 |
| FI-5 | BASE `fb6c500` | 반영 | 머리말 |
| FI-6 | U2 시험 파일 수는 8(src 7 + 시험 8 + 문서 4 = 19) | 반영 | §11 |

## 3. 경우의 수·oracle 보완

| 평가 항목 | 처리 | r2 위치 |
|---|---|---|
| QUOTA R/T와 행별 SQL·usage·읽기 수의 손 도출 방법 | 반영. 동결 DDL과 PRAGMA 응답 모델로 손 합산하고, 코드 전 plan에 봉인한다. 제품 usage·이진 탐색·상수 import 금지. D26·D27 선례 수치 | §9 |
| `_IDENTIFIERS` 증분 감사 = 카탈로그 단어 집합 차이 == `{"security_grants"}` | 반영 | §8 감사 |
| (+1 SHAPE) 혼합 profile의 legacy FP 비교 | 반영. **GU013**(GR-T+CONS2에서 GR 비key 열 type 변경 → CONS2 통과 뒤 INVALID) | §8 |
| (+1 MATCH) R309 current + G1U 표가 CURRENT로 오분류되지 않게 | 반영. **GU020**(유효 current F2_S_CONS + GR-T → None). 근거 `ca-fix1-recheck.md:23` | §8 |
| GU012를 중립 변이로 | 반영. local3 대신 `model_digest TEXT COLLATE NOCASE`(LS009 방식) | §8 GU012 |
| 음수·미래 physical 생략의 전제 | 반영. version 줄 byte 동일과 LJ010/012·LL006/008 실제 PASS. 깨지면 행을 다시 더함 | §7 전제, §6 S7 |
| 분모 24+1 = 25, B 1112 | 반영. ID는 GU001~024로 다시 매겼다(r1의 GU013~022는 r2에서 GU014~024로 이동) | §8 |
| 변이 +2(M9·M10) | 반영. 10개 | §12 |

## 4. 파일·충돌·후속

| 평가 항목 | 처리 | r2 위치 |
|---|---|---|
| D26/D27 패턴에서 assignments만 뺀 7파일 | 반영 | §11 |
| assignments는 U2 소유이므로 D28 행은 U2 뒤 문서 commit, 그 전 기록은 root의 `build/` | 반영(앞부분), root 몫(뒷부분) | §11 |
| P1 `proposal-r2:51` 재기준 | 기록(후속 b) | §1 |
| gap plan :369 순서 문구 대체 명시 | 반영(D28 절 문서 조건) | §1 후속 c, §11 문서2 |
| 미추적 4건 stage 제외 | 반영 | §11 |
| C05 가치 한계(D28 뒤에도 미지원) | 기록(후속 a) | §1 |
| 역할: pA 구현, pB 변이 10개, B는 HEAVY·root 시작, 범위 재검토는 p8 아닌 세션, 문서 검토는 p8 가능 | 반영 | §12 |

## 5. 반영하지 않은 것

없다. 평가 §2 끝의 "그 밖의 초안 전제 원문 확인"은 반영할 내용이 아니라 확인 결과다.
