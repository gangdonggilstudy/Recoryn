# G04 / G-P04 미확정 세션 확정·재개: 경우의 수와 계약안

- 배정: G04 / push G-P04, 계약 단계. 작성자는 w5:p7 Claude, 독립 검토자는 w5:p8 Codex다.
- 상태: **IMPLEMENTATION_READY — C00 계약 승인(2026-11-23, §9) 뒤 구현했다. 독립 검토 전이다.** 구현 반영과 계약안과 달라진 점은 §10, 실행 결과는 §11에 있다.
- 기준: commit `0305306e256a39562244f63e42a627fc2e79bde9`. 정본은 [통합 계획](../implementation/v1-gap-plan.md)의 G-P04 행이다. 관련 근거:
  - [G01-A 보고서](../reviews/g01-gap-recording.md)의 G1A-11·G1A-62·G1A-24와 GF-01
  - [G01-A 교차 검토](../reviews/g01-gap-recording-review.md)의 G1A-11 확인과 경계 행
  - [G01-B 교차 검토](../reviews/g01-gap-ai-security-ui-review.md)의 G01BR-08·G01BR-21. F-RECUI01(복구 결과 표시)도 이 단위에 포함한다.
- 아래 행 번호는 모두 위 commit 기준이다.

## 1. 요구와 위험

- 설계 정본([architecture-v1](../architecture-v1.md) `:73`): "프로세스 종료·저장 중단은 `INTERRUPTED`, 복구 후 PAUSED 또는 FINALIZING. 재녹음은 명시적 사용자 동작과 새 epoch로만 시작."
- 복구 화면([architecture-v1](../architecture-v1.md) `:247`, `:251`): 보존된 범위, 누락·불확실 구간, 복구 후 가능한 다음 작업을 보여야 한다. 복구 검토·닫기는 키보드·Narrator 필수 흐름이고, Esc는 허용으로 동작하지 않는다.
- 탐지(G1A-62): 비정상 종료 세션을 탐지해 복구 대상으로 표시해야 한다.
- 위험 **S1**(통합 계획 `:25`): 비정상 종료나 저장 실패로 CREATED·RECORDING·PAUSED·FINALIZING·INTERRUPTED에 남은 세션을 사용자 경로(CLI·UI)로 확정할 수 없다. 원본은 남지만 내보내기·전사가 막힌다. 복구 결과는 `str(dict)`로만 보인다(표시 결함 자체는 S2).

## 2. 현재 동작

### 2.1 상태와 전이

- `SessionState`는 CREATED, RECORDING, PAUSED, FINALIZING, FINALIZED, INTERRUPTED 6개다(`domain/__init__.py:189-195`).
- 전이표(`domain/__init__.py:211-222`)는 이미 다음을 허용한다.
  - CREATED·PAUSED·INTERRUPTED → FINALIZING
  - INTERRUPTED → PAUSED
  - FINALIZING → FINALIZED만 `finalize_session`으로 간다(`storage/library.py:223-224`, `:363-395`).
- DELETE_PENDING은 `SessionState`가 아니다. 삭제 의도(journal·`deleted_sessions`)로 표현된다.
  - `list_sessions`는 삭제 의도를 숨긴다(`library.py:203-212`).
  - `recover_session`은 이때 의사 상태 `"DELETE_PENDING"`을 돌려준다(`:464-473`).
- DB 행 없이 `sessions/<id>/` 폴더만 있는 세션(이하 DIRECTORY_ONLY)은 `list_sessions`에 보이지 않는다. `recover_session`이 CREATED 행을 만들어 채택한다(`:476-482`).

### 2.2 복구

- `recover_session`(`library.py:461-547`)이 하는 일:
  - catalog 밖의 검증된 bundle을 채택한다.
  - staging의 검증된 prefix를 새 ID(`recovered-…`)로 복사·등록한다(`_salvage`, `:416-459`). staging 자체는 바꾸지 않는다.
  - 상태 전환: RECORDING·FINALIZING → INTERRUPTED(`:533-536`). CREATED·PAUSED·INTERRUPTED·FINALIZED는 그대로 둔다.
  - FINALIZED 세션의 catalog 밖 bundle·staging은 채택하지 않는다. 결과에는 "quarantined"로 세지만 파일을 옮기지는 않는다(`:501-504`, `:519-522`).
- 살아 있는 writer는 `has_active_writer`(`chunks.py:43-47`, 같은 프로세스 registry)로만 거부한다(`library.py:474-475`). 이 registry에는 chunk writer가 열려 있는 동안만 올라간다. writer는 첫 블록에 열리고, seal 뒤 다음 블록 전까지는 닫혀 있다(`app/recording.py:180-192`).
- 다른 프로세스는 Library 잠금(`.writer.lock`, `library.py:104-125`)으로 막힌다.

### 2.3 사용자 경로

| 경로 | 현재 | 근거 |
| --- | --- | --- |
| `RecordingService` | 생성자가 항상 새 세션을 만든다. `stop`은 CREATED·RECORDING·PAUSED만 받는다 | `app/recording.py:57`, `:256-257` |
| `DesktopRecorder` | 새 세션 시작만 있다. close는 CREATED·RECORDING·PAUSED만 stop으로 확정하고, INTERRUPTED는 source 종료·writer join만 한다 | `app/desktop.py:67-91`, `:216-222` |
| CLI | `inspect`·`recover`·`export`·`delete`·`list`. 확정 명령이 없다. export는 FINALIZED만 받는다 | `cli.py:47-51`, `:116-122`, `:290-291` |
| UI | "복구 검토"는 `recover_session` 결과를 `str(result)`로 보이고 경고 한 줄을 띄운다. 확정 동작이 없다. 시작 시 탐지가 없다 | `ui/main.py:166`, `:406-418`, `:378-386` |
| 전사 | 비임시 전사는 FINALIZED를 요구한다. 청크가 0개면 `TRANSCRIPTION_AUDIO_EMPTY`로 거부한다 | `app/ai.py:190-199` |

### 2.4 이번 계약 단계에서 새로 찾은 반례 G04-CE1(S2)

- 내용: 같은 프로세스의 녹음이 진행 중일 때 chunk writer가 없는 순간에 `recover_session`을 부르면, 살아 있는 녹음이 INTERRUPTED가 된다. 이후 결과:
  - 블록은 계속 수락·등록된다.
  - `stop`은 `STOP_REQUIRES_ACTIVE_SESSION`으로 거부된다.
  - 세션은 사용자 경로로 확정할 수 없는 INTERRUPTED에 남는다.
- UI 재현 경로: "복구 검토" 버튼은 녹음 중에도 눌린다. `operation`은 busy일 때만 막기 때문이다(`ui/main.py:258-262`).
- probe(OS TEMP, 장치·모델 없음): `C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\d9354f5a-75d0-44dc-8069-db32589569d1\scratchpad\g04probe\probe_live_recover.py`
- 실행 결과:

  ```json
  {"before": "RECORDING", "accepting_before": true, "recover_state": "INTERRUPTED", "accepting_after_recover": true, "submit_after_recover": true, "stop": "STOP_REQUIRES_ACTIVE_SESSION", "final_state": "INTERRUPTED", "chunks": 1}
  ```

- 원본은 보존된다. 하지만 사용자가 녹음 중 복구 검토를 누르면 녹음이 정상 정지할 수 없게 된다. 계약 §3.2의 live 보유자 검사로 닫는다.

## 3. 계약안(승인 요청)

### 3.1 Library 공개 API

모든 신규 인자는 keyword-only다. 기존 메서드의 기존 인자·반환 키는 바꾸지 않는다.

```python
class LiveOwner(Protocol):
    def is_live(self) -> bool: ...

def register_live_owner(self, session_id: str, owner: LiveOwner) -> None:
    """Weakly remember the in-process owner of a session. A dead reference is not live."""

def unfinished_sessions(self) -> list[dict[str, Any]]:
    """Read-only inventory of sessions a user may need to finalize."""

def finalize_unfinished(self, session_id: str, *, expected_version: int | None = None) -> dict[str, Any]:
    """Recover, then seal an unfinished session; idempotent for FINALIZED."""
```

**`unfinished_sessions()`**
- 읽기 전용이다. DB·파일·`storage_events`에 쓰지 않고, DIRECTORY_ONLY에 행을 만들지 않는다.
- 각 항목의 키:
  - `session_id`
  - `state`: CREATED / RECORDING / PAUSED / FINALIZING / INTERRUPTED / DIRECTORY_ONLY
  - `state_version`: DIRECTORY_ONLY면 `None`
  - `live`: bool
  - `catalog_chunks`
  - `staging_entries`
  - `uncatalogued_bundles`
- 제외: FINALIZED, 삭제 의도(DELETE_PENDING·DELETED_LOCAL tombstone).
  - **삭제 대기 목록은 G-P05 범위**라서 이 API에 넣지 않는다.
- 이름이 identifier 규칙에 맞지 않는 폴더는 건너뛰고 따로 센다. 이 개수는 반환 dict와 구분된 `inventory_warnings`로 돌려준다. 정확한 형태는 구현 때 정하고 검토로 고정한다.
- 삭제 기록이 없거나 손상되면 `list_sessions`와 같게 `ValidationError`로 실패한다(fail closed).

**`finalize_unfinished(session_id, *, expected_version=None)`**

한 번의 `root_mutex` 구간에서 아래 순서로 처리한다.

1. **거부 검사**(이 순서로 확인하고, 상태와 파일은 바꾸지 않는다)
   - 삭제 의도가 있으면 `StateConflict("DELETE_PENDING")`
   - 살아 있는 보유자나 writer가 있으면 `StateConflict("SESSION_LIVE")`
   - DB 행도 폴더도 없으면 `KeyError`
2. **이미 FINALIZED면** 복구 보고만 만들고 `already_finalized=True`로 돌려준다.
   - `state_version`·`finalized_chunks`·FINALIZED 사건은 바꾸지 않는다.
   - `expected_version`은 비교하지 않는다. 결과가 사용자의 의도와 같기 때문이다.
3. **버전 비교:** `expected_version`이 주어졌는데 복구 전 `state_version`과 다르면 `StateConflict("STALE_SESSION_VERSION")`.
4. **복구:** `recover_session`을 실행한다. staging을 살리고 고아 bundle을 채택한다. RECORDING·FINALIZING은 INTERRUPTED가 된다.
5. **확정:** CREATED·PAUSED·INTERRUPTED면 FINALIZING으로 전이한 뒤 `finalize_session`을 호출한다. FINALIZING이면 4단계에서 INTERRUPTED가 됐으므로 같은 경로를 탄다.
6. **반환 dict 키:** `session_id`, `state="FINALIZED"`, `already_finalized`, `previous_state`, `recovery`(4단계 보고), `chunk_count`, `frame_count`, `manifest_sync_pending`.

부분 실패는 다음과 같이 처리한다.
- 4단계 뒤 5단계가 실패하면 상태는 INTERRUPTED나 FINALIZING에 남고 예외가 올라간다. 확정됐다고 보고하지 않는다(G1A-24와 같다). 다시 호출하면 이어서 진행한다.
- manifest 쓰기만 실패하면 기존 `finalize_session`처럼 FINALIZED와 `manifest_sync_pending=True`를 돌려준다.

**`recover_session` 변경(추가만)**
- live 보유자가 있으면 `StateConflict("SESSION_LIVE")`로 거부한다. G04-CE1을 닫는 변경이다.
  - 기존 `has_active_writer` 거부는 메시지를 포함해 그대로 둔다.
- 반환 dict에 키 두 개를 추가한다. 기존 키와 그 의미, 개수 세는 법은 바꾸지 않는다.
  - `previous_state`: 복구 전 상태
  - `details`: 항목별 목록. 각 항목은 `kind`(bundle/staging), `source`(디렉터리 이름), `status`, `chunk_id`(있을 때), `frames`, `tail_bytes`(staging에서 채택하지 않은 바이트 수)를 가진다.
- `status` 닫힌 집합: `ADOPTED`, `RECOVERED`, `TAIL_NOT_ADOPTED`, `INVALID`, `CANDIDATE_NOT_ADOPTED`, `ALREADY_RECOVERED`.
  - `ALREADY_RECOVERED`는 FINALIZED 세션의 staging 중 같은 복구 ID의 chunk가 이미 확정 목록에 있는 경우다. staging을 읽기만 해서 판정한다.
  - 지금은 이런 staging도 매번 "quarantined"로 세서, 확정 뒤 재복구가 격리처럼 보인다. 기존 개수는 유지하고 표시만 바로잡는다.

**live 판정**
- 아래 둘 중 하나면 live다.
  - `has_active_writer`
  - 등록된 보유자의 `is_live()`가 참
- `RecordingService.is_live()`는 `self._accepting`(입력 수락 중)이거나 writer thread가 살아 있을 때 참이다.
- 저장 실패로 INTERRUPTED가 되고 writer가 끝난 서비스는 live가 아니다. 그래서 기존 `tests/integration/test_app_service.py::test_threshold_seal_failure_releases_writer_and_preserves_prefix`가 `join_writer` 전에 복구하는 흐름이 그대로 통과한다.
- 다른 프로세스는 Library 잠금이 막으므로 파일 잠금을 따로 두지 않는다.

### 3.2 RecordingService·DesktopRecorder

- **`RecordingService`(`app/recording.py`):**
  - `create_session` 직후 `library.register_live_owner(session_id, self)`를 호출한다(약한 참조).
  - 위 정의의 `is_live()`를 더한다. 그 밖의 동작은 바꾸지 않는다.
- **`DesktopRecorder`(`app/desktop.py`):** **이 단위에서 바꾸지 않을 것으로 예상한다.**
  - 현재 세션이 저장 실패로 INTERRUPTED일 때 UI가 확정하려면, 삭제 흐름(`ui/main.py:454-458`)처럼 먼저 `recorder.close()`(source ack, writer join) 후 `recording=None`으로 정리하고 확정한다.
  - 재개를 이 단위에 넣으면(§9 결정 1의 대안 B) 이 파일도 쓰기 범위에 들어간다.
- **재개(기존 세션 attach와 새 epoch): 이 단위에서 제외할 것을 권장한다(§9 결정 1).** 이유:
  1. `app/media.py:110-122`는 세션 전체 `capture_mono_ns`의 최솟값 하나를 공통 origin으로 써서 epoch 사이를 뺀다. 다른 프로세스·재부팅의 monotonic 시계는 서로 무관하다. 그래서 재개한 세션의 전사·화자 구분·clip 시각이 조용히 틀어진다. 이는 GF-06(clock domain, G1A-39)의 범위다.
  2. `_drain`은 `capture_health`를 이번 서비스의 기록(`{"epochs": self._history}`, `app/recording.py:227`)으로 덮어쓴다. `DesktopRecorder._persist_backend_health`도 이번 실행의 `backend_events`로 덮어쓴다(`app/desktop.py:180-186`). attach하면서 이전 기록을 합치지 않으면 첫 drain에서 이전 실행의 건강 정보가 사라진다.
  3. S1의 원인(내보내기·전사 차단)은 확정 경로만으로 닫힌다. 설계는 "PAUSED **또는** FINALIZING"이다. 재개는 PARTIAL로 남기고 GF-06과 한 단위로 다룬다.
- 같은 프로세스 안의 일시정지·재개(PAUSED live)는 지금 그대로 동작한다.

### 3.3 CLI(`cli.py`)

| 명령 | 출력(JSON 한 줄) | 종료 코드 |
| --- | --- | --- |
| `recoryn finalize <session_id>` | `finalize_unfinished` 반환 dict(`recovery` 포함, 경로 없음) | 성공 0. 이미 FINALIZED여도 0이고 `already_finalized: true` |
| `recoryn list --unfinished` | `unfinished_sessions()` 목록 | 0 |
| 위 두 명령의 거부·오류 | `{"error": <예외 타입>, "code": <닫힌 코드>, "message": "Operation failed; media preserved"}` | 1 |

- 닫힌 코드: `SESSION_LIVE`, `DELETE_PENDING`, `STALE_SESSION_VERSION`, `NOT_FOUND`, `STATE_CONFLICT`(그 밖의 상태 충돌), `STORAGE_ERROR`(OSError·sqlite3.Error·ValidationError).
  - 예외 메시지 원문은 출력하지 않는다(`cli.py:305-308`의 원칙 유지).
  - 유지보수 control 거부 우선(G-P09b AM): CLI 공용 except에서 a-2b store 층 control 거부(`StateConflict(code)`, `args == (code,)`, code ∈ {`MAINTENANCE_RESUME_REQUIRED`, `MAINTENANCE_CONTROL_UNAVAILABLE`, `MAINTENANCE_BUSY`})는 이 목록의 갈래 code보다 앞이고, 그 세 값으로 `code` 칸을 낸다. `guidance` 칸은 이 세 값과만 함께 나온다. exit 1과 `error`·`message`는 그대로다.
- `code` 키는 이 두 명령에만 붙인다. 기존 명령의 출력은 바꾸지 않는다.
  - **예외(GF-14, `docs/testing/gf14-sync-root-cases.md` §8):** 라이브러리 루트가 거부되면(네트워크·없는 드라이브·동기화 폴더·링크) 모든 명령이 `Library` 생성 전에 끝난다. 출력은 `{"error": "ValidationError", "message": "Operation failed; media preserved", "code": "STORAGE_ROOT_*", "hint": <고정 문구>}`이고, 동기화 폴더면 닫힌 `evidence`(K1~K4 kind)가 더해진다. 이 `code`는 lane별 code 함수보다 먼저 정해진다. 종료 1이다.
- `recover`·`export`·`inspect`·`list`(옵션 없음)·`delete`의 동작과 출력은 그대로다.
  - `recover` 결과에는 §3.1의 추가 키 두 개가 함께 나온다.
  - export는 계속 FINALIZED만 받는다. 확정 전 내보내기 거부는 회귀 행으로 둔다.
- 기각한 대안: `recover --finalize`. 복구(검증된 데이터 채택)와 확정(이후 추가 녹음 불가, 되돌릴 수 없음)은 의미가 다르므로 동사를 분리한다. `finalize`는 내부에서 복구를 먼저 실행한다.

### 3.4 UI(`ui/main.py`, F-RECUI01)

**시작 시 탐지(G1A-62)**
- `refresh_sessions` 안에서 `unfinished_sessions()`를 동기로 읽는다. DB 질의와 `sessions/` 한 단계 나열뿐이다.
- 새 라벨 `recovery_status`(접근 이름 "미확정 세션 안내")에 다음을 표시한다: "이전 실행에서 확정되지 않은 세션 N건이 있습니다. 목록에서 선택해 ‘복구 검토’ 또는 ‘세션 확정’을 고르세요. 자동으로 바꾸지 않습니다."
  - live 항목은 세지 않는다.
- 자동 복구·자동 확정은 하지 않는다.
- 기존 `warning` 라벨 문구와 busy 상태는 건드리지 않는다. 시작 때 operation을 띄우면 busy가 되어 직후의 사용자 동작을 막기 때문이다(`ui/main.py:261-262`).

**목록**
- 미확정 항목에는 상태 코드와 함께 "미확정"을 붙인다. 예: `INTERRUPTED · 미확정  ab12…`
- DIRECTORY_ONLY 항목은 DB 세션 뒤에 `폴더만 있음 · 복구 필요  ab12…`로 덧붙인다. 기존 시험의 `setCurrentRow(0)`가 가리키는 첫 행은 바뀌지 않는다.
- DIRECTORY_ONLY를 선택하면 `get_session`의 KeyError 없이 inventory 정보만 보인다. AI 패널 선택(`ai_bridge.selection`)은 부르지 않는다.

**복구 검토**
- 결과를 `str(dict)`가 아니라 새 read model(§3.5)로 구조화해 보여 준다.
  - 복구 전후 상태
  - 보존 범위: 트랙·epoch별 청크 수와 시간
  - 이번 복구: 채택·복원·격리 수
  - 누락·불확실: 채택하지 않은 끝부분 바이트, 손상 항목, catalog에는 있는데 파일이 없는 청크, 건강 기록이 없는 epoch(유실 누계 "알 수 없음")
  - 후보: 확정 목록 밖에 보존된 것
  - 다음 행동
  - 마지막 줄: "중단·누락 구간은 복원되지 않습니다."
- `SESSION_LIVE` 거부는 "녹음 중인 세션은 정지 후 복구할 수 있습니다"로 보인다.

**세션 확정**
- 새 버튼이다(접근 이름 "선택한 미확정 세션을 확정").
- 사용 가능 조건: busy가 아니고, 선택 항목이 미확정(DIRECTORY_ONLY 포함)이며, live가 아니다. 현재 녹음기 세션이면 INTERRUPTED일 때만 가능하다. 현재 녹음기의 PAUSED는 기존 "정지"를 쓴다.
- 누르면 확인 대화상자를 띄운다. 기본값은 "아니요"이고, Esc는 "아니요"다.
  - 문구: "확정하면 이 세션에 더 녹음할 수 없습니다. 검증되지 않은 끝부분과 중단 구간은 복원되지 않습니다. 확정할까요?"
- 승인하면 operation으로 `finalize_unfinished(session_id, expected_version=<표시한 버전>)`을 호출한다.
  - 현재 녹음기의 INTERRUPTED 세션이면 먼저 `recorder.close()` 후 `recording=None`으로 정리한다.
- 완료되면 구조화한 결과와 다음 행동(내보내기·전사 가능)을 보이고 목록을 새로 고친다.
- `STALE_SESSION_VERSION`이면 목록을 새로 고치고 다시 확인하라고 안내한다.

**접근성**
- 대화상자를 닫으면 초점이 목록으로 돌아간다.
- 결과 텍스트는 기존 `details`(읽기 전용 QPlainTextEdit)에 줄 단위로 넣어 Narrator가 읽을 수 있게 한다.
- 실제 Narrator 판독은 외부 게이트(E02)로 남긴다.

**바꾸지 않는 것**
- `ui/ai_bridge.py`·`ui/privacy.py`(G-P02), 삭제 대기 표시(G-P05)는 바꾸지 않는다.

### 3.5 read model(신규 `src/recoryn/app/recovery.py`)

Qt 없는 순수 함수다. UI가 이를 쓰고, 단위 시험이 직접 검사한다.
- `describe(code) -> (category, label)`
  - 경고 코드를 닫힌 표로 분류한다. 분류는 보존·누락·후보·불명·정보다.
  - 모르는 코드는 "불명"으로 둔다. 원문 코드도 함께 보인다.
- `recovery_view(result, chunks, health) -> RecoveryView`
  - 보존 범위를 계산한다.
  - `capture_health["epochs"]`에 없는 epoch는 유실 누계를 0이 아니라 "알 수 없음"으로 둔다. 비정상 종료 실행은 drain 때만 쓰는 건강 기록을 남기지 못하기 때문이다(GF-05 범위).
- `next_actions(state, *, live) -> tuple[str, ...]`: 상태별 다음 행동을 닫힌 표로 돌려준다(§4.3).
- 새 파일을 두는 이유:
  - `ui/main.py`에 두면 offscreen Qt 없이 시험할 수 없다.
  - `app/desktop.py`는 녹음 제어 책임이라 섞지 않는다.

### 3.6 상태 전이 표 변경과 기존 호출자 영향

- **전이표(`domain/__init__.py:211-222`)는 바꾸지 않는다.** 필요한 전이(CREATED·PAUSED·INTERRUPTED → FINALIZING → FINALIZED)가 이미 있다. 새 `SessionState` 값(예: RECOVERED)도 만들지 않는다.

| 호출자 | 영향 |
| --- | --- |
| `RecordingService` 사용처 전부(앱·시험·CLI simulate) | 생성 시 live 보유자를 등록하는 것 말고는 바뀌지 않는다 |
| `recover_session` 호출자(CLI `recover`, UI 복구 검토, 시험) | live 보유자가 있을 때만 새 거부. 반환 dict에 키 2개 추가. 기존 시험 중 반환 dict 전체를 비교하는 곳은 없다(`grep` 확인, `test_storage.py:325`는 `warnings` 키만 비교) |
| `tests/unit/test_storage.py::test_recovery_prefix_is_new_id_and_repeat_is_idempotent` | 복구 뒤 INTERRUPTED를 기대한다. `recover_session`의 상태 의미를 바꾸지 않으므로 그대로 통과해야 한다. 확정은 별도 API다 |
| `tests/integration/test_app_service.py::test_threshold_seal_failure_releases_writer_and_preserves_prefix`, `tests/e2e/test_recording_control.py::test_rotation_failure_releases_writer_for_prefix_recovery` | 저장 실패 뒤 서비스가 live가 아니므로 그대로 통과해야 한다 |
| `ui/main.py` 기존 시험(`setCurrentRow(0)`, `warning` 문구 검사) | 목록 첫 행과 `warning` 문구가 바뀌지 않게 설계했다. 회귀로 확인한다 |
| `content/store.py`·`app/ai.py`(G-P03), `ui/ai_bridge.py`·`ui/privacy.py`(G-P02) | 쓰지 않는다. 전사 수락 행은 `app/ai.py`를 읽기만 하는 시험으로 확인한다 |

### 3.7 쓰기 범위(구현 단계 예정)

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/storage/library.py` | `register_live_owner`, `unfinished_sessions`, `finalize_unfinished`, `recover_session`의 live 거부와 키 2개 추가 |
| `src/recoryn/app/recording.py` | live 보유자 등록, `is_live()` |
| `src/recoryn/app/recovery.py`(신규) | read model |
| `src/recoryn/cli.py` | `finalize`, `list --unfinished`, 두 명령의 닫힌 오류 코드 |
| `src/recoryn/ui/main.py` | 시작 탐지 라벨, 목록 표시, 구조화한 복구 결과, 세션 확정 버튼·확인 대화상자, 사용 가능 조건 |
| `tests/unit/test_unfinished_sessions.py`(신규) | 상태×동작 표, 상태열 모델, 값 검증, read model |
| `tests/integration/test_unfinished_recovery.py`(신규) | 원인별 kill·실패 → 복구 → 확정 → 내보내기, 경쟁 순서 |
| `tests/e2e/test_cli_finalize.py`(신규) | CLI 전체 흐름 |
| `tests/ui/test_recovery_ui.py`(신규) | UI 행 |
| `docs/testing/g04-unfinished-session-cases.md` | 이 문서(결과 갱신) |

- 쓰지 않는 파일: `app/desktop.py`(재개 제외 시), `domain/__init__.py`, `content/store.py`, `app/ai.py`, `ui/ai_bridge.py`, `ui/privacy.py`.
- 기존 시험 파일은 수정하지 않는다. `test_process_crash.py`의 자식 프로세스 helper는 import하지 않고 새 파일에 작게 다시 쓴다. 시험 모듈 사이 import는 `--import-mode=importlib`에서 불안정하기 때문이다.

### 3.8 대안과 기각 사유

1. **재개를 이번에 포함(§9 결정 1의 대안 B):** attach 때 `capture_health`의 이전 `epochs`·`backend_events`·`native_formats`를 합치고, 실행 경계를 기록해 media가 실행을 넘는 차감을 거부하게 한다. 사실상 GF-06의 일부를 끌어오는 것이고 `app/desktop.py`·`app/media.py`까지 범위가 커진다.
2. **시작 시 자동 복구·자동 확정:** 확정은 되돌릴 수 없고, 탐지는 표시만 요구된다. 그래서 기각했다.
3. **항목별 채택·격리 선택 UI:** 채택은 검증된 데이터의 append-only 등록이라 원본을 바꾸지 않는다. 격리는 지금도 "제자리에 둠"이다. 선택지가 보존을 늘리지 않으므로 기각했다. 후보는 표시만 한다.
4. **세션별 파일 잠금으로 live 판정:** 프로세스 사이는 이미 Library 잠금이 배타적이다. 프로세스 안 registry로 충분하다.
5. **확정 뒤 staging 정리:** 채택하지 않은 끝부분 바이트는 staging에만 있다. 정리는 보존 정책(G-P14) 범위다. 이 단위는 남기고 보고만 한다.
6. **DIRECTORY_ONLY 삭제 지원:** 지금 `delete_session`은 행이 없으면 NOT_FOUND를 돌려주고 폴더를 지우지 않는다(`library.py:556-557`). 삭제 의미를 바꾸는 일이므로 이 단위에 넣지 않는다. UI는 "복구 후 삭제"로 안내한다(§9 결정 5).

## 4. 경우의 수

### 4.1 차원과 동치류

| 차원 | 동치류 | 크기 |
| --- | --- | ---: |
| S: 동작 시점 세션 상태 | CREATED(이전 실행) / RECORDING(이전 실행) / RECORDING(live) / PAUSED(이전 실행) / PAUSED(같은 프로세스, live 아님) / FINALIZING(이전 실행) / INTERRUPTED(이전 실행) / INTERRUPTED(같은 프로세스 저장 실패, live 아님) / FINALIZED / DELETE_PENDING / DIRECTORY_ONLY / NOT_FOUND | 12 |
| A: 동작 | 확정 / 재개 / 내보내기 / 전사 요청(비임시) / 삭제 / 재복구 | 6 |
| K: 원인(통합) | 프로세스 kill 8(K1~K8) / 저장 실패 4(F1~F4) / 장치 시작 실패 2(D1~D2) | 14 |
| V: 값 | session_id 6 / expected_version 7 | 13 |

### 4.2 분모

| 집합 | 정의 | 분모 |
| --- | --- | ---: |
| T 상태×동작 | S×A 전수. 거부해야 하는 행을 빼지 않는다 | 72 |
| I inventory | S 각 상태가 `unfinished_sessions`에 나오는지·`live` 표시 | 12 |
| K 원인 사슬 | 각 원인 → 재복구 → 확정 → 재확정 → 내보내기 → 재복구. O1~O7을 한 행에서 모두 확인 | 14 |
| Q 상태열 | 시작 상태 {CREATED, RECORDING, PAUSED, FINALIZING, INTERRUPTED}(모두 이전 실행) × {재복구, 확정, 내보내기}의 길이 1~3 명령열(3+9+27=39) | 195 |
| H 경쟁 | §4.5 | 10 |
| V 값 검증 | session_id {정상, "", "../x", NUL 포함, 256자 초과, 문자열 아님} + expected_version {None, −1, 현재, 현재+1, 현재−1, True, 1.0} | 13 |
| R read model | 경고 코드 9(INVALID_BUNDLE, INVALID_STAGING, STAGING_TAIL_NOT_ADOPTED, MISSING_OR_INVALID_CATALOG_MEDIA:<id>, FINALIZED_ORPHAN, FINALIZED_STAGING, MANIFEST_SYNC_PENDING, DELETION_INTENT, 모르는 코드) + 건강 기록 유무 2 + 다음 행동 12 | 23 |
| U UI | U1 시작 탐지, U2 구조화 표시, U3 버튼 사용 가능 조건 10, U4 확인 대화상자 2(기본값, Esc), U5 확정 뒤 내보내기, U6 DIRECTORY_ONLY 선택, U7 live 복구 거부 | 17 |
| C CLI e2e | C1 `list --unfinished`, C2 `finalize` 2회(성공·이미 확정), C3 거부 2(DELETE_PENDING, NOT_FOUND), C4 자식 kill → `recover` → `finalize` → `export` | 5 |
| **합계** | | **361** |

- S×A×K의 형식상 곱은 12×6×14 = 1008이지만, K는 특정 시작 상태·중단 지점으로 정의한 원인 사슬이다. 이 곱을 실행 가능한 조합 F라고 확정하지 않는다. T의 상태×동작72와 K의 원인 사슬14는 서로 다른 가족이며 같은 3축 tuple 집합의 부분집합으로 정의하지 않았다.
- **S×A×K 전수는 하지 않았고 원인별 상태·동작의 교차 coverage는 계수하지 않았다.** 1008에서 서로 다른 가족72·14를 빼 누락 조합 수로 쓰지 않는다. 선언 가족의 합361과 실행 node365(별도 manifest4 포함)는 유지한다. 원인 무관 가정과 구성 불가능/실행 생략은 독립 검토의 한계다.
- U3 사용 가능 조건 10행: 다른 세션 7개(CREATED, RECORDING 이전 실행, PAUSED 이전 실행, FINALIZING, INTERRUPTED, FINALIZED, DIRECTORY_ONLY) + 현재 녹음기 세션 3개(RECORDING live, PAUSED live, INTERRUPTED live 아님). 기대값은 각각 사용 가능, 사용 가능, 사용 가능, 사용 가능, 사용 가능, 불가, 사용 가능 / 불가, 불가, 사용 가능이다.

### 4.3 T 상태×동작 기대 결과(손으로 쓴 표)

약어: 허용 → 결과 상태, 거부 → 코드(상태·파일 불변).

| S \ A | 확정 | 재개 | 내보내기 | 전사 요청 | 삭제 | 재복구 |
| --- | --- | --- | --- | --- | --- | --- |
| CREATED(이전) | 허용 → FINALIZED. 청크 0개 허용(기존 stop과 같다) | 경로 없음 | 거부: 미확정 | 거부: `TRANSCRIPTION_REQUIRES_FINALIZED_AUDIO` | 기존대로 DELETED_LOCAL | 허용, CREATED 유지, 채택 |
| RECORDING(이전) | 허용 → 복구로 INTERRUPTED → FINALIZED | 경로 없음 | 거부 | 거부 | 기존대로 | 허용 → INTERRUPTED. 두 번째부터 불변 |
| RECORDING(live) | **거부 `SESSION_LIVE`** | 기존 규칙: `RESUME_REQUIRES_PAUSED` | 거부 | 거부 | 기존대로(UI는 녹음기 close 뒤 삭제) | **거부 `SESSION_LIVE`**(G04-CE1) |
| PAUSED(이전) | 허용 → FINALIZED | 경로 없음 | 거부 | 거부 | 기존대로 | 허용, PAUSED 유지 |
| PAUSED(같은 프로세스) | API 허용 → FINALIZED(정지와 같은 결과). UI 버튼은 불가, "정지" 사용 | 기존 재개 허용(새 epoch) | 거부 | 거부 | 기존대로 | 허용, PAUSED 유지 |
| FINALIZING(이전) | 허용 → INTERRUPTED → FINALIZED | 경로 없음 | 거부 | 거부 | 기존대로 | 허용 → INTERRUPTED |
| INTERRUPTED(이전) | 허용 → FINALIZED | 경로 없음 | 거부 | 거부 | 기존대로 | 허용, 불변 |
| INTERRUPTED(같은 프로세스) | 허용 → FINALIZED(UI는 녹음기 close 먼저) | 현재 녹음기의 `resume`도 기존 규칙으로 거부: `RESUME_REQUIRES_PAUSED` | 거부 | 거부 | 기존대로 | 허용, 불변 |
| FINALIZED | 허용, **no-op** `already_finalized=True`, 사건·버전 불변 | 경로 없음 | 허용, 완료 표식 `export.json` | 청크 ≥1이면 수락. 0이면 `TRANSCRIPTION_AUDIO_EMPTY` | 기존대로 | 허용, 상태·목록 불변, 후보만 보고 |
| DELETE_PENDING | **거부 `DELETE_PENDING`** | 경로 없음 | 거부(삭제 의도) | 거부(삭제 의도) | 기존 재시도 | 허용, 의사 상태 DELETE_PENDING 반환(기존) |
| DIRECTORY_ONLY | 허용 → CREATED 행 생성·채택 → FINALIZED | 경로 없음 | 거부: `KeyError` | 거부: `KeyError` | **기존: NOT_FOUND, 폴더 유지**(§3.8 6번) | 허용 → CREATED 행 생성 |
| NOT_FOUND | 거부 `KeyError`(CLI `NOT_FOUND`) | 경로 없음 | 거부 | 거부 | 기존: NOT_FOUND | 거부 `KeyError` |

- "경로 없음"(구현 반영): 기존 세션에 붙어 재개하는 사용자 경로가 없다는 뜻이다.
  - 시험은 CLI에 `resume` 하위 명령이 없음(argparse 종료 코드 2)과 상태·파일 불변으로 확인한다.
  - UI의 일시정지/재개 버튼은 원래부터 현재 녹음기 세션에만 작동한다(`ui/main.py`의 `pause_resume`). 이 단위는 그 버튼을 바꾸지 않았다.
  - 재개는 C00 결정 1에 따라 GF-06과 한 단위로 다룬다.
- "기존대로" 삭제 행은 G-P05 경계라서, 지금 동작을 회귀 oracle로 고정만 한다.
- **I inventory 기대값:**
  - 나옴: CREATED, RECORDING(이전), PAUSED(이전), FINALIZING, INTERRUPTED(두 종류), DIRECTORY_ONLY
  - 나오되 `live=True`: RECORDING(live)
  - 나오되 `live=False`: PAUSED(같은 프로세스). UI 탐지 라벨은 현재 녹음기 세션을 세지 않는다.
  - 안 나옴: FINALIZED, DELETE_PENDING, NOT_FOUND
  - 위 판정은 구현의 전이표를 import하지 않고 이 표 literal로 둔다.
- **R 다음 행동 기대값**(`next_actions`):
  - 미확정이고 live 아님: (복구 검토, 세션 확정, 세션 삭제)
  - live: (정지 후 가능)
  - FINALIZED: (내보내기, 전사 요청, 세션 삭제)
  - DIRECTORY_ONLY: (복구 검토, 세션 확정)
  - DELETE_PENDING: (삭제 대기 재시도). 재시도 목록과 UI는 G-P05 범위다
  - NOT_FOUND: ()

### 4.4 K 원인 사슬

| ID | 원인 | 사슬 시작 상태 | 손계산 보존 프레임 |
| --- | --- | --- | --- |
| K1 | payload fsync 3회 뒤 kill(기존 phase) | RECORDING | 8 |
| K2 | journal fsync 3회 뒤 kill(기존 phase) | RECORDING | 12 |
| K3 | bundle 게시 뒤, catalog 전 kill(기존 phase) | RECORDING | 12 |
| K4 | catalog commit 뒤 kill(기존 phase) | RECORDING | 12 |
| K5 | 정지 경로에서 FINALIZING commit 뒤, 확정 commit 전 kill | FINALIZING | 12 |
| K6 | 확정 DB commit 뒤, manifest 쓰기 전 kill | FINALIZED + `manifest_sync_pending=1` | 12 |
| K7 | `finalize_unfinished`의 복구 단계에서 `recovery-work` 쓰는 중 kill | RECORDING(복구 전) | 12 |
| K8 | `finalize_unfinished`가 FINALIZING으로 전이한 뒤, 확정 commit 전 kill | FINALIZING | 12 |
| F1 | append 중 ENOSPC(저장 실패, 같은 프로세스) | INTERRUPTED | 실패 전까지 fsync된 블록 |
| F2 | rotation seal 실패 | INTERRUPTED | 기존 시험과 같은 값 |
| F3 | drain 때 건강 기록 실패 | INTERRUPTED | 수락·seal된 블록 |
| F4 | 확정 SQLite COMMIT 거부 | FINALIZING | 전부 |
| D1 | 첫 장치 시작 실패 → PAUSED(G1A-22 결정), 그 뒤 kill | PAUSED, 청크 0 | 0 |
| D2 | 두 번째 장치 시작 실패, 첫 트랙 블록 수락 뒤 → PAUSED, 그 뒤 kill | PAUSED | 첫 트랙의 수락 블록 |

- 자식 프로세스 kill은 기존 `test_process_crash.py`처럼 READY 표식과 `threading.Event().wait()`로 정확한 경계에서 멈춘 뒤 kill한다. 긴 sleep에 기대지 않는다.
- K5·K6·K8의 경계는 자식 안에서 해당 함수를 감싸 표식을 쓰고 멈추게 해 강제한다.
- K 사슬 각 행에서 확인할 oracle:
  - **O1 원본 불변:** 시험이 hashlib로 직접 계산한다(`verify_bundle`에 기대지 않는다).
    - 확정 전후·재복구 전후에 모든 sealed bundle의 `audio.pcm`·`blocks.jsonl`·`descriptor.json` 바이트가 같다.
    - staging 디렉터리 파일 바이트가 같다(기존 `test_storage.py:184` 방식).
  - **O2 보존량:** 등록된 프레임 합 = 위 표의 손계산 값. PCM 바이트 연결 = 자식 스크립트가 쓴 블록 바이트의 prefix.
    - 구현 때 보강: 사슬은 원인 직후의 라이브러리를 OS TEMP에 복사한다. 사본에서는 별도 복구 없이 바로 `finalize_unfinished`를 호출해도 같은 보존량이 나오는지 확인한다(사용자가 `recoryn finalize`만 실행하는 경로).
    - 원본 사슬은 그대로 재복구부터 시작한다.
    - 보강 이유: 원본 사슬만으로는 확정 전에 복구가 이미 끝나서, 확정 안의 복구 단계를 빼는 M1을 K 행이 구별하지 못했다(§11).
  - **O3 재복구 멱등:**
    - 두 번째 `recover_session`: `adopted=0`, `recovered=0`, 상태·청크 목록·파일 바이트 불변.
    - FINALIZED 뒤 연속 두 보고는 `details`까지 같다.
  - **O4 이중 확정 방지:**
    - 두 번째 `finalize_unfinished`: `already_finalized=True`, `state_version` 불변.
    - `storage_events`의 FINALIZED 사건 수 = 1, `finalized_chunks` 바이트 불변.
  - **O5 확정 목록:** `finalized_chunks` = 확정 시점 catalog. 확정 뒤 새 bundle은 `CANDIDATE_NOT_ADOPTED`로만 보고되고 목록은 바뀌지 않는다.
  - **O6 내보내기:**
    - `export.json`이 생기고, `wave` 모듈로 읽은 PCM data가 해당 연속 구간 청크 payload 연결과 같다.
    - 확정 전 내보내기는 거부된다.
  - **O7 전사 수락:** fake STT로 비임시 전사 요청이 확정 뒤 수락되고, 확정 전 거부된다. `app/ai.py`는 읽기만 한다.
- K6은 `finalize_unfinished`가 이미 FINALIZED 경로로 manifest를 다시 써서 `manifest_sync_pending=0`이 되는지도 확인한다.

### 4.5 H 경쟁 순서

각 연산은 Library `root_mutex` 한 구간으로 선형화된다. 그래서 순서는 연산 단위로 강제한다. barrier로 두 thread의 진입 순서를 정하고, 앞 연산이 끝난 뒤 뒤 연산을 놓아준다.

| ID | 사건 | 분모 | 손계산 결과 |
| --- | --- | ---: | --- |
| H1 | 확정 ∥ 확정(같은 세션) | 2 | 두 순서 모두: 하나는 `already_finalized=False`, 다른 하나는 True. FINALIZED 사건 1 |
| H2 | 확정 ∥ 재복구 | 2 | 두 순서 모두 최종 FINALIZED, 원본·청크 목록 같음 |
| H3 | 확정 ∥ 삭제 | 2 | 확정 먼저 → 삭제가 DELETED_LOCAL. 삭제 먼저 → 확정이 `DELETE_PENDING` 또는 `KeyError`(삭제 완료 뒤)로 거부, 원본 재생성 없음 |
| H4 | live 녹음 중 재복구, writer 경계 위치 {첫 블록 전, writer 열림, seal 직후 다음 블록 전} | 3 | 세 위치 모두 거부(writer 열림은 기존 메시지, 나머지는 `SESSION_LIVE`). 상태 RECORDING 유지, 이후 stop 성공 |
| H5 | GUI 실행 중 CLI `finalize` | 1 | 두 번째 프로세스가 Library 잠금으로 실패, exit 1, 상태 불변 |

### 4.6 Q 상태열 oracle(닫힌 술어)

시작 상태 s0와 명령열 w에 대해 구현과 독립인 술어로 판정한다.
- 최종 상태:
  - w에 "확정"이 있으면 FINALIZED
  - 없고 "재복구"가 있으며 s0 ∈ {RECORDING, FINALIZING}이면 INTERRUPTED
  - 그 밖에는 s0
- 각 "내보내기"의 성공 조건: 그보다 앞에 "확정"이 있을 때만 성공. 나머지는 거부되고 상태·파일은 불변이다.
- 모든 명령 뒤 O1(원본 바이트 불변)이 성립해야 한다.
- 상한 L=3 밖의 명령열은 미검증이다. 상태 모델을 코드로 다시 구현하지 않는다(구현과 독립이 아니기 때문이다).

### 4.7 기존 시험과의 관계

| 기존 node | 관계 |
| --- | --- |
| `tests/integration/test_process_crash.py::test_actual_process_kill_preserves_exact_prefix[4 phase]` | K1~K4가 같은 자식 스크립트 구조와 손계산 값(8/12)을 쓰고, 그 뒤 확정·내보내기·재확정까지 이어 간다. 기존 node는 그대로 둔다 |
| `…::test_library_writer_lock_excludes_a_second_process` | H5의 근거. 그대로 |
| `tests/unit/test_storage.py::test_recovery_prefix_is_new_id_and_repeat_is_idempotent` | 복구는 INTERRUPTED로 끝난다는 의미를 유지한다. G1A-11의 편차 재현이 아니라 복구 단계의 계약으로 남는다 |
| `…::test_sqlite_commit_failure_not_reported_finalized` | F4의 앞부분. FINALIZING에 남은 뒤 확정 경로는 새 행에서 잇는다 |
| `…::test_orphan_adoption_and_finalized_orphan_is_not_adopted`, `…::test_future_staging_and_finalized_candidate_preserved`, `tests/integration/test_storage_integrity.py::test_finalized_orphan_cannot_change_the_sealed_original_list` | O5의 근거. quarantined 개수 의미는 바꾸지 않고 `details`만 더하므로 그대로 통과해야 한다 |
| `tests/integration/test_storage_integrity.py::test_finalize_recovery_never_mutates_original`, `::test_recovery_uses_only_verified_prefix_without_changing_staging` | O1의 근거 |
| `…::test_journal_only_deletion_intent_blocks_recovery_and_can_resume`, `tests/unit/test_storage.py::test_corrupt_deletion_history_blocks_auto_recovery` | DELETE_PENDING 행과 inventory fail-closed의 근거 |
| `tests/integration/test_app_service.py::test_threshold_seal_failure_releases_writer_and_preserves_prefix`, `tests/e2e/test_recording_control.py::test_rotation_failure_releases_writer_for_prefix_recovery` | live 판정이 저장 실패 뒤 서비스를 live로 보지 않음을 지키는 회귀 |
| `tests/e2e/test_recording_control.py::test_empty_session_and_idempotent_stop_keep_finalized_state` | 청크 0개 확정과 FINALIZED 멱등의 기존 근거 |
| `tests/integration/test_desktop_independent.py::test_interrupted_session_close_must_still_ack_live_sources` | UI가 현재 INTERRUPTED 세션을 확정하기 전에 녹음기 close로 source ack를 받는 흐름의 근거 |
| `tests/e2e/test_cli.py::test_two_track_recording_export_and_delete` | CLI 기존 명령 회귀 |
| Codex 독립 반례 `test_cross_review.py::test_recovered_media_is_present_but_cli_cannot_export`(TEMP, 읽기만) | "확정 전 export 거부"는 유지하고, 확정 뒤 export 성공이 새 C4·K 행이다 |

- 같은 계산식을 복사하는 시험은 만들지 않는다. 기존 node가 이미 확인하는 복구 prefix 정확성은 K 행에서 O2로 다시 확인하되, 새 가치는 확정·내보내기·멱등까지 잇는 데 있다.

## 5. mutation 계획

구현 뒤 `pyproject.toml`, `src`, `tests`를 OS TEMP 사본으로 복사하고, mutant를 하나씩 적용한다. 방법은 G03과 같다: sentinel import 확인, 정상본 PASS, 소스 hash 기록, import·수집 오류는 검출로 세지 않음.

| mutant | 변이 | 잡아야 할 assertion |
| --- | --- | --- |
| M1 | `finalize_unfinished`가 복구 단계를 건너뜀 | K1·K2(staging에만 있던 프레임 누락), T-RECORDING(이전)-확정. 구현 때 두 가지를 보강했다. T 행에는 확정 프레임 손계산 표(`SEALED_FRAMES`)를 더했고, K 사슬에는 사본에서 바로 확정하는 확인을 더했다(§4.4 O2). 이 보강이 없으면 각각 이 mutant를 구별하지 못한다 |
| M2 | `recover_session`의 live 보유자 검사 제거 | H4 두 위치, U7, T-RECORDING(live)-재복구 |
| M3 | 이미 FINALIZED일 때도 전이를 시도(멱등 분기 제거) | O4(K 전 행), C2 두 번째 호출, H1 |
| M4 | inventory가 삭제 의도를 제외하지 않음 | I-DELETE_PENDING(G-P05 경계) |
| M5 | inventory의 폴더 나열 제거 | I-DIRECTORY_ONLY, U6 |
| M6 | read model이 건강 기록 없는 epoch를 유실 0으로 표시 | R 건강 기록 없음 행, U2 |
| M7 | UI 세션 확정 버튼이 live와 현재 녹음기 조건을 모두 무시(구현 반영: 계약안의 "live만 무시"는 UI에서 동등 mutant다. 앱 안에서 live인 세션은 현재 녹음기 세션뿐이고, 현재 녹음기 조건이 이미 그 행을 막기 때문이다) | U3의 현재 녹음기 RECORDING·PAUSED 행 |
| M8 | CLI `finalize`가 거부를 exit 0으로 출력 | C3 두 행 |
| M9 | `expected_version` 비교 제거 | V expected_version 현재±1 행 |
| M10 | inventory가 쓰기를 함(DIRECTORY_ONLY에 `create_session`) | I 읽기 전용 행(파일·DB 바이트 불변) |

## 6. 수락 기준과 미검증

**수락 기준**
- 선언 분모 361이 실행 node와 일치하고 누락·중복이 0이다(분모 대조 시험).
- K 14행 모두에서 O1~O7이 성립한다. 특히 자식 프로세스 kill → 복구 → 확정 → 내보내기에서 원본 SHA가 불변이고, 재복구가 멱등이다(통합 계획 `:57`).
- G04-CE1이 `SESSION_LIVE`로 닫힌다.
- §4.7의 기존 node가 모두 통과한다.
- M1~M10이 모두 목표 assertion으로 검출된다.
- ruff, format, `python -m mypy src/recoryn scripts packaging`이 통과한다.

**미검증**
- 계수하지 않은 원인별 상태·동작 교차(§4.2), 명령열 길이 3 초과
- 재개(C00 결정 1로 제외): 기존 세션 attach와 새 epoch. GF-06과 함께 다룬다. G1A-11의 "PAUSED 재개" 부분은 PARTIAL로 남는다
- 비정상 종료된 실행의 유실 누계(GF-05). read model은 "알 수 없음"으로만 표시한다
- DIRECTORY_ONLY 삭제(§3.8 6번), 삭제 대기 목록(G-P05)
- 실장비 장치 시작 실패(W01~W04). D1·D2는 fake source다
- 실제 Narrator 판독(E02 외부 게이트). offscreen에서는 접근 이름·초점·Esc만 확인한다
- 전원 장애 중 내구성(기존 외부 게이트)

## 7. 실행 기록(계약 단계)

| 항목 | 결과 |
| --- | --- |
| G04-CE1 probe | 위 §2.4 JSON. 실행 환경은 Windows `.venv` Python 3.13.1이고 장치·모델·네트워크는 쓰지 않았다. 사본 루트는 `%TEMP%\recoryn-g04-probe-f479f603848e4aeda684710cc2dae2fa` |
| 제품·시험 코드 | 수정 없음 |

## 8. 파일 공유 주의

- 이 단위는 G-P05와 `storage/library.py`·`ui/main.py`를 공유한다. 통합 계획 `:61`대로 G-P04 push 뒤 G-P05를 시작한다.
- 이 단위는 삭제 대기 목록 API(`pending_deletions`)와 그 UI를 만들지 않는다. `unfinished_sessions`는 삭제 의도를 제외하는 것 말고는 삭제 상태를 다루지 않는다.
- G-P02(`ui/ai_bridge.py`·`ui/privacy.py`)와 G-P03(`content/store.py`·`app/ai.py`)의 파일은 쓰지 않는다.
  - DIRECTORY_ONLY 선택 때 `ai_bridge.selection`을 부르지 않는 것은 `ui/main.py` 안의 분기다.
  - 전사 수락 행(O7)은 `app/ai.py`를 읽기만 한다.

## 9. C00 결정 요청과 결정

**C00 결정(2026-11-23): 아래 6건 모두 승인.**
- 쓰기 범위는 §3.7의 10파일 그대로다. `app/desktop.py`, domain, `content/store.py`, `app/ai.py`, `ui/ai_bridge.py`, `ui/privacy.py`는 범위 밖이다.
- 기존 시험 파일은 수정하지 않는다. 삭제 대기 목록 API는 넣지 않는다(G-P05).
- 결정별 조건:
  - 결정 1: 재개는 제외하고, GF-06과 한 단위로 다룬다.
  - 결정 2: 같은 프로세스 호출자의 동작 변화를 문서에 적고, G04-CE1 원 반례를 시험 행으로 고정한다(§10).

요청했던 항목(이력):

1. **재개 범위:** 권장은 이 단위에서 기존 세션 attach·재개를 제외하는 것이다(§3.2). S1은 확정 경로로 닫고, 재개는 GF-06과 한 단위로 미룬다. 대안 B(포함)를 고르면 `app/desktop.py`가 쓰기 범위에 들어간다. 그 경우 이전 `capture_health` 병합과 실행 경계 기록을 추가하고 경우의 수를 다시 쓴다.
2. **live 보유자 registry와 `recover_session`의 새 거부:** 같은 프로세스 호출자에게 동작이 바뀐다(G04-CE1 수정). 승인을 요청한다.
3. **신규 파일 `src/recoryn/app/recovery.py`:** 지정 예상 파일 목록 밖이다. 이유는 §3.5다.
4. **CLI 형태:** `finalize <id>`와 `list --unfinished`를 두고, 두 명령에만 닫힌 `code`를 붙인다.
5. **DIRECTORY_ONLY 삭제를 이 단위 밖에 둘지:** 권장은 밖에 두는 것이다. 지금 동작은 NOT_FOUND이고 폴더가 남으며, UI는 "복구 후 삭제"로 안내한다.
6. **확정 뒤 staging 유지와 `ALREADY_RECOVERED` 표시:** 개수 의미는 유지하고 `details`만 더한다.

## 10. 구현 반영과 계약안과 달라진 점(2026-11-23)

### 10.1 같은 프로세스 호출자의 동작 변화(C00 결정 2)

- `RecordingService`는 생성 직후 `library.register_live_owner(session_id, self)`로 자신을 약한 참조로 등록한다.
- `is_live()`는 입력 수락 중이거나 writer thread가 살아 있을 때 참이다. Library가 root mutex 안에서 부르므로 capture gate를 잡지 않는다. gate를 잡은 쪽이 mutex를 기다릴 수 있어서, 잡으면 교착이 생길 수 있다.
- `recover_session`과 `finalize_unfinished`는 live 보유자가 있으면 `StateConflict("SESSION_LIVE")`로 거부하고 아무것도 바꾸지 않는다.
  - 기존 `has_active_writer` 거부(메시지 "Live writer cannot be recovered")는 그대로다. UI는 두 메시지를 같은 안내로 보인다.
- 바뀌는 호출:
  - 녹음이 진행 중인 세션의 복구 요청이 이제 거부된다. 이전에는 chunk writer가 없는 순간이면 녹음을 INTERRUPTED로 바꿨다(G04-CE1).
  - 저장 실패로 writer가 끝난 서비스, 일시정지로 drain한 서비스는 live가 아니므로 이전처럼 복구할 수 있다.
  - 기존 `test_app_service.py::test_threshold_seal_failure_releases_writer_and_preserves_prefix`와 `test_recording_control.py::test_rotation_failure_releases_writer_for_prefix_recovery`가 그대로 통과한다(§11).
- G04-CE1 원 반례는 `tests/integration/test_unfinished_recovery.py`의 `G04-H4-CE1-live-before-first-block`로 고정했다.
  - probe와 같은 순서다: 시작 직후 복구 → 이제 `SESSION_LIVE`. 이어서 블록 수락, 정지 성공, 최종 FINALIZED를 확인한다.
  - UI 경로는 `G04-U7`이 고정한다.

### 10.2 계약안과 달라진 점

1. **`inventory_warnings()`:** 계약안은 건너뛴 폴더 수의 형태를 "구현 때 정한다"고 했다.
   - `unfinished_sessions()`는 목록만 돌려주고, 건너뛴 수는 별도 메서드 `inventory_warnings() -> {"skipped_entries": n}`으로 준다.
   - UI 탐지 라벨이 이 수를 보인다. CLI `list --unfinished`는 계약대로 목록만 출력한다.
2. **`details`의 staging 상태:**
   - 끝부분을 채택하지 못한 staging은 재복구 때도 `TAIL_NOT_ADOPTED`로 남는다(누락 정보가 계속 보이게).
   - 끝부분까지 완결된 staging은 처음에 `RECOVERED`, 다시 복구하면 `ALREADY_RECOVERED`다.
   - FINALIZED 세션의 staging은 복구 ID를 읽기만 해서 계산하고 `ALREADY_RECOVERED` 또는 `CANDIDATE_NOT_ADOPTED`로 분류한다. 기존 `quarantined` 개수와 경고는 그대로다.
   - staging 순회는 결과 순서가 재현되도록 이름순으로 바꿨다.
3. **이미 확정된 세션의 `finalize_unfinished` 개수:** `finalized_chunks`(확정 목록) 열에서 센다. 계약 단계의 "manifest 재계산"은 bundle을 다시 검증해서, 파일 하나가 없어도 멱등 호출이 실패할 수 있었다.
4. **UI 결과가 덮어써지던 기존 결함:**
   - 원인: 복구 검토의 `done`이 결과를 쓴 뒤 `refresh_sessions()`를 불렀다. 그러면 현재 항목이 다시 선택되며 `_session_selected`가 세부 정보를 덮어썼다.
   - 영향: 원래 코드의 `str(result)`도 바로 지워졌다. U2 시험을 처음 돌렸을 때 드러났다.
   - 수정: 새로 고침을 먼저 하고 결과를 쓴다(복구 검토와 세션 확정 모두).
5. **T 표 "재개" 열:** INTERRUPTED(같은 프로세스)도 현재 녹음기의 `resume`이 `RESUME_REQUIRES_PAUSED`로 거부한다. 계약안의 "경로 없음" 대신 이것을 기대값으로 썼다(§4.3).
6. **T 확정 행의 프레임 oracle:** 상태별 확정 프레임 손계산 표 `SEALED_FRAMES`를 더했다. 이것이 없으면 T 표가 M1(복구 생략)을 구별하지 못한다(§5).
7. **M7 정의:** live 조건만 지우는 변이는 UI에서 동등 mutant라서, live와 현재 녹음기 조건을 함께 지우는 변이로 바꿨다(§5).
8. **시험 상태 파일:** 자식 프로세스의 READY 표식은 임시 파일에 쓴 뒤 `os.replace`로 원자 게시한다. 처음에는 표식이 생기자마자 부모가 빈 내용을 읽는 경합이 2행에서 났다. 시험 fixture의 경합이며 제품 결함이 아니다.
9. **UI 시험 수명:** 창을 Library fixture보다 먼저 닫는다. 처음에는 Library가 닫힌 뒤 창을 닫아 closeEvent가 실패했고, 그때 남은 non-daemon writer thread 때문에 pytest가 끝나지 않았다. 시험 코드 문제이며 제품 결함이 아니다.

### 10.3 변경 파일

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/storage/library.py` | `LiveOwner`, `register_live_owner`, `_is_live`, `unfinished_sessions`, `inventory_warnings`, `finalize_unfinished`. `recover_session`에 live 거부, `previous_state`, `details` 추가. `_salvage`의 복구 ID 계산을 `_recovery_id`·`_staging_prefix`로 분리(공식 불변) |
| `src/recoryn/app/recording.py` | live 보유자 등록, `is_live()` |
| `src/recoryn/app/recovery.py`(신규) | `describe`, `next_actions`, `recovery_view`, `finalize_lines`, `directory_only_lines`, `unfinished_notice` |
| `src/recoryn/cli.py` | `finalize`, `list --unfinished`, 두 명령의 닫힌 `code` |
| `src/recoryn/ui/main.py` | `recovery_status` 라벨, 목록 표시(미확정, 폴더만 있음), 구조화한 복구·확정 결과, 세션 확정 버튼과 확인 대화상자, 사용 가능 조건, 거부 안내 |
| `tests/unit/test_unfinished_sessions.py`(신규) | T 72, I 12, Q 195, V 13, R 23 + 분모 대조 1 |
| `tests/integration/test_unfinished_recovery.py`(신규) | K 14, H 10 + 분모 대조 1 |
| `tests/e2e/test_cli_finalize.py`(신규) | C 5 + 분모 대조 1 |
| `tests/ui/test_recovery_ui.py`(신규) | U 17 + 분모 대조 1 |

## 11. 실행 결과(2026-11-23)

환경: Windows `.venv` Python 3.13.1, `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, OS TEMP 아래 고유 basetemp, `-W error::ResourceWarning`. 기준은 commit `9d46b4a`(G-P03 포함) 위 작업 트리다.

### 11.1 판정: HEAD+G04 사본

- 사본 구성:
  - pyproject·src·tests를 복사했다.
  - 작업 트리의 다른 단위 변경을 HEAD 내용(`git show`)으로 되돌렸다. 대상은 G-P02의 `security/*`, `ui/ai_bridge.py`, `ui/privacy.py`와 관련 시험 9개다.
  - G-P02 미추적 시험 4개를 뺐다.
- 사본 위치: `%TEMP%\recoryn-g04-head-dc7a5abe170546b2b02449cfa4873afa`

| 실행 | 결과 |
| --- | --- |
| 관련 시험 전체: 신규 4개 + `test_process_crash.py`, `test_storage.py`, `test_storage_integrity.py`, `test_pcm_storage_oracle.py`, `test_app_service.py`, `test_recording_control.py`, `test_desktop_independent.py`, `test_desktop.py`, `test_capture.py`, `test_power.py`, `test_pcm_playback.py`, `test_cli.py`, `tests/ui` 전체 | **722 passed**(75.97s), 실패·오류·skip 0. JUnit sha256 `6ec4bc0730dffb31a6bdcd33602c22ce68dce34a6dc295045106f5a8978c3a1e` |
| 분모 대조(JUnit 집계) | T 72, I 12, Q 195, V 13, R 23, K 14, H 10, C 5, U 17 = **361**. 누락·중복 0. 별도 분모 대조 node 4개도 통과 |
| G04-CE1 | `G04-H4-CE1-live-before-first-block`, `G04-U7` 통과 |

### 11.2 작업 트리(참고)

- 같은 시험 목록: **910 passed**(80.04s).
- 작업 트리에는 G-P02 변경과 그 미추적 UI 시험(`tests/ui/test_consent_scope_ui.py` 등)이 있어서 node 수가 사본과 다르다. 판정은 §11.1로 한다.

### 11.3 mutation(M1~M10)

방법:
- 사본 위치는 `%TEMP%\recoryn-g04-mut-83640d05dfb443e7bf81aa94d2d1c462`다. `pyproject.toml`, `src`, `tests`를 복사했다.
- sentinel 시험(exit 0)으로 두 가지를 먼저 확인했다. 사본 rootdir의 pytest가 사본 `src`를 import한다. 시험 안의 하위 프로세스도 `PYTHONPATH=<사본>/src`로 사본을 import한다.
- 대상은 신규 시험 4개 파일(365 node)이다.

결과:
- 정상본: 365 passed.
- 정상본 LF sha256: `storage/library.py` `1b402e08…75f6`, `app/recovery.py` `ba54132e…6658`, `cli.py` `f6faf789…eae9`, `ui/main.py` `b67e1378…bfe6`. 모든 mutant 뒤 복원 hash가 같았다.
- 보고서 sha256: `40fcd112499e32e10537c1c65d9224f6da9db9712440ffa562e234e1186d9a55`

| mutant | 실패 수 | 목표 assertion 검출 | 대표 실패 node |
| --- | ---: | --- | --- |
| M1 | 12 | 예 | K1·K2·K3·K7·F1·F2, T의 RECORDING_STALE·INTERRUPTED_STALE·INTERRUPTED_INPROC·DIRECTORY_ONLY 확정 행, H2 두 행 |
| M2 | 4 | 예 | H4 CE1·after-seal, U7, T-RECORDING_LIVE-RECOVER |
| M3 | 58 | 예 | 모든 K·F 사슬의 재확정(O4), C2, H1, T-FINALIZED-FINALIZE, F를 두 번 이상 포함한 Q 명령열 |
| M4 | 1 | 예 | I-DELETE_PENDING |
| M5 | 4 | 예 | I-DIRECTORY_ONLY, U1, U3-DIRECTORY_ONLY, U6 |
| M6 | 2 | 예 | R-health-unknown, U2 |
| M7 | 2 | 예 | U3 현재 녹음기 RECORDING·PAUSED |
| M8 | 3 | 예 | C3 두 행, H5 |
| M9 | 2 | 예 | V ver-plus1·ver-minus1 |
| M10 | 3 | 예 | I-DIRECTORY_ONLY, U1, U6 |

- 10개 모두 수집·import 오류 없이(errors 0) assertion 실패로 검출됐다.
- 첫 실행에서는 M1의 K1·K2 목표가 통과했다. 원본 사슬이 확정 전에 복구를 먼저 끝내기 때문이었다. 그래서 K 사슬에 사본에서 바로 확정하는 확인을 더한 뒤(§4.4 O2) 10개를 모두 다시 돌렸다. 위 표가 재실행 결과다.
- 첫 실행 보고서(sha256 `9a876a1de28e428be5161035192e2fd9c04dfc468bf58f7043b7fa3cdcb8fb5c`)에서 M1은 7건 실패였고, 나머지 9개의 결과는 재실행과 같았다.

### 11.4 정적 검사

- `ruff check src tests scripts packaging`: 통과
- `ruff format --check src tests scripts packaging`: 157파일 통과
- `python -m mypy src/recoryn scripts packaging`: 84파일 이상 없음
- `git diff --check`(변경 소스 4개): 이상 없음

### 11.5 미해결

- §6 미검증 목록 그대로다: 계수하지 않은 원인별 상태·동작 교차, 재개(GF-06과 함께), 비정상 종료 실행의 유실 누계(GF-05), DIRECTORY_ONLY 삭제·삭제 대기 목록(G-P05), 실장비, 실제 Narrator 판독, 전원 장애. 과거의 생략922 산식은 G04-05에 따라 위 §4.2에서 바로잡았다.
- 전체 오프라인 회귀는 돌리지 않았다. 지시 범위가 관련 시험이었다. 작업 트리에 G-P02 변경이 함께 있어 전체 결과를 G04 판정에 그대로 쓸 수도 없다.

## 12. G04 검토 지적 수정 — 재배정과 경우의 수

2026-11-23, C00이 수정 작성 권한을 w5:p8 Codex에게 재배정했다. 기존 작성 결과는 §11의 이력이고 수정의 독립 재확인은 C00 지정 새 검토자가 맡는다. G04-R 검토자의 역할에서 이번 수정 작성자로 전환했으며 자신이 최종 독립 승인하지 않는다.

기준 HEAD **9284db071b36773b5681e8b8f5ff59c0f8e2c677**. 착수 전에 승인10파일의 LF SHA256을 검토 tree5a5f0316b227fb0bbc809fdc5d7c14522c154b19와 대조해 **10/10 일치**했다. 증거 루트 **R2=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix-h9rn7203`**, inputs.json에 양쪽 hash를 보존했다. 쓰기 범위는 기존10파일이며 G-P02b/security/privacy/ai_bridge/content.py는 변경하지 않는다.

### 12.1 수정 계약

- G04-01: 세션별 owner는 객체 identity를 키로 한 약한 참조 집합으로 유지한다. 동일 객체 등록은 멱등이며 서로 다른 owner도 함께 관찰한다. hash 불가능한 owner도 허용한다. 현재 live인지를 등록 때 한 번만 보는 방식은 쓰지 않는다. `_is_live`는 현재 살아 있는 owner 중 하나라도 live면 참이며 dead ref는 정리한다.
- G04-02: inventory의 staging/tracks/track/epoch를 is_dir/iterdir하기 전에 safe_path/check_path로 검사한다. reparse이면 안전 실패하며 외부 디렉터리를 열거하지 않는다. 기존 협력 프로세스 경계이며 같은 사용자에 의한 경로 교체 race의 OS 격리 보장은 아니다.
- G04-03: recover_session이 실제 검증과 catalog 일치를 확인한 `verified_chunk_ids`를 보고한다. 새 채택/복구 청크도 이 집합에 넣는다. recovery_view는 catalog 예상량과 검증 보존량을 별도 필드/영역으로 표시한다. 검증 사실이 없는 legacy 결과는 보존량 미확인으로 표시한다. manifest 동기화 안내만으로 원본 보존을 단정하지 않는다.
- G04-04: DIRECTORY_ONLY 선택 시 기존 AI 패널 전체를 비활성화한다. 이전 편집 입력과 revision은 보존하고 조작은 막는다. 정상 세션을 다시 고르면 활성화해 실제 세션을 load한다. orphan을 ContentStore.load에 넘기지 않는다. ui/content.py는 수정하지 않는다.
- G04-05: 위 §4.2·§6·§11.5의 잘못된 누락922 표현을 정정했다. 원래361행/365 node를 바꾸거나 S×A×K 전수라고 확대하지 않는다.

### 12.2 추가 입력 분할과 독립 oracle

| 보강 가족 | 입력 분할·분모 | 독립 기대값 |
| --- | --- | --- |
| G04-FIX-OWNER | 실제 녹음 owner의 live/paused→다른 owner 등록→resumed/동일 owner 재등록3 = **3** | recover·finalize 모두 SESSION_LIVE, 다음 합성4frame 수락·정상 정지 후 정확히4frame 확정, writer 종료 |
| G04-FIX-WEAK | 동일 객체 중복/GC된 owner/hash 불가능 owner3 = **3** | 멱등·실제 약한 수명·등록 후 동적 live 판정 |
| G04-FIX-PATH | staging/tracks/track/epoch4 = **4** | 실제 로컬 NTFS junction, 링크/그 아래로 향하는 Path.iterdir 관측0. 안전 실패 허용, 외부 target 불변 |
| G04-FIX-MEDIA | valid/missing/corrupt3 × 단일/정상 청크 혼합2 + 검증 정보 없는 legacy1 + 유효 bundle과 catalog 불일치1 = **8** | 손작성 예상/검증 frame 수 분리, 없는 파일·손상·불일치는 보존 합산 제외, 원본 파일 byte 불변 |
| G04-FIX-UI-MEDIA | missing/corrupt2 = **2** | 실제 UI 복구 결과의 예상량과 검증량이 구분되고 누락 경고 유지 |
| G04-FIX-UI-SELECT | 정상A→orphan→정상B × 편집 없음/저장된 편집 있음2 = **2** | orphan load0·이전 패널/편집 비활성·A 입력 보존, B 선택 뒤 활성·B revision, 부정 편집으로 원문 변경 없음 |
| 합계 | **22** | 모든 거부 입력도 분모에 포함, 실제 장치·모델 사용 없음 |

원래361행은 별도 집계로 유지한다. 새22행을 포함하면 대표행383·manifest4를 포함한 신규4파일 실행 node387이다. 기존 R-health2행은 실제로 검증한 fixture 청크 ID를 새 결과 사실에 명시하며 유실 미상≠0 기대값을 유지한다. 새 metadata가 없는데 보존량을 만들어 내는 호환 fallback은 두지 않는다.

mutation 계획: 기존 M1~M10을 현재 구조에서 확인하고, (N1) owner를 마지막 객체 하나로 축소, (N2) paused 때 기존 owner 교체 허용, (N3) owner 강한 참조 유지, (N4) inventory 중첩 경로 검사 제거, (N5) read model이 catalog 전부를 보존 합산, (N6) 복구 결과가 모든 catalog ID를 검증으로 표기, (N7) orphan 비활성 생략, (N8) 정상 세션 재활성 생략. 정상본 PASS 뒤 TEMP의 pyproject/src/tests/scripts/packaging 사본에 한 변이씩 적용하고 실제 사본 import를 확인한다. import/수집 오류·timeout은 검출로 세지 않는다.

### 12.3 직접 실행과 원 반례 재확인

격리 판정 사본은 **R2/isolated = HEAD9284db0 git archive + 승인 G-P04 10파일**이다. 작업 트리의 다른 변경을 복사한 뒤 일부를 되돌리는 방식으로 만들지 않았다. `PYTHONPATH=R2/isolated/src`와 pytest pythonpath를 고정했다. 기존 venv·`-B`·bytecode 억제·offscreen·HF/transformers offline·telemetry 차단·no:cacheprovider·새 OS TEMP basetemp를 쓴다. pytest에는 **`-W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning`**를 적용했다.

```powershell
# cwd R2/isolated. R2는 위 증거 루트의 축약 표기다.
D:/project/Recoryn/.venv/Scripts/python.exe -B -m pytest tests/unit/test_unfinished_sessions.py tests/integration/test_unfinished_recovery.py tests/e2e/test_cli_finalize.py tests/ui/test_recovery_ui.py -q -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp R2/new-four-bt --junitxml R2/new-four.xml --durations=5 --tb=short
```

직접 결과 **387 passed in 51.05s / exit0**, failure/error/skip0이다. 원래361행+manifest4와 보강22행을 구분한다. 파일별 unit331/integration28/CLI6/UI22다. 기존4개 manifest를 유지했고 실제 JUnit을 독립 집계한 **R2/case-audit.json**에서 T72/I12/Q195/V13/R23/K14/H10/C5/U17 및 새22의 ID 누락·중복0을 확인했다. 기존 test 함수 AST는 health2행의 새 검증 사실 추가를 제외하고 그대로다. 원본 T·Q·K 기대값이나 기존361을 축소하지 않았다.

초기 선택 실행은 새22+기존 health2 **24 PASS / 2.16s**였다. staging/tracks/track/epoch의 **실제 NTFS junction4행 모두 PASS·skip0·외부 열거0**이다. Windows 이외 환경에서는 이4행을 명시 skip하도록 표시했으며 이번 Windows 실행을 가짜 path 시험이나 skip 결과로 대체하지 않았다.

기존 독립 probe `recoryn-g04r-96ggil2d/test_independent_g04.py`의 TEMP 사본을 다시 실행해 **11 PASS / 1.49s**를 얻었다. source/helper 경로를 이번 isolated로 바꾸고, orphan의 기대 조건 한 줄은 C00 결정인 **비우기 또는 비활성**을 수용하도록 바꿨다. 원 probe는 비우기만 기대했다. 이 변경을 원본 무수정 실행으로 기록하지 않는다. 원 probe·검토 문서는 변경하지 않았다. 원 owner 두 변형은 기대값 변경 없이 모두 `refused=SESSION_LIVE, recorder_live=True`였으며 JSON도 R2에 보존했다.

UI의 정상A→orphan→정상B 정식2행은 이전 revision/입력 보존·패널과 표의 비활성·키 입력 무변경·orphan load0·B의 활성/정확한 revision을 함께 확인한다. main.py의 분기만 바꿨고 ContentStore.load/ui/content.py/ai_bridge.py를 바꾸지 않았다. catalog missing/corrupt를 실제 UI recover 경로로 실행한2행도 누락과 검증 보존량의 구분을 확인했다.

### 12.4 mutation과 정적 검사

도구 **R2/run_mutations.py**, diff·명령·실패 node·source hash·origin·JUnit은 **R2/mutations**에 있다. pyproject/src/tests/scripts/packaging을 함께 복사하고 매 실행 library.__file__이 해당 TEMP src인지 확인했다. 정상 선택 baseline **2.884초 PASS** 뒤 **M1~M10 + N1~N8 = 18/18 KILLED, survived/invalid/error0**이다. 모두 testcase 실패이며 import/수집 오류·timeout을 검출로 세지 않았다.

| 변이 | 직접 실패 관측 |
| --- | --- |
| M1 복구 생략 | T-RECORDING_STALE-FINALIZE |
| M2 recover live 거부 제거 | H4-CE1-live-before-first-block |
| M3 이미 확정 멱등 분기 제거 | T-FINALIZED-FINALIZE |
| M4 삭제 의도 inventory 제외 제거 | I-DELETE_PENDING |
| M5 폴더 나열 제거 | I-DIRECTORY_ONLY |
| M6 미상 유실0 표시 | R-health-unknown |
| M7 live/current 확정 버튼 제한 제거 | U3-current-RECORDING-live |
| M8 CLI 거부 exit0 | C3-finalize-delete-pending |
| M9 기대 version 대조 제거 | V-ver-plus1 |
| M10 inventory가 세션 생성 | I-DIRECTORY_ONLY |
| N1 owner를 마지막 하나만 보존(수정 제거) | FIX-OWNER-0 |
| N2 paused 때 기존 owner 대체 | FIX-OWNER-1 |
| N3 owner 강한 참조 보존 | FIX-WEAK-1 |
| N4 중첩 경로 검사 제거 | FIX-PATH-0의 실제 junction 외부 열거 |
| N5 catalog 전부를 보존 합산 | FIX-MEDIA-2 |
| N6 검증하지 않은 catalog ID도 검증 표기 | FIX-MEDIA-2 |
| N7 orphan 비활성 생략 | FIX-UI-SELECT-0 |
| N8 정상 세션 재활성 생략 | FIX-UI-SELECT-0 |

격리 사본의 `ruff check --no-cache .` PASS, `python -m mypy src/recoryn scripts packaging` **84 source files PASS**다. format은 승인된 Python9파일에만 적용했다. 정적 검사 뒤 제품 코드와 시험의 의미를 더 바꾸지 않았다.

### 12.5 지정 기준의 관련 회귀와 추가 전체 검증

**지정 기준9284db0+G-P04만의 사본**에서 §11.1과 같은 관련 계층 및 tests/ui 전체를 다음과 같이 실행했다. UI에는 기준에 커밋된 G-P02까지 포함하며 당시 미커밋 G-P02b는 섞지 않았다.

```powershell
# cwd R2/isolated, 기준9284db0 + G-P04 승인10파일. 환경은 §12.3과 같다.
D:/project/Recoryn/.venv/Scripts/python.exe -B -m pytest tests/unit/test_unfinished_sessions.py tests/integration/test_unfinished_recovery.py tests/e2e/test_cli_finalize.py tests/ui tests/integration/test_process_crash.py tests/unit/test_storage.py tests/integration/test_storage_integrity.py tests/property/test_pcm_storage_oracle.py tests/integration/test_app_service.py tests/e2e/test_recording_control.py tests/integration/test_desktop_independent.py tests/unit/test_desktop.py tests/unit/test_capture.py tests/unit/test_power.py tests/unit/test_pcm_playback.py tests/e2e/test_cli.py -q -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp R2/related-final-bt --junitxml R2/related-final.xml --tb=short
```

직접 결과 **962 passed in 100.79s / exit0**, failure/error/skip0이다. **UI 전체289 PASS**(scope UI218·기존49·G04 UI22)와 원래 저장·복구·원본 바이트·writer 종료·녹음 제어·CLI 회귀가 포함된다. 새4파일387도 이962에 포함되며 서로 더해 고유 node 수라고 쓰지 않는다.

그 전에 같은 기준 사본에서 관련 범위를 넘어 **전체 오프라인 시험을 두 경고 오류화 옵션으로 실행**했다. 직접 결과는 **9425 passed·1 failed / 352.85s**, 실패는 `tests/unit/test_consent_scope.py::test_malformed_scope_context[G02-TYPE-11]`에서 뒤늦게 GC된 **기존 SQLite fixture 연결6건의 ResourceWarning/unraisable**이다. G04 assertion 실패가 아니며 G04 밖의 그 파일은 수정하지 않았다. 9284db0의 해당 파일이 누수를 재현한66f0a85와 raw bytes가 같음도 확인했다(LF SHA256 `ccdb419f…69d7`). 실패 원문은 R2/full.log·full.xml, 대조는 baseline-full-failure.json에 보존했다. 초기 관련 명령의 pcm_playback 경로 오기는 시험 시작 전 수정했고 통과 수에 넣지 않았다.

이 경고는 C00이 검증 중 별도 커밋한 **G-P02b 234dd31a32426367268b3c8710a11ca82a010e6f**에 이미 수정돼 있다. 따라서 지정 기준의 관련962 PASS를 보존하면서, **추가**로 그 커밋을 git archive한 R2/integrated-234에 G04 10파일만 덧씌워 전체 검증한다. 지정 기준을 몰래 바꾸거나 옛 기준 전체가 경고 없이 통과했다고 기록하지 않는다. G-P02b의 privacy/consent/bridge/unit/UI/문서6파일은 커밋과 일치하며 건드리지 않았음을 R2/g02b-untouched.json으로 확인했다.

### 12.6 추가 통합 결과·최종 인계

```powershell
# cwd R2/integrated-234. 기준234dd31 + 동일한 G-P04 승인10파일만.
# PYTHONPATH=R2/integrated-234/src. 나머지 환경은 §12.3과 같다.
D:/project/Recoryn/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp R2/integrated-full-bt --junitxml R2/integrated-full.xml --durations=8 --tb=short
```

직접 결과 **9506 passed in 321.95s / exit0**, failure/error/skip0이다. **UI 전체363, G-P03 content103·selection203, G04 신규4파일387**이 모두 포함된다. G-P02b가 해결한 fixture 경고까지 오류화한 전체 결과이며, 옛 기준의 실패를 경고 억제나 같은 기준 재시도로 가린 것이 아니다. 집계와 source 대조는 R2/full-audit.json에 있다.

통합 사본의 `ruff check --no-cache .`와 `python -m mypy src/recoryn scripts packaging`도 다시 실행해 PASS(**84 source files**)했다. 지정 기준 사본의 Python9파일 `ruff format --no-cache --check`도 **9 files already formatted**였다. 작업 트리·9284 사본·234 사본의 Python9파일 LF hash가 모두 같다. 실행 뒤 제품 코드·시험은 변경하지 않았고 문서에 결과만 추가했다.

| 직접 증거(R2 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| new-four.xml | `d571ceb5e82a9ccf2662b8d5a4d5066d395780a119566b2d64839423728aba88` |
| review-replay.xml | `3a991013641e73db9a06bc0ec7a4e07d6a0853f2009f703336248e16f513124c` |
| case-audit.json | `2f457a51139baec98fa90eb4326d6a4b342a2a6072b4ebf7bc52c1b52dfb9af4` |
| mutations/results.json | `fb7dec6ee75cade29a52da60e9588f6b0104ee094ab8bce8f53fcadbd28bb441` |
| related-final.xml(9284) | `4f6d3099e92c0f489a948950d697e33306ee04a6e3b27178aa407cf19e2a363f` |
| integrated-full.xml(234) | `728535036cbc52ce44ffa3ac5d1843f4e8bbd79911f3788c721704e8bae908cf` |

**G04-01~05의 수정 작성 완료**이며 이 단위의 미해결 구현 반례는0이다. 원본 검토/작성 역할을 겸했으므로 새 독립 검토자의 재확인과 C00 통합을 기다린다. 이전 작성자의 시험 결과를 이번 직접 결과로 옮기지 않았고, 지정 기준의 전체 경고 실패도 위에 보존했다. 재개·G-P05 삭제 대기·G-P08 건강 누계·실장비/Narrator/전원 장애는 기존 후속/외부 게이트로 남긴다.

승인된 제출10파일의 현재 해시는 아래 Python9파일과 최종 창의 문서 해시로 고정한다. 이번 수정에서 검토 tree 대비 실제 바뀐 것은 library.py·recovery.py·main.py·unit/integration/UI 시험·이 문서의7파일이다. recording.py·cli.py·CLI 시험3파일은 기존 G04 내용을 유지했다. 문서 해시는 자기 참조를 피하며 R2/implementation-files.json에도 최종10파일을 기록한다.

| 제출 파일 | SHA256(LF, CR 제거) |
| --- | --- |
| src/recoryn/storage/library.py | `fb2e465f632c724189838a580425e6eb4a82926c106f0208b9c76d2f9c4fcc93` |
| src/recoryn/app/recording.py | `d591d87ef0dbe42f54142c72fa4b012bb9a6bda08b3cee6c30e9ca86a8947c61` |
| src/recoryn/app/recovery.py | `fb18dc062ffeb1e7906b6fbd8fdcc9fa265212472aaaff125375edf3310fff36` |
| src/recoryn/cli.py | `f6faf78966f17ee3d00608ac1c75f98eccbeeacb3e2d507651d4ad21f348eae9` |
| src/recoryn/ui/main.py | `ce6677c5b726315711a87c8fe8ecf1d478164f052143c93b5a6e03bd59859baf` |
| tests/unit/test_unfinished_sessions.py | `7646c227046d8a87b2583012f953c51d51034faaf5b2a8f8407bb40f8f1793e7` |
| tests/integration/test_unfinished_recovery.py | `52ee3203b155e9ee4ca52cee1e730c31862a3b19237ea1894742aba11aec52d6` |
| tests/e2e/test_cli_finalize.py | `7c8d015c5c47c70a66e67d49105693863d793b518dcb147a454634a67678bb9a` |
| tests/ui/test_recovery_ui.py | `e2f63da0020454e89a340c0be01602d668ce7b00a47ac7ee86877fd3d271b587` |

## 13. G04-06 후속 수정(FIX2)

C00은 재확인에서 G04-01~05를 RECHECKED로 수용하고, 한 세션의 경로 검사 실패가 전체 목록을 막는 G04-06(S2)을 고치도록 지시했다. §12의 전역 안전 실패 수용은 이 결정으로 대체한다. G-P06은 cost DTO·빈 catalog·계약 문구만 작성한 지점에서 멈췄으며 해당3파일 hash를 동결하고 이 단위를 먼저 처리한다. 쓰기는 G04 기존10파일 안으로 한정한다.

### 13.1 계약과 입력 분할

inventory 항목의 실제 DB state는 보존하고 `inspection_error`에 닫힌 코드 `INSPECTION_UNSAFE`(junction/reparse/hard link) 또는 `INSPECTION_UNAVAILABLE`(I/O 접근 실패)를 붙인다. 검사하지 못한 개수는 None이며 0건으로 표시하지 않는다. 정상 항목은 inspection_error=None이다. 각 세션의 경로 검사를 따로 실패 처리하고 다른 세션 목록/확정을 계속한다. 삭제 의도 이력처럼 라이브러리 전체의 권위를 결정하는 오류를 이 규칙으로 숨기지 않는다.

문제 세션의 recover/finalize는 같은 경로 preflight로 상태·청크를 바꾸기 전에 해당 코드로 거부한다. UI는 검사 불가 표시·그 세션 확정 비활성·복구 거부와 해결 안내(링크/하드 링크 제거, 권한 확인 후 새로고침)를 제공한다. 정상 세션의 버튼과 실제 확정은 계속 작동한다. staging/bundle 항목 및 알려진 미디어 파일도 따라가기 전 metadata로 검사한다. 외부 경로 열거는0이어야 한다.

| 새 가족 | 분모 | 독립 oracle |
| --- | ---: | --- |
| G04-FIX2-PAIR | 실제 NTFS junction/hard link2 | bad+good 목록 동시 유지·bad의 recover/finalize 닫힌 거부·good의4frame 확정·외부 열거0·원본 불변 |
| G04-FIX2-IO | 주입한 세션별 OSError1 | bad만 INSPECTION_UNAVAILABLE, good은 정상 목록·확정 |
| G04-FIX2-UI | 실제 NTFS junction/hard link2 | bad 표시/해결 안내/버튼 거부, good의 UI 확정 성공 |
| G04-FIX2-CLI | 실제 NTFS junction/hard link2 | list는 두 항목과 code를 반환하고 exit0, bad recover/finalize는 닫힌 거부, good finalize는 성공 |
| 합계 | **7** | 기존361+보강22는 유지. 새4파일은387+7=394 node이며 대표행은390 |

추가 mutation 계획: (F2-01) 세션별 ValidationError 격리 제거, (F2-02) preflight의 차단 제거, (F2-03) UI가 검사 불가도 확정 허용, (F2-04) 닫힌 거부 코드의 CLI 전달 제거. 기존 중첩 경로 검사 제거(N4)의 외부 열거 검출도 유지 확인한다. source/hash·실행 결과는 아래에 별도 기록한다.

### 13.2 직접 검증과 FIX2 제출

증거 루트 **R3=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix2-pj9mhada`**. 착수 시 G04 10파일이 직전 제출 hash와 전부 같음을 확인했다. **234dd31 git archive+G04 10파일만**의 R3/isolated에서 검증했고 G-P06 작업 중인 cost.py·cost_catalog.py·G06 문서는 포함하지 않았다. 그3파일의 동결 hash가 그대로임도 확인했다.

§12.5와 같은 관련 파일 목록과 tests/ui 전체에 `-p no:cacheprovider`, `-W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning`, offscreen·bytecode 억제·offline·고유 OS TEMP basetemp를 적용했다. **1043 passed in 95.87s / exit0**, failure/error/skip0이다. 신규4파일 **394**, UI 전체 **365**가 포함된다. 기준 커밋은 G-P02b가 포함된234dd31이며 §12의 옛9284 결과와 구분한다.

새7행은 모두 통과했다. 실제 NTFS junction/hard link 각각에 대해 backend·UI·CLI가 정상 세션의 실제 확정을 완료하고, 문제 세션은 검사 불가·닫힌 코드로 거부하는 것을 관측했다. backend observer의 외부 열거는0이며 target의 canary bytes와 bad 세션 상태가 유지됐다. CLI의 recover에도 닫힌 code를 전달했다. 최초 I/O fixture의 mkdir에 부모 생성이 빠진 시험 준비 오류1건은 parents=True로 고쳤으며 최종1043에 포함돼 PASS했다.

검토자의 `test_g04_recheck_probes.py`를 TEMP에 복사하고 UI helper 경로만 이번 사본으로 바꿔 **13 PASS / 1.50s**, 기대값 변경0을 확인했다. 초기 probe 실행의 pytest 설정 누락에 따른 unknown mark 경고는 정확한 pyproject를 `-c`로 지정해 최종 실행에서 제거했다. 경고를 ignore 처리하지 않았다. 원본 probe/검토 문서는 수정하지 않았다.

추가 mutation은 R3/run_mutations.py·mutations에 있다. pyproject/src/tests/scripts/packaging을 함께 복사하고 library.__file__을 사본 src로 대조했다. 정상 선택 **2.324초 PASS**, **F2-01~04+N4의 5/5 KILLED**, survived/invalid/error0이다. 각 목표는 세션별 예외 격리·backend 닫힌 거부·UI 버튼·CLI code·외부 열거 assertion이며 import/수집 오류·timeout을 검출로 세지 않았다.

격리 사본 ruff 전체 PASS, Python9파일 format check PASS, `python -m mypy src/recoryn scripts packaging` **84 source files PASS**다. G-P06 파일과 섞인 작업 트리 전체의 정적 결과로 기록하지 않는다. 작업 트리와 사본의 G04 Python9파일 LF hash가 일치한다.

| 증거(R3 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| related.xml | `197f6ef7498ce31aa7a4dddcbb99d362491fe91710f23b691a75a72131d343a7` |
| probe-final.xml | `32331d54ee8b6b5eba8c50ab2403f2be8befbd6921d1a74e2143f7469cff2fdb` |
| mutations/results.json | `8fcce2bb1fded109960e5e3b72e498fb1fdfd4d78113cdfc001963e2dc5a5dcd` |

G04-06의 수정 작성 완료이며 같은 검토자의 독립 재확인은 대기다. FIX2에서는 관련1043을 실행했고 전체 오프라인9506을 다시 실행한 것으로 확대하지 않는다. G-P06은 동결 지점에서 이어간다. 제출10파일은 아래9파일과 최종 창의 이 문서 hash, R3/implementation-files.json에 고정한다.

| 제출 파일 | SHA256(LF, CR 제거) |
| --- | --- |
| src/recoryn/storage/library.py | `b4448c7b67930361eb441b7d5935effc80b5704aea59ad48c2a4f34ac634b270` |
| src/recoryn/app/recording.py | `d591d87ef0dbe42f54142c72fa4b012bb9a6bda08b3cee6c30e9ca86a8947c61` |
| src/recoryn/app/recovery.py | `90b269b26b50dd355d6532eebb7fe0924a66223f0431b16d8b308a090cc197be` |
| src/recoryn/cli.py | `3889ba65974c90a7966ba3f807e736e49bb1772b707daaf819958416412e0ccd` |
| src/recoryn/ui/main.py | `ba610b50e53b7209b908a610e522d701152be287546f9cd09f484fb1517feb77` |
| tests/unit/test_unfinished_sessions.py | `896463906bef9873cf2c401b93b7c6ea5bc80446bd4dd27b6d7ef4f62fa4889d` |
| tests/integration/test_unfinished_recovery.py | `52ee3203b155e9ee4ca52cee1e730c31862a3b19237ea1894742aba11aec52d6` |
| tests/e2e/test_cli_finalize.py | `e303a96b546d6c2a12de8be407492c94ccc1cc9952839ef95614a27309a8a0b3` |
| tests/ui/test_recovery_ui.py | `3b1fb1f3ee7441ea72befa27dff1469c506f0e9962acc55a0970614504619ec9` |

## 14. G04-07·08 후속 수정(FIX3)

G-P06의 29파일은 별도 LF hash로 동결했다. 이번 수정은 기존 G-P04 10파일 안에서만 수행한다. 목록은 root mutex 아래에서 DB·live 상태만 스냅샷하고 폴더 검사를 밖에서 수행하는 조회 시점의 관찰이다. UI는 한 번 얻은 목록과 경고를 함께 사용한다. 실행은 관찰을 권한으로 삼지 않고 다시 검사한다.

복구·확정은 프로세스 내 세션별 재진입 claim으로 직렬화한다. claim을 기다릴 때 root mutex를 보유하지 않는다. 파일 열거·경로 검사·해시·manifest 게시를 root mutex 밖으로 옮기고 DB 변경과 최종 generation 대조만 짧게 잠근다. 다른 스레드의 같은 세션 상태 변경·녹음 재개는 claim 동안 거부한다. 삭제 의도는 즉시 기록하고 파일 제거는 claim 종료 뒤 명시 재시도로 넘긴다. 삭제 의도가 먼저 기록되면 진행 중 확정은 FINALIZED를 게시하지 않는다. claim은 메모리 전용이며 프로세스 종료 후 남지 않는다.

입력 분할과 독립 oracle(기존 390행·manifest 4행은 유지):

| 추가군 | 분모 | 독립 oracle |
| --- | ---: | --- |
| F3-PERF | 목록 7,200묶음 / 확정 900묶음 / 복구 900묶음 = 3 | 다른 세션에 합성 48kHz PCM을 10ms 간격으로 제출. 거부·유실 frame 0, 원본 합계 일치, 관리 스레드의 실제 root mutex 연속 보유 최대 100ms 미만. 대기 시간은 제외하며 writer 자체 봉인 보유 시간은 별도로 관측·보존 |
| F3-CLAIM | 확정/복구 × 삭제/복구/두 번째 확정/재개 = 8 | 파일 검증을 barrier로 멈춘 동안 다른 세션 writer가 진전. 같은 세션 두 작업은 claim 직렬화, 삭제는 의도 선접수·파일 보존·확정 중단, 재개는 수락 전 거부 |
| F3-FAIL | 검증 예외/최종 commit 예외 = 2 | 예외 후 claim 해제, 이후 재시도 가능, 실패를 확정 완료로 표시하지 않음 |
| F3-UI | 목록 조회 1 | UI 갱신 1회에 폴더 검사 1회, 조회 시점 관찰 표시 |
| F3-LOCK | 목록/복구/봉인 3 | 실제 폴더 검사·verify_bundle 진입 시 root mutex 미보유를 직접 관측 |
| F3-VERSION | 최종 snapshot 변경 1 | 해시 뒤 generation을 바꾸면 봉인 commit 거부, FINALIZED 이벤트 0, 다음 재시도 성공 |
| F3-PROJECTION | manifest와 청크 등록 1 | 일반 projection은 같은 세션의 청크 등록을 거부하지 않음. generation 변경으로 projection만 안전 실패, 청크 frame 합 유지 |

추가 계획 분모 19, 전체 의미 행 409와 manifest 4행이다. 기존 H3의 확정 중 삭제 순서는 C00가 승인한 새 계약(삭제 의도 우선·확정 포기)으로 기대값을 변경한다. mutation은 목록/복구/봉인 검증의 root mutex 밖 이동 되돌리기 3개, claim 제거, 삭제 중 claim 무시, 쓰기 claim guard 제거, 최종 generation 재검사 제거, UI 중복 조회 복원, projection을 배타 claim으로 바꾸기 9개다. G04-01의 단일 owner 덮어쓰기, G04-02 중첩 경로 검사 제거, G04-06 세션별 예외 격리 제거 3개도 재검출한다. 실제 node 수와 측정·mutation 결과는 실행 뒤 별도 기록한다. 검사 상한을 맞추기 위한 입력 분모 축약은 하지 않는다.

초기 계측에서 모든 스레드의 root 보유 시간을 합쳐 상한을 적용하면 기존 `recoryn-writer-rec → ChunkWriter.seal`의 약 1초 봉인 때문에 실패했다. 이 스택은 녹음 writer 자체이며 G04 관리 경로와 다르다. 이번 수락 oracle은 관리 스레드의 보유 상한과 실제 동시 녹음 유실 0으로 명시하고, 전체 스레드의 최대 보유 시간도 결과에서 숨기지 않는다. 기존 ChunkWriter 내부 잠금의 별도 개선은 승인 10파일 밖이다. 일반 manifest projection은 삭제의 파일 제거와는 상호 배제하지만 녹음 청크 등록에는 배타 claim을 적용하지 않고 generation 비교로 신선도를 확인한다.

### 14.1 구현 경계와 직접 계측

증거 루트 **R4=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix3-80vdcllw`**. 착수 전 10파일이 FIX2 제출 hash와 같음을 확인했다. G-P06 29파일의 hash/부재 상태는 `g06-frozen.json`에 보존했으며 FIX3 동안 수정하지 않는다. 작업 트리를 시험하는 대신 **234dd31 git archive + 승인 G04 10파일**만 R4/isolated와 최종 R4/final에 얹었다. Python import 경로도 각 사본 src로 고정했다. 검토자의 g04b 측정 스크립트는 읽기만 했고 같은 분모·10ms 합성 PCM의 정식 시험을 별도로 작성했다. 실제 WASAPI 장치·모델·네트워크는 쓰지 않았다.

Library는 세션별 RLock을 기다리는 동안 root mutex를 잡지 않는다. claim 아래서 다른 스레드의 같은 세션 transition·chunk 등록·health 변경을 막는다. 복구 전용 ChunkWriter의 파일 작업도 세션 claim 아래서 수행한다. 삭제는 journal과 DB 의도를 먼저 기록하고 claim이 있으면 `DELETE_PENDING / SESSION_OPERATION_IN_PROGRESS`를 반환하여 파일 제거를 미룬다. 원본 제거는 claim을 얻은 뒤 root mutex 밖에서 한다. manifest는 DB 행을 복사한 뒤 descriptor 해석·정렬·검증·파일 게시를 밖에서 수행하며, 봉인 commit 직전에 generation·state_version·삭제 의도를 다시 대조한다. 일반 manifest projection은 청크 등록을 막지 않는 비배타 claim이며, 복구·확정 내부에서는 기존 배타 claim을 유지한다. 새 DB 표나 schema version 변경은 없다.

최종 코드의 `full-bt/**/measurement.json`에서 직접 얻은 수치다. 아래 시간은 관리 동작 자체이며 준비한 900묶음의 생성·시험 종료 시 녹음 봉인 시간은 포함하지 않는다. 관리 동작이 끝날 때까지 녹음을 계속했으므로 입력 제출 기간은 6초보다 길어질 수 있다.

| 동작 | 입력 | 관리 동작 시간 | 관리 스레드 root 최대 | 모든 스레드 root 최대 | 거부 블록 / 유실 frame |
| --- | --- | ---: | ---: | ---: | ---: |
| 목록 | 7,200 placeholder 묶음, 이전 세션 2트랙 | 6.039013초 | 1.114800ms | 1.109412초 | 0 / 0 |
| 확정 | 실제 900묶음 × 96,000frame = 30분 mono | 18.804878초 | 5.407200ms | 0.955675초 | 0 / 0 |
| 복구 | 같은 실제 900묶음 | 9.400352초 | 3.088700ms | 0.974564초 | 0 / 0 |

실제 녹음 writer와 동일한 기본 queue 256블록·기본 96,000frame 청크를 썼다. 세 행 모두 제출 frame 합과 확정된 녹음 청크 frame 합이 일치한다. 전체 root 최대의 긴 구간은 `long_holds`의 thread 이름과 stack으로 **기존 녹음 writer의 `_consume → ChunkWriter.seal`**임을 확인했다. 관리 스레드는 100ms 미만이지만 모든 root 보유가 100ms 미만이라는 주장은 하지 않는다. UI 목록 검사는 여전히 동기식이며 큰 폴더의 GUI 응답 지연 자체를 없앴다는 주장도 하지 않는다. 두 경계의 별도 개선 여부는 C00 판단 대상이다.

G-P05는 claim 동안 접수한 삭제 의도를 유지하고 명시 재시도에서 파일 제거를 이어가야 한다. G-P09의 유지보수 ACK는 진행 중 claim과 writer 종료를 기다려야 한다. 메모리 claim의 소멸은 별도 reader·다른 프로세스 종료의 OS 증명이 아니며 기존 coordinator의 명시 확인 계약을 대체하지 않는다.

보유 시간 상한의 범위를 확인하기 위해 **G04 파일을 전혀 얹지 않은 234dd31**도 별도 R4/baseline-src에 추출하여 실제 RecordingService로 합성 PCM 6초를 녹음했다(`baseline_writer.py`, `baseline-writer.json`). 관리 작업 없이도 writer의 `ChunkWriter.seal`에서 최대 **0.595734초**, 기존 `register_chunk`에서 0.288837초가 측정됐고 거부·유실 0, 기록량 288,000frame이었다. 이 기준 시험과 위 대용량 시험은 폴더 깊이·동시 I/O가 달라 절대 속도 비교로 쓰지 않는다. **100ms를 넘는 writer 자체 구간이 G04 없이도 존재한다**는 사실만 대조했다. FIX3의 register_chunk는 묶음 검증을 root 밖으로 옮겼지만 ChunkWriter.seal 자체는 수정하지 않았다.

### 14.2 최종 검증과 제출

최종 사본의 명령은 다음과 같다. 환경은 `PYTHONDONTWRITEBYTECODE=1`, `QT_QPA_PLATFORM=offscreen`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `HF_HUB_DISABLE_TELEMETRY=1`, `PYTHONPATH=R4/final/src`이다. basetemp는 모두 OS TEMP의 고유한 새 경로다.

```powershell
# cwd R4/final, 234dd31 + G04 10파일. 작업 트리의 G-P06은 포함하지 않음.
D:/project/Recoryn/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp R4/full-bt --junitxml R4/full.xml --durations=8 --tb=short
D:/project/Recoryn/.venv/Scripts/ruff.exe check --no-cache .
# 아래 Python 9파일에 대해 format --no-cache --check
D:/project/Recoryn/.venv/Scripts/python.exe -B -m mypy --cache-dir R4/mypy-final src/recoryn scripts packaging
```

**직접 결과: 9532 passed in 426.95s / exit0**, failure/error/skip/경고 0이다. **tests/ui 전체 366**, G-P02·G-P02b·G-P03 content/selection 시험과 기존 G04-01~06의 실제 NTFS junction·hard link 시험을 포함한다. 새 G04 4파일은 **334 + 46 + 8 + 25 = 413 node**이며 의미 행 409+manifest 4와 일치한다. node 중복 0이다. 네 파일의 JUnit testcase 시간 합은 **170.656초**다. 큰 디스크 fixture 생성과 합성 실시간 녹음이 포함된 수치이며, 분모를 줄이지 않았다. 대용량 측정 3행의 testcase 시간은 18.82·55.09·41.18초이고 위 관리 동작 시간과 구별한다.

최종 descriptor 해석을 mutex 밖으로 추가 이동하기 전 R4/isolated에서도 관련 시험과 전체 UI **1062 passed in 215.91s**를 직접 확인했다(`related.xml`). 그 뒤 코드는 위 최종 전체 9532 결과로 검증했다. 초기 선택 실행의 2건은 새 삭제 우선 계약에 맞춘 H3 기대값과 K7의 복구 전용 writer 강제 종료 hook을 조정했고, 초기 성능 3건은 모든 스레드의 mutex 상한을 적용한 결과였다. 이를 숨기거나 최종 정상본 PASS로 세지 않았다(`first.log`, `new.log`). 관련 실행 명령을 준비할 때 파일 경로 오기 때문에 collection 전에 종료한 두 번도 최종 집계에서 제외했다.

**mutation 12/12 KILLED**, survived/invalid/error 0이다. R4/mutations-final은 pyproject·src·tests·scripts·packaging을 함께 복사하고 실제 import 파일이 해당 사본 src 안인지 확인했다. 정상 선택은 PASS이고 각 mutant는 지정 기능 assertion 실패로 검출됐다. root mutex 밖 이동 되돌리기 3개는 실제 파일 검사 진입 시 mutex 미보유 assertion이 잡는다. claim 등록 제거·삭제 중 claim 무시·재개 guard 제거·최종 generation 검사 제거·UI 중복 조회·projection 배타 전환 6개, 그리고 기존 owner 덮어쓰기·세션별 경로 예외 격리 제거·중첩 경로 검사 제거 3개도 각각 검출했다. timeout·import·문법 오류를 KILLED로 세지 않았다. 이전 R4/mutations 12개와 중복 합산하지 않는다.

최종 사본 **ruff 전체 PASS, format Python9파일 PASS, mypy 84 source files PASS**다. `audit_final.py`가 234dd31 archive의 승인 범위 밖 추적 파일 차이 0, 작업 트리/최종 사본의 G04 Python9파일 LF hash 일치, G-P06 29파일의 hash/부재 상태 불변을 확인했다. 제품·시험 검증 뒤에는 결과 문서만 보강했다.

| 직접 증거(R4 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| full.xml | `b2abf462a855af238a128c36dce142d9253d148bb43f39b6e36d66d5ef63fa5a` |
| mutations-final/results.json | `b48d7ebc10696ed8cab3419df264b3f5cf2e413837034c5b092e7ac318ee4428` |

수정 작성 결과는 G04-07·08의 독립 재확인을 기다린다. 관리 경로의 100ms 상한과 1트랙 합성 PCM 유실 0을 확인했으며, 실장비·느린 저장 장치·전원 장애 내구성·모든 writer 구간의 100ms 상한을 보장하지 않는다. 기존 writer 봉인과 동기식 대용량 UI 조회의 후속 판단은 위 §14.1처럼 분리한다. G-P06은 보존한 중간 지점에서 다시 진행한다.

제출 10파일은 아래 Python9파일과 최종 창의 이 문서 hash 및 R4/implementation-files.json으로 고정한다. FIX2 대비 이번에 바꾼 파일은 library.py·main.py·integration/UI 시험·이 문서의 5개다. 다른 5파일은 FIX2 내용 그대로다.

| 제출 파일 | SHA256(LF, CR 제거) |
| --- | --- |
| src/recoryn/storage/library.py | `6597485f11545683d8b2f9c7cfaf3e4568a848ac1c1a262dd0d1d958514f1745` |
| src/recoryn/app/recording.py | `d591d87ef0dbe42f54142c72fa4b012bb9a6bda08b3cee6c30e9ca86a8947c61` |
| src/recoryn/app/recovery.py | `90b269b26b50dd355d6532eebb7fe0924a66223f0431b16d8b308a090cc197be` |
| src/recoryn/cli.py | `3889ba65974c90a7966ba3f807e736e49bb1772b707daaf819958416412e0ccd` |
| src/recoryn/ui/main.py | `52cbd46a1df5aec37d41b7b426ff1b2485604054ea6a5fb60fbcf027be177f0c` |
| tests/unit/test_unfinished_sessions.py | `896463906bef9873cf2c401b93b7c6ea5bc80446bd4dd27b6d7ef4f62fa4889d` |
| tests/integration/test_unfinished_recovery.py | `4794b7f9a355233e9d3143b846e3c366a9fb050d5d912a111d15fd543b9d5bb1` |
| tests/e2e/test_cli_finalize.py | `e303a96b546d6c2a12de8be407492c94ccc1cc9952839ef95614a27309a8a0b3` |
| tests/ui/test_recovery_ui.py | `9f391d615ac6facae678e121641e2cb7e7b4b8d848fc958a7251327ff368b960` |

## 15. G04-09·10 후속 수정(FIX4)

C00 재확인 3은 G04-01~08을 유지하고, live 거부보다 앞서는 배타 claim(G04-10 S1)과 GUI thread 동기 조회(G04-09 S3)를 수정 대상으로 지정했다. G-P06의 비용 DTO·UI 및 새 시험 작성 지점에서 29파일의 hash/부재를 다시 동결한다. 이번 범위는 기존 G04 10파일이다.

계약 보강: 삭제 의도·live·version 거부는 claim을 기록하는 **같은 root mutex 구간에서, 기록보다 먼저** 판정한다. 녹음 owner가 live인 청크 등록은 다른 작업의 claim으로 거부하지 않는 방어선도 둔다. 조회는 별도 worker에서 수행하고 GUI는 ‘확인 중’을 표시한다. 요청 세대로 늦은 결과를 버리며 연속 요청은 최신 한 건으로 합친다. 녹음 제어 worker와 조회 worker를 분리하여 Stop이 조회 뒤에서 대기하지 않게 한다. 닫기 때는 조회 종료 ACK 뒤에 DB를 닫는다.

추가 입력 분할과 독립 oracle(409 의미 행+manifest4 유지):

| 군 | 분모 | oracle |
| --- | ---: | --- |
| F4-LIVE | recover/finalize 2 | 480frame마다 봉인하며 10ms 간격 3초 PCM + 반복 요청. 배타 claim 기록 0, 거부 블록·유실 0, 녹음 지속, 확정 수락 0 |
| F4-ADMIT | live×2, deleted×2, stale finalize, missing finalize = 6 | 거부될 요청은 claim set 관찰 0. recover에는 expected_version이 없어 stale 조합을 만들지 않음 |
| F4-WRITER | 잘못된 다른 claim 강제 주입 1 | live RecordingService의 청크 등록은 실패하지 않음. 이 시험은 사전 판정의 별도 방어선 검증 |
| F4-UI | background/세대 역전/연속 요청/실패/close ACK/제어 독립 6 | GUI thread 열거 0, 즉시 ‘확인 중’, 최신 결과만 게시, 조회 오류를 0건으로 표시 금지, DB 수명과 Stop 독립 |

mutation 계획: live 사전 판정 제거, writer 방어선 제거, version 사전 판정 제거, GUI 동기 조회로 되돌림, 세대 비교 제거, close ACK 제거. root mutex 표는 FIX3와 같은 7,200/900/900 입력으로 다시 측정한다. 행 수·시험 node·최종 결과는 구현 후 별도 기록하며 비결정적 클릭 시험만으로 사전 판정 검출을 주장하지 않는다.

### 15.1 구현·분모와 원 반례

증거 루트 **R5=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix4-heu075fs`**. 착수 시 10파일이 FIX3 제출 hash와 같음을 확인했다. G-P06은 비용 DTO·UI 및 새 시험 작성 지점에서 멈췄으며 29파일의 hash/부재 상태를 R5/g06-frozen.json에 동결했다. **234dd31 git archive + G04 10파일**만 R5/isolated에 얹어 판정했다.

`_admit_session`은 `_session_operation`의 claim 기록과 같은 root mutex 구간에서 삭제·live·expected_version·없는 세션·직접 seal의 잘못된 상태를 먼저 판정한다. 삭제된 recover의 기존 DELETE_PENDING 반환도 claim 없이 유지한다. `register_chunk`는 live owner/writer가 있으면 다른 작업의 claim으로 거부하지 않는다. 비 live 세션의 claim과 봉인 전 generation 대조는 유지한다.

목록 폴더 검사는 녹음 제어 pool과 다른 단일 worker pool에서 수행한다. 연속 조회는 실행 중 한 건과 최신 대기 한 건으로 합친다. GUI의 세대 검사로 오래된 성공·실패 결과를 버리고 ‘확인 중’을 유지한다. 조회 중에는 확정만 보류하며 녹음·일시정지·Stop 제어를 막지 않는다. 닫기는 capture를 먼저 종료하고 **제어 worker에서** 조회 pool의 종료 ACK를 기다린 뒤 나머지 store를 닫는다. GUI thread에서 waitForDone을 호출하지 않는다.

비동기 결과가 기존 G04-03/04의 상세 복구·확정 결과를 덮지 않도록 명시 검토 결과를 세션·state_version에 연결해 유지한다. 상태 버전이 달라지거나 다른 세션을 선택하면 일반 상세 표시로 돌아간다. 목록 재구성 중의 일시적 선택 신호는 차단하고 마지막 선택을 한 번 반영한다. DIRECTORY_ONLY에 ContentStore.load를 호출하지 않는 기존 경계도 유지한다.

추가 **15행**, 전체 **424 의미 행 + manifest4 = 428 node**다. 파일별 node는 unit340 / integration49 / CLI8 / UI31이다. F4-ADMIT의 publication 관측은 거부된 요청이 나중에 writer 방어선 덕분에 무해해졌다는 사실과 독립적으로 claim 기록 0을 검증한다.

실제 RecordingService, 480frame마다 봉인, 48kHz·10ms 간격 300블록·3초 제출에서 직접 얻은 값이다. 두 경우 모두 제출 PCM와 최종 청크 bytes가 같고 **300청크·144,000frame**이다.

| 반복 요청 | 거부된 호출 | ACCEPTED | 배타 claim 기록 | 거부 블록 / 유실 frame | 3초 뒤 녹음 |
| --- | ---: | ---: | ---: | ---: | --- |
| recover | SESSION_LIVE808 + 기존 Live writer 코드16 | 0 | 0 | 0 / 0 | accepting=True, storage_failed=False |
| finalize | SESSION_LIVE838 | 0 | 0 | 0 / 0 | accepting=True, storage_failed=False |

검토자의 원 `test_g04c_live_claim_race.py`(LF SHA256 `d492577c3634bf58ca18dde43e4b35d093a9cba67bd848fbab3070033014a7f6`)를 내용 변경 없이 TEMP에 복사해 **4 passed / 42.74s**를 재확인했다. 반복 recover/finalize 2행과 느린 journal 단일 클릭 2행이다. 원본 파일·검토 문서는 수정하지 않았다.

### 15.2 root mutex 재측정

FIX3와 같은 입력·meter이며 관리 스레드의 연속 보유와 전체 thread 최대를 구별한다. 100ms를 넘는 전체 최대는 이전처럼 기존 writer의 `ChunkWriter.seal` 스택에서 관측됐다. 아래 관리 동작 시간에는 대량 fixture 생성과 종료 후 녹음 봉인 시간이 들어 있지 않다.

| 동작 | 입력 | 관리 동작 시간 | 관리 root 최대 | 전체 root 최대 | 거부 / 유실 |
| --- | --- | ---: | ---: | ---: | ---: |
| 목록 | 7,200 placeholder 묶음 | 7.215448초 | 1.634700ms | 1.291876초 | 0 / 0 |
| 확정 | 실제 900묶음·30분 mono | 20.909382초 | 3.864800ms | 1.057051초 | 0 / 0 |
| 복구 | 같은 실제 900묶음 | 9.794169초 | 3.363900ms | 1.160406초 | 0 / 0 |

관리 스레드는 세 행 모두 100ms 미만이며 제출 frame 합과 저장 frame 합이 같다. 이 시간 값을 장치·디스크 전반의 보장으로 확대하지 않는다. GUI 응답성은 별도의 gate/heartbeat/thread ID 시험으로 검증했으며 이 표는 GUI 시간을 재는 표가 아니다.

### 15.3 실행·mutation·제출

환경은 §14.2처럼 offscreen·bytecode 억제·HF/transformers offline·telemetry 차단이고, `PYTHONPATH=R5/isolated/src`, `-p no:cacheprovider`, **`-W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning`**, 고유 OS TEMP basetemp를 사용했다.

관련 명령은 §14의 신규 4파일·storage/integrity/PCM oracle·app_service·recording_control·desktop·capture·power·playback·CLI·process_crash·tests/ui 전체에 **tests/unit/test_content.py와 tests/integration/test_selection_version_cas.py**를 함께 지정했다. **1383 passed in 288.26s / exit0**, failure/error/skip/경고0이다. **UI 전체372, G-P03 content103·selection203**을 포함한다. 네 G04 파일의 testcase 시간 합은 231.483초다. FIX4에서는 전체 9,000여 node를 다시 돌린 것으로 기록하지 않는다.

정상 관련 실행 후 ACK oracle을 더 강하게 만들었고 **최종 UI31 / 5.11s PASS**를 별도로 실행했다. 다른 제품·시험 파일은 바꾸지 않았다. 초기 선택 실행은 17 PASS·기존 U5/U6 상세 덮어쓰기 실패2였고 제품을 보완했다. 다음 UI+unit 실행은 710 PASS·소유한 FIX2 UI의 비동기 완료 대기 누락2였고, 정상 세션을 고르기 전 조회 완료를 기다리도록 시험을 적응했다. 이 실패를 정상본 PASS로 합산하지 않았다.

**최종 mutation 12/12 KILLED**, survived/invalid/error0이다. pyproject/src/tests/scripts/packaging을 함께 복사하고 각 실제 import 위치가 사본 src인지 확인했다. 정상 선택은 18.61초 PASS다. F4-M01은 live 사전 판정을 제거하되 writer 방어선은 남긴 mutant이며 **실제 반복 클릭 G04-10 시험의 claim publication assertion이 검출**한다. writer 방어선·version 사전 판정·GUI worker 이동·세대 검사·reader ACK 제거도 각각 검출했다. FIX3의 root 밖 이동 3개, 기존 owner 덮어쓰기·예외 격리·중첩 경로 검사 3개도 재검출했다.

초기 ACK 제거 mutant **1개가 살아남았음**을 R5/mutations에 보존한다. 기존 시험은 종료 시작 직후 busy만 봐서 control worker가 아직 진행하지 않은 경우를 구별하지 못했다. 최종 시험은 실제 wait 진입과 다음 shutdown 단계의 이벤트를 관측하고 reader 완료 전 다음 단계 진입을 거부한다. 강화한 정상 시험 PASS 후 R5/mutations-final에서 12개를 다시 실행해 ACK 제거도 assertion 실패로 검출했다. timeout·import·구문 오류를 검출로 세지 않는다.

최종 **ruff 전체 PASS, format Python9파일 PASS, mypy 84 source files PASS**다. 결과 보강은 문서와 강화한 UI 시험뿐이며 제품 Python 파일은 정적 검사 후 바꾸지 않았다. `audit.py`는 승인 범위 밖 추적 파일 차이0, 작업 트리/사본 Python9파일 LF hash 일치, 428node와 중복0, G-P06 29파일 불변을 확인했다.

| 직접 증거(R5 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| related.xml | `7e77edc6025c93bd4da1c65f3ff850afe6fdeb05dabb2cfed652515cd4256fbb` |
| ui-final.xml | `93fe5a8658d51bedc9a702550f113725e6f38e675e57b726c57651938672eace` |
| probe.xml | `983a53290f874368b4e31097575d2c89c567e462732274e798a2a7aa32b59fda` |
| mutations-final/results.json | `82122d3a11b40b75e276783ca72c280dcfd4e9c4975e9dd4c2dd5c1c9338f585` |

G04-09·10의 수정 작성 결과는 같은 검토자의 독립 재확인을 기다린다. 실제 음성·GPU·모델·네트워크·vault 쓰기는 하지 않았다. 기존 writer 봉인 자체의 긴 root 구간과 실장비·전원 장애는 §14처럼 이번 보장 밖이다. G-P06은 동결한 지점으로 돌아간다.

FIX3 대비 바뀐 파일은 library.py·main.py·unit/integration/UI 시험·이 문서의 6개다. 제출 10파일은 아래 Python9파일과 최종 창의 문서 hash, R5/implementation-files.json으로 고정한다.

| 제출 파일 | SHA256(LF, CR 제거) |
| --- | --- |
| src/recoryn/storage/library.py | `962f34bcbad5aaf1a719ca35d4eccf0e9589951e800de0755328f39e7143ac0c` |
| src/recoryn/app/recording.py | `d591d87ef0dbe42f54142c72fa4b012bb9a6bda08b3cee6c30e9ca86a8947c61` |
| src/recoryn/app/recovery.py | `90b269b26b50dd355d6532eebb7fe0924a66223f0431b16d8b308a090cc197be` |
| src/recoryn/cli.py | `3889ba65974c90a7966ba3f807e736e49bb1772b707daaf819958416412e0ccd` |
| src/recoryn/ui/main.py | `8503ecc3546ca965dc834cec067ee19bc46b77537e96fd1f451cf9c11a316680` |
| tests/unit/test_unfinished_sessions.py | `d6d54873dd2255141d02286d2102844dceccea5af61a95b5ae9234ecb39fcc3d` |
| tests/integration/test_unfinished_recovery.py | `9fb3d5b0a392996bf36709f4a0976a72b90a60eda639f8db2667b51161d51ff0` |
| tests/e2e/test_cli_finalize.py | `e303a96b546d6c2a12de8be407492c94ccc1cc9952839ef95614a27309a8a0b3` |
| tests/ui/test_recovery_ui.py | `fb7381d89bc03711e731924520851dde0f45add5a26996d1cc7b19c00cf102ea` |

## 16. 관리 작업 보유 시간 oracle 정정(FIX5)

C00의 정확한 tree `00cf4ce9` 전체 실행에서 PERF 3행은 거부 블록 309/432/133으로 실패했으나 같은 세 행의 단독 재실행 두 번은 모두 PASS였다는 보고를 받았다. C00이 관측한 관리 root 최대는 1.6~6.4ms이며, 0.9~1.9초의 긴 보유는 writer의 `_consume → seal → __exit__`였다. 이 수치는 C00 보고에서 옮긴 것이며 이번 작업자의 직접 재측정과 구별한다. 기존 §15.2 및 검토자의 유실 0 측정은 해당 실행의 관측으로 보존한다.

입력·분모는 기존 `G04-F3-PERF-inventory-7200/finalize-900/recover-900` **3행 그대로**다. 독립 oracle은 (1) 관리 스레드의 최장 연속 root 보유 <50ms, (2) 50ms 이상 보유 이력 중 관리 스레드 0건, (3) 손으로 정한 목록 7,200묶음·확정 900묶음/86,400,000frame·복구 900묶음의 결과 성공이다. 거부 블록·유실 frame·저장 frame·전체 root 최장은 측정하고 출력하되 관리 작업과 무관한 writer seal 지연까지 유실 0으로 단정하지 않는다. writer의 fsync·scan·rename·재해시 구간 개선은 C00이 분리한 저장 계층 S2 후속이다.

승인된 시험·문서 두 파일만 바꾼다. `234dd31 git archive + G04 10파일` 사본에서 정상 3행 반복과 다른 무거운 시험 동시 실행을 계획한다. 임시 사본에서 각 관리 동작 전체를 root mutex 안으로 되돌리는 mutant 3개를 새 보유 시간 assertion으로 검출한다. 정상/부하/변이 결과 및 ruff·format·G-P06 동결 hash 대조는 실행 뒤 이 절에 기록한다. 시험 분모를 축소하거나 제품 코드를 바꾸지 않는다.

### 16.1 직접 실행 결과

증거 루트 **R6=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix5-j17ie7p3`**. 착수 전 G04 10파일은 C00의 tree `00cf4ce9`와 LF hash가 전부 같았다(`starting-tree-match.json`). G-P06 29파일은 `g06-frozen.json`으로 동결했다. R6/isolated는 **234dd31 git archive + G04 10파일**이며 그 밖의 추적 파일 차이 0을 직접 대조했다. 실제 import 위치가 사본 src임을 매 실행 확인했다.

명령은 `D:/project/Recoryn/.venv/Scripts/python.exe -B -m pytest tests/integration/test_unfinished_recovery.py::test_management_never_blocks_another_recording -q -s -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp <R6의 실행별 고유 폴더> --junitxml <R6의 실행별 XML>`이다. `run.py`와 `results.json`에 실제 전체 인자를 보존했다. offscreen·bytecode 억제·HF/transformers offline 환경이며 실제 장치·모델·네트워크를 쓰지 않았다.

| 실행 | 동작 | 관리 시간(초) | 관리 root 최대(ms) | 전체 root 최대(초) | 거부 블록 | 유실 frame | 관리 ≥50ms 건수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| repeat-1 | 목록 | 6.101822 | 1.117600 | 1.122999 | 0 | 0 | 0 |
| repeat-1 | 확정 | 20.569377 | 4.423700 | 1.072686 | 0 | 0 | 0 |
| repeat-1 | 복구 | 9.572575 | 4.004800 | 1.015792 | 0 | 0 | 0 |
| repeat-2 | 목록 | 6.146646 | 1.142200 | 1.202815 | 9 | 4320 | 0 |
| repeat-2 | 확정 | 18.382939 | 4.717100 | 1.008385 | 233 | 111840 | 0 |
| repeat-2 | 복구 | 8.757544 | 4.045600 | 0.981206 | 0 | 0 | 0 |
| under-load | 목록 | 6.811393 | 1.112700 | 1.236325 | 37 | 17760 | 0 |
| under-load | 확정 | 20.476407 | 6.126500 | 1.008439 | 263 | 126240 | 0 |
| under-load | 복구 | 10.133753 | 3.880500 | 1.012628 | 21 | 10080 | 0 |

단독 3행을 두 번 돌려 **6 PASS**였다. 부하 조건에서는 같은 사본에서 별도 pytest 프로세스가 `tests/property/test_pcm_storage_oracle.py`와 동일 PERF 3행을 실행하는 동안 주 프로세스도 PERF 3행을 실행했다. 주 프로세스 **3 PASS**, 부하 프로세스 **4 PASS**로 합계 **13 PASS**, failure/error/skip/경고 0이다. 전체 회귀를 새로 돌렸다는 뜻은 아니다.

| 실행 | PASS node | pytest 시간(초) |
| --- | ---: | ---: |
| repeat-1 | 3 | 114.657 |
| repeat-2 | 3 | 127.227 |
| under-load | 3 | 143.137 |
| load-worker | 4 | 146.342 |

부하 프로세스 자체의 관리 root 최대도 19.738700ms였고 관리 ≥50ms 이력은 0건이다. 정상 12개 PERF 실행에서 50ms 이상 보유한 thread는 모두 `recoryn-writer-rec`, 스택은 `_consume → seal → __exit__`였다. 유실이 관측된 실행도 숨기지 않고 위 표와 각 `measurement.json`에 남겼으며 이를 G04가 만든 유실 또는 저장 계층 전체의 유실 0 보장으로 해석하지 않는다.

검토자 원 측정은 `docs/reviews/g04-unfinished-session-recheck.md`의 RECHECK 4/R4-5에서 목록 7,200묶음 **8.989초·유실 0**, 30분 세션 확정 **15.636초·유실 0**이었다(검토 문서 인용, 이번 직접 실행 아님). 이 증거 및 §15.2의 직접 유실 0 관측은 이력으로 그대로 보존한다.

### 16.2 mutation·정적 검사·범위

각 mutant는 별도 TEMP 사본에 pyproject/src/tests/scripts/packaging을 함께 복사하고 실제 import 위치를 검사했다. 한 관리 함수 전체를 `with self._mutex:`로 감싼 변이이며 나머지 두 함수는 바꾸지 않았다.

| 변이 | 되돌린 함수 | 해당 관리 root 보유(초) | 목표 assertion | 결과 |
| --- | --- | ---: | --- | --- |
| F5-M01 | `unfinished_inventory` | 4.269691 | `max(meter.management_holds) < 0.05` | KILLED |
| F5-M02 | `finalize_unfinished` | 12.680310 | `max(meter.management_holds) < 0.05` | KILLED |
| F5-M03 | `recover_session` | 6.216239 | `max(meter.management_holds) < 0.05` | KILLED |

**3/3 KILLED**, survived/invalid/import 오류/timeout 0. 정상본이 통과한 같은 case ID의 실제 assertion 실패로 검출했다. 변이 diff·원본/변이 source SHA·실행 인자·실패 node는 R6의 `mutant-*.diff`, `results.json`, `mutation-*.xml/log`에 보존했다.

`ruff check tests/integration/test_unfinished_recovery.py`와 `ruff format --check tests/integration/test_unfinished_recovery.py`는 PASS다. 제품 코드는 바꾸지 않았으며 이 두 파일 외 G04 8파일과 G-P06 29파일은 착수 hash 그대로다. 최종 사본도 지정 10파일 이외에는 234dd31 그대로다. 독립 재확인과 C00 승인을 기다리며 G-P06을 동결 지점에서 재개한다.

| 증거(R6 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| repeat-1.xml | `27218891ad33f5f9405ce0d05449b73b67bfeeab603027a5599bfe8a497fec3a` |
| repeat-2.xml | `7ee76161290c5be563fd0c89e663d5a25c6145e3e661eb2bb4b5064f6e60c7be` |
| under-load.xml | `1dd1521f2547d923717a2a6f69de218c2789a86a6c5e9e9749aee0a1ece198f1` |
| load-worker.xml | `02b538116a4f278563bd595149db3954d3c4088848aa4e265e5ae96753783332` |
| results.json | `3aece937066a105a6788f3b0fbc8a5732be132fe34d4b35d697ba9d4047c29f4` |

### 16.3 측정 완료 대기와 추적성 보강(FIX6 / G04-12)

C00의 최종 tree `ce060567` 전체 실행에서 확정 900묶음 행이 기존 30초 창을 넘겨 실패했고 나머지 9,546건은 PASS였다는 보고를 받았다. 동시 부하로 전체가 710초까지 늘었다는 관측은 C00 보고이며 이번 직접 측정과 구별한다. 관리 동작이 30초 안에 끝나야 한다는 요구는 G04 계약이 아니므로, 생성 frame 수에 의한 30초 제한을 없애고 관리 작업이 끝날 때까지 10ms 합성 블록 제출을 계속한다. 무한 대기 방지용 wall clock 상한만 **300초**로 둔다. 기존 입력 3행·case ID·관리 root <50ms·관리 장기 보유 0건·결과 성공 oracle은 그대로다.

writer seal의 fsync·scan·rename·재해시 root 구간은 **G-P15(S2, `docs/implementation/v1-gap-plan.md`의 2차 후속 단위)**다. 이번 수정은 그 저장 계층 결함을 고친 것이 아니며 거부·유실은 계속 측정값으로 남긴다. RECHECK 5의 문서 지적 **G04-12**에는 이 ID와 아래 최종 시험 LF hash를 보강하여 대응한다. 문서 자체의 최종 LF hash는 제출 창과 TEMP 파일 목록에 남긴다.

확인 계획은 `234dd31+G04 10파일` 사본에서 3행 반복과 별도 PCM/대용량 시험 동시 부하다. 실제 관리 작업 전에 TEMP에서 32초 지연을 주는 추가 선택 실행으로 30초를 넘겨도 합성 녹음이 계속되고 실제 900묶음 확정이 성공하는지도 확인한다. 제품이나 CI 시험에 고정 지연을 넣지 않는다. 실행 결과·변경 시험 hash·ruff·format·G-P06 29파일 불변 대조는 완료 후 이 절에 기록한다.

| FIX6 변경 시험 | SHA256(LF, CR 제거) |
| --- | --- |
| tests/integration/test_unfinished_recovery.py | `7871d9415ab921e3f4a7a7c99d20bf505c1afbef8c6da7e445281b524f73ecee` |

이 문서의 최종 hash는 제출 창 및 증거 루트의 `implementation-files.json`에 기록한다. 문서에 자신의 최종 hash를 삽입하지 않으며, 위 시험 hash와 기존 FIX5 증거 hash를 구별한다.

### 16.4 FIX6 직접 실행 결과

증거 루트 **R7=`C:/Users/gangd/AppData/Local/Temp/recoryn-g04-fix6-glvlsrg5`**. 착수 시 G04 10파일은 `ce060567`과 LF hash가 모두 같았고(`starting-tree-match.json`), R7/isolated는 **234dd31 git archive + G04 10파일**로 만들었다. G-P06 29파일은 `g06-frozen.json`으로 동결했다. 수정은 이 문서와 integration 시험 두 파일뿐이다. ruff check·format --check는 PASS다.

기존과 같은 offscreen·bytecode 억제·HF/transformers offline, `-p no:cacheprovider`, 고유 TEMP basetemp, `-W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning`를 사용했다. 각 실행의 실제 import 위치가 해당 사본 src인지 확인했다. 실제 음성·장치·모델·네트워크를 쓰지 않았다.

| 실행 | PASS node | pytest 시간(초) | 구성 |
| --- | ---: | ---: | --- |
| repeat-1 | 3 | 127.910 | 기존 PERF 3행 |
| under-load | 3 | 128.766 | 같은 3행, 아래 부하 프로세스와 동시 |
| load-worker | 4 | 130.204 | PCM oracle + 기존 PERF 3행 |
| over-30-seconds | 1 | 92.543 | 실제 900묶음 확정 앞에 TEMP 전용 32초 지연 |

합계 **11 PASS**, failure/error/skip/경고 0이다. 고정 지연은 R7의 별도 pytest plugin `g04_fix6_delay.py`에만 있고 제품·CI 시험에는 없다. 전체 회귀를 새로 실행한 수치가 아니다. 관리 ≥50ms 이력은 모든 정상 실행에서 0건이다.

| 실행 | 동작 | 관리 시간(초) | 관리 root 최대(ms) | 전체 root 최대(초) | 거부 블록 | 유실 frame |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| repeat-1 | 목록 | 5.798155 | 1.155 | 1.159693 | 0 | 0 |
| repeat-1 | 확정 | 19.033938 | 13.364 | 1.041765 | 144 | 69120 |
| repeat-1 | 복구 | 9.522084 | 3.684 | 1.122028 | 0 | 0 |
| under-load | 목록 | 7.292192 | 1.609 | 1.244671 | 0 | 0 |
| under-load | 확정 | 23.363396 | 4.254 | 1.239644 | 174 | 83520 |
| under-load | 복구 | 11.704887 | 2.066 | 1.186736 | 24 | 11520 |
| 32초 인위 지연 | 확정 | 51.290560 | 3.970 | 0.962786 | 0 | 0 |

32초 지연 행에서는 관리 작업 완료까지 합성 **2,486,400frame**을 제출했고 같은 수가 저장됐다. 30초를 넘긴 후에도 제출을 계속했다는 직접 관측이며 원본 보존·유실 0의 일반 보장으로 확대하지 않는다. 다른 실행의 유실은 위 표에 그대로 기록했고, 긴 writer 보유는 G-P15와 구별한다. 부하 프로세스의 별도 측정도 R7/load-worker-bt의 `measurement.json`에 보존했다.

추가 대조로 별도 TEMP 사본에서 옛 `index < 3000` 조건만 복원했다. 동일 32초 plugin과 실제 900묶음 입력에서 **`assert 3000 < 3000`으로 1 FAIL / 75.818초**, 수집/error/skip 0이다(`old-window-control.xml/log`). 지연 전 fixture 생성과 실패 후 reader/writer 정리가 포함된 총 시간이며, 300초 상한 실패로 오인하지 않는다. 새 조건의 51.29초 성공과 옛 조건의 실패를 대조했다. 기존 mutex oracle은 변경하지 않았으므로 FIX5의 변이·검토 증거도 이력으로 유지한다.

R7/run.py·results.json에 실제 명령과 import 위치를, 각 실행 XML/log와 basetemp에 관측을 남겼다. 최종 `implementation-files.json`과 `final-audit.json`은 G-P06 29파일 불변·G04 나머지 8파일 불변·사본의 비소유 추적 파일 차이 0을 대조한다. G04-12의 작성자 조치와 FIX6의 독립 재확인은 C00에게 넘기고 G-P06을 재개한다.

| 증거(R7 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| repeat-1.xml | `e4bcf4fa588cd48aeeb7f72135c6bb7ffbd2023d20c43838fade8595299042c9` |
| under-load.xml | `20f3cbb364866cd28787901f97e2e28e0811d537d0fb44d4855a1f0cdc37b59e` |
| load-worker.xml | `eeb8ce86afa765489267d6d92031ce139c4a46932f61f375d1901f6ff912f70a` |
| over-30-seconds.xml | `ac0085fd6b2cab1eb1048c27c513044241c40c6ba683b950f64e0de080e9918d` |
| old-window-control.xml | `73d47e51808d7904b757dbac571c168413d74a584828b632410a1df1d336bfb1` |
| results.json | `338e303b7ae840cb56487964c4b1759e9dbdd10002ca4c1c436c85c08bec8d85` |

## 17. GT-P03 / GT03 — live 반복 거부 시험의 수락 회계

C00이 CI run45129655909의 core3.11/3.13 실패를 GT-P03으로 배정했다. 저장한 원문 `build/ci-evidence/g04-core3.11.log`에서 recover/finalize의 `rejected == 0`이 각각 3/4로 실패했고 나머지 9545건은 PASS, 3.13 원문에서는 finalize가 38로 실패하고 나머지 9546건은 PASS였음을 직접 대조했다. 이는 사용자 로그 사본의 관측이며 실제 GitHub runner를 여기서 재실행한 것은 아니다. 공격적 `chunk_frames=480`과 300회·10ms 제출은 유지한다.

입력 분할은 recover/finalize 2종, 자연 실행/동시 부하, 제출 수락/QUEUE_DROP이다. 기존 의미 행 `G04-F4-LIVE-recover/finalize` **2행**과 독립 writer 방어 행 **1행**을 유지한다. 반복 실행을 새 의미 행으로 세거나 300개 수락/거부 열의 전수 실행으로 부르지 않는다. 별도 TEMP gate는 첫 블록을 writer가 꺼낸 뒤 첫 seal을 300번째 제출까지 대기시켜 기본 큐256에서 수락257·거부43을 강제한다. 이 제어 trace는 새 회계 assertion이 거부0에서만 통과하는지 확인하는 보강이며 제품·CI 시험에는 gate를 넣지 않는다.

독립 oracle은 제출300·frame480·고정 PCM data에서 손계산한다. 거부 R은 측정·출력하고, 수락 N=300−R에 대해 dropped_frames=R×480, 저장 descriptor 수=N, 저장 frame=N×480, 이어 붙인 audio=data×N이어야 한다. health gap의 reason은 모두 QUEUE_DROP이며 합계도 R×480이다. worker 종료, 허용된 live 거부 코드만, ACCEPTED 없음, claim publications=[], writer_error 없음, 종료 전 accepting=True·storage_failed=False는 그대로 검사한다. QUEUE_DROP 자체는 writer seal 지연 **G-P15**의 관측이고, claim 회귀는 publications·writer_error/저장 실패로 판정한다.

기준은 **8e09b62**의 TEMP archive + 지정 시험/문서 두 파일뿐이다. G-P05가 수정 중인 storage/library.py·ui/main.py·cli.py를 작업 트리에서 복사하지 않는다. G-P06 29파일도 hash로 동결한다. 정상 반복·실제 무거운 시험 동시 실행·TEMP gate 보강, 거부 전 live 사전 판정 제거 mutant, writer의 claim 방어를 되돌린 mutant, ruff·format을 확인한 뒤 아래에 실제 결과와 hash를 기록한다.

### 17.1 CI 원문과 판정 범위

두 로그의 실패 위치는 기존 `rejected == 0 and …`의 첫 항이며, 그 뒤 flags·writer_error assertion까지 CI가 통과했다고 해석하지 않는다. QUEUE_DROP 원인 판단은 C00 결정·RECHECK 4의 클릭 없는 대조·RecordingService.submit의 큐 거부 회계 경로에 근거한다. 로컬 제어 trace와 아래 변이로 queue 거부와 claim 오류를 분리했다. 실제 CI 3.11/3.13 재실행은 C00의 후속 검증이며 여기서는 **Windows 로컬 Python3.13.1**로 실행했다.

| 읽은 CI 로그 | SHA256(LF, CR 제거) |
| --- | --- |
| build/ci-evidence/g04-core3.11.log | `bac5c9125bf72163de33fc6a7dcd0de1e9d0ffed06fe16ea55296a2061207e96` |
| build/ci-evidence/g04-core3.13.log | `6bd0b35f9c1aed4ac16c803b392d03ad8266bc32b98daf52faab25da5a430ac5` |

### 17.2 직접 실행 결과

증거 루트 **T=`C:/Users/gangd/AppData/Local/Temp/recoryn-gt03-66n18lq3`**. 착수 전 두 소유 파일은 8e09b62와 LF hash가 같았다. T/isolated는 그 commit archive에 수정한 두 파일만 복사했다. G-P06 변경이나 G-P05 작업 트리를 복사하지 않았으며 제품 코드를 바꾸지 않았다. 실제 import는 각 사본 src로 확인했다.

명령은 절대 Python 경로의 `-B -m pytest <선택 node> -q -s -p no:cacheprovider -W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning --basetemp <T의 실행별 고유 폴더> --junitxml <T의 실행별 XML> --tb=short`다. offscreen·bytecode 억제·HF/transformers offline이며 실제 장치·모델·네트워크·계정·vault 쓰기·설치를 하지 않았다. 실제 전체 인자와 import 경로는 T/run.py 및 실행별 result.json에 있다.

| 실행 | PASS node | JUnit suite 시간(초) | 구성 |
| --- | ---: | ---: | --- |
| normal | 3 | 36.009 | live2 + 독립 writer 방어1 |
| repeat | 2 | 33.690 | 같은 live2 반복 |
| under-load | 2 | 36.330 | 아래 별도 무거운 프로세스와 동시 live2 |
| load-worker | 4 | 136.628 | PCM oracle + 목록7200·확정900·복구900 |
| controlled-drop | 2 | 34.249 | TEMP queue gate + 같은 live2 |

합계 **13 PASS**, failure/error/skip/경고 0이다. 부하 프로세스의 첫 시험 실행 신호를 확인한 뒤 target을 시작했고 target 종료 때도 부하 프로세스가 실행 중이었다. 시간은 subprocess 전체 경과와 구별한 XML의 suite 시간이다. 전체9547건을 다시 돌렸다는 뜻은 아니다.

| live 관측 | 행 수 | 거부 R | 수락 N | dropped/gap frame | descriptor | 저장 frame | 저장 bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal/repeat/under-load의 recover·finalize | 6 | 0 | 300 | 0 | 300 | 144000 | 288000 |
| controlled-drop recover | 1 | 43 | 257 | 20640 | 257 | 123360 | 246720 |
| controlled-drop finalize | 1 | 43 | 257 | 20640 | 257 | 123360 | 246720 |

모든 정상 live 관측에서 claim 게시0·writer_error=None·종료 전 accepting=True/storage_failed=False였고 허용된 거부 코드만 있었다. 제어 행의 gap은 QUEUE_DROP 한 구간이며 frame 합20640이었다. health_snapshot의 accepted/dropped와 stop 후 영속 capture_health의 gap을 대조하고 실제 descriptor·frame·이어 붙인 PCM 전체를 손계산한 N과 비교했다. 제어 gate는 T/gt03_queue_gate.py에만 있으며 CI 시험에는 지연이나 큐 크기 변경을 넣지 않았다. 자연 실행에서 이번에 거부0이었던 사실을 CI의 유실0 보장으로 확대하지 않는다.

### 17.3 mutation과 제출

동일 archive를 각 TEMP 사본에 pyproject/src/tests/scripts/packaging과 함께 복사하고 한 결함씩 주입했다. 제품 원본과 G-P05 파일은 수정하지 않았다.

| 변이 | 실제 검출 node | 실패 근거 | 결과 |
| --- | --- | --- | --- |
| A: _admit_session의 live 사전 판정 제거, writer 방어 유지 | G04-F4-LIVE-recover | publications374건, `publications == []` 실패 | KILLED |
| B: live writer도 다른 작업 claim에 막히도록 등록 방어 되돌림 | test_live_writer_admission_has_an_independent_claim_defense | writer_error가 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`, None assertion 실패 | KILLED |

**2/2 KILLED**, survived/invalid/import 오류/timeout 0이다. 정상 목표 선택이 먼저 PASS했으며 위 assertion 실패를 각각 확인했다. T의 diff·results.json·mutation XML/log에 원본/변이 hash와 명령을 보존했다. ruff check·format --check도 PASS다. `final-audit.json`은 비소유 추적 파일의 archive 대비 차이0, G-P06 29파일 불변, 작업 트리/사본 시험 hash 일치를 대조한다.

| GT-P03 변경 시험 | SHA256(LF, CR 제거) |
| --- | --- |
| tests/integration/test_unfinished_recovery.py | `3f64331e31397266cf500f3cd1bf7978a9fbab0d7b1b533bfc61cc53fc1c2bbd` |

이 문서의 최종 hash는 제출 창과 T/implementation-files.json에 기록한다. GT-P03 작성자 검증 결과이며 독립 재확인·원격 CI 재실행은 C00에게 넘긴다. G-P15의 writer seal 개선은 이 단위 밖에 그대로 남는다.

| 직접 증거(T 기준) | SHA256(LF, CR 제거) |
| --- | --- |
| normal.xml | `9f01a55277f77b1e5b0bf88bae01265af14d715a0143f660f15c836090c8d0c5` |
| repeat.xml | `9bcac266164e059a1674e32014ee501420d13280d35fe447e598545f369c84f9` |
| under-load.xml | `ecfddff87d263914bbd1f2f1cf91d0456854de90d76e4f3cdc0985734cab45f0` |
| controlled-drop.xml | `b80a009b3aa844015590695ac59b169c63187dc5690b18ca23c432dffece2f99` |
| load-worker.xml | `fc8f0a739a14e39642f9a0fdaa4e3b43510115ed6bfa40af2da0e1866bfd2b8f` |
| results.json | `e50643bdfc4b1062d7b81840c55010ce080e6150631edd68a79bd0e571d483ce` |


## 18. G04-F3-CI-FIX — 관리 귀속 보유와 SQLite 호출 시간 분리

### 18.1 원 CI 실패·진단·root 판정

BASE는 D24 공개 `2688a04a442fbcaa872fd3cec24214f93113ef0e`(tree a7ea2e87d5442c3880f07b1164529874c0563ad8)다. CI46829485506은 core3.11/optional 성공, core3.13은31150 PASS·G04-F3-PERF-finalize-900 1 FAIL이었다. 원 단언은 관리 root 최장3.5399066초<0.5였고, finalize25.6411206초·rejected213·dropped102240·submitted1255200/stored1152960frames를 기록했다. 실패는 D24 diff 밖이며 원 결과를 PASS로 소급하지 않는다.

p9 진단(`build/g04-f3-ci-d24-diagnosis/diagnosis.md`,178942df…)은 stack의 `_finalize_session:2828`이 최종 root critical section이고 `__exit__:242`가 SQLite가 아닌 시험 RootHoldMeter의 보유 종료 snapshot임을 확인했다. 내부 transaction은 BEGIN IMMEDIATE→상태 UPDATE/event INSERT→COMMIT이며 native 파일 I/O/선점 wall이 보유를 늘릴 수 있다. commit 앞4초를 주입한 원 node는4.005초 보유·153블록/73440frame drop으로 원 시간 단언에 실패했고, 주입 없는 대조는 PASS였다. 이것은 기전 재현이며 CI3.54초의 실제 원인이 느린 I/O인지 OS/GIL 선점인지는 미확정이다.

root 판정(`root-verdict.json`,a9847b02…)은 C안(상한만 확대)을 기각하고 **B안 시험 수정**을 선택했다. 제품 경계 재설계 A안은 별도이며 **G04-F3-HOLD(S2 OPEN)**로 추적한다. 느린 저장소에서 관리 finalize/recover의 root 안 commit이 다른 녹음 writer를 막아 QUEUE_DROP을 만들 수 있다는 영향이다. 합성 입력의 미저장이며 실제 사용자 사고나 이미 수락된 데이터 훼손을 입증한 것은 아니다. 책임 root(설계는 Codex 배정), 기한 G3 성능 예산 게이트·v1 release candidate 전, 해소 조건은 A안 경계 재설계와 독립 검토다. 이 B안 PASS로 결함을 닫지 않는다.

§16 FIX5는 전체 drop0 대신 **관리 작업에 귀속되는 보유**를 판정하고 writer seal/fsync를 저장 계층 S2 후속으로 구분했다. GT04는 이전50.2ms 사례 뒤0.5초로 상한을 조정했다. 이번에는0.5를 유지하면서 관리 root 안 SQLite 호출을 명시적으로 분리한다. §17의 live 거부/수락 회계·accepted block 보존·claim 방어 oracle는 바꾸지 않는다. G15의 청크 seal/root 보유 축소는 별도 구현·검토 이력이 있고, 그 결과가 이번 관리 SQLite commit 위험을 해결했다는 뜻은 아니다.

### 18.2 판정식·구조·손 oracle

입력과 분모는 원 PERF3(inventory7200·finalize900/86400000frames·recover900), 모듈63 및 기존 F3 LOCK3 그대로다. 제품 src 변경0·새 영구 pytest node0이다. 수정 후보는 integration 시험1파일 LF72731B/SHA `1faa2ee02a342380995171d3361ce1d2b0de70c354d7fb5c3ddcab6bc8c17ede`다.

최외곽 root 보유마다 전체 wall T와 **그 안의 실제 Library._connection/cursor 호출 wall 합집합 S**를 기록하고 관리 귀속 **A=T−S<0.5초**를 판정한다. acquire 대기는 제외하며 SQLite 호출 안의 선점/CPU도 S다. S가 native fsync 단독 시간이라는 뜻은 아니다. SQL-depth로 중첩 호출을 중복 합산하지 않고 매 hold 초기화한다. 각 hold의0≤S≤T·T−S=A·호출별 outer 시간 합=S를 대조한다. 전체 T·S·A·SQL 호출명/count/시간·거부/drop을 출력하고 T≥50ms의 long_holds에 분리 값과 stack을 남긴다.

시험 전용 forwarding proxy가 execute/executemany/executescript/cursor/commit/rollback·fetch/반복/close를 실제 호출로 전달한다. 주변 관리 Python·다른 connection 시간은 S로 빼지 않는다. 구조 감시는 timer와 독립적으로 관리 root 안 verify_bundle/scan_prefix/미디어 검사·읽기 및 Path.iterdir/os.scandir/os.listdir 호출0을 요구한다. 각 PERF 행에서 같은 감시의 **mutex 밖 media>0·walk>0**을 따로 확인한다. 중첩 호출 수를 고유 I/O 수로 합산하지 않는다.

열거의 유일한 허용 예외는 BASE library.py927~935 `_list_journal`의 직접 caller code identity와 정확 `<root>/deletion-journal` 경로가 함께 맞는 names-only os.scandir다. `_writer_intent`의 기존 index 확인이며 경로만의 광역 예외가 아니다. 일반 path stat/lstat는 이번 heavy 목록이 아니다. 독립 검토의 실제 예외 probe는 원 메서드/정확 경로 허용, 같은 경로/다른 caller 거부, 원 code/다른 경로 거부를 각각 확인했다. baseline allowed0을 이 분기 실행 증거로 바꾸지 않았다.

코드 전 plan d929e112…의 fake-clock 손 oracle는 T1.0, outer SQL0.2(그 안 nested0.1)+별도 SQL0.3 → S0.5/A0.5, 다음 hold T0.2/SQL0 → S0/A0.2다. 실제 memory SQLite의 행·commit/rollback·cursor self 반환/반복·예외 identity도 작성자와 검토자가 각각 확인했다. 기대를 제품 측정에서 역생성하지 않았다.

독립 검토는 현재 Library 연결에 Python callback/factory/custom adapter가 등록되지 않았음을 대조했다(표준 connection·sqlite3.Row). JobStore authorizer는 별도 연결이다. 실제 Python UDF의 fake0.6초가 S0.6/A0으로 빠지는 한계도 probe로 확인했다. 향후 callback/factory/adapter를 도입하면 이 시간 분류를 재검토해야 한다. 범용 connection API 전체를 검증한 것으로 확대하지 않는다.

### 18.3 작성자 실행·독립 검토·변이

작성 p9, 독립 검토 pA, root 인수이며 D04 역할 조정을 적용했다. 각 실행은 BASE archive+시험 후보1파일 사본, Python3.13.1 base interpreter·출처/직접 PPID·offscreen/offline·네트워크 차단·고유 TEMP 조건이다. CI3.13.17 환경을 그대로 재현하거나 full QA를 실행한 것은 아니다.

| 작성자 실행 | 결과 | pytest/child wall |
| --- | --- | --- |
| PERF3 |3 PASS·error/skip/xfail0|85.63/86.431초|
| 모듈 전체(LOCK3 포함) |63 PASS·error/skip/xfail0|118.16/119.012초|
| commit 앞4초 |1 PASS, 최장 T4.007206/S4.005841/A0.001365·전체 Amax0.002082, drop73440 유지|45.16/45.629초|
| SQLite 밖0.6초 |지정 A<0.5 단언 FAIL1, error/skip0. T0.613844/S0.005730/A0.608114|41.06/41.519초|
| 작은 전달/손 산술·ruff check/format check |각 PASS|저장 기록|

PERF 단독3과 모듈63 안 PERF3은 중복 검증이며 고유66입력이 아니다. 승인된 fault2는 원 finalize node의 별도 조건이다. commit4는 실제 호출 구간에 지연이 들어가고 SQLite 밖0.6은 S에 오분류되지 않는지 확인한다. target의 drop도 그대로 남기므로 새 PASS를 물리 root0.5초·유실0 보장으로 읽지 않는다. 작성자 M1~M6 제안의 변이 실행은0이었다.

pA는 독립 LF/CRLF 모듈 각63 PASS·phase 각189 PASS, private probe4 PASS(phase12)를 제출했다. child wall은125.930/122.828초 및 probe process3.473초다. 정상 관리 Amax는 LF0.000939/0.002593/0.001879, CRLF0.000966/0.002271/0.001893초였다. 구조 inside0·밖 media/walk 양성·drop0 관측이며 유실0의 일반 보장은 아니다. source/시험 CRLF와 `-text` 파일 예외·원465 입력 raw 보존, 비후보464 보존도 대조했다.

| pA 단일 변이 | 실제 첫 실패·판정 |
| --- | --- |
| M1 inventory 전체 root |구조 inside0 실패, KILLED(Amax3.239482)|
| M2 finalize 전체 root |구조 inside0 실패, KILLED(Amax10.965464)|
| M3 recover 전체 root |구조 inside0 실패, KILLED(Amax5.579714)|
| M4 root 안 sessions scandir |구조 walk.scandir1로 KILLED, Amax0.000812로 시간만으로는 미검출|
| M5 root 안 sessions listdir |구조 walk.listdir1로 KILLED, Amax0.000795로 시간만으로는 미검출|
| M6 SQL 합 대신 전체 elapsed를 S로 오분류 |실제 helper를 부르는 private 손 S0.5 단언에서 KILLED|

KILLED6=구조5+산술1, MASKED/SURVIVED/CONTROL_BROKEN/실행 INVALID0이다. M6를 PERF0.5 단언의 검출로 부르지 않는다. M1~5의 선행 control은 LF 정상3행의 공유 결과, M6는 정상 union probe이며 변이마다 control을 새로 반복했다고 주장하지 않는다. M1~3 drop33600/404160/144960은 의도한 heavy-work 변이의 관측으로 보존한다. [독립 검토 원문](../reviews/g04-f3-ci-fix-review.md)은 ACCEPTABLE·새 OPEN0이며 기존 S2는 OPEN이다.

### 18.4 보존·다음 gate

원 CI 실패, 진단의 원 시간 FAIL, 작성자 outside06 기대 FAIL, pA의 변이 FAIL을 정상 PASS로 소급하지 않는다. pA seal 읽기의 최초 상대 경로 FileNotFoundError1은 static-read-invalid1.json으로 보존·경로만 정정했으며 제품/시험 호출·재실행0이다. 이번 문서 작성은 저장 근거 읽기일 뿐 시험/QA 재실행이 아니다.

정확4파일은 이 시험1+이 §18 문서·검토 원문 문서·배정표3이다. 문서 검토·정확 tree QA/full·coverage·wheel·지원 Python·새 CI/공개는 별도 gate다. 원 CI3.54초의 직접 원인과 G04-F3-HOLD의 제품 경계 해결도 남는다. 결함 ID·책임자·기한·영향·해소 조건을 배정표에 계속 OPEN으로 기록하며, 이 시험 정정이나 이후 CI 성공만으로 S2를 닫지 않는다.

## 19. G04-F3-HOLD U2 — 관리 commit 경계 재설계

R24까지의 공개 범위는 runtime7+시험14+문서4=정확25파일이다(`fix-r24/spec-exact25-r24.json` 3aca92e7…, 경로 집합은 R22·R23 spec과 같다). FIX-R25 뒤에는 `tests/integration/test_seal_mutex.py`와 `tests/integration/test_deletion_history_races.py`가 더해져 시험16·정확27파일이 된다(결정 R29·R30, `fix-r25/spec-exact27-r25.json` 5a5da027…). 시험14는 FIX-R5의 8에 U2-AM3의 관측 적응3, U2-AM4의 관측 적응1, root 결정 R20의 depth-4 분할 파일(`tests/property/test_pending_deletion_case_space.py`), R21의 T1 파일(`tests/integration/test_append_durability_crash.py`)을 더한 수다. root 정확 tree gate는 R17~R22 `ddbb909`, R23 `49f257c`, R24 `ad4a7b1` 위에 만들었고(작성자 실행 기준은 FIX-R23·R24도 `ddbb909` + overlay), 공개 때 root가 그때의 main HEAD 위에 공개 경로 31(FIX-R27 뒤 정확 29 + S3-3 문서 2)을 얹는다(25파일 겹침 확인은 당시의 것: `ddbb909` 이후 main·공개 대기 사슬과 겹침0, 2026-12-23T08:18:08Z. R24 gate 기록에서도 25경로는 `ddbb909..ad4a7b1`에서 그대로다). 이 판(r6k)의 사실 기준은 지금 main `b4a340d`(OBS-AIB-01 `44fa342`의 5경로, GS-P06b `4837b90`의 6경로, UI-S3-AB `6df4ce0`의 8경로, G-P16b-2 `a108589`의 4경로, GS-P07 `2237acb`의 8경로, GS-P07-FU `b4a340d`의 4경로 가운데 공개 경로 31과 겹치는 것은 U2가 FIX-R26에서 이어 고친 `tests/ui/test_obs_aib_01_ui.py`와 FIX-R27에서 이어 고치는 `tests/ui/test_ui_s3a_ui.py` 둘)와 결정 R29~R45이며, 이 절은 U2 공개 시점의 main 위를 전제로 쓴다. 공개 경로 집합은 FIX-R27 뒤 정확 29에 결정 R31의 S3-3 문서 2개(`docs/testing/g15-seal-mutex-cases.md`, `docs/testing/gs11-deletion-history-scale-cases.md`)를 더한 31이다(R25까지는 27 + 2 = 29, R26은 28 + 2 = 30). 아래 FIX-R15까지의 U2 실행 증거는 `cf1e561` 기준 그대로다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). 구현은 단계①~④·FIX-R1~R13·FIX-R16~R27이 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB(r1~r6 D04 당시 Codex 세션, r7~r12 D06 Claude 세션)와 root 하위 에이전트(FIX-R23 검토 R1, FIX-R24·FIX-R25·FIX-R26·FIX-R27 재확인 R1), 문서 초안 p9(final은 같은 pane의 이전 Codex 세션, r3~r6은 D06 새 Claude 세션)/검토 p8, 공개는 root다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. FIX-R22(`fix-r22/report.md` `6ee51542…`)는 r12(`recheck-r12.md` `1889e999…`)에서 ACCEPTABLE(조건부) OPEN0이었다(조건: U2P-R-12, R22 gate core3.11). 그 뒤 R22 gate의 core3.13 실패(GS06-W-020, U2가 들여온 경로의 permit 만료로 녹음 저장 중단)로 root가 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). FIX-R23(`fix-r23/report.md` `f23cf4d0…`)이 U2P-R-23을, FIX-R24(`fix-r24/report.md` `735b480a…`)가 그 검토에서 재분류된 U2P-R-24를 고쳤다. FIX-R24는 재확인 R1(`fix-r24/review-root-r1/report.md` `27c3dd08…`) ACCEPTABLE과 결정 R27로 닫혔다. 그 뒤 R24 gate CI의 15건 실패와 U2P-R-25 분석으로 FIX-R25(시험 쪽)가 이어졌다. 마지막 작성자 제출인 FIX-R27(`fix-r27/report.md` `717aad2f…`, 시험 1개, 재확인 R1 ACCEPTABLE S3 2, 결정 R44)의 조건은 R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 CI이고, 그 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). 그 앞 FIX-R26은 재확인 R1(`fix-r26/review-root-r1/report.md` `2bf56334…`) ACCEPTABLE과 결정 R36으로 닫혔지만, 그 조건이던 CI는 실패했다(run 51461380149, 결정 R42). 그보다 앞 FIX-R25는 재확인 R1(`fix-r25/review-root-r1/report.md` `75e2655f…`) ACCEPTABLE과 결정 R31로 닫혔지만, 그 조건이던 R25 gate CI는 실패했다(run 51432264067, 결정 R34)(아래 'FIX-R23~R24와 비작성자 검토', 'R24 gate CI와 FIX-R25', 'FIX-R25 결과와 비작성자 재확인', 'R25 gate CI와 FIX-R26', 'R26 gate CI와 FIX-R27', '현재 상태'). FIX-R15 `fix-r15/candidate/`19파일과 report 현재 raw `bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9`(작성 시점 판 `63b7af5f…`는 D08 백업 commit `fa4c3e0`), FIX-R5 `fix-r5/candidate/`15파일과 report `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`은 아래 이력의 당시 입력이다. 이 절은 BASE 뒤 append이고 §16 FIX5·§18 B안 및 원 실패를 소급 고치지 않는다. final 단계의 문서 1단계 p8 `04362291…`(조립 전 후보3·행 조각·메시지)와 2단계 `e6daf44a…`(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)는 ACCEPTABLE OPEN0이었다. 그 뒤의 r3은 p8 검토 `b843c012…` CHANGES_REQUESTED, r4·r4b는 p8 재확인 `ee5f1d71…` CHANGES_REQUESTED(S3 8)였다. r5(`9c3a2044…`)는 FIX-R23 결정 전까지 검토를 미뤘다. r6(`028775af…`)은 root 하위 에이전트 검토(`build/g04-f3-hold-u2-docs-review/r6-root/report.md` `ee66f880…`)에서 ACCEPTABLE S3 3이었고, r6b(`203d5b9b…`)가 그 셋을 고쳤고(결정 R28), r6c(`e31f5bf0…`)는 R24 gate CI와 결정 R29·R30을, r6d(`f58dd458…`)는 FIX-R25 결과·재확인, 결정 R31과 S3-3 문서 항목을 더했다. r6d의 비작성자 검토(root 하위 에이전트)는 ACCEPTABLE S3 5였고, r6e가 결정 R32대로 반영했다. r6f는 결정 R33의 네 구절을 고쳤고, r6g는 R25 gate CI와 결정 R34~R36, FIX-R26을 더했으며, r6h는 결정 R37대로 남은 현재형 문장을 고쳤고, r6i는 결정 R38대로 세 구절을 고쳤으며(결정 R39 수락), r6j는 R26 gate CI 실패와 결정 R40~R44, FIX-R27과 그 재확인을 더했고, 이 판(r6k)은 결정 R45대로 두 구절을 고친다.

### 계약·손 oracle

관리 SQLite transaction을 root 밖의 소유 connection/lane으로 분리하고 capture 우선 arbiter를 적용한다. PER_BLOCK/FULL·원 ACK·F3 동시 관리·단일 단조 등록 deadline·authority receipt는 유지한다(capture 등록의 COMMIT 전 대기와 native 예산 시작점은 결정 R26의 U2-D06 변경, 경계 문서 '등록 deadline·예산' 절). seal FIFO만 root 범위 개정 U2-AM2로 4→5다. [관리 commit 경계](../implementation/g04-management-commit-boundary.md)에 lane/rank/연결 수명·commit 불명 fence·별도 R snapshot·진입 재조정을 설명했다. G15 선행 결과와 구별하며 예산 밖 저장 지연은 FIX5 저장 계층 한계다. G04-F3-HOLD는 **CLOSED**다(종결 단위 G04-F3-HOLD-CLOSURE의 기준 대조, 결정 R50).

| 분할 | 기능 수 | 독립 기대/핵심 입력 |
| --- | ---: | --- |
| L lane | 24 | 소유·thread/identity·중첩/rollback/readonly/close·실제 store 연결 수명. L14 fetch-primary/cleanup, L18 owner 수명 subtrace 포함 |
| A arbiter | 12 | capture 우선/FIFO·같은 token/deadline·rank/하위 try 실패 역반납·foreign owner/run/capability 거부 |
| D deadline | 12 | prepare/D/H/K/C의 단일 원 deadline, permit/native 출처, 실제 production BUSY5와 명시 주입 extended LOCKED262 분리 |
| I isolation | 14 | BEGIN/UPDATE/COMMIT barrier 동안 PCM·readonly 진행, 실제 worker ACK/health debt, 1·2트랙 profile 및 4초 한계 |
| P publication | 24 | TTL/epoch/삭제/COMMIT 전후·RAM 반영/close·crash cut·별도 R committed tuple/event 재조정 |
| 감사 | 3 | 손 literal/선택 목록, F03 map·rank/밖 양성 관측, BASE 회귀·기존 API/DDL/원 oracle 대조 |

합계 **기능86+감사3=89**다. 파일별37/27/25와 formal 분모는 유지하고 named subtrace·내부 call·phase를 새 고유 ID로 세지 않는다. 신규89와 최종 회귀2338은56개 중복, 고유합2371이다. 회귀에서 신규를 뺀 순수 BASE 공통 집합은2282다. 선택 수를 단순 더해2427개의 독립 검증이라고 쓰지 않는다.

기대는 채택 설계 r3·scope r2·선고정 plan/손 literal·BASE 상태 전이/표준 hash 식에서 온다. 제품 반환을 역생성하지 않는다. 최초 `hand-oracle.json`의 HISTORY_R1_ONLY 기대와 plan r1~r4/후속 손 자료는 계보별로 보존한다. **U2PLAN04**는 BASE의 필수 FINALIZING 전이를 복원해 direct FIN v3/g4→v4/g5로 정정했다. **U2OBS10**은 direct FIN(I01~06), health의 g+1(I07), 실제 health-aware finalize_unfinished(I09~11)의 FINALIZED v4/g6을 BASE 전이로 손 유도했다. pB는 BASE `library.py:1554~1563,1994~2344,2794~2851`로 대조했다. 원 손식 실패를 현재 기대로 소급하지 않았다.

U2-AM1은 root가 허용한 Library private 접점 관측 적응이다. 전수 목록에서 A=실제 production connection으로 충실한 private 위임, B=같은 입력/원 예외·상태 oracle를 유지한 observer 적응을 나눴다. BadClose·authorizer·내장 child hook·RootHoldMeter 등이 해당하며 Job/Consent의 unrelated private 접점을 함께 바꾸지 않았다. FIX-R5까지 기존 함수12개 적응과 추가 시험3개 때문에 원16에서 **19파일**이 됐다. 이후 root 범위 개정 U2-AM3(외부 시험3 관측 적응)과 U2-AM4(외부 시험1 UI close ACK 관측 적응)로 **23파일**이 됐다. `test_seal_phases.py`는 적응하지 않고 제품이 정상 append 연결0을 복원했다. 공개 API/분모/기대 약화 허가가 아니다.

### 단계별 이력과 실패 보존

| 단계/발견 | 정정과 보존 경계 |
| --- | --- |
| 설계 HOLDD-01 | 단일 관리 Δ와 전체 E를 분리. root의 과한 `≤Δ+자기 서비스` 표현을 정정한 r3·pB 재확인 뒤 채택 |
| U1 PARTIAL | F01 readonly 진행/우선 grant/F02 두 순서/M9는 수용, F03은318 multiset/307 고유 map 정적 증거. root Δ를1.5초로 채택. 제품 통합·모든 interleaving 완료 아님 |
| ① primitive | production BASE native BUSY5 선행 probe, private lane/arbiter와 손 unit 준비. 원 archive/정적 INVALID 보존 |
| ② 연결·권위 | U2-AM1/수명·별도 R 재조정·closed 우선·BASE 손식 정정. 중간1224 PASS는 해당 당시 후보의 결과 |
| ③ 실제 capture | 단일 deadline/health try-only·RAM QUEUE_DROP의 원 CAS/event 저장·충실 RLock observer·실제 seal 포함 profile. 원1251의8 FAIL과 r7 신규27/중간1251 PASS를 별도 보존 |
| U2S4-01 | health COMMIT 뒤 root try 실패 fence의 control 재조정. 실제 committed 결과와 미확정 원 호출을 구별 |
| U2S4-02 | Library/JobStore 생성자 DDL SQL bytes 복원. 의미상 동등한 공백 변경도 FP/quota 기대 변경으로 덮지 않음 |
| U2S4-03 | stop/control 입장 경계 일관화. 실제 fence 뒤 drain·ACK→S/R 재조정→원 `_live`/admission. 정정 전 실제 call FAIL/후 실제 PASS, 초기 barrier 미도달 실험은 반례로 세지 않음 |
| U2P-R-01 | pB r1 CRLF loader hash로 collection ERROR. FIX-R1은 고정 LF 정본31430B·CR0·SHA d810bd64…와 실제 raw 출처를 분리. 원 CRLF ERROR 보존 |
| U2P-R-02 | pB의 실제 native fetch primary가 close secondary에 덮인 call FAIL. FIX-R1은 scalar/materialize/executemany/durable-check·bootstrap 정리의 primary 보존을 감사/정정. 실제 native 오류와 주입 close 오류 분리 |
| FIX1-STATIC01/META01 | 초기 mypy 변수 충돌은 실행 전 정정, L14/L18을 회귀에도 있다고 잘못 센 후단 집계 오류는 원본 보존 뒤 범위별 감사만 정정. 제품 재실행으로 집계 오류를 덮지 않음 |

원 단계별 FAIL/INVALID XML·source/plan/hand·도구 준비/인용/집계 오류는 해당 build 폴더에 보존했다. 현재 성공을 옛 실패의 PASS로 확대하지 않는다. 위 FIX-R1 당시 작성자 보고 `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`와 후보는 후속 제출의 prior-submission에 보존돼 있으며 현재 FIX-R5 해시로 옮기지 않는다.

### FIX-R1 당시 실행과 원 독립 검토

| FIX-R1 실행 | 수집/고유 | PASS / FAIL | failure/error/skip | child wall / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규 | 89 | 89 / 0 | 0/0/0 | 102.311383 / 102.622877 |
| LF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 564.859601 / 565.592779 |
| CRLF 신규 | 89 | 89 / 0 | 0/0/0 | 102.341818 / 102.655084 |
| CRLF 회귀 | 2338 | 2302 / 36 | 36/0/0 | 546.297369 / 546.860758 |

각 run setup/call/teardown은 각각 수집 수와 같으며 실패36은 call 단계다. LF·CRLF 각각 새 사본에서 한 번 실행했고 정적 Ruff/format/mypy PASS다. Python 파일의 CRLF 조건과 fixture/LICENSE 등 비Python 원 bytes를 구분했다. 동일 LF 정본15해시·부모 product import0·실spawn PPID·사본 origin·cwd/config·no network를 확인한 작성자 증거의 전사다. 문서 작성자가 다시 실행한 수치가 아니다.

**U2OBS17: 회귀36 FAIL은 순수 BASE에서도 같은 node·최종 assertion 위치로 실패한 선택 순서 의존 환경 상호작용**이다. codec lazy import가 no-I/O guard 안에서 발생했다. 독립 r1의 순수 BASE 공통2282도2246 PASS/36 FAIL이었다. 제품 U2의 새 회귀가 아니며 공개 CI 순서에서는 통과했다는 사실만 기록한다. 원인 해소·대상 codec 의미 목표 도달을 주장하지 않고 PASS/xfail/skip으로 바꾸지 않는다. 후속 `TEST-CODEC-ORDER-S3`(제안 ID), 책임 root/후속 작업자 배정(D06 전 세션 Claude), 영향=특정 선택 순서36 FAIL·공개 CI 순서 통과, 기한=v1 release candidate 전을 등록한다.

pB 원 r1 `4a59a42e…`는 LF 신규89 PASS/회귀2302 PASS+36 FAIL, CRLF는 각각 예정89/2338 중 collection ERROR1로 실행0이었다. raw 수집62/2311을 예정 시험 PASS로 쓰지 않는다. 원 r1의 cleanup 반례와 변이·profile은 당시 후보의 독립 증거다. FIX-R1 작성자 정정과 pB 재확인 r2/r3/r4의 입력·결과는 각각 구분한다.

### FIX-R1 당시 profile·변이

관리 기여 Δ≤1.5초와 capture 우선, `E_max=Δ+Γ+s_own+r`, `Γ≤n_ahead×s_cap`, `F≥b+ceil(λE_max)`를 각각 판정한다. 정상 주입1.0초와 실제 D 반환을 구분하며 r은 seal 시작부터의 준비를 포함한다. FIX-R1 최종 회귀의 관측 Δ 최대는 LF I09/I10 0.667231/0.615480초, CRLF 0.681757/0.667876초였다. E_max는 각1.847749/1.904811·1.829763/1.854353초, 필요F는1트랙2/2트랙4이고 실제FIFO4였다. **이 컴퓨터의 유한 profile이며 미래 장치/부하의 상한 보장은 아니다.** I11 4초는 예산 밖 저장 계층 한계·정직한 QUEUE_DROP/거부·수락 데이터 보존·drain 뒤 ACK를 보는 별도 실험이다. 무손실·정상 예산 통과로 쓰지 않는다.

원 pB r1 단일 변이10건은 **KILLED7/MASKED2/정책 감사1/SURVIVED0**이었다. RM05(owner count)는 독립 retire guard, RM07(root 안 COMMIT)은 ROOT_SQL_REENTRY guard가 먼저 막아 원 목표에 미도달했다. 두 건을 목표 KILLED로 올리지 않는다. RM10은 DDL byte 감사만의 검출이다. RM01/02는 목표 call FAIL 뒤 teardown ERROR도 원 XML에 보존했다. FIX-R1은 L18의 실제 Library close 뒤 Job 사용, L14 native fetch/close subtrace를 보강했지만 작성자 변이 실행0이며 과거 kill을 새 source에 소급하지 않는다. 재확인 변이 결과는 도착한 원문으로만 추가 결속한다.

### FIX-R2~R5와 root의 시험 계약 결정

| 이력/발견 | 실제 정정·독립 판단·원본 보존 |
| --- | --- |
| U2P-R-03 → FIX-R2 | pB r2 `ced07782…`: 원01/02 CLOSED, 새03 S2. 바깥 except의 ambient exception이 정상 body 뒤 cleanup-only 실패를 삼킴. root가 같은 여섯 지점을 local primary로 정정하도록 판정. outer-handled17 subtrace, 원 반례 FAIL→PASS와 원 source/예외 보존 |
| FIX2-OBS01/02 | BASE JobStore의 row_factory=sqlite3.Row와 Library의 같은 설정/loan 상속을 근거로 새 관측을 `tuple(row)`로 정정. OBS01은 실제 새 시험 FAIL, OBS02는 실행 전 정적 지적이므로 실패 재현으로 세지 않음. hand 상태/제품 반환을 역생성하지 않음 |
| FIX2-CONT-01 → FIX-R3 | CRLF 회귀에서 `chunks()`가 남은 target fence에 거부된 새 D08 실패. U2S4-03 이후 capture 외 공개 입장에도 공통 try-only root/S·별도 R·1초 예산/재시도0 재조정을 결속 |
| FIX3-OBS01 | 상태 기대를 BASE `_seal_loop`/`_mark_interrupted`의 INTERRUPTED/v2 전이로 정정. 제품 관측 결과에 기대를 맞춘 것이 아니며 `fix-r3/base-state-proof.json`의 BASE source 근거·원 FAIL 보존 |
| FIX3-CONT-01 / 계약 결정① | LF 신규89의 P10/P11/P13/P14 네 실패에서 root가 후속 공개 호출 계약을 재판정. P10/13/14는 재조정 후 진행, 미확정이면 거부로 적응. P11은 원 read-error/closed 부정 유지 |
| ADAPT-REG-01 / 계약 결정② → FIX-R4 | 다른 target fence가 전역 권위 무효화/검증·목록을 막는 새 S2. root가 target 단위 원칙·명시 none/best_effort를 채택.9함수16지점과 durable SQL·원 오류 채널 보존. blanket strict 재조정으로 되돌리지 않음 |
| R4OBS01 | 실제 목록 SQL이 _SQLAccess.materialize를 통해 실행되는 후보의 실제 호출 근거로 observer만 정정. 원목표 통과 뒤 관측 누락 FAIL을 보존하고 정상 함수/SQL/결과 위임 |
| pB r3 / U2P-R-04 S1 → FIX-R5 | 원01~03 CLOSED, 새04: COMMIT/rollback effect 전 오류 뒤 M transaction 잔존을 다음 요청 중첩으로 오인해 committed 행 없는 성공 반환. 순수 BASE counterpart는 다음 쓰기를 거부. 논리 fence와 native debt·명시 frame 분리, 새 loan 전 rollback/recheck 또는 업무 SQL0 거부 |
| FIX5-OBS01 | repair의 committed 행 단언 뒤 빈 coordinator snapshot tuple을 list와 비교한 관측 오류. snapshot 원 구현/annotation 근거로 `[]` 두 곳만 `()`로 정정. 정정 전 false-success oracle·원 FAIL/XML 보존 |

**계약 결정①**의 근거는 fleet `2026-12-03T02:32Z` U2 VERDICT다. 원 실패 COMMIT primary identity와 FINALIZED/v4/g5·pending1·event/media/CAS 손 기대는 유지하되, P10/P13/P14의 후속 `get_session`은 R committed snapshot·권위/owner/instance/epoch/삭제·동일 stamp를 확인하면 진행한다. P14는 restart/fresh identity/멱등 후속까지 확인한다. P11은 실제 R read-error와 close-after-R의 원 부정 기대를 유지한다. P10에1초 초과·동시 새 fence stamp의 부정 subtrace를 추가했다. 무조건 거부 기대를 바꾼 **명시 계약 적응**이지 “기존 모든 단언 무수정”이 아니다.

**계약 결정②**의 근거는 fleet `2026-12-03T02:59Z` U2 VERDICT다. target이 없는 전역 진입에서 다른 target의 S/ACK 재조정을 강요하지 않는다. none11지점(상태1·무효화1·verify7·catalog1·management history1), best_effort5지점(sessions_page1·pending_deletions2·inventory1·private transaction compatibility1)으로 총9함수/16지점이다. optional repair의 Exception만 격리하고 BaseException·원 목록 SQL/journal 오류는 전파한다. 미재조정 target의 durable 값을 RAM-only tuple/빈 값으로 만들지 않는다.

공통 target 재조정은 root/S try-only·R timeout0·공유1초 monotonic 예산을 쓴다. 재시도는 FIX-R3 당시0이었고, FIX-R12부터 비capture의 실제 root/S try 경합만 1 ms 간격·추가≤1000·원 1초 안에서 재시도한다(아래 FIX-R10~R13 절). 초과/미확정이면 원 거부와 stamp를 유지한다. 이 예산은 **native I/O를 선점 취소하는 hard timeout이 아니다.** native debt는 별도다. R이 committed tuple로 논리 fence를 풀어도 native cleanup 완료가 아니다. FIX-R5의 L14 repair/refuse/control/nested는 성공 반환이면 독립 R 행 존재, 정리 실패면 같은 원 오류·업무 SQL0/행 없음, 같은 loan/token 정상 중첩의 BEGIN/COMMIT 각1을 손 oracle로 삼았다. 원 P12의 rollback 완료 후 주입과 새 effect 전 주입을 구분한다.

위 계약 판단은 pB r3에서도 채택 설계·BASE 공개 조회 의도와 양립한다고 확인했지만, 그때 새 U2P-R-04 S1 때문에 전체 판정은 CHANGES_REQUESTED였다. 작성자 FIX-R5만으로 S1 CLOSED를 선언하지 않는다. ADAPT-TOOL-CACHE01의 공유 Ruff cache 쓰기는 root가 별도 인수한 범위 이탈 기록이며 이후 정적 cache는 소유 폴더로 고정했다. 문서 작성자의 공유 쓰기는0이다. ADAPT 회귀의 미종결 자식 process 종료·원 XML/returncode도 원 보고에 남아 있고 정상 종료/ACK로 소급하지 않는다.

### FIX-R5 당시 작성자 실행

| 실행 | 수집/고유 | PASS / FAIL | error/skip/xfail | child wall / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규89 | 89 | 89 / 0 | 0/0/0 | 103.667444 / 103.977467 |
| CRLF 신규89 | 89 | 89 / 0 | 0/0/0 | 103.073141 / 103.378394 |
| CRLF 회귀2338 | 2338 | 2302 / 36 | 0/0/0 | 558.113267 / 558.883526 |
| CRLF 민감4모듈 반복1회 | 288 | 288 / 0 | 0/0/0 | 370.083384 / 370.554888 |

FAIL36은 call failure36이며 error0와 구분한다. 순수 BASE 동일 ID·최종 assertion 위치·E 문구 대조가 유지된다. 신규89/회귀2338 교집합56·고유합2371, 반복288과 named subtrace는 formal 분모86+감사3를 늘리지 않는다. FIX-R4의 민감4모듈 CRLF 반복3회 각288 PASS는 당시 R4 결과이고 위 R5 반복1회로 소급하지 않는다. R5의 LF 회귀2338은 실행하지 않았으며 과거 R1의 LF 성공/실패 수치를 옮기지 않는다.

같은 R5의 Ruff/format/mypy(src/scripts/packaging)는 LF·CRLF 각각PASS다. archive469+후보15/비소유458·Python-only 줄끝 변환·사본 origin/실spawn/PPID/cwd/config·전후 raw/LF를 작성자 증거로 결속했다. 문서 작성자가 제품이나 probe를 실행한 결과는 아니다. before-debt-r1은0 PASS/1 FAIL, 정정 후 after-debt-r1은 관측 오류0/1, 순수 관측 정정 후 after-debt-r2는1/0이었다. 원 FAIL을 지우지 않는다.

| R5 run/행 | 관측 관리 Δ 최대(s) | E_max(s) | 필요/실제 F |
| --- | ---: | ---: | --- |
| LF 신규 I09/I10 | 0.667342 / 0.663448 | 1.834164 / 1.852305 | 2/4 · 4/4 |
| CRLF 신규 I09/I10 | 0.667534 / 0.663662 | 1.838566 / 1.847930 | 2/4 · 4/4 |
| CRLF 회귀 I09/I10 | 0.657366 / 0.666506 | 1.853351 / 1.843713 | 2/4 · 4/4 |
| CRLF 민감4모듈 I09/I10 | 0.640867 / 0.673850 | 1.868626 / 1.837788 | 2/4 · 4/4 |

주입hold1.0과 실제 기여Δ≤1.5/FIFO·capture 추월0을 별도로 판정했다. 같은 capability의 seal 포함 E_max와 Γ_bound/s_own/r를 clamp하지 않았다. 유한 로컬 관측이며 미래 부하/장치·native I/O의 보장 상한이 아니다. I11 4초 한계/거부·QUEUE_DROP·수락 데이터/ACK 경계는 정상 무손실 보장이 아니다.

### 독립 재확인과 변이 계보

| 판정/대상 | 실제 검증과 변이 | 한계·원 결과 |
| --- | --- | --- |
| r1 `4a59a42e…` / R4 최초 | KILLED7·MASKED2·정책감사1, LF89/2338 실행·CRLF 수집 ERROR | 원01/02 S2 CHANGES_REQUESTED. RM05/RM07 원 목표 미도달 |
| recheck-r2 `ced07782…` / FIX-R1 | LF/CRLF89 PASS, 원cleanup·scalar/bootstrap7 PASS·handled-outer 반례FAIL. 새 변이 KILLED3·정책감사1, 원MASKED 보호2 재확인은 별도 | 원01/02 CLOSED·새03 S2. 회귀2338은 이 재확인에서 미실행 |
| recheck-r3 `8122358f…` / FIX-R4 | LF89/CRLF89 PASS, CRLF2338=2302/36, CRLF 민감288 PASS·cleanup12 PASS. 변이 KILLED3/MASKED2/INVALID1 | 원01~03 CLOSED·새04 S1. M01(P10) barrier 미도달 MASKED, M05 독립deadline guard에 MASKED, M06 잘못된 ambient recipe는INVALID |
| FIX-R5 작성자 M01 / D08 | 원 단일 span·L01 control PASS→D08 공개 target 재조정 생략 assertion 직접FAIL, KILLED1 | 원 P10 MASKED 보존. 승인된 이1건만 실행했고 독립 pB r4의 결과로 쓰지 않음 |
| recheck-r4 `e8a49128…` / FIX-R5 | LF/CRLF 신규89 PASS, 원반례2+추가8의 최초실행9 PASS/1 harness INVALID·올바른frame 단독1회PASS. 단일변이4 KILLED | RECHECKED_ACCEPTABLE OPEN0·U2P-R-04 CLOSED. root 후보15 인수. 회귀2338/288·전체QA/CI는 이 재확인에서 미실행 |
| recheck-r5 `5fbec379…` / FIX-R9-CONT | 독립 손6+원 native-debt2 8 PASS, LF/CRLF 신규89 PASS, 영향13모듈 CRLF 4385 중 4384 PASS/1 FAIL, GS02 한정8 7 PASS/1 FAIL. 변이6 KILLED | 원01~04 CLOSED 유지, 새05 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 이 재확인에서 미실행 |
| recheck-r6 `381ee677…` / FIX-R11 | 독립 손12+원 native-debt2 14 PASS, 원 GS02 3사본 24회 중 23 PASS/1 FAIL, LF/CRLF 신규89 PASS, 영향14모듈 CRLF 3068 PASS. 변이 4 KILLED/1 MASKED | 05 원인 정정 확인, 새06 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 이 재확인에서 미실행 |
| recheck-r7 `92c082d4…` / FIX-R15 | LF/CRLF 신규89 PASS, 원 GS02 3사본 24 PASS, capture probe R15 0/3·R11 library 3/3, race probe 0/2, harness 오류 무효 probe 5건 보존. 변이 4 KILLED/1 SURVIVED(M05) | 06 CLOSED, 새07 S2·PERF-01 S2·08~10 S3 CHANGES_REQUESTED. root R16-RECHECK-R7 수락. 전체·coverage·wheel은 이 재확인에서 미실행 |
| recheck-r8 `2b84d217…` / FIX-R16 | probes18 18/18, r8 probe 55/57(실패 2건 = U2P-R-11), 원 GS02 24/24, 독립 M05 KILLED, D08 20/20, 신규89 CRLF 89/89 | 07~10·PERF-01 CLOSED, 새 R-11·13·14 S3·R-12 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 root의 gate 원격 CI |
| recheck-r9~r12 / FIX-R17~R22 | 아래 'FIX-R16~R22와 재확인 r8~r12' 절 | 같은 절 |

각 변이는 단일 span/정역복구·정상 control·실제 첫 실패와 목표 도달을 구별했다. 과거 서로 다른 source의 kill 수를 최종 source의 합계로 쓰지 않는다. pB r3의 M06 INVALID를 SURVIVED/kill로 바꾸지 않으며 원 runtime target FAIL 수와 의미 kill 수는 별도다.

### 재확인 r4의 종결 근거와 관측 한계

원 독립 native-debt 반례2행의 bytes와 성공 반환→독립 R의 committed 행 존재 oracle를 유지했다. 추가6행은 Library M / Job L / Content L × rollback 원 예외·정상반환/no-effect다. 모두 실제 transaction을 남긴 연결에서 loan body/업무 SQL0 거부, 같은 OSError 또는 정확 TRANSACTION_CLEANUP_PENDING, native 부채 유지와 주입 해제 후 실제 rollback/재사용을 확인했다. 공개 Job/Content callback 전체를 이6행으로 대체한 검증은 아니다.

frame은 같은 loan/thread/request token의 깊이1→2→1→0, 다른 실제 thread의 SQL_LOAN_OWNER_INVALID·다른 pending request의 TRANSACTION_OWNER_MISMATCH를 확인했다. legacy 같은 connection 중첩/다른 실제 connection 거부·종료 후 threadlocal None도 확인했다. 최초 frame 표본은 root 안 coordinator.request로 ROOT_SQL_REENTRY에 막혀 **9 PASS/1 call FAIL(harness INVALID1)**이었다. 요청 생성/finish만 root 밖의 올바른 선행조건으로 바꾼 새 사본에서 단독1회 PASS했다. 원 실행을10 PASS로 바꾸지 않았고 자동 retry로 세지 않는다.

r4 LF89/CRLF89는 각각89 PASS·error/skip0, 부모 wall106.228/107.212초였다. 최초10행 표본3.812초와 올바른frame 단독3.617초를 구별한다. 정적 Ruff/format/mypy는 모두exit0이다. 다음4변이는 control L01 PASS→실제 목표 call assertion FAIL이고 정역복구/원 raw를 확인했다.

| r4 변이 | 목표/검출 의미 | 판정 |
| --- | --- | --- |
| M01 target entry repair 생략 | D08 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS | KILLED. 원 r3 M01/P10 barrier MASKED 이력은 그대로 |
| M02 fresh-loan 실제 rollback만 생략 | L14 repair 양성 실패. 재확인이 남아 안전하게 거부해도 필요한 회복을 잃음 | KILLED |
| M03 rollback 뒤 native 재확인 제거 | 독립 library/no-effect, CLEANUP_BEFORE_LOAN_BODY | KILLED |
| M04 fresh write-loan debt guard 전체 생략 | 같은 no-effect 목표, loan body 진입 금지 | KILLED |

4 KILLED·MASKED/감사만/SURVIVED/변이INVALID0이며 앞선 harness INVALID1과 섞지 않는다. source 전체 ambient 호출0과 DDL/권위·전역 정책/Δ gate 불변을 확인한 범위다. 실제 디스크 장애·모든 rollback/close 실패 전수·native I/O hard timeout 보장은 아니다.

r4 원문 raw SHA256은 `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다. root는 이 판정으로 FIX-R5 후보15를 제품 후보로 인수했고 U2P-R-01~04는 독립 검토 이력상 CLOSED다. 그 뒤 정확19 QA-R1이 실패해 아래 FIX-R6~R16이 이어졌다.

### QA-R1과 FIX-R6~R9-CONT: 전체 suite 실패 분류와 범위 개정

| 단계/발견 | 실제 결과·정정과 원본 보존 |
| --- | --- |
| QA-R1 `2878875155f5…` (p9, 이전 Codex 세션) | 정확19 tree 전체 CRLF 31,328 = 24,834 PASS/6,150 FAIL/344 ERROR/skip0. coverage jobs/storage/content FAIL. 신규89 중 I10의 `PERFORMANCE_FIFO_INSUFFICIENT`(필요5≤4 실패). 지정 명령1회, 수정·재실행 없이 보존 |
| FIX-R6 R6-CAP01 `76c7bfca…` → U2-AM2 | 제품·시험 변경0, I10의 F 부족을 clamp하지 않고 지시된 지점에서 정지. root가 `SEAL_CAPACITY` 4→5 채택(2026-12-03T07:14Z) |
| FIX-R6-CONT R6-OBS-SCOPE01 `d384bcf5…` → U2-AM3 | AM2 적용: I09/I10 손 profile을 F5·free=5−qsize로, I11 warm 대기 조건을 식에서 다시 유도. memory 단일 연결 수명·monotonic 결속·Job lock 아래 검사·RAM health/오류 literal·timeout 복원. 외부 시험4파일의 9 FAIL로 BLOCKED. root가 3파일 관측 적응을 채택하고, `test_seal_phases.py`는 적응하지 않고 제품이 정상 append 연결0을 복원하도록 판정(07:28Z) |
| FIX-R6-AM3 `1989d81d…` | 정확22. 정상 append당 SQLite 연결0 복원(seal_phases byte 불변), AM3P-01 게시 전 D 예약 누락 수정. 전체 31328 = 31200 PASS/126 FAIL/0 ERROR/skip2. root가 AM3-R01~R06을 원인별로 판정(09:51Z) |
| FIX-R7 `8af243c4…` | AM3-R01~R06 적용, 원126+추가 L21 한정127 PASS. 전체 31323 PASS/3 FAIL/skip2, storage coverage line92.66/branch85.20 FAIL. R7-FULL-01(GS02 writer 오류)·R7-THREAD-01·R7-COV-01 OPEN. R7-DEAD-01 채택(10:20Z) |
| FIX-R8 `8c68a040…` → U2-AM4 | dead code 삭제 적용. 원 R7 전체 시작→GS02 동일 prefix 3,737 PASS, GS02 writer primary 미재현. START census thread는 GS11-X-UI 시험의 비동기 close에서 생김. root AM4(13:09Z): R8SCOPE01 `test_deletion_history_authority.py` close ACK 관측 적응(23파일), R8HAND01, R8DIAG01 |
| FIX-R9 `b53792a0…` | AM4 적용, UI close ACK 보강4 PASS, 정적3·wheel PASS. 새 same-event 행의 선행 domain 오류 기대 착오(R9HAND02) 원 FAIL 보존, root 채택(13:47Z) |
| FIX-R9-CONT `071a881b…` | REVIEW_READY. 전체 CRLF 31328 = 31326 PASS/0 FAIL/0 ERROR/skip2, coverage7 PASS(storage line95.6460/branch90.1001). GS02 OPEN-UNREPRODUCED |

손 기대 변경은 root가 채택한 것뿐이다. 기존 시험의 원 oracle 변경은 U2-AM2의 F 의존 손 값과 R13HAND01이고, 새 subtrace·행의 첫 기대 정정은 R8HAND01·R9HAND02와 R8/R9 사전 승인이다. 신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)은 원 oracle 변경이 아니며, 작성자가 정정하고 원 FAIL을 보존했다. U2-AM2에 따른 F 의존 손 값 재유도는 FIX-R6-CONT가 했다. R8HAND01은 새 `_r8_health_conflicts` subtrace의 첫 기대 오류를, CAS보다 앞선 BASE domain 검사가 내는 `ValidationError('HEALTH_EVENT_CONFLICT')`로 고쳤다. R9HAND02는 새 same-event 행의 첫 기대를 변경 없는 BASE `domain/capture_health.py:133~136`의 `ValidationError("HEALTH_UNREADABLE")`로 고쳤다. EXACT_SOURCE 규칙상 21−10=11≠lost10이라 CAS 전에 거부된다. end와 lost를 함께 바꾼 별도 유효8행이 CAS StateConflict를 확인하므로 두 경계를 섞지 않는다(pB r5 대조). 두 건 모두 입력·제품·다른 행은 그대로이고 원 FAIL을 보존했다. root는 FIX-R9 판정에서 pA의 새 R8/R9 coverage subtrace의 첫 오류 정정도, 변경 없는 BASE 코드가 먼저 검사하는 경우에 한해 입력 불변·BASE 행 인용을 조건으로 사전 승인했다(fleet 13:47Z). 외부 시험4파일은 BASE의 test 함수·parameter decorator·ID가 그대로이며 관측 지점만 바뀌었다(pB r5 대조).

### FIX-R10~R13: GS02·등록 재관측과 query-only 읽기

| 단계/발견 | 실제 결과·정정과 원본 보존 |
| --- | --- |
| pB r5 `5fbec379…` U2P-R-05 S2 | GS02가 현재 후보에서 재현됐다. r5는 두 관찰을 따로 기록했다. (a) 영향13모듈 CRLF 4385 중 1 FAIL: 원 stop 호출이 `RecordingError('STOP_REQUIRES_ACTIVE_SESSION')`로 실패했고, 실패한 합성 DB는 INTERRUPTED/v2/g3·catalog chunk0이었다. (b) 별도 한정8행 7 PASS/1 FAIL: 투명 관찰이 첫 `ValidationError('Cannot verify writer deletion intent')`와 뒤의 `RecordingError('SEALER_FAILED')`를 기록했다. r5는 관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다. 둘을 한 사슬로 묶은 것은 root 요약(fleet 15:29Z)이며, root는 일시적 삭제 검증 불확실이 녹음을 멈추면 안 되고 실제 target intent는 거부해야 한다고 판정했다 |
| FIX-R10 `5f4f1093…` | stale names를 RetryWriteObservation으로 구분. GS02 원 함수20행 20 PASS, 신규89 LF/CRLF PASS, 전체 31326 PASS/skip2·coverage PASS. 실제 stamp 경쟁의 register-names-cut-r2는 1 FAIL(REG01 S2: private 예외 공개 유출). 최초 1ns utime PASS는 R10OBS01 도구 가정 오류로 목적 증거에서 제외 |
| FIX-R11 `10a74d7c…` | REG01 정정(16:40Z 판정): 단일 deadline 안 재관측·permit code5·capture 3회/10ms·register 4cut×3회/10ms·target child loan·호출점45 감사. R11P01(관리 조회까지 재시도한 최초 helper)·R11OBS02 등 원 FAIL 보존. 전체 31326 PASS/skip2, coverage7 PASS(storage line95.6897/branch90.1940), 신규89 LF/CRLF·GS02 20행 3회 PASS. REVIEW_READY |
| pB r6 `381ee677…` U2P-R-06 S2 | 05의 writer 중단 원인 정정 확인(GS02 24회 `_fail`0). 원 GS02 3사본×8행 중 셋째가 7/8: tick의 `chunks('rec')`가 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`. root는 GS02 계약을 유지하고 try-only 경합은 '미확정'이 아니라고 명확화(20:07Z) |
| FIX-R12 `0c25954c…` | 활성 녹음의 post-COMMIT health fence와 drain ACK 요구가 원인인 충분 반례를 확인. 비capture 진입의 root/S try 실패 재시도(1ms 간격·추가≤1000·원1초) 구현, before-contention 4 FAIL 원본 보존. R12-ACK01 판정이 필요해 BLOCKED |
| FIX-R13 `e2594b7b…` | R12-ACK01 query-only 구현, L21에 named subtrace6. 원 pB GS02 raw `7f23da58…` 3사본×8행 24 PASS. 신규89 LF/CRLF 각 84 PASS/5 FAIL(L14·P10·P13·P14·D08의 읽기 쪽 기대 충돌) → R13HAND01(2026-12-06T12:01Z) |

R12-ACK01의 query-only 읽기는 별도 readonly R committed snapshot에서 값을 반환하고 drain ACK를 요구하지 않으며 fence를 지우지 않는다. 제어·쓰기·admission과 fence 해제는 기존 엄격 규칙을 유지한다. R13HAND01이 승인한 시험 계약 귀결은 ① 읽기 뒤 stamp 유지 ② stamp0은 엄격 제어/쓰기 뒤에만 ③ 읽기는 단일 stamp 변경 뒤 새 stable R cut이면 성공, 옛 snapshot이 새 fence를 지우지 못한다는 oracle는 엄격 진입에서 유지 ④ R12 경합 subtrace의 query/strict 분리다. 입력·ID·분모와 다른 손 값, GS02 계약은 그대로다.

### FIX-R14~R15: root 직접 작성(D05)과 UI fixture 분류

pA가 Codex 한도로 FIX-R14를 시작하지 못해 root가 D05에 따라 직접 작성했다(fleet 2026-12-08T06:32Z). 자기 최종 승인은0이며 비작성자 검토는 r7이다. FIX-R14 `f53517790657…`은 제품 src 변경0, 시험3파일의 기대만 R13HAND01 조항에 따라 바꿨다.

| ID / 위치 | 변경 | 조항 |
| --- | --- | --- |
| L14 `_native_debt_case` | get_session 뒤 `version('old') == 0` → `== stamp`(읽기 전 값>0). refuse에서 capture_health 뒤 stamp0 추가. 끝에 엄격 쓰기 `transition("old", RECORDING, 0)` 뒤 stamp0·committed RECORDING/1 단언 | ①② |
| P10/13/14 `assert_public_reconciled` | 읽기 뒤 `== 0` → `== stamp`, JSON `query_only: true` | ① |
| P10 `reconciliation_negative_subtraces` | (query, strict)×(budget, stamp) 4개로 분리. query·stamp는 새 stable R cut으로 성공(FINALIZED/4, R cut 2). strict는 원 oracle(budget 거부·stamp 즉시 거부·옛 snapshot이 새 fence를 못 지움) | ③④ |
| P10 case10 본류·P13 `ram_error_case` | 엄격 finalize 전 fence>0, 뒤 stamp0(P13은 FINALIZED·pending0 포함) | ② |
| P10 `_r12_entry_wait_case` | mode별 strict/query 2변형. strict는 원 R12 기대 유지, query는 결과 [CHUNK]·stamp 유지 | ①④ |
| D08 공개 fence·전역 목록 | create_session만 stamp0, 조회3은 `== stamp_before_entry > 0`. `query_page_repair_attempts == [0]`, 전체 시도 하한 3→2, `_ConnectionLoan.execute` 관측 hook | ①② |
| D08 `_load_publish_hand` | P 파일 고정값 재결속 45639/`1a12f783…`→48690/`7ab6a6c4…`(P 변경의 기계적 결과) | ①~④ |

R14 실행에서 중간 실패3(five-lf-r1 수집 ERROR1, five-lf-r2 D08 1 FAIL, d08-lf-r3 1 FAIL)은 원 결과를 두고 새 label로 다시 실행했다. 신규89 LF/CRLF 각 89 PASS, pB GS02 raw 3회×8 24 PASS였다. 정확23 QA(tree `958beea0611da76dd598c4412188acc10470afca`)는 정적3 PASS, 전체 31311 PASS/17 FAIL, storage branch 89.10%(1741/1954) FAIL, wheel PASS로 BLOCKED였다.

FIX-R15(report 현재 raw `bc3228b2…`. 작성 시점 판 `63b7af5f…`는 D08 백업 commit `fa4c3e0`에 있다)는 `test_library_db_lanes.py` 하나만 +260/−0 바꿨다. 기존 L21 노드 안 `_r15_query_only_branches`가 R12/R13 query-only 분기(오류·경합·page 경로)를 손 oracle로 덮는다. fence 없는 plain(차등 oracle)과 명시 fence를 건 library를 비교한다. 잘못된 id, 미래 catalog version, fence 걸린 미존재 target, 2번째 cut의 clock 이동, fence 제거 수렴, query 4방식 교란, page 증명, 삭제 이력 불가·instance 교체, native `user_version=2`, catalog meta 행 삭제, deleted_sessions 행을 다룬다. 새 ID와 분모(신규89=기능86+감사3) 변화는0이다. r7은 R14·R15 시험 적응이 엄격 oracle을 약화하지 않았음을 확인했다. 다만 R15 부분 경로의 판별력에는 공백이 있다고 판정했다(U2P-R-10, 아래 r7 절). L21 단독 LF 3회와 신규89 LF/CRLF 각 89가 PASS였다. 정확23 QA(tree `00665b74a1730fb762564b7a5bfff8226628ca0a`)는 정적3 PASS, 전체 31323 PASS/5 FAIL, coverage7 PASS(storage line95.71%·branch90.12%=1761/1954, all line93.95%·branch87.61%), offline wheel PASS였다.

작성자 root는 R14의 17 FAIL과 R15의 5 FAIL(`tests/ui/test_device_policy_ui.py`의 G16-S)을 같은 원인으로 분류했다. 모듈 범위 fixture `senv`가 창 타이머를 멈춰 5초 주기 삭제 이력 감사가 돌지 않는다. 그래서 초기화 때 만든 30초 영수증 하나만 남는다. S 구간이 영수증 시작 후 30초를 넘는 실행에서는 Job 전이 일부(claim, block_pending, 명시 계속)가 HISTORY_UNAVAILABLE로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다(AUD-R1-01에 따른 원 기록 정정). 첫 실패의 S 구간 누적 시간은 R14 29.93초, R15 29.92초였다. 수명을 줄인 기제 시험에서 6초 BASE 원 시험은 26 FAIL(실행 속도에 따라 달라지는 1회 수치, pA 독립 재현은 53), BASE 수정 시험은 180 PASS, U2 수정 시험은 180 PASS였고 8초 U2 원 시험은 78 FAIL이었다. BASE부터 있던 시험 fixture 결함이며 U2 정확성 회귀가 아니다. 작성자는 U2가 이 경로를 약 2.5배 느리게 만들어 드러났다고 보았다(r7의 S 모듈 측정은 BASE 대비 약 3.2배). 의존 단위 TEST-G16S-AUDIT-01(report 현재 raw `24039009…`. 작성 시점 판 `cfaf44a9…`는 `fa4c3e0`에 있다)은 S case가 시작할 때마다 창의 `_request_history()`를 그대로 불러 coordinator의 5초 주기 판단을 따르고, 감사가 시작됐으면 응답 전달까지 기다린 뒤 READY를 단언한다. 입력·ID·분모(S180, 파일 263 node)·oracle은 그대로다. 그 단위의 정확1 QA(tree `2239303c…`)는 31239 passed·coverage7 PASS·wheel PASS였다. 비작성자 검토는 pA R1 CHANGES_REQUESTED(S3 3: AUD-R1-01 fail 제외, -02 조건·1회 수치, -03 8 s 표기) → R2 ACCEPTABLE(모두 CLOSED)이고, 보고 첫 줄은 'REVIEW_READY r2'다. 첫 공개 후보 `0174143`에 대한 문서 검토 p8 R1(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일: 시험·g16 사례 문서·검토 문서)을 R2가 ACCEPTABLE로 판정했다. 그 commit이 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3).

U2P-PERF-01: S 구간 누적 시간은 U2 이전 QA 11회(원 보고 표기 'exact8 QA 11회'. p8 검토에 따르면 그중 1회는 exact4)에서 7.0~11.9초, U2 R1~R11에서 20.6~22.7초, R14/R15에서 32.4/30.2초였다(R14/R15는 기계 부하 섞임). 모듈 단독 cProfile(S 180 case, 수정 시험)은 BASE 11.8초, U2 34.9초였다. 원 보고는 최대 항목을 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인) 30,424회·누적16.3초로 적었다. p8 재집계로는 `read` 30,424회·cum 16.00초, `check` 30,415회·cum 16.32초로 두 함수의 수치가 섞여 있었다(원 기록 정정은 root 몫). 작성자 root는 정확성 문제가 아닌 관찰로 분류했다. r7은 이를 S2 OPEN 성능 회귀로 판정했고, root는 S2로 수락해 U2 공개 전에 P2(감사 `fetchall` 1회)와 P1(`sessions_page` 페이지당 한 문장)을 고치기로 했다(아래 r7 절). FIX-R16이 P1·P2를 적용했고 r8이 CLOSED로 판정했다. 남은 읽기당 R 연결 비용은 U2P-R-12다(아래 'FIX-R16~R22와 재확인 r8~r12' 절).

### 재확인 r5~r7의 변이

| 재확인 / 변이 | 첫 실제 실패와 판정 |
| --- | --- |
| r5 M01 Job 초기 `_ensure_open` lock 밖 | JOB_ENSURE_OPEN_REQUIRES_LOCK, KILLED |
| r5 M02 memory를 physical owner로 결속 | 유효 memory 생성 call의 WinError123 OSError, KILLED |
| r5 M03 정상 append index를 R fallback으로 | NORMAL_APPEND_ZERO_SQLITE_READ_CONNECTIONS, KILLED |
| r5 M04 capture stale에서 authority 전역 무효화 | CAPTURE_STALE_IS_NOT_MANAGEMENT_REVOCATION, KILLED |
| r5 M05 old-cut 동일 비교 제거 | OLD_OBSERVATION_CANNOT_CANCEL_NEW_READY, KILLED |
| r5 M06 stage publish의 write 예약 생략 | INTENT_PUBLISH_REQUIRES_REAL_D_RESERVATION, KILLED |
| r6 M01 stale names를 ValidationError로 복귀 | capture clear 진행 oracle 실패, KILLED |
| r6 M02 stale 경로의 재관측 상한 제거 | CAPTURE_NAMES_BOUND_MAX3, KILLED(hang/timeout 검출로 세지 않음) |
| r6 M03 target verdict의 journal entry 무시 | ACTUAL_TARGET_OR_CORRUPTION_MUST_REFUSE, KILLED |
| r6 M04 외부 register permit adapter를 private Retry로 교체 | 내부 `_register_chunk` adapter가 먼저 정규화해 바꾼 branch 미도달, MASKED |
| r6 M05 child 반환 때 parent 복원 삭제 | CHILD_MUST_RESTORE_EXACT_REAL_PARENT, KILLED |
| r7 M01 query-only 성공 시 fence 삭제(비page) | 작성자 L14·L21·P10·P13/P14·D08과 r7 probe(D·C·S·Q1) 단언 실패, KILLED |
| r7 M02 query-only가 stamp 변화를 무시 | 작성자 L21·P10, r7 Q1·Q2 실패, KILLED |
| r7 M03 엄격 discard가 현재 stamp 사용 | 작성자 P10 DID NOT RAISE, r7 S 실패, KILLED |
| r7 M04 비page 삭제 거부 제거 | 작성자 L21 DID NOT RAISE, r7 D[db_row_only], KILLED |
| r7 M05 capture scope에서도 경합 재시도 | 선택 범위에서 SURVIVED(U2P-R-10) |
| r8 독립 M05(capture에서도 경합 재시도) | L21 FAIL, KILLED. 작성자 묶음 23/23 요약도 직접 대조 |
| r10 M-a·M-b·M-c | KILLED |
| r11 M-A6((A)의 의미 변형) | SURVIVED. 사실상 동치로 보아 발견으로 세지 않음 |
| r11 M-P9·M-P10((P) 조건 제거) | 작성자 행 14개를 모두 통과해 SURVIVED → U2P-R-20 |
| r12 M-P9·M-P10·M-T1·M-T1b·M-T1c | 의도한 행에서만 FAIL, KILLED |

r5는 control6 PASS·target6 call FAIL로 6 KILLED, r6은 control5 PASS로 4 KILLED/1 MASKED, r7은 control L01 모두 PASS로 4 KILLED/1 SURVIVED였다(r7은 정상본에서 실패하는 D[corrupt_row]·D[user_version2]를 kill 집계에서 뺐다). 서로 다른 source의 결과이며 앞선 r1~r4 수와 합산하지 않는다. r6 M04를 독립 보호에 가린 것으로 보존했다. 변이 성공은 같은 재확인의 GS02 실패나 새 발견을 덮지 않는다.

### 재확인 r7과 R16 결정

| ID | r7 판정(`recheck-r7.md` `92c082d4…`) | root 결정(`decision-r16-recheck-r7.json` `75a575c6…`) |
| --- | --- | --- |
| U2P-R-06 | S2 → **CLOSED(재확인)**. 원 GS02 harness 3사본×8행 24 PASS, 24행 모두 `_fail`0·`writer_error=None`. 24행 통과가 경쟁 부재 증명은 아님 | — |
| U2P-R-07 | **S2 OPEN.** capture scope 안의 최상위 get_session·chunks가 재조정을 잃어, R11 library에서 성공하던 조회(`recover_session(capture_control=…)` 포함)가 거부된다. ACK01 "Capture paths unchanged"와 어긋남 | 수락. `_sql_section`의 재조정 생략을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힘. r7 capture probe 모양이 R11처럼 성공하고, 조건을 되돌린 변이가 실패해야 함 |
| U2P-R-08 | S3 OPEN. 일반 조회 거부 직후 fence가 지워지면 두 번째 proof가 None이 되어 원 거부를 다시 던짐(R11 대비 회귀 아님) | 수락. 두 번째 proof가 None이면 같은 1초 예산 안에서 일반 읽기를 한 번 더 함. 결정적 순서 시험이 성공해야 함 |
| U2P-R-09 | S3 OPEN. `user_version=2`와 손상 deletion status에서 fence 유무에 따라 공개 오류 literal이 다름. R15 손 oracle #8·#10이 fence 쪽 literal을 고정 | 수락. proof의 공개 오류를 fence 없는 일반 경로 literal로 정규화. #8·#10 기대는 fence 없는 Library와의 차등 비교로 정함 |
| U2P-R-10 | S3 OPEN. M05 생존, R15 경로 1·5·6a·7 비판별(경로 1은 코드 확인, 5·6a·7은 정적 추정), 경로 8 미도달, 경로 10 복원 불완전, R14 보고 줄 수 차이(TA-04) | 수락. M05를 실제 `_sql_section` 경로로 죽이는 시험, 경로 1·5·6a·7 판별 또는 주장 철회, 경로 8 도달 또는 주장 철회, 경로 10 완전 복원. TA-04 줄 수는 root가 R14/R15 기록에서 정정 |
| U2P-PERF-01 | **S2 OPEN** 성능 회귀(정확성 아님). 확인이 문장·fetch·커서 행마다 돌고, loan 없는 읽기는 문장마다 새 R 연결. 1,000 세션 `list_sessions` 0.217→2.93초, 감사 20,000 0.12→8.9~9.2초, 8,000 세션 생성자 직후 `list_sessions` 실패 | S2로 수락, U2 공개 전 수정. DATABASE_REPLACED 탐지 약화 금지. P2·P1, 호출 수 단언과 N 확장 probe(예: 1,000·8,000). P3·P4·P5는 독립 안전 검토가 붙는 별도 단위. S1 상향 임계는 미정 |

r7 실행은 다음과 같다(각 사본 1회, 자동 retry 0).
- 신규89 LF/CRLF 각 89 PASS, 원 GS02 3사본 24 PASS
- capture probe: R15 0/3, R11 library 3/3
- race probe: R15 0/2
- 정적3 PASS
- harness 오류로 무효인 r1 S/Q probe 5건(LF·CRLF 각)은 원 로그를 보존하고 제품 결과로 세지 않았으며, 고친 r7b로 다시 실행했다

전체 suite·coverage·wheel은 실행하지 않았다(root 정확25 QA 진행 중이던 시점). FIX-R16~R22와 재확인 r8~r12는 다음 절에 있다.

### FIX-R16~R22와 재확인 r8~r12

설계·성능·CI 측면의 경과는 [관리 commit 경계](../implementation/g04-management-commit-boundary.md)의 'FIX-R16~R22' 절에 있다. 이 절은 시험·변이·재확인 결과만 적는다.

| 작성자 제출(pA) | 첫 줄 | 시험 변화 | 작성자 실행·변이 |
| --- | --- | --- | --- |
| FIX-R16 `a886ca0a…` | REVIEW_READY | 새 node 0(분모89 불변). lanes L21에 부분 경로 R16-C/Q/D/P/N/R/T/M05, isolation I10 강제 순서 | 신규89 LF·CRLF 89/89, 변이 23/23 KILLED·CONTROL 5/5, probe 18/18·r7b 5/5. 관찰 R16-OBS-D08 1회 실패 |
| FIX-R17 `39a336b2…`(r9 인용판 `da77bea3…` BLOCKED) | REVIEW_READY | RP 28 node, L21 안의 R-11 52행, isolation R-13(Δ)·R-14(D08 두 순서)·lane_map_audit | 관련 18 모듈 2,754 LF·CRLF PASS, 변이 23/24 KILLED(MP8 동치) |
| FIX-R18 `caf4626f…` | REVIEW_READY | 새 node 0, 바뀐 node 2(RP-C05 확장, lane-audit 단계별 양성 단언) | rows LF 2/2·CRLF 3/3, modA 638/638·modD 383/383, 변이 MR15·MR16a·MR16b 3/3 KILLED |
| FIX-R19 `4d4ab019…` | BLOCKED(결정 요청 3건) | 새 node 6, 바뀐 node 1(RP-H01) | A~E 2,760/2,760 LF·CRLF, 변이 7/7 KILLED(CONTROL 34/34) |
| FIX-R20 `678758e6…` | REVIEW_READY | (P) P1~P8, depth-4 census 1, depth-4 1 node → shard 4(depth node 5→8, 선언 분모 2,801 불변), 24번째 파일 | rows 16/16, A~E 2,768/2,768 LF·CRLF, 변이 KILLED 9·SURVIVED 1(MR20-P4 동치), HEAVY shard 47.3~48.8초(합 191.3초) |
| FIX-R21 `dfcf3c59…`(analysis `d8bee15f…`) | BLOCKED → root T1 채택 | 새 node 0, 25번째 파일에 T1 | G17 모듈 LF 120/120·CRLF 120/120, probe의 checkpoint 뒤 생성 비율 BASE 0/30·R19 18/30·R20 18/30 |
| FIX-R22 `6ee51542…` | REVIEW_READY | 새 node 4(R20-P9·P10, G17-T1-NEG 2) | rows-lf 132/132, G17 CRLF 122/122, mod-A 654/654 LF·CRLF, 변이 M-P9·M-P10·M-T1 3/3 KILLED(CONTROL 132/132) |

formal 기능86+감사3 분모와 손 기대는 FIX-R22까지 그대로다. 위 새 node는 그 밖의 회귀·조건 행이다. T1은 시험 oracle의 공백을 메운 root 결정 R21이며, 기존 G17 손 기대의 약화가 아니다(기록이 있는 writer는 여전히 파일이 있어야 하고, 그 음성 대조가 R22의 `T1_REFUSAL` 행이다).

| 재확인(pB) | 첫 줄 | CLOSED | 새 발견 |
| --- | --- | --- | --- |
| r8 `2b84d217…` / FIX-R16 | CHANGES_REQUESTED S2 1/S3 3 | U2P-R-07~10, U2P-PERF-01(P1·P2 범위) | U2P-R-11·13·14(S3), U2P-R-12(S2) |
| r9 `d7f03b69…` / FIX-R17 | CHANGES_REQUESTED S2 1/S3 3 | U2P-R-11·13·14 | U2P-R-15·16·17(S3), R-12 검증 대기 |
| r10 `7bed2446…` / FIX-R18 | HOLD(U2P-R-12 원격 CI 대기) S2 1/S3 1 | U2P-R-15~17, MP8 동치 수용 | U2P-R-18(S3) |
| r11 `4822b05f…` / FIX-R19·R20 | HOLD(U2P-R-12: R20·R21 gate 3.11 대기) S2 1/S3 3 | U2P-R-18, (A)·E1·W·(P)·분할 수용 | U2P-R-19·20·21(S3) |
| r12 `1889e999…` / FIX-R22 | ACCEPTABLE(조건부) OPEN0 | U2P-R-19~21, U2P-R-12 조건부 | 없음 |

r8 실행은 probes18 18/18, r8 probe 55/57(실패 2건이 U2P-R-11), 원 GS02 24/24, 독립 M05 KILLED, D08 20/20, 신규89 CRLF 89/89였다. r12 실행은 R22 gate tree LF·CRLF 132/132, M-P9·M-P10·M-T1·M-T1b·M-T1c KILLED, r11 대조 16행 16/16 PASS였다. pB는 `gh` 인증이 없어 원격 CI 결과를 root 통지로 받았다(`recheck-r12.md` :103). R21·R22 gate 실패와 U2 HOLD는 경계 문서의 절과 아래 '현재 상태'에 있다.

### FIX-R23~R24와 비작성자 검토

제품 의미와 결정의 경위는 경계 문서의 '등록 deadline·예산'과 'FIX-R23~R24' 절에 있다. 이 소절에는 행·변이·실행만 적는다.

FIX-R23의 경우의 수(`fix-r23/case-space.md` `8fef5109…`)는 코드 0인 상태에서 봉인했다(r3 봉인본). 새 행 U23 6개는 다음 두 파일에 있다.

- `tests/unit/test_library_db_lanes.py`: U23-V4a·S1·L1
- `tests/integration/test_append_fencing.py`: U23-V4b·R1·R2

R22 product에서는 6/6이 의미 FAIL이었다. 봉인본은 L1의 R22 기대를 '정상 반환'으로 적었지만 실제는 HISTORY_UNAVAILABLE이었고, 보고가 그대로 적었다. 후보에서는 LF 6 passed ×3, CRLF 6 passed다. 필수 변이 MF1-1(F1)·MF2-1~4(F2)는 5/5 KILLED, CONTROL 6 passed다. G17 하네스 B는 분모·기대를 바꾸지 않았고, G17은 LF·CRLF 122/122다. 진단 probe V4는 8 chunk였고 U23-V4b 행은 6 chunk를 단언한다. 검토 R1은 이를 작성자 설명과 행의 차이로 적었다. 검토 R1의 자체 변이 MO-1(commit_returned → commit_attempted)은 생존해 S3-a가 됐다.

FIX-R24의 경우의 수(`fix-r24/case-space.md` `c1db9f8e…`)와 부록(`fix-r24/case-space-addendum-obs1.md` `3d9a2e8a…`, U2-OBS-1)은 코드·시험 변경 전에 봉인했다. 봉인본은 U24 8행이었고, 부록이 U24-BT를 더해 9행이 됐다. 9행의 자극과 결과는 경계 문서 'FIX-R23~R24' 절의 표에 있다. BASE(R23 product)에서 23행(U24 9 + D01~D12 + I09·I10)은 22 failed/1 passed다(U24-A가 고정 행). 기존 행의 기대는 이렇게 바뀌었다(`fix-r24/report.md` §5).

- 재기대: D01·D08·D10·D12와 D01·D08 subtrace
- 단언 추가: D04
- 공통 단언만 바뀜: D02·D03·D05~D07·D09·D11

결정 R26 8-4가 승인한 목록은 D01·D02·D08·D10·D12와 공통 deadline 단언이다. 그 목록 밖의 판단 넷은 결정 R27이 수용했다: I09·I10의 비교 기준(`register_entry + 5.0`), U23-V4b 고리 비교 축소, S3-b의 `_session_operation` 확대, D08 subtrace의 `_ADMISSION_LIMIT` 1.0초 실패 경로다. 작성자가 밝힌 미고정 지점은 셋이다. S3-b staging 재전파, `_without_root` 보조 묶음의 `_AdmissionStalled`, reservation 어댑터의 `proof` 조건이다. 재확인 R1은 이를 대칭 또는 도달 불가로 판단했다.

변이 15개는 모두 KILLED다(CONTROL 29 passed).

| 변이 | 결함 |
| --- | --- |
| MF4-1 | capture 요청 deadline 복원 |
| MF4-2 | writer 관측 기한 복원 |
| MF4-3 | COMMIT 전 root 대기에 기한 |
| MF4-4 | gate 대기에 기한 |
| MF4-5 | D 상한 없음 |
| MF4-5b | root·gate 상한 없음 |
| MF4-6 | 고리 기록 없음 |
| MF4-7 | 비capture에도 admission |
| MF4-8 | recover bundle 재전파 제거 |
| MF4-8b | `_session_operation` 재전파 제거 |
| MF4-9 | native 예산을 진입부터 |
| MF4-10a~c | U2-OBS-1 세 지점을 고정 5000으로 |
| MO-1 | commit_returned → commit_attempted(U24-A가 검출) |

변이 15는 봉인본 10(MF4-1~9, MO-1)에 부록 3(MF4-10a~c)과 지점 분리 2(MF4-5b·8b, 둘 다 봉인본에 없음)를 더한 수다. 봉인본 §5의 기대 검출 행과 최종 판정표는 MF4-3·MF4-5·MF4-6에서 다르지만, 판정은 모두 KILLED다. 행 29는 LF 29 ×3·CRLF 29이고, 모듈 A~E는 LF·CRLF 모두 PASS(A 659, B 608, C1 298, C2 200, D 383, E 637), G17은 122/122다.

재확인 R1(root 하위 에이전트, `fix-r24/review-root-r1/report.md` `27c3dd08…`)은 정확 tree `e7d0aa5`에서 LF로 16 passed를 얻었다(U24 9, U23-V4b, D01·D08·D12, 검토자 probe 3). 검토자 probe에는 PR-1(거래 중 root 정체)과 PR-2(gate 정체)가 들어 있다. 결정 R27의 S3-2·S3-3은 후속 결함 둘로 남는다.

- DEF-U2-U24MC-SENSITIVITY: U24-M·C의 `any(seconds >= 4.0)` 단언은 실측 여유가 0.36초다. 다음 `test_append_fencing.py` 변경 때 `max(seconds) >= 5.0`(또는 정체 시작 직후 submit)을 단언한다.
- DEF-U2-PR12-ROWS: PR-1·PR-2를 이후 단위에서 행으로 채택한다.

둘 다 공개를 막지 않는다.

### R24 gate CI와 FIX-R25

경위와 결정은 경계 문서 'R24 gate CI와 FIX-R25' 절에 있다. 이 소절에는 행과 고칠 기대만 적는다.

R24 gate `e7d0aa5`의 CI(run 51366883333)는 core3.11·3.13 모두 15 failed/32,318 passed였고 실패 집합이 같았다. optional은 success였다. 실패한 node는 다음과 같다.

- `tests/integration/test_seal_mutex.py`의 G15-HB4 9개: inventory·finalize·recover × before-verify·after-verify·before-register
- 같은 파일의 G15-LATQ-seal0-commit700ms
- 같은 파일의 G15-IDX-UI 4개: n0·n1000 × tracks1·tracks2
- `tests/integration/test_append_fencing.py`의 G04-HU2-U23-V4b

FIX-R25(pA, 시험 쪽)가 고칠 기대는 결정 R29·R30이 정했다.

- U2P-R-26: `test_seal_mutex.py`의 배선 검사를 U2 설계(native SQL은 `root_mutex` 밖)에 맞게 다시 기대한다. CI-TIMING의 의도는 그대로다: sealer 귀속·CPU 보유 < `HOLD_LIMIT_SECONDS`, 700 ms commit 주입에서도 sealer root 보유는 한도 아래이고 지연은 root 밖에서 관측된다.
- U2P-R-27: U23-V4b는 past_deadline True 게시 기록을 정확히 하나 요구한다. 다른 게시 기록은 acquired·past_deadline False이고 stalled가 없을 때만 허용한다.
- U2P-R-25: GS11-H-029와 같은 행들은 history를 건드리는 범주와 새 `journal_meta`를 정확 비교하고, 총 stat/lstat은 history 무관 경합 예산 안에서만 허용한다(출발점 128). 변이 M1(journal 항목 일부 os.stat)·M2(64 history마다 root/db os.stat 1회)·M3(hot 경로 전체 조회)를 죽이고, 섭동 P1(health checkpoint 강제)·P2(owner pool miss 강제)는 PASS해야 한다.

HEAVY 범위는 `test_seal_mutex.py`·`test_append_fencing.py`·`test_library_db_lanes.py`의 LF·CRLF ×3과 oracle 민감도의 새 변이다(결정 R29). 경로 집합은 `test_seal_mutex.py`·`test_deletion_history_races.py`를 더해 27이 된다. 결과는 아래 'FIX-R25 결과와 비작성자 재확인' 소절에 있다.

### FIX-R25 결과와 비작성자 재확인

경위·원인·결정은 경계 문서 'FIX-R25 결과와 비작성자 재확인' 절에 있다. 이 소절에는 행과 결과만 적는다.

- **작성자 제출:** FIX-R25(pA, `fix-r25/report.md` `3071e66e…`, REVIEW_READY). 시험 쪽만 바꿨고 제품 변경은 0이다. 봉인은 `fix-r25/case-space.md`(`d7d2dc0a…`, T1~T7)와 부록 `fix-r25/case-space-addendum-r25.md`(`c6af06fd…`, H1~H4, P·M)다.
- **시험 3개:** `test_seal_mutex.py`(main 판 대비 +97/−31, 작성자 보고 §1의 +88/−29는 오기), `test_deletion_history_races.py`(main 판 대비 +24/−4), `test_append_fencing.py`(R24 판 대비 +8/−3). spec은 `fix-r25/spec-exact27-r25.json`(`5a5da027…`, 27경로)이다.
- **고친 기대:**
  - G15-HB4 9·G15-IDX-UI 4: 판정(귀속·CPU < 0.5초)은 그대로다. 배선은 판정 가족 보유 기록 ≥ 1, 그 가족의 root 밖 SQL ≥ 1, 판정·대상 가족 보유 안 SQLite = 0이다.
  - G15-LATQ-seal0-commit700ms: `slow_commit`이 지연을 sealer의 lane COMMIT에만 넣는다. 주입 ≥ 1회이고 모두 root 밖, root 밖 최장 SQL ≥ 0.65초, sealer 벽시계 보유 < 0.5초다(main의 0.65초 이상 기대를 뒤집음, 귀속·CPU 판정은 그대로). 모든 LAT 행에 sealer 보유가 기록돼야 한다.
  - G04-HU2-U23-V4b: past_deadline True 게시 기록은 정확히 1건이고 (register, acquired)다. 나머지는 (register, acquired, False)만이고 stalled는 0이다.
  - GS11-H(job·delete × tracks 1·2 × 1000·10000): HISTORY_EXACT 8범주(open, fstat, scandir, names, sql, body, full_sql, `journal_meta`)는 exact이고, stat과 lstat은 각각 두 H 사이 차이의 절댓값 128 이하만 허용한다. `journal_meta`는 owner의 os.stat·os.lstat 가운데 deletion-journal 디렉터리와 그 항목에 대한 것이다.
- **결과(작성자, 최종 bytes):**
  - `test_seal_mutex.py` 104, `test_append_fencing.py` + `test_library_db_lanes.py` 269, H 16행 16. 각각 LF ×3·CRLF ×3 PASS다. main 대조에서 H16은 16 passed였다. 작성자는 R24 tree에서 CI 실패 15건 가운데 `test_seal_mutex.py` 14건을 로컬에서 재현했고, U23-V4b는 로컬에서 PASS였다. 작성자 실행은 Python 3.13.1뿐이고, 3.11은 R25 gate 원격 CI가 본다.
  - 기록된 변이 10개(seal 7: MS-1·MS-1b·MS-2·MS-3·MS-4·MV4b-1·MF2-1, history 3: M1~M3)가 모두 KILLED다(작성자 첫 줄은 "11/11"). MS-1·MS-1b는 제품 guard(`ROOT_SQL_REENTRY`)로 죽었다.
  - 섭동 10회(P0 1, P1 3, P2 3, P1+P2 3)가 모두 PASS였다. 관측 최대 차이는 stat 24, lstat 4다.
- **비작성자 재확인 R1**(root 하위 에이전트, `fix-r25/review-root-r1/report.md` `75e2655f…`): ACCEPTABLE, OPEN S3 3.
  - gate `813f35b` 27경로의 bytes가 spec과 같고, 제품 7파일은 `e7d0aa5`와 같다.
  - 재현 5 passed. 검토자의 제품 측 변이 RX-1(COMMIT의 `owner.outside()` guard 우회)을 LATQ와 HB4가 잡았다.
  - S3는 셋이다: S3-1 lstat 예산의 시간 비례(분류 규칙), S3-2 `journal_meta` 문구, S3-3 문서 후속.
- **결정 R31:** U2P-R-25·26·27은 CLOSED다(R25 gate CI 대기). S3-1 분류 규칙과 S3-3 문서 항목(G15 사례 문서 §20, GS11 사례 문서 §7.1과 끝 절, 경계 문서)은 U2 문서(r6d부터)가 담는다. 공개 경로 집합은 27에 S3-3 문서 2개를 더한 29다.
- **남는 위험:** U2-OBS-2(소비자 건강 COMMIT 뒤 root 재획득 실패의 끈적한 fence)를 경계 문서의 남는 위험에 더했다. DEF-G15-R1 규칙 (i)가 U2 공개 뒤에 닫을 예정이다.
- R25 gate `813f35b`(parent main `44fa342`, 27경로)의 원격 CI는 실패했다(run 51432264067, 아래 'R25 gate CI와 FIX-R26' 소절).

### R25 gate CI와 FIX-R26

경위·원인·결정은 경계 문서 'R25 gate CI와 FIX-R26' 절에 있다. 이 소절에는 행과 결과만 적는다.

- **R25 gate CI(run 51432264067, 결정 R34):** core3.13은 5 failed / 32,338 passed, core3.11은 6 failed / 32,337 passed, optional은 성공이다. 실패 행은 두 Python의 `tests/ui/test_obs_aib_01_ui.py` 03·04·05·09-bridge·09-window와 core3.11의 `G04-F3-PERF-finalize-900`이다.
- **결정 R35:** U2P-R-28은 S2(시험 rig 불일치, 제품 회귀 없음)이고, U2P-R-29는 S3 분류 A(30초 수신증 만료로 정당한 DEFERRED)다. DEF-FINALIZE-RECEIPT는 후속 S3이고 main에도 있다.
- **작성자 제출:** FIX-R26(pA, `fix-r26/report.md` `2eed8eca…`). 시험 2개만 바뀌었고 제품 bytes는 불변이며, 경로 집합은 28이다(`spec-exact28-r26.json` `57e78e96…`).
  - PERF 행(`G04-F3-PERF-*`)의 최종 oracle은 그대로다. 관리 작업 동안 감사 thread가 5초마다 이력을 확인한다.
  - 두 파일 LF·CRLF는 각 73 passed다. BASE obs 5행은 CI와 같게 FAIL이고, M1·M2는 KILLED다.
- **재확인 R1과 결정 R36:** 재확인 R1(`fix-r26/review-root-r1/report.md` `2bf56334…`)은 ACCEPTABLE S3 0이다. U2P-R-28·29는 CLOSED였고, 조건이던 R26 gate `26dfadc`(parent main `a108589`, 28경로)의 CI는 실패했다(run 51461380149, 결정 R42, 아래 'R26 gate CI와 FIX-R27' 소절).

### R26 gate CI와 FIX-R27

경위·원인·결정은 경계 문서 'R26 gate CI와 FIX-R27' 절에 있다. 이 소절에는 행과 결과만 적는다.

- **R26 gate CI(run 51461380149, 결정 R42):** core3.11은 2 failed / 32,494 passed, core3.13은 1 failed / 32,495 passed, optional은 성공이다. 실패 행은 두 Python의 `tests/ui/test_ui_s3a_ui.py` S3A-G1-V-REAL과 core3.11의 `G17-C-076`이다.
- **결정 R43:** U2P-R-30은 S3(시험 rig 불일치, 제품 회귀 없음)이고 FIX-R27이 고친다. U2P-R-31은 S4(CI-TIMING-OBS-04)이고 U2에서 고치지 않는다. OBS-U2-M2-ABORT는 후속 관찰이다.
- **FIX-R27(pA, `fix-r27/report.md` `717aad2f…`, REVIEW_READY):** `fix-r27-s3a-v-real.diff`(`ec3bd2a3…`)를 적용한다. 시험 1개만 바뀌고 제품 bytes는 불변이다. 경로 집합은 29(runtime7 + 시험18 + 문서4, `spec-exact29-r27.json` `e2900b0f…`)이고, 공개는 31이다. 재확인 R1(`fix-r27/review-root-r1/report.md` `747b5b9a…`)은 ACCEPTABLE S3 2이고, 결정 R44가 U2P-R-30을 닫았다(R27 gate CI가 조건이었고, 그 CI는 run 51481310133에서 성공했다, 결정 R48).
- R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 원격 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). U2 공개 commit `d11b5ae`의 같은 SHA CI(run 51485765182)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R49).

### 현재 상태와 남은 게이트

마지막 작성자 제출은 FIX-R27(`fix-r27/report.md` `717aad2f…`, 시험 1개, 재확인 R1 ACCEPTABLE S3 2, 결정 R44)이다. 그 앞 FIX-R26(`fix-r26/report.md` `2eed8eca…`)은 재확인 R1(root 하위 에이전트, `fix-r26/review-root-r1/report.md` `2bf56334…`)이 ACCEPTABLE(OPEN S3 0)로 판정했고, 결정 R36이 U2P-R-28·29를 닫았다. 그 조건이던 R26 gate CI는 실패했다(U2P-R-30·31, 결정 R42·R43). 그보다 앞 FIX-R25(`fix-r25/report.md` `3071e66e…`)는 재확인 R1(`fix-r25/review-root-r1/report.md` `75e2655f…`)에서 ACCEPTABLE(OPEN S3 3)였고, 결정 R31이 U2P-R-25·26·27을 닫았다. 그 조건이던 R25 gate CI는 실패했다(U2P-R-28·29). 그 앞의 FIX-R24(`fix-r24/report.md` `735b480a…`)는 재확인 R1(`fix-r24/review-root-r1/report.md` `27c3dd08…`)에서 ACCEPTABLE(OPEN S3 3)이었다. FIX-R22(`fix-r22/report.md` `6ee51542…`)는 r12(`recheck-r12.md` `1889e999…`)에서 ACCEPTABLE(조건부) OPEN0이었다. U2P-R-01~04는 독립 검토 이력상 CLOSED, U2P-R-05는 r6에서 writer 중단 원인 정정이 확인돼 OPEN 집계에서 빠졌다. U2P-R-06은 r7, U2P-R-07~10·U2P-PERF-01은 r8, U2P-R-11·13·14는 r9, U2P-R-15~17은 r10, U2P-R-18은 r11, U2P-R-19~21은 r12에서 CLOSED다. U2P-R-12(S2)는 r12에서 조건부 CLOSED였다(조건: R22 gate core3.11). R22 gate `9135500`의 core3.11은 success여서(root 기록) 그 조건의 HOLD 사유는 생기지 않았지만, core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 내 녹음 저장이 멈췄다(DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED). R21 gate `18f9ca0`의 core3.11도 G17-C-076 actor ready timeout과 C-077·078 FileExistsError 연쇄로 실패했다(core3.13 success). root는 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). U2P-R-23(S1)은 FIX-R23이 고쳤고 결정 R25가 CLOSED로 두었다(R23 gate `4998604` CI run 51318040331은 core3.13·optional success, core3.11 1건 실패 GS11-H-029). 그 검토에서 재분류된 U2P-R-24(S1)는 FIX-R24가 고쳤고 결정 R27이 CLOSED로 두었다. 후속 결함 DEF-U2-U24MC-SENSITIVITY·DEF-U2-PR12-ROWS(S3, 공개 비차단)와 남는 위험 셋(stop 기본 5초와 `WRITER_ACK_PENDING`, back-pressure 손실 계수, 60초 상한)은 경계 문서 'FIX-R23~R24' 절에 있고, 넷째 U2-OBS-2(소비자 건강 쓰기의 끈적한 fence)는 'FIX-R25 결과와 비작성자 재확인' 절에 있다. 결정 R28은 R23 gate CI의 GS11-H-029 실패(동시 capture에서 소유 thread 호출 수 stat 413 대 435)를 새 보류 항목 U2P-R-25로 열었고, 결정 R30이 S1·분류 B(제품 회귀 아님, 시험 oracle)로 정했다. R24 gate `e7d0aa5`의 CI(run 51366883333)는 core3.11·3.13 모두 같은 15건으로 실패했고(optional success), 결정 R29가 U2P-R-26(S1)·U2P-R-27(S2)을 열었다. 셋 다 FIX-R25(시험 쪽, 경로 집합 27)가 고쳤고 결정 R31이 닫았다. U2는 R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 CI(run 51481310133, success3) 뒤 공개 commit `d11b5ae`로 main에 들어갔다. 앞선 R25 gate `813f35b`(run 51432264067, 결정 R34)와 R26 gate `26dfadc`(run 51461380149, 결정 R42)의 CI는 실패했다(문서 r6d의 비작성자 검토는 ACCEPTABLE S3 5였고, 결정 R32로 r6e가 반영). 정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다. FIX-R16부터는 root가 정확 tree gate를 원격 CI로 돌렸다(gate 표는 경계 문서의 'FIX-R16~R22' 절, R23~R27 행 포함). 공개 SHA `d11b5ae`의 같은 SHA CI(run 51485765182)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R49). 문서 r6의 비작성자 검토(ACCEPTABLE S3 3)는 r6b가 반영했고, 이 판(r6k)의 확인은 별도이며, 실장비·음성·모델·vault·전원 장애 검증은 이 절 작성 시점 NOT RUN이다. **G04-F3-HOLD CLOSED**(종결 단위 G04-F3-HOLD-CLOSURE의 기준 대조, 결정 R50). 공개 inspector는 별도 U0 PARTIAL·UD-INSPECTOR-01 사용자 결정 대기/P1 HOLD다.

## 20. DEF-FINALIZE-RECEIPT — 관리 작업의 삭제 이력 수신증 갱신

- **근거:**
  - 결정 R35(U2P-R-29를 S3 분류 A로: 30초 수신증 만료로 정당한 DEFERRED, 후속 DEF-FINALIZE-RECEIPT)
  - 계약 `build/def-finalize-receipt-contract/r2/contract.md`와 판정 r1~r6(`decisions-r6.json`이 r2 범위)
- **봉인:** `build/def-finalize-receipt/case-space.md`(`dcb44218…`)와 부록 r1~r3(같은 폴더). r2 부록 r4는 `build/def-finalize-receipt/r2/case-space-addendum-r4.md`(코드보다 먼저)다.
- **작성:** 제품·시험 rcy-claude-pa, G-P08b 위 재정렬 rcy-claude-p9(`build/def-finalize-receipt/seq/`), r2 rcy-claude-pb(판정 r6: DFR-R1-01~03과 이 절)
- **결함:** 앱의 주기 감사가 없을 때(CLI `finalize`·`recover` 등) recover의 매체 검증이 30초 수신증 수명을 넘기면, 건강 복구가 만료로 DEFERRED가 된다. 재시도마다 같았다(main에도 있었음).

### 20.1 바뀐 동작

- **문턱 M = 15 s(`MANAGEMENT_RENEW_MARGIN_NS`):** 관리 작업의 갱신 지점 셋에서 수신증의 남은 수명이 M보다 적으면, 다시 검증해 새 수신증을 받는다(D-6). 전에는 만료됐을 때만 갱신했다.
  - **지점 셋:** recover의 건강 복구 바로 앞(새 지점), `finalize_unfinished`, 확정 commit
  - **M의 근거:** 갱신 지점 뒤 수신증이 필요한 창은 이 PC에서 최대 1.67 s였다. 15 s는 수명의 절반이고, 데이터 증가와 느린 runner를 덮는다.
- **그대로인 조건:**
  - capture scope(녹음 정지 recover)에서는 갱신하지 않는다.
  - 수신증 없음, `needs_fresh`, 다른 instance에서는 갱신하지 않는다.
  - 시계 연속성 검사와 `can_publish` 바인딩은 그대로다.
    - **추록(DEF-HISTORY-CLOCK-STEP 판정 r1 (b), `docs/testing/history-clock-step-cases.md` §6.1):** 1 s 안의 skew(두 경과값이 음수 아님)는 관리 갱신 지점에서 1회 갱신한다. 그 밖의 불일치와 역행은 자동 회복하지 않는다.
- **새 지점의 예외 사상(`_renewed_capture_health`, 봉인 §1.4 + 부록 r4):**

  | 순서 | 갱신에서 나온 것 | 처리 |
  | --- | --- | --- |
  | 0 | `_PublicationStalled`, `_AdmissionStalled`, `_HealthDeferred` | 전파한다(manifest 처리 없음). r2에서 바로잡았다 |
  | 1 | `ValidationError` | DEFERRED(`DELETION_HISTORY_UNAVAILABLE`) |
  | 2 | `StateConflict` | DEFERRED. code가 {`DELETE_PENDING`, `DELETION_HISTORY_UNAVAILABLE`, `HEALTH_RECOVERY_PENDING`}이면 그대로, 그 밖은 `HEALTH_RECOVERY_PENDING` |
  | 3 | `OSError`, `sqlite3.Error` | DEFERRED(`HEALTH_RECOVERY_PENDING`) |
  | — | 그 밖 | 전파한다(manifest 처리 없음) |

  - DEFERRED이면 건강 복구는 건너뛰고 manifest 단계는 이어간다.
- **D-3(CLI):** `recover_session`(CLI `recover`, UI 복구)에도 같은 `_recover_session`이라 자동으로 적용된다. **CLI `recover`·`finalize`의 종료 코드 2는 실제 거부(무효화, journal 실패, 삭제 의도, 건강 판독 실패)에만 남는다.**
- **바뀌지 않는 것:**
  - 녹음 경로
  - admission 거부(만료된 수신증으로 관리 작업에 바로 들어오는 경우)
  - 기존 두 지점의 binding 사용
  - SQL 문(diff에 0개), 네트워크

### 20.2 행(`tests/integration/test_finalize_receipt.py`, 25행 28 node)

| 묶음 | 행 | 뜻 |
| --- | --- | --- |
| 긴 검증 | FR-1, 1b, 1c, 11, 12 | 긴 검증 뒤 확정된다. 새 수신증 재시도는 확정이다. 만료 수신증의 직접 진입은 admission에서 거부된다. CLI `finalize`도 긴 검증 뒤 성공한다. 이미 확정이면 확정으로 보고한다 |
| 거부는 그대로 | FR-2, 2b, 3, 4, 4b, 13 | 다음 경우는 거부 판정이 그대로다.<br>• 갱신 전 무효화 → DEFERRED<br>• 갱신 도중 무효화 → 게시 0<br>• 갱신 때 journal 읽기 불가 → DEFERRED·manifest 지속·건강 복구 안 함<br>• 삭제 의도<br>• 건강 권위 판정<br>• 검증기 sqlite 오류 → DEFERRED·manifest 지속. 다음 호출은 +35 s **만료**로 거부(r2 정정) |
| 범위 | FR-5, 6, 7, 8, 9, 10 | 녹음 정지·새 수신증·다른 instance는 갱신하지 않는다. `recover_session`도 건강을 복구한다. 동시 감사가 연기시키지 않는다. 갱신은 root와 SQL section 밖에서 한다 |
| 문턱과 세 지점 | FR-14, 15a, 15b, 16, 16b, 17 | 유효하지만 짧은 수신증을 건강 앞에서 갱신한다. M 경계(±2 s)를 본다. 확정 commit 지점과 `finalize_unfinished` 지점이 갱신한다. FR-16·17은 그 지점의 남은 수명 0.5~1.5 s 전제를 단언한다(r2). commit binding은 epoch 변경을 거부한다 |
| 전파 | FR-18, 18b(3) | 예상 못한 검증기 오류와 stall 세 가지(r2)는 전파된다. manifest 단계는 0이다 |

- **BASE(`c8b9833` 제품 + 새 시험):** 행 FAIL 14 / PASS 7 / 기록 4. node로는 18 failed / 10 passed다.
- **변이 15:**
  - MR-1 갱신 없음
  - MR-2 `needs_fresh` 무시
  - MR-3 capture scope에서도 갱신
  - MR-4 갱신 `ValidationError` 무시(FR-3 구조 단언)
  - MR-5 건강 권위 고정
  - MR-6 늘 갱신
  - MR-7 instance 비교 없음
  - MR-8 잡은 실패 전파
  - MR-9 `can_publish` 무시
  - MR-10 recover 시작에서 갱신
  - MR-11 만료 때만(세 지점)
  - MR-12 잡은 실패 뒤 manifest 생략
  - MR-13 기존 두 지점만 만료 때만(r2: 호출 stack 판별로 정정)
  - MR-14 commit binding 비교 없음
  - MR-15 stall 재전파 없음(r2)

### 20.3 결과

| 실행 | 결과 |
| --- | --- |
| pA r1(`813f35b` + STG 후보) | 25/25(LF·CRLF), 변이 14 KILLED |
| p9 재정렬(`c8b9833` + 병합 `library.py`) | 25/25(LF·CRLF), 관련 177 + 1,076 passed |
| r2 후보(`c8b9833` + r2) LF / CRLF | 28 / 28 passed |
| r2 BASE | 18 failed / 10 passed(부록 r4 예상과 같음) |
| r1 제품 위의 r2 시험 | FR-18b 3 node만 실패 |
| MR-13(정정) × FR-14·15b·16·17 | FR-16·17 KILLED, FR-14·15b PASS |
| 옛 MR-13 정의 × 같은 넷 | 4 failed(MR-11과 같음, 증거 정정의 근거) |
| MR-11 × 같은 넷 / MR-15 × FR-18b | 4 failed / 3 failed |
| 관련(`test_unfinished_recovery` 63, STG 29, G-P08b 58) | 150 passed |
| ruff check·format(2파일), mypy(103) | 통과 |

### 20.4 남는 위험·미검증

- **M = 15 s:** 상세 사건이 아주 많아 갱신 지점 뒤 창이 M보다 길어지면, 그 창 안에서 만료될 수 있다. 행은 이 PC의 창을 잰 것이다.
- **FR-4:** "검증 도중 생긴 새 삭제 의도를 갱신된 수신증이 본다"는 실제 journal로 고정하지 못했다. FR-4b는 주입한 판정이 갱신 뒤에도 지켜진다는 것만 고정한다.
- **MR-4:** 이 입력에서는 출력 등가다. 구조 관측(`probe.health`)으로만 고정된다.
- **stall 세 가지:** 지금 관리 경로에서는 닿지 않는다(판독). FR-18b가 helper 경계에서 고정한다.
- **r2 재실행 범위:** 기존 변이 14는 r2 bytes에서 span 1회만 정적으로 확인했다. 전체 재실행은 HEAVY다.
- 실장비·느린 디스크·실제 CLI 장시간 검증은 하지 않았다.

## 21. U2-FOLLOWUP-S3 — U24 정체 행 보강과 journal_meta 주석

이 절은 U2-FOLLOWUP-S3(작성 rcy-claude-pb, 시험만, 제품 bytes 0)의 경우의 수 기록 둘을 봉인 순서대로 바이트 그대로 잇는다(두 원문 모두 작성자가 쓴 LF 파일이다). 이 단위는 §19 'FIX-R23~R24와 비작성자 검토' 소절이 남긴 후속 결함 DEF-U2-U24MC-SENSITIVITY(결정 R27 S3-2)·DEF-U2-PR12-ROWS(결정 R27 S3-3)와 DEF-U2-DHR-COMMENT(결정 R32 O7)를 닫는다. 공개 생성기가 더한 것은 이 머리말과 각 원문 앞의 `### … 원문` 제목뿐이다. 검토자는 이 이은 절이 아니라 아래 원본 파일을 보았다. 비작성자 검토(rcy-claude-p9, ACCEPTABLE S3 0)가 두 원본의 sha를 적었다. 원문의 `#`·`##` 제목과 §0~§6, P-1.1·P-1.2는 원문 자신의 번호이고 이 문서의 절 번호가 아니다. 후보 시험의 주석이 가리키는 `build/u2-followup-s3/case-space.md` §2는 아래 봉인 원문의 §2다. 원문이 가리키는 `build/…` 경로와 상대 경로(`runs/…`, `probe/…`, `candidate/…`, `tools/…`, `fix-r24/…`)는 작업 기록이며 저장소에 없다. 봉인 §5의 MS-FENCE 기대는 P-1.1에 따라 U24-SR만으로 읽고, 봉인 §6의 더한 이름에는 P-1.2의 `STALLED`가 더해진다. 행 분모는 `tests/integration/test_append_fencing.py` 183 → 185(U24-SR·SG)이고 `tests/integration/test_deletion_history_races.py`는 그대로다. 결과와 검토 원문은 `docs/reviews/u2-followup-s3-review.md`에 있다.

- 봉인(case-space.md): `build/u2-followup-s3/case-space.md` SHA256 `0843a1837a40f8bf05b67f605629013003f709f778056b994cada17e1e5c7193`. 봉인 기록 `case-space-seal.txt`(SHA256 `9c43bab63caa85b37d5adf84d53585f2aa72dadee8baba2ad01830e8ef5e3e77`): 2026-12-24T11:42:23Z, 후보 파일 0.
- 봉인 뒤 관측 P-1(case-space-post-1.md): `build/u2-followup-s3/case-space-post-1.md` SHA256 `f2805e50766c13dc05f93cf53f9bf6b288d86cf4c4d82dabee571edb23b614d5`. 봉인 기록 없음. 제목에 '실행 뒤, 봉인 `case-space.md` `0843a183`은 그대로'라 적혀 있고, 본문은 변이 실행(`runs/mut-*`) 뒤의 관측이라 적었다.

### 봉인(case-space.md) 원문

# U2-FOLLOWUP-S3 경우의 수(봉인, 시험 변경 전)

- **작성:** rcy-claude-pb(root 배정 r225, 작성자). 비작성자 검토는 root가 배정한다. 제품 bytes는 0이다.
- **근거:**
  - **DEF-U2-U24MC-SENSITIVITY:** `build/g04-f3-hold-u2-scope/decision-r27.json` S3-2, `build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/report.md` `27c3dd08…` §4 S3-2
  - **DEF-U2-PR12-ROWS:** decision-r27 S3-3, 같은 재확인 §4 S3-3·§5, 검토자 probe `fix-r24/review-root-r1/tools/test_review_r24_probe.py` `ab041ab4…`(PR-1·PR-2)
  - **DEF-U2-DHR-COMMENT:** `decision-r32.json` O7, `fix-r25/review-root-r1/report.md` `75e2655f…` S3-2
- **기준:**
  - tree: `c8b9833` + G-P08b r4 파일(`library.py` `85ba5ef2`, `test_append_fencing.py` `eae2fddc`, `test_health_deferral_resolution.py` `c3e3230d`)
  - 바꿀 파일 두 개:
    - `tests/integration/test_append_fencing.py`: G-P08b r4 판 `eae2fddc`
    - `tests/integration/test_deletion_history_races.py`: `c8b9833` 판 `f2a4c132`(main `7795855`와 같고, r4가 바꾸지 않음)
- **범위:** U24-M·C의 helper, 새 행 둘(U24-SR·SG)과 그 helper, journal_meta 주석 한 줄. 다른 행과 제품은 바꾸지 않는다.

## 0. 봉인 전 관측(기준 tree, `runs/obs-base`, `runs/rv-base`, `runs/u24-base`; 후보 없음)

- **검토자 probe(PR-1·PR-2·PR-3):** 3 passed. U24 행 7개도 7 passed.
- **PR-1 지점(첫 capture registration의 `SELECT descriptor FROM chunks WHERE chunk_id`):** registration 연결이 거래 안이다(`library._db.in_transaction` True, 두 번 다).
- **두 지점의 정체 뒤(`_ADMISSION_LIMIT` 0.4, slice 0.1, 보유 1.5 s):**
  - 원인 사슬은 `_AdmissionStalled('REGISTRATION_ADMISSION_STALLED')` 하나다.
  - `_sql_fenced`에 세션 없음, catalog 행 0
  - 고리는 [(admission, root|gate, stalled, ≈0.40 s)]
  - 회복은 adopted 1, recovered 1, quarantined 0이다.
  - stop 예외는 SR이 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`, SG가 `STOP_REQUIRES_ACTIVE_SESSION`이었다. 이 값은 행의 대상이 아니다(검토자 probe처럼 `RecordingError`만 허용한다).
- **U24-M의 D 대기:** 평소 **5.362 s**, sealer의 `ChunkWriter.seal`을 0.6 s 늦춘 느린 host 모형에서 **4.772 s**다.

## 1. DEF-U2-U24MC-SENSITIVITY

- **공백:**
  - `u24_precommit`은 느린 COMMIT이 시작된 뒤 0.1 s를 쉬고 block 1을 submit한다. 그래서 D 대기 = 5.5 s − (0.1 s + writer·sealer 지연)이다.
  - 단언은 `any(seconds >= 4.0)`뿐이고, warning 단언은 "5.0 이상일 때만"이다.
  - 느린 host(§0의 4.77 s)에서는 R23처럼 capture에 5 s 예산을 두는 제품에서도 행이 통과한다. 판별력을 잃는 것이다.
- **고침(정체를 사건에 묶음):**
  - `u24_slow_commit`에 선택 인자 `pin`(Event)을 둔다. 기본 None이면 지금과 같다(U24-L과 검토자 PR-3은 그대로).
  - `pin`이 주어지면 정체하는 COMMIT은 `began` 뒤 `pin`을 최대 10 s 기다린 다음 `stall`초 잔다.
  - `u24_precommit`은 block 0의 두 등록 뒤에 coordinator의 `request`를 감싼다. 첫 capture 요청이 만들어지면 `pin`을 세운다. 감싸기는 끝나면 되돌린다.
  - 그러면 capture의 D 대기는 host 속도와 무관하게 요청 직후부터 약 5.5 s다.
- **단언(손 literal과 관계):**
  - 전제: `pin`이 세워졌다(정체가 capture 요청에 묶였다).
  - `max(seconds) >= 5.0`(판정 r27의 값). 옛 `any(seconds >= 4.0)`를 함의하므로 더 엄격하다.
  - `REGISTRATION_ADMISSION_WAIT point=D outcome=acquired` warning을 조건 없이 단언한다(`_PUBLICATION_WARN_SECONDS` 5.0). 옛 조건부 단언보다 엄격하다.
  - 나머지 단언(mgmt ok, FINALIZED, frame 24, chunk 6, stalled 없음)은 그대로다.
- **"`max >= 5.0`만 넣기"를 택하지 않은 이유:** 느린 host에서는 행이 조용히 통과하는 대신 실패하게 된다(CI 간헐 실패). 사건 고정이 판정의 두 번째 선택지("정체 시작 직후 submit")를 더 엄밀하게 한 것이다.

## 2. DEF-U2-PR12-ROWS: 새 행 G04-HU2-U24-SR · U24-SG

| ID | 입력(검토자 PR-1·PR-2와 같음) | 전제 |
|---|---|---|
| U24-SR | `_ADMISSION_LIMIT` 0.4, slice 0.1. 첫 capture registration의 catalog SELECT에서 JUMP + 다른 thread가 root를 1.5 s 보유 → 거래 중 root 재획득 정체 | 그 지점에서 registration 연결이 거래 안(`in_transaction` True) |
| U24-SG | 같은 상한. capture 요청 생성 때 JUMP + gate dict 잠금 1.5 s 보유 → gate 정체 | 그 지점에서 발화(1회) |

- **기대(손 literal, 두 행 공통, point만 다름):**
  - 원인 사슬에 `StateConflict("REGISTRATION_ADMISSION_STALLED")`가 있고 `sqlite3.OperationalError`는 없다.
  - `_sql_fenced`에 `"s"`가 없다(COMMIT 시도 없음).
  - 보유 thread가 끝나고, stop은 `RecordingError`를 허용한다.
  - coordinator `_requests`·`_proofs` 비어 있음, `_active` None
  - 고리 마지막 = (admission, `root`|`gate`, stalled)
  - `REGISTRATION_ADMISSION_WAIT` warning 정확히 1줄, `point=<point> outcome=stalled seconds=\d+\.\d{3}`
  - catalog 행 0
  - 회복 `(adopted, recovered, quarantined) == (1, 1, 0)`, `INVALID_` warning 없음
    - 두 트랙 block 0 = chunk 2개다. 첫 chunk는 봉인·게시 뒤 등록이 정체해 catalog 밖 bundle이 되고, adopt된다. 둘째는 sealer `failed` 뒤 abort되어 staging이 남고, recover된다.
    - 검토자 probe의 `≥ 1`보다 엄격하다. §0 관측과 같다.
- **helper:**
  - `u24_jump_rig`의 `fire()`가 `events["in_transaction"] = library._db.in_transaction`을 기록한다. 기존 행은 이 값을 읽지 않는다.
  - 새 helper `u24_stall`과 새 시험 함수 `test_capture_admission_stall_points`(id `G04-HU2-U24-SR`·`-SG`)를 둔다. `test_capture_admission_waits`와 `U24_CASES`는 그대로다.

## 3. DEF-U2-DHR-COMMENT

- `HISTORY_EXACT` 위 주석의 "journal_meta is its os.stat/os.lstat of deletion-journal entries"를 "of the deletion-journal directory and its entries"로 바꾼다.
- 필터 `"deletion-journal" in path`는 디렉터리 자체도 센다. 주석만 바꾸므로 AST가 같아야 한다.

## 4. 행·분모

- **`test_append_fencing.py`:** 183 → **185**(U24-SR·SG)
- **`test_deletion_history_races.py`:** 행 수 그대로

## 5. 변이(scratch tree만, 정확히 한 번 편집)

| ID | 대상 | 변이 | 기대 |
|---|---|---|---|
| MU-5S | `library.py` | `_ADMISSION_LIMIT = 60.0` → `5.0`(R23처럼 capture 대기 5 s) | 후보: U24-M·C가 평소·느린 sealer 모두 실패. BASE(r4 시험): 평소는 실패, **느린 sealer(0.6 s)에서는 통과**(§1 공백의 실측) |
| MS-RT | `library.py` | `_acquire_sql_root`의 capture 갈래를 끔(등록 deadline 갈래로) | U24-SR 실패(기존 U24-R도) |
| MS-GT | `library.py` | `_sql_gate`의 capture 갈래를 끔 | U24-SG 실패(기존 U24-G도) |
| MS-FENCE | `library.py` | `_sql_section` except의 fence 조건에서 `state.view.commit_attempted`를 뺌(예외면 늘 fence) | U24-SR·SG 실패(`"s" not in _sql_fenced`) |
| MS-POINT | `library.py` | gate의 admission 기록 point를 `"root"`로 | U24-SG 실패(고리·warning point) |

- 묶음은 MU-5S 4회(후보·BASE × 평소·느린 sealer) + 나머지 4 = 8회로, L35의 10 초과가 아니다.
- 느린 sealer는 scratch 전용 plugin(`probe/u2fs3_slow_seal.py`, `-p`)이 `ChunkWriter.seal` 앞에 0.6 s를 넣는다.

## 6. 실행 계획(L35: 시작 직전 RAM·commit ≥ 6 GB, 한 번에 하나)

- U24 행 9개: LF 3회, CRLF 1회
- `test_append_fencing.py` 모듈 LF·CRLF(185)
- `test_deletion_history_races.py` 모듈 LF·CRLF
- 느린 sealer plugin × U24-M·C(후보·BASE)
- §5 변이 8회
- ruff check·format(두 파일, tree 안)
- AST 대조(기준 → 후보)
  - fencing: 바뀐 이름이 `u24_slow_commit`·`u24_jump_rig`·`u24_precommit`뿐이고, 더한 것은 `U24_STALL_CASES`·`u24_stall`·`test_capture_admission_stall_points`
  - races: AST 같음
- 제품 bytes 0, `candidate.diff` 왕복

### 봉인 뒤 관측 P-1(case-space-post-1.md) 원문

# U2-FOLLOWUP-S3 봉인 뒤 관측 P-1(실행 뒤, 봉인 `case-space.md` `0843a183`은 그대로)

- **시점:** 변이 실행(`runs/mut-*`) 뒤. 행·oracle·후보 bytes는 바꾸지 않았다.

## P-1.1 MS-FENCE는 U24-SR만 죽인다(봉인 §5는 SR·SG 둘 다로 예상)

- **관측:** `mut-MS-FENCE`(예외면 늘 fence)는 1 failed: U24-SR이다. U24-SG는 통과했다.
- **기제(판독, `library.py` r4):**
  - gate 정체는 `_sql_reservation_impl`이 `_sql_gate(session_id)`를 부르는 자리(:6289 위)에서 난다. 이것은 `_sql_section`이 `_without_root()` 안에서 reservation에 들어가는 단계다.
  - 그래서 section의 `try: with self._sql_root(): yield / except: … self._sql_fenced.add(...)` 블록에 들어가기 전이다. fence 갈래 자체에 닿지 않는다.
  - SR의 정체는 그 `try` 안(거래 중 root 재획득)이라 변이가 fence를 세운다.
- **판단:**
  - SG의 `"s" not in library._sql_fenced` 단언은 참인 oracle이다. 다만 이 변이로는 판별되지 않는다(그 자리에서는 동치).
  - SG의 판별은 MS-GT(gate의 capture 갈래)와 MS-POINT(고리·warning point)가 맡는다.
- **봉인 §5 표의 MS-FENCE 기대는 "U24-SR"로 읽는다.**

## P-1.2 AST 대조의 더한 이름에 `STALLED`가 있다

- 봉인 §6은 더한 이름을 `U24_STALL_CASES`·`u24_stall`·`test_capture_admission_stall_points`로 적었다.
- 실제로는 닫힌 code 문자열 상수 `STALLED = "REGISTRATION_ADMISSION_STALLED"`도 더했다. 검토자 probe의 `STALL`과 같은 값이고, 행의 손 literal이다.
