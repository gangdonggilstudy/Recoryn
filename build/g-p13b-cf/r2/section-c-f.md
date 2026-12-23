
## §G-P13b-c-f (확인 갱신 뒤 live 전사 재개, 시험만, 기준 `8e4e533`)

상태: **시험 보강(시험만)**.
- **작성:** 구현 rcy-claude-pb(root 배정 r62), 계약 rcy-claude-p9
- **근거:** 계약 G-P13b r2 §3.3 C-c2와 cases c-f, 판정 `decisions-r1.json` R1-07·R1-11, `decisions-r2.json` R2-02, `decisions-r3.json`(CF-R1-01·CF-R1-02)
- 위의 모든 절은 bytes 그대로 두고 이 절만 추가했다. 제품 변경은 0이다.
- 경우의 수는 코드보다 먼저 봉인했다(`build/g-p13b-cf/case-space.md`). draft를 읽는 곳만 구현 중 보완했고, 아래 §3에 이유가 있다.

### 1. 공백과 행

- **공백(G13R-09 (f)).** T27(`tests/unit/test_manual_models.py:968-985`)은 순수 함수 `local_result_key`(`src/recoryn/ui/ai_bridge.py:281-285`)만 본다. 다음 결선은 시험되지 않았다.
  - 공개 경로의 호출부: `_transcribe`의 `:834`(`digest = snapshot.artifact_digest`)와 `:858`(`key = local_result_key(digest, device)`)
  - base 선택: `app/ai.py:381`(scope)과 `:388-400`(`seen`)
- **신규 모듈.** `tests/ui/test_g13b_live_terms_ui.py`(2행 + 분모 행 1)
- **fixture.**
  - `tests/ui/test_live_ui.py:109-138`의 `ui` fixture를 그대로 쓴다(`ui = live.ui`). 실제 MainWindow·DesktopRecorder, 장치 없는 `Source`, fake `Provider`로 이루어진다.
  - 모듈의 function 범위 autouse fixture가 `ui`보다 먼저 가짜 CredentialVault를 건다(판정 R1-11). 행 시작에서 창의 backend가 그 가짜인지 단언한다.
- **시나리오.**
  1. `emit(1 s)` 뒤 live를 켠다 → `calls == [0]`, 첫 draft `stream_complete: True`(재전송 0의 전제, `app/ai.py:388-397`)
  2. 모델 폴더를 바꾼다(아래 표).
  3. `emit(3 s)` 뒤 tick을 돈다. 보류된다: `_live_blocked`, 상태 `MODEL_CONFIRMATION_REQUIRED`, `calls == [0]` 그대로
  4. 새 snapshot을 확인 기록한다.
  5. `retry_live()`를 부른다. 재실행 질문(기본 단추 No, 1회)에 Yes로 답한다 → `wait_live`

| ID | 모델 폴더 변경 | provider 호출(손 literal) | 두 draft의 `stream_scope.config_key` |
| --- | --- | --- | --- |
| G13B-F-01 | `LICENSE` 추가(artifact digest 같음, terms digest 다름: 전제 단언) | `[0, 2000]`(재전송 0) | 같고, 둘 다 `<갱신 전 artifact digest>:cpu` |
| G13B-F-02 | `model.bin` bytes 변경(artifact digest 다름) | `[0, 0, 2000]`(같은 scope의 base 없음, 선례 `tests/ui/test_live_ui.py:256`) | 다르고, 둘째는 `<새 artifact digest>:cpu` |

- **두 행 공통 기대.**
  - 둘째 draft: `processed_chunk_ids` = 라이브러리 청크 2개, `resolved_origin_ns == 1_000_000_000`, `stream_complete: True`. revision ID는 첫 draft와 다르다.
  - privacy `config_key("stt")`·`config_key("summary")`가 갱신 앞뒤로 같다(판정 R1-07, R2-02).
- **분모.** 결과 key의 두 동치류(terms만 바뀜 = key 같음, bytes 바뀜 = key 다름) = 2다.

### 2. 결과(HEAD `8e4e533`)

| 게이트 | 결과 |
| --- | --- |
| 작성자 LF 3회 / CRLF 1회 | 3/3 × 3 / 3/3(각 약 3.5초) |
| 작성자 결합 회귀(§G-P13b-c-e 2와 같은 실행) | 1,618/1,618 |
| 비작성자 독립 실행(LF, CRLF, 두 tree의 `-W error::ResourceWarning`) | 4회 모두 3/3 |
| 정적(tree 안) | ruff check·format PASS |

| 변이 | 주입(`8e4e533`) | 검출 행 | 판정 |
| --- | --- | --- | --- |
| MF-1 | `ai_bridge.py:858` → `local_result_key(digest + snapshot.terms_digest, device)` | F-01 | KILLED(작성자·검토) |
| MF-4 | `app/ai.py:400` → `seen = set()` | F-01(`[0, 0] != [0, 2000]`) | KILLED(작성자·검토) |
| MF-5 | `ai_bridge.py:858` → `local_result_key(str(Path(model).absolute()), device)` | F-02 | KILLED(작성자·검토) |

- **호출 효과만으로도 검출되는지.** MF-1·MF-5는 key 형식 단언(`<digest>:cpu`)에서 먼저 실패한다. 그 단언을 뺀 진단 변형으로 다시 돌렸다.
  - MF-1: F-01이 `[0, 0, 2000]`으로 실패한다.
  - MF-5: F-02가 `[0, 2000]`으로 실패한다.
  - 둘 다 cases c.2 표와 같다.
- **MF-4의 `[0, 0]`.** 재개 job이 base의 청크를 다시 넣어 coverage unit이 겹친다. 그래서 `DUPLICATE_CONTENT_COVERAGE_UNIT`(`content/store.py:79-80`)으로 job이 FAILED가 된다(비작성자 검토 분석).
- **span.** 계약과 같다(`ai_bridge.py:858`, `app/ai.py:400`).
- **공개 조건과 미검증.**
  - G11b 공개 뒤 HEAD에서 다시 확인한다: 2행 PASS, MF-1·MF-4·MF-5 KILLED, span, 보류·재개가 `_live_tick` 경로에 남는지(판정 `decisions-r3.json` publish)
  - 선택 변이 MF-2·MF-3은 돌리지 않았다.
  - `ui` fixture의 `spin` 기본 5초 상한은 느린 runner에서의 여유를 측정하지 않았다.

### 3. live 결과의 선택 규칙(OBS-CF-1, 현재 의도된 선택 CAS 규칙)

- **규칙.** 자동 live 결과는 **자기가 잇는 선택만 대체한다.**
  - live job은 게시할 때, 지금 선택된 transcript가 자기가 이어 쓰는 base일 때만 `expected_active = base`로 선택 CAS를 건다(`app/ai.py:473-479`).
  - 그 밖에는 맞을 수 없는 `expected_active`로 게시한다. 그래서 CAS가 맞지 않고(`content/store.py:542`), 새 draft는 선택되지 않은 후보로 남는다.
  - 30703fe부터 있는 명시 분기다. G13 전용이 아니다: 결과 scope(config_key·language·origin)가 바뀌는 모든 live 재개에 같다.
- **G13에서 보이는 모습.**
  - 녹음 중 모델 bytes가 바뀌어 재확인하고 live를 재개하면(F-02), 새 job은 두 청크를 모두 다시 전사한다. 그러나 그 draft는 후보다.
  - 활성 transcript와 패널(`ui/content.py:310-314`)은 옛 모델 draft를 계속 보인다.
  - 비작성자 검토가 청크를 하나 더 넣어 확인했다(`[0, 0, 2000, 4000]`). 셋째 draft의 parent는 둘째 draft지만 역시 후보였다. 녹음이 끝날 때까지 이 상태다.
- **손실 없음.**
  - 원본 트랙과 모든 draft가 남고, 후보로 보이므로 선택할 수 있다.
  - 녹음 정지 뒤의 최종 전사는 정상 선택된다. 비 provisional 경로는 활성 revision을 기대값으로 건다(`app/ai.py:365`).
- **시험과의 관계.**
  - c-f는 이 규칙을 고정하지 않는다. "draft"를 활성 transcript가 아니라 `list_revisions(session, "transcript")` 생성 순서의 마지막 `kind == "draft"`로 읽는다.
  - F-01만 둘째 draft가 선택됨을 단언한다. 자기 base를 이어 쓰는 경우이기 때문이다.
- **정책 변경은 별도 후속 DEF-G13B-LIVESEL이다(c-f 밖).** 검토할 안은 "선택된 것이 편집되지 않은 이전 live draft이면 새 scope draft를 따른다"다. 채택하면 `app/ai.py:473-479`를 고치는 S2급 제품 단위다.
