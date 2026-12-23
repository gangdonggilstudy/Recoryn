# CHECKPOINT — G09a-D28-G1U-PRODUCT-REVIEW-R1(p9)

- 배정: root r17. 비작성자 제품 검토. 대상 `build/g09a-d28-g1u/impl/`(report `16d47cb2…` REVIEW_READY, 후보 6파일).
- 기준: 범위 r3 `r3/scope.md`(`cf3acdb6…`), AM0 봉인 `am0-seal.json`(`dc052c30…`, am0.md `57151167…`), 판정 `decisions-r1.json`(`84ab7bbf…`).
- 단계 1(시작): 하위 에이전트 2개를 병렬로 띄운다. (A) 제품 코드·D18 좌표·fixture → `work/code-review.md`, (B) 시험 oracle·30703fe·문서 → `work/test-doc-review.md`. 나는 변이 10개 계획 → `work/mutation-plan.md`.
- 미완: 하위 결과 검증, 보고서 작성. HEAVY(변이 10 실행)는 요청만 한다. root의 B1112(gate/b1112)·CI(3cea06f) 결과를 기다린다.
- 단계 2(09:17 KST): root가 B1112 결과(LF·CRLF 각 1112 PASS)를 알리고 변이 10건 실행을 무거운 작업 1건으로 승인했다. 변이 정의와 실행기는 `work/run_mutants.py`다. BASE tree는 git archive 4d7b297을 blob id로 대조해 만들고, 후보 6파일을 덮는다. 대조 1회와 변이 10회를 세 모듈 1112노드로 순차 실행한다. 시작 직전 메모리는 RAM 16.3 GB, 커밋 여유 4.7 GB였다. 결과는 `run/summary.json`, 콘솔은 `work/run_mutants.console.log`이고, tree는 끝나면 지운다.
- 단계 3(09:22 KST): 변이 실행이 끝났다(시작 09:17:54, 종료 09:22:32 KST). 대조는 1112 PASS다.
  - 모든 변이에서 schema.py hash를 고정한 시험 5개가 함께 실패한다(비의미). 그래서 판정은 그 5개를 뺀 기능 노드로 한다.
  - 결과는 KILLED 8, 동치로 살아남음 2(M6: `_inv_columns_match`의 PRAGMA 대조가 다시 거부, M8: `_component_shape_wire_read`가 expected의 객체 이름만 씀)다. 표는 `work/mutation-table.md`, 요약은 `run/summary.json`(`a7863a8a…`)이다. tree와 TEMP는 지웠다.
- 남은 것: 하위 에이전트 2개(code-review, test-doc-review)의 결과를 확인하고 보고서를 쓴다.
- 단계 4(완료): 하위 A(S3 2)·B(S3 4)의 결과를 원문으로 확인해 report.md를 썼다. 첫 줄은 CHANGES_REQUESTED, OPEN S3 4(P9G-01 문서의 검토자 pA 표기, P9G-02 usage 비교 과장, P9G-03 prefix 재현 과장, P9G-04 AM1 literal 결속)다. 관찰은 O-1~O-6이다. 원격 CI 3cea06f 결과는 아직 받지 못했다. 다음은 root 판정을 기다리는 것이다.
