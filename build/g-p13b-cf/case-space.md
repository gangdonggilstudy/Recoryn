# G-P13b c-f 경우의 수 — 확인 갱신 뒤 live 전사 재개(F 2)

- **상태:** 구현 작성자 rcy-claude-pb의 초안이다. 시험 코드보다 먼저 썼다. 자기 최종 승인은 하지 않는다.
- **근거:**
  - 계약 r2: `build/g-p13b-contract/r2/contract.md` `ea769387…` §3.3 C-c2
  - 사례 r2: `cases.md` `79b38c94…` §c-f·§c.2
  - 판정: decisions-r1 `3325bf91…`(R1-07·R1-11), decisions-r2 `afd89e5d…`(R2-02: F-01 key)
- **기준:** main `8e4e533`(X1 공개됨). G11b(`ai_bridge.tick` 분할)는 아직 main에 없다. 공개 시점 HEAD에서 2행 PASS와 변이 KILLED, span(`ai_bridge.py:858`, `app/ai.py:400`)을 다시 확인한다.
- **대상 파일:** 신규 `tests/ui/test_g13b_live_terms_ui.py` 하나. 제품 변경은 0이다.
- **배치 제안:** 이 문서의 §1~§5는 `docs/testing/g13-manual-model-cases.md`에 새 절 `§G-P13b-c-f`로, c-e 절 뒤에 붙인다. 공유 docs 쓰기는 이 배정 범위 밖이다.

## 1. 입력 분할과 분모

| 축 | 값 | 근거 |
|---|---|---|
| 확인 갱신의 원인 | terms만 바뀜(모델 폴더에 `LICENSE` 추가), 모델 bytes가 바뀜(`model.bin` 내용 변경) | 결과 key(`local_result_key`, `ui/ai_bridge.py:281-285`)는 artifact digest와 장치다. terms는 key에 들어가지 않는다(G13 §개정 2). 두 값이 key의 "같음/다름" 두 동치류다 |

- **분모:** **2**(`G13B-F-01` terms, `G13B-F-02` bytes)다. 이 단위는 공개 경로 호출부(`_transcribe` `:834`·`:858`)와 base 선택(`app/ai.py:381`·`:388-400`)의 결선을 본다. 순수 함수 `local_result_key`의 분할은 기존 T27(`tests/unit/test_manual_models.py:968-985`)이 맡는다.
- **전제:** 직전 live draft가 `stream_complete: True`여야 재전송 0이 성립한다(`app/ai.py:388-397`). 행은 이 전제를 단언한다.

## 2. 시나리오(두 행 공통 골격)

1. `tests/ui/test_live_ui.py`의 `ui` fixture(`:109-138`)를 쓴다. 실제 MainWindow, DesktopRecorder, 장치 없는 `Source`, fake `Provider`, 합성 모델 폴더가 있고, 모델은 확인된 상태다.
2. `emit(1 s)` 뒤 live를 켠다. `wait_live` → `calls == [0]`. 첫 draft의 checkpoint가 `stream_complete: True`인지 확인한다.
3. 갱신 전의 `privacy_panel.config_key("stt", session_id=s)`와 `config_key("summary", session_id=s)`를 기록한다.
4. 모델 폴더를 바꾼다.
   - F-01: `LICENSE` 추가. 새 snapshot의 `artifact_digest`는 같고 `terms_digest`는 다르다(행의 전제 단언).
   - F-02: `model.bin` bytes 변경. `artifact_digest`가 다르다.
5. 녹음을 재개하고 `emit(3 s)`, 청크 2개를 기다린다.
6. tick을 돈다. live 요청이 확인 필요로 보류된다:
   - `session in _live_blocked`
   - 상태에 `MODEL_CONFIRMATION_REQUIRED`가 있다
   - `calls == [0]` 그대로다(보류 중 전송 0)
7. 새 snapshot을 확인 기록한다(`confirm_model`, Yes와 확인란).
8. `retry_live()`를 부른다. 재실행 확인 대화는 Yes로 답하고, 그 대화의 기본 단추가 No인지 기록한다. 그다음 `wait_live`한다.

## 3. oracle(손 literal과 직접 관측)

| ID | provider 호출 | 두 draft의 `stream_scope.config_key` | 그 밖 |
|---|---|---|---|
| G13B-F-01 | **`[0, 2000]`**(재전송 0) | 같고, 둘 다 `<갱신 전 artifact_digest> + ":cpu"` | 아래 공통 |
| G13B-F-02 | **`[0, 0, 2000]`**(손 기대: digest가 바뀌면 같은 scope의 base가 없다. 선례 `tests/ui/test_live_ui.py:256`) | 다르고, 둘째는 `<새 artifact_digest> + ":cpu"` | 아래 공통 |

**공통 단언.**
- 둘째 draft:
  - `processed_chunk_ids` = 라이브러리의 청크 2개 ID 집합
  - `resolved_origin_ns == 1_000_000_000`
  - `stream_complete: True`
- privacy의 `config_key("stt")`와 `config_key("summary")`가 갱신 앞뒤로 같다(R1-07, R2-02).
- 재실행 확인 대화는 1회이고 기본 단추는 No다.
- 행 시작에서 창의 vault backend가 모듈의 가짜임을 단언한다(R1-11).

**draft를 읽는 곳.**
- "첫 draft"와 "둘째 draft"는 `store.list_revisions(session, "transcript")`(생성 순서)의 마지막 `kind == "draft"`이다. 활성 transcript(`active_transcript`)를 읽지 않는다.
- 이유: 다른 결과 scope의 live draft는 기존 선택을 대체하지 않고 후보로 남는다(`app/ai.py:473-479`). 그래서 F-02에서는 활성 transcript가 첫 draft 그대로다(구현 중 관측, report OBS-CF-1).
- F-01은 둘째 draft가 선택됨(`selected`)을 단언한다. 자기 base를 이어 쓰는 재개이기 때문이다. F-02의 선택 여부는 계약이 정하지 않아 단언하지 않는다.
- 두 행 모두 둘째 draft의 revision ID가 첫 draft와 다름을 단언한다.

**기대값의 출처.**
- `":cpu"` 접미와 호출 offset은 손 literal이다.
- digest는 행이 만든 snapshot의 관측값이다. 시험이 digest 정규형을 다시 계산하지는 않는다.

## 4. 가짜 CredentialVault(R1-11)

- import한 `ui` fixture는 vault를 바꾸지 않는다. 그래서 이 모듈의 **function 범위 autouse** fixture가 `security.CredentialVault`를 가짜로 바꾼다. 같은 범위에서 autouse가 먼저 만들어지므로 `ui`의 `MainWindow` 생성보다 앞선다.
- 가짜 backend는 읽기에 None을 돌려주고, 쓰기·삭제는 `pytest.fail`이다.
- 실제 Credential Manager 접근은 0이다.

## 5. 필수 변이(대상은 HEAD 제품, span은 `8e4e533`)

| ID | 주입(정확 문자열 치환, count == 1) | 검출 행 |
|---|---|---|
| MF-1 | `ui/ai_bridge.py:858` `key = local_result_key(digest, device)` → `local_result_key(digest + snapshot.terms_digest, device)` | F-01(호출 `[0, 0, 2000]`, key) |
| MF-4 | `app/ai.py:400` `seen = set(old.get(...))` → `seen = set()`(checkpoint 쪽 절반) | F-01(호출 `[0, 0, 2000]`) |
| MF-5 | `ui/ai_bridge.py:858` → `local_result_key(str(Path(model).absolute()), device)` | F-02(호출 `[0, 2000]`) |

- **판정:** 변이마다 검출 행에서 FAIL이어야 KILLED다.
- **제외:** MF-4의 `_live_snapshots` 절반은 등가다(`retry_live`가 `ai_bridge.py:1032`에서 이미 지움, R1-07).
- **선택(실행 안 함):** MF-2(재개 nonce를 scope에 섞음 `app/ai.py:381` → F-01), MF-3(원격 `_execution_key`에 G13 모델 식별자를 섞음 → F-01의 원격 key 단언)

## 6. 실행 계획

- HEAD tree(`git archive 8e4e533` + candidate 1파일)에서 2행 + 분모 행 1을 LF 1회, CRLF 1회 실행한다.
- 변이 3개는 각각 따로 실행한다. 시험 프로세스는 한 번에 1개다.
- 정적 검사는 `ruff check`, `ruff format --check`, compile이다.
- 전체 회귀·coverage는 root의 공개 게이트(HEAVY)다.
