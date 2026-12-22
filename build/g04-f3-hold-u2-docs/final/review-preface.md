# G04-F3-HOLD U2 제품 검토 기록

이 단위는 D27 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 runtime7·시험8·문서4=19파일이다. 구현 pA·비작성자 제품 검토 pB·문서 초안 p9/검토 p8·최종 판정/공개 root(D04)다. 원 r1과 재확인 r2/r3/r4는 서로 다른 후보 hash의 기록이며 원 S1/S2 발견·실패를 후속 판정으로 덮지 않는다. G04-F3-HOLD의 OPEN_S2는 정확 tree·새 CI 성공 뒤 다음 단위의 종결 기록 전까지 유지한다.

설계·선행 근거(모두 로컬 증거 경로는 inline code):

- 선택지 `build/g04-f3-hold-options/memo.md` 4cfe5f98…·root 결정 0f355ce2…: 관리 전용 connection/준비·게시 분리 방향 채택. 단순 상한 확대·내구성 완화가 아니다.
- 설계 `build/g04-f3-hold-design/design-r3.md` 7e29c700…·adopted cc33868e…: p9 작성, pB r1 7495ada8… HOLDD-01 → root 판정080c2086…/d3e2422f…의 전체 상한 표현 정정 → pB c4a16d01… RECHECKED. Δ 관리 기여와 전체 E_max 구분.
- U1 `build/g04-f3-hold-u1/report.md` 558ceddc… PARTIAL(pA), 비작성자 p8 `build/g04-f3-hold-u1-review/report.md` bd599b09… ACCEPTABLE, root 판정53a719f2…: F01/우선 grant/F02 두 순서/M9 수용·Δ1.5초, 전수 runtime/ACK/오류 입증은 후속.
- 범위 `build/g04-f3-hold-u2-scope/proposal-r2.md` 29eff15f…·adopted57c9d84e…: p9 작성, p8 r1 64f5e163… U2R-01 → fd49e2da… RECHECKED. U2-AM1은 기존 private 접점 관측 적응을 허용해 시험 파일 수를 늘린 root 결정이다.
- plan `build/g04-f3-hold-u2-plan-review/report.md`와 `recheck-r3.md` 0a0084ab…: pB 비작성자 검토, U2P-01 계획상 정정. plan r3 e00cb4f8…/r4 ed4a4f30…, U2PLAN04·U2OBS10의 BASE 손식 정정은 원 자료와 함께 보존했다.
- 최종 작성자 `build/g04-f3-hold-u2-implementation/report.md` f706ed4e…·seal04a27072…·후보 `fix-r5/candidate/`15파일: LF/CRLF 신규89 PASS, CRLF 회귀2302 PASS/36 BASE 동일 FAIL, 민감4모듈CRLF1회288 PASS. 자기 최종 승인0이다. FIX-R1~R4 제출과 각 실패·원문은 fix-r2~r5의 prior-submission 및 원 경로에 남아 있다.
- root의 두 시험 계약 결정은 `build/orchestrator-watchdog/fleet-events.log`의 `2026-12-03T02:32Z`와 `02:59Z` U2 VERDICT다. P10/P13/P14의 후속 조회는 재조정 후 진행/미확정 거부, P11 부정은 유지한다. 전역 진입은 target 단위 none/best_effort 명시 정책으로 하고 다른 target fence 때문에 전체 진입을 거부하지 않는다. 단순 관측 적응과 구별했다.
- 문서1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0은 당시 후보3건·행·메시지에 한정하며 이번 계약/제품 delta와 검토 원문4건 조립의 재검토를 대신하지 않는다.

## 제품 판정과 root 최종 제품 후보 인수

| 원문 | 해당 시점 판정·요지 |
| --- | --- |
| r1 report `4a59a42e…` | CHANGES_REQUESTED, U2P-R-01 CRLF loader·02 native fetch primary S2 두 건. 원 K7/MASKED2/정책1·CRLF collection ERROR 보존 |
| recheck-r2 `ced07782…` | CHANGES_REQUESTED, 원01/02 CLOSED·새03 S2(ambient handled exception이 cleanup-only 오류를 삼킴). 별도 K3/정책1·원 bootstrap 반례FAIL |
| recheck-r3 `8122358f…` | CHANGES_REQUESTED, 원01~03 CLOSED·새04 S1(native transaction 잔존의 미저장 성공). 두 시험 계약 결정과 양립함을 확인했지만 전체수락은 불가. K3/MASKED2/INVALID1 보존 |
| recheck-r4 `e8a49128…` | RECHECKED_ACCEPTABLE OPEN0, 원04 CLOSED·새발견0. 원반례2·owner별6행·frame 소유/중첩·LF/CRLF89·KILLED4. 최초 frame 표본 harness INVALID1과 올바른 선행조건의 단독PASS를 구분 |

root는 이 마지막 판정과 pA report f706ed4e…/seal04a27072…를 근거로 `fix-r5/candidate/`15파일을 이 단위 최종 제품 후보로 인수했다(이번 G04-F3-HOLD-U2-DOCS-FINAL 배정). root의 앞선 계약 결정① P10/13/14 재조정 후 진행·P11 부정 유지, 결정② 전역 target 단위 none/best_effort 원칙은 fleet의 원 판정대로 기록하며 신규01~04의 수정을 단순 관측 정정으로 축소하지 않는다. 제품 후보 인수는 문서/정확 tree/새 CI·공개 승인이나 G04-F3-HOLD 종결을 대신하지 않는다.

네 원문의 raw SHA256은 순서대로 `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e`, `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`, `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`, `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다. 마지막 경로는 `build/g04-f3-hold-u2-product-review/recheck-r4.md`이며 생성기에 명시 인자로 전달해 확인한다. 각 원문을 byte 그대로 결속하고 build Markdown 링크를 만들지 않는다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.

