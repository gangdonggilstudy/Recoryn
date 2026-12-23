REVIEW_READY — G11b-LIVE-TICK-DEFENSE(X-1 보조 방어). `DesktopAI._live_tick`이 읽기 거부(안전 집합) 때 이번 tick의 임시 전사를 보류하고 예외를 밖으로 내지 않는다. 안내는 같은 상태에서 한 번만 한다. `tick`은 선택 세션 구간과 독립이다. X1 없이(BASE `main.py`) 23행 BASE 19 FAIL → 후보 LF·CRLF 23/23, 관련 22모듈 LF·CRLF 4541/4541, 정적 3종 PASS다. 변이 10개와 a11y 1254는 HEAVY 승인 대기(`heavy-request.md`)이고, 그 결과 전까지 변이 검출은 미검증이다.

# G11b-LIVE-TICK-DEFENSE 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r32. 작성자 rcy-claude-p9(w5:p9). 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 근거 | `build/x1-live-tick/report.md` §5-2(`fed6267e…`), `severity-decision.json`(X1-SEVERITY-R1, S1), `build/g-p12c/root-eval/eval.md` §7 X-1, GS-P01 계약 r4 GD-18·C-R8(R6b는 G11b 소유) |
| BASE | main `ddbb909`. `ai_bridge.py` `23fc136f…`, 1592줄 |
| X1과의 관계 | X1-TICK-FIX(p8) 후보 파일은 `ui/main.py`, `tests/ui/test_x1_tick_isolation_ui.py`, `docs/testing/gs-p01-x1-tick-cases.md`다(`build/gs-p01-x1-tick-fix/report.md` §1). 이 단위 파일과 겹침은 0이다. 이 단위는 X1 없이 확인했다 |
| 경우의 수 | `case-space.md`를 코드보다 먼저 썼다. 봉인은 `dc909557…`, 2026-12-23T03:09:29Z이고, 그때 `candidate/`는 없었다(`work/case-space-seal.txt`) |

## 1. 후보(3파일, `build/g11b-live-tick-defense/candidate/`)

| 파일 | 내용 |
| --- | --- |
| `src/recoryn/ui/ai_bridge.py` | `1327f9e2…`(72022 B), BASE 대비 +37/−2(`work/ai_bridge.diff`, `work/apply_candidate.py`) |
| `tests/ui/test_g11b_live_tick_defense_ui.py`(신규) | 23행. LA 10, LN 4, LI 3, RS 6 |
| `docs/testing/g11-resource-policy-cases.md` | 끝에 `§G11b-LIVE-TICK-DEFENSE` 절을 더했다(951 → 1056줄, 기존 줄 변경 0) |

`ai_bridge.py` 변경 내용:
- 모듈 상수 두 개
  - `_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error)`
  - `_LIVE_HOLD_TEXT`(삭제 이력 거부 → "삭제 이력 확인 불가 · 임시 전사 보류", 그 밖 → "세션 상태 확인 불가 · 임시 전사 보류")
- `tick`은 `try: _selected_tick() finally: _live_tick()`이다. 기존 본문은 `_selected_tick`으로 이름만 바꿨다.
- `_live_tick`은 기존 이른 return 조건 뒤에 기존 본문(`_live_step`)을 안전 집합으로 감싼다.
  - 거부되면 `_live_hold`(세션, code)가 바뀔 때만 `job_status`에 쓰고 return한다.
  - 성공하면 `_live_hold`를 지운다.
  - `_live_blocked`에는 넣지 않는다. 다음 tick에 다시 시도한다.
- `import sqlite3`과 `ValidationError` import를 더했다.
- 바꾸지 않은 것: 녹음·저장 경로, `_transcribe` 본문, provider·worker, `main.py`, `a11y.py`

## 2. 게이트 결과(사례 문서 절에도 같은 표)

| 게이트 | LF | CRLF |
| --- | --- | --- |
| 신규 23행, 후보 | 23/23 × 3회(38.1~38.5초) | 23/23(39.8초) |
| 신규 23행, BASE | 19 FAIL / 4 PASS | 같은 19 FAIL / 4 PASS |
| 관련 22모듈(`work/related-modules.txt`) | 4541/4541(292.7초) | 4541/4541(272.5초) |
| 정적 3종(2 files) | ruff check, ruff format --check, mypy 100 files PASS | — |
| HEAVY(변이 10, a11y 1254 LF·CRLF) | **승인 대기** | — |

- **X1 없이 `_live_tick` 예외 0.**
  - RS-01(R-S)·RS-02(R-D)에서 BASE `main.py`의 `_tick` 예외에 ai_bridge frame이 0이다. 예외는 `library.chunks`에서 난다(R-S-off 모양).
  - 저장 오류·장치 indicator와 alert가 X1 없이도 보인다.
  - timer 1회의 excepthook 보고에도 ai_bridge frame이 0이다.
  - 수락 오디오·미터는 여전히 `chunks`에서 끊기므로 X1이 필요하다.
- **녹음·STT 불변(C-L6).** writer 거부 1건("Incomplete deletion intent"), 세션 RECORDING, provider 호출 0이 BASE 재현과 같다.

## 3. 코드 전 경우의 수와 다르게 한 것

- **LA-08의 전제.** 녹음 직후에는 봉인된 chunk가 없어 `_transcribe`가 일찍 끝나므로 실제 이전 live job이 생기지 않는다(첫 실행에서 발견).
  - 그래서 서비스를 만든 뒤 `_live_jobs`에 이전 job id를 기록하고, 그 기록 읽기(`service.jobs.get`)를 거부했다.
  - 분모·기대·ID는 같다. 사례 문서 절에 적었다.
- **주입 범위 지정 방식.** 주입은 바로 위 호출자 함수 이름(`_live_tick`·`_live_step`, ④는 `_transcribe`)으로 범위를 정했다. 그래서 녹음 worker, 선택 세션 load, `MainWindow._tick`의 같은 읽기에는 걸리지 않는다. 코드 전 문서의 "GUI 스레드 호출에만"보다 좁다.

## 4. root가 볼 것

1. **HEAVY 승인.** 변이 ML-01~10(필수 8, 선택 2)과 `test_basis_a11y_ui` 1254 LF·CRLF(`-s`)다. 약 10분이다.
2. **안내 방식.** `job_status` 문구만 쓰고 announcer(접근성 알림)는 쓰지 않았다. 기존 `_live_tick`의 다른 보류 문구와 같은 방식이다. announcer가 필요하면 `a11y.py`의 알림 종류를 바꿔야 하므로 범위 밖이다.
3. **사례 문서 위치.** `docs/testing/g11-resource-policy-cases.md` 끝에 절을 더했다. 같은 파일에 절을 더하는 다른 단위가 있으면 순서를 정해 주세요.
4. **X1과의 결합.** 두 단위는 파일이 겹치지 않는다. 둘 다 공개된 tree에서 X1 시험(R-S·R-D·R-S-off 뒤집기)과 이 모듈을 함께 돌리는 확인은 통합 때 하는 것을 권한다.

## 5. 운영

- **메모리:** 매 실행 전 L34 기준(RAM 6 GB 이상, 커밋 여유 2 GB 이상)을 실행기 안에서 확인했다. 최저값은 RAM 11.6 GB, 커밋 여유 8.4 GB였다. 동시 시험 프로세스는 1개였다.
- **실행 사고 1건:** 첫 게이트 묶음은 백그라운드 명령의 작업 폴더 문제로 아무 시험도 돌지 않았다. 산출 0이었고, 절대 경로로 다시 돌렸다.
- **하위 에이전트:** 0이다. Workflow 도구도 쓰지 않았다.
- **쓰기 범위:** `build/g11b-live-tick-defense/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `case-space.md` | 9793 | `dc9095571a2d1ba5e66009e2766aabb9a512fed71dcc51f7f7a24187be15b3f8` |
| `work/case-space-seal.txt` | 135 | `01e50140d0eb2af2470e1af45e01eb90f7ab46e026a1ae98c3a1e5a9a31a15bc` |
| `candidate/src/recoryn/ui/ai_bridge.py` | 72022 | `1327f9e2d96bfa3b7770cb55c46d7afd86a70abdaf10f1295f5bac835727c279` |
| `candidate/tests/ui/test_g11b_live_tick_defense_ui.py` | 22186 | `c020b4dede91a3a2b868ac9070fe712100a34ef7e081a1559f2043fef6f1eff2` |
| `candidate/docs/testing/g11-resource-policy-cases.md` | 127884 | `e274e804618ecc4fa0db63e17e7524e6a3a97699a8306eea9eb1fc001c9b59c9` |
| `work/ai_bridge.diff` | 1840 | `e68356add9591e72233f62bb11b8446f186c0e3d8f964dca95f2649dab069660` |
| `work/apply_candidate.py` | 4133 | `f42d4da123cde552414b23b873d9030debe00c05eb3a866ef0de77bd38bdf145` |
| `work/doc_section.md` | 6527 | `59380dc420aef5ad8eba49a165a8a965b5b1f465a3122a6291dc482ce5f35bc8` |
| `work/gate_results.md` | 1540 | `b8d9b30eca36f7f93766f5a0309cfaad451b7f47208111453ef3dfe88cc6ec68` |
| `work/related-modules.txt` | 789 | `bad7c143f9d5d2856416ad0bffb88ae2d3bf31163453af17d7bac4b36fc83dc5` |
| `work/run_tests.py` | 5096 | `afde2faeb3d06471e9e9189473d5899625cb9f034a070bd070c96ce33179d1f6` |
| `work/run_static.py` | 1909 | `18ad898271b442fc59b95cc087911d6ac937300b26740c95d601c05424ed9b1a` |
| `work/make_mutants.py` | 4331 | `28dba2f0eded998d45e584708b0c2dd20acc15cd31c11d0785051d711b627860` |
| `work/mutants/mutants.json` | 1820 | `32350d0f9d821a63709e272d7e8819023de3fddd55e3afed414e246f09cc4f0f` |
| `work/run_heavy.py` | 2871 | `833fbdd737da915559507428c0f96f84caecfa6c34af5873340fe1cc94930fdf` |
| `heavy-request.md` | 991 | `33d6bdaeaef5e6a9f0d2869206fec705d2594a99232e184984bdb271aface5a2` |
| `work/make_report.py` | 7455 | `54b076c476fa47bfe01766a9a67c94ebd2c45ebe02acf9989f780c30ca1879d1` |
