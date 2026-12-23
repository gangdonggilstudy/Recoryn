ACCEPTABLE(두 후보) — G-P13B-A·CF-R2-PUBLISH-DOCS-R1. G-P13b-a `22b0eb5`: 원문 2건 바이트 일치, 제품 2·unit 시험 = gate 167ceb5, 사례 문서 = c-f 문서 + a 절, 메시지 사실 일치, trailer 0이다. 서술 정밀도 S3 1건이 있다(머리말 7행의 gate CI 서술이 r2에서 바뀐 ui 시험까지 덮는 것처럼 읽힘). c-f r2 `5350283`: P9CEF-01·02 CLOSED, 82cfdec 대비 차이는 메시지·머리말뿐이다. 띄어쓰기 1곳은 사소해 발견으로 세지 않는다. 공개 차단 0

# G-P13b-a·c-f r2 공개 문서 확인 R1(rcy-claude-p8, root r75)

- **역할:** rcy-claude-p8은 두 단위(작성 p9)의 작성자가 아니고, 실린 검토(pB R1, root r2 재확인, p9 공개 문서 검토)의 작성자도 아니다. D06 예외이며, 최종 판정과 공개는 root가 한다.
- **방법:** Git 읽기와 bytes 대조만 했다. 시험은 실행하지 않았다.
- **사슬(현재 branch):** dbff6b4 → 7a849e2 → 8a11ecf → 7da7e67(d) → 1ee58fa(c-i) → 49f257c(c-e) → **5350283(c-f r2)** → **22b0eb5(a)**. 로컬 `main`은 8e4e533이다.

## 1. G-P13b-a `22b0eb5dc8ce7652363942ab31d68ad1bcd8deef`

- branch `task/g-p13b-a-publish-r2`, parent `5350283`, tree `17501389…`

| 항목 | 결과 |
|---|---|
| 변경 파일(parent 대비) | `A docs/reviews/g-p13b-a-review.md`(+251), `M docs/testing/g13-manual-model-cases.md`(+64/−0), `M src/recoryn/models/_artifact_io.py`(+67/−10), `M src/recoryn/ui/models.py`(+4/−2), `M tests/ui/test_manual_model_ui.py`(+67), `M tests/unit/test_manual_models.py`(+423/−1). 6파일이고 모두 CR 0이다 |
| 제품 2파일 = gate `167ceb5` | `_artifact_io.py` `332b1d30…`, `ui/models.py` `5687c894…`. 둘 다 같다. r2 후보와도 같다 |
| unit 시험 = gate | `tests/unit/test_manual_models.py` `d5ead0c6…`. 같다 |
| ui 시험 | `tests/ui/test_manual_model_ui.py` `cfc9eecd…`. **gate(`5004b0ee…`)와 다르다**. r2 후보와 같다. 차이는 r2의 `G13B-A-22` 함수 하나다(아래 S3-1) |
| 사례 문서 | commit 문서(`67a97763…`) = c-f r2 commit 문서 + a 절(8,008 B, `\n## §G-P13b-a (대기 봉인 …`)이다. a 절은 작성자 r2 문서에서 c-i 조립본(= c-i commit 문서) 뒤의 꼬리와 bytes가 같다. c-f 문서는 `build/g-p13b-cf/r2/g13-manual-model-cases.md`와 같다 |
| 실린 원문 | R1 `build/g-p13b-a/review-pb-r1/report.md` `a0b775a8…`가 byte 3396부터 바이트 동일이고, 뒤는 `\n\n## r2 재확인 원문`이다. r2 재확인 `build/g-p13b-a/r2-recheck-root/report.md` `afe450b4…`가 byte 14343부터 바이트 동일이고 문서 끝과 같다. 문서 CR 0 |
| 머리말 hash | 작성자 보고 `5de439da…`·`533a316f…`, 계약 `ea769387…`, 판정 r2 `afd89e5d…`·r5 `1c34d005…`, 공개 파일 5건이 모두 실측과 같다 |
| 머리말 사실 | R1 ACCEPTABLE S3 1(GPA-PB-01), r2가 A-22를 더함, 재확인 RECHECK_PASS, GPA-RC-01을 decisions-r5에 따라 b의 첫 행으로 넘김(담당 p9, 기한 b 공개 전)이 판정 원문과 맞다 |
| 메시지 사실 | 22행이다(unit 19 G13B-A-01~19 + ui 3 A-20~22, 문서 §2 "계약 21행 + r2의 A-22"). 다음 서술도 코드·문서와 맞다. "예비량 − 256 MiB 아래 볼륨의 대기 사본을 닫음"(`RELEASE_MARGIN`), "모든 볼륨 조회 뒤 닫음", "닫은 뒤 정리 대기 집계"(O-1), "사용 중 사본은 닫지 않음", "재사용 전 이름 목록 재확인: 바뀐 대기 사본은 retire 후 재복제, 사용 중이면 `BUNDLE_CHANGED`로 거부", "모델 파일·확인·녹음 불변"(제품 diff가 `_artifact_io.py`·`ui/models.py`뿐) |
| trailer | `%(trailers)` 빈 줄 하나, parse 0줄, CR 0, 귀속 문구 0. `publish/message.txt`와 같다 |

### S3-1 머리말 7행의 gate CI 서술이 공개 ui 시험까지 덮는 것처럼 읽힌다

- **현재 7행:** "코드·시험 4파일은 root gate 167ceb5에서 CI 3개 job이 모두 성공했다."
- **사실:**
  - gate의 4파일 중 제품 2와 unit 시험은 공개 bytes와 같다.
  - ui 시험은 r2에서 `G13B-A-22`를 더해 bytes가 다르다(gate `5004b0ee…`, 공개 `cfc9eecd…`).
  - A-22를 포함한 공개 ui 시험은 작성자 r2와 root 재확인의 로컬 실행(8a11ecf, 1172/1172)으로만 돌았다. 원격 CI는 돌지 않았다. 8행이 "r2가 A-22를 더했다"고 적지만, 7행만 읽으면 공개 4파일이 CI를 통과한 것으로 읽힌다.
- **제안:** "코드 2파일과 unit 시험은 root gate 167ceb5와 bytes가 같고, 그 gate에서 CI 3개 job이 성공했다. ui 시험은 r2에서 A-22를 더해 gate 판과 다르며, 그 판은 로컬(작성자 r2, root 재확인)에서 실행됐다."처럼 적는다.
- **공개 차단 아님.** 공개 뒤 원격 CI가 A-22를 포함해 돈다.

## 2. G-P13b-c-f r2 `53502836d6568dc93552d33f0b4a865b1aefc8f4`

- branch `task/g-p13b-cf-publish-r2`, parent `49f257c`(c-e, 82cfdec와 같은 parent)

| 항목 | 결과 |
|---|---|
| 82cfdec 대비 tree 차이 | `docs/reviews/g-p13b-cf-review.md` 한 파일, +1/−1(머리말 1줄)이다. 시험·사례 문서·실린 원문 bytes는 그대로다 |
| 82cfdec 대비 메시지 차이 | 4~6행만 다르다(diff 대조) |
| **P9CEF-01(메시지 "vocabulary terms")** | **CLOSED.** "When only the model's license terms change (a LICENSE file is added), the next draft keeps the result key and continues from the first draft."로 고쳤다. 사례 문서 절의 "`LICENSE` 추가(artifact digest 같음, terms digest 다름)"와 맞는다 |
| **P9CEF-02(머리말 "용어")** | **CLOSED.** "G13B-F-01은 사용 조건(license terms)만 바뀐 경우(LICENSE 파일 추가)로,같은 결과 key로 첫 draft에 이어 쓴다"로 고쳤다 |
| trailer | `%(trailers)` 빈 줄 하나, parse 0줄, CR 0, 귀속 문구 0 |

- **사소함(발견으로 세지 않음):** 고친 머리말에 "추가)로,같은"처럼 쉼표 뒤 띄어쓰기가 빠졌다. 고치기 전 판은 "경우로, 같은"이었다. 다음 재조립 때 함께 고치면 된다.
- 메시지 5~7행은 단락 안에서 "continues from the first draft."로 줄이 끝나고 다음 문장이 새 줄로 시작한다. 내용은 맞다.

## 3. 미검증

- 시험 미실행(배정 범위). remote와 push 상태 미확인(Git 쓰기·네트워크 0).
- 쓰기는 이 파일과 scratchpad 임시 파일(지움)뿐이다.
