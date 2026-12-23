# GS-P07-FU 파생 임시 폴더 sweep의 항목별 점검 오류 격리 검토

GS-P07의 sweep은 고아 임시 폴더를 지울 때 삭제 실패만 항목별로 기록했다. 그 앞의 항목 점검(`is_dir`, 링크, 활성 집합)은 항목별 처리 밖에 있어서, 점검 하나가 오류를 내면 sweep 전체가 멈추고 생산이 목록 수준 실패를 기록했다. 이 후속 단위는 세 점검과 삭제를 모두 항목별 `try` 안으로 옮겨, 한 항목의 오류는 그 항목에만 기록되고 나머지 항목은 계속 정리되며 생산은 이어지게 한다. 원본 녹음과 녹음 경로는 바뀌지 않는다.

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 출발점: GS-P07 구현 재확인(rcy-claude-p8 R2)의 관찰 O-1~O-3(sweep 항목 점검 오류가 항목별 처리 밖, 변이 MG-20 제목, 사례 문서 X-11 지정)을 판정 r6로 이 단위에 넘겼다.
- 구현 작성자는 rcy-claude-p9이다(r1: O-1~O-3, 행 S-09와 변이 MG-22·MG-23; r2: 행 S-09b).
- 구현 검토 R1: rcy-claude-pb(GS-P07 계약 작성자)가 r1을 검토했다. CHANGES_REQUESTED, S3 1건(PB-FU-01: S-09가 링크 점검에만 오류를 넣어, `is_dir` 점검만 되돌린 검토 변이 PB-F1이 산다)이다.
- 판정 r7: 한 항목의 `is_dir`에서 오류를 내는 행 S-09b를 더하고 PB-F1이 그 행에서 죽어야 한다.
- 구현 재확인 R2: pB가 다른 검토를 맡고 있어 root가 띄운 하위 검토자가 pB를 대신해 r2를 재확인했다. ACCEPTABLE이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행: BASE `2237acb`에서 S-09b FAIL, 후보 새 2모듈 LF·CRLF 89/89다. 검토 변이 PB-F1은 지정 행 S-09b에서 죽고, MG-20·MG-21·MG-22는 각자의 지정 행(S-08·S-07·S-09)과 S-09b에서 죽는다(MG-20은 S-09에서도). 재확인자는 `2237acb`에 r2 후보를 덮어쓴 사본에서 새 2모듈 89 passed(`-W error::ResourceWarning`)와 PB-F1의 S-09b 실패를 재현했다. 이 commit의 CI가 정확 tree를 다시 돌린다.
- `derived.py`는 r1과 r2가 같다. integration 시험은 BASE와 같아 이 commit에 없다. 사례 문서 첫 줄의 상태는 작성자가 재확인 전에 쓴 그대로다.

- 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/gs-p07-fu/review-pb-r1/report.md` SHA256 `39abd87724a1e8af98c9f213ac4ac327b310aa257874bf16df987cfd5ad96537`.
- 구현 재확인 R2(root 하위 검토자, pB 대행, r2 대상, ACCEPTABLE): `build/gs-p07-fu/review-root-r2/report.md` SHA256 `b0727b64a7eb7a56aceb6d8d628716e9fd426850d4dc6db6ca6bd7539797650b`.
- 작성자 증거와 판정: `build/gs-p07-fu/report.md` `bd78d6e771bf0184e78cf5fe0a045074415f4b5942051f75ec7794827ea3cb98`, `build/gs-p07-fu/r2/report.md` `43cee845e254755c2d5e9b61e0972e16d2529f3d44dd1ce42ec860cd747c62fd`, `build/gs-p07-contract/decisions-r6.json` `ebb8491152cdcf18be26cf4f5b8e22b9a12bcde9c1a004b9d4b80613dfa44963`, `build/gs-p07-contract/decisions-r7.json` `1d10dbf6b9748f86b8ff5f65d11c6dcda1a979f15526564fe7b7bdbc0efe0eb9`, `build/gs-p07/impl/review-p8-r2/report.md` `23395cc39ffd9b46738109175d6bb261bd0ab966972add373d1c3eb90d5a031c`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/storage/derived.py `3b5a3e9b948fa83b831a2c2edf54d906feceaa66f0b881d7276423c96a342d36`
  - tests/unit/test_gsp07_derived_catalog.py `3f2bc846c1a635fd1311d1528ada859b82d3d8d29dac77515312b8989e048a5b`
  - docs/testing/gs07-derived-artifact-cases.md `48c66165634232b0bc49707149d32d1c260befdeb217772e4b57373345a59c1b`

## 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — GS-P07-FU 비작성자 검토 R1(rcy-claude-pb, GS-P07 계약 작성자, root 배정 r154) / OPEN S0 0 · S1 0 · S2 0 · S3 1. 코드는 세 항목 점검(`is_dir`·`_is_link`·`_is_active`)과 제거를 모두 항목별 `try` 안으로 옮겼고, S-09는 BASE FAIL·후보 PASS(LF·CRLF)다. MG-20·22·23도 지정 행에서 죽는다. 다만 S-09는 링크 점검 하나에만 오류를 주입한다. 디렉터리 점검만 `try` 밖으로 되돌린 부분 변이 PB-F1이 새 두 모듈 88 node를 모두 통과해 살아남는다(PB-FU-01). 녹음 경로·원본 무영향은 확인했다. 검토자 판정이며 최종 승인 아님

# GS-P07-FU 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r154. 작성자 p9. 검토자 pB(구현 작성자 아님, GS-P07 계약 작성자) |
| 대상 | `build/gs-p07-fu/report.md` `bd78d6e771bf0184`(REVIEW_READY 가벼운 게이트) |
| 근거 | 판정 `build/gs-p07-contract/decisions-r6.json`, p8 R2 `build/gs-p07/impl/review-p8-r2/report.md` §3 O-1~O-3 |
| BASE | GS-P07 r2 후보 `2237acb` |
| 후보 | `derived.py` LF `3b5a3e9b…`(+5/−5), unit 시험 `bb9cb2ea…`(+33), 사례 문서 `888f3505…`, integration 시험은 그대로. `candidate.diff`를 BASE 원본에 적용하면 네 파일 모두 후보와 bytes가 같다(확인) |
| 변이 파일 | `mutants/MG-20.py` `d5579f7d`, `MG-22.py` `09d29b12`, `MG-23.py` `99c97150`(index.json과 같음). MG-22는 BASE `derived.py`와 bytes가 같다. 곧 r2 구조로의 정확한 되돌림이다 |

## 1. 지정 항목

### 1.1 sweep의 링크·디렉터리 점검이 항목별 `try` 안인가, 점검 오류 하나가 sweep 전체를 멈추지 않는가 — **코드 성립, 시험은 링크 점검만 고정(PB-FU-01)**

- **코드(후보 `derived.py:549-566`):** `is_dir()`, `_is_link`, `_is_active`, `_remove_tree`가 한 항목별 `try` 안에 있다. `except (OSError, ValidationError)`가 그 항목 이름으로 `failed`에 남기고 다음 항목으로 간다.
- **점검이 낼 수 있는 예외:**
  - `Path.is_dir()`: 이 PC의 Python 3.13.1 원문은 `_ignore_error`(ENOENT 등) 밖의 `OSError`를 다시 올린다(확인. p8 O-1과 같음).
  - `_is_link` → `check_path`: `lstat`의 `FileNotFoundError`는 건너뛰고, 링크·특수 파일은 `ValidationError`, 그 밖은 `OSError`다.
  - `_is_active`: 메모리 집합만 읽어 I/O 예외가 없다.
  - 그래서 `(OSError, ValidationError)`가 점검 예외를 모두 덮는다.
- **S-09(실행):**

  | tree | 결과 |
  |---|---|
  | BASE(`2237acb` + 후보 시험) | S-09 FAIL: `(('', 'PermissionError'),) != (('.staging-audio-fedcba…', 'PermissionError'),)`. X-11은 PASS |
  | 후보 LF / CRLF | S-09·X-11 2/2 / 2/2 |

  - 거부 고아(`HEX_B`)는 정렬상 넷 가운데 셋째다. 뒤의 `.staging-speaker-…`도 `removed`여야 하므로, "실패 뒤 다음 항목으로 넘어감"을 본다.
- **빈틈:** S-09는 `_is_link`에만 주입한다. PB-FU-01(§2)

### 1.2 MG-20 제목 — **닫힘**

- `mutants/index.json` MG-20: "a removal OSError aborts the rest of the sweep (recorded as a listing failure)". p8 O-2가 짚은 실제 효과 둘(목록 수준 `("", 클래스)` 기록, 남은 정리 멈춤)이 제목에 있다. 사례 문서 A-17도 같다.
- 실행: MG-20 → S-08, S-09 실패(unit 65 node 가운데 2). FU 뒤에는 점검 오류도 같은 `except`로 가므로 S-09가 잡는 것이 맞다.

### 1.3 X-11 지정 행과 MG-23 — **닫힘**

- 사례 문서 §2 끝 "지정 행(FU, A-18)", A-9 단서, A-18, §4 변이 표 MG-23 → X-11이 서로 맞는다.
- **MG-23:** `begin`의 sweep 실패 처리를 `ValidationError`로 좁힌다. 실행: X-11 하나만 실패(65 가운데 1). p8 RV-BEGIN-NOCATCH와 같은 결과이고, O-3이 요구한 "이 성질의 지정 행 + 변이"다.

### 1.4 녹음 경로·원본 무영향 — **성립**

- FU diff는 `derived.py`의 sweep 루프 들여쓰기(+5/−5), unit 시험 한 함수, 사례 문서뿐이다. 녹음·capture·chunk 코드는 0이다.
- sweep 대상은 `sessions/<sid>/derived/`의 임시 이름 디렉터리뿐이다. 대상 판정은 그대로이고, 예외 경로만 바뀌었다.
- S-09는 sealed §5 공통 단언 `_media`(chunk `audio.pcm` sha256 + `library.chunks`)를 전후로 비교한다. `begin`은 lease가 있을 때만 sweep하고, 녹음 경로는 `begin`을 부르지 않는다.

## 2. 발견

### PB-FU-01 (S3) — S-09가 링크 점검 하나만 고정해, 디렉터리 점검을 `try` 밖으로 되돌리는 부분 회귀가 산다

- **사실:**
  - FU의 목적(p8 O-1, root 확인 항목)은 "링크·디렉터리 점검의 오류가 그 항목에만 남는 것"이다.
  - S-09는 `d._is_link`에만 `PermissionError`를 넣는다. 지정 변이 MG-22는 세 점검을 한꺼번에 되돌리므로, 둘 가운데 어느 점검이 시험에 묶였는지 가르지 못한다.
  - 실제 순서에서는 `is_dir()`이 먼저다. 그 항목의 속성을 읽을 수 없으면 대개 `is_dir()`에서 먼저 오류가 난다[추론].
- **검토자 변이 PB-F1:** `if not path.is_dir(): continue`만 `try` 앞으로 되돌린다(`tools/pb-f1.json`). `_is_link`·`_is_active`·제거는 `try` 안 그대로다.
  - unit 65 node: **65 passed(생존)**
  - integration 23 node: **23 passed(생존)**
- **고칠 수 있음(probe):** S-09와 같은 fixture에서 `Path.is_dir`이 거부 고아 이름에만 `PermissionError`를 내게 했다(`tools/probe_isdir.py`, scratch에서만 돌림).

  | tree | 결과 |
  |---|---|
  | 후보 | PASS |
  | PB-F1 | FAIL(`('', 'PermissionError')`) |
  | BASE | FAIL(같은 메시지) |

- **고칠 것:** S-09에 디렉터리 점검 주입을 하위 경우로 더한다(매개변수 `_is_link` / `Path.is_dir`, 또는 같은 함수 안 둘째 단계).
  - 변이 표에 PB-F1 꼴의 변이("디렉터리 점검만 `try` 밖")를 더하고 S-09를 지정 행으로 한다.
  - 행 수는 그대로 두고 S-09의 하위 단언으로 넣을 수 있다. 사례 문서 A-16에 한 줄을 더한다.

## 3. 관찰(차단 아님)

- **O-1(보고서 문장, 저장소 문서 밖):** 보고서 §1 "부수 효과"는 사실과 다르다. 그 문장은 "목록과 점검 사이에 항목이 사라지면 `_is_link`의 `FileNotFoundError` … r2에서는 sweep 전체가 `("", "FileNotFoundError")`로 끝났다"고 적는다.
  - `check_path`는 `lstat`의 `FileNotFoundError`를 건너뛰고(`_safe.py:122-125`), `remove_tree`는 없는 경로에서 그냥 돌아간다(`_safe.py:220-223`).
  - probe(`tools/probe_vanish.py`)로 항목을 `is_dir` 뒤·`_is_link` 앞에서 지웠다. BASE와 후보 **둘 다** 그 항목을 `removed`로 세고 `failed == ()`였다. 이 경우의 동작 변화는 없다.
  - 사례 문서에는 이 문장이 없으므로 보고서만 고치면 된다.
- **O-2:** `sweep` docstring은 아직 "A removal that fails (a lock, a link inside) is recorded …"다. FU 뒤로는 항목 점검의 실패도 같이 기록된다. `try` 줄 주석과 사례 문서 §1은 맞게 고쳤으니, docstring에도 "or an entry check" 정도를 더하면 된다.
- **O-3:** FU 뒤 `begin`의 `except (OSError, ValidationError)` 가운데 `ValidationError` 쪽은 닿을 경로가 사실상 없다. sweep은 항목 수준 `ValidationError`를 안에서 잡고, 목록 수준(`derived.is_dir()`·`iterdir()`)은 `OSError`만 낸다. 방어 코드로 두는 것은 괜찮다. 다만 "`OSError`로만 좁히는" 변이는 등가다.
- **O-4:** Windows에서 ACL 거부가 실제로 점검 단계 오류로 드러나는 빈도는 낮을 것으로 본다. CPython `os.stat`은 접근 거부 때 부모 디렉터리 항목으로 속성을 읽는 대체 경로가 있다[추론, 확인 안 함]. 그래서 S-09와 위 probe는 seam 주입이다. p8의 "드물다"와 같은 판단이고, 이 FU는 견고성 변경으로 받아들일 만하다.

## 4. 실행(이 PC, `git archive 2237acb` + overlay, import 출처 단언, L34 매번 확인)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| BASE S-09·X-11 | 1 failed(S-09) / 1 passed | `new-base` |
| 후보 S-09·X-11 LF / CRLF | 2 passed / 2 passed | `new-cand-lf`, `new-cand-crlf` |
| MG-20 × unit 65 | 2 failed: S-08, S-09 | `mut-mg_20` |
| MG-22 × unit 65 | 1 failed: S-09 | `mut-mg_22` |
| MG-23 × unit 65 | 1 failed: X-11 | `mut-mg_23` |
| PB-F1 × unit 65 / integration 23 | 65 passed / 23 passed(생존) | `mut-pbf1`, `mut-pbf1-int` |
| `is_dir` 주입 probe: 후보 / PB-F1 / BASE | pass / fail / fail | `probe-isdir-*` |
| 사라진 항목 probe: 후보 / BASE | 둘 다 pass(`removed`, `failed == ()`) | `probe-vanish-*` |
| ruff check·format(`derived.py`, unit 시험) | 통과 | `ruff.txt` |

- **L34:** 실행마다 RAM ≥ 10.2 GB, 커밋 ≥ 5.8 GB였다. pytest는 한 번에 하나씩 돌렸고, 각 실행은 10초 이하였다.
- **다시 돌리지 않은 것:** 관련 10모듈(작성자 683/683), mypy(작성자 102파일 통과), 작성자 변이 MG-2·3·4·15·21(FU 루프 패턴 갱신분)
- **도구(`tools/`):** `build.py` `ccc155c1`, `run.sh` `f9cbb037`, `pb-f1.json` `a8db12a8`, `probe_isdir.py` `03345b8c`, `probe_vanish.py` `e75a3d22`

## 5. 미검증

- GS-P07 공개 HEAD 위 재대조
- 실제 ACL 거부 폴더로 점검 오류를 내는 실장비 재현(O-4)
- 전체 suite·coverage(L35 기간, 정확 commit CI)

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/gs-p07-fu/review-pb-r1/`과 scratchpad(끝나고 지움)뿐이다. probe 시험 파일은 scratch tree에만 넣었다.

## 구현 재확인 R2(root 하위 검토자, pB 대행, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — GS-P07-FU r2 비작성자 재확인(pB 대행, root 배정).
- `derived.py`는 r1과 bytes가 같다. r1 대비 시험 변경은 unit 파일 하나에 S-09b 함수 하나를 삽입한 것뿐이다(+36/−0, 기존 단언 약화 없음).
- S-09b의 기대값은 시험이 만든 고아 이름 literal과 거부 이름 literal이다. 제품 출력을 다시 읽어 기대로 쓰지 않는다.
- scratch 사본(`2237acb` + r2 overlay, import 출처가 사본 안임을 단언)에서 새 2모듈을 한 프로세스로 돌렸다. `-W error::ResourceWarning`에서 89 passed다.
- PB-F1을 적용하면 S-09b가 지정 단언(`failed`)에서 실패한다. 녹음 경로와 원본은 영향이 없다. PB-FU-01은 닫혔다.
검토자 판정이며 최종 승인이 아니다.

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 그대로 저장했다. 도구는 같은 폴더 `tools/b_run.py`다.

# GS-P07-FU r2 재확인(root 배정, pB 대행)

## 0. 입력

| 항목 | 내용 | 확인 |
| --- | --- | --- |
| pB R1 | `build/gs-p07-fu/review-pb-r1/report.md` `39abd87724a1e8af…`(CHANGES_REQUESTED S3 1, PB-FU-01) | 해시 같음 |
| 판정 | `build/gs-p07-contract/decisions-r7.json` `1d10dbf6b9748f86…`(S-09b, PB-F1 죽음 필수, `_is_active` 행 선택) | 해시 같음 |
| r2 보고 | `build/gs-p07-fu/r2/report.md` `43cee845e254755c…`(작성 p9) | 해시 같음 |
| PB-F1 정의 | `review-pb-r1/tools/pb-f1.json` `a8db12a8…` | pB R1 기록과 같음 |
| BASE | `2237acb`(= 지금 main HEAD) | rev-parse로 확인 |
| r1 후보 | `build/gs-p07-fu/candidate/`(r1 보고 `bd78d6e7…`) | |

## 1. 확인 항목

### 1.1 `derived.py` r2 == r1 bytes — 성립

- r1·r2 모두 sha256 `3b5a3e9b948fa83b…`(blob `c009cdd14f`)이고, `cmp`로도 같다.
- BASE 대비 차이는 sweep 루프 +5/−5 그대로다. pB R1 §1.4에서 확인한 범위와 같다.
- CR은 0개다.
- integration 시험 `8d6107fb…`(blob `0314418707`)는 r1·BASE와 같다.

### 1.2 r1 대비 시험 diff는 S-09b만 더한다 — 성립

- `git diff --no-index`(r1 → r2 unit 시험): hunk 하나다.
  - 삽입 위치는 `:735` 뒤, S-09와 R 구획 사이다.
  - +36/−0이고, `test_GS07_S_09b_an_is_dir_error_is_recorded_for_that_entry` 한 함수다.
- 삭제나 변경된 줄이 0이므로 기존 단언의 약화는 없다.
- 새 sha256은 `3f2bc846…`(blob `e63786772f`)이고, r2 보고와 같다. CR은 0개다.
- 사례 문서 diff(+21/−6)는 다음과 같다. 시험·제품과 맞는다.
  - 상태·작성·근거·BASE 줄 갱신
  - §2 행 수 50 → 51(unit 27 → 28, S 6+2+1 → 6+2+2)
  - A-16에 S-09b·PB-F1·`_is_active` 이유 추가
  - §4 FU r2 결과 표와 변이 표 PB-F1 행 추가

### 1.3 S-09b의 oracle이 독립이다 — 성립

**주입**
- `Path.is_dir`를 바꾼다. `self.name == ".staging-audio-" + HEX_B`일 때만 `PermissionError`를 내고, 그 밖에는 원래 함수를 부른다.

**기대값의 출처**
- 고아 4개의 이름은 fixture `_orphans`가 직접 만들고 literal로 돌려준다.
  - `HEX_A`, `HEX_B`, `HEX_C`, `'9'*32` 모두 `:28-30`의 literal이다.
- `refused`도 literal이다.
- `failed` 기대 `((refused, "PermissionError"),)`와 `removed` 기대 `orphans - {refused}`는 모두 시험이 계산한 값이다. 제품 반환값에서 기대를 만들지 않는다.

**단언별로 보는 것**
- `asked == [refused]`: 주입이 실제로 sweep의 디렉터리 점검에 닿았고, 그 이름에 한 번만 불렸다. "주입이 닿지 않아 공허하게 통과"하는 경우를 막는다.
- `_staging_names(derived)`: 제품이 아니라 `iterdir()`로 디스크를 직접 읽어 `{refused, 새 생산 임시}`만 남았음을 본다.
- 계속 진행 확인: 정렬 순서는 `…audio-0123…`, `…audio-9999…`, `…audio-fedc…`(거부), `…speaker-0011…`이다.
  - 거부 항목은 넷 가운데 셋째이고, sweep은 `sorted(...)`로 돈다.
  - 그래서 `removed`의 집합 비교만으로도 "실패 뒤 다음 항목으로 넘어감"(넷째 `speaker` 제거)이 묶인다.
- 생산 계속: `publish()` 성공을 본다.
- 원인 제거 뒤 다음 sweep: `((refused,), ())`를 본다.
- 녹음 독립: `_media`로 chunk `audio.pcm`의 sha256과 `library.chunks`를 전후 비교한다.

**정리**
- monkeypatch가 teardown에서 `Path.is_dir`를 되돌리므로, 실패하더라도 다른 시험으로 새지 않는다.

### 1.4 녹음 경로·원본 무영향 — 성립

- 제품 변경은 r1과 같다(sweep 루프의 예외 경로만 바뀜). r2는 제품을 바꾸지 않았다.
- sweep 대상은 `sessions/<sid>/derived/`의 임시 이름 디렉터리뿐이고, 판정 로직은 그대로다.
- S-09b는 `_media` 전후 비교로 원본 chunk bytes와 catalog가 그대로임을 단언한다. 이 단언은 scratch 실행에서도 통과했다.
- 녹음 경로는 `begin`을 부르지 않는다(pB R1 §1.4와 같음).

## 2. 가벼운 재현(이 PC)

- **자원(L34·L35):**
  - 시작 전 RAM 11.13 GB, 커밋 7.12 GB
  - PB-F1 실행 전 RAM 11.05 GB, 커밋 6.94 GB
  - 둘 다 기준(RAM ≥ 6 GB, 커밋 ≥ 2 GB)을 넘었다.
- **사본:**
  - `git -c core.autocrlf=false archive 2237acb | tar -x`로 scratchpad에 풀었다.
  - r2 후보 4파일(`derived.py`, unit·integration 시험, 사례 문서)을 덮어썼다.
  - overlay blob은 `c009cdd14f` / `e63786772f` / `0314418707`로, r2 보고와 같다.
- **실행 방법:**
  - `.venv/Scripts/python.exe -I tools/b_run.py`로 `pytest.main` 한 번을 돌렸다.
  - 옵션: `-c <사본>/pyproject.toml --rootdir <사본> -p no:cacheprovider --basetemp <scratch> -W error::ResourceWarning`
  - TEMP·TMP는 scratch로 돌렸다.
  - 같은 프로세스에서 끝난 뒤 `recoryn.__file__`과 `recoryn.storage.derived.__file__`가 사본 `src` 안인지 단언했다.

| 실행 | 결과 |
| --- | --- |
| 후보 LF, `tests/unit/test_gsp07_derived_catalog.py` + `tests/integration/test_gsp07_derived_failures.py`(한 프로세스) | 89 passed(16.0초), 두 import 출처 모두 사본 안 |
| PB-F1 적용(`pb-f1.json` 치환이 정확히 1회. 결과가 `r2/mutants/PB-F1.py` `dad505a7…`와 bytes가 같음) 후 S-09b만 | 1 failed(0.62초) |

- **PB-F1 실패 위치:** `:762` `assert production.sweep.failed == ((refused, "PermissionError"),)`이다.
  - 실제 값은 `(('', 'PermissionError'),)`이었다. 곧 is_dir 오류가 sweep 밖으로 나가 `begin`이 목록 수준 실패로 기록했다.
  - 바로 앞의 `asked == [refused]`는 통과했다. 그래서 주입이 닿은 상태에서 지정 단언이 변이를 잡았음이 확인된다.
- **작성자 기록 대조(`r2/runs/`):**
  - `s09b-base`: BASE `derived.py` = MG-22 `09d29b12…`에서 1 failed
  - `mod2-lf` / `mod2-crlf`: 89 / 89 passed
  - `mut-PB-F1`: 1 failed / 88 passed, 실패는 S-09b
  - 모두 r2 보고와 같다.
- 사본은 실행 뒤 지웠다. 저장소 `git status --short`는 시작 때와 같다(기존 untracked 4개뿐).

## 3. 발견

없음. PB-FU-01(S3)은 닫혔다.

## 4. 관찰(차단 아님)

- **O-1:** pB R1 O-2(`sweep` docstring이 "A removal that fails …"만 말함)는 그대로다. r2가 `derived.py`를 건드리지 않았기 때문이다. 판정 r7의 요구가 아니므로 다음에 `derived.py`를 바꿀 때 "or an entry check"를 더하면 된다.
- **O-2:** `_is_active` 행을 두지 않은 판단(메모리 집합만 읽어 I/O 예외가 없음)에 동의한다. 판정 r7에서도 선택 항목이다. 나중에 `_is_active`가 파일 I/O를 하게 되면 그때 행을 더해야 한다.
- **O-3:** S-09b는 `Path.is_dir`를 클래스 전체에서 바꾸는 seam 주입이다. 실제 ACL 거부로 점검 오류를 내는 재현은 아니다(pB R1 O-4와 같은 한계).

## 5. 미검증

- CRLF 재실행(작성자 기록 `mod2-crlf` 89 passed만 대조)
- BASE에서 S-09b FAIL의 직접 재현. 작성자 기록만 대조했다. 논리상 PB-F1 실패와 같은 경로다
- MG-20·MG-21·MG-22 재실행(작성자 기록만 대조)
- 관련 10모듈·mypy(r1 결과를 그대로 씀. `derived.py` 불변)
- 공개 HEAD 위 재대조, 실제 ACL 거부 실장비 재현, 전체 suite·coverage(L35, 정확 commit CI)

## 6. 운영

- 하위 에이전트 0, Workflow 0, herdr 0, 네트워크 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 이 폴더의 `tools/b_run.py`(`932af807…`)와 scratchpad(사본·임시 폴더, 실행 뒤 지움)뿐이다. 보고서 .md 쓰기는 하네스가 거부해 root에 전문으로 넘겼다.
