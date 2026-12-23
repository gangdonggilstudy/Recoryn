ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, 반환 본문을 root가 저장했다. 대조한 증거는 `evidence/summary.json` 60c789d7…이다. 판정, 근거, 실행·변이 표, OBS-CF-1 분석은 반환 보고 그대로다.

# G-P13b c-f 비작성자 검토 r1(확인 갱신 뒤 live 전사 재개, F 2)

- **검토자:** root(rcy-claude04)를 대신한 비작성자 검토 세션이다. 구현 작성자(pB)도 계약 작성자(p9)도 아니다. 인간 검증이나 실장비 검증을 대체하지 않는다.
- **기준:** main `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`
- **입력.**

  | 항목 | 파일 | sha256 |
  | --- | --- | --- |
  | 보고 | report.md | `cde7a91db3f7011b…` |
  | 경우의 수 | `case-space.md` | `ef589d1eadbcf953…` |
  | 후보 | `tests/ui/test_g13b_live_terms_ui.py`(141줄) | `b1da3145bad59a7f…` |
  | 계약·판정 | c-e 검토와 같음 | — |

- **쓰기:** `review-root-r1/`에만 썼다. 저장소, Git, herdr, 네트워크, 자동 메모리 쓰기는 0이다.

## 1. 판정 요약

| 점검 | 결과 |
| --- | --- |
| (1) 행·손 oracle | F-01과 F-02가 계약과 같다. 기대값은 손 literal `[0, 2000]`·`[0, 0, 2000]`이다 |
| (2) 독립 실행 | LF·CRLF와 CI 경고 규칙을 포함한 4회가 모두 **3/3 PASS**다 |
| (3) 변이 | MF-5·MF-1·MF-4를 직접 돌렸고 모두 **KILLED**다 |
| (4) 가짜 vault·안전 | autouse fixture가 `ui` fixture보다 먼저 성립한다. 만들어진 vault는 창마다 FakeVault다. Credential Manager·소켓·자식 프로세스는 모두 0이다 |
| (5) OBS-CF-1 | 재현하고 범위를 넓혔다. 의도된 규칙이며 c-f 범위 밖이고, 제품 결함이 아니다. root가 기록하기를 권고한다(S3) |

## 2. 행과 oracle

- **F-01**(terms만 바뀜)이 단언하는 것:
  - 첫 draft가 `stream_complete`이다
  - `calls == [0, 2000]`
  - 두 draft의 `config_key`가 같고 `digest:cpu`이다
  - 둘째 draft의 청크가 2개이고, origin은 `1_000_000_000`, `stream_complete`이다
  - privacy key(stt/summary)가 바뀌지 않는다
- **F-02**(bytes 바뀜)이 단언하는 것:
  - `calls == [0, 0, 2000]`
  - 둘째 key가 새 digest이고 첫 key와 다르다
- **보류·재개 경로.** tick이 보류되고, 재확인한 뒤 `retry_live()`로 재개된다. 재실행 질문의 기본 단추는 No다.
- **작성자의 oracle 보완을 승인한다.** 시험은 활성 transcript가 아니라 생성 순서상 `stream_complete` draft를 읽는다. 그래서 OBS-CF-1 동작을 고정하지 않는다.

## 3. 독립 실행

| label | tree | 조건 | 결과 |
| --- | --- | --- | --- |
| head-lf | LF | — | 3 passed |
| head-crlf | CRLF | — | 3 passed |
| head-lf-ci | LF | `-W error::ResourceWarning` | 3 passed |
| head-crlf-ci | CRLF | `-W error::ResourceWarning` | 3 passed |
| obs-cf1-repro | LF | 후보 + 검토용 변형 | 4 passed |

- 모든 실행에서 소켓 0, 프로세스 0, credential backend 호출 0이다.
- 메모리 최저값은 RAM 9.3 GB, 커밋 5.4 GB였다.
- ruff는 PASS다.

## 4. 변이

| ID | 주입(8e4e533) | 실패 행 | 판정 |
| --- | --- | --- | --- |
| MF-5 | `ai_bridge.py:858` → 경로 key | F-01·F-02 | KILLED |
| MF-1 | `ai_bridge.py:858` → `digest + terms_digest` | F-01·F-02 | KILLED |
| MF-4 | `app/ai.py:400` → `seen = set()` | F-01: `[0, 0] != [0, 2000]` | KILLED |

- MF-1과 MF-5는 key 형식 단언에서 먼저 실패한다. 효과만으로도 실패한다는 점은 작성자 진단과 같다.
- MF-4가 `[0, 0]`을 내는 이유는 `DUPLICATE_CONTENT_COVERAGE_UNIT`(`content/store.py:79-80`)다. 중복된 unit이 coverage 검사에서 거부되어 job이 FAILED가 된다.

## 5. 가짜 vault·안전

- function 범위 autouse `fake_vault`가 `ui` fixture보다 먼저 만들어진다. 실측으로 FakeVault 2개(창마다 1개)만 생겼다.
- `ui` fixture가 LocalSTTProcess를 가짜 Provider로 바꾼다. 그래서 모델 로드도 네트워크 사용도 0이다.

## 6. OBS-CF-1 분석

**재현.** bytes 변경 → 재확인 → `retry_live` 순서로 돌리면 `[0, 0, 2000]`이다. 이때 활성 transcript는 옛 모델의 첫 draft이고, 둘째 draft는 `selected=False`다.

**확장.** 청크를 하나 더 넣으면 `[0, 0, 2000, 4000]`이다. 셋째 draft의 parent는 둘째 draft지만 여전히 `selected=False`다. 활성 transcript와 패널은 녹음이 끝날 때까지 옛 draft에 멈춰 있다.

**기제.**
- `app/ai.py:473-479`: 선택된 transcript가 자기가 잇는 base일 때만 `expected_active = base`이다.
- `content/store.py:542`: CAS가 맞지 않아 새 draft는 후보로만 남는다.
- 패널은 활성 transcript를 표시한다(`ui/content.py:310-314`).

**분류: 의도된 규칙이고, 현 계약 기준 제품 결함이 아니다.**
- 30703fe부터 있는 명시 분기이고, G13에만 있는 동작이 아니다(language·장치·origin이 바뀌어도 같다).
- 잃는 데이터가 없다. 원본과 모든 draft가 남고, 후보로 보여 선택할 수 있다.
- 녹음 정지 뒤 최종 전사는 정상적으로 선택된다(`app/ai.py:365`).
- 다만 이 규칙을 문서로 남긴 근거는 찾지 못했다.
- **정책 선택지.** "편집되지 않은 이전 live draft가 선택돼 있으면 새 scope draft를 따른다"로 바꾸려면 `app/ai.py:473-479`를 고치는 별도 제품 단위가 필요하다. 그때의 등급은 S2급(우회 가능한 기능 문제)이다.

## 7. 발견과 조건

- **CF-R1-01 (S3).** 사례 문서 절 `§G-P13b-c-f`가 후보에 없다. 조치는 CE-R1-01과 같다.
- **CF-R1-02 (S3).** OBS-CF-1을 규칙 메모나 UX 후속 후보로 기록한다. 공개를 막지 않는다.
- **공개 조건.** G11b 공개 뒤 HEAD에서 다음을 다시 확인한다.
  - 2행 PASS
  - MF-1·4·5 KILLED
  - span `ai_bridge.py:858`·`app/ai.py:400`
  - 보류·재개가 `_live_tick` 경로에 남는지

## 8. 증거

- `evidence/<label>/`, `evidence/summary.json`
- 도구 `tools/review_run.py` `e5fbcc8c…`, `tools/rcy_review_guard.py` `c2a4396f…`, `tools/test_rcy_review_obs_cf1.py` `f5c52dcf…`(제출물 아님)
- 미검증: G11b 뒤 HEAD, 결합·전체 회귀, 느린 CI에서 5 s 상한의 여유, 실제 화면
