# G09a-D28-G1U 범위 r3 — r2 비작성자 재검토 대응표

- **대상 검토:** `build/g09a-d28-g1u/root-eval/r2-review.md`(raw sha256 `ece1b81782419155…`, CHANGES_REQUESTED, OPEN S0 0 / S1 0 / S2 1 / S3 9)
- **r3 산출:**
  - `r3/am0.md`: AM0 정본, 7904 B, LF, sha256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`
  - `r3/scope.md`: r2에서 정확 치환으로 만듦, 24303 B, sha256 `cf3acdb6…`
- r1·r2 파일은 고치지 않았다.
- **처리 구분:** **반영**은 r3에 넣었다는 뜻이다. **plan**은 재검토가 plan 단계 처리로 허용한 항목을 범위안에 고정해 둔 것이다.

| ID | 심각도 / 봉인 전 | 처리 | 위치와 내용 |
|---|---|---|---|
| R2-01 | S2 / 필수 | 반영 | `r3/am0.md` 단독 파일을 만들었다. 문서에 붙일 bytes 그대로이며 LF, CR 0, BOM 0, 끝 LF, 인용 접두 0, 범위안 내부 참조 0이다. 붙일 위치와 앞뒤 경계는 `scope.md` §4에 있다. LF blob 끝 D28 절의 첫 하위 절로 붙이며, 앞 2 bytes `\n\n`, 뒤 `\n###` 또는 EOF, 1회 포함을 blob 기준으로 기계 확인한다. fb6c500 blob에 대한 모의 append로 1회·경계를 확인했다 |
| R2-02 | S3 / 권고 | 반영 | AM0 5항 "비권위": schema 분류 사실만 정한다. 이행·owner/ACK·동의·금융·삭제 권위를 주지 않고, old grant를 승계하지 않는다(`old_grant_transferred=false` 불변). role 열은 G1U B안 단락의 전사일 뿐 `DatasetLayout`/`RolePath`·검증된 physical role map·제품 role 집합을 만들거나 바꾸지 않는다 |
| R2-03 | S3 / 필수 | 반영 | AM0에는 한 글자 기호(GR, T)가 0건이다(정규식 확인). 표 이름과 "trio 3표"(첫 단락에서 정의)만 쓴다. 범위안에서도 T 기호를 trio로 바꿨고(QUOTA text는 "text bytes"), 유형 지정 GR은 GR-T 대신 GR-typed, GR-untyped로 썼다. 남은 `R214/T22612`, `R321/T43673`은 D26·D27 선례 수치 인용이다 |
| R2-04 | S3 / 필수 | 반영 | AM0 6항: `expected_shape_wire` 입출력 불변. `security_grants` 식별자 1개 추가로 `component_shape_wire`와 private inventory 투영에서 기술 가능해질 뿐 catalog FP 일치가 아니다. `security.grants_legacy`와 `security.consent.legacy`는 카탈로그·current 12·target 30·공개 S1 component가 아니며 공개 호출은 ValueError다 |
| R2-05 | S3 / 필수 | 반영 | AM0 참조를 다음과 같이 바꿨다. "조립안 §2.2의 명명형 단락과 G1U B안 단락", "§2.2 첫 단락(shape wire 계약)", "§10.2의 X-G1U 행". 소스는 commit+blob(`30703fe` consent blob `be085f2c…` 65~77·78~85행, `fb6c500` consent blob `6c4c7782…`의 `ConsentStore._initialize`)으로 고정했다. AM0 안에 C:NNN 0, `build/` 0, HEAD 행 번호 0, "§9" 0건이다. formal 대응표는 AM0 7항 안에 있다 |
| R2-06 | S3 / 아님 | 반영 | `scope.md` §6 S7: version 판정 줄 3771~3787(3787 INVALID fallback 포함) |
| R2-07 | S3 / 아님 | 반영 | `scope.md` §11: U2 R15 `85a16d4` = `eb6d8ca` 대비 23파일(src 7 / tests 12 / docs 4), R16 WIP `1622f9c` = merge-base 대비 25파일. 작성자가 로컬 commit으로 직접 확인했고, D28 대상과의 교집합은 0이다(배정표만 겹치며 D28 집합 밖) |
| R2-08 | S3 / 아님 | 반영 | ① Q4 행을 "(§10, AM0 7항)"으로. ② shape wire 계약을 C:790으로. ③ S4를 :3150~3156으로. ④ GU001을 65~77 executescript + 78~85 열 탐지·조건부 ALTER로, GU015를 ledger 38~47로 |
| R2-09 | S3 / plan | plan(범위안에 고정) | `scope.md` §9 4항: component 읽기와 DTO 순서는 catalog+legacy를 합친 이름순이다. R−1·text−1의 첫 부족 query·charge·fetch는 이 순서로 손 합산한다. 구현이 다르면 코드 전에 plan을 다시 봉인한다 |
| R2-10 | S3 / 권고 | 반영 | AM0 4항 표: profile_id마다 golden `G1U_named_source_target_policy` family(`G1U_ONLY`, `G1U_CONS2`, `G1U_CONS2_COST1`, `G1U_CONS2_COST2`)와 target(`F2_S_CONS`, `F2_S_CONS`, `F2_S_CONS_COST1`, `F2_S_CONS_COST2`), physical `[0, 1]`의 출처를 적었다. target은 대응 표기일 뿐 이행 0이다 |

## 재검토 결론 항목 처리

- **§5-1(범위 본문 수용):** 변경 없음. 범위 본문의 결정 조건, FI, 행, 산술, 파일 근거를 바꾸지 않았다.
- **§5-2(AM0만 재확인):** `r3/am0.md` 한 파일에 대한 비작성자 재확인을 요청한다.
- **§5-4(GU020):** `scope.md` §13에서 "미검증"을 "닫힌 항목"(재검토 §1.3 정적 확인)으로 옮겼다. 실행 trace는 plan 고정이다.
- **값 확인:** AM0 literal은 r2 `hand-wires.json`과 같은 wire를 그대로 담았다. 붙여 넣기 전에 각 wire의 길이와 sha256이 FP와 일치함을 단언했다(재검토 §2.2의 독립 재계산과 같은 값).
