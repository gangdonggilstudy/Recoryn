CHANGES_REQUESTED — G-P13B-CE·CF-PUBLISH-DOCS-R1. OPEN: S0 0 / S1 0 / S2 0 / S3 2. c-e `49f257c`는 지적 0이다. c-f `82cfdec`는 F-01의 변화를 commit 메시지에서 "vocabulary terms", 검토 문서 머리말에서 "용어"로 적었다. 그러나 시험이 실제로 바꾸는 것은 LICENSE 파일, 즉 license terms(사용 조건)다(P9CEF-01·02). 나머지 사실(원문 raw SHA, 사례 문서 append-only, 시험 bytes, parent·tree, OBS-CF-1 미약속)은 모두 맞다.

# G-P13b-c-e·c-f 공개 문서 검토 R1(p9)

## 0. 대상·독립성

- **배정.** root 배정 r72 (1).
- **검토자.** rcy-claude-p9(w5:p9)다. G-P13b 계약 작성자이고, 구현 작성자(pB)도 공개 문서 조립자(root)도 아니다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.
- **후보.**

  | 단위 | commit | parent | tree | branch | 파일 |
  | --- | --- | --- | --- | --- | --- |
  | c-e | `49f257c5aa318aba55dbe730f485ea91b43b18b6` | `1ee58fa`(c-i r2) | `ff433a75…` | task/g-p13b-ce-publish | 3 |
  | c-f | `82cfdec3708c6e326c664bad72b341f66e083f6e` | `49f257c`(c-e) | `31b17b05…` | task/g-p13b-cf-publish | 3 |

  둘 다 `publish-spec-result.json`이 PUSHED_VERIFIED이고, 기록된 tree가 `git log --format=%T`와 같다.
- **기준.** 조립기 `build/g-p13b-cef/publish/make_publish.py`, 판정 `build/g-p13b-contract/decisions-r4.json`(`4f3a61bd…`: HEAD 재확인 RECHECK_PASS, RC-01 선택지 (b)).
- **방법.** 읽기 전용이다. `git show`·`git log`, 표준 라이브러리 `python -I`(stdin), sha256만 썼다. 시험 실행, 파일 쓰기(이 문서 밖), Git 쓰기는 0이다.

## 1. 확인 결과

| 항목 | c-e | c-f |
| --- | --- | --- |
| 시험 파일 bytes = 검토 때 | `tests/ui/test_g13b_real_modal_ui.py` `da8635af…`. 단위 candidate와 같고, R1과 HEAD 재확인 원문이 같은 hash 앞 8자를 인용한다 | `tests/ui/test_g13b_live_terms_ui.py` `b1da3145…`. 같은 방식으로 일치한다 |
| 검토 문서 원문 raw SHA | R1 `5eada4c6…`·HEAD 재확인 `8c34dad2…`가 실제 파일과 같다. 두 원문이 각각 정확히 1회 byte 그대로 있고, 재확인 원문 뒤는 EOF다 | R1 `6acb17d1…`·재확인 `8c34dad2…`가 같다. 결속도 같다 |
| 검토 문서 머리말의 다른 hash | 작성자 report `e441978e…`·r2 `225777bf…`, 계약 `ea769387…`, decisions-r3 `c1d83b24…`·r4 `4f3a61bd…`가 모두 같다 | 작성자 `cde7a91d…`·r2 `dc5ec076…`, 계약·판정이 같다 |
| 공개 파일 목록의 LF SHA | 시험 `da8635af…`, 사례 문서 `ed987067…`가 commit blob과 같다 | 시험 `b1da3145…`, 사례 문서 `4c5fff66…`가 같다 |
| 사례 문서 append-only | commit의 문서가 parent `1ee58fa`의 문서 bytes로 시작하고, 뒤에 `## §G-P13b-c-e (실제 확인 모달, 시험만, 기준 \`8e4e533\`)` 절만 있다. CR 0 | parent `49f257c` 문서 bytes 뒤에 `## §G-P13b-c-f …(기준 \`8e4e533\`)` 절만 있다 |
| 검토 문서 = 조립 산출 | `build/g-p13b-cef/publish/ce/candidate/...`와 byte 같다 | 같다 |
| RC-01 (b) | 절의 `기준 8e4e533` 표기가 그대로다. 8a11ecf 줄 번호는 재확인 원문 §8(RC-01 표)에 있어 머리말 문장과 맞다 | 같다 |
| commit 메시지 대 시험 | **맞다**(아래 §2) | **F-01 표현이 틀리다**(P9CEF-01). 그 밖의 문장은 맞다 |
| trailer | 0 | 0 |

## 2. commit 메시지의 사실 대조

**c-e "test: pin the real model confirmation modal answers".** 모두 근거가 있다.

| 메시지 문장 | 시험 근거(`49f257c`의 시험 파일) |
| --- | --- |
| 18 rows, Whisper·speaker × Yes·No·Escape × 없음·세션 변경·timer tick | `E_ROWS` 18개, `test_declared_e_denominator`가 2 × 3 × 3 = 18과 ID G13B-E-01~18을 단언(:312-319) |
| default button and focus | `default_is_no`·`focus_is_no`(:133-134, :292) |
| which answers record the confirmation | Yes만 `recorded`(:296), 그 밖은 `not recorded`(:300) |
| status wording | `AFTER_YES[role]`·`NOT_CONFIRMED`(:298·:302) |
| no job starts | 세션별 job 목록 불변과 `world.work == []`(:308-309) |
| privacy state unchanged | `_fact_epochs`·`_command_nonces` 불변(:306-307) |
| No product code changes | commit 3파일이 시험·사례 문서·검토 문서뿐이다 |

**c-f "test: pin live transcription after a model confirmation update".**

| 메시지 문장 | 판정 | 근거 |
| --- | --- | --- |
| two rows, confirmation renewed during recording | 맞다 | `F_ROWS` 2개 + 분모 행(:27, :139-141) |
| "When only the **vocabulary** terms change" | **틀리다** | 시험은 `(model / "LICENSE").write_bytes(...)`로 license 파일을 더하고, `artifact_digest` 같음·`terms_digest` 다름을 단언한다(:89-96). 모듈 docstring도 "only the model's terms change (a LICENSE file is added)"(:4)다. vocabulary(`vocabulary.json`·`vocabulary.txt`)는 G13에서 loader 입력이고 artifact digest에 들어가므로(G13R-01), 정반대 갈래로 읽힌다 |
| next draft keeps the result key and continues from the first draft | 맞다 | terms 갈래: `config_key` 같음, `second_draft["selected"]`, calls `[0, 2000]` |
| model bytes change → new key, transcribes from the start | 맞다 | bytes 갈래: `config_key` 다름, calls `[0, 0, 2000]` |
| tick holds until confirmed again, resumes through retry | 맞다 | `_live_blocked`·`MODEL_CONFIRMATION_REQUIRED`·calls 불변, `retry_live()` 뒤 재개 |
| OBS-CF-1 동작 약속 여부 | **약속하지 않는다** | 메시지는 활성 transcript를 말하지 않는다. 시험도 bytes 갈래에서 `selected`를 단언하지 않는다. 검토 문서 머리말은 OBS-CF-1을 "의도된 규칙으로 기록(DEF-G13B-LIVESEL), 이 시험은 그 동작을 고정하지 않는다"로 적었다 |
| No product code changes | 맞다 | 3파일 |

## 3. 발견

### P9CEF-01 · S3 — c-f commit 메시지가 F-01을 "vocabulary terms"로 적었다

- **위치.** `82cfdec` 메시지 본문 2문장째이고, 조립기 `make_publish.py`의 c-f `message`에서 나온다.
- **사실.** 시험은 LICENSE 파일을 더해 license terms만 바꾼다(artifact digest 같음, terms digest 다름). vocabulary는 loader 입력이라 바뀌면 artifact digest가 바뀐다. 그 경우는 F-02 쪽 결과(새 key)가 된다.
- **영향.** 공개되면 main 이력에 남는다. 시험이 고정하지 않은 반대 동작을 약속하는 것처럼 읽힌다.
- **수정 제안.** "When only the model's license terms change (a LICENSE file is added), the next draft keeps the result key and continues from the first draft."로 바꾸고 c-f를 다시 조립한다. 메시지만 바뀌므로 parent·파일·tree는 그대로다.

### P9CEF-02 · S3 — c-f 검토 문서 머리말이 F-01을 "용어만 바뀐 경우"로 적었다

- **위치.** `docs/reviews/g-p13b-cf-review.md` 머리말 첫 문단이고, 조립기 c-f `body`에서 나온다.
- **사실.** 같은 commit의 사례 문서 절은 "`LICENSE` 추가(artifact digest 같음, terms digest 다름)", "terms만 바뀜"으로 맞게 적었다. "용어"는 terminology로 읽혀 P9CEF-01과 같은 오해를 만든다.
- **수정 제안.** "G13B-F-01은 사용 조건(license terms)만 바뀐 경우(LICENSE 파일 추가)로, …"로 바꾼다. 이 문장은 원문 결속 밖의 머리말이므로 root가 고칠 수 있다. 바뀌면 검토 문서 bytes와 c-f tree가 바뀐다.

## 4. 관찰(발견 아님)

- **c-e·c-f 공통 머리말 문장.** "검토 R1: … S3 1건(사례 문서 절 없음)은 작성자 r2 문서 절로 닫혔다(판정 decisions-r3)"는 두 단위 모두 같은 내용이다. 두 R1 원문의 S3가 실제로 같은 종류인지는 이 검토에서 문장 단위로 대조하지 않았다. 사례 문서 절이 두 commit에 있다는 것은 확인했다.
- **c-f 시험 docstring "F 2".** 분모 행과 합친 노드 수는 3이다. 메시지·머리말의 "2행 + 분모 행 1"과 맞는다.
- **재조립 범위.** P9CEF-01·02를 고쳐도 c-e는 그대로다. c-f는 parent `49f257c` 위에서 메시지와 검토 문서만 바뀐다.

## 5. 확인하지 않은 것

- 시험을 실행하지 않았다(행·변이 결과는 decisions-r4와 HEAD 재확인 원문을 따름).
- 두 R1 원문과 재확인 원문의 본문 사실은 다시 검증하지 않았다(원문 결속만 확인).
- 원격 CI 상태는 보지 않았다.
