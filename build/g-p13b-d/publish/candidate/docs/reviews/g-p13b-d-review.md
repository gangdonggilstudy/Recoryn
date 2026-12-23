# G-P13b-d 수동 모델 문서·주석 정정(G13R1-04) 검토

G-P13b 계약 r2의 단위 d다. G13R1-04가 지적한 두 가지를 바로잡는다. 하나는 사례 문서의 vocabulary 정책 서술("둘 중 하나만", "NOT_RUN")이고, 다른 하나는 `src/recoryn/models/artifacts.py:37-39` 주석이다. 주석은 같은 3줄 안에서만 고쳤다. 판정 D13 A의 조건 네 가지를 작성자와 검토자가 모두 독립 재현했다(검토 S3-2 반영).
- 37-39행 줄 수 유지(파일 383줄)
- 전후 `ast.dump` 동일(bytecode와 주석을 뺀 token 열도 같음을 더 확인함)
- diff는 `#` 줄 3개뿐
- 단위 유형 표기: 정책·설계(문서 정정) + src 주석 1파일
사례 문서는 HEAD bytes 뒤에 절 하나만 덧붙였다(삭제 0). 동작은 바뀌지 않았다. 두 vocabulary 파일이 함께 있으면 여전히 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다. 바로잡은 것은 거부의 근거다. SDK 요구가 아니라 G13 정책이며, CTranslate2는 json을 쓰고 txt는 무시한다(검토 S3-1 반영).

이 문서는 비작성자 검토 R1(rcy-claude-p8)을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 작성자는 rcy-claude-p9다. p9는 G-P13b 계약의 작성자이기도 하며, 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p13b-d/review-p8-r1.md`, raw SHA256 `da35e5a81497b1f5769379a90740884a47a91994d958282f6809574c87a237db`. ACCEPTABLE, 열린 발견 0.
- 작성자 증거: `build/g-p13b-d/report.md`, raw SHA256 `7607dda39cd46817dac0220b12c58bb17429556b93836c2d5980e20814bba54c`.
- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff`, `build/g-p13b-contract/decisions-r2.json` `afd89e5d1b7e3404d3d9235bdb5f4674972d5d09a89f0fede580dad68a50335d`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/models/artifacts.py `fba63e5223b1501be5d9017f0456b62f3d84fd31569b6e8ecb2bf7594f69914d`
  - docs/testing/g13-manual-model-cases.md `c23482a7d236dd619e4a33150feb9f146e9dcd07fce7ea98ba11c76300c2549f`

## 검토 R1 원문

ACCEPTABLE — G-P13b-d 비작성자 검토 R1(rcy-claude-p8). OPEN S0 0 / S1 0 / S2 0 / S3 0. 주석만 바뀌었음을 독립 재현했다(줄 수 383 유지, 바뀐 줄 37-39 모두 `#`, `ast.dump(include_attributes=True)`·bytecode·주석 뺀 token 열 동일). 문서 정정은 G13R1-04 권고 두 가지와 맞고 append-only다. D13 A 조건 4개 충족. 관찰 1건

# G-P13b-d 비작성자 검토 R1

- **검토자:** rcy-claude-p8(w5:p8). 작성자 rcy-claude-p9가 아니다. 같은 모델 사이의 검토(D06 예외)이며, 인간 전문가나 실장비 검증을 대체하지 않는다. 최종 판정은 root가 한다.
- **입력:**
  - 작성자 보고 `build/g-p13b-d/report.md` `7607dda3…`
  - case-space `9c6bd525…`(봉인 기록과 같음)
  - 후보 `artifacts.py` `fba63e52…`, `g13-manual-model-cases.md` `c23482a7…`
  - 계약 `build/g-p13b-contract/r2/contract.md` §3.4, 판정 `decisions-r2.json` `afd89e5d…`(D13 A + R2-04 조건)
  - 원 지적 `docs/reviews/g13-manual-model-review.md:348-355`(G13R1-04), HEAD `e76cf56`
- **방법:** 작성자 검증기(`work/verify.py`)를 쓰지 않고 내 스크립트 `build/g-p13b-d/review-p8-work/verify_p8.py`(기록 `verify_p8.json`)로 HEAD blob과 후보를 직접 비교했다. 시험은 1개만 돌렸다(아래).

## 1. 주석만 바뀌었는가(D13 A 조건)

| 조건 | 내 재현 | 판정 |
|---|---|---|
| 줄 수 유지 | `\n` 383 = 383, CR 0 = 0 | 충족 |
| diff는 `#` 줄뿐 | 바뀐 줄 = {37, 38, 39}. 전후 모두 `#` 줄이다. 주석 token 수 24 = 24이고, 다른 것은 그 3개다 | 충족 |
| `ast.dump` 동일 | `ast.dump(ast.parse(…), include_attributes=True)` 전후 같음 | 충족 |
| (보강) bytecode | `marshal.dumps(compile(…, 같은 파일명, "exec"))` 전후 같음(줄 표 포함) | 같음 |
| (보강) token | COMMENT·NL을 뺀 (type, string, start, end) 열이 같음 | 같음 |
| 유형 표기 | 보고 첫 줄 "정책·설계(문서 정정) + src 주석 1파일" | 충족 |

- **부정 대조(내 스크립트):** `WHISPER_VOCABULARIES`의 원소 순서만 바꾸면 ast·bytecode·token 비교가 모두 차이를 잡는다. 내 비교가 공허하지 않다.
- **정적·시험(후보 tree, `git archive e76cf56` + 후보 2파일, scratchpad, 실행 뒤 삭제):**
  - `ruff check` PASS, `ruff format --check` PASS, `py_compile` OK
  - `tests/unit/test_manual_models.py` 818 passed(10.2초)
  - 실행 전 메모리는 RAM 12.1 GB, 커밋 여유 8.1 GB였다.
- **주석 내용:** 새 주석은 "either form is optional. With both, CTranslate2 uses json, ignores txt; G13 refuses both by policy: an unused file never enters the digest (G13R1-04)"다. 검토 `:296`(두 파일이 있으면 json을 쓰고 txt 무시)과 `:298`(더 엄격한 G13 정책, 안전 측)에 맞는다.

## 2. 문서 정정이 G13R1-04와 맞는가

**원 지적**(`g13-manual-model-review.md:348-355`)의 권고는 문서만 고치는 두 가지다.
1. "둘 다 있으면 SDK는 json을 쓰고 txt를 무시한다. G13은 쓰이지 않는 입력을 확인 digest에 넣지 않으려고 거부한다"로 정정한다.
2. 외부 게이트를 "실가중치·실모델 파일 목록"으로 좁힌다.

| 확인 | 결과 |
|---|---|
| 권고 1 | 새 절 §1이 그대로 정정한다. 거부는 SDK 요구가 아니라 G13 정책이라고 적었다 |
| 권고 2 | 새 절 §2가 `:506` 끝과 `:679`의 외부 게이트를 "실가중치 로드와 실모델 배포본의 파일 목록"으로 좁혔다 |
| 대안(사용성 변경) | C00 결정 사항이다. 계약 D12 B대로 채택하지 않았고, 이 단위 범위 밖이다 |
| append-only(계약 §3.4, `:351`·`:475` 관례) | HEAD 문서 bytes(`daf3f2d2…`)가 후보의 접두사이고, 꼬리는 `work/section.md`와 bytes가 같다(`\n## §G-P13b-d …`로 시작). 기존 줄 변경 0, CR 0 |
| 인용 `:483`·`:506`·`:679`(계약이 요구) | 세 줄 모두 인용했다. HEAD 원문과 맞다. `:506`에 "따라서 …(둘 중 하나만)"과 끝의 NOT_RUN 문장이 있고, `:483`은 동작 서술(둘 다 → `VOCABULARY_AMBIGUOUS`), `:679`는 외부 게이트 목록이다 |
| 검토 인용 `:256-258`·`:295-298` | 합성 가중치(CT2 4.9.0+recoryn.cpu1), json 우선·txt 무시, json 손상 시 fallback 없음, 판정 문장이 원문과 맞다 |
| 이름 유지 `VOCABULARY_AMBIGUOUS` | HEAD `git grep` 결과는 `_artifact_io.py:322`(raise), `tests/unit/test_manual_models.py:1076`(X-08 단언), 문서 2곳뿐이다. **`src/recoryn/ui` 0건**이라 작성자의 계약 문구 정정(§3 "UI 문구가 쓴다"는 사실이 아님)이 맞다 |
| 뒤쪽 줄 인용 | 줄 수가 같으므로 `gs04-provider-facts-cases.md:36`의 `artifacts.py:289~355` 인용은 그대로 유효하다(바뀐 줄은 37-39뿐) |

## 3. 관찰(발견으로 세지 않음)

- **O-1 봉인 순서:** 봉인 기록(`work/case-space-seal.txt`)은 "주석 후보를 봉인 몇 분 전에 썼다"고 스스로 밝힌다. 경우의 수를 코드보다 먼저 쓴다는 규칙에서 보면 순서가 어긋난다.
  - 다만 이 단위는 시험이 없고 변경이 주석 3줄이다. 검증 항목(무동작·append-only)이 결과로 확인되므로 영향은 없다고 본다.
  - 기록된 사실로만 남긴다.
- **O-2 공개 순서:** c-i도 같은 사례 문서 끝에 절을 덧붙인다. 나중에 공개하는 쪽이 먼저 공개된 절 뒤에 자기 절을 붙여야 한다(작성자 §3에 적혀 있음). 공개 때 root가 확인할 사항이다.

## 4. 미검증

- 실가중치 모델, 실제 CTranslate2 실행, 네트워크는 쓰지 않았다(외부 게이트).
- 작성자의 부정 대조 N-1~N-4는 다시 돌리지 않았다. 대신 같은 성격의 부정 대조 1개를 내 스크립트에서 확인했다.
- 쓰기: 이 파일과 `build/g-p13b-d/review-p8-work/`(스크립트와 결과 JSON)만 썼다. 임시 tree와 basetemp는 scratchpad에서 지웠다. Git과 공유 파일에는 쓰지 않았다.
