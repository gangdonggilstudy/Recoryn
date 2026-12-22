**DRAFT_READY — G09a-D28-G1U-SCOPE-R3(AM0 봉인 준비) / AM0 정본 단독 파일 `r3/am0.md`(7904 B, LF, sha256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`)를 만들었다. r2 비작성자 재검토 발견 10건 중 봉인 전 필수 4건(R2-01·03·04·05)과 권고 2건(R2-02·10)을 반영했고, plan 단계 허용 4건(R2-06~09)도 범위안에 고정했다. 남은 것은 비작성자의 am0.md 재확인과 root 봉인이다. 코드 변경 0, 자기 최종 승인 0.**

- **배정:** root r8b. 작성자는 rcy-claude-p8(w5:p8, Claude)이다. 대상 검토는 `root-eval/r2-review.md`(`ece1b817…`)다.
- **산출(`build/g09a-d28-g1u/r3/`):**

  | 파일 | bytes | sha256 | 내용 |
  |---|---:|---|---|
  | `am0.md` | 7904 | `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb` | AM0 정본. 사례 문서에 그대로 붙일 bytes(LF, CR 0, BOM 0, 끝 LF) |
  | `scope.md` | 24303 | `cf3acdb6547d8495f17b1083c2b921f302110d8c6e0070d055ccf434dd7d50b1` | 범위안 r3. r2에서 정확 치환으로 만들었다(+71/−68줄) |
  | `response.md` | — | — | R2-01~10 대응표 |
  | `report.md` | — | — | 이 파일 |

- r1·r2 파일과 `hand-wires.json`은 고치지 않았다.

## AM0(am0.md) 요점

- **제목:** `### D28-AM0(규범 개정, append 전용): 관측된 유형 지정 security_grants와 standalone G1U family 4개`
- **본문 8항:**
  1. 변형 key
  2. `security.grants_legacy` v1 손 wire 전문, 690 B, `33ae4fbb…`
  3. `security.consent.legacy` v1 손 wire 전문, 1047 B, `3510b4e7…`
  4. profile 4개(golden family, target, role 표)
  5. 비권위
  6. 공개 S1 영향
  7. formal X-G1U 대응표
  8. 해석과 근거의 한계
- **참조 방식:** 절·단락 이름과 commit+blob으로만 참조한다. 정규식으로 다음이 모두 0건임을 확인했다: C:NNN, `build/`, "§9", GR, 단독 T.
- **값 확인:** 각 wire의 길이와 sha256이 FP와 일치함을 단언한 뒤 썼다(r2 재검토 §2.2의 독립 재계산과 같은 값).
- **붙일 위치(`scope.md` §4):** `docs/testing/g09-migration-backup-cases.md`의 git blob(LF) 끝에 새로 만드는 `## G09a D28: …` 절의 첫 하위 절이다.
- **경계 확인 조건:** 1회 포함, 앞 `\n\n`, 뒤 `\n###` 또는 EOF, CRLF 작업 트리가 아닌 blob 기준. fb6c500 blob(`561f285b…`, 499271 B) 모의 append로 이 조건을 확인했다. 기존 문서에 `D28-AM0`·`G1U_TYPED8`은 0건이다.

## 확인 방법(이 세션 직접)

- `r2-review.md` 전문 확인
- 사례 문서 fb6c500 blob의 절 구조(§2.2·§10.2·D27 절 제목)와 끝 bytes 확인
- `git rev-parse fb6c500:src/recoryn/security/consent.py`(`6c4c7782…`)와 `_initialize` 확인
- U2 commit 3개의 파일 수와 D28 교집합 0 확인
- am0.md 생성 시 wire 길이·FP 단언, 금지 표기 정규식 검사, 모의 append
- r3 scope 생성 시 각 치환이 정확히 1회 일어남을 단언(GR-T·GR-U 전역 치환 제외)하고 단독 T 잔존 0 검사, word diff 검토

## 실행·규칙

- 시험·하위 에이전트·네트워크 실행은 0이다. python `-I`로 파일을 읽고 쓰기만 했고, git은 읽기만 했다.
- 쓰기는 `build/g09a-d28-g1u/r3/` 안에서만 했다. scope 생성 스크립트와 임시 입력은 scratchpad에 두었고 r3 안의 임시 파일은 지웠다.
- 공유 src/tests/docs, 배정표, Git, 메모리 쓰기는 0이다.

## root에게

1. `r3/am0.md` 한 파일의 비작성자 재확인을 배정해 달라(재검토 §5-2). 재확인 뒤 그 raw sha256(`57151167…`)으로 봉인한다.
2. 봉인 뒤 D28 문서 단위(p9 초안)는 `scope.md` §4의 경계 규칙으로 am0 bytes 포함을 확인해야 한다.
3. R2-09(읽기 순서)는 구현 plan에서 손 trace와 함께 봉인한다.
