# G04-F3-HOLD U2 제품 검토 기록

이 단위는 D27 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 runtime7·시험8·문서4=19파일이다. 구현 pA·비작성자 제품 검토 pB·문서 초안 p9/검토 p8·최종 판정/공개 root(D04)다. 아래 원 검토와 후속 재확인은 서로 다른 후보 hash의 기록이며, 원 S2 발견을 현재 판정으로 덮지 않는다. G04-F3-HOLD의 OPEN_S2는 정확 tree·새 CI 성공 뒤 다음 단위의 종결 기록 전까지 유지한다.

설계·선행 근거(모두 로컬 증거 경로는 inline code):

- 선택지 `build/g04-f3-hold-options/memo.md` 4cfe5f98…·root 결정 0f355ce2…: 관리 전용 connection/준비·게시 분리 방향 채택. 단순 상한 확대·내구성 완화가 아니다.
- 설계 `build/g04-f3-hold-design/design-r3.md` 7e29c700…·adopted cc33868e…: p9 작성, pB r1 7495ada8… HOLDD-01 → root 판정080c2086…/d3e2422f…의 전체 상한 표현 정정 → pB c4a16d01… RECHECKED. Δ 관리 기여와 전체 E_max 구분.
- U1 `build/g04-f3-hold-u1/report.md` 558ceddc… PARTIAL(pA), 비작성자 p8 `build/g04-f3-hold-u1-review/report.md` bd599b09… ACCEPTABLE, root 판정53a719f2…: F01/우선 grant/F02 두 순서/M9 수용·Δ1.5초, 전수 runtime/ACK/오류 입증은 후속.
- 범위 `build/g04-f3-hold-u2-scope/proposal-r2.md` 29eff15f…·adopted57c9d84e…: p9 작성, p8 r1 64f5e163… U2R-01 → fd49e2da… RECHECKED. U2-AM1은 기존 private 접점 관측 적응을 허용해 시험 파일 수를 늘린 root 결정이다.
- plan `build/g04-f3-hold-u2-plan-review/report.md`와 `recheck-r3.md` 0a0084ab…: pB 비작성자 검토, U2P-01 계획상 정정. plan r3 e00cb4f8…/r4 ed4a4f30…, U2PLAN04·U2OBS10의 BASE 손식 정정은 원 자료와 함께 보존했다.
- 최종 작성자 `build/g04-f3-hold-u2-implementation/report.md` 1482b398…·후보 `fix-r1/candidate/`15파일: LF/CRLF 신규89 PASS, 회귀각2302 PASS/36 BASE 동일 FAIL. 자기 최종 승인0이다. r1 제품 검토 대상 R4 후보/원 보고는 `fix-r1/r4-submission/`에 남아 있다.

원 제품 검토 r1 raw SHA256은 `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e`다. 게시할 재확인의 실제 path·raw SHA256과 상태는 생성기에 명시 인자로 전달해 확인한다. 원문은 각각 byte 그대로 결속하고 build Markdown 링크를 만들지 않는다. 문서 작성자는 제품 시험·변이·QA를 재실행하지 않는다.

