ACCEPTABLE — CI-TIMING-01-PUBLISH-DOCS-R1. 시험·사례 문서 bytes가 r2 후보와 같고, 사례 문서는 부모 bytes 뒤에 §18만 덧붙였다. 실린 두 원문은 바이트 그대로이고, 머리말 hash 8개가 모두 실측과 같다. 메시지의 시험 주장은 모두 시험 코드와 맞고, 제품 변경 0이다. 서술 정밀도 S3 1건(원인 단정, 공개 전 정정 권장, 차단 아님). 비밀 검사 판단은 맞다(아래 §5).

# CI-TIMING-01 공개 문서 확인 R1(rcy-claude-pb, root r76)

- **역할:** 작성자는 p8이다. pB는 작성자도 아니고, 실린 두 검토(root R1, root r2 재검)의 검토자도 아니다. 최종 판정과 공개는 root가 한다(D06 예외).
- **방법:** Git 읽기와 bytes 대조만 했다. 시험 실행, Git 쓰기, 네트워크는 0이다.

| 항목 | 값 |
|---|---|
| 후보 | `a4fa4ef4150b9042…`, tree `cce47b11…`, branch `task/ci-timing-01-publish` |
| parent | G-P13b-a r2 `22b0eb5` |
| 조립기 | `build/ci-timing-01/publish/make_publish.py` |
| 판정 | `decisions-r2.json` `bba96c0a…`, `decisions-r3.json` `59bdee07…` |

## 1. 변경 파일과 r2 후보 bytes

| 파일(parent 대비) | commit blob sha256 | r2 후보 | 판정 |
|---|---|---|---|
| `M tests/integration/test_seal_mutex.py`(+257/−25 중 대부분) | `41b053082afc3e6a…` | `41b05308…` | 같음 |
| `M docs/testing/g15-seal-mutex-cases.md`(+78) | `99992705cbedc104…` | `99992705…` | 같음 |
| `A docs/reviews/ci-timing-01-review.md`(+287) | `8bea68321130c8e9…` | 조립기 출력 `publish/candidate/…`와 같음 | — |

- 제품 파일 변경은 0이다(3파일 모두 tests·docs).

## 2. 사례 문서: 부모 bytes 뒤 §18만

- parent `22b0eb5`의 문서는 118,709 B이고, commit 문서(126,224 B)가 그것으로 **시작한다**(접두 일치).
- 덧붙인 부분의 첫 줄은 `## 18. CI-TIMING-01: sealer 보유 판정을 귀속 보유로(기준 main `8e4e533`)`이고, 그 안의 `##` 제목은 이것 하나다.
- CR 0, 끝 줄바꿈 있음.

## 3. 검토 문서 머리말과 두 원문

| 대조 | 결과 |
|---|---|
| R1 원문(`## 검토 R1 원문` 뒤 ~ `## r2 재검 원문` 앞) = `build/ci-timing-01/review-root-r1/report.md` | **바이트 동일**, raw SHA256 `f9b14097e99368b0…`(decisions-r2 input과 같음) |
| r2 재검 원문(`## r2 재검 원문` 뒤 ~ 끝) = `build/ci-timing-01/r2-recheck-root/report.md` | **바이트 동일**, raw SHA256 `7607782a9a88db93…`(decisions-r3 input과 같음) |
| 머리말 hash 8개 | 모두 실측과 같다: R1 `f9b14097…`, r2 재검 `7607782a…`, 작성자 보고 `743d1c3f…`·`10ad7f64…`, decisions-r2 `bba96c0a…`, decisions-r3 `59bdee07…`, 공개 시험 `41b05308…`, 공개 사례 문서 `99992705…` |
| 머리말 사실 | R1: 기준 8e4e533(원문 10행), 첫 줄 "ACCEPTABLE … S3 5". r2 재검: 기준 8a11ecf(원문 13행), 첫 줄 "RECHECK_PASS … S3 1". CIT01R2-01과 O1(0.4518초)의 CI-TIMING-02 이관은 decisions-r3와 같다. "사례 문서는 HEAD bytes 뒤에 §18만"은 §2와 같다 |
| CR | 0 |

## 4. commit 메시지와 시험 사실

| 메시지 주장 | 시험(`a4fa4ef:tests/integration/test_seal_mutex.py`) | 판정 |
|---|---|---|
| 상한 0.5초 유지 | `HOLD_LIMIT_SECONDS = 0.5`(parent 309행과 같은 값, commit 453행) | 맞음 |
| 보유 − 그 안의 SQLite 호출로 판정 | `attributable_seconds = elapsed - sqlite_seconds`, `longest_attributable("recoryn-sealer-") < HOLD_LIMIT_SECONDS`(985행) | 맞음 |
| sealer가 root를 쥔 채 chunk sync·verify를 하지 않는 구조 판정 | `SEALER_LOCKED = ("sealer_locked_sync", "sealer_locked_verify")`, `structure_counts` 전부 0 단언 | 맞음 |
| 계측 배선 확인 | `sealer_unlocked_sync`·`_verify` 수 ≥ seal 수 | 맞음 |
| 보유별 CPU 상한 | `longest_cpu("recoryn-sealer-") < HOLD_LIMIT_SECONDS`(986행) | 맞음 |
| 0.7초 commit 주입 양성 대조 | LAT `G15-LATQ-seal0-commit700ms`(876행). 가장 긴 sealer 보유의 SQLite 시간·벽시계 ≥ 0.65초 단언(decisions-r3가 하한 0.65 수용) | 맞음 |
| 벽시계·SQLite·CPU·writer 대기 기록 | `G15-LAT-MEASURE` 출력에 sealer 보유·CPU·`writer_root_wait_p99_s`·긴 보유 진단 | 맞음 |
| 제품 변경 0 | §1 | 맞음 |
| "a slow SQLite commit on CI runners (0.52, 0.82 and 3.61 s) failed them" | 아래 S3 | 정밀도 |

- trailer: `%(trailers)` 비어 있음, 메시지에 Co-authored·Signed-off·Generated with·Claude·Anthropic 0(메시지 14줄, 조립기 `message.txt`와 같음)

### CITPUB-PB-01 · S3 — 메시지와 머리말이 CI 실패의 원인을 단정한다

- **현재:**
  - 메시지: "so a slow SQLite commit on CI runners (0.52, 0.82 and 3.61 s) failed them"
  - 검토 문서 머리말: "CI runner에서 lock 안 SQLite commit이 길어지면(0.52·0.82·3.61초) G15 회귀가 없어도 실패했다"
- **사실과 판정:**
  - 0.52·0.82·3.61초는 sealer의 **벽시계 보유**다.
  - 그 원인이 lock 안 commit이라는 것은 "가장 유력하지만 성분별로 측정하지 않았다"이다(공개 사례 문서 §18 1319행, 시험 주석 206-207행 "the most likely cause, not yet measured by component").
  - decisions-r2 CIT01R-01이 이 문구("commit most likely, not measured by component")로 고치게 했다.
- **제안(뜻이 같은 짧은 문장):**
  - 메시지: "so sealer holds of 0.52, 0.82 and 3.61 s on CI runners, most likely a slow in-lock SQLite commit, failed them although …"
  - 머리말: "CI runner에서 sealer 보유가 0.52·0.82·3.61초로 길어져(가장 유력한 원인은 lock 안 SQLite commit, 성분별 미측정) G15 회귀가 없어도 실패했다"
- 시험·사례 문서 bytes는 바꿀 필요가 없다(메시지와 조립기 머리말 문자열만).

## 5. 비밀 검사 판단(root 질문)

**맞다.** 이번 hit는 부모 부분에 이미 있던 같은 bytes이고, 새 비밀이 아니다.
- hit offset 115,159는 부모 문서 길이(118,709) 안이다.
- 문자열 `recoryn-g15-slowdisk-a389…`은 부모와 commit에 각 1회 있고, 덧붙인 §18에는 0회다.
- 이 문자열은 319a05f(G-P15b)에서 들어왔다. TEMP 폴더 이름의 "slowdi**sk-**"+hex가 openai_key 패턴에 걸린 거짓 양성이다.

다만 "부모 blob에 이미 있던 같은 bytes"는 **위치가 아니라 일치 문자열의 출현 수**로 비교하기를 권한다(같은 문자열의 새 복사본이 생기면 출현 수가 늘므로 막히게). 지금 구현 방식은 보지 않았다.

## 6. 미검증

- 시험은 실행하지 않았다(배정 범위). remote 상태는 `publish-spec-result.json`의 `PUSHED_VERIFIED` 기록만 봤다.
- 비밀 검사 도구의 수정 코드와 root 자체 시험은 보지 않았다.
- 쓰기는 이 파일과 C: TEMP 임시 파일 2개(지움)뿐이다.
