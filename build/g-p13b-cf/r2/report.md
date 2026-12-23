**REVIEW_READY — G-P13b c-f r2: 사례 문서 절 `§G-P13b-c-f`를 썼다(CF-R1-01). `§G-P13b-c-e` 뒤에 덧붙였고 삭제는 0이다. OBS-CF-1은 현재 의도된 선택 CAS 규칙으로 기록하고, 정책 변경은 후속 DEF-G13B-LIVESEL로 적었다(CF-R1-02). 시험 bytes는 바꾸지 않았다(`b1da3145…`). 자기 최종 승인 아님.**

# G-P13b c-f r2 보고(구현 작성자 rcy-claude-pb)

- **배정:** root 대기 입력(recheck-r12 다음)
- **판정:** `build/g-p13b-contract/decisions-r3.json` `c1d83b24…`(CE-R1-01/CF-R1-01, CF-R1-02/OBS-CF-1)
- **검토 R1:** `../review-root-r1/report.md` `6acb17d1…`(ACCEPTABLE, S3 2)
- **문서 BASE:** `build/g-p13b-ci/publish/compose/g13-manual-model-cases.md` `483be12a…`. 이 위에 c-e r2 절(`../../g-p13b-ce/r2/`)을 먼저 덧붙인 문서 `ed987067…`가 이 단위의 diff 기준이다.
- **하위 에이전트·시험 실행:** 0. 근거 줄은 `git show 8e4e533:`로 대조했다.
- **Git 쓰기:** 0

## 1. 산출(`build/g-p13b-cf/r2/`)

| 파일 | sha256 | 내용 |
|---|---|---|
| `section-c-f.md` | `b0a4710a…`(78줄) | 덧붙인 절 본문(빈 줄로 시작) |
| `g13-manual-model-cases.md` | `4c5fff66…`(909줄) | BASE + `§G-P13b-c-e` + `§G-P13b-c-f`. 앞 831줄은 c-e r2 문서와 byte가 같다 |
| `cases-section.diff` | `9aa00566…` | c-e r2 문서 → 위 문서의 unified diff. `-` 줄 0, `+` 78줄 |

## 2. 절 내용

- 상태·작성·근거를 적었다(계약 r2 C-c2, decisions-r1 R1-07·R1-11, decisions-r2 R2-02, decisions-r3).
- **§1 공백과 행:**
  - G13R-09 (f) 공백(T27은 순수 함수만 봄)
  - `ui` fixture 재사용과 autouse 가짜 vault
  - 시나리오 5단계, F-01·F-02 표(손 literal 호출과 key), 공통 기대, 분모 2의 근거
- **§2 결과:**
  - 작성자 LF 3회·CRLF 1회 3/3, 결합 회귀 1,618/1,618
  - 비작성자 독립 실행 4회 3/3
  - 변이 MF-1·MF-4·MF-5 표와 효과만으로 검출되는지의 진단
  - MF-4 `[0, 0]`의 원인(`DUPLICATE_CONTENT_COVERAGE_UNIT`, 검토 분석)
  - 공개 조건과 미검증
- **§3 live 결과의 선택 규칙(OBS-CF-1):** root 지시대로 현재 의도된 선택 CAS 규칙으로 적었다.
  - 규칙: 자동 live 결과는 자기가 잇는 선택만 대체한다(`app/ai.py:473-479`, `content/store.py:542`).
  - G13에서 보이는 모습: 모델 bytes가 바뀐 뒤 재개하면 활성 transcript와 패널이 옛 draft에 머문다. 검토가 넓힌 4청크 확인을 함께 적었다.
  - 손실 없음: 원본·draft가 보존되고, 정지 뒤 최종 전사는 정상 선택된다(`app/ai.py:365`).
  - 시험은 이 규칙을 고정하지 않는다. F-01만 자기 base 선택을 단언한다.
  - 정책 변경은 후속 **DEF-G13B-LIVESEL**(채택 시 S2급 제품 단위, c-f 밖)로 적었다.

## 3. 확인한 것

- 조립한 문서가 c-e r2 문서로 시작하고, 그것은 BASE `483be12a…`로 시작한다(삭제 0).
- 시험 docstring이 가리키는 "section G-P13b-c-f"가 절 제목 `## §G-P13b-c-f`와 맞는다.
- 인용 줄은 모두 HEAD 원문과 맞는다:
  - `tests/ui/test_live_ui.py:109-138`·`:256`, `tests/unit/test_manual_models.py:968-985`
  - `ui/ai_bridge.py:281-285`·`:834`·`:858`, `app/ai.py:365`·`:381`·`:388-400`·`:473-479`
  - `content/store.py:79-80`·`:542`, `ui/content.py:310-314`
- 시험 후보 bytes는 그대로다: `candidate/tests/ui/test_g13b_live_terms_ui.py` `b1da3145…`

## 4. 미검증·남은 것

- 공개 시점(G11b 뒤) HEAD에서 2행, 변이, span, `_live_tick` 경로를 다시 확인해야 한다(decisions-r3 publish).
- DEF-G13B-LIVESEL은 이름만 적었다. 배정표 등록은 root 소관이다.
- **쓰기 범위:** `build/g-p13b-cf/r2/`와 `checkpoint.md`뿐이다. 공유 docs/tests/src, 배정표, Git, 자동 메모리에는 쓰지 않았다.
