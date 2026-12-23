# GS-P01a r2 대응표 — root 비작성자 검토 R1과 판정 R2에 대한 응답

- **작성:** rcy-claude-p9(w5:p9, root 배정 r30). 자기 최종 승인은 0이다.
- **입력:**
  - root 검토 `../review-root-r1/report.md`(`38cc4cee…`, CHANGES_REQUESTED S2 1 / S3 3)
  - root 판정 `../decisions-r2.json`(GS-P01a-DECISIONS-R2, 2026-12-23T02:46:46Z)
  - 검토 변형 `../review-root-r1/work/variants/test_rv869_refresh.py`(`121c1c2c…`)
- **r1 대비 바뀐 파일**(제품 `privacy.py`와 신규 모듈은 r1과 bytes가 같다).

  | 파일 | r1 | r2 |
  | --- | --- | --- |
  | `tests/ui/test_secret_lifetime_ui.py` | `29e3282c…` | `89007a69…`(node 하나 추가) |
  | `docs/testing/gs-p01a-consent-status-cases.md` | `d147db49…` | 최종 hash는 report.md |

## 1. 발견별 대응

| ID | 판정 | 대응 | 위치 | 근거 |
| --- | --- | --- | --- | --- |
| GPA-R1-01(S2) | (a) 869 node 유지 + refresh driver node 하나 추가, 목적 문장 수정 | 새 node `test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view`를 869 시험 바로 뒤에 더했다(아래 1.1). 869 node는 그대로다. 사례 문서 §1 범위와 §9의 "목적 유지" 문장을 판별력 손실과 보완으로 고쳤다 | `tests/ui/test_secret_lifetime_ui.py` 새 함수, 사례 문서 §1·§9 | 검출 실행(아래 1.2) |
| GPA-R1-02(S3) | 오류 우선을 C-G2 명시 예외로(문서 지금, 계약 다음 판), 제품 변경 없음 | C-G2의 명시 예외 문단을 더했다. pending 중 같은 문맥 오류가 있으면 view 응답 뒤 status는 그 오류 code이고, C-G3 같은 문맥 유지와 같은 규칙이며, 권한 영향은 0이다 | 사례 문서 §2.1 표 아래 "C-G2의 명시 예외" 문단(계약 문구 그대로인 표 안에는 넣지 않음) | 후보 `privacy.py:1570` `self._status_errors.get(kind) or status`(BASE와 같음) |
| GPA-R1-03(S3) | 공개 전 사례 문서 수정 | ① 머리말 상태를 r2로 바꾸고 E = Ω = 276(§4.1 E 열 포함). ② 입력 hash 4개 정정: contract `cc36dc48…`, cases `4df90e70…`, privacy.diff `60da3d3f…`, takeover-notes `dda65c1f…`. 검토 R1·판정 R2를 입력에 더했다. ③ §7 helper를 실제 import(`settle_privacy`·`spin_privacy`)로 고쳤다. ④ 머리말 변경 파일 목록에 `test_secret_lifetime_ui.py`를 넣었다 | 사례 문서 머리말·입력 표·§4.1·§7 | 각 파일을 다시 hash했다. 신규 모듈 27행 import |
| GPA-R1-04(S3) | GD-23 A 부수 결과에 reset_clock 추가, 행 추가 없음 | 버려진 `reset_clock` commit 결과 때문에 생략되는 두 가지(balance 재설정 표시, 모든 kind의 view 재요청)와 영향(다른 kind의 이전 표시 잔류, 권한 영향 0)을 적었다 | 사례 문서 §6.2 "GD-23 A의 부수 결과" | 후보 `privacy.py:1631-1635` |
| RM-5(관찰) | §10.1 (3)에 suite 수준 검출 한 줄 | RM-5는 신규 모듈에서 살아남는다. 관련 모듈 6개에서 55 KILLED, 즉 C-G5 검출은 suite 수준이라는 것을 적었다 | 사례 문서 §10.1 (3) | 검토 R1 관찰 |

### 1.1 새 node

- **준비:** 869 시험과 같다(`_configure` → settle → summary를 `.tmp-` journal로 CHECKING → scope retry 정지 → backend capacity 32 점유).
- **구동:** 범위 변경 대신 `panel._action("stt", "refresh")`(같은 intent 재요청)이다. 그래서 낡은 캐시 view가 남는다(`_views["stt"] is previous_view`, `_desired_views == _sent_views`).
- **단언:**
  - `settle_privacy(panel, timeout=0.03)`이 돌아오면 안 된다. 고정 메시지는 `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW`다.
  - capacity를 풀고 settle한 뒤에는 view가 새것이고 `sent == desired`다.
- **검토 변형과의 관계:** 구동 세 줄은 `test_rv869_refresh.py`와 같다. 메시지만 node를 구별하도록 바꿨다.

### 1.2 검출 실행(LF, 각 1회, `runs/h-*`)

| 제품 | helper | 869 node | 새 node |
| --- | --- | --- | --- |
| BASE판(ddbb909 `privacy.py` `186e3cf7…`) | 정상 | FAIL(채택 줄 C-G4 단언, 예상대로) | **PASS** |
| BASE판 | attempt1 | FAIL(채택 줄) | **FAIL `…REFRESHED_STALE_VIEW`** |
| BASE판 | attempt1b | FAIL(채택 줄) | **FAIL `…REFRESHED_STALE_VIEW`** |
| 후보판(`ba778379…`) | 정상 | PASS | **PASS** |
| 후보판 | attempt1 | FAIL(bounded fixture gate timeout) | **FAIL `…REFRESHED_STALE_VIEW`** |
| 후보판 | attempt1b | **PASS(놓침, 검토 R1 재현)** | **FAIL `…REFRESHED_STALE_VIEW`** |

- **결함 helper 변형:** `work/make_helper_variants.py`가 r2 시험 파일에서 만든다.
  - attempt1: `build/priv-flaky-01/candidate-attempt1.py`(`70601593…`)의 helper. 변형 파일 `75bee1cc…`
  - attempt1b: attempt1 + 첫 대기 전 명시 retry. 검토자 `make_variants_b.py`와 같은 유도이고, helper 부분은 검토자 변형과 bytes가 같음을 확인했다. 변형 파일 `f02aff60…`
- **결정성:** 후보판에서 새 node를 정상 helper로 5회 돌려 5 PASS였다. attempt1b로 5회 돌려 5 FAIL이었고, 모두 같은 고정 단언이었다(`runs/rep-*`).

## 2. 판정 밖에서 한 것

- **관련 모듈 다시 실행**(후보판, 새 node 포함):
  - 관련 12모듈: LF·CRLF 각 2518/2518(`runs/g-related-*`)
  - 신규 모듈: LF·CRLF 각 277/277(`runs/g-new-*`)
  - 정적 3종(3 files): PASS(`runs/static-lf`)
- **자기 발견: 관련 모듈 목록 누락.**
  - PrivacyPanel을 쓰는 시험 모듈을 다시 세니 14개였다. r1의 12모듈 목록에서 `tests/ui/test_local_server_notice_ui.py`가 빠져 있었다(`test_basis_a11y_ui.py`는 HEAVY로 따로 돌림).
  - r2에서 LF·CRLF 각 72/72 PASS를 확인했다(`runs/g-notice-*`). 사례 문서 §9에 목록 정정으로 적었다.
- **tree 기준:** 실행기는 r1과 같이 `4d7b297` archive로 tree를 만든다. 현재 main `ddbb909`와 다른 파일 3개는 모두 돌린 모듈 밖이다(사례 문서 §9).
- **HEAVY:** 다시 돌리지 않았다. 제품 `privacy.py`와 신규 모듈이 r1과 bytes가 같으므로 r1 HEAVY v2 결과(변이 10/10 KILLED, a11y 1254 LF·CRLF 0 FAIL)가 그대로 유효하다. helper 변형 실행 6회(각 2 node)는 가벼운 실행으로 돌렸다.

## 3. 남은 것

- **계약 다음 판:** C-G2 명시 예외(GPA-R1-02), X4 문구(root 판정 ④, r1).
- **root 재확인:** 비작성자가 한다(decisions-r2 "author": p9 r2, then root recheck).
