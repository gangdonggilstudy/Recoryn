# G04-F3-HOLD-U2-FIX-R12 작성 계획

역할은 작성자 w5:pA, 비작성자 검토 w5:pB, 채택 rcy-claude04이다. 쓰기는 본 구현 build 아래뿐이며 공유/Git/다른 pane/네트워크/위임은 0이다. R11의 후보19·보고/final/seal·원 실패를 보존한다. BASE cf1e561 LF archive469 및 정확23(runtime7+시험12+p9 문서4)을 유지한다. formal 기능86+감사3=89 및 기존 ID/원 GS02 기대는 변경하지 않는다.

## 코드 전 입력 분할과 손 기대

1. 원 pB GS02 harness의 원 함수·입력 8행을 새 사본에서 그대로 실행한다. `chunks('rec')`의 실제 예외 traceback/cause, purpose, fence stamp, root/S 획득, owner/run/ACK, 실제 R 호출 여부를 투명 관측한다. 반환/예외/SQL/순서는 대체하지 않는다. 원 node 오류는 그대로 보존한다.
2. 결정적 root 경합: 실제 peer가 root를 보유한 동안 비capture 조회 시작 → 실제 try 실패 관측 → peer 반납 → 기존 1초 안 실제 R committed 확인 → 조회 성공. S 경합도 같은 순서이다. 기다리는 동안 조회 thread의 root 보유0, capture 우선은 유지한다.
3. 예산 소진: 기존 결정적 clock을 사용해 같은 1초를 소진 → 원 StateConflict('SESSION_OPERATION_IN_PROGRESS'), fence stamp 유지. 실제 sleep을 oracle로 쓰지 않는다. P10 기존 예산 초과 부정 subtrace는 유지한다.
4. 실제 미확정: 원 R 오류/동시 stamp 변경/권위 불일치 등은 재시도 근거로 둔갑시키지 않고 원 거부를 유지한다. 새 공개 예외·새 deadline·capture 재시도는 0이다.
5. 활성 controller의 drain ACK 거부가 실제 첫 원인이라면 root/S 경합으로 오분류하지 않는다. 원 실제 ACK와 R 미도달을 증거로 보존하고, 현재 승인과 다른 권위·수명 정책이 필요하면 그 부분을 파일로 보고한다.

## 수정 후보와 수락

원인 확인 뒤 비capture entry에만 try-only root/S 경합 재시도를 둔다. 기존 단일 1초 예산 안, 1ms 간격·최대1000회 추가 시도 후보이며 실제 deadline을 추가 상한으로 쓴다. root를 쥔 채 대기하거나 native/불명 오류를 경합으로 접지 않는다. capture append/register 및 명시 capture-control helper의 원 경계는 유지한다. 구체 코드 변경은 원인 증거와 함께 pin/diff에 기록한다.

수락은 기존 ID 안 named subtrace, 원 GS02 3사본×8행 이상 실패0, 정적3, 신규89 LF/CRLF, CRLF 전체 suite 실패·오류0, coverage7 예산 및 offline wheel이다. 먼저 원인·결정적 반례를 확인하며, 필요한 정책 판정이 있으면 해당 지점만 BLOCKED로 보고한다. 원 R11 성공과 이번 미실행을 구분하고 자기 최종 승인하지 않는다.
