G04-F3-HOLD-U2-PRODUCT-RECHECK-R7 / rcy-claude-pb(w5:pB, 같은 pane·다른 세션) 비작성자 재확인 손 계획. 실행 전에 작성한다(2026-12-22).

고정 입력: BASE cf1e561(base.tar 469 = git blob 일치 확인), spec-exact23-r15.json c154fca8…(23 출처 LF hash 일치 확인), 직전 recheck-r6.md 381ee677…, 판정 R12-ACK01 460dd1b7…·R13HAND01 986ef0c0…, 작성자 보고 R12 0c25954c…·R13 e2594b7b…·R14 f5351779…·R15 63b7af5f…. R11→R15 제품 변경은 library.py 하나뿐(R13→R15 제품 diff 0)임을 직접 diff로 확인했다.

쓰기 범위: 이 폴더(recheck-r7-evidence/)와 보고서 recheck-r7.md, TEMP·basetemp는 C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r7\ 아래. Git·공유 src/tests/docs·후보·원 보고·배정표·자동 메모리 쓰기 0. 네트워크·실음성·모델 0. root 정확25 QA 완료 알림 전 전체 suite·전체 coverage 0, 동시 시험 프로세스 3 이하(나 1, 하위 에이전트 각 1).

## 실행(각 사본 선택 1회, 자동 retry 0)

1. 원 GS02 harness: execution-pins의 canonical c2cb6ee1…/CRLF 7f23da58… bytes 그대로, 정확23 CRLF 새 사본 3개에서 8행씩. 실패가 있으면 XML·phases·관찰 JSON 원본 보존, 재시도로 소거하지 않음.
2. 신규89 LF·CRLF 각 1회.
3. 독립 손 probe(작성자 시험과 다른 코드, 같은 사본 방식):
   - D 차등 oracle: 같은 Library 상태에서 fence 없음/명시 fence 있음의 get_session·chunks·sessions_page 공개 결과(값 또는 예외 type+args)가 같아야 한다. 상태: 정상 RECORDING, 없는 id, DB 삭제 행, journal 삭제 entry, journal `.tmp-`, 손상 삭제 행, user_version 2. fenced 읽기 뒤 stamp는 읽기 전 값과 같아야 한다.
   - C 미commit 배제: 외부 연결의 미commit UPDATE(PAUSED/v2)가 있어도 fenced get_session은 committed RECORDING/v1.
   - S 엄격 경로: 공개 쓰기(transition)의 엄격 재조정 중 R 읽기 뒤 새 fence를 주입하면 쓰기는 SESSION_OPERATION_IN_PROGRESS로 거부, fence는 새 stamp 유지, DB 불변. 주입 없이 다시 쓰면 stamp 0·committed 갱신.
   - Q 경로: query-only 1회 stamp 변경 → 새 stable cut 성공·stamp는 새 값 유지·cut 4회. 지속 변경 → 1초 뒤 SESSION_OPERATION_IN_PROGRESS·stamp 유지.
4. 변이(최대 5, 한 사본 한 span, 정역 patch, control 노드 먼저): M1 query-only 성공 시 fence 삭제, M2 query-only stamp 비교 무시, M3 엄격 discard가 현재 stamp로 삭제(옛 snapshot이 새 fence 삭제), M4 query-only 비page 삭제 거부 제거, M5 capture 경로에도 contention retry. 대상은 L14·L21·P10·P13·P14·D08과 독립 probe. import/수집 실패·timeout은 kill로 세지 않는다.
5. 정적 3종(ruff check, format check, mypy src/recoryn scripts packaging) 새 cache.

## 하위 에이전트(D07, 이 세션의 일부)

- perf/: U2P-PERF-01 독립 분석(코드·호출 수·단위 비용 측정, 필요 시 BASE·U2 단일 모듈 profile 1프로세스).
- test-adapt/: R14/R15 delta의 R13HAND01 조항 대응, 엄격 oracle 약화 여부, R15 손 oracle의 구현 복제 여부 정적 검토.
결론은 내가 산출물·로그로 확인한 것만 보고서에 넣고, 확인하지 못한 것은 미검증으로 둔다.

## 판정 규칙

실패·INVALID·MASKED를 구분하고 다른 행의 성공으로 소거하지 않는다. 같은 모델(Claude) 사이 검토는 D06 예외이며 인간 전문가·실장비 검증을 대체하지 않는다. 자기 결과를 최종 승인하지 않는다.
