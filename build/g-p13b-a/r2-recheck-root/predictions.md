# 변이 예측(실행 전 기록, root 재확인)

- PB-O1(검토자 정의): G13B-A-22에서만 FAIL. 같은 tick 문구가 빈 문자열이 된다.
- RC-NOPEND(release_low_space가 `_close_now` 대신 `bundle.close()`로 닫아 실패한 정리를 대기에 넣지 않음): G13B-A-22에서만 FAIL(같은 tick 문구 ''). unit 행은 release_low_space의 정리 실패 갈래를 다루지 않는다고 예상.
- RC-SKIP(정리 대기가 있으면 tick이 해제를 건너뜀): 생존 예상. 대기가 남은 상태에서 낮은 볼륨 대기 사본을 tick으로 닫는 행이 없다고 예상(A-22는 시작 시 대기 0).
2026-12-23T09:27:58Z
