# G-P13b-b 화자 응답의 모델 digest 결속(G13R-08) 검토

G-P13b 계약 r2의 단위 b다. 화자 분리 결과 `DiarizationResult`에 `model_artifact_digest`를 더하고, `diarization_files`가 `whisper_files`처럼 (paths, digest)를 돌려준다. backend가 digest를 결과에 싣고, 부모 `diarize()`는 `_decode` 뒤·try 밖에서 complete 결과의 digest를 확인된 모델 evidence와 대조해 다르면(빈 값 포함) `DIARIZATION_MODEL_CHECKSUM`으로 거부한다. 미완료 응답은 대조하지 않는다(D16 A). 단위 a 재확인에서 넘긴 GPA-RC-01 행 A-23(정리 대기가 남아 있어도 tick 해제가 일어남)과 unit 주석 갱신, G13B-A-08 한 줄 적응(판정 decisions-r6 I-1)도 이 단위에 들어 있다. 행은 9개다(A-23 + G-01~08).

이 문서는 두 비작성자 검토를 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-p8이 했다. ACCEPTABLE이고 S3 1건(G13BB-R1-01, complete 응답 + 빈 digest 행 없음, 검토자 변이 MP8-EMPTY 생존)이었다. 판정 decisions-r7로 행 G13B-G-08을 더했다.
- R1 원문은 검토자가 줄 번호를 고치며 CRLF 줄바꿈으로 저장했다. 이 문서에는 CRLF를 LF로만 바꿔 싣는다(내용 bytes 외 변경 0). 원 파일 raw SHA256은 `89609e1a2bbfd012269409aa3585c9483b5e5a81ce1e2e9e5742753b9ba1ef64`, LF로 바꾼 본문은 `0ded8e103c13079aa6d615adff870fe54d039f46fedff7fa228edf2e4e1fd3f3`이다.
- r2 재확인: root가 배정한 비작성자 하위 에이전트가 main 1366de2에서 했다. RECHECK_PASS이고, MP8-EMPTY는 G-08에서만, RC-SKIP은 A-23에서만 잡힌다. 관련 11모듈은 LF·CRLF 2063/2063이다.
- 작성자 rcy-claude-p9는 G-P13b 계약과 단위 a의 작성자이기도 하다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 실제 sherpa·onnx 모델과 실음성 검증을 대체하지 않는다.

- R1 원 파일: `build/g-p13b-b/review-p8-r1/report.md`.
- r2 재확인 원문: `build/g-p13b-b/r2-recheck-root/report.md`, raw SHA256 `71de354a9f21980541d6d6b27a4ebee940143edc26e62d9769b71cf8346f1d7d`.
- 작성자 증거: `report.md` `a6fdc64f855624faedad1a0dafdc1868806757a55ebd61baba45ddf5769b90b3`, `r2/report.md` `6a4291882eeaebdbde5e38d56494dc9b3f4b0823fd97b8b7d538a9a7f07e2f37`.
- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff`, `decisions-r5.json` `1c34d005ece88093599c89950ae3de8661828ba7dd8c62af4bbccfad425be83d`, `decisions-r6.json` `d593799f2ad558f9f689376013469b97f612c844ee7ee1f14979fc468cc8e0de`, `decisions-r7.json` `9ffdac1f765af97cad9b5d4f97348ebc7f3da5ca6cc0dbba3a2beb40f564fd9c`.
- 사례 문서는 main 문서 bytes 뒤에 이 단위의 절만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/diarization/contracts.py `54fc7a89ac04bf3d8b33a51cd9999cc08a57ca8f707e1895de2d04285d518d5f`
  - src/recoryn/diarization/backend.py `528dc34a97317e6ea66d14b9b4ea3f67aeb63149c79805946852ee73b5e12e77`
  - src/recoryn/diarization/process.py `0c9e20d1aa70cdb18bd36540350b46c9bfd454993083bb90355649e2c810ccbf`
  - src/recoryn/models/_artifact_io.py `f92e14a5ac8f8ff48aacda5894d188d4d639dfcfa57840c93c592108b061e76c`
  - tests/unit/test_g13b_diarization_digest.py `10bbc7cceff8d4b29f5328e3d7fc9de02c6c7b6779d172e3c94942bf96759a4f`
  - tests/unit/test_diarization.py `9eff76fcdeaee3560e429f126a3e4b2d3341bbd7cb5e0ffdcf3c4f67d694eb71`
  - tests/integration/test_diarization_independent.py `e4c15c1e0399e4e1ce380a7868a10d5c111a5d2ca31a75a6d288ad738d1257a0`
  - tests/unit/test_manual_models.py `779ab1d31ca5f930becba28b4180614f28e2c3e4319040c555c6cdda723ce434`
  - tests/ui/test_manual_model_ui.py `466686be4c3a29b0c12df14df571b069369c226bb095b637775c0140960f45e6`
  - docs/testing/g13-manual-model-cases.md `dda4766e56cba2d020a754f03c6c97e65d5d8c612474641c245de10dc69a4f82`

## 검토 R1 원문(LF로 정규화)

ACCEPTABLE — G-P13B-B-REVIEW-R1(비작성자) / OPEN S0 0 · S1 0 · S2 0 · S3 1. 부모 대조의 위치(decode 뒤·try 밖), code 보존, D16 A, `(paths, digest)` 반환과 호출 지점, fixture 적응(기대 불변), A-23의 RC-SKIP 검출이 모두 계약대로다. main f1e08bf + 후보로 관련 11모듈 LF·CRLF 각 2062/2062, 정적 PASS. 변이 6개 중 5개 KILLED. 내 변이 MP8-EMPTY(digest가 빈 complete 응답이면 대조 생략)는 생존한다. 제품은 맞지만 그 동작을 고정하는 행이 없다(S3). 검토자 판정이며 최종 승인 아님

# G-P13b-b 비작성자 검토 R1(rcy-claude-p8, 배정 r85)

## 0. 배정과 기준

| 항목 | 내용 |
|---|---|
| 대상 | `build/g-p13b-b/` report `a6fdc64f…`(REVIEW_READY), case-space `429c9ee4…`, 후보 10파일 |
| 작성자 | rcy-claude-p9(계약 작성자이자 a 작성자). 검토자 p8은 작성자가 아니다 |
| 기준 | 계약 `build/g-p13b-contract/r2/` §3.2와 cases b.1·b.2, decisions-r1(R1-01 option 2), r2(D16 A, MGb-2 관찰), r5(GPA-RC-01, 주석), r6(I-1 승인) |
| 재현 BASE | main `f1e08bf`. 작성자 BASE `1366de2`와의 차이는 GS-P01c 4파일(`ui/main.py`, `test_gsp01c_*`, 사례 문서 2개)뿐이고, 후보 10파일과 겹치지 않는다(`git diff --stat f1e08bf 1366de2`) |
| 하위 에이전트·Workflow | 0 |
| 쓰기 | `build/g-p13b-b/review-p8-r1/`와 scratchpad뿐이다. Git·공유 파일·자동 메모리 쓰기 0 |

## 1. root 지정 항목

| 항목 | 판정 | 근거 |
|---|---|---|
| 부모 `diarize()`가 `_decode` 뒤, try 밖에서 대조(R1-01 option 2) | **맞음** | 후보 `process.py:226-238`. `_decode`가 돌려준 직후, `self._check`·`_reap` 앞에서 `result.complete and digest != self.model_evidence.snapshot.artifact_digest`이면 `ProviderError("DIARIZATION_MODEL_CHECKSUM")`이다. `_decode` 함수의 `except (... ) → DIARIZATION_RESULT_INVALID`(`:98-99`) 밖이다. `_decode` 서명은 바뀌지 않았다 |
| 미완료 응답은 대조하지 않음(D16 A) | **맞음** | 조건이 `result.complete and …`다. `_decode`의 config 결속과 같은 범위다. G-07이 고정한다(변이 MGb-7r → G-07만 FAIL) |
| 불일치 code 보존 | **맞음** | 바깥 `except ProviderError as error: return DiarizationResult((), False, …, error.code)`(`:247-248`)가 code를 그대로 싣는다. `finally`의 `_reap()`가 child를 정리한다. G-02가 `complete` False, turns `()`, code, `_process is None`, `_bundle is None`, 사본 해제를 단언한다. MGb-8r(code를 RESULT_INVALID로)은 G-02·03에서 FAIL이다 |
| `diarization_files`의 `(paths, digest)` 반환 | **맞음** | 후보 `_artifact_io.py:982-998`. digest는 `_description_entries`가 entries로 다시 계산한 값이다. 그 값이 description의 값과 같아야 통과하고, 각 파일은 크기·sha256으로 다시 확인한다. `bundle_models`와 `compute`가 그 값을 응답에 싣는다(`backend.py:83-95`, `:116`, `:208`) |
| 직접 호출 지점 | **맞음** | f1e08bf 전체 검색에서 호출은 4곳이다(src 1, 시험 3). `backend.bundle_models`는 적응됐다. `test_model_bundle.py:582`는 화자 `result`를 쓰지 않는다(whisper만 검사, `:593-602`). `test_manual_models.py:1247`은 `raises`만 본다. a r3의 A-08(`:1617`)은 I-1로 적응됐다(판정 r6 승인). 네 곳 모두 관련 모듈 실행에서 PASS다 |
| fixture 적응 기대 불변 | **맞음** | `test_diarization.py` +1/−0, `test_diarization_independent.py` +3/−0(주석 1 포함)으로 digest 인자만 더했다. `test_manual_models.py`의 삭제 줄은 주석 3줄과 A-08 단언 1줄뿐이고, 기대 집합 literal은 그대로다. 적응한 fixture가 실제로 일치 경로를 탄다는 것은 내 변이 MP8-DROP으로 확인했다(§3) |
| GPA-RC-01: A-23이 RC-SKIP을 잡음 | **맞음** | 재확인 정의(`build/g-p13b-a/r2-recheck-root/tools/recheck.py:47-50`)를 f1e08bf `ui/models.py`에 적용했다. 변이 bytes는 `76a701cd…`로 작성자 것과 같다. 두 manual model 모듈에서 **A-23만 FAIL**(1172 PASS)이다 |

## 2. 독립 재현(이 세션 실행, 기록 `runs/`)

- **tree:**
  - `tree` = `git archive f1e08bf`(autocrlf=false) + 후보 10파일
  - `crlf` = autocrlf=true archive + 후보 10파일 CRLF(src·tests .py 239개 중 LF 전용 0)
- **모듈:** 작성자와 같은 11모듈이다(`work/modules.txt`).

| 실행 | 결과 |
|---|---|
| `rel-lf` | **2062/2062**(87초). skip 0, 실패 0. 수집 ID는 G13B-A-01~23(23), G13B-G-01~07(7) |
| `rel-crlf` | **2062/2062**(82초). 같은 수집 |
| 정적(`static-lf`, tree 안) | 변경 9파일 ruff check·format PASS, `mypy src/recoryn scripts packaging` 100파일 0 issue |

## 3. 변이(각 1회, `work/mutants_p8.py`)

| 변이 | 출처 | 실행 집합 | 결과 |
|---|---|---|---|
| MGb-1r 부모 대조 제거 | 작성자 표본을 제목으로 다시 만듦 | 화자 4모듈(100 node) | KILLED: G-02, G-03 |
| MGb-8r 불일치가 `DIARIZATION_RESULT_INVALID` | 같음(bytes가 작성자 것과 같음, `e693b46f…`) | 같음 | KILLED: G-02, G-03 |
| MGb-7r 미완료 응답도 대조 | 같음(bytes 같음, `50f23761…`) | 같음 | KILLED: G-07 |
| RC-SKIP | root 재확인 정의 | manual model 2모듈(1173 node) | KILLED: **A-23만** |
| **MP8-DROP**(내 것) `_decode`가 응답 digest를 버림(부모는 `""`를 봄) | 검토자 | 화자 4모듈 | KILLED: 5행. owned success, spawn probe, cleanup 경계 3(cancel·close·deadline). 적응한 fixture만 부모 수준의 일치 경로를 타며, 실제로 그 경로를 판별한다 |
| **MP8-EMPTY**(내 것) complete 응답의 digest가 `""`이면 대조 생략 | 검토자 | 화자 4모듈 | **생존**(100 PASS) → G13BB-R1-01 |

## 4. 발견

### G13BB-R1-01(S3, 시험 빈칸, 제품은 맞음) — "complete 응답 + 빈 digest" 행이 없음

- 작성자 분할 R1(case-space §3)은 complete 응답의 digest를 {evidence와 같음, `"f"*64`, 다른 bytes의 description 값}으로만 나누고, 빈 digest는 미완료 응답과만 짝짓는다.
- 계약 cases b.1도 같다. 이 빈칸은 계약에서 이어진 것이다.
- 그래서 부모가 빈 digest를 "없음"으로 보고 대조를 건너뛰는 회귀(MP8-EMPTY)가 살아남는다.
- 실제로 문제가 되는 경우: child 쪽이 digest를 싣지 않는 회귀(MGb-9 유형)와 함께 일어나면, complete 응답이 결속 없이 통과한다. MGb-9 자체는 G-01이 backend 층에서 잡지만, 부모 층의 방어는 고정돼 있지 않다.
- 계약 C-b2는 "다르면 거부"이고 `""`는 evidence와 다르므로, 후보 제품은 거부한다.
- **확인(scratchpad tree에만 둔 probe 행, `work/probe_empty_digest.py`):** 후보 모듈의 helper(`parent`, `reply`, `released`)로 complete + `""` 응답을 보냈다.
  - 후보에서는 PASS(`DIARIZATION_MODEL_CHECKSUM`, child 정리, 사본 해제, `runs/probe-empty-cand`)다.
  - MP8-EMPTY에서는 FAIL(`runs/probe-empty-mp8empty`)이다.
- **제안:** G 행 1개를 더한다(예: G13B-G-08 "부모 `diarize()`: fake child가 complete 응답에 digest `""`를 보냄 → CHECKSUM, child 정리"). 분할 R1에 "complete × `""`"를 넣고, 변이 표에 MP8-EMPTY(또는 같은 뜻의 변이)를 더한다. 공개 전 차단 여부는 root가 정한다.

## 5. 관찰(차단 아님)

- **O-1(I-4 순서):** 대조는 `_check`(취소·시간 초과)보다 먼저다. 그래서 취소나 시간 초과와 불일치 응답이 겹치면 code는 CHECKSUM이다. MP8-DROP에서 cleanup 경계 3행이 TIMEOUT·CANCELLED 대신 CHECKSUM으로 바뀐 것이 이 순서를 보여 준다. 무결성 실패를 먼저 알리는 쪽이라 수용할 만하다. 의도라면 사례 문서에 한 줄 적어 두기를 권한다.
- **O-2(문서):** b 절은 A-08 적응을 기록한다(판정 r6의 기록 요구는 충족). 다만 절 머리말의 근거 목록은 decisions-r1·r2·r5뿐이고 r6(I-1 승인)이 없다. r6을 더하면 추적이 쉽다.
- **O-3:** b 절과 보고의 기준은 `1366de2`다. 공개 사슬에서 GS-P01c(`1366de2`)를 먼저 올리면 그대로 맞다. f1e08bf 위에서도 결과가 같다(§2).
- **O-4:** MGb-2(description digest와 대조)는 판정 r2대로 제품 경로에서 등가라 다시 돌리지 않았다. child digest는 `_description_entries`가 description 값과 같을 때만 돌려주기 때문이다.
- **O-5:** 대조 기준 `self.model_evidence`는 생성 때 받은 속성이다. f1e08bf src에서 생성 뒤 재할당하는 곳은 0이다(`ui/ai_bridge.py:276`는 생성 인자).

## 6. 미검증

- 실제 sherpa·onnx·모델 가중치·실음성, Python 3.11, 원격 CI
- 정확 tree 전체 회귀와 coverage(root gate)

## 7. 산출과 기록

| 경로 | 내용 |
|---|---|
| `work/run.sh` | 실행기(L34 확인, 시험 프로세스 1개) |
| `work/modules.txt` | 관련 11모듈 |
| `work/mutants_p8.py` | 변이 6개 |
| `work/probe_empty_digest.py` | 제안 행 probe(scratchpad tree에만 복사해 실행, 저장소에는 넣지 않음) |
| `runs/` | `rel-lf`·`rel-crlf`, `static-lf`, `mut-*` 6, `probe-empty-*` 2 |

## r2 재확인 원문

RECHECK_PASS — G-P13b-b r2 root 비작성자 재확인 / OPEN S0 0 · S1 0 · S2 0 · S3 0(관찰 2). r1→r2 변경은 G-08, `_empty_child`, docstring과 사례 문서 b 절뿐이다. 제품 4파일은 r1과 bytes가 같다. main `1366de2` + r2 후보에서 관련 11모듈(지정 5모듈 포함)이 LF·CRLF 모두 2063/2063이다. MP8-EMPTY와 내 변이 MR-LEN은 G-08에서만 죽는다. RC-SKIP을 죽이는 행은 A-23뿐이다. 문서 b 절은 main bytes 뒤에만 붙었고 행 수 9가 맞다. 재확인 판정이며 최종 승인은 아니다.

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `tools/recheck.py` 277d85cf…, `predictions.md` 49fac702…다. 판정, 표, 관찰은 반환 본문 그대로다.

# G-P13b-b r2 재확인(root 비작성자, rcy-claude04 하위)

## 0. 기준

| 항목 | 내용 |
| --- | --- |
| 대상 | `build/g-p13b-b/r2/`. report `6a429188…`(REVIEW_READY), case-space-r2 `36edf19b…`, 후보 10파일 |
| 입력 | p8 R1 `review-p8-r1/report.md`(ACCEPTABLE S3 1, G13BB-R1-01), 판정 `build/g-p13b-contract/decisions-r7.json` |
| BASE | main `1366de266b4a88d836d3d28e245ece0c4ee0b982`(HEAD). r1 BASE와 같은 commit이다 |
| 실행기 | `tools/recheck.py`(`277d85cf…`). git archive(LF는 autocrlf=false에 blob 대조, CRLF는 autocrlf=true에 정규화 대조) 위에 후보를 겹친다. 후보는 sha256 전체로 대조한다. `python -I -B`, 프로세스마다 L34를 확인한다. tree·TEMP는 실행 뒤 지웠다(`w-*` 잔여 0) |
| 예상 봉인 | `predictions.md` `49fac702…`, 2026-12-23T12:48:34Z(첫 실행 전, `predictions-seal.txt`) |
| 쓰기 | 이 폴더뿐이다. 저장소 편집, git 쓰기, herdr, 네트워크, 하위 에이전트, Workflow, 자동 메모리는 모두 0이다 |

## 1. 착수 전 확인: 대상 10경로와 main

- r1 BASE는 `1366de2`이고 지금 main HEAD다. G-P13b-a 공개 commit `1439c9f`는 그 조상이다.
- `git diff --stat 1439c9f 1366de2 -- <10경로>`는 비어 있다. a 공개 뒤 10경로를 바꾼 commit은 없다.
- 작성자 `work/base/` 9파일은 main(`1366de2`) blob과 bytes가 모두 같다. 신규 시험 모듈은 main에 없다.
- main → r2 후보 diff(줄 수는 삭제/추가)는 b의 변경뿐이다.
  - `_artifact_io.py` −4/+7: `diarization_files` → `(paths, digest)`. main 쪽은 a 공개본 `332b1d30…`이다.
  - `test_manual_models.py` −4/+5: `:1370` 주석 3줄과 A-08 한 줄 적응. main 쪽은 a 공개본 `d5ead0c6…`이다.
  - `test_manual_model_ui.py` −0/+21: A-23 한 함수. main 쪽은 a 공개본 `cfc9eecd…`이다.
  - g13 사례 문서 −0/+102: main 133307 bytes가 후보의 앞부분과 그대로 같다(§2의 5).
  - 나머지: `process.py` +7, `contracts.py` −1/+3, `backend.py` −5/+7, `test_diarization.py` +1, `test_diarization_independent.py` +3.

## 2. 항목별 판정

| # | 항목 | 판정 | 근거 |
| --- | --- | --- | --- |
| 1 | r1→r2 diff가 G-08(+분할·분모·문서)에 한정되고 제품 4파일이 r1과 같음 | **맞음** | 10파일 sha 비교에서 바뀐 것은 2개뿐이다. 신규 시험 모듈(`6abeab2a…` → `10bbc7cc…`)에는 docstring 한 줄, 모듈 최상위 `_empty_child`, G-08 함수만 더해졌다. 사례 문서(`c909b2a8…` → `dda4766e…`)는 `§G-P13b-b` 절 안에서만 바뀌었다: 머리말 근거 r6·r7, "빈 digest(r2)" 줄, 행 수 8 → 9, G-08 행, `### 4. r2 보강`. 제품 4개(`54fc7a89`·`f92e14a5`·`528dc34a`·`0c9e20d1`)와 나머지 시험 4개는 bytes가 같다. 분할 R1에 complete × `""`를 더하고 분모를 8 → 9(G 7 → 8)로 바꾼 것은 `case-space-r2.md` §1·§2에 있다 |
| 2 | G-08이 부모 `diarize()`로 complete + `""` → CHECKSUM, child 정리, 사본 해제를 결정적으로 단언 | **맞음** | fake child `_empty_child`는 모듈 최상위에 있어 spawn이 import할 수 있다. `reply(config, audio_hash, "")`로 손 dict 8키, `complete: True`를 보낸다. 부모 `parent()`가 `process._worker`를 바꾸고 `provider.diarize(request)`를 부른다. 단언은 다음과 같다: 먼저 `evidence digest == hand_digest(...) != ""`, 다음 `not complete`, turns `()`, `error_code == "DIARIZATION_MODEL_CHECKSUM"`, `_process is None and _bundle is None`. 마지막 `released(sealed)`는 seal 1회, `release_idle() == 0`, `CLOSED`, 폴더 없음을 확인한다. 반복 실행 `g08-rep`은 별도 프로세스 10회를 차례로 돌려 **10/10 PASS**였다(각 1.8~2.1초). main 제품에서는 G-08이 `DIARIZATION_RESULT_INVALID`로 FAIL한다(`base-digest`). 따라서 공허한 행이 아니다 |
| 3 | main + r2 후보에서 관련 모듈 LF·CRLF 통과 | **맞음** | 지정 5모듈을 포함한 관련 11모듈(작성자·p8 목록)을 돌렸다. `cand-lf` **2063/2063**(74.4초), `cand-crlf` **2063/2063**(75.5초, CRLF 변환 파일 444)이다. 둘 다 skip 0이다. 수집 ID는 G13B-A-01~23과 G13B-G-01~08, 31개다. 두 실행 모두 `recoryn`이 해당 tree의 `src`에서 import됐다(`RECORYN_ORIGIN`) |
| 4 | MP8-EMPTY는 G-08에서만 죽음. RC-SKIP은 A-23에서 죽음. 내 변이 | **맞음** | 아래 §3 |
| 5 | 사례 문서 b 절이 main bytes 뒤에만 붙고 행 수가 맞음 | **맞음** | 후보 문서의 앞 133307 bytes가 main 문서(`67a97763…`)와 같다. 덧붙인 부분은 10336 bytes이고 CR은 0이다. 덧붙인 부분의 제목은 `## §G-P13b-b` 하나와 그 아래 `### 1`~`### 4`뿐이다. 행 표는 A-23과 G-01~08로 9행이고, 제목 "새 행 9 = A-23 1 + G 8"과 같다. 수집 ID와도 같다 |

## 3. 변이(각 1회, 관련 11모듈, LF)

| 변이 | 정의 | 결과 | 예상 대조 |
| --- | --- | --- | --- |
| **MP8-EMPTY** | p8 정의 그대로: `if result.complete and result.model_artifact_digest and (` | **KILLED: G-08만**(2062 PASS). 실패 메시지는 `complete=True`인 결과다. 변이 bytes `dd073620…`는 작성자의 `work/mutants/MP8-EMPTY.py`와 같다 | 같음 |
| **MR-LEN**(내 것) | `if result.complete and len(result.model_artifact_digest) == 64 and (` | **KILLED: G-08만**(2062 PASS) | 같음 |
| **MR-INV**(내 것, 지시 예) | `if not result.complete and (` | **KILLED: G-02, G-03, G-07, G-08**(2059 PASS) | 같음. 다른 행이 더 죽을 수 있다는 단서는 실제로 일어나지 않았다 |
| **RC-SKIP** | root 정의(`g-p13b-a/r2-recheck-root/tools/recheck.py`)를 main `ui/models.py`에 적용 | KILLED: A-23, 그리고 연쇄로 `test_inference::test_missing_model_is_safe_child_failure_and_child_is_reusable`(`release_idle()` 1 ≠ 0). 변이 bytes `76a701cd…`는 p8이 기록한 값과 같다 | **예상과 다름**(예상: A-23만) → 진단 실행 |
| RC-SKIP, A-23 제외(진단, 관찰 뒤 추가) | 위와 같은 변이에 `--deselect …[G13B-A-23]` | **2062/2062 PASS**(생존) | — |

- **RC-SKIP 해석.** A-23을 빼면 변이가 살아남는다. 따라서 RC-SKIP을 죽이는 행은 A-23뿐이다.
- test_inference의 실패는 독립된 검출이 아니다. A-23이 실패하면서 정리하지 못한 유휴 사본이 프로세스 전역 레지스트리에 남았다. 뒤에 도는 모듈이 그 사본을 1로 센 것이다(관찰 O-1).
- 작성자와 p8은 manual model 2모듈만 돌려서 이 연쇄가 보이지 않았다.

## 4. 관찰(차단 아님)

- **O-1(시험 격리, a에서 이어진 관행).** A-23은 실패하는 순간 그 사본을 닫지 못한다. 그러면 전역 레지스트리에 SEALED 사본이 남고, 같은 프로세스에서 뒤에 도는 `release_idle() == 0` 단언이 연쇄로 실패한다. a의 A-20·A-21도 같은 구조다(정리를 단언 뒤에 둔다). 통과할 때는 영향이 없다. 회귀가 생기면 실패가 하나 더 보여 원인 진단이 잠깐 흐려질 뿐이다. 필요하면 다음 단위에서 실패 시에도 사본을 닫는 teardown(fixture `finally`)을 둘 수 있다.
- **O-2(시간 의존).** G-08은 G-02·03·07과 같은 패턴이다. child의 `gate.wait(5)`, 부모의 `poll(0.02)` 뒤 `is_alive` 확인을 쓴다. 이론상 부모 스레드가 그 두 호출 사이에서 child 종료 시간보다 오래 멈춰야만 `DIARIZATION_PROCESS_FAILED`가 될 수 있다. 새 위험은 아니고, 10회 반복과 다른 실행 8회에서 G-08은 흔들리지 않았다.

## 5. 정적(보조)

- `ruff check`와 `ruff format --check`(0.15.22, 저장소 설정, `--stdin-filename tests/unit/test_g13b_diarization_digest.py`)를 r2 신규 시험 모듈에 돌렸다. 둘 다 PASS다.
- mypy와 CI 범위 정적 검사는 다시 돌리지 않았다(작성자 `runs/static-lf`).

## 6. 자원(L34)

- 시험 프로세스는 18개(실행 9건, `g08-rep` 10회 포함)이고, 한 번에 하나씩 돌렸다.
- 모든 프로세스 직전에 메모리를 확인했다. 최저값은 RAM 14.94 GB, commit 여유 10.59 GB였다(기준 6 / 2 GB).

## 7. 미검증

- Python 3.11, 원격 CI, 실제 sherpa·onnx·모델 가중치·실음성은 돌리지 않았다.
- 정확 tree 전체 회귀와 coverage 예산은 root gate 몫이다.
- 작성자의 다른 변이 8개(MGb-1·2·5·6·7·8·9, MP9-B1)는 다시 돌리지 않았다(작성자 `r2/runs/m-*`).

## 8. 산출(`build/g-p13b-b/r2-recheck-root/`)

| 경로 | 내용 |
| --- | --- |
| `predictions.md`, `predictions-seal.txt` | 실행 전 예상과 봉인 기록 |
| `tools/recheck.py` | 재확인 실행기(변이 4개 정의 포함) |
| `runs/<label>/` | `cand-lf`, `cand-crlf`, `base-digest`, `g08-rep`(junit 10개), `m-MP8-EMPTY`, `m-MR-LEN`, `m-MR-INV`, `m-RC-SKIP`, `m-RC-SKIP-noA23`. 각각 summary.json, junit, stdout, stderr |
