# CHECKPOINT — G09a-D28-G1U 재확인 R2(p9, root r20)

- 대상: 작성자 pB r5 `impl/r5/report.md` `f40ab41e…`. 제품·fixture·property는 r4와 bytes가 같음을 확인했고, 시험은 +11줄(감사 결속 단언 2개)이다.
- 확인: P9G-01(문서 담당 p9, pA는 이력 문맥만), P9G-02(usage·LIMIT 단언 범위 문장), P9G-03(D26 24행·D27 17행, 손 literal로 직접 셈).
- 진행: P9G-04 결속 변이를 소규모로 직접 실행한다(r5 시험·r4 시험 × 같은 변이, 각 26노드 이하). 실행기 `work/run_binding.py`.
- 완료: report.md ACCEPTABLE(OPEN 0), 결속 변이 r5만 감사 새 단언에서 FAIL·r4 미검출, root r5 B1112 LF·CRLF 1112 PASS 직접 집계. 다음은 GS-P01a(build/gs-p01a/)로 돌아간다.
