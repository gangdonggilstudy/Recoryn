**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 0.**
- 공개 후보 9e059d8은 70e77ee 대비 정확히 5파일만 바꾼다.
- CODEC 4 blob은 게이트 commit d2c4f078과 같고, `impl/candidate-manifest.json`(bytes·LF sha256)과도 일치한다.
- 리뷰 문서에 실린 진단과 검토 R1 원문은 원 파일과 바이트가 같고, raw SHA도 일치한다.
- 머리말 서술은 진단·판정·구현 보고·pA R1과 맞는다.
- commit 메시지는 사실과 맞고 trailer는 0이다.

TEST-CODEC-ORDER-S3-PUBLISH-DOCS-R1 검토다(root 대기 입력, GS-P01a 공개 문서 다음).
- **역할 한계:** 검토자 rcy-claude-pb는 이 단위의 **구현 작성자**다. 그래서 root 배정대로 코드는 판정하지 않고, root가 쓴 공개 머리말·원문 수록·blob·commit만 본다. 코드 판정은 pA R1(ACCEPTABLE)이 했다.
- **자기 대조 부분:** 머리말 가운데 내 구현 보고에서 온 수치(18 PASS, 37 PASS, 줄 수 3988, 4 hash)는 작성자 자신의 대조다. 독립 근거는 pA R1의 같은 수치(1·2·5항, 16행)다.
- 같은 모델 사이의 검토(D06 예외)이며, 단독 최종 승인이 아니다.
- **방법:** 읽기와 git 읽기(`cat-file`·`show`·`diff`·`ls-tree`·`rev-parse`·`interpret-trailers --parse`)만 했다. 시험은 실행하지 않았고 하위 에이전트도 쓰지 않았다.

## 1. 대상

| 항목 | 값 |
|---|---|
| commit | `9e059d82c3be54ba85c44a0bf389a4a1a1f107ed`(= `task/test-codec-order-s3-publish`), tree `e4687331…` |
| parent | `70e77eefdd48…`(GS-P01a 공개 후보) |
| 머리 | author·committer `gangdonggil`. gpgsig 등 추가 header는 0이다 |
| 게이트 commit | `d2c4f078f08a…`(parent `b1ad8f3`, "wip: … exact tree for CI") |
| root 공개 기록 | `publish/publish-spec-result.json`(files 5, secret_hits [], PUSHED_VERIFIED) |

## 2. (3) 변경 범위: 70e77ee 대비

`git diff --name-status 70e77ee 9e059d8`의 결과는 정확히 5개다. 모두 mode 100644다.

| 상태 | 파일 | blob |
|---|---|---|
| A | `docs/reviews/test-codec-order-s3-review.md` | `f5206f5d…`(sha256 `000184c4…`, CR 0, `publish/candidate`와 같음) |
| M | `src/recoryn/schema.py` | `7fe10ad9…` |
| M | `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | `9d69766a…` |
| A | `tests/integration/test_management_codec_no_io.py` | `b52c5aa8…` |
| M | `tests/unit/test_schema_catalog.py` | `9d1d71d0…` |

수정된 세 파일의 parent 쪽 blob은 b1ad8f3·9b7ad0a·70e77ee에서 모두 같다(schema `137b7a67…`, fixture `a2bbd40c…`, catalog `47aa51f8…`). 그래서 공개 diff는 게이트(b1ad8f3 → d2c4f078) diff와 같다.

## 3. (2) CODEC 4 blob = 게이트 d2c4f078 = manifest

| 파일 | 9e059d8 blob = d2c4f078 blob | bytes / LF sha256 | manifest 일치 |
|---|---|---|---|
| schema.py | 같음 | 148323 / `5b3696bd…` | 예 |
| fixture | 같음 | 183259 / `ea7d7d14…` | 예 |
| test_management_codec_no_io.py | 같음 | 11134 / `2ca7e0bf…` | 예 |
| test_schema_catalog.py | 같음 | 4399641 / `4c108117…` | 예 |

- 네 파일 모두 CR이 0이다. `impl/candidate/`의 파일과도 같다.
- 머리말의 "작성자 증거" 4 hash(전체 64자리)도 manifest와 같다.

## 4. (1) 리뷰 문서: 원문 바이트와 머리말 서술

### 4.1 원문 바이트

리뷰 문서(21546 B)는 정확히 다음과 같이 나뉜다. 남는 바이트는 0이다.
- 머리말(끝이 `## 진단 원문\n\n`)
- 진단 원 파일 전체
- `\n## 검토 R1 원문\n\n`
- 검토 R1 원 파일 전체

| 원 파일 | raw sha256(현재 파일) | 머리말 기재 | 문서 안 등장 |
|---|---|---|---|
| `report.md`(진단, 8757 B) | `2bb62794…b488` | 같음 | 1회, 바이트 일치 |
| `review-pa-r1/report.md`(9501 B) | `21659dbd…47a4` | 같음 | 1회, 바이트 일치 |
| `impl/report.md` | `f2e2287d…e038e28` | 같음 | (hash만) |
| `decision-r1.json` | `fe456cfb…26b48` | 같음 | (hash만) |

### 4.2 머리말 서술 대조

| 머리말 서술 | 근거 | 결과 |
|---|---|---|
| 933행 길이 검사의 첫 `utf-16-le` codec 조회가 PySide6 `__feature_import__` hook 아래에서 무I/O guard 안의 import I/O를 일으킴. 수집 순서에 따라 36 node 실패(U2OBS17) | 진단 1~11행(36 FAIL = schema_catalog 13 + wire_api 23, r14 36 failed / 1 passed) | 맞음 |
| 제품 앱도 첫 호출에서 같은 I/O를 하므로 안 b 기각, 안 a2 채택. 심각도 S3 | `decision-r1.json` verdict·severity | 맞음 |
| schema.py 933행 한 줄 제자리 교체, 줄 수 3988 유지, D18 좌표 불변 | 공개 blob 줄 수 3988(parent도 3988), 구현 보고 20행, pA R1 2항 | 맞음 |
| fixture source hash를 G1U 최종본 위에서 다시 결속 | 판정 order("prior SHA = G1U final"), manifest `_rebinding`(prior_source `da01c7a7…`), pA R1 §3 | 맞음 |
| catalog 시험 loader에 G1U 복원 고리 1개 추가 | 구현 보고 1행, pA R1 §3 | 맞음 |
| 새 subprocess 시험(PySide6 hook·합성 hook, 길이 경계), LF·CRLF 각 18 PASS | 구현 보고 1행, pA R1 4항 | 맞음 |
| 진단 BASE 36 FAIL, 후보 같은 순서 37 PASS | 구현 보고 54행(O03 37/37), pA R1 5항(BASE 36 FAIL → 후보 37 PASS) | 맞음 |
| 진단은 root 하위 에이전트, 구현은 pb, 비작성자 검토는 pA. 진단은 하네스가 .md 쓰기를 막아 root가 저장 | 진단 9·10행, pA R1 머리 | 맞음 |
| "오케스트레이터는 본문을 고치지 않았다" | 하위 에이전트 원 출력이 따로 보존돼 있지 않아 독립 확인 불가 | 확인 불가(관찰 O-3) |
| 검토 R1: ACCEPTABLE, S0~S3 모두 0, 의미 동치·좌표 불변·rebinding·판별력(변이 6/6 KILLED)·순서 재현 해소 직접 확인 | pA R1 첫 줄과 1~5항, §4 표(MV1~MV5·MV7 KILLED) | 맞음 |

## 5. (4) commit 메시지

- **원문:** 제목 1줄과 본문 2문단이다. `publish/message.txt`와 바이트가 같다(`cmp`).
- **trailer:** `git interpret-trailers --parse` 결과 0줄이다. `Co-authored-by`·`Signed-off-by`, 생성·서명 문구, 모델·도구 이름도 0이다(대소문자 무시 grep).
- **형식:** 72자를 넘는 줄은 0이다. 끝은 `.\n`이다.
- **사실 대조:**
  - 제목 "keep the management codec free of file I/O": 맞다.
  - 본문 1문단: 첫 length check의 utf-16-le 조회, PySide6 hook 아래 guard 안 import I/O, 수집 순서 의존 36 실패, 앱 첫 호출의 같은 I/O. 진단·판정과 맞다.
  - 본문 2문단: codec 없는 제자리 계산, 줄 수·좌표 유지, G1U 위 rebinding, loader 확장, PySide6·합성 hook subprocess 행과 길이 경계 행, 리뷰 문서 기록. 공개 파일과 맞다.

## 6. 발견

없다.

## 7. 관찰(발견으로 세지 않음)

- **O-1, 결합 tree:** 게이트 d2c4f078과 공개 9e059d8의 tree는 8파일이 다르다.
  - 리뷰 문서
  - GS-P01a 5파일(privacy.py, tests/ui 2개, 문서 2개)
  - OBS1 문서 2개(b1ad8f3과 9b7ad0a의 차이)
  - CODEC 4파일과 그 import 경로는 겹치지 않는다. root가 알려 준 d2c4f078 원격 CI의 G15-LAT2 지연 FAIL(3.11, `test_seal_mutex.py`)은 CODEC 파일과 무관한 시간 의존 실패로 보인다. 다만 결합 tree 판정은 root의 새 후보 CI가 한다. 머리말은 CI 결과를 주장하지 않으므로 서술 불일치는 없다.
- **O-2, HEAVY:** 구현 보고가 요청한 HEAVY(세 모듈 B 1112, 정확 tree, r06형 순서)의 결과는 머리말에 없다. 머리말이 이를 주장하지 않으므로 불일치는 아니다. 처리 여부는 root 기록으로 확인한다.
- **O-3, "본문을 고치지 않았다":** root의 진술이다. 진단 하위 에이전트의 원 출력이 별도로 보존돼 있지 않아 바이트로 확인할 수 없다. 진단 파일 9·10행이 root 저장 경위를 적고 있다.
- **O-4, 문서 구조:** 실린 원문 안의 H1(`# TEST-CODEC-ORDER-S3 (U2OBS17) 진단 보고` 등) 때문에 `##` 아래에 H1이 오는 heading 역전이 생긴다. 바이트 보존을 택한 결과이며 GS-P01a 공개 문서와 같은 형식이다.

## 8. 쓰기 범위

- 이 파일(`build/test-codec-order-s3/publish/docs-review-pb-r1.md`) 하나만 썼다.
- C: TEMP에 임시 사본 2개(`pb-codec-review.md`, `pb-codec-msg.txt`)를 만들었고, 끝난 뒤 지웠다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
