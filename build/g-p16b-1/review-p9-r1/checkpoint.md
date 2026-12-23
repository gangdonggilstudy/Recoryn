# G-P16b-1 비작성자 검토 R1 checkpoint (rcy-claude-p9, root 배정 r72 (2))

- 대상: build/g-p16b-1/(report 6955129f REVIEW_READY, case-space 14e5e988, candidate 5, mutants, runs). 작성 pA, 계약 pB. 검토자 p9는 둘 다 아님
- 기준: 계약 build/g-p16b-contract/r3/, decisions-r1~r4, 재확인 R3 review-root-r3/report.md
- 확인: RR-44(R3-I1), KC-18(R3-02), KC-19·TX-09·10(R3-03), :23 불변식, 분모 130·BASE FAIL 100, 01b 영향 21건, 8e4e533 이후 main(→8a11ecf) 겹침, 8a11ecf+후보 G16 3파일 LF·CRLF 재현, 변이 표본 4+(내 변이 1)
- 산출: build/g-p16b-1/review-p9-r1/report.md

## 진행
- [x] (1) c-e·c-f 공개 문서 검토 끝: build/g-p13b-cef/publish/docs-review-p9-r1.md(CHANGES_REQUESTED S3 2)
- [x] 자료 읽음(보고·판정 r4·R3 발견·제품 핵심 구간·RR-41/44·KC-18/19·TX-09/10·:23·§2.3), 겹침 0(8e4e533..8a11ecf 12파일), 실행기·변이 5(MP9-1~3 작성자 정의 재작성, MP9-4·5 내 변이)
- [x] 실행 9개: c-lf·c-crlf 784/784, prod-old 21 FAIL = 01b 목록(줄 1:1), base-fail 103 = 100 + X-02·X-B1·X-B3, MP9-1~5 KILLED
- 01b 위치 대응(BASE 시험): integration :285 = test_late_answers_never_replace_newer_choices(R_CASES), :372 = X-04, :498·:506 = X-09, :521 = X-10, ui :700 = test_a_saved_choice_reaches_only_new_snapshots(S_CASES), 그리고 X-02(:304-318)
- [x] report.md(ACCEPTABLE S3 1: GP16B1-P9-01 R3-03×R3-I1 교차 칸 행 없음). 끝났다
- [x] 보강: 탐침(probe/test_p9_probe.py, tools/run_probe.py)으로 GP16B1-P9-01 실행 확인. 첫 reset CONFLICT/UNOBSERVED·INVALID, 두 번째 SAVED. 내 변이 MP9-6(reset 경로만 R3-I1 생략) 784/784 생존, 탐침에서는 첫 reset이 SAVED. report 갱신
