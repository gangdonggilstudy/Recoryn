# 체크포인트: GS-P03-CONTRACT-R4(rcy-claude-p9, w5:p9, root 배정 r40)

## 배정

- 입력: r3 재검토 `r3-review-root/report.md`(`43bcd764…`, CHANGES_REQUESTED S2 1 / S3 5), 판정 `decisions-r4.json`
- 반영할 것:
  - S2-N1 옵션 1(MB-11 좁힘, 함수 바꿔치기는 등가·정적 검토, C-C2 관측 조건)
  - S3-N1(삭제 완료 KeyError 갈래, TR-03·04 의도 대기, KeyError 문구는 보존 단정 금지)
  - S3-N2(export_target은 PySide6 없음, worker는 callable을 받고 닫힌 실패 종류를 돌려줌, content.py가 매핑)
  - S3-N3(TP-14·16 표시 UI 2행 → a 59, 합 121)
  - S3-N4(decisions-r3 동기화)
  - S3-N5(표기)
- 산출: `r4/`(contract.md, cases.md, response.md, report.md 첫 줄 DRAFT_READY)
- G-P13b는 `build/g-p13b-contract/checkpoint.md`에서 멈췄다.

## 진행

- [x] r3 contract·cases를 r4로 복사했다.
- [x] contract.md: `work/edit_contract.py`로 수정 29개를 적용했다. cases.md: `work/edit_cases.py`로 수정 18개를 적용했다.
- [x] case_ids: a 59 / b 52 / c 10 = 121(`6909ff5d…`).
- [x] response.md, report.md(첫 줄 DRAFT_READY, `e9e64b0e…`)를 썼다. 끝났다.
- 다음: G-P13b를 체크포인트에서 다시 시작한다(case_ids → 사실 대조 → report).
