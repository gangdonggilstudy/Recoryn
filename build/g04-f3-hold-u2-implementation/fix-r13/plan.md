# G04-F3-HOLD-U2-FIX-R13 코드 전 계획

작성 pA / 제품 검토 pB / 채택 root. 쓰기는 본 구현 build 아래뿐이며 R12 후보·713봉인·원 실패를 보존한다. BASE cf1e561 archive469, 정확23(runtime7+시험12+p9 문서4), 기능86+감사3=89·기존 ID/분모 불변이다. root decision-r12-ack01.json raw 460dd1b7db85148a1fe3abe1ca0ddcb62efddaaa30c19210531f9735717d1835를 따른다.

## query-only 경계와 반환 출처

비capture outer get_session/chunks/sessions_page에 명시적인 읽기 경계를 둔다. 현재 nested SQL/쓰기 loan·capture bound·capture control/registration 안에서는 사용하지 않는다. 읽기 전용 public 진입은 strict 제어 재조정을 호출해 fence를 지우지 않는다. `_live`의 쓰기/제어 guard를 바꾸거나 건너뛰지 않고, 별도 readonly R snapshot으로 얻은 반환값만 새 읽기 경계에서 반환한다.

fenced target에 대한 초기 RAM cut은 실제 DatabaseOwner·Library instance/epoch·fence stamp·등록 controller owner/registration/run을 고정한다. drain ACK는 읽기 proof에서 요구하지 않는다. 실제 target journal entry·RAM negative와 같은 R transaction의 deleted row를 확인한다. 반환 session/chunks는 같은 R의 실제 rows를 사용한다. 전후 binding/stamp가 바뀌면 원1초 예산 안·최대1000회/1ms로 다시 읽고, 끝나면 원 거부를 유지한다. 실제 I/O·손상 오류는 기존 오류 채널로 거부한다. 새 positive receipt·ACK·native 정리 성공을 만들지 않고 fence를 삭제하지 않는다.

list/page의 fenced 분기는 같은 R snapshot의 catalog version·visible session rows·deleted rows에서 반환한다. 기존 관리 history/커서 계약을 보존하고 negative RAM은 추가 필터로만 사용한다. target이 미확정이라고 RAM-only 값으로 대체하지 않는다. control/write/admission의 기존 동일 owner/run/실제 ACK·instance/epoch·삭제·동일 stamp guard는 그대로다.

## 손 입력·oracle / 기존 ID 안 named subtrace

- 실제 active 두 트랙 service, 실제 health COMMIT 뒤 peer root 경합 → 실제 fence. query-only get/chunks의 손 기대는 RECORDING/v1와 준비한 PCM descriptor·실제 committed rows이며 fence stamp는 그대로다. RAM에만 있는 미commit 변경을 반환하지 않는다.
- 같은 fence에서 쓰기·제어는 drain 전 원 거부, 실제 stop/join 뒤 기존 strict 재조정만 허용한다.
- 실제 R 반환 cut에서 실제 새 fence stamp 게시 → 재관측 성공 또는 결정적1초 소진 후 원 거부. 가짜 ACK나 성공 stub0.
- 실제 target intent/DB deleted row → 거부. 무관 target 변화로 target 읽기를 전역 거부하지 않는다.
- 원 before-active-fence 프로그램 → 현재 source에서 PASS, 원 pB GS02 raw8 × 새3사본 실패0.

## 예상되는 기존 시험 계약 충돌

R12의 P10/P13/P14 `assert_public_reconciled`는 첫 get_session 뒤 stamp0을 요구한다. root R13은 query-only read의 fence 삭제를 금지한다. 또한 P10 이전 예산 소진은 strict 재조정 경계였다. GS02 기대나 기존 P 기대를 임의로 바꾸지 않는다. 정확한 충돌과 최소 후속은 decision-required.md에 둔다. 이 판정과 무관한 query-only 구현·새 대조·정적 검증은 계속한다.

수락은 정적3·신규89 LF/CRLF·CRLF 전체 실패/오류0·coverage7·offline wheel이다. 기존 기대 충돌이 미결이면 BLOCKED로 분리하고 이전 R12/R11 결과를 소급하지 않는다. 새로운 정책/입력/분모를 채택하지 않는다.
