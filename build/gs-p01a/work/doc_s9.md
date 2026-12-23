## 9. 작성자 게이트 결과

모든 실행은 소유 사본 tree에서 했다.
- **tree 구성:** `git archive 4d7b297`의 472파일을 git blob id로 대조한 뒤, 후보 시험 두 파일(신규 모듈과 869행을 바꾼 `test_secret_lifetime_ui.py`)을 BASE·후보 tree 모두에 덮었다. 후보 tree에는 후보 privacy.py도 덮었다.
- **CRLF:** `.py`만 바꿨다.
- **실행:** 실행기는 `build/gs-p01a/work/run_tests.py`다. 각 실행은 1회이고 자동 retry는 0이다. 기록은 `build/gs-p01a/runs/<label>/`에 있다.

**후보 고정(단위 파일 집합 4)**

| 파일 | 값 |
| --- | --- |
| `src/recoryn/ui/privacy.py` | LF 73949 B, 1778줄, sha256 `ba778379825af75b…` |
| `tests/ui/test_gsp01a_consent_status_ui.py`(신규) | LF 16640 B, 453줄, sha256 `ac83599c4dbd3416…` |
| `tests/ui/test_secret_lifetime_ui.py`(869행 한 줄, root 판정 ①) | LF 40293 B, 934줄, sha256 `29e3282cc04647e9…` |
| 이 문서 | 공개 묶음 때 고정한다 |

**신규 276행 + ID 시험 1(= 277 node)**

| 항목 | LF | CRLF |
| --- | --- | --- |
| 수집 수 | 277 | 277 |
| ID 대조 | 계약 r4와 같은 276개, 중복 0, hand pin `eb2c98bf…` | 같음 |
| BASE(4d7b297 제품 + 후보 시험) | 220 FAIL / 57 PASS(`g-base-lf`) | 220 FAIL / 57 PASS(`g-base-crlf`) |
| BASE FAIL 가족별 | G2A 168, G2S 8, G2C 10, G2B 34 | 같음 |
| BASE PASS(회귀 방지) | ID 시험 1, G2B 56 | 같음 |
| 후보 | 277 PASS(`v2-cand-lf`, HEAVY 대조 `h-control`) | 277 PASS(`v2-cand-crlf`) |
| 실행 시간 | 74.0초 | 72.9초 |
| G2S 8행 중 잔여 경로가 드러나는 행 | 0 | — |

- **BASE PASS인 G2B 56행:** 같은 문맥 재선택·P→origin(오류 유지), cfg·refresh 기준선, 그리고 E2·E3 × ECR × 세대 변경(sB·sN)이다. 마지막 묶음은 BASE에서도 세대 검사로 늦은 응답이 버려지는 행이다.
- **GD-23 A 6행:** E2·E3 × ECR × T·D 6행은 BASE에서 FAIL하고 후보에서 PASS한다.
- **G2S 잔여 경로 0:** s202에 pending 중 T·R이 있다. 그러나 뒤이은 T가 캐시를 지워, 같은 선택으로 돌아갈 때 잔여 NONE이 드러나지 않는다.
- **실행 시간:** 60초 목표를 약 20% 넘는다. 행마다 새 panel을 만드는 비용(276회)이 대부분이다. root 판정 ③으로 수용했고, 후속 관측으로 둔다(§10.2).

**정적 3종**(후보 tree LF, `runs/static-lf/`)
- `ruff check` PASS
- `ruff format --check` PASS(대상 3 files: privacy.py, 신규 시험, `test_secret_lifetime_ui.py`)
- `mypy src/recoryn scripts packaging` 100 files PASS

CRLF 사본 정적 검사는 하지 않았다(선례대로 LF).

**바꾼 기존 시험 한 줄**(`test_secret_lifetime_ui.py::test_settle_privacy_checking_other_kind_cannot_mask_rejected_scope`)

| tree | LF | CRLF |
| --- | --- | --- |
| BASE 제품 + 바꾼 줄 | FAIL(`v3-edit-base-lf`) | FAIL(`v3-edit-base-crlf`) |
| BASE 제품 + 원래 줄 | PASS(`c-base-node`) | — |
| 후보 + 원래 줄 | FAIL, KeyError(`c-cand-node`) | — |
| 후보 + 바꾼 줄 | PASS(아래 관련 모듈) | PASS |

- 원래 단언 `assert panel._views["stt"] is previous_view`는 "범위 콤보를 바꿔도 캐시 view가 그대로"라는 BASE 동작을 고정했다. 이 동작은 GD-04 A(C-G4)가 의도적으로 바꾼다.
- root 판정 ①로 그 줄을 `assert "stt" not in panel._views`로 바꾸었다. 시험 목적(다른 kind의 checking이 거부된 새 범위 view를 settle에서 가리지 못함)과 나머지 단언은 그대로다.

**관련 모듈**(PrivacyPanel을 쓰는 12모듈, 2517 node)

| 결과 | LF | CRLF |
| --- | --- | --- |
| 바꾼 줄 채택 뒤(`v3-related-*`) | 2517 PASS | 2517 PASS |
| 실행 시간 | 212.2초 | 246.0초 |
| 채택 전(`v2-related-*`, 참고) | 2516 PASS / 1 FAIL(위 시험) | 같음 |

- **12모듈:** `tests/ui/`의 test_consent_scope_ui, test_cost_cap_ui, test_privacy_ui, test_provider_facts_ui, test_secret_lifetime_ui, test_blocked_reason_ui, `tests/integration/`의 test_ai_independent, test_cost_cap, test_egress_independent, test_resource_policy, `tests/property/test_secret_lifetime_case_space`, `tests/unit/test_secret_lifetime`.

**변이와 a11y(HEAVY v2, root 승인, 2026-12-23T01:58:08Z~02:13:36Z, 후보 `ba778379…`)**

시작 직전 메모리는 RAM 13.7 GB, 커밋 여유 7.1 GB였다. 시험 프로세스는 1개씩 돌렸고, 실행 중 다른 시험은 0이었다. 기록은 `runs/heavy-summary.json`과 `runs/h-*`다.

| 변이 | 구분 | 정의 | 대상 | 결과(실패 행) |
| --- | --- | --- | --- | --- |
| 대조 | — | 후보 그대로 | 신규 277 | 0 FAIL |
| MG1 | 필수 | `select_session`의 새 status 갱신 제거 | 신규 277 | KILLED 140(G2A 104, G2B 18, G2C 10, G2S 8) |
| MG2 | 필수 | `selection_pending`의 status 갱신 제거 | 신규 277 | KILLED 70(G2A 64, G2S 6) |
| MG3 | 필수 | 세대 변경 때 `_status_errors`를 지우지 않음 | 신규 277 | KILLED 16(G2B) |
| MG4 | 필수 | T·D 때 캐시 view 무효화 생략 | 신규 277 | KILLED 63(G2A 48, G2B 9, G2S 6) |
| MG6 | 필수 | `select_session`의 status 쓰기가 오류 우선을 무시 | 신규 277 | KILLED 6(G2B) |
| MG7 | 필수 | 범위 콤보 handler가 `_changed` | 신규 277 | KILLED 88(G2A 72, G2B 6, G2C 2, G2S 8) |
| MG5 | 선택 | 같은 선택 재선택(P→origin)에서도 오류를 지움 | 신규 277 | KILLED 8(G2B) |
| MG8 | 선택 | CHECKING 문구에 "전송 불가"를 붙임 | 신규 277 | KILLED 183(G2A 144, G2B 21, G2C 10, G2S 8) |
| MG9 | 선택 | T·D 때 명령 nonce 교체 제거(GD-23 A) | 신규 277 | KILLED 6(G2B, GD-23 A 6행) |
| MSB | 선택 | `select_session`의 범위 되돌리기 신호 차단 제거 | `test_basis_a11y_ui -k test_f_modals` 288 | KILLED 12(G12-F-045~048·237~240·285~288) |

| `tests/ui/test_basis_a11y_ui.py`(`-q -s`) | LF | CRLF |
| --- | --- | --- |
| 수집 / FAIL | 1254 / 0 | 1254 / 0 |
| `Internal C++ object`(stdout+stderr) | 0 | 0 |
| 실행 시간 | 65.8초 | 99.6초 |

**HEAVY v1과 G12-F 회귀**

v1(root 승인, 2026-12-23T01:16:10Z~01:29:56Z, 이전 후보 `80fc6e40…`, 기록은 `runs/heavy-v1/`)은 증거로 쓰지 않는다.
- **v1 결과:** 변이 9개는 모두 KILLED였다. 그러나 a11y 1254는 LF·CRLF 각 12 FAIL이었다(G12-F 위 12행: modal library_consent·clock_reset·legacy_adoption × Yes × 대화상자 중 세션 변경).
- **원인:** `select_session`의 programmatic 범위 되돌리기(`setCurrentIndex(0)`)가 새 `_scope_changed`를 불러 명령 nonce를 바꿨다. 그래서 대화상자에서 Yes로 확인한 동작이 버려졌다.
- **수정:** 세션 변경은 사용자의 T·D가 아니므로(GD-23 A는 T·D에만 해당), 되돌리는 동안만 콤보 신호를 막았다(`ba778379…`).
- **v2 확인:** 위 MSB가 그 수정을 되돌리면 같은 12행이 FAIL함을 보였다.
