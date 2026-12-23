# G-P16b-1 checkpoint (rcy-claude-pa, 구현 작성자)

- 배정: root 대기 입력(조사 02 다음). 계약 r3(`build/g-p16b-contract/r3/`, contract 8dceda0e, cases 6f9fe2a5), 판정 decisions-r1~r4(r4 조건 구속), 재확인 R3 ACCEPTABLE S3 6.
- 범위: 단위 1. `src/recoryn/app/device_policy.py` 전체, `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py`의 :700 한 줄, `docs/testing/g16-device-policy-cases.md`. main.py 불변.
- BASE: main `8e4e533`.
- 산출: `build/g-p16b-1/`(case-space.md, candidate/, report.md).
- 규칙: Agent만(Workflow 금지), 동시 시험 2 이하, L34, HEAVY 요청, Git 쓰기 금지, 자동 메모리 금지, 실제 Credential Manager·네트워크 0.

## 갱신 1 (착수)

- [x] 입력 정독: contract r3, cases r3, r2 cases(UO·RR·RT 표), decisions-r1~r4, review-root-r3, device_policy.py, G16 3시험, main.py 정책 배선.
- [x] 영향 조사: `tests/ui/test_device_policy_ui.py`의 closed_window가 `controller._saved(ticket, result)`를 직접 부른다 → 서명 호환 유지. ui:700 외 UI 행은 단위 1만으로도 G16 동작(activated → select(user=True) = browse+commit) 유지.
- [x] 산술 확인: RB 12칸(곱 시계) stdlib 모형 = 손 표. 파일을 거친 lstat은 FileNotFoundError(winerror 3).
- [x] L34: RAM 10.0 GB, 커밋 4.8 GB.
- [ ] case-space.md 작성·봉인(코드보다 먼저)
- [ ] 후보: device_policy.py, 시험 3파일, g16 문서
- [ ] BASE FAIL 실측 → 후보 PASS, 새 행 LF 3·CRLF 1, 변이, G16 3파일·회귀 목록, 정적
- [ ] report.md

## 갱신 2 (경우의 수 봉인)

- [x] case-space.md 봉인(코드 0인 상태). 분모 단위 1 130(r3 124 + r4 6), 필수 변이 33 + 선택 4. 해시는 아래 줄.
14e5e988f2a003f1ed895f2ff4ce9f6e5fb4eeecb316e3a037e55f82e30d3f74

## 갱신 3 (후보 1판, 첫 실측)

- [x] 후보 device_policy.py(store C-R1·C-R3·C-R4 + controller 새 상태기계), 시험 3파일(unit RB·TX, integration RR·UO·PF·RT·KC·X-B1·X-B3·01b 5곳·X-02, ui:700).
- [x] 영향 실측: 새 제품 + 기존 시험 = 21 FAIL, 모두 §6 01b 목록(R-64~72, X-02, X-04, X-09, X-10, U-65~72).
- [x] BASE FAIL(basefail-lf-2): 가족별 RB 6, RR 45, UO 5, PF 15, TX 10, KC 19, RT 0 = 100(손 예상과 같음) + X-02·X-B1·X-B3.
  - 정정 1건: Rig가 poller 없는 행에도 `monotonic=`을 넘겨 BASE UO-13~15가 TypeError로 실패했다. 시계는 poller가 있을 때만 넘기게 고쳐 의미 실패로 드러냈다(UO-15 BASE PASS 예상 그대로).
- [x] 후보 G16 3파일 784 passed, 32.08 s(BASE 650, 23.54 s). X-B1 8.18 s.
- [ ] 변이 span, g16 문서, 게이트(LF 3·CRLF 1·정적·회귀), HEAVY 요청(변이 묶음)

## 갱신 4 (가벼운 게이트 통과, HEAVY 요청)

- [x] 정적(static-lf): ruff check 0, format 0(244), mypy 0(100).
- [x] G16 3파일 LF 3회(cand-g16-lf-2·3·4) 784 passed, CRLF 1회(cand-g16-crlf-1) 784 passed.
- [x] 회귀 목록(regress-lf) 896 passed(1000 미만, 가벼운 실행).
- [x] 변이 37 span 생성·검증(make_mutants.py, 모두 1회 출현·compile 통과).
- [x] g16 문서 §11(make_doc.py): 봉인본 본문 + 구현 결과(doc-results.md). BASE 문서와의 차이는 상태 줄 삽입과 §11 추가뿐이다.
- [x] heavy-request.md: A 변이 37 묶음(권장), B 기존 G16 변이(선택, 보류 권장).
- [ ] HEAVY 승인 → 변이 실행 → doc-results·report.md(REVIEW_READY)

## 갱신 5 (HEAVY A 완료, REVIEW_READY)

- [x] root r71: HEAVY A 승인. 직전 L34 RAM 10.3 / 커밋 7.7 GB.
- [x] 변이: CONTROL 520 passed, 필수 33/33·선택 4/4 KILLED, 누락 0, error 0(mutants/results.json 11d2b8ca…). 3묶음 순차, 약 11.5분.
- [x] doc-results·g16 문서 §11.12 갱신(문서만, 코드·시험은 게이트 overlay와 byte 동일).
- [x] report.md(REVIEW_READY). TEMP 정리.
- 다음: U2 CI 대응 FIX-R23(build/g04-f3-hold-u2-implementation/fix-r23/).
