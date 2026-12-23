# 체크포인트: G-P16b 계약·경우의 수 초안(rcy-claude-pb 작성자, root 배정 r51)

- 범위: G16R-01~04(+ 콤보 훑기/확정 구분)
- 기준: main e76cf56
- 근거: assignments.md 541행, next-wave-survey §10, test-g16s-audit-01-review, g16-device-policy-cases
- 진행:
  - [x] 배정 행 읽기
  - [x] 하위 에이전트 1(코드 사실 → research/code-facts.md) 시작
  - [ ] survey §10, audit review, g16 cases 읽기
  - [ ] 재감사(열림 여부) 직접 확인
  - [ ] contract.md, cases.md, report.md(DRAFT_READY)

## 갱신 2(일시 중지, root 지시: G-P12c r2 재확인 먼저) — 2026-12-23

- **완료:**
  - 근거 읽기: g16-device-policy-review §3(G16R-01~04 원 지적·반례 A~D·GM8), g16 cases §2.2·2.3·§10.3~10.5, test-g16s-audit-01 review(RV-02: timer를 멈춘 fixture는 행마다 창 `_request_history()`를 구동하고 READY를 단언), survey §10
  - 하위 산출 `research/code-facts.md` `6bed523c9c61f6cf98702f632633a1129a387acc18fb0221fe9f0a59aadb9cf2`: 첫 줄 "01a·01b·02·03·04 모두 OPEN". 아직 직접 확인하지 않았다(재개 시 원문 대조)
  - 직접 확인(e76cf56 `app/device_policy.py`):
    - load: 읽기 PermissionError → OSError → UNAVAILABLE IO_ERROR(재시도 없음). 잠금 경합은 2 s 뒤 `_Unavailable("LOCK_TIMEOUT")`(:288-303, :414-434)
    - controller `start()`는 load 1회뿐이다. UNAVAILABLE 뒤 다시 읽는 경로가 없다(:552-565, :625-637) → 01a OPEN
    - `_write_locked`: `observed is not None and current.revision != observed`일 때만 CONFLICT(:370-371). load 실패 때 chain.revision None → 맹목 덮기 → 01b OPEN
    - `PolicyIo.read`: FileNotFoundError → None → DEFAULT(:181-188). 잠금 열기의 FileNotFound·NotADirectory → None(:425-428) → 02 OPEN(상위가 파일이면 DEFAULT)
    - `_replace`: PermissionError를 deadline까지 0.01 s 재시도(:391-404). 시험 공백 → 03 OPEN(제품 변경 불필요, 행 추가)
    - main.py:362-363 `currentIndexChanged→_policy_changed`, `activated→_policy_activated`(저장) → 04 OPEN
  - **설계 메모(결정 후보):**
    - D1(01b): store의 `observed_revision=None` 의미를 "미관측 → 파일이 있으면 CONFLICT"로 바꿀지(구조 보장. integration 시험 10곳이 None을 '다른 앱 맹목 저장'으로 씀: :285, 363, 372, 423, 468, 498, 506, 521, 611, 747), 아니면 별도 sentinel UNOBSERVED를 둘지. 권고는 None 의미 변경 + 시험 갱신
    - D2(01a): 읽기 일시 거부(PermissionError·LOCK_TIMEOUT)의 load 안 상한 재시도와 '나중에 다시 읽기' 계기를 정한다. 권고는 일시 code에 한해 tick 계기 backoff 재조회이고, PATH_* 영구 code는 제외한다. 재조회 성공은 그 사이 사용자 선택이 없을 때만 현재 정책을 바꾸고, 저장하지 않는다
    - D3(02): 상위 구성요소가 파일이면 UNAVAILABLE. code는 PATH_UNSAFE 재사용 또는 새 code
    - D4(04): 닫힌 콤보 화살표·휠·타입어헤드는 훑기다. 현재 실행 적용은 G16 결정 5를 유지하고, 저장·"저장됨" 알림은 확정(Enter, 목록 선택, 초점 이탈, 창 닫기)에서만 한다. G16 결정 6과 U Arrow 행, X-01의 ↓ 저장 기대가 바뀐다
    - 단위 분할 후보:
      - G-P16b-1: device_policy.py + integration·unit 시험(01a load 안 재시도, 01b, 02, 03 행). main.py 사슬과 무관해 먼저 가능
      - G-P16b-2: main.py(01a 나중 재조회 계기, 04 콤보). X1 → GS-P01b → G-P12c r2 → GS-P01c 뒤 직렬, BASE·행 번호는 그때 다시 고정
- **재개 시 다음:**
  1. code-facts.md를 원문과 대조한다
  2. contract.md(재감사 표, 계약 C-*, 결정 GD-P16b-*)
  3. cases.md(입력 분할, 분모, 독립 oracle, 필수 변이와 검출 행, RV-02 fixture 규칙)
  4. report.md(DRAFT_READY)
- 쓰기 범위: 이 폴더뿐이다(하위 산출 포함)
- 하위 보고 수신(요지): 5항목 OPEN 확인. None 맹목 저장에 기대는 시험 integration:285·372·506·521, ui:700. 화살표 저장 고정 U Arrow·poll new 45행(ui:757-772, 812-828)과 X-01(ui:903-906). 01a를 _tick 재조회로 풀면 X1·GS-P01b의 _tick hunk와 같은 함수. RV-02 정의는 build/gs-p01-contract/r4/contract.md:73-90. 하위 에이전트는 scratchpad 임시 파일 1개를 만들었다 지웠다고 스스로 보고했다(지정 밖 쓰기, 저장소 영향 0)

## 갱신 3(재개·완료) — 2026-12-23

- code-facts 표본 7곳 원문 대조: _safe.py:114-131, ui:700, ui:903-906, integration:283-287, 370-373, main.py:208-211, ui:471-486
- 산출:
  - contract.md `6254a62917332c58…`
  - cases.md `8007da3c6c3e010b…`
  - report.md `e105281f3cac40a49947a78b5e2f12668eb02e0a4b0fcc9c6497345207546c72`(DRAFT_READY)
- 다음: root 결정(GD-P16b-01~09)과 비작성자 검토 대기. 대기 입력인 G-P12c-PUBLISH-DOCS-R1을 진행한다

## 갱신 4(r2, root 지시) — 2026-12-23

- 입력: review-root-r1 `b3f6b2d7…`, decisions-r1 `d6f3ac10…`
- 산출 r2/:
  - contract `dab7a8c48681c68a…`
  - cases `fa93789749395478…`
  - response `9fe69e3eb3651543…`
  - report `80d4dab5bafa0824160c492ac2adeb56e739fb5c4c26f3c0f2fee2d68200cb5c`(DRAFT_READY)
- 새 행 167(111 + 56), G16 803, 필수 변이 32(23 + 9)
- root 확인 요청: R2-I1~I3
- 다음: U2 recheck-r11 보충(FIX-R21 T1)

## 갱신 5(r3, root 대기 입력) — 2026-12-23T07:46:26Z 착수

- 입력: review-root-r2 71caee91…, decisions-r3 eec0f308…, decisions-r2 d88b463f…
- 산출: r3/contract.md, cases.md, response.md, report.md
- 2026-12-23T07:50:40Z 완료: contract 8dceda0e…, cases 6f9fe2a5…, response 5f62dd0d…, report e7ffc901fcccda83… (DRAFT_READY)
- 새 행 187(124 + 63), G16 823, 필수 변이 38(27 + 11), PM-21 등가
- root 확인 요청: R3-I1~I4
- 다음: 대기
