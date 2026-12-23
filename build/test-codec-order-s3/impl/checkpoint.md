# 체크포인트: TEST-CODEC-ORDER-S3 구현(rcy-claude-pb, w5:pB, root 배정 r26)

## 입력

- 판정 `../decision-r1.json` `fe456cfb…`(제품안 a2), 진단 `../report.md` `2bb62794…` §5(분모 551)
- BASE `b1ad8f3`(G1U 공개 후보). schema LF `da01c7a7…`, fixture `0d16599b…`, 시험 `d2604d08…`은 G1U r5와 같다.

## 진행

- [x] case-space.md를 코드 전에 썼고 `precode-seal.json`으로 봉인했다
  - 분모: N 540 + L 8 + O 3 = 551
  - MX-2 검출은 손 계산으로 2행이다(진단 스케치는 3행)
- [ ] BASE blob tar(b1ad8f3), 후보 4파일(schema 933행, fixture rebinding, 시험 loader·G1U 복원 고리, 신규 subprocess 시험)
- [ ] 작성자 게이트: 신규 시험 LF·CRLF, 영향(native-memory 4 + profile shape 감사 + 세 모듈 일부), O 3, 정적 3종, 전 scalar 동치 스크립트, 자기 변이 MX-1·MX-2 샘플
- [ ] report.md(REVIEW_READY/BLOCKED), HEAVY 요청(세 모듈 B, 변이 묶음, r06형)

## 진행 갱신

- [x] BASE tar(`8d309d51…`), 후보 4파일(`candidate-manifest.json`). schema `5b3696bd…`, fixture `ea7d7d14…`, catalog `4c108117…`, 신규 시험 `2ca7e0bf…`
- [x] r1 무효(실행기 경로), r2(native·O 3 PASS), r3(새 18/18 LF·CRLF, 영향 121 PASS, 정적 3 PASS, MX-1·MX-2 KILLED), 전 scalar 동치 0 불일치
- [x] report.md `f2e2287d4169ef39cf05e02d2014aa6e394788ca07f51db1f4b887430e038e28`(첫 줄 REVIEW_READY). HEAVY 요청: 세 모듈 B, 정확 tree, r06형, (선택) 변이 묶음
- 다음: 비작성자 검토와 HEAVY 결과를 기다린다. recheck-r9가 오면 그것을 먼저 한다.
