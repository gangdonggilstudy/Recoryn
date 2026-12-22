DRAFT_READY

# G04-F3-HOLD-U2-DOCS-R4B 작성 보고

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: root r9(`build/d06-onboarding/assign-r9-p9-sent.jsonl` `d49428dc…`)
- 자기 최종 승인은 하지 않았다. 같은 모델 사이의 작업이며 인간 전문가 검토를 대체하지 않는다(D06 예외).

## 1. 결과

U2 문서 commit의 배정표 후보에 5행을 더하고 기존 1행의 상태 칸을 바꿨다. 입력은 r4 후보 `r4-d06/candidate/assignments.md`(`620de366…`)이고, r4 폴더는 읽기만 했다.

| 행 | 상태 토큰 | 남은 자리표시 |
| --- | --- | --- |
| PRIV-QTIMER-S3-PUBLISH(새) | PUBLISH_CANDIDATE_CI_PENDING | `[CI 결과 대기]`, `[공개 대기]` |
| TEST-UI-RECEIPT-02(새) | REVIEW_ACCEPTABLE_PUBLISH_PENDING | `[검토 대기]`(RCP2-R-01 정정 재확인), `[공개 대기]` |
| GS-P01-OBS1-FIX(새) | REVIEW_READY_HEAVY_PENDING | `[HEAVY 결과 대기]`, `[검토 대기]`, `[공개 대기]` |
| G09a-D28-G1U(새) | SCOPE_ADOPTED_AM0_SEAL_PENDING_IMPL_IN_PROGRESS | `[검토 대기]` 2, `[봉인 대기]`, `[구현 결과 대기]`, `[공개 대기]` |
| GS-P01(새) | CONTRACT_R2_DRAFT_REVIEW_PENDING | `[검토 대기]`, `[판정 대기]`, `[공개 대기]` |
| PRIV-QTIMER-S3(기존, 상태 칸만) | OPEN_S3_OBSERVATION → FIX_PUBLISH_CANDIDATE | 관측 원문은 유지하고 진단·공개 후보를 덧붙였다 |

- 위치: 새 5행은 `TEST-G16S-AUDIT-01` 행 바로 뒤(후보 50~54행)에 있다.
- 숫자·hash·ID는 모두 원 기록에서 옮겼다. 행별 근거는 `rows-sources.md` §1에 있다.

## 2. root가 확인할 것(배정 문구와 원 기록의 차이, 원 기록을 따름)

1. **GS-P01-OBS1-FIX 진행 상태가 다르다.**
   - 배정 문구는 "작성 p8 진행 중"이다.
   - `build/gs-p01-obs1-fix/report.md`(`48f9a320`)는 이미 REVIEW_READY이고, HEAVY 요청과 비작성자 검토만 남아 있다.
2. **OBS-1 재현 report의 hash가 판정 뒤 바뀌었다.**
   - 판정 입력은 `0e8b8803`이다.
   - 현재 파일은 `34b3802c`다. 판정 뒤 03:38 KST에 사본 삭제 문구가 들어갔다.
   - 행에는 둘 다 적었다. 내 GS-P01 계약 r2도 판정 입력 hash(`0e8b8803`)를 인용한다.
3. **G1U 범위 판이 다르다.**
   - 배정 문구는 "범위 r2"다.
   - r3(AM0 단독 파일 `am0.md` `57151167`, DRAFT_READY)가 이미 있어 함께 적었다.
4. **G1U 역할 배치가 다르다.**
   - 판정의 역할은 pA 구현·pB 검토였다.
   - r8c 배정은 pB 작성·pA 제품 검토다.
   - 행은 r8c를 따랐고 교대 사실을 적었다.
5. **기존 PRIV-QTIMER-S3 행의 상태 칸 갱신은 선택 사항이다.**
   - r4의 상태 칸 갱신 선례(3행)를 따랐다.
   - 필요 없으면 생성기에서 그 단계만 빼면 된다.

범위 밖 관찰도 하나 있다. GS-P01 r1과 평가가 인용한 재감사 report `414ae1d9`의 현재 hash는 `294974ee`다(`rows-sources.md` §3).

## 3. 검증

- **생성기 `work/make_r4b.py` assert**
  - 입력 r4 후보의 hash, CR 0, BOM 0
  - 새 ID 5개가 입력에 없음, 새 행마다 7 조각(5열)
  - 기존 상태 칸이 원문과 정확히 같을 때만 치환
  - 역변환하면 r4 후보와 같음
  - 줄 수 +5
  - 결과는 `work/proof-r4b.json`에 있다.
- **정적 점검**
  - 배정표 첫 표(37~510행) 열 불일치 0(r4는 37~505행 0)
  - 새 행의 backtick 짝이 맞음, 링크 0
  - 산출 파일 CR 0
  - r4 자리표시 `[R16 결과 대기]`·`[r8 판정 대기]` 개수 불변
- **실행:** 생성기와 hash·점검 스크립트뿐이다. 시험·빌드·변이는 0이다.
- **읽기 전용 Git:** `git show --stat 4d7b297`, `git rev-parse main origin/main`(둘 다 `fb6c500`)만 썼다.
- **하위 에이전트:** 쓰지 않았다(커밋 여유 6.6 GB 확인, 일이 가벼워 직접 처리).
- **쓰기 범위:** `build/g04-f3-hold-u2-docs/r4b-d06/` 밖은 0이다. Git 쓰기와 자동 메모리 쓰기는 0이다.
- **`git status --short`:** 시작 때와 같다(다른 세션의 미추적 4파일만 있음).
- **원문 재확인 없음:** 행 문장은 원 기록과 이 세션이 대조했다. 하위 에이전트나 비작성자의 사실 대조는 받지 않았다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `candidate/assignments.md` | 385960 | `07e6a2d830e866bf05d9e01cfbca9ae9a8213b00a147926f58af52aa8609349e` |
| `rows-sources.md` | 9505 | `7de7cd50268a2ec12860a3395e949527b3978c2e60710ceb6dfa25d82f9a3644` |
| `work/rows-r4b.txt` | 6729 | `35851afc557acc481bbbe5c62aa94c2ad9a6a22a0b8981aefec52a837cc00da7` |
| `work/make_r4b.py` | 4536 | `a085c78e6cfc583c0ac7d02b6229d7b1a5c6e1f4d0aa08f86a0242db220838bf` |
| `work/proof-r4b.json` | 2077 | `12049bda7ccd8a0e2c4e3a26910970d35bfddc2c1e61b5969e7c99f459e7efaa` |
