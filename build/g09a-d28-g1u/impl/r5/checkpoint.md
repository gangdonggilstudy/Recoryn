# 체크포인트: G09a-D28-G1U-IMPL-R5(rcy-claude-pb, w5:pB, root 배정 r18)

## 입력

- p9 비작성자 검토 R1: `../../review-p9-r1/report.md` `4f3ae914…`(CHANGES_REQUESTED, S3 4: P9G-01~04). 제품 코드와 oracle은 수용됐고, 변이는 8 KILLED·2 동치다.
- r4 후보: `../candidate/`(보존, 변경 0). r4 보고: `../report.md` `16d47cb2…`.

## 진행

- [x] P9G-04: r5 템플릿(`d28_tests_template.py`) 감사에 `_D28_AM1_LS016`과 봉인 `_D28_HAND["AM1"]`의 동등 단언(11줄)을 넣었다 → `build-candidate-r5.py` → `candidate/`. 시험 파일만 바뀌었다(`d2604d08…`). schema·fixture·property는 r4와 같다.
- [x] r5 게이트(BASE 4d7b297):
  - 새 25 LF·CRLF 25/25
  - 영향 55/55
  - 정적 3종 PASS
  - P9G-04 결속 변이(LS016 literal에 키 추가) → 감사만 FAIL(57270행), 24 PASS
  - 사본은 정리했다.
- [x] P9G-01·02·03: `docs/parts` 수정 → `docs/build.py` → `candidate/docs/`. 경계 4규칙 PASS(`docs-boundary-check.json`).
  - cases +25/−11, gap +4/−4(r4 대비)
- [x] root B1112(r4)를 직접 집계했다: LF·CRLF 각 1112 PASS, 신규 25 포함(`../../gate/b1112/junit-*.xml`).
- [ ] 하위 에이전트(작성자 측 문서 대조 → `docs-check.md`) 결과 확인
- [ ] response.md, report.md(첫 줄 REVIEW_READY), HEAVY 요청(r5 B1112 LF·CRLF, 정확 tree)
- [x] 하위 대조(`docs-check.md` `6d1e2f0a…`): MISMATCH 2·UNDETERMINED 1을 원문으로 확인했고, 문서를 고친 뒤 다시 조립했다. 경계 PASS. 문서 hash는 cases `0c85b948…`, gap `09f2f4da…`.
- [x] response.md `dcf0a9e9…`, heavy-request.md `8d3d2380…`, report.md `f40ab41eab57ff5a8d3cc6cec02dcf9d4f467df5d9e64c0c54957486eb1760d2`(첫 줄 REVIEW_READY).
- r4 후보와 r4 보고는 그대로다(test `18068429…`, cases `b75efcb9…`, gap `77811b38…`, report `16d47cb2…`).
- 다음: root의 r5 B1112·정확 tree와 p9 재확인을 기다린다.
