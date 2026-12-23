REVIEW_READY — GS-P01a(G02B-01) 작성자 게이트를 모두 통과했다. 단위 파일 집합은 4개다: privacy.py, 신규 시험, `test_secret_lifetime_ui.py` 869행 한 줄(root 판정 ①), 사례 문서. 결과: 신규 276행 BASE 220 FAIL → 후보 LF·CRLF 277/277, 정적 3종 PASS, 관련 12모듈 LF·CRLF 2517/2517, HEAVY v2 변이 10/10 KILLED(필수 6 포함), a11y 1254 LF·CRLF 0 FAIL·Internal C++ object 0. 비작성자 검토(pA·p9가 아닌 세션)를 요청한다.

# GS-P01a 작성자 보고

## 0. 작성자와 이어받기

| 항목 | 내용 |
| --- | --- |
| 배정 | root r18 (2), r22에서 다시 지시. 비작성자 검토는 pA·p9가 아닌 세션이 한다 |
| 작성자(앞부분) | rcy-claude-pa(w5:pA). 조사·설계까지 했다(`checkpoint.md` 12075 B: 해석 차이 4, 설계 §3, 추상 모델 §4, fixture §5). 산출물(case-space, 후보, 시험, 보고)은 0이었다 |
| 작성자(이어받은 뒤) | rcy-claude-p9(w5:p9). 이어받은 시점은 2026-12-23 KST 09:45 무렵이다(첫 p9 산출 `work/case_ids_a.py` 09:45:58). pA 체크포인트 §6 재개 순서 2단계(정적 확인 (a)~(d))부터 이어받았다. 범위는 case-space, 후보, 시험, 사례 문서, 게이트, 보고 전부다. 메모는 `p9/takeover-notes.md`다 |
| 독립성 | 같은 모델 Claude(D06 예외). 자기 최종 승인은 0이다 |
| 기준 | 계약 r4(`build/gs-p01-contract/r4/`, 단위 a), root 판정 `decisions-r1.json`·`decisions-r2.json`(GD-23 A), 이 단위 BLOCKED 보고(`3f5e63c4…`)에 대한 root 판정 ①~④, BASE main `4d7b297`(privacy.py `186e3cf7…`) |

## 1. 배정 문구와 다르게 한 것(root 확인)

배정 r15 문구는 r1 시점 값이다. 계약 r4를 따랐다.

| 항목 | 배정 r15 | 이 단위(계약 r4) |
| --- | --- | --- |
| 시험 파일 | `tests/ui/test_gsp01_consent_status_ui.py` | `tests/ui/test_gsp01a_consent_status_ui.py` |
| 사례 문서 | `docs/testing/gs-p01-gui-status-cases.md`의 G02B 절 | `docs/testing/gs-p01a-consent-status-cases.md`(GD-21 단위별) |
| 분모 | 238 | 276(GD-03 조건 E3 30, GD-06 조건 G2S 8) |

## 2. 후보(단위 파일 집합 4, `build/gs-p01a/candidate/`)

| 파일 | sha256(LF) | 내용 |
| --- | --- | --- |
| `src/recoryn/ui/privacy.py` | `ba778379…`(73949 B) | BASE 대비 hunk 6, +27/−5(`work/privacy.diff`). 아래 목록 참고 |
| `tests/ui/test_gsp01a_consent_status_ui.py`(신규) | `ac83599c…`(16640 B) | 276행 + ID 시험. 독립 추상 모델, 손 단어표, 행마다 새 panel |
| `tests/ui/test_secret_lifetime_ui.py` | `29e3282c…`(40293 B) | 869행 한 줄만 바꿈(아래) |
| `docs/testing/gs-p01a-consent-status-cases.md`(신규) | `d147db49…`(45318 B) | 초안은 하위 에이전트가 썼고, 게이트 결과·차이 처리·판정 반영은 내가 썼다. 자리표시 0 |

privacy.py 변경 내용:
- `_PENDING_STATUS` 상수
- `select_session`: 세대 변경 때 오류를 지운다. 세대 변경·pending 복귀 때 status를 렌더한다. 범위 콤보를 되돌리는 동안 콤보 신호를 막는다.
- `selection_pending`: PENDING status
- 새 `_scope_changed`: T·D에서 nonce 교체(GD-23 A), 오류·캐시 view 제거, status 렌더. `_changed`·`invalidate_kind`는 부르지 않는다.
- 범위·데이터 종류 콤보 연결

**기존 시험 한 줄을 바꾼 이유(root 판정 ①).**
- 바뀐 내용: `test_settle_privacy_checking_other_kind_cannot_mask_rejected_scope`의 `assert panel._views["stt"] is previous_view`를 `assert "stt" not in panel._views  # GD-04 A (C-G4): …`로 바꿨다.
- 원래 단언은 "범위 콤보를 바꿔도 캐시 view가 그대로"라는 BASE 동작을 고정했다. 이 동작은 GD-04 A(C-G4 캐시 무효화)가 의도적으로 바꾸는 것이다.
- 시험 목적(다른 kind의 checking이 거부된 새 범위 view를 settle에서 가리지 못함)과 나머지 단언은 그대로다.
- 바뀐 줄은 BASE에서 FAIL(LF·CRLF)하고 후보에서 PASS한다. 사례 문서 §2·§6.5·§7·§9에 적었다.

**case-space와 봉인 뒤 변경.**
- case-space를 코드보다 먼저 썼다. 봉인은 2026-12-23T00:47:01Z, `case-space.md` `cf128cc1…`이고, 그때 `candidate/`는 없었다(`work/case-space-seal.txt`).
- 봉인 뒤 제품을 두 번 고쳤다. 분모·ID·모델·기대는 바꾸지 않았다.
  - ruff format(콤보 연결 한 줄)
  - G12-F 회귀 수정(신호 차단)

## 3. 게이트 결과(상세는 사례 문서 §9)

| 게이트 | 결과 |
| --- | --- |
| 신규 277 node, BASE | LF·CRLF 각 220 FAIL / 57 PASS. FAIL은 G2A 168, G2S 8, G2C 10, G2B 34(GD-23 A 6행 포함). PASS는 ID 시험과 G2B 회귀 방지 56행 |
| 신규 277 node, 후보 | LF 277/277(74.0초), CRLF 277/277(72.9초), HEAVY 대조 277/277 |
| 바꾼 기존 시험 줄 | BASE LF·CRLF FAIL(`v3-edit-base-*`), 후보 PASS |
| 정적 3종(LF, 3 files) | ruff check, ruff format --check, mypy 100 files 모두 PASS |
| 관련 12모듈 2517 node | LF·CRLF 각 2517/2517(`v3-related-*`) |
| HEAVY v2(root 승인, 2026-12-23T01:58:08Z~02:13:36Z, 시작 RAM 13.7·커밋 7.1 GB) | 아래 두 줄 |
| 변이 | 10/10 KILLED. 필수 MG1 140, MG2 70, MG3 16, MG4 63, MG6 6, MG7 88. 선택 MG5 8, MG8 183, MG9 6, MSB 12(a11y G12-F) |
| `test_basis_a11y_ui` 1254, `-q -s` | LF·CRLF 각 0 FAIL, `Internal C++ object` 0 |
| HEAVY v1(이전 후보 `80fc6e40…`, 증거 아님) | a11y 12 FAIL로 G12-F 회귀를 찾아 고쳤다. MSB가 그 수정을 되돌리면 같은 12행이 FAIL함을 v2에서 보였다 |

## 4. root 판정 반영

1. **① `test_secret_lifetime_ui.py:869`:** 채택해 단위 파일 집합에 넣었다(§2).
2. **② HEAVY v2:** 실행했고 결과는 §3이다. 시작 직전 L34를 확인했고, 실행 중 다른 시험은 0이었다.
3. **③ 모듈 74초:** 수용했다. 사례 문서 §9·§10.2에 후속 관측(fixture 비용 축소)으로 적었다.
4. **④ 계약 r4 a.3 X4 문구:** 다음 계약 판에서 "그대로"로 고친다. 여기서는 기록만 한다.
   - 계약 문구: "현재 선택 재선택에서 status를 캐시 사실로 다시 쓴다"
   - 구현: "그대로, BASE와 같음"
   - 분모 안 기대는 두 문구가 같다(실행 확인).

## 5. 검토자에게

- **MG3:** 24행 가운데 16행에서 검출됐다. 검출되지 않은 8행(ECR E2·E3 × sB·sN)은 BASE에서도 PASS하는 회귀 방지 행이고, 사례 문서 §8.1의 추론과 정확히 같다.
- **ACTION_PENDING:** 범주를 단언하지 않는다(사례 문서 §10.1 (2)).
- **C-G3b:** "`_request_view` 0, 확인 대화상자 0"은 직접 세지 않는다(§10.2).
- **GD-22b(MG9 필수 여부):** 판정 대기다. MG9는 선택으로 돌렸고 KILLED였다.
- **분모 밖으로 남긴 것:** `_on_work_ready` view 분기의 오류 우선(BASE 그대로)과 G2S 잔여 경로 0행이다.

## 6. 하위 에이전트(D07)

- **사례 문서 초안 1개**(쓰기 대상은 그 문서 하나)를 썼다. 비작성자 검토자가 아니다. Workflow 도구는 쓰지 않았다.
- **판단 보류로 남긴 3건**은 내가 원문과 실행으로 확인해 사례 문서 §10.1에서 처리했다.
- **규칙 위반 1건:** 그 하위 에이전트가 diff 확인 중 `C:/Users/gangd/AppData/Local/Temp/x`(2047 B)를 실수로 만들었다가 바로 지웠다고 보고했다. 지정 산출 밖 쓰기다. 지금은 없다.

## 7. 실행 운영

- **메모리:** 매 실행 전 L34 기준(RAM 6 GB 이상, 커밋 여유 2 GB 이상)을 실행기 안에서 확인했다. 동시 시험 프로세스는 2개 이하였다. HEAVY v1·v2 중에는 다른 시험이 0이었다. v2 중 최저 커밋 여유는 4.9 GB(MG5 시작 시)였다.
- **중단 1건:** 처음 후보로 돌던 CRLF·관련 모듈 묶음을 format 수정 때문에 멈췄다. 고아 프로세스 0을 확인하고 tree·TEMP를 지웠다. 그 결과는 쓰지 않는다.
- **정리:**
  - 끝난 사본 tree와 TEMP는 지웠다. 로그·junit·summary는 `runs/`에 남겼다(v1 HEAVY는 `runs/heavy-v1/`, 이전 정적 결과는 `runs/static-lf-v2/`).
  - 채택 전 제안 폴더 `proposal/`은 후보로 옮긴 뒤 지웠다.
  - `runs/`의 `dev*`·`base-lf`·`cand-lf`·`c-*-proposal-node`는 개발 중 실행이라 증거로 쓰지 않는다.
- **쓰기 범위:** `build/gs-p01a/`와 C: TEMP뿐이다. Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리 쓰기는 0이다.

## 8. 미검증·한계

- L≥3 전수, 실제 GUI 클릭, Windows 실장비, Python 3.11, 원격 CI, 정확 tree 전체 suite·coverage는 실행하지 않았다. 관련 모듈은 PrivacyPanel을 쓰는 12모듈과 a11y 1254뿐이다.
- GD-23 A에서 key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다.
- privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다.

## 9. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `case-space.md` | 10062 | `cf128cc13b7ecc54bc7074c125158e23ab4ce6a100dc519a28f5907924ff7e17` |
| `candidate/src/recoryn/ui/privacy.py` | 73949 | `ba778379825af75b197702d65d20490b6b56e7b6b5ecd9874e621964eba99b0d` |
| `candidate/tests/ui/test_gsp01a_consent_status_ui.py` | 16640 | `ac83599c4dbd34165739c8b72e999476d6e9e5a5651e69c8b6e76e00f9b2789d` |
| `candidate/docs/testing/gs-p01a-consent-status-cases.md` | 45318 | `d147db49b30de1a117219e22a22da634dd3869788233547a6bf5c9130937909d` |
| `candidate/tests/ui/test_secret_lifetime_ui.py` | 40293 | `29e3282cc04647e95be443f3208e6ce90892d3767815e1ae3534a094dadc1a06` |
| `heavy-request.md` | 1686 | `aa6cca8ab9b2ef8551eccbe2101b72804c1e5d95cf88c9dc1e285df175c6a716` |
| `work/heavy-request-v1.md` | 1361 | `a10b1dbdbb0f03373aa33e4760c58898b448b3585fb504b16480e60ae0be3e8e` |
| `work/case_ids_a.py` | 3286 | `4a690fe654964f629b66ad88a9cb730e9619a1dd05d469cc03262f098e2b59cd` |
| `work/case-ids-a.json` | 9828 | `1df3296ae1446c6c987255083dc5e01ac6aef5b123712fb171be940aabcad46b` |
| `work/case-space-seal.txt` | 273 | `2bcb580e31f870508c99fc27d9e1c086c01fdf6eaf2cd651f641dcc894db2ce8` |
| `work/apply_candidate.py` | 5971 | `9a4f6f6ecb472424207065dc90d90bf85f02f98edb53777191a98fd8d5f8b3f7` |
| `work/privacy.diff` | 4206 | `60da3d3f3304d9b37d9fba89c2be4916e1261394a614138fcb2cc51cebdb3a6b` |
| `work/make_mutants.py` | 4294 | `8400cbe04776d9c39130f21fe9e19e370874e75550b87c09facaafe4ab2e2fd1` |
| `work/mutants/mutants.json` | 2163 | `40a37c09a367b24f3122cb5d6f691bf7242035b9a477b331ac93a6ee1ba82960` |
| `work/run_tests.py` | 5285 | `f323d29b23da5852c5723d6ffcf14e5825d158a97524accd5925e1eb9e2ad9c2` |
| `work/run_heavy.py` | 3030 | `90fb50b99c0df1332ff67ce682f8f22d8d90a87eb847518598b4f1dfa05474a5` |
| `work/run_static.py` | 1971 | `e39c05b3ce69212132e2035f8c8ade67b5fb4288f9411992691a1659cecde72b` |
| `runs/heavy-summary.json` | 57963 | `5c8b1e4dd2b5312a6b9fa2e77a6f9e8957e31fca7a9d481a844bbfecc3b66471` |
| `runs/heavy-v1/heavy-summary.json` | 58159 | `fca2edc7e57bb98e47db45c64d625af093e29fe2fa04d413002c0c49b8a8b58c` |
| `work/doc_s9.md` | 6834 | `49439a3b9736d2b07135ca89310026214a2adf494366d3734faa0f61650036e8` |
| `p9/takeover-notes.md` | 3455 | `dda65c1f808863b35883b314ecc341a4f5bb224b23fa8df48d565726af8ce435` |
| `work/make_report.py` | 10184 | `5e0694dee5c1efe6140cddf170d791eef23e6a9647312dfd5af8fa6aeceeba9e` |
