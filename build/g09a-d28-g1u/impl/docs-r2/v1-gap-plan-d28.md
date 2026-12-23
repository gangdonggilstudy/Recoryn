
## G09a D28: 유형 지정 G1U S family4와 후속 순서 대체

main `4d7b29756915d7a9b3be243be53d34a90f6e2546`(tree `8fe22de2…`)를 BASE로 삼는다. D28이 고치는 기존 6파일과 golden은 fb6c500과 4d7b297에서 같은 blob이다. private legacy 표 22행에 유형 지정 `security_grants`를 쓰는 standalone G1U family 4개를 더해 26행으로 만든다. 첫째는 30703fe·9d46b4a 생성자가 실제로 만든 C04(`security_execution`·`security_sessions`·`security_local_endpoints`+`security_grants`)이고, 나머지는 그 CONS2·CONS2+V1·CONS2+V1+V2 결합이다. 모두 physical 0/1을 허용한다. 관측된 physical은 0뿐이고 1은 caller 합성이다. CONS2 결합 3형은 규범 명명과 코드 추론에 근거하며 관측은 0이다. 무타입 G1U, L 계열 16 family, C05는 None이다. KNOWN_LEGACY는 schema 사실일 뿐이며 이행, owner/ACK, 동의·금융·삭제 권위, old grant 승계를 주지 않는다.

**G1U-ORDER-01이 D27 절 마지막 문단의 후속 순서를 대체했다.** D27 절은 "public `inspect_schema(path)` 설계/격리 입증→G1U 투영 확장이라는 후속 순서"를 root의 V1-NEXT-SURVEY 결정으로 적었다. root는 `build/g09a-g1u-order-decision.json`(G1U-ORDER-01, 2026-12-22T15:30:09Z)에서 판정을 바꿨다. G1U 투영 확장은 보류 중인 public inspector(P1)보다 먼저 진행할 수 있다. D16 private inventory 투영이라 public inspector 동작에 의존하지 않기 때문이다. 다만 둘 다 `src/recoryn/schema.py`를 바꾸므로 직렬로 진행하고, P1은 D28 뒤 재기준한다. D27 절 원문은 당시 결정 이력으로 보존하고 고치지 않는다. D28 공개가 U2를 기다리는 부분은 배정표 행뿐이며 code 파일은 U2와 겹치지 않는다. 배정표의 D28 행과 V1-NEXT-SURVEY 행의 같은 순서 문구는 U2 공개 뒤 별도 문서 commit에서 다룬다.

root는 범위 r1을 G09a-D28-DECISIONS-R1(2026-12-22T17:54:09Z)로 판정해 Q1~Q6를 채택했다. 범위 r2 `e08938ee…`의 본문은 비작성자 재검토 `ece1b817…`에서 모두 CLOSED였다. 범위 r3 `cf3acdb6…`는 규범 개정을 단독 파일로 분리했다. 비작성자 재확인 `4a31536c…`가 SEAL_READY로 판정한 뒤, root가 G09a-D28-AM0-SEAL(`dc052c30…`)로 그 파일(7904B, `57151167…`)을 봉인했다. [g09 cases](../testing/g09-migration-backup-cases.md) D28 절의 첫 하위 절 D28-AM0이 그 bytes를 그대로 담는다. 붙인 위치는 기계로 확인했다. LF blob 안에 1회, 앞은 빈 줄, 뒤는 다음 `###`이다. 새 component는 둘이다. `security.grants_legacy` v1의 유형 지정 FP 변형(690B `33ae4fbb…`)과 `security.consent.legacy` v1(1047B `3510b4e7…`)이며 둘 다 catalog·current·target·공개 S1 component가 아니다. S1 등록 식별자는 `security_grants` 하나만 늘어난다.

신규 25는 기능 PASS8/VERSION2/SHAPE3/MATCH7/QUOTA4에 감사1을 더한 수이고 formal 증분은 0이다. B는 1087+25=1112다. 모두 설계 수다. 새 기능 가운데 두 행은 목적이 따로 있다. GU013은 혼합 profile에서 legacy FP 비교를 건너뛰는 변이를 잡는다. GU020은 유효 current `F2_S_CONS`+`security_grants`가 CURRENT로 잘못 분류되지 않는지 본다. GU001/GU015는 30703fe consent/ledger 생성자 SQL을 commit·blob 출처와 함께 동결 literal로 재생한다. **D28-AM1은 D26 LS016(u-only, physical 0)의 과거 None 기대를 `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY로 대체한다.** 손 prefix는 16/15/0/0에서 16/15/21/1이 된다. **D28-AM2는 D27 감사의 제품표 전체 22행 비교 한 곳만 `[:22]`로 적응한다.** 두 적응은 범위 r3 §7이 정의했고 별도 채택 hash는 없다. LS017(u-cost1, physical 0)은 CONS2 없는 G1U+cost가 미지원이므로 None을 유지한다.

Q5에 따라 legacy helper body 변경이 허용됐다. 바뀌는 곳은 legacy 루프의 component 조회와 legacy shape 생성이다. 대신 D18 좌표 범위 앞에서는 S1 등록 식별자 식에 줄 수를 지키는 토큰 1개만 넣는다. `known`과 투영 문법은 그대로이고, version 판정 블록은 byte 단위로 같다. 역할은 root 배정 r8을 따른다. 구현 작성자는 pB, 비작성자 제품 검토와 단일 span 변이 10개는 pA다. 범위 r3 §12의 역할 문구는 이 배정으로 대체됐다.

작성자 게이트(비작성자 검토 전)는 최종 후보 r4를 BASE 4d7b297 사본에서 실행한 결과다.
- 새 25: LF 25/25, CRLF 25/25
- 영향 55: LF 55/55
- 감사 4계열 전체 199: LF 199/199
- 정적 3종 PASS: ruff check, format 239 files, mypy 100 files
- 세 모듈 수집(실행 0): 1112 node, 신규 25 포함
- native 좌표: 3390행 이전 차이는 90행 토큰 1개뿐이다. 좌표 코드가 같고 fixture leaf 4개만 바뀌었으며 version 블록 내용도 같다.
- 자기 변이 5개(M1·M2·M7·M9·M10): 모두 단언 실패로 KILLED다.

r1 lint 실패, r2의 공개 S1 단언 누락, 영향 r1 감사 선택 오류는 원본으로 보존했다. r3는 fb6c500에서 같은 게이트를 통과했고, r4는 읽기 순서 감사 단언과 BASE 재결속만 더했다. 이 결과를 PASS로 소급하지 않는다.

다음은 문서 작성 시점에 아직 별도 gate다. 비작성자 제품 검토(pA, 변이 10개), 세 모듈 B 1112 LF/CRLF와 정확7 tree QA(root HEAVY), full·coverage7·wheel·실3.11·새CI·공개다. C05 지원은 별도 규범 결정 대상이며 D28 뒤에도 None이다. 보류된 P1의 G1U UNSUPPORTED 문구는 D28 뒤 재기준한다. 유형 지정 `security_grants`+CONS2 local3 None을 고정하는 행은 없다. 무타입 G1U, L 계열 G1U, cost-only, Library/security 동거, readonly-WAL/public inspector, 운영 연결/권위, 실사용자 업그레이드/자료, 전체 G09a/v1, 실장비 완료는 이 증분으로 선언하지 않는다.
