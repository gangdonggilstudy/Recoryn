# G-P13b-d 검증 경우의 수 — G13R1-04 문서 정정 + src 주석 1파일

상태: **봉인. 봉인 기록은 `work/case-space-seal.txt`**. 작성 rcy-claude-p9(root 배정 r57). 자기 최종 승인 0. 같은 모델 사이의 작업이다(D06 예외).

- **기준.** main `e76cf56`. 계약 G-P13b r2 §3.4, 판정 `decisions-r2.json` D13 A(R2-04 조건)다.
- **유형.** 정책·설계(문서 정정) + src 주석 1파일. 동작 변경은 0이다. 이 단위에는 시험 파일이 없다. 그래서 이 문서의 "경우"는 정정의 사실성과 무동작을 보이는 검증 항목이다.
- **순서 기록.** `artifacts.py` 주석 후보는 이 문서를 봉인하기 몇 분 전에 썼다(시험 파일 없음). 사례 문서 후보와 검증기는 봉인 뒤에 쓴다.

## 1. 대상

| 파일 | 변경 |
| --- | --- |
| `docs/testing/g13-manual-model-cases.md`(702줄) | 끝에 절 `§G-P13b-d`를 덧붙인다. 기존 줄은 그대로다(append-only 관례 `:351`·`:475`) |
| `src/recoryn/models/artifacts.py`(383줄, 끝 줄바꿈 포함) | `:37-39` 주석 3줄을 같은 3줄로 바꾼다. 줄 수는 383으로 그대로다 |

**정정할 문장(HEAD).**
- 사례 문서 `:506`(§FIX1 F1 "계약 §4.1 정정"): "따라서 … `vocabulary.json`·`vocabulary.txt`(둘 중 하나만)"과 "실제 CTranslate2가 `files`의 `vocabulary.txt`를 읽는지는 실가중치 외부 게이트(NOT_RUN)다"
- 사례 문서 `:679`(§FIX1 F6): 외부 게이트 목록의 "실제 CTranslate2의 `vocabulary.txt` `files` 읽기"
- 사례 문서 `:483`(§FIX1 F1 표 G13R-01 행): "둘 다 있으면 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다". 동작 서술은 맞다. 정정 절에서 근거만 바로잡는다
- `artifacts.py:37-39`: "a folder holding both is ambiguous and refused"

**근거.** 검토 `docs/reviews/g13-manual-model-review.md:295-298`(probe_ct2_vocab 실측)이다.
- 두 파일이 다 있으면 CT2는 `vocabulary.json`을 쓰고 `vocabulary.txt`를 무시한다(폴더 로드와 `files` 매핑 모두).
- json만 깨뜨리면 로드가 실패하고 txt로 fallback하지 않는다.
- 판정: `VOCABULARY_AMBIGUOUS` 거부는 SDK 동작이 아니라 더 엄격한 G13 정책이다(안전 측, 결함 아님).

**다른 문서의 인용.** 다음은 `artifacts.py`의 뒤쪽 줄을 인용한다.
- `docs/testing/gs04-provider-facts-cases.md:36`
- untracked `docs/reviews/g09a-readiness-review.md:84`
- 검토 `:58`

그래서 줄 수를 유지한다(R2-04).

## 2. 검증 항목(V: 주석 파일, D: 문서)

| ID | 항목 | 판정 기준(손 규칙) |
| --- | --- | --- |
| V-01 | 줄 수 | HEAD와 후보의 줄 수(`
` 개수)가 같다(383) |
| V-02 | 바뀐 줄 | 바뀐 줄 번호 ⊆ {37, 38, 39}이고, 바뀐 줄은 전후 모두 `#`로 시작한다(앞 공백 제거 뒤) |
| V-03 | AST | `ast.dump(ast.parse(src), include_attributes=True)`가 같다(위치 정보 포함) |
| V-04 | bytecode | `marshal.dumps(compile(src, "artifacts.py", "exec"))`가 같다(줄 표 포함) |
| V-05 | token | `tokenize`의 COMMENT·NL을 뺀 (type, string, start, end) 열이 같다 |
| V-06 | 정적 | tree 안 `ruff check`·`ruff format --check`가 통과한다 |
| V-07 | 회귀(가벼움) | tree 안 `tests/unit/test_manual_models.py`가 통과한다. V-03·V-04가 무동작을 증명하므로 확인 목적이다 |
| D-01 | append-only | 후보 문서가 HEAD bytes로 시작하고, 덧붙인 부분은 `\n## §G-P13b-d`로 시작한다 |
| D-02 | 인용 | 새 절의 `파일:줄` 인용마다, HEAD의 그 줄에 지정한 문자열이 있다(검증기의 손 표) |
| D-03 | 절 번호 | 시험이 인용하는 절(3, 4, 4.2, 6, 7, 7.1)의 제목 줄이 HEAD와 같은 위치에 그대로 있다(D-01에서 따름, 따로 확인) |
| D-04 | code 이름 | `VOCABULARY_AMBIGUOUS`가 HEAD의 src와 tests에 그대로 있다(이름을 바꾸지 않음) |

## 3. 부정 대조(검증기가 FAIL해야 하는 입력)

| ID | 입력 | FAIL해야 하는 항목 |
| --- | --- | --- |
| N-1 | 후보 `artifacts.py`에서 `WHISPER_VOCABULARIES`의 두 원소 순서를 바꿈(코드 변경) | V-02, V-03, V-04, V-05 |
| N-2 | 주석 한 줄을 더함(줄 수 384) | V-01, V-03, V-04 |
| N-3 | 문서 중간(`:506`)의 한 글자를 바꿈 | D-01 |
| N-4 | 새 절의 인용 한 개를 틀린 줄 번호로 바꿈 | D-02 |

## 4. 실행

- 시험 프로세스는 V-07 1개(약 30초)다. 실행 전 L34를 확인한다. 나머지 항목은 표준 라이브러리 검사다.
- 실제 모델·네트워크·비밀은 0이다.
