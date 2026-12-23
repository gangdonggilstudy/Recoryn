
## §G-P13b-d (G13R1-04 문서 정정, 기준 `e76cf56`)

상태: **정정 절(문서 + src 주석 1파일)**. 작성 rcy-claude-p9(root 배정 r57). 근거는 계약 G-P13b r2 §3.4와 판정 `decisions-r2.json` D13 A다. 위의 모든 절은 bytes 그대로 두고 이 절만 추가했다(append-only 관례 `:351`·`:475`). 동작 변경은 0이다.

### 1. vocabulary 두 파일이 함께 있을 때의 근거 정정

- **고칠 문장.** `:506`(§FIX1 F1 "계약 §4.1 정정")은 SDK 근거(`faster_whisper/utils.py:91-97`, `transcribe.py:674-696`)에서 "따라서 … `vocabulary.json`·`vocabulary.txt`(둘 중 하나만)"을 끌어냈다. `:483`(F1 표 G13R-01 행)의 "둘 다 있으면 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다"는 동작 서술로는 맞다.
- **실측.** 검토 `docs/reviews/g13-manual-model-review.md:295-297`(probe_ct2_vocab)에 따르면, 두 파일이 다 있으면 CTranslate2는 `vocabulary.json`을 쓰고 `vocabulary.txt`를 무시한다. 폴더 로드와 `files` 매핑이 같다. json만 깨뜨리면 로드가 실패하고 txt로 fallback하지 않는다.
- **정정.** G13 Whisper load 입력에서 `vocabulary.json`과 `vocabulary.txt`는 각각 선택 입력이다. 둘 다 있을 때 거부하는 것은 SDK가 요구해서가 아니다. SDK가 쓰지 않는 파일(txt)을 확인 digest에 넣지 않으려는 **G13 정책**이다. 안전 측 선택이며 결함이 아니다(검토 `:298` 판정).
- **그대로인 것.** 거부 동작과 detail 이름 `VOCABULARY_AMBIGUOUS`(`src/recoryn/models/_artifact_io.py:322`)는 바꾸지 않는다. X-08(`tests/unit/test_manual_models.py:1070-1076`)이 이 이름을 단언한다.

### 2. 외부 게이트의 범위

- **고칠 문장.**
  - `:506` 끝의 "실제 CTranslate2가 `files`의 `vocabulary.txt`를 읽는지는 실가중치 외부 게이트(NOT_RUN)다"
  - `:679`(§FIX1 F6)의 외부 게이트 목록 중 "실제 CTranslate2의 `vocabulary.txt` `files` 읽기"
- **정정.** vocabulary 읽기 동작은 검토가 무작위 가중치 합성 Whisper(실모델 아님, CPU, CT2 4.9.0+recoryn.cpu1)로 실행했다(검토 `:256-258`). txt만 있으면 폴더 로드와 `files` 매핑 모두 그 어휘로 로드된다. 남는 외부 게이트(NOT_RUN)는 **실가중치 로드와 실모델 배포본의 파일 목록**이다.

### 3. 코드 주석 정정(`src/recoryn/models/artifacts.py:37-39`)

- **전.** "… so both vocabulary forms are optional loader inputs; a folder holding both is ambiguous and refused."
- **후.** 같은 3줄 안에서 "either form is optional. With both, CTranslate2 uses json, ignores txt; G13 refuses both by policy: an unused file never enters the digest (G13R1-04)."
- **줄 수.** 383줄로 그대로다. 다른 문서가 인용하는 뒤쪽 줄이 바뀌지 않는다(`docs/testing/gs04-provider-facts-cases.md:36` 등).
- **무동작 확인.** `ast.dump(include_attributes=True)`, `marshal.dumps(compile(...))`, 주석을 뺀 token 열이 전후로 같다. diff는 `#` 줄 3개뿐이다. 증거는 `build/g-p13b-d/`다.
