# DEF-G16-GUIDE 낡은 CPU_ONLY 복귀 안내 정정 검토

G16 뒤로 직접 고른 AI 실행 정책은 이 PC 사용자 설정에 저장되고 시작 때 복원된다. 그런데 `ai_bridge._GUIDANCE['RESOURCE_POLICY_UNVERIFIED']`와 `ui/models.OLLAMA_POLICY_NOTE`는 여전히 '앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다'라고 안내했다. 두 문구를 '직접 고른 정책은 이 PC 사용자 설정에 저장됩니다(설정이 없거나 손상·새 버전·읽기 실패이면 CPU_ONLY로 시작)'로 고치고, 정확 literal 행 4개를 더한다. 바뀐 기존 기대는 0이다.

이 문서는 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-p9가 r2(판정 decisions-r1로 ui/models.py까지 넓힌 판)를 main 6d10bfd와 공개 대기 G-P16b-1 c77dbb8 두 기준에서 했다. ACCEPTABLE이고 열린 발견 0이다. 새 문구가 두 기준의 device_policy.py 사실과 맞고, 변이 5개가 기대 행에서만 잡히며, 제품·시험에 낡은 문장이 남지 않았다.
- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.

- R1 원문: `build/def-g16-guide/review-p9-r1/report.md`, raw SHA256 `33a169b89777f8cb05d6ea161fcb430e55e974ec24f56ff733f7d44ad45d414b`.
- 작성자 증거: `build/def-g16-guide/report.md` `a1308cd30127504bc0ec64912c080121d5c698fe8740b2ef83f688ffcc432e16`, `r2/report.md` `dbd7448a0611f7861653a666cb86f4ce2f3efde007d91195b29e3a84693e7f05`.
- 판정: `build/def-g16-guide/decisions-r1.json` `44b03c5753aa291e26be23afe122d635928ca307c358e69e00ca6639cc7b002c`.
- 사례 문서는 부모 commit 문서 bytes 뒤에 이 단위의 절만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/ai_bridge.py `bc92c7e6fc5f7db5def6b290f96b8033a6079c3a61dc6c31c98b53d0adf31401`
  - src/recoryn/ui/models.py `7965a5931d01672a18c09f05935fe88e6055008429adb945852d6022b7fbfb00`
  - tests/ui/test_resource_policy_ui.py `790463dbe81d1e11948158281e168cb40e349812d59f732dd614f0b82bf8102d`
  - docs/testing/g16-device-policy-cases.md `417967da078b1999ac7bb9bbf4bd2a855cb6fd743062308d0e3fee6ea6c9b24f`

## 검토 R1 원문

ACCEPTABLE — DEF-G16-GUIDE-REVIEW-R1(비작성자, r2 대상). OPEN: S0 0 / S1 0 / S2 0 / S3 0. 새 문구 "직접 고른 정책은 이 PC 사용자 설정에 저장됩니다(설정이 없거나 손상·새 버전·읽기 실패이면 CPU_ONLY로 시작)"는 main `6d10bfd`와 공개 대기 G-P16b-1 `c77dbb8`의 `device_policy.py` 사실과 맞다. literal 행 4개는 손 literal이고 정확 일치다. 변이 5개(내 변이 2 포함)가 모두 기대 행에서만 죽는다. 관련 5모듈은 두 기준에서 LF·CRLF 각 1211/1211이다. 제품·시험에 낡은 문장은 남지 않았다(이력 문서 2곳은 관찰 O-1).

# DEF-G16-GUIDE 비작성자 검토 R1(p9)

## 0. 대상·독립성·방법

- **배정.** root 배정 r95 (2), r98(r2 알림)이다.
- **검토자.** rcy-claude-p9다. 작성자(rcy-claude-p8)가 아니다. 모두 Claude이므로 D06 예외다. 실제 GUI 표시 폭·스크린리더는 대체하지 않는다.
- **대상.** `build/def-g16-guide/r2/`(report `dbd7448a…`, case-space-r2 `d42f9d35…`)
  - 후보: `ai_bridge.py` `bc92c7e6…`, `models.py` `7965a593…`, `tests/ui/test_resource_policy_ui.py` `790463db…`, 사례 문서 `417967da…`
- **판정.** `build/def-g16-guide/decisions-r1.json`(`ui/models.py` `OLLAMA_POLICY_NOTE`까지 범위 확대, p9가 r2 검토)
- **방법.**
  - 독립 실행기 `tools/run.py`: `git archive <기준>`의 각 파일을 blob id로 대조하고 후보 코드·시험 3파일을 덮는다.
  - 기준은 main `6d10bfd`와 G-P16b-1 공개 후보 `c77dbb8`(parent `6d10bfd`)다. 대상 3파일은 두 기준에서 bytes가 같다(`git diff --quiet`). `device_policy.py`는 다르다.
  - 각 실행은 1회이고 자동 retry는 0이다. 시험 프로세스는 1개씩 돌렸다.

## 1. 문구 사실 대조(`device_policy.py`, 두 기준)

| 새 문구의 주장 | `6d10bfd` | `c77dbb8` |
| --- | --- | --- |
| "이 PC 사용자 설정에 저장" | `user_location`(`:95-100`): `%LOCALAPPDATA%/Recoryn/preferences/device-policy.json`, docstring "The per-user, per-PC location" | 같다(`:104-109`) |
| "직접 고른 정책은 저장"·시작 때 복원 | `ui/main.py:152`가 `DevicePolicyStore.for_user()`로 창을 만들고, `PolicyController`(`:218`)의 시작 load가 RESTORED면 그 정책을 적용한다(`_loaded`: `self.current = result.policy  # DEFAULT_POLICY unless RESTORED`) | 같은 구조. 훑기·확정 상태기계 아래에서 확정된 사용자 선택이 저장된다 |
| "설정이 없거나 손상·새 버전·읽기 실패이면 CPU_ONLY" | `DEFAULT_POLICY = "CPU_ONLY"`(`:31`). 읽기 결과의 정책은 `policy if state == RESTORED and policy else DEFAULT_POLICY`다. 부재 → DEFAULT, 손상 → INVALID, `schema_version` 초과 → FUTURE_VERSION(`classify` `:103-137`), 읽기 실패 → UNAVAILABLE(`:299-303`) | 같다(`:37`, `:112-146`, `:333-337`). 일시 읽기 실패는 재조회로 뒤에 RESTORED가 될 수 있지만 **시작**은 CPU_ONLY다 |
| 같은 화면의 기존 설명과 일치 | `POLICY_DESCRIPTION`(`ai_bridge.py:165-170`): "정책은 자동으로 바뀌지 않으며, 직접 고른 정책은 이 PC 사용자 설정에 저장됩니다." | 같다(`ai_bridge.py`는 두 기준에서 bytes 동일) |

- **옛 문장.** "앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다"는 G16 이후 두 기준 모두에서 사실이 아니다(RESTORED 복원).

## 2. literal 행 4개

| ID | 구동 | 기대 | 독립성 |
| --- | --- | --- | --- |
| DEF-G16-GUIDE-01 | `policy_block_status(PV, "CPU_ONLY")` | 접두·앞부분(CPU_ONLY)·새 꼬리 전체 정확 일치, `(reason, action_id) == ("CAPABILITY", POLICY_ACTION)` | 손 literal. `_GUIDANCE`를 import해 기대를 만들지 않는다 |
| DEF-G16-GUIDE-02 | 같은 code, `GPU_ONLY`, 접두 `AI: BLOCKED` | 같은 형태(GPU_ONLY) | 손 literal |
| DEF-G16-GUIDE-03 | `RESOURCE_GPU_UNSUPPORTED`, `GPU_ONLY` | 바뀌지 않은 GU 문구 전체(회귀 고정) | 손 literal |
| DEF-G16-GUIDE-04 | 실제 MainWindow의 `model_panel.ollama_policy_note.text()` | 새 노트 전체 정확 일치 | 손 literal. 제품 상수 `OLLAMA_POLICY_NOTE`를 import하지 않는다 |

- 새 꼬리와 노트의 저장·안전값 문장은 두 곳에서 글자가 같다(이 PC 사용자 설정, 손상·새 버전·읽기 실패, CPU_ONLY로 시작).

## 3. 독립 실행(기록 `runs/<label>/`)

| label | 기준 | 내용 | 결과 |
| --- | --- | --- | --- |
| `base-c77` | `c77dbb8` | BASE 제품 + r2 시험(`test_resource_policy_ui.py`) | 204 중 3 FAIL: **01·02·04**(옛 문구), 03 PASS. 작성자 BASE(580d6ee)와 같다 |
| `cand-6d10bfd-lf` / `-crlf` | `6d10bfd` | 후보 3파일, 관련 5모듈 | **1211/1211** / **1211/1211** |
| `cand-c77dbb8-lf` / `-crlf` | `c77dbb8` | 같음 | **1211/1211** / **1211/1211** |

- 관련 5모듈: `tests/ui/test_resource_policy_ui.py`, `tests/ui/test_device_policy_ui.py`, `tests/unit/test_resource_policy.py`, `tests/unit/test_resource_followup.py`, `tests/integration/test_resource_policy.py`(작성자와 같음)
- 정적: 후보 3파일 ruff check·format PASS(후보 위치). mypy는 다시 돌리지 않았다(문자열·주석만 바뀜, 작성자 `static-mypy-top.txt`).
- **L34.** 최저 RAM 11.8 GB, commit 9.7 GB였다. TEMP 잔여는 0이다.

## 4. 변이(`c77dbb8`, 두 UI 모듈 467 node, `mutants/`)

| ID | 구분 | 결함 | 결과(실패 행) |
| --- | --- | --- | --- |
| MG1 | 작성자 정의 재작성 | 거부 꼬리를 옛 재시작 문장으로 | KILLED: 01, 02 |
| MG3 | 작성자 정의 재작성 | `{policy}` 자리를 CPU_ONLY로 고정 | KILLED: 02, 기존 `test_aux_blocked_policy_job_without_a_capture_is_shown_honestly` |
| MG5 | 작성자 정의 재작성 | 모델 패널 노트를 옛 재시작 문장으로 | KILLED: 04 |
| **MP9-1** | 내 변이 | 노트의 안전값 목록에서 "새 버전"을 뺌 | KILLED: **04** |
| **MP9-2** | 내 변이 | 거부 꼬리의 저장 위치를 "라이브러리 폴더"로 바꿈 | KILLED: **01, 02** |

- 결과는 작성자 보고(MG1·MG3·MG5)와 같다. error는 0이다.

## 5. 잔존 문구 grep

- 패턴: "다시 시작하면", "CPU_ONLY로 돌아", "기본값 CPU_ONLY", "on every start", "until the policy is remembered", "returns/back/reset to CPU_ONLY"
- 범위: `src`·`tests`·`docs`·`packaging`·`scripts`(두 기준)
- 제품·시험의 해당 줄은 후보가 모두 바꿨다:
  - `ai_bridge.py:54` → 바꿈
  - `models.py:43` → 바꿈
  - `models.py:279-280` 주석 → 바꿈
- 남는 곳은 이력 문서 2개뿐이다(관찰 O-1):
  - `docs/testing/g11-resource-policy-cases.md:497·498`(G-P11a 구현 기록: "재시작 시 CPU_ONLY로 돌아간다고 밝힌다", "재시작하면 CPU_ONLY로 돌아간다")
  - `docs/reviews/g11a-resource-policy-review.md:267`("이 tree에서는 사실이다. G-P16이 정책을 저장하게 되면 같은 단위에서 고쳐야 한다")
- **사례 문서.** 후보 g16 문서는 `c77dbb8`(= `580d6ee`) 문서 bytes로 시작하고, 그 뒤에 `## 12. DEF-G16-GUIDE …`만 있다. CR은 0이다.

## 6. 관찰(발견 아님)

- **O-1 이력 문서의 옛 문장.** g11 사례 문서 497·498행과 g11a 검토 267행은 G-P11a 시점의 사실을 적은 기록이다. 검토 문서는 원문 그대로 두는 동결 기록이라 고치지 않는 것이 맞다. 다만 g11a 검토가 "G-P16이 정책을 저장하게 되면 같은 단위에서 고쳐야 한다"고 적었고 이 단위가 그 수정이다. 그래서 g16 §12에 "위 두 이력 문서의 재시작 문장은 G-P11a 시점 기록이고, 이 단위가 제품 문구를 대체했다"는 한 줄을 덧붙이면 추적이 쉽다. 선택 사항이다.
- **O-2 저장 문장의 무조건 표현.** "직접 고른 정책은 … 저장됩니다"는 예외를 말하지 않는다. `c77dbb8`에서는 저장 실패, 미관측 파일 위 첫 확정(CONFLICT/UNOBSERVED), 확정 전 훑기에서는 저장되지 않는다. 그러나 같은 화면의 기존 `POLICY_DESCRIPTION`이 같은 문장을 쓰고, 예외는 정책 상태 줄이 알린다(사례 문서 §12.1이 밝힘). 안내 문장의 길이를 고려하면 지금 형태가 적절하다고 본다.
- **O-3 a11y 전체(1254).** 돌리지 않았다(HEAVY). 노트의 접근 이름은 그대로이고, 바뀐 것은 문장 내용뿐이다.

## 7. 확인하지 않은 것

- a11y 전체, 원격 CI, 실제 GUI의 표시 폭과 줄바꿈, 스크린리더 낭독
- mypy 재실행(작성자 기록 인용)

## 8. 운영

- **하위 에이전트.** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** `build/def-g16-guide/review-p9-r1/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 자동 메모리에는 쓰지 않았다.
