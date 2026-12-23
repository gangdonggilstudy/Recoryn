**DRAFT_READY — G-P16b 계약·경우의 수 r2. 비작성자 검토 R1(S2 5 / S3 9) 14건을 모두 반영했고, 결정 9건은 decisions-r1 채택안대로 적었다. 새 행은 167(단위 1 111 + 단위 2 56)이고 G16 분모는 803이다. 작성자 해석 3건은 root 확인을 요청한다. 구현·실행 0이며 자기 최종 승인 아님.**

# G-P16b 계약 r2 보고(rcy-claude-pb)

- **입력:**
  - 검토 R1 `../review-root-r1/report.md` `b3f6b2d7…`
  - 판정 `../decisions-r1.json` `d6f3ac10…`
  - r1 `../contract.md` `6254a629…`, `../cases.md` `8007da3c…`
- **기준:** main e76cf56
- **순서:** U2 recheck-r11(`build/g04-f3-hold-u2-product-review/recheck-r11.md` `4944f550…`) 뒤에 썼다(root 지시).

## 1. 산출(`build/g-p16b-contract/r2/`)

| 파일 | sha256 | 내용 |
|---|---|---|
| `contract.md` | `dab7a8c4…` | 재감사, 단위 분할·순서, 단위 1 조항 C-R1~C-R8, 단위 2 조항 C-W1~C-W4, 결정 채택 표, 한계 |
| `cases.md` | `fa937897…` | 공통 모형(ID–tuple 대응, fake 시계·io, RV-02), 새 가족 10개와 분모, 다시 기대를 쓰는 기존 행, 행 기대 손 표, 필수 변이 32개와 검출 행, 배치·시간·게이트 |
| `response.md` | `9fe69e3e…` | 발견 14건의 처리, 결정·순서·후속, 작성자 해석 3건 |

## 2. 요지

- **단위 분할:**
  - G-P16b-1은 `device_policy.py` 전체를 가진다: store·controller·재조회 API·훑기 확정 API·문구·우선순위. 시험 2파일과 ui:700, g16 문서가 함께 간다. 공개는 지금의 main.py 사슬 뒤다.
  - G-P16b-2는 main.py 배선만 맡는다. GS-P01c와 G-P16b-1 공개 뒤다.
- **S2 처리:**
  - 재조회는 요청 0일 때만 하고, 요청 시 취소하며, conflicted면 채택하지 않는다.
  - 훑기 중 응답은 파일 쪽만 갱신하고 그림자 상태를 계산한다. SAVED·RESTORED는 generation이 그대로일 때만 표시한다.
  - REFUSED current도 채택한다.
  - 단위 2 RW 가족을 둔다(PM-19가 분모 안).
- **분모:** 단위 1은 RB 14, RR 40, UO 15, PF 17, RT 8, TX 7, KB-C 10으로 111이다. 단위 2는 KB 42, RG 6, RW 8로 56이다. 합계 167이고, G16은 636 + 167 = 803이다.
- **다시 기대를 쓰는 기존 행:**
  - 단위 1: 01b 6곳, X-02
  - 단위 2: U 45, X-01
- **필수 변이:** 32개(단위 1에 23개, 단위 2에 9개). PM-12 = GM8이다.

## 3. root 확인 요청(response §4)

| ID | 해석 |
|---|---|
| R2-I1 | 복원이 아닌 프로그램 선택도 BROWSING으로 둔다. X-02 기대가 RESTORED → BROWSING으로 바뀐다. production의 비복원 프로그램 선택은 0이다 |
| R2-I2 | revert 알림: 긴급 상태는 ASSERTIVE 1, 훑기 동안 숨은 RESTORED는 POLITE 1, SAVED는 0 |
| R2-I3 | revert의 목표는 "훑기가 없었다면 보였을 상태"다. 훑기 중 RESTORED가 origin을 대신한다 |

## 4. 미검증·한계

- Qt 신호 사실은 단위 2 착수 첫 행 RG 6에서 실측한다. 다르면 C-W2를 다시 정한다.
- 행 수와 BASE FAIL 수(UO 6 등)는 손 계산이다. 착수 때 실측한다.
- 시간 기준값은 착수 첫 실행에서 다시 잰다.
- 구현·시험 실행 0이다.
- 쓰기 범위는 `build/g-p16b-contract/r2/`뿐이다. Git, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
