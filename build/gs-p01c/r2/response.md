# GS-P01c r2 응답(pA 검토 R1, decisions-r1)

- **작성:** rcy-claude-p8(w5:p8). 자기 최종 승인 아님. 재확인은 pA가 한다(판정 author 항목).
- **입력:** 검토 `build/gs-p01c/review-pa-r1/report.md` `665c7eda…`(ACCEPTABLE S3 6, 관찰 5), 판정 `build/gs-p01c/decisions-r1.json` `574c1c4c…`
- **범위:** 시험·문서만 바꿨다. main.py `d6e301c6…`는 r1과 같다.
- **기준:** 공개 사슬 끝 `22b0eb5`(main 8e4e533 → G-P12c → GS-P03b → G11b → G-P13b d·c-i·c-e·c-f·a). 이 사슬에서 main.py는 8e4e533 이후 바뀌지 않았다.

| 발견·판정 | 처리 | 확인 |
|---|---|---|
| GSC-R1-01 K1 재조회 뒤 `deletion_status` 미단언, 문서의 `PEND_ROW` 기대 오류 | `k1_facts`에 `deletion_status`를 넣었다. 두 관측 모두에서 부분 단언한다. 내용은 (1) `삭제 대기 {저장 대기 수}건`이 있고 그 수가 시험이 직접 읽은 저장 대기 수와 같음, (2) `재시도 필요`가 있음이다. 전체 리터럴은 단언하지 않는다(U20, 판정). 사례 문서 K1 F1·F3·F4 12행의 기대를 실측 문구 계열(G05 RETRY_REQUIRED, 이전 사유 미보존)로 고쳤다 | 후보 70/70. 필수 변이 실패 행이 r1과 같다 |
| GSC-R1-02 LT-07·LT-08 사건 뒤 기대 누락 | LT-07: suspend 직후와 tick 뒤 영수증 == `{UNAVAILABLE, DELETION_HISTORY_UNAVAILABLE}`, `history_status` == `삭제 이력 확인 보류 · 절전 알림`. LT-08: resume 뒤 settle(재감사) 뒤 영수증 == READY. 사례 문서 §3과 두 행 기대에 적었다 | 변이 MP1(resume 재감사 없음)은 LT-08, MP2(suspend 무효화 없음)는 LT-07이 잡는다 |
| GSC-R1-03 사례 문서가 공개 stack·결과보다 오래됨 | §0 BASE를 공개 사슬(8e4e533 … 22b0eb5)로 다시 고정했다. main.py가 같으므로 code-map 행 번호도 유효하다. §8에 r2 결과(22b0eb5)와 재적층 결과(34 모듈 4,363, HEAVY a11y 1,254 LF·CRLF PASS)를 적었다. r1의 "HEAVY 실행하지 않았다"는 "r1 당시"로 바꿨다 | §8 |
| GSC-R1-04 영수증 집계와 U15·U19·U21·U23 누락 | §3.2에 c 집계를 적었다. 창 사용 70, 영수증 필요 68, 직접 요구 **36**(O1-K1 14, LT-03 1, LT-06 1, G05 12, S1 8), 예외 2, 창 없음 0이다. 계약 37에서 EXPORTED −2(schema 2 불요), LT-03 +1(재삭제 DONE)이다. §2에 U15(단일 helper 성립), U19(STARTED-A1 tick 뒤 STARTED 유지, 시험 단언), U21(직접 요구 36), U23(LT-01 release 뒤 결과 영역 "", 시험 단언)을 더했다. LT-01·STARTED-A1 행의 [추론]도 확정으로 고쳤다 | 문서 §2·§3.2·§5 |
| GSC-R1-05 r4/cases.md 정의 4개 | §3.1에 옮겼다. O1 분모 산식(`:254`), case ID 형식 표(`:305-310`), 제외와 사유 전문(`:270-278`), 기존 시험 대응 목록(`:286-291`)이다 | 문서 §3.1 |
| GSC-R1-06 관측 시점 표현 | "settle 뒤 첫 관측"으로 통일했다. §1 C-O9, §4, §5 관측 열 61행, A2 행 기대 8곳이 대상이다. 문서에 "완료 직후"는 0이다(생성기가 단언). 동기 거부 행은 "거부 직후", 실제 timer 행(U22)은 "창의 실패 slot 바로 뒤"로 따로 적었다 | 생성기 `r2/work/make_cases_r2.py` |

## 관찰(검토 §6)에 대한 처리

- **O-1·O-2:** 설명이 맞다. 행별 동작 판별력은 필수 변이가 맡는다. MO-6a 생존과 STARTED-A0 무판별은 r1 보고와 같다. 이번에 바꾸지 않았다.
- **O-3(census 항진식):** 바꾸지 않았다. 문서 ID 70과 수집 70은 생성기와 실행 기록으로 확인한다.
- **O-4(`_deletion_failure_code`와 `Task.run` 차등 시험 권고):** 범위 밖이다(시험·문서 r2 범위는 판정 항목만). root가 필요하다고 보면 별도 행으로 더하겠다.
- **O-5:** 수용 판단 그대로다.
