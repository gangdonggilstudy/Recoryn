ACCEPTABLE — GS-P03b-PUBLISH-DOCS-R1. (a)~(d) 모두 사실과 맞다. 원문 2건 바이트 일치, raw SHA 7건 일치, 시험·사례 문서 blob = r2 후보, 변경 4파일·제품 0, trailer 0. 서술 정밀도 S3 2건(공개 전 정정 권장, 차단 아님)

# GS-P03b 공개 문서 확인 R1(rcy-claude-p8)

- **역할:** 확인자는 rcy-claude-p8(w5:p8)이다. 이 단위(작성 p9)의 작성자도 검토자(R1·R2, root 하위 에이전트)도 아니다. 같은 모델 사이의 확인이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다. 최종 판정과 공개는 root가 한다.
- **방법:** Git 읽기 명령과 파일 bytes 대조만 했다. 시험은 실행하지 않았다(배정대로).
- **쓰기:** 이 파일 하나와 scratchpad 임시 파일만 썼고, 임시 파일은 지웠다.
- **대상:** commit `d445efa86a0b34af7b40741fb79b944efdb6ca1d`(branch `task/gs-p03b-publish`)
  - parent `dbff6b44263122ac81375e1c7e83154fba619f8d`
  - tree `3da5baef…`
  - author·committer `gangdonggil`

## (a) 머리말 서술과 원문 bytes

**실린 원문(raw bytes 대조):**

| 원문 | 원 파일 raw SHA256(실측) | 머리말 표기 | 문서 안 위치 |
|---|---|---|---|
| R1 | `23581bde888ec34b05867a4121f24711170805bcb52bc0bf5a3a9bda662d5a16` | 같음 | `## 검토 R1 원문\n\n` 바로 뒤 byte 3524부터 8,716 B가 원 파일과 **바이트 동일**하고, 그 뒤가 `\n## 검토 R2 원문`이다 |
| R2 | `a1fcc78db11440c9d2707af866759cac62a1daaf7776b63dc83d1a49e7859f89` | 같음 | `## 검토 R2 원문\n\n` 바로 뒤 byte 12262부터 6,588 B가 원 파일과 **바이트 동일**하고, 문서 끝(18,850 B)이 원문 끝과 같다 |

- 두 원 파일은 CR 0(LF)이다. 머리말이 원문 본문을 고친 곳은 없다.

**머리말의 나머지 raw SHA256 5건(실측, 모두 일치):**
- `build/gs-p03-contract/r4/contract.md` `3702cc7c…`
- `build/gs-p03-contract/decisions-r5.json` `ec2496a9…`
- `build/gs-p03b/decisions-r1.json` `c61cad2c…`
- `build/gs-p03b/report.md` `5cda4b48…`
- `build/gs-p03b/r2/report.md` `6f30af9a…`

**서술 대조:**

| 머리말 서술 | 근거 | 판정 |
|---|---|---|
| R1 ACCEPTABLE, S3 5건(stderr 점검, 폴더 생성 0, 미디어 불변, 파일 수, marker) | R1 첫 줄 `ACCEPTABLE — OPEN … S3 5`, 발견 GP03B-R1-01~05 제목 | 맞음 |
| R2 ACCEPTABLE, 남은 발견 0. 강화 단언이 mkdir-first 변이와 stderr 누출 probe를 잡는다 | R2 첫 줄 `S3 0 (R1-01~05 5/5 CLOSED, 새 발견 0)`, §1의 MB-05m(r2 KILLED·r1 SURVIVED)과 stderr probe 2종(RE 5행 FAIL) | 맞음 |
| 두 검토는 rcy-claude04의 하위 에이전트가 했고, .md 쓰기가 막혀 root가 증거 hash를 대조한 뒤 원 파일에 저장했다 | R1·R2 "root 저장 메모"와 검토자 항목 | 맞음 |
| 작성자는 p9이고, 계약은 pb(r1)·p9(r2~r4)가 썼다 | 계약 r4 머리 작성자 목록(r1 pB, r2·r3·r4 p9) | 맞음 |
| CR 5 / CE 41(명령 8 × 오류 5 + KBI) / RE 6, e2e 49 · ui 3 | 사례 문서 §3 분모 표(CR e2e 3·ui 2, CE 41, RE e2e 5·ui 1, 합계 52) | 맞음 |
| CE는 키 집합·`code`·`error`·`message`를 손 표와 대조하고 canary·Traceback 0을 본다 | e2e 시험 175-177행(`expected_keys`, `payload["message"] == MESSAGE`), 사례 문서 C-B2 | 맞음 |
| CR은 HOME·USERPROFILE을 patch하고 홈 생성 0을 단언한다 | 사례 문서 §4 CR("홈 아래 생성은 0") | 맞음 |
| RE: `export.json`을 뺀 sha256 사상 + `export.json` parse, 미디어 불변, 빈 디렉터리, UNC(경로 접근·폴더 생성 0), junction 거부 | 사례 문서 C-B4·C-B5, §4 RE(RE-04 spy `touched == []`) | 맞음 |
| 두 시험 파일은 import 순서 때문에 같은 commit으로 공개한다 | R1 N1, decisions-r1 `publish: both test files in one commit` | 맞음 |
| G-P09b 착수 전에 공개한다(decisions-r5) | decisions-r5 `unit_b: … must be published before G-P09b starts` | 맞음 |
| 작성자 결과: HEAD e76cf56 LF·CRLF 52/52, 필수 변이 MB-01·02·04·05·07 KILLED | r1 보고 33행(5/5 KILLED), r2 보고 첫 줄·33행(MB-04·05·07, 같은 bytes에서 MB-01·02) | 맞음 |
| 다음 단위 G-P09b·G-P10·GS-P03c | 계약 r4 34-37행·126행 | 맞음 |
| **"변경 파일은 3개다"** | 이 commit의 변경은 4파일이다(이 검토 문서 포함). 3은 단위 자체의 파일 수다(사례 문서 11행과 같은 표현) | **S3-1(아래)** |

## (b) 시험·사례 문서 blob = r2 후보

| 파일 | commit blob raw SHA256 | `build/gs-p03b/r2/candidate/` | 일치 |
|---|---|---|---|
| `tests/e2e/test_gsp03b_cli_output.py` | `db8cfbf191e271f0…` | `db8cfbf191e271f0…` | 같음 |
| `tests/ui/test_gsp03b_output_ui.py` | `6f6c3d4e6676cc67…` | `6f6c3d4e6676cc67…` | 같음 |
| `docs/testing/gs-p03b-cli-output-cases.md` | `4e26d8bdd365bcb0…` | `4e26d8bdd365bcb0…` | 같음 |

- 세 hash는 머리말의 "공개 파일(이 commit, LF SHA256)"과도 같다.
- 네 blob 모두 CR 0이고 끝에 줄바꿈이 있다.
- 리뷰 문서 blob은 `77ce8538…`(18,850 B)다.

## (c) parent 대비 변경

- `git diff --name-status d445efa^ d445efa`의 결과는 `A` 4건뿐이다(4 files changed, 827 insertions).
  - `docs/reviews/gs-p03b-cli-output-review.md`
  - `docs/testing/gs-p03b-cli-output-cases.md`
  - `tests/e2e/test_gsp03b_cli_output.py`
  - `tests/ui/test_gsp03b_output_ui.py`
- `src/`·`packaging/`·`scripts/` 변경은 0이다. 수정·삭제·rename은 없다.
- 네 경로는 e76cf56 tree에 없던 새 파일이다.
- **parent 확인:** `dbff6b4`(`task/g-p12c-publish`)의 계보는 e76cf56 → c5055bd(X1) → 8e4e533(GS-P01b) → dbff6b4(G-P12c)다.
  - dbff6b4의 content.py `3cd3ef3e…`, G-P12c 시험 `4845e885…`, g12 문서 `ef66b933…`, main.py `89feac97…`는 G-P12c r2·r2b 후보와 같다.
  - 지금 로컬 `main`·`origin/main`은 `e76cf56`이라 dbff6b4는 main에 아직 없다. 이 commit은 G-P12c 공개 branch 위에 쌓인 것이므로 공개 순서상 dbff6b4가 먼저 나가야 한다(관찰).

## (d) commit 메시지

- **trailer:** `git log --format=%(trailers)`가 빈 줄 하나다. `git interpret-trailers --parse`도 0줄이다. `Co-authored-by`·`Signed-off-by`·"Generated with"·Claude·Anthropic 문구는 0이다. CR은 0이다.
- **원본 일치:** 메시지 본문은 `build/gs-p03b/publish/message.txt`와 같다. 끝 줄바꿈 1개만 다르다(git 기록 관례).
- **사실 대조:**

  | 메시지 서술 | 판정 |
  |---|---|
  | "pin the current CLI output contract … reader-lifetime, export-format and catch-all units" | 맞음(G-P09b·G-P10·GS-P03c) |
  | "default library root for the CLI and the GUI" | 맞음(CR) |
  | "closed error payload of eight commands for five error kinds and keyboard interrupt" | 맞음(CE 41) |
  | "two targets give the same files apart from export.json, the original media stays unchanged" | 맞음(RE-01·02) |
  | "No product code changes", "Add 52 rows", 사례·검토 문서 경로 | 맞음 |
  | **"an existing empty directory, UNC targets and junctions outside the library are refused before any path access"** | **S3-2(아래)** |

## 발견(서술 정밀도, 둘 다 S3, 공개 차단 아님)

### S3-1 머리말 "변경 파일은 3개다"

- **현상:** 이 commit은 4파일을 더한다. 머리말은 이어서 시험 2개와 사례 문서를 3개로 셀 뿐, 이 검토 문서가 함께 실린다는 말이 없다.
- **제안:** "단위의 변경 파일은 3개다(… ). 이 검토 문서는 공개용으로 함께 싣는다."처럼 고친다.

### S3-2 commit 메시지 "refused before any path access"

- **현상:** 이 구절이 빈 디렉터리·UNC·junction 세 가지 모두에 걸린다. 그러나 "경로 접근 전 거부"(stat·생성 0)를 단언하는 것은 UNC 행 RE-04뿐이다(spy `touched == []`).
  - RE-06(미리 있는 빈 디렉터리)은 대상이 이미 있는지를 봐야 거부할 수 있다.
  - RE-05(junction 조상)는 조상 링크·재분석 검사(`cli.py:196-204`, MB-07)로 거부한다.
  - 두 행 모두 경로를 읽은 뒤 거부한다. 사례 문서와 머리말도 "UNC 거부(경로 접근·폴더 생성 0)"처럼 UNC에만 이 성질을 붙인다.
- **제안:** "an existing empty directory and junctions outside the library are refused, and UNC targets are refused before any path access"처럼 나눈다.

## 미검증

- 시험은 실행하지 않았다(배정 범위). 52행 결과는 작성자·R2 기록을 읽은 것이다.
- remote branch와 push 상태는 확인하지 않았다(Git 쓰기·네트워크 0).
