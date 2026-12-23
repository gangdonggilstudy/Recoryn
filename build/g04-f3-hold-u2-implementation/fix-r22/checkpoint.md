# CHECKPOINT — FIX-R22(root decision-r22 `421990f4…`, pB recheck-r11 `4822b05f…`) / rcy-claude-pa(w5:pA)

**갱신 1(착수).**

- **판정:**
  - R-19: safety §8 서술을 코드에 맞춘다.
  - R-20: (P) 조건 2개(`memo.journal is None`, 현재 stamp stat 오류)에 행을 두어 M-P9·M-P10을 KILLED로 만든다.
  - R-21: T1 단언을 고정하는 상시 음성 대조 행을 둔다.
  - R-12: HOLD. 시험·문서만 바뀌면 R22 정확 tree가 자체 gate를 받는다.
- **기반:**
  - R21 후보 25파일(R20 24 + T1 G17 시험)을 복사했다(`base-r21-hashes.txt`).
  - safety.md와 case-space.md는 fix-r20에서 복사했다(R21은 바꾸지 않음).
- **GS-P01c 검토 R1:** 완료(`build/gs-p01c/review-pa-r1/report.md` `665c7eda…`, ACCEPTABLE, S3 6)

**갱신 2: 구현·게이트 완료, REVIEW_READY.**

- **case-space §10:** 코드보다 먼저 썼다. P9 목록 수는 실행 전 정정했다.
- **R20-P9·P10 추가:** M-P9·M-P10(pB span)이 KILLED다.
- **G17:** `crash_expectations`와 `T1_REFUSAL`을 넣고 음성 2행을 추가했다. M-T1이 KILLED다.
- **safety §8 정정(R-19).**
- **실행:** rows 132/132, G17 CRLF 122, mod-A LF·CRLF 654, 정적 통과
- **spec:** `e0fd033c…`(25). R21 gate 대비 시험 2파일만 다르다.
- **report.md:** `report.md`(REVIEW_READY)
- **다음:** pB 재확인과 R20·R21·R22 gate CI(root)를 기다린다.
