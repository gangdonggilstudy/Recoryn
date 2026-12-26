# GF-14 검토 기록

- 단위: 활성 저장소 루트가 네트워크·원격 드라이브이거나 동기화 폴더(OneDrive·Dropbox 등)이거나 그 경로에 링크가 있으면 거부한다(설계 architecture-v1:124, C3 판정 r1 '경고 모드 없음'). 새 `app/storage_root.py`(판별), `_safe.py`(경로 걷기), CLI 모든 명령에서 lane code보다 먼저인 `STORAGE_ROOT_*` 거부, GUI 시작 거부, 사례·검증 계획 문서. 작성 rcy-claude-pa, 공개 root rcy-claude04.
- 주요 판정: C3 r1(범위), C3 r3(계약·경우의 수 r2 수락), GF-14 r1(S3-1~4·O-1·O-2·O-4), GF-14 r2(재확인 수락, gs11 문서는 공개 부모로 3-way, 줄 표 재확인).
- 시험: 봉인 + 추록 r2(`gf14-sync-root-cases.md` §8). HEAVY(작성자, 기준 `c71281ec` + r2 12파일): 변이 36 중 34 KILLED, GS08·GS17은 등가로 판정, 회귀 묶음 15파일 LF·CRLF 각 1878 passed.
- 부모: `c049ba0f`. `c71281ec`와 부모 사이 commit(9f751236, 93ea258b, 64af9192, 15ccbc20, 1269917e, 13d92aad, 3c9440a4, f9f99cf5, f2c5057e, c2059556, f73b4a8a, f8a73fdf, b3178bfd, c049ba0f) 가운데 이 경로를 바꾼 것은 `g04-unfinished-session-cases.md`, `gs11-deletion-history-scale-cases.md`, `library.py`, `main.py`이고, 3-way 병합(충돌 0)으로 합쳤다. gs11 문서는 FU-HISTORY의 §21.11을 지킨다(재확인 기록 R-1). 병합본은 HEAVY 기준 tree와 다르므로 이 정확 tree의 실행은 문서 검토자의 단일 모듈 실행과 이 commit의 CI가 처음이다.
- root 편집: `gs-p03b-cli-output-cases.md`의 '지금' `ui/main.py` 줄 표를 병합본 줄로 다시 맞췄다(판정 r2). `cli.py`는 사슬에서 바뀌지 않아 그 줄 표는 그대로다.
- 재확인 기록 R-2 정정(봉인 문서는 고치지 않음): `gf14-sync-root-cases.md` §8.7 마지막 문장 "포함 비교가 참인 폴더의 `.dropbox`는 루트의 구성요소라 사전 검사를 거친 뒤다"는 틀렸다. 일치한 폴더 자체가 루트의 구성요소라 검사를 거쳤고, 그 자식 `.dropbox`가 링크면 `exists`가 따라간다(같은 절 앞 문장이 맞다).
- 남는 기록: R-3(루트와 무관한 로컬 설정 폴더에도 `attributes`·`final_path` 조회, 약 0.45 ms), R-4(접근 거부로 lstat이 실패한 구성요소 아래 링크), R-5(GF-10과 `cli.py` `main()` 겹침, 3-way 충돌 0, 뒤 단위가 병합).
- 미검증: 실장비의 OneDrive·Dropbox·네트워크 드라이브 판별(사례 문서 §8.6 실장비 보충), 리디렉션된 `%APPDATA%`(§8.7).
- 근거:
  - `build/gf-14/decisions-r1.json` `fc116254fb9ceb9e`
  - `build/gf-14/decisions-r2.json` `04e48773e7640ac5`
  - `build/c3-gf/decisions-r1.json` `df22728c8235dd48`
  - `build/c3-gf/decisions-r3.json` `5bf640b13fb00825`
  - `build/c3-gf/review-p8-r2/report.md` `abe0160fc6c36df5`
  - `build/gf-14/impl/case-space-seal.txt` `1a844545d2f00aa0`
  - `build/gf-14/impl/r2/case-space-seal-r2.txt` `8fb0821c691a00f0`
  - `build/gf-14/impl/r2/report.md` `b1972480e497ad51`
  - `build/gf-14/impl/r2/heavy-hv1.md` `3c641905b424745e`
  - `build/gf-14/impl/r2/sha256.txt` `696e7aaf776974ed`
  - 공개 `docs/testing/g04-unfinished-session-cases.md` `4eee014207eea9f8` (병합)
  - 공개 `docs/testing/gf14-sync-root-cases.md` `684a254c12e220e6`
  - 공개 `docs/testing/gs-p03b-cli-output-cases.md` `6148558d3c90bc28` (root 편집: ui/main.py 줄 표)
  - 공개 `docs/testing/gs-p03c-cli-catch-all-cases.md` `5f2405b3f9d314aa`
  - 공개 `docs/testing/gs11-deletion-history-scale-cases.md` `1d0175ff74a63aaa` (병합)
  - 공개 `docs/validation-plan.md` `fdc6bf0882f3bb89`
  - 공개 `src/recoryn/app/storage_root.py` `c6d3db653d54cc04`
  - 공개 `src/recoryn/cli.py` `b59a383bcf72e9f4`
  - 공개 `src/recoryn/storage/_safe.py` `f9e9958a6d82b609`
  - 공개 `src/recoryn/storage/library.py` `a622110ddfd6ea77` (병합)
  - 공개 `src/recoryn/ui/main.py` `97b4b8c565d1230f` (병합)
  - 공개 `tests/unit/test_gf14_sync_root.py` `9aefe3432b5efe11`

## 구현 r1 코드 검토(CHANGES_REQUESTED S3 4, root 하위 검토자, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 4

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§2 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(build_tree, run_pytest, mutate, texts, cli_codes), `mutants/`(RV 3), `runs/*.xml`이다. root 판정은 `build/gf-14/decisions-r1.json`이다.

# GF-14 비작성자 검토 r1(D06, 작성 rcy-claude-pa, 최종 승인 아님)

## 0. 입력

- 계약 r3 `gf14-contract-draft.md` `1559423470ac990d`, `gf14-case-space-draft.md` `ca1345dcf6aea2d6`, `c3-gf/r3/report.md` `aef30635`. 구현 `build/gf-14/impl/report.md` `9316a27b`(`sha256.txt` 일치), 봉인 `1a844545`(문서 `2c4af6c6`, 11:45:37Z), 추록 `b229cbd6`, diff `d8395511`, 변이 25. 기준 main `204a880f`, 사슬 `204a880f..c71281ec`.

## 1. 계약 r3 — ACCEPTABLE(S3 0)

- p8 r2 관찰 O-4~O-8 반영 맞음, r2 대비 다른 변경 0. 관찰: OC-1 초안 참조 잔재(r2 가리킴, 선택), OC-2 SE-04 성질은 r2부터 첫 출현 기준으로 거짓이었고 구현 추록 AD-1이 순서 단언으로 바로잡음(타당).

## 2. 구현 확인

- 봉인이 코드보다 먼저(봉인 20:45:37 KST, 제품 20:52, 시험 20:58), 봉인 앞 20,304 B 해시 `2c4af6c6`, 꼬리는 추록과 같음.
- UNC·드라이브 거부 동작이 BASE와 같다(`root_path`의 `GetDriveTypeW` 블록 이동뿐, `active_store_root`는 reason만 나뉨, 예외는 하위 타입 `StorageRootRejected(ValidationError)`라 기존 `pytest.raises(ValidationError)` 통과). 동기화 판별이 `check_path`보다 앞(계약 SR-06, 의도된 변경).
- 곁 효과 0: `Library.__init__` 첫 문장에서 거부, 판별 출처는 모두 읽기(env, winreg KEY_READ, info.json 둘 rb, exists·lstat, CreateFileW FILE_READ_ATTRIBUTES, CfGetSyncRootInfoByPath).
- 양성 증거로만 거부(K1 S_OK만, K2 다섯 비트, 읽기 실패는 증거 없음, K3 설정 폴더 + OneDrive.exe, K4 64 KiB·strict JSON·RecursionError 처리·`path`와 `.dropbox`). 루트 쪽은 최종 경로로 풂(설정 쪽은 아님 → S3-3).
- 문구 넷이 계약 r3 §3.3과 바이트로 같다(DRIVE_UNAVAILABLE에 "네트워크" 없음, SYNC 문구에 온라인 전용 파일 확인이 옮기기보다 먼저, 경로·계정 0, CLI `"error": "ValidationError"` 고정).
- 새 socket·HTTP 경로 0. 가짜 probe oracle 독립. 바뀐 기존 시험 0.
- 변이 재적용: RV-GS18 KILLED, RV-GS21b KILLED, **RV-01(`root_path`가 로컬 경로에서 판별 실행) SURVIVED**(새 모듈 78, `test_storage.py` 94 모두 통과). 작성자 25/25 KILLED 재집계 맞음.
- 사슬 겹침: `_safe.py`·새 시험 파일은 사슬이 건드리지 않음. `library.py`(R1, 다른 줄), `cli.py`·`ui/main.py`(GS-P11b) 3-way 충돌 0. 회귀 14파일 중 5파일과 conftest가 사슬에서 바뀌어 작성자 1857은 BASE 기준 증거 — 통합 head에서 다시 돌려야 함. gs-p03b/c 문서의 줄 번호 표를 GF-14가 다시 옮김.

## 3. 발견(모두 S3)

- **S3-1:** 거부된 루트에서 CLI 다섯 lane(`list --unfinished`, `finalize`, `recover`, `list --delete-pending`, `delete --retry-only`)의 닫힌 `code`가 `STORAGE_ERROR`에서 `STORAGE_ROOT_*`로 바뀐다(GS-P11b 뒤에는 page lane도). 계약·문서(g04-unfinished-session-cases.md:163, gs-p03b:74, gs-p03c:72-77)·고정 행이 없다. 요구: 우선순위 결정(권고: 루트 거부 code 먼저), 문서 셋과 GS-P11b page code 집합 갱신, 행과 되돌림 변이.
- **S3-2:** SR-07은 UNC 입력이라 "판별 호출 0" 단언이 공허(RV-01 생존). 요구: 로컬 tmp 루트 행(실패하는 가짜 probe, 호출 0)과 모델 저장소 생성자 행, RV-01을 변이 목록에.
- **S3-3:** K3·K4 설정 폴더를 최종 경로로 풀지 않는다(계약 §3.2 "양쪽 모두"와 다름, 봉인에 결정 표시 없음, 추록 AD-4가 사후 기록). 요구(root 결정): (가) 풀지 않은 비교가 거짓일 때만 풀어서 다시 비교 + 행·변이, 또는 (나) 계약을 "루트 쪽만"으로 바꾸고 한계에 기록.
- **S3-4:** 판별이 네트워크에 닿을 수 있다(S14-I6): (가) K3·K4가 포함 비교보다 존재 확인을 먼저 해 루트와 무관한 설정 경로(매핑 드라이브·UNC 가능)를 조회, (나) `%APPDATA%` Roaming 리디렉션이면 info.json 읽기가 SMB, (다) UNC를 가리키는 디렉터리 심볼릭 링크 루트에서 판별이 링크를 따라 SMB에 닿은 뒤에야 LINK로 거부(BASE는 lstat만으로 네트워크 없이 거부). SE-06의 socket 감시로는 보이지 않음. 요구: `_within` 먼저 + 호출 기록 행, UNC·drive type 4 설정 경로는 조회 없이 증거 없음 + 행·변이, (다)는 root 결정.

## 4. 관찰

- O-1 K2 0x40000(RECALL_ON_OPEN = EA 값) 실장비 확인, O-2 증거 kind가 어디에도 나가지 않음(CLI JSON에 닫힌 `evidence` 검토), O-3 문구 모듈 `app/storage_root.py` 위치(CLI가 Qt를 import하지 않게)와 import 12개 증가, O-4 옛 OneDrive 설치 위치, O-5 레지스트리 33 계정, O-6 모든 `Library` 생성이 실제 probe를 거침 — 공개 전 전체 실행과 사슬 head 재실행 필요.

## 5. 재실행(204a880f + 후보 8파일, 출처 단언, 단일 모듈, 시작마다 commit free 4.55~4.75 GB)

| 실행 | 결과 |
|---|---|
| LF / CRLF 새 모듈 | 78 / 78 passed |
| LF / CRLF test_storage.py | 94 / 94 passed |
| RV-GS18 / RV-GS21b / RV-01 | KILLED / KILLED / SURVIVED |

## 구현 r2 재확인(rcy-claude-pb 작성 원문, ACCEPTABLE S3 0, 기록 5)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0, 기록 5(공개 전 필수 1) — GF-14 구현 r2 비작성자 재확인(rcy-claude-pb, root 배정 r373). 작성 rcy-claude-pa. 대상 `build/gf-14/impl/r2/report.md` `b1972480e497ad51`, r1 검토 `review-root-r1/report.md` `d413f6e06b1ea799`(S3 4), 판정 `decisions-r1.json` `fc116254fb9ceb9e`. 판독과 단일 모듈 실행만 했다. 변이 36·회귀 묶음은 pA의 HEAVY 슬롯 결과를 기다린다. 검토자 판정이며 최종 승인이 아니다.

- r1의 S3 넷과 판정의 O-1·O-2·O-4가 모두 닫혔다. 작성자 해석 둘(info.json 위치에도 `_local_setting`, 설정 폴더 풀기의 링크 가드)에 동의한다.
- **공개 전 필수 1:** r2 후보의 `gs11-deletion-history-scale-cases.md`는 `c71281ec` 기준이다. 그대로 main `93ea258b` 위에 공개하면 FU-HISTORY가 더한 65줄이 지워진다(기록 R-1). 3-way 병합은 충돌 0이다.

# GF-14 r2 재확인(pB)

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 후보 | `impl/r2/candidate/` 12파일. `chain-to-r2.diff`(사슬 head `c71281ec` 대비 +2023/−21), `r1-to-r2.diff` |
| 봉인 | `case-space-seal-r2.txt`: 문서 `684a254c`, 13:22:24Z, 앞 22 870 B = r1 문서 `35554318` |
| 방법 | 판독, `git merge-file`(scratch만), 단일 모듈 pytest(main `93ea258b` + r2 12파일, LF·CRLF), ruff |
| 기준 차이 | `c71281ec..93ea258b`는 PAUSE-ACK·FU-HISTORY다. 그중 GF-14 12파일과 겹치는 것은 `gs11-deletion-history-scale-cases.md` 하나다(R-1). 제품·시험 11파일은 두 기준에서 같다 |

## 1. 봉인 순서

- 봉인 전 시각(13:20:27Z)인 파일 넷(`storage_root.py`, `library.py`, `ui/main.py`, `validation-plan.md`)을 확인했다.
  - r1 후보 × base `204a880f` × 사슬 `c71281ec`를 내가 `git merge-file`로 다시 합쳤다. 결과가 r2와 bytes까지 같다(`storage_root.py`는 r1과 같음). 사슬 병합뿐이고 r2 편집이 아니다.
- r2 편집(`_safe.py` 13:23:29, `cli.py` 13:23:30, 시험 13:25:01, 문서 넷 13:25~26)은 모두 봉인 뒤다. `cli.py`의 r1→r2 순수 차이는 `evidence` 두 줄뿐이다.

## 2. 판정 r1 항목별

| 판정 | 판단 | 근거(r2 코드·행) |
|---|---|---|
| **S3-1** CLI 우선순위 | **닫힘** | `cli.py:575` `isinstance(error, StorageRootRejected)`가 `elif deletion`·`_paged`·lane code보다 앞이다(첫 except 가지, `StorageRootRejected`는 `ValidationError` ⊂ `ValueError`) |
| | | CLI-* 11행(`list --unfinished`·`delete --retry-only`·`list --page-size` 포함)이 같은 다섯 키 JSON, 종료 1, 루트·출력 폴더 생성 0을 단언한다 |
| | | 문서 넷(g04 `:165` 뒤, gs-p03b, gs-p03c, gs11 `:1112` 뒤)에 예외 문장이 있다 |
| | | 옮긴 줄 번호를 r2 파일과 대조했다: `check_management_history` `:519`, LISTU 결과 `:523`, FINALIZE `:535`, RECOVER `:546`, DELETE `:552`, KBI `:569`, payload `:574`, `ui/main.py` `export_selected` `:1331`, `run` `:1959`, `Library(...defer_history=True)` `:1963`. 모두 맞다 |
| | | 변이 GS32(`elif deletion` 뒤)·GS33(맨 끝) |
| **S3-2** 공허한 호출 0 | **닫힘** | SR-07b `root_path(tmp_path)`, SR-07c `ModelManager(tmp/models)`. 둘 다 `_default_probe`가 AssertionError를 내는 가짜라 판별을 부르면 실패한다. RV-01이 변이 목록에 있다(`mutants/RV-01.json`) |
| **S3-3 (가)** 설정 폴더 풀기 | **닫힘** | `_settings_match`: 풀지 않은 `_within`이 참이면 참이다. 거짓이면 링크 가드 뒤 `final_path`로 풀어 다시 비교한다. SY-14(8.3 env), SY-15(SUBST registry), SY-16(Dropbox 8.3), GS25 |
| **S3-4 (가)** 비교 먼저 | **닫힘** | K3는 `matched`(포함 비교 참)가 있을 때만 클라이언트·폴더 `exists`를 묻는다. 클라이언트 확인이 비교 뒤로 옮겨졌다. K4는 `_settings_match` 뒤에만 `exists(named)`·`.dropbox`를 묻는다. SN-14(`exists` 인자 집합), GS26a·b |
| **S3-4 (나)** 네트워크 설정 경로 | **닫힘** | `_local_setting`: `X:\` 꼴이고 `_drive_type` ≠ 4일 때만 조회한다. UNC·`\\?\`·상대·빈 값은 0이다. SN-15는 env·registry·APPDATA·info.json 안 경로의 UNC와 type 4 모두에서 어떤 probe 호출에도 그 경로가 없다고 단언한다. GS27·GS28 |
| **S3-4 (다)** 링크 루트 | **닫힘**(root 결정대로) | `active_store_root`: UNC → drive type → `_reparse_component`(드라이브 루트부터 lstat 특성, 첫 없음·첫 reparse에서 멈춤) → 판별 → `check_path` |
| | | 문구는 BASE `check_path`와 같은 "Links and reparse points are not supported"다 |
| | | SR-06(판별 호출 0), SR-08(`attributes` 호출이 정확히 네 구성요소), SR-06b(하드 링크 파일은 순서 3 < 4 유지), PW-02 기대 바뀜, GS29·GS30 |
| | | 리디렉션된 `%APPDATA%` 한계는 §8.7에 있다 |
| **O-2** evidence | **닫힘** | CLI JSON에 동기화 거부일 때만 `evidence`(K kind 넷)가 붙는다. SE-03 다섯 키, SE-09 키 없음 |
| **O-1·O-4** | **닫힘** | 사례 문서 §8.6 실장비 두 행(0x40000 = EA, `Program Files (x86)` 옛 설치) |

- **작성자 해석 1**(`_local_setting`을 info.json 위치·실행 파일 위치에도): 판정 S3-4 (나)의 "UNC·type 4 설정 경로는 조회하지 않음"을 설정에서 나온 경로 전부에 적용한 것이라 일관된다. 리디렉션된 `%APPDATA%`의 K4 증거를 잃는 대가는 §8.7에 기록됐다.
  - 최신 Dropbox·OneDrive는 Cloud Files 등록이라 K1이 대체로 덮는다(실장비 미검증).
- **작성자 해석 2**(설정 폴더 풀기의 링크 가드): 판정 (다)의 "링크로 SMB에 닿지 않음"과 같은 원칙이다. junction으로 옮긴 OneDrive 설정은 K3 미탐이지만, 그 대상 폴더가 sync root면 K1이 잡는다.
- **등가 변이 둘에 동의한다:**
  - GS8: 빈 값이 `_local_setting`(길이 < 3)에서 걸러진다. `if base`를 지워도 상대 경로라 걸러진다.
  - GS17: K2가 걷는 anchor와 그 조상은 사전 검사가 같은 정규화(`ntpath.normpath`)로 이미 본 구성요소다. 그래서 0x400이 K2에 닿을 수 없다.

## 3. 실행(`runs/`, main `93ea258b` + r2 12파일, `-W error::ResourceWarning`, 한 번에 하나)

| 실행 | 시작 때 커밋 여유 | 결과 |
|---|---|---|
| `new-lf`: `tests/unit/test_gf14_sync_root.py` | 4.18 GB | **99 passed** |
| `new-crlf`: 같은 모듈, CRLF tree(archive `autocrlf=true` + 후보 CRLF) | 4.6 GB | **99 passed** |
| `r1prod-lf`: r1 제품(`_safe.py` r1, evidence 없는 `cli.py` = 내가 3-way 병합한 r1) + r2 시험 | 4.7 GB | **20 failed / 79 passed**. 실패 목록이 pA 보고와 같다: CLI 11, SY-14·15·16, PW-02, SE-03, SN-14, SN-15, SR-06, SR-08 |
| `reg-test_storage` | 4.6 GB | 94 passed |
| `reg-test_gsp03b_cli_output` · `reg-test_gsp03c_cli_catch_all` · `reg-test_cli` | 4.63 · 4.68 · 4.7 GB | 49 · 13 · 7 passed |
| 정적 | — | ruff check·format(제품 5 + 시험 1) 통과 |

- r374 동안(커밋 여유 2.49~2.82 GB) 시작을 보류했고, 3 GB 이상(4.05 GB, 16:40:54Z)이 된 뒤 시작했다.
- **대조 실행의 한계:** r1 제품에서 CLI 11행이 실패한 이유는 `evidence` 키(O-2)다. r1도 루트 거부가 이미 먼저였기 때문이다. 그래서 우선순위를 되돌리는 결함을 가르는 힘은 변이 GS32·GS33(HEAVY)이 보여 준다.
  - 판독상 GS32에서는 CLI-LISTD·CLI-RETRY의 `code`가 `_deletion_error_code` 값이 되어 JSON이 달라지므로 죽을 것이다.

## 4. 기록

- **R-1(공개 전 필수, 재정렬):** r2의 `docs/testing/gs11-deletion-history-scale-cases.md`(1293줄)는 `c71281ec` 판(1292줄)에 한 줄을 더한 것이다.
  - main `93ea258b`는 FU-HISTORY가 65줄을 더한 1357줄이다. 후보 파일을 그대로 쓰면 그 65줄이 사라진다.
  - `git merge-file`(r2 × `c71281ec` × `93ea258b`)은 충돌 0이고 1358줄이다(scratch에서만 했다). 공개 전에 이 병합으로 갈아 끼우고 gs-p03b/c 줄 번호 표가 그대로인지 다시 본다. 두 표는 `cli.py`·`ui/main.py` 줄이고, 두 파일은 `93ea258b`에서 바뀌지 않았다.
  - 제품·시험 11파일은 두 기준에서 같아, 위 실행이 main 머리에서도 유효하다.
- **R-2(문서 문장, S4):** §8.7의 "포함 비교가 참인 폴더의 `.dropbox`는 루트의 구성요소라 사전 검사를 거친 뒤다"는 틀렸다.
  - 일치한 폴더 자체는 루트의 조상이라 검사됐다. 하지만 `.dropbox`는 그 폴더의 자식이지 루트 경로의 구성요소가 아니다(루트가 `.dropbox` 아래가 아닌 한).
  - 그래서 `exists(named\.dropbox)`는 `.dropbox`가 링크면 따라간다. 같은 절 앞 문장("`.dropbox`의 링크는 사전 검사 대상이 아니다")이 맞으므로 마지막 문장만 "폴더 자체는 루트의 구성요소라 검사를 거쳤다"로 고치면 된다.
- **R-3(남는 조회):** S3-3 설계상 루트와 무관한 로컬 설정 폴더(최대 32 + env 3)에도 `attributes`(lstat 경로 걷기)와 `final_path`(`CreateFileW`)가 간다. SN-14는 `exists`만 단언한다.
  - 판정 (가)의 문장("compare before any exists")과 맞고, 네트워크는 (나)가 막는다. pA §5가 비용(약 0.45 ms)으로 기록했다.
- **R-4(가장자리):** `_reparse_component`는 lstat 실패(`None`)를 "없는 구성요소"로 보고 멈춘다. 접근 거부로 lstat이 실패한 구성요소 아래에 링크가 있으면 링크 가드를 지나 `final_path`가 그 경로를 열 수 있다.
  - 순회 권한(bypass traverse)이 있는 계정의 드문 경우이고 로컬 드라이브만이다. 기록만 한다.
- **R-5(다른 단위와 겹침):** GF-10(내 구현, a-2a 위, 미공개)도 `cli.py` `main()`을 바꾼다. 두 후보의 3-way 병합(base `c71281ec`, `64af9192`와 같은 `cli.py`)은 충돌 0이다.
  - inventory 분기는 GF-14의 import보다 앞이다. inventory는 `active_store_root`가 아니라 `root_path`를 쓰므로 동기화 판별 경계(RV-01·SR-07b)와 맞고, 읽기 전용이라 동기화 루트도 읽는다. 공개 순서가 정해지면 뒤 단위가 병합한다.

## 5. HEAVY 결과(pA 슬롯, 나오면 보탬)

- 변이 36(기대: 34 KILLED, GS8·GS17 등가): 미보고
- 회귀 묶음 14파일 + 새 모듈 LF·CRLF(사슬 head 기준): 미보고
- 위 결과가 기대와 다르면 이 판정을 다시 본다. 특히 GS32·GS33·RV-01·GS29·GS30.

## 6. 운영

- 쓰기는 `build/gf-14/review-pb-r2/`(이 보고서, `runs/`)뿐이다. 병합·tree는 scratch에서만 했고 지웠다.
- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`, `git merge-file`은 scratch 파일에만), 자동 메모리 쓰기 0, 변이 실행 0
- 미추적 보류 4건은 그대로다.
