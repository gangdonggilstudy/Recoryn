# R12-ACK01 — 추가 판정 필요, 원 GS02 기대 보존

**BLOCKED — try root/S 경합과 다른 결정적 활성 조회 거부**

원 R11 bytes의 `before-active-fence-r1` 1개 진단은 실제 call FAIL/error0이다. 정상 control `chunks('rec') == []` 뒤 실제 `_health_authority` COMMIT 반환 시 peer가 root를 보유하도록 barrier를 결속했다. 실제 `_HealthDeferred('HEALTH_WRITE_DEFERRED')`가 fence stamp1을 만들었다. 가짜 예외·가짜 ACK·fence 직접 주입은 없다.

peer가 실제 반납·join한 뒤 활성 두 트랙 RecordingService에 `chunks('rec')`를 호출하면 `library.py:1739`에서 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`가 난다. `__context__`는 `_capture_ack_state`의 `StateConflict('SESSION_LIVE')`이다. `_reconcile_sql_target` 호출0, ACK는 같은 run/False/False/False, writer_error=None, 실제 S는 아직 없고 coordinator active=None이다. 실제 health COMMIT 반환=True, native in_transaction=False이다. cleanup은 실제 stop/join·Library.close로 완료됐고 ACK는 True/True/True, worker_alive=False, 보조 오류0이다.

이는 원 pB GS02의 정확한 내부 raise였다고 소급 확정하지 않는다. 동일한 공개 chunks 진입의 **별도 결정적 충분 반례**이며, pB 자연 발생 건은 traceback이 없어 그 내부 원인과의 동일성은 아직 미검증이다. 다만 단순 root/S 재시도만 고쳐도 활성 ACK 검사에서 계속 거부되는 경로가 실제로 남는다.

기존 계약은 `_reconcile_entry_target`이 controller를 만나면 drain ACK를 요구하고, `_validate_capture_binding`도 같은 실제 ACK·not-live를 요구한다. root의 이번 승인은 경합만 재시도하고 capture·ACK 의미를 유지하는 방향이다. 여기서 ACK를 가짜로 만들거나 검사를 없애는 수정은 하지 않는다. 원 GS02의 정상 녹음 중 조회 기대도 그대로 둔다.

최소 후속 선택 제안: 비capture 조회의 committed R 확인을 **drain을 요구하는 제어/쓰기 재조정**과 구분할지 판정한다. 읽기 전용 확인이라면 같은 owner/run/instance/epoch·target 삭제 부정·동일 stamp를 보존하며 실제 committed 행을 확인하는 별도 명시 mode가 필요하다. 그것이 write fence까지 제거해도 되는지, query-only proof로 fence를 유지해야 하는지도 root 결정이 필요하다. 쓰기·native 정리 부채·실제 ACK를 우회하지 않는다. 아직 새 mode/정책은 구현하지 않았다.

무관한 승인 범위인 noncapture root/S 경합 재시도는 같은 원 1초 안·try-only·1ms 간격·최대1000회 추가 시도로 독립 정정/검증을 진행한다. 활성 ACK 반례가 해결되지 않은 채 전체 성공을 주장하거나 원 GS02를 완화하지 않는다.

## 현재 후보의 후속 실측

`after-active-fence-r1`도 실제 call FAIL/error0이다. 현재 후보의 정확한 raise는 `_reconcile_entry_attempt`의 ACK 변환(`library.py:1786`)이다. R 재조정 함수 호출0, S 미생성, H/K writer=None·readers0, coordinator active=None, owner active0이다. 현재 retry marker는 이 경우를 경합으로 오분류하지 않는다.

예외를 보존한 채 별도 실제 R loan/read transaction으로 사실만 추가 관측했다. schema version1, session의 committed 행은 RECORDING/v1/g2/finalized_chunks=None, 해당 삭제 행은 None이며 root 보유0이었다. 이는 손 기대를 제품 출력으로 생성한 것이 아니고, 거부된 원 조회를 성공으로 바꾸지도 않았다. R이 물리적으로 읽을 수 없는 경우와 drain 권한 검사가 먼저 막은 경우를 구분하기 위한 진단이다. fence stamp1과 실제 ACK는 그대로다. 실제 stop/join·close 뒤 worker0/ACK True3/cleanup 오류0이다.

현재 후보는 정적3·신규89 LF/CRLF에 통과했지만 이 결정적 반례가 남아 있다. full/coverage/wheel과 수정 뒤 GS02 3×8은 아직 실행하지 않았다. R11의 전체 성공을 현재 후보로 소급하지 않는다. 최소 판정과 실제 GS02 자연 발생 내부 원인의 동일성 확인은 다음 명시 지시를 기다린다.
