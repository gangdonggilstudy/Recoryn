**REVIEW_READY — G-P13b c-f(확인 갱신 뒤 live 전사 재개, F 2). 신규 시험 1파일, 제품 변경 0. HEAD 8e4e533에서 LF 3회·CRLF 1회 모두 3/3 PASS이고, 필수 변이 MF-1·MF-4·MF-5는 각 검출 행에서 FAIL해 KILLED다. 구현 중 관찰 1건(OBS-CF-1: 모델 bytes가 바뀐 뒤의 재개 draft가 활성으로 바뀌지 않음)은 root 판단이 필요하다. G11b가 아직 main에 없으므로 공개 시점 HEAD에서 다시 확인해야 한다. 자기 최종 승인 아님.**

# G-P13b c-f 구현 보고(작성자 rcy-claude-pb)

- **배정:** root r62. 계약 작성자 p9, 구현 작성자 pB. 검토는 다른 세션이 한다.
- **기준:** main `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`(X1 공개됨). `git archive`를 blob 단위로 대조한 tree에 후보를 얹었다.
- **입력:**
  - 계약 r2 `contract.md` `ea769387…`, `cases.md` `79b38c94…`
  - 판정 decisions-r1 `3325bf91…`(R1-07, R1-11), decisions-r2 `afd89e5d…`(R2-02)
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 1. 산출

| 파일 | sha256(LF) | 내용 |
|---|---|---|
| `case-space.md` | `ef589d1e…` | 입력 분할·분모 2·oracle·draft를 읽는 곳·필수 변이와 검출 행(코드보다 먼저 쓰고, §3의 draft 읽기만 구현 중 보완) |
| `candidate/tests/ui/test_g13b_live_terms_ui.py` | `b1da3145…`(141줄) | F 2행 + 분모 행 1 |
| `tools/prepare.py` | `f7db7355…` | base archive + 후보(+CRLF, +변이, 진단용 `--candidate`) |
| `tools/prepare_combined.py` | `d5f25bce…` | c-e·c-f와 관련 모듈 5개를 한 세션으로 묶는 결합 회귀 |
| `tools/runner.py` | `333450d6…` | 검토 실행기. TEMP만 `recoryn-pb-p13b-cf`로 바꿨다 |
| `diag/` | — | 진단 변형 생성기(`make_nokeyform.py` `93cec505…`)와 변형 2개. 제출물이 아니다 |

**candidate 파일 집합은 시험 1개다.** 사례 문서 절(`case-space.md` §1~§5)은 c-e와 같은 이유로 넣지 않았다. 배치는 root가 정한다(c-e 절 뒤).

## 2. 구현 요지

- **fixture 재사용.** `tests/ui/test_live_ui.py`를 `live`로 import한다. `ui = live.ui`로 fixture를 그대로 등록하고, helper `emit`·`wait_live`·`confirm_model`·`spin`을 쓴다.
- **가짜 CredentialVault(R1-11).** 모듈의 function 범위 autouse fixture가 `security.CredentialVault`를 가짜로 바꾼다. 읽기는 None이고 쓰기·삭제는 fail이다.
  - 같은 범위에서 autouse가 먼저 만들어지므로 `ui`의 MainWindow보다 앞선다.
  - 행 시작에서 `privacy_panel.vault._backend is fake_vault`를 단언한다. 실측으로 통과했으므로 순서가 실제로 성립했다.
- **시나리오.**
  1. `emit(1 s)` → live → `calls == [0]`, 첫 draft `stream_complete: True`, key `= digest:cpu`
  2. 모델 폴더 변경
     - F-01: `LICENSE` 추가 → `artifact_digest` 같고 `terms_digest` 다름(전제 단언)
     - F-02: `model.bin` 변경 → digest 다름
  3. `emit(3 s)` → tick으로 보류: `_live_blocked`, `MODEL_CONFIRMATION_REQUIRED`, 호출 `[0]` 그대로, 옛 live job 그대로
  4. 새 snapshot 확인 기록 → `retry_live()`. 재실행 확인 대화는 Yes로 답하고, 기본 단추가 No인지 기록한다(선례 `test_live_ui.py:247-251`) → `wait_live`
- **oracle.**
  - 호출: F-01 `[0, 2000]`, F-02 `[0, 0, 2000]`(손 literal)
  - 두 draft의 `stream_scope.config_key`: F-01은 같음, F-02는 다르고 둘째 `= 새 digest:cpu`
  - 둘째 draft: `processed_chunk_ids` = 라이브러리 청크 2개, `resolved_origin_ns == 1_000_000_000`, `stream_complete: True`
  - privacy `config_key("stt")`·`config_key("summary")`는 앞뒤 동일
  - F-01만 둘째 draft가 선택됨(`selected`)을 단언한다

## 3. 구현 중 oracle 보완(검토 요청)

- **첫 시운전(`runs/head-lf-try1`).** 활성 transcript(`active_transcript`)를 "둘째 draft"로 읽었다. F-02가 key 단언에서 FAIL했다. 호출 `[0, 0, 2000]`은 맞았다.
- **진단(`runs/diag-dump`, revision 덤프 변형).** F-02의 활성 transcript는 **첫 draft 그대로**였다(옛 key, 청크 1개).
  - 원인은 `app/ai.py:473-479`(30703fe부터)다. live 결과는 선택된 transcript가 자기 base가 아니면 `expected_active = uuid4().hex`로 게시된다.
  - 그래서 선택이 바뀌지 않고 후보로만 남는다. "Automatic results remain selectable candidates, never replace edits"(같은 파일 `:367`)의 설계다.
- **보완.**
  - 계약 C-c2와 사례 F-02의 기대는 "두 draft의 `stream_scope.config_key`"이고, 활성 여부는 정하지 않는다.
  - 그래서 "draft"를 `list_revisions(session, "transcript")`(생성 순서)의 마지막 `kind == "draft"`로 읽게 고쳤다. 둘째 draft의 revision ID가 첫 draft와 다름도 단언한다.
  - F-01은 자기 base를 이어 쓰므로 선택됨을 단언했다. F-02의 선택 여부는 단언하지 않았다.
  - `case-space.md` §3 "draft를 읽는 곳"에 같은 내용을 적었다. 이 보완이 계약 의도와 맞는지 비작성자 검토를 요청한다.

### OBS-CF-1(root 판단 요청, 제품 변경 없음)

- **현상.** 녹음 중 모델 bytes가 바뀌어 재확인한 뒤 live를 재개한다. 새 job은 두 청크를 모두 다시 전사한다(`[0, 0, 2000]`). 그러나 그 draft는 선택되지 않는다. 활성 transcript는 옛 모델의 1청크 draft로 남는다.
- **영향.** 사용자가 보는 live 전사가 옛 모델 결과에 멈춰 있을 수 있다. 새 draft는 버전 목록의 후보로만 있다.
- **판단.** 선택된 것이 사용자 편집본이 아니라 이전 live draft인 경우까지 이 규칙을 적용하는 것이 의도인지는 판단하지 않았다. 계약 밖이며, 시험은 이 동작을 고정하지 않는다.

## 4. 실행 결과(HEAD 8e4e533 + 후보, 시험 프로세스 한 번에 1개)

| 실행 | 결과 | wall |
|---|---|---|
| `head-lf`, `head-lf-2`, `head-lf-3` | **3 passed** × 3(3.4~3.8 s) | 각 9 s |
| `head-crlf` | **3 passed** | 10 s |
| `combined-lf` | **1,618 passed**(c-e 보고 §3과 같은 실행) | 99 s |

- 정적 검사는 정확 tree 안에서 했다: `ruff check` 통과, `ruff format --check` 통과, compile 통과.

## 5. 필수 변이(HEAD 제품, 정확 문자열 치환 count == 1)

| ID | 주입 위치(8e4e533) | 실패 행 | 첫 실패 단언 | 판정 |
|---|---|---|---|---|
| MF-1 | `ui/ai_bridge.py:858` → `local_result_key(digest + snapshot.terms_digest, device)` | F-01, F-02 | 첫 draft key `== digest:cpu` | **KILLED**(검출 행 F-01) |
| MF-4 | `app/ai.py:400` → `seen = set()` | F-01 | `provider.calls == [0, 2000]`. 실제 `[0, 0]` | **KILLED** |
| MF-5 | `ui/ai_bridge.py:858` → `local_result_key(str(Path(model).absolute()), device)` | F-01, F-02 | 첫 draft key `== digest:cpu`(경로가 key가 됨) | **KILLED**(검출 행 F-02) |

- **span.** 계약 span과 같다: `ai_bridge.py:858`, `app/ai.py:400`
- **효과만으로 검출되는지 진단했다.** MF-1·MF-5는 key 형식 단언에서 먼저 실패한다. 사례 표의 "호출 효과로 검출"을 확인하려고, 두 key 형식 단언을 뺀 진단 변형을 돌렸다(`diag/variant_nokeyform.py`, 제출물 아님).

| 진단 | 결과 |
|---|---|
| `diag-nokey-head` | 3 passed |
| `diag-nokey-MF-1` | F-01만 FAIL: `[0, 0, 2000] != [0, 2000]` |
| `diag-nokey-MF-5` | F-02만 FAIL: `[0, 2000] != [0, 0, 2000]` |

  - 사례 표의 검출 행과 같다.
- **MF-4의 실제 호출 `[0, 0]`.** 예상한 `[0, 0, 2000]`이 아니다. 변이 아래 재개 job이 둘째 청크까지 가지 않은 이유는 조사하지 않았다. 판정에는 영향이 없다.
- **선택 변이 MF-2·MF-3은 돌리지 않았다.**

## 6. 미검증·남은 위험

- **공개 시점 HEAD 재확인.** G11b(`ai_bridge.tick`을 `_selected_tick` + `finally _live_tick`으로 분할)는 아직 main에 없다. 이 시험은 `window._tick()` → `_live_tick` 경로로 보류와 재개를 만든다. G11b 공개 뒤에 다시 확인할 것:
  - 2행 PASS
  - MF-1·MF-4·MF-5 KILLED
  - span(`ai_bridge.py:858`의 줄 이동 여부)
- **ui fixture 대기 상한.** `spin` 기본 5 s를 그대로 쓴다(`test_live_ui.py:23`). 로컬 3회는 안정적이었다. 느린 CI에서의 여유는 측정하지 않았다.
- **privacy `config_key`의 강도.** 이 fixture의 privacy STT·요약 provider 설정은 바꾸지 않았다. 그래서 두 key가 상수일 수 있다. 앞뒤 동일 단언은 "갱신이 privacy 실행 key를 바꾸지 않음"만 본다.
- **전체 suite·coverage·정확 tree CRLF 전체 회귀:** root 공개 게이트(HEAVY)에 남긴다.

## 7. 쓰기 범위

- `build/g-p13b-cf/` 아래와 C: TEMP(`recoryn-pb-p13b-cf`, 정리함)뿐이다.
- 공유 src·tests·docs, 배정표, Git, 자동 메모리에는 쓰지 않았다.
- 미추적 보류 4건은 건드리지 않았다.
