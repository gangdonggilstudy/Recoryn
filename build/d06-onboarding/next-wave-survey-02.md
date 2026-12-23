# 다음 작업 단위 조사 02: v1.0 구현 완료까지 남은 일 (2026-12-23)

- **배정:** root r65 NEXT-WAVE-SURVEY-02(읽기 전용 조사·제안). **배정은 root가 한다.**
- **작성:** rcy-claude-pa(w5:pA). 자기 최종 승인 아님.
- **직전판:** `build/d06-onboarding/next-wave-survey.md`(2026-12-22)

## 0. 기준과 방법

### 기준
- **main:** 로컬 `8e4e533`(GS-P01b)
- **root 기록:** `build/orchestrator-current.json` `updated_at` 2026-12-23T07:52:07Z
  - 조사 도중 07:45판에서 07:52판으로 바뀌었다. 이 문서의 `orch` 줄 번호는 07:52판 기준이다.

### 입력
- `docs/implementation/v1-gap-plan.md`, `docs/collaboration/assignments.md`, `docs/implementation/s3-bundle-plan.md`
- `build/orchestrator-current.json`(units 29, publish_order, next, root_todo, user_decisions_pending)
- 각 단위의 `build/*/report.md`, `decisions-*.json`, 계약 r*
- 미추적 보류 문서 4개(읽기만)

### 방법
- 하위 에이전트(Agent) 2개를 읽기 전용으로 썼다. 하나는 계획 문서, 하나는 단위 잔여와 직렬 파일을 맡았다.
- 직렬 사슬, 선후, 규모의 핵심 근거는 작성자가 원문과 `git` 읽기 명령으로 다시 확인했다.
  - 하위 에이전트 보고 1건을 정정했다. `cli.py` blob은 `8e4e533`, `8879446`, `167ceb5`에서 모두 `fa17836f`로 같다.
- 시험 실행 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 저장소 쓰기는 이 파일 하나뿐이다. 하위 에이전트 한 명이 정정 지시 전에 저장소 밖 scratchpad에 덤프 1개를 썼다.

### 표기
- **[추론]**은 근거 문장이 직접 말하지 않는 판단이다.
- **미확인**은 확인하지 못한 것이다.
- 규모: S(≈30행 이하), M(≈30~200행), L(≈200~1,000행), XL(1,000행 초과). 숫자가 있으면 숫자를 우선한다.

### "v1 필수"의 문서 근거
- gap 계획 전체가 "설계 v1.0 대비 구현 gap"이다(`v1-gap-plan.md:1`).
- 단위에 "v1 release candidate 전"을 명시한 곳은 G04-F3-HOLD뿐이다(`assignments.md:69`).
- S2·S3는 이유·담당·기한과 오케스트레이터 수용을 기록하면 보류할 수 있다(`docs/quality-system.md:112`).
- 그래서 아래 표의 "계획 포함"은 문서상 v1 gap 계획 안이라는 뜻일 뿐, 이월하지 못한다는 뜻이 아니다.

## 1. 요약

1. **공개만 남은 것은 5개 commit의 직선 stack이다.** 8e4e533 → `dbff6b4` G-P12c → `7a849e2` GS-P03b → `8a11ecf` G11b → `e010f0a` G-P13b-d → `8879446` G-P13b-c-i. 그 뒤에 GS-P01c(r2 대기)와 U2(R-12 판정 대기)가 이어진다(`orch` publish_order).
   - G-P12c는 core 3.13 timing flake 1건이 있어 CI-TIMING-01과 묶여 있다.
2. **v1 완료의 임계 경로는 U2 공개 뒤의 대형 S2 사슬이다.** 이 단위들은 `storage/library.py`, `cli.py`, `ui/main.py`를 직렬로 나눠 쓴다.

   | 단위 | 행 수 |
   |---|---:|
   | G-P09a | 799 |
   | GS-P11b | 72 |
   | G-P09b | 3,013 |
   | G-P10 | 2,173 |
   | G-P14a | 4,208 |
   | G-P14b | 819 |

   - 이 사슬 앞에서 병렬로 돌릴 수 있는 일은 S3 후속뿐이다.
   - 그래서 **U2 공개(R-12)와 G-P09a 착수 준비**가 v1 완료 시점을 정한다.
3. **지금 바로 줄 수 있는 일은 6개다(§4 1단계).**
   - G-P13b-a 비작성자 검토
   - G-P16b-1 구현(계약 r3 수락 뒤)
   - GS-P03a 구현 계약
   - G-P09a 재기준 준비 조사
   - G17-C-STAGE14 경우의 수 초안
   - root 판정 묶음(잔여 S3 9건)
4. **범위 결정이 필요하다.** "이후" 항목(GF-02/06/07/10/14 등)과 GS-P07~P10에는 계약이 없다. 이것들을 v1에 넣느냐에 따라 남은 일의 크기가 크게 달라진다. root(필요하면 사용자)의 v1 범위 확정을 권한다(§6).

## 2. 남은 단위 표

각 표의 열은 다음과 같다.
- **지금:** 지금 착수할 수 있는지(예 / 조건부 / 아니오)
- **첫 역할:** 권장 첫 역할(제안)
- **줄 근거:** `orch`는 `build/orchestrator-current.json`, `asg`는 `docs/collaboration/assignments.md`

### A. 공개 대기 — 구현과 검토가 끝났고 root 공개 행동만 남음

대기 stack 5개 commit은 부모가 이어지는 직선이다(`git log 8e4e533..8879446`). branch는 `task/g-p13b-ci-publish`다.

| ID | 목표 | 근거 | 바뀐 파일(자기 부모 대비) | 선행·직렬 | 규모 | 지금 | 첫 역할 |
|---|---|---|---|---|---|---|---|
| G-P12c | 삭제 의도 StateConflict가 ContentPanel slot 밖으로 새지 않게 한다(S3). r2에서 DEF-GS01-AP1W도 해소했다 | `asg:532`, `orch` units.G-P12c, `g-p12c/review-pb-r2` CLOSED | `dbff6b4` 4파일, **`ui/content.py`** +151/−33 | publish_order 1번째. stack 꼭대기 8a11ecf가 CI 성공3이면 함께 착지한다 | S~M | 예(공개) | root 공개·CI3 |
| GS-P03b | CLI와 audio export 출력을 시험으로만 고정한다(52행) | `orch` units.GS-P03b, `gs-p03-contract/r4/report.md:22` | `7a849e2` 4파일, 시험·문서만 | 2번째. **GS-P03c와 G-P09b보다 먼저**(`contract.md:309`) | M | 예(공개) | root |
| G11b-LIVE-TICK-DEFENSE | live tick이 읽기를 거부당하면 보류한다. X-1(S1)의 2차 방어다 | `orch` units(r2 25행, R2 ACCEPTABLE S3 2) | `8a11ecf` 4파일, **`ui/ai_bridge.py`** +37/−2 | 3번째. **DEF-G16-GUIDE와 c-e·c-f 공개 HEAD의 선행** | M | 예(공개) | root |
| G-P13b-d | 수동 모델 문서 정정 | `orch` units, `g-p13b-contract/decisions-r2.json` D13 | `e010f0a` 3파일, 문서 | 4번째 | S | 예(공개) | root(공개 문서 검토는 p8 대기열) |
| G-P13b-c-i | 수동 모델 guard identity 시험 | `orch` units | `8879446` 3파일, 시험·문서 | 5번째. 사례 문서가 G-P13b-a의 BASE가 된다 | S | 예(공개) | root(공개 문서 검토는 p8 대기열) |

- **ID 주의:** publish_order의 "G11b"는 G11b-LIVE-TICK-DEFENSE다. 이미 공개된 G-P11b(`8ca52f8`, `asg:527` G11 행)와 다른 단위다.
- **미확인:** 7a849e2, 8a11ecf, e010f0a, 8879446의 원격 CI 결과. gh로 조회하지 않았다.

### B. 검토·재작성·gate 중

| ID | 목표 | 근거 | 파일 집합 | 선행·직렬 | 규모 | 지금 | 첫 역할 |
|---|---|---|---|---|---|---|---|
| GS-P01c | 경고 slot(R2-O1, G05R-07) | `orch` units.GS-P01c, `gs-p01c/decisions-r1.json` | 후보 3파일: **`ui/main.py`** +64/−15, `tests/ui/test_gsp01c_warning_slot_ui.py`, `docs/testing/gs-p01c-warning-slot-cases.md` | publish_order 6번째. r2는 CI-TIMING-01 뒤다. **후보 BASE가 HEAD blob과 같고 stack 5개는 main.py를 바꾸지 않으므로 다시 만들 필요가 없다** | M(117행) | 조건부(r2) | p8 r2 → pA 재확인 |
| G04-F3-HOLD-U2 | 관리 finalize/recover 저장 경계 A안(S2). **v1 RC 전 필수** | `asg:69`, `orch` units.G04-F3-HOLD-U2, decision-r22 | 정확 25파일(fix-r22 spec): `app/recording.py`, `content/store.py`, `jobs/__init__.py`, `storage/_coordination.py`, `_library_db.py`, `chunks.py`, `library.py`, 시험 14, 문서 4 | R20 gate 101b1ea 3.11 성공(root 알림). R21 18f9ca0과 **R22 9135500** CI는 진행 중이다. pB recheck-r12 → U2 문서 r5(p9 → p8) → 정확 tree QA → 공개(publish_order 마지막) | XL | 진행 | pB r12 / root |
| G-P13b-a | 대기 봉인 사본 release_idle 등(G13R1-01~03) | `orch` units.G-P13b-a, `g-p13b-a/checkpoint.md` | gate `167ceb5`(부모 8e4e533) 4파일: **`models/_artifact_io.py`** +77, `ui/models.py`, 시험 2 | **REVIEW_READY인데 검토자가 미배정이다.** 사례 문서 §G-P13b-a는 d·c-i 포함 BASE(483be12a)라 **8879446 위에서 다시 쌓아야 한다.** publish_order에 없다. stack과 파일 겹침은 0이다(`comm`) | M(21행) | 예(검토) | **비작성자 검토(p9 제외)** |
| G-P13b-c-e / c-f | G13R-09 (e)·(f) UI 행 | `orch` units, `g-p13b-contract/r2/contract.md:167-169` | 신규 시험과 사례 문서 절(제품 0) | root 하위 에이전트가 검토 중이다. **공개 HEAD(X1·G11b 뒤)에서 ME3 `main.py:772`, MF-1·MF-5 `ai_bridge.py:858` span을 다시 고정한다.** OBS-CF-1은 root 판정 대기다 | M(18+2행) | 진행 | root 검토 |
| G-P16b 계약 r3 | G16R-01~04 정책 저장의 재시도·충돌·키보드 | `asg:541`, `g-p16b-contract/r3/report.md:1` | 아래 C의 16b-1·16b-2 | root 하위 에이전트가 r3를 재확인 중이다(07:52) | 187행, 변이 38 | 진행 | root 판정 |
| CI-TIMING-01 | `test_seal_mutex` G15-LAT latency flake | `orch` units.CI-TIMING-01, ci_observations CI-TIMING-311 | `ci-timing-01` 후보 `tests/integration/test_seal_mutex.py` | **G-P12c 착지(3.13 flake)와 GS-P01c r2의 선행** | S | 진행 | p8 |

### C. 선행이 공개되면 바로 가능한 S3 후속(소규모)

| ID | 목표 | 근거 | 파일 집합 | 선행·직렬 | 규모 | 지금 | 첫 역할 |
|---|---|---|---|---|---|---|---|
| G-P16b-1 | `device_policy.py` 전체(store, controller, 재조회, 훑기·확정 API) | `g-p16b-contract/r3/contract.md:38` | `app/device_policy.py`, `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py` 1곳(:700), g16 문서 | **착수는 지금 가능**(r3 수락 조건). 공개는 "현재 main.py 사슬 착지 뒤"(`g-p16b-contract/decisions-r1.json` order). 다섯 직렬 파일과 겹치지 않는다 | 124행, 변이 27 | 조건부(r3 수락) | 구현(계약 작성자 pB 권장) |
| G-P16b-2 | `ui/main.py` 정책 블록 배선 | `r3/contract.md:40` | **`ui/main.py`**(정책 블록), `tests/ui/test_device_policy_ui.py`, g16 문서 | **GS-P01c와 G-P16b-1 공개 뒤** | 63행, 변이 11 | 아니오 | 구현(16b-1과 같은 작성자) |
| GS-P03a | 안전한 전사 export(G01BR-15). **보안 관점 검토 필수** | `gs-p03-contract/r4/contract.md:193-206`, decisions-r5 S3-R4-1~5 | 신규 `app/export_target.py`(PySide6 import 금지), **`ui/content.py`**(`export()`와 결과 표시), 시험 2, 사례 문서 | **G-P12c 공개 뒤, GS-P09 전**(`contract.md:37`). 구현 계약에 S3-R4-1~5를 먼저 반영한다 | 59행, 변이 17 | 조건부(구현 계약은 지금, 제품은 G-P12c 뒤) | 구현 계약 작성 → 보안 검토자 지정 |
| GS-P03c | `cli.py` catch-all과 TYPE 행 | `contract.md:301-311` | **`cli.py`** 외 2(3파일) | **GS-P03b 공개 뒤**(b의 CE 41행이 main에 있어야 한다), **G-P09b 전** | 10행, 변이 3 | 아니오 | 구현(b 작성자 p9 권장) |
| DEF-G16-GUIDE | `ai_bridge._GUIDANCE[RESOURCE_POLICY_UNVERIFIED]`의 G16 이후 stale 문구 | `orch` units.DEF-G16-GUIDE, `g-p16b-contract/decisions-r1.json` | **`ui/ai_bridge.py`**와 그 시험 | **G11b 공개 뒤** | S | 아니오 | 작성 |
| G-P13b-b | 화자 응답 digest 결속(`diarization_files` → (paths, digest)) | `g-p13b-contract/r2/contract.md:93-112`, `:166` | 8파일(**`models/_artifact_io.py`**, `tests/unit/test_diarization.py` 등) | **a 공개 뒤**(같은 `_artifact_io.py`와 사례 문서) | 7행 | 아니오 | 구현(a 작성자 p9 권장) |
| DEF-P03-1 | GUI `run(None)`이 빈 `LOCALAPPDATA`에서 cwd 상대 root를 쓴다(S3 결함) | `gs-p03-contract/r4/contract.md:337-341`. 위치는 `ui/main.py:1656-1659` | **`ui/main.py`** `run()`과 반례 시험 | owner는 root, "GS-P03b 뒤 자기 단위". main.py를 쓰므로 GS-P01c 뒤다[추론] | S | 아니오 | root 단위화 |
| DEF-GS01-15a / DEF-GS01-R9S | busy 재개 뒤 captured가 0.00이 됨 / 읽기 실패 뒤 pause_resume이 안내 없이 return한다(S3) | `gs-p01b/decisions-r4.json:7,10`. GS-P01c는 R9S를 포함하지 않는다(`gs-p01c/report.md:83`) | **`ui/main.py`** | "이후 main.py 단위". 미배정 | S | 아니오 | root 판정 |
| OBS-G12C-R2-1~3 | AP-1 reset 요약 권유 문구, 선택 직후와 삭제 완료 뒤 패널 활성 구간 | `g-p12c/r2/report.md:78-79`, `review-pb-r2/report.md:106-107` | `ui/content.py`·`main.py` [추론] | -2·-3은 "GS-P01b 범위"로 적혔지만 GS-P01b는 이미 공개됐다. 미배정 | S | 아니오 | root 판정 |
| OBS-3(ai_bridge)·OBS-4 | `_last_snapshot` 선대입과 `guarded` 매핑 불일치 | `gs-p01-contract/decisions-r1.json:38`, `g-p12c/report.md:135` | **`ui/ai_bridge.py`** | 명목 owner는 G11b인데 8a11ecf에 선대입이 그대로 있다(하위 에이전트 보고, 작성자 미확인). 미배정 | S | 아니오 | root 판정 |
| G17-C-STAGE14 | pcm과 journal 생성 사이의 결정적 kill +6행(decision-r21 T2) | `orch` units.G17-C-STAGE14 | `tests/integration/test_append_durability_crash.py`, g17 사례 문서 C 분모 | **U2 공개 뒤**(U2 25파일에 이 시험이 있다) | S(6행) | 조건부(경우의 수 초안만 지금) | 작성(T1·T2 분석자 pA 권장) |

### D. U2 공개 뒤의 대형 S2 사슬과 남은 S3 묶음(v1 계획 포함, 미착수)

| ID | 목표 | 근거 | 파일 집합(직렬 파일 표시) | 선행·직렬 | 규모 | 지금 | 첫 역할 |
|---|---|---|---|---|---|---|---|
| **G-P09a** | 형식, 구성요소 목록, 유지보수 프레임, migration(GF-11) | `asg:525` APPROVED, `g09-migration-backup-cases.md:387` | src 12: `schema.py`, `maintenance/*`, `app/maintenance.py`, **`storage/library.py`·`_coordination.py`, `jobs/__init__.py`, `content/store.py`**, `security/*`. 시험 10, 문서. 합 23. **굵게 쓴 4 src는 U2 25파일과 겹친다** | **U2 공개 뒤.** UD-INSPECTOR-01이 C안("G09a 유지보수 workflow로 미룸")이면 범위가 바뀐다[추론]. readiness 문서 2개(미추적)는 b77cc10 기준이라 다시 기준을 잡아야 한다 | L(799행) | 조건부(**준비 조사만 지금**) | 준비 조사 → 구현 |
| G-P08b | 외부 SQLite 잠금 중 건강 checkpoint 연기 해소(G17R-03 S2), busy_timeout | `asg:524` PLANNED | 미정(storage, U2 겹침 추정) | U2 공개 뒤 | M | 아니오 | 계약 |
| GS-P06b | 단일 PCMBlock 입구의 packet 완결 검증(S3) | `asg:546` PLANNED | 미정(입구는 `app/recording.py`, U2 파일) | U2 공개 뒤 | S | 아니오 | 계약 |
| GS-P11b | 초기 검증/목록 page worker, GUI bounded 반영, CLI 페이지(S2 성능) | `gs11-deletion-history-scale-cases.md:324`, `asg:547` | 신규 `app/library_view.py`, **`ui/main.py`, `cli.py`**, 시험 2, 문서. 6파일 | **G-P09a → GS-P01 → GS-P11b → G-P09b → GS-P11c**(`asg:547`) | 72행, 변이 5 | 아니오 | 계약 재대조(GS-P01 공개 tree 기준, `:380`) |
| **G-P09b** | backup bundle, restore·import, UI·CLI | `asg:525`, `g09:388` | **`ui/main.py`**, `ui/maintenance.py`·`privacy.py`, **`cli.py`**, `maintenance/backup.py`·`restore.py` 등 15파일 | G-P09a 뒤, GS-P03b·c 뒤(`contract.md:309, 330`) | XL(3,013행) | 아니오 | 구현 |
| GS-P11c | canonical pack, 증분, 명시 migration·backup | `gs11:325` | **`storage/library.py`**·`_coordination.py`·`deletion_history.py`, `schema.py`, `maintenance/*` 등 12파일 | G-P09b 뒤 | L(249행) | 아니오 | 구현 |
| **G-P10** | 4 GiB 초과 export 분할(GF-09) | `asg:526` APPROVED | 신규 `app/export.py`·`audio/wav.py`, **`cli.py`, `storage/library.py`**, 신규 시험 6, 문서. 11파일 | G-P09a·b 뒤. GS-P03b가 먼저(GS-P03 r4 S2-5) | XL(2,173행, 변이 29) | 아니오 | 구현 |
| **G-P14a** | 보존 정책 엔진(G01BR-22) | `asg:536`, `g14-retention-diagnostics-cases.md`(미추적) §10.1 | 24파일: **`storage/library.py`**, `content/store.py`, `jobs`, `app/ai.py`·`media.py`, **`ui/main.py`·`content.py`·`ai_bridge.py`**(UI3) 등 | **G-P04·05·08·09·10 공개 뒤** | XL(4,208행) | 아니오 | 구현 |
| **G-P14b** | 진단 연결(GF-12, F-OBS) | `g14` §10.2 | 20파일: `diagnostics/*` 신규, **`ui/main.py`·`ai_bridge.py`**·`privacy.py`, `security/gateway.py`, **`cli.py`** 등 | G-P14a 뒤(공유 5파일) | L(819행) | 아니오 | 구현 |
| G-P17b | BATCHED fsync·watermark(S2) | `asg:542` | 19파일(17a와의 합집합 기준) | **G-P09a migration 프레임 뒤 + BATCHED 기본값 사용자 결정** | XL(1,444행) | 아니오 | 사용자 결정 먼저 |
| GS-P07 | 파생 Artifact catalog과 실패 정리(GF-16) | `s3-bundle-plan.md:64` | `app/media.py`, storage 파생 catalog, `app/ai.py` | G-P09a 프레임 뒤. G-P14 DERIVED와 G-P10 소비 API를 협의한다 | M~L[추론] | 아니오 | 계약 |
| GS-P08 | 미디어 metadata/descriptor 호환(GF-15 미디어, GF-18 golden bytes) | `s3-bundle-plan.md:65` | `domain`, `storage/chunks.py`·**`library.py`**, `app/recording.py`·`desktop.py` | G-P08 → G-P17a → G-P09a 뒤. G-P17b와 직렬 | M~L[추론] | 아니오 | 계약 |
| GS-P09 | content·Job provenance와 latest/OUTDATED(GF-15 content, G1A-89 잔여) | `s3-bundle-plan.md:66` | `content/*`, `jobs`, `app/ai.py`, **`ui/content.py`·`ai_bridge.py`** | GS-P03a 뒤(`contract.md:37`), G-P09a 등록 뒤 | M~L[추론] | 아니오 | 계약 |
| GS-P10 | UI→app 명령/read model 경계(G01BR-14 잔여). OBS-G12C-1의 owner | `s3-bundle-plan.md:67`, `g-p12c/decisions-r2.json:10` | app facade, **`ui/main.py`**, CLI 공유 exporter | **마지막 구조 정리**(P01·P03·G-P09b·G-P10 뒤) | M~L[추론] | 아니오 | 계약 |
| GS-P04b | 실제 metadata probe(N·C·H 335행, G01BR-11 S2 기능) | `asg:544` | fixed GET metadata API 등 | 정본 route·비용 정책 승인 대기 | L(335행) | 아니오 | root·사용자 정책 |
| G09a 잔여 / PUBLIC-INSPECTOR P1 | public `inspect_schema`, 남은 legacy(무타입 G1U, local3, meta8, C05) | `orch` in_progress, `v1-gap-plan.md:394`, `g09a-legacy-remainder-survey/report.md:54` | P1 정확 9파일(직전 조사 :278) | **UD-INSPECTOR-01 사용자 결정** | M | 아니오 | 사용자 결정 |

### E. 계약이 없는 "이후" 항목(`v1-gap-plan.md:78`, 배정표 행 없음)

- **GF-02 고아 채택.** GF-11 뒤다.
- **GF-06 clock domain과 미확정 세션 재개.** G-P04에서 분리됐다.
- **GF-07 정렬 연결**
- **GF-10 inventory**
- **GF-14 동기화 폴더**
- **사전 할당 버퍼(G1A-35)**
- **실제 유료 가격 catalog.** G06R-07·08이 게이트다.
- **고아 reader 종료 증명 자동화**
- **library.sqlite DB-only 삭제 기록 경계.** G-P05에서 분리됐다.

이 항목들은 G-P09(GF-02·06·15의 선행, `v1-gap-plan.md:69`)나 U2 뒤에 온다. v1에 넣을지는 §6의 범위 결정 대상이다.

참고로 같은 줄의 "UI의 요약 후보 선택"은 G-P12에서 처리됐다(`asg:530` 제목, VERIFIED). 따라서 `:78`의 그 항목은 stale이다.

### F. 사용자 결정과 외부 게이트(이 계획으로 닫지 않음)

**사용자 결정 대기**(`orch` user_decisions_pending)
- G-P17b 녹음 sync 기본값(PER_BLOCK 또는 BATCHED)
- G4 외부 게이트와 Git 이력 삭제(hold)
- UD-INSPECTOR-01(A owner-lock 권장 / B / C)

**외부 게이트**(`v1-gap-plan.md:95-97`, `product-results.md`)
- W01~W04 실장비
- 전원 차단
- 실모델과 품질
- Ollama, 제공업체, vault, TLS
- clean VM, 서명, 법률
- VoiceLocal

## 3. 다섯 직렬 파일의 사슬(→는 공개 순서)

**공통 사실**
- 대기 stack은 다섯 파일 중 `content.py`(dbff6b4)와 `ai_bridge.py`(8a11ecf)만 바꾼다.
- U2 gate 3개(101b1ea, 18f9ca0, 9135500)는 ddbb909 기반이고, 자기 부모 대비로 다섯 파일을 바꾸지 않는다.
  - 8e4e533 대비 diff에 main.py가 보이는 것은 base가 달라서 생긴 역방향 차이다.
  - U2 gate는 공개 때 최종 부모 위에서 다시 tree를 맞춰야 한다[추론].

### 3.1 `src/recoryn/ui/main.py`(HEAD 1664줄)

- **12-22 이후 공개:** `4d7b297` PRIV-QTIMER-S3 → `2b8275a` GS-P01-OBS1-FIX → `c5055bd` X1-TICK-FIX → `8e4e533` GS-P01b
- **대기:** **GS-P01c**(후보 BASE가 HEAD blob과 같다)
- **계획 순서:**
  1. GS-P01c
  2. **G-P16b-2**(GS-P01c와 16b-1 뒤)
  3. **main.py 잔여 S3**: DEF-P03-1(`run()`), DEF-GS01-15a·R9S, OBS-G12C-R2-2·3. root 판정과 단위화가 필요하다.
  4. **GS-P11b**(G-P09a 뒤)
  5. **G-P09b**
  6. **G-P14a**
  7. **G-P14b**
  8. **GS-P10**(마지막)
- **근거:**
  - `g-p16b-contract/decisions-r1.json` order
  - `orch` units.G-P16b note "main.py serial after X1 -> GS-P01b -> G-P12c r2 -> GS-P01c"
  - `asg:547`, `g09:388`, `g14:9, 292, 308`, `s3-bundle-plan.md:67`
- **main.py를 쓰지 않는 단위:** G-P09a, G-P10, G-P13b-a·b, GS-P03a·c, G-P16b-1
- **시험 span만 기대는 단위:** c-e ME3(`main.py:772`)는 공개 HEAD에서 다시 고정한다.
- **3번의 위치는 제안이다.** 2번과 4번 사이에 두면 main.py 왕복을 줄인다. 여러 건을 한 단위로 묶을지는 root가 정한다.

### 3.2 `src/recoryn/ui/ai_bridge.py`(HEAD 1592줄)

- **대기:** **G11b `8a11ecf`**
- **계획 순서:**
  1. G11b
  2. **DEF-G16-GUIDE**(OBS-3·OBS-4를 함께 처리할지 root 판정)
  3. **G-P14a**
  4. **G-P14b**
  5. **GS-P09**
  - G-P14a와 GS-P09의 선후는 정해진 문서가 없다(아래 3.3).
- **근거:**
  - `orch` units.DEF-G16-GUIDE "fix after G11b publish"
  - `g-p13b-contract/decisions-r2.json` order("ai_bridge.py untouched by a/b")
  - `g14:292, 308`, `s3-bundle-plan.md:66`
- **시험 span만 기대는 단위:** c-e·c-f(MF-1·MF-5 `ai_bridge.py:858`)
- **쓰지 않는 단위:** G-P16b-1·2(`r3/contract.md:42`), GS-P03a(`contract.md:206`)

### 3.3 `src/recoryn/ui/content.py`(HEAD 961줄)

- **대기:** **G-P12c `dbff6b4`**
- **계획 순서:**
  1. G-P12c
  2. **GS-P03a**
  3. G-P14a와 GS-P09(둘 사이 순서 미정)
- **근거:**
  - `gs-p03-contract/r4/contract.md:37` "a는 G-P12c 공개 뒤·GS-P09 전이다(확정)"
  - `g-p12c/decisions-r1.json`
  - `g14:292`
- **G-P14a와 GS-P09의 순서는 root 결정이 필요하다.**
  - G-P14a는 G-P10 뒤다.
  - GS-P09는 GS-P03a와 G-P09a 등록 뒤다.
  - 두 단위 모두 content.py와 ai_bridge.py를 쓴다.
- OBS-G12C-R2-1이 판정되면 content.py를 건드릴 수 있다[추론]. OBS-G12C-1은 GS-P10 소유다.

### 3.4 `_artifact_io.py`(실제 경로 `src/recoryn/models/_artifact_io.py`)

- `src/recoryn/storage/_artifact_io.py`는 없다.
- **gate:** **G-P13b-a `167ceb5`**(부모 8e4e533)
  - 검토자가 미배정이다.
  - publish_order에 없다.
  - 사례 문서 때문에 **8879446 위에서 다시 쌓아야 한다.**
- **계획 순서:**
  1. G-P13b-a
  2. **G-P13b-b**
- **근거:** `g-p13b-contract/r2/contract.md:166` "a → b | 같은 `_artifact_io.py`와 같은 사례 문서"
- **import만 하는 단위:** GS-P03a
- 다른 계획 단위의 계약 문서에서 이 파일을 쓰는 곳은 G13 사례 문서뿐이다(`grep`).

### 3.5 `src/recoryn/cli.py`(HEAD 474줄)

- **대기:** 변경 0. blob `fa17836f`이 8e4e533, 8879446, 167ceb5에서 같다.
  - GS-P03b(`7a849e2`)는 출력을 시험으로 고정만 한다.
- **계획 순서:**
  1. **GS-P03c**(GS-P03b 뒤)
  2. **GS-P11b**
  3. **G-P09b**
  4. **G-P10**
  5. **G-P14b**
- **근거:**
  - `gs-p03-contract/r4/contract.md:37` "b → c → G-P09b"
  - `:147` "cli.py를 쓰는 사슬은 G-P09b → G-P10 → G-P14b", `:309`
  - `asg:547`, `g14:309`
- **G-P09a는 cli.py를 쓰지 않는다**(`contract.md:135`).
- OBS-P03-5(`cli main`의 gui 분기가 try 밖)는 기록만 있다. GS-P03c에 넣을지는 root가 판정한다[추론].

### 3.6 참고: 여섯째 사슬 `src/recoryn/storage/library.py`(임계 경로)

배정 질문 밖이지만 착수 순서를 정하는 데 필요해 적는다.

- **순서:**
  1. U2(대기)
  2. G-P09a
  3. G-P10
  4. GS-P11c
  5. G-P14a
  - G-P08b, GS-P08, G-P17b가 여기에 끼어든다.
- **근거:** `asg:525, 526, 536, 543`(③ "G-P08→GS-P02→G-P17a→G-P09a"), `gs11:325`
- U2의 25파일은 G-P09a src 12개 중 4개, G-P14a, GS-P11c, G-P10과 겹친다. **U2가 공개되기 전에는 이 대형 단위들의 제품 쓰기를 시작할 수 없다.**

## 4. 착수 순서 제안

선행, 직렬 파일, 현재 작업자 상태를 함께 본 제안이다. 배정은 root가 한다.

**현재 작업자 상태**(`orch` units 기준)
- **p8:** CI-TIMING-01 → GS-P01c r2
- **p9:** G-P13b-a 검토·CI 대기
- **pB:** U2 recheck-r12, G-P16b r3 판정 대기
- **pA:** 이 조사가 끝나면 비어 있다.

### 0단계: root 공개 행동(진행 중인 것)

1. CI-TIMING-01을 처리한 뒤 stack 5개를 공개하고 CI3를 확인한다.
2. GS-P01c r2 → pA 재확인 → 공개
3. R20, R21, R22 gate의 3.11 결과로 R-12를 판정한다 → U2 문서 r5 → QA → 공개

### 1단계: 지금 줄 수 있는 일(직렬 파일 충돌 0)

| 순 | 일 | 이유 | 권장 역할 |
|---:|---|---|---|
| 1 | **G-P13b-a 비작성자 검토** | REVIEW_READY인데 검토자가 없다. a가 공개돼야 b가 열린다(`_artifact_io.py` 사슬) | pA(p9 제외) |
| 2 | **G-P16b-1 구현**(r3 수락 뒤) | device_policy.py는 대기 파일 어디와도 겹치지 않는다. 공개만 main.py 사슬 뒤로 미룬다 | pB(계약 작성자) 구현 → 비작성자 검토 |
| 3 | **GS-P03a 구현 계약**(S3-R4-1~5) | 제품 쓰기는 G-P12c 공개 뒤지만, 계약을 먼저 닫으면 공개 직후 착수할 수 있다. 보안 검토자 지정이 필요하다 | 작성: p9 또는 pA. 검토: 보안 관점 명시 |
| 4 | **G-P09a 재기준 준비 조사** | 임계 경로의 첫 대형 단위다. 다음 세 가지를 U2 공개 전에 끝내 두면 공개 직후 착수할 수 있다 | 조사(p9 또는 pA) |
| 5 | **G17-C-STAGE14 경우의 수 초안** | 6행 시험 전용이다. 시험 파일이 U2 25파일 안에 있어 실행과 공개는 U2 뒤다 | pA |
| 6 | **root 판정 묶음**(잔여 S3 9건, 아래) | 판정이 없으면 2단계의 main.py·ai_bridge.py 단위 범위를 정할 수 없다 | root |

**4번 준비 조사의 내용**
- readiness 문서 2개(미추적, b77cc10 기준)를 D28 이후와 U2 tree 기준으로 다시 맞춘다.
- U2 25파일과 겹치는 4개 src의 경계를 확인한다.
- UD-INSPECTOR-01의 각 안이 G-P09a 범위에 주는 영향을 정리한다.

**6번 root 판정 묶음(9건)**
- OBS-CF-1
- OBS-G12C-R2-1·2·3
- DEF-GS01-15a·R9S
- OBS-3·OBS-4
- DEF-P03-1 단위화

### 2단계: stack과 GS-P01c가 공개된 뒤

- **GS-P03c**(cli.py, b 뒤)와 **GS-P03a 구현**(content.py, G-P12c 뒤). 파일이 달라 병렬로 할 수 있다.
- **DEF-G16-GUIDE**(+OBS-3·4 판정분)(ai_bridge.py, G11b 뒤)
- **G-P13b-b**(a 공개 뒤)
- c-e·c-f 공개(HEAD를 다시 고정한 뒤)
- **G-P16b-2**(main.py, GS-P01c와 16b-1 뒤) → **main.py 잔여 S3 단위**(판정분)

### 3단계: U2가 공개된 뒤(임계 경로)

1. **G-P09a**. 이와 병렬로 G17-C-STAGE14, G-P08b 계약, GS-P06b 계약
   - G-P08b는 storage, GS-P06b는 recording이다. G-P09a와 겹치는 파일이 있으면 직렬로 한다[추론].
2. **GS-P11b**: main.py와 cli.py, G-P09a 뒤
3. **G-P09b**
4. **GS-P11c**와 **G-P10**
   - 둘 다 library.py를 쓰므로 직렬이다.
   - G-P10은 cli.py도 쓴다.
5. **G-P14a → G-P14b**
6. 병행할 수 있는 계약: GS-P07·GS-P08·GS-P09(G-P09a 뒤), G-P17b(사용자 결정 뒤)
7. **GS-P10**(마지막)

### 4단계: 범위 결정 뒤

"이후" 항목과 외부 게이트

## 5. 기록이 실제와 다른 곳(root 정리 참고, 이 조사에서는 고치지 않음)

### `assignments.md`

마지막으로 고친 commit은 `cf1e561`이고, 12-22 이후 공개된 9 commit 중 배정표를 고친 것은 없다.

**상태가 실제와 다른 행**

| 행 | 적힌 상태 | 실제 |
|---|---|---|
| `:118` PRIV-QTIMER | OPEN | 공개됨 |
| `:532` G12c | PLANNED | 공개 후보 |
| `:534` G13b | PLANNED | 6단위로 분할 |
| `:541` G16b | PLANNED | 계약 r3 |
| `:46` D27-PUBLISH | PENDING | 공개 cf1e561 |
| `:527` G11 | WORKING | G-P11a~d 공개 |
| `:542` G-P17c | CI 확인 중 | 미확인 |

- **행 자체가 없는 단위:** AUDIT, RECEIPT-02, CODEC, D28, GS-P01a/b/OBS1/X1, GS-P03 a/b/c
- 이 행들은 U2 문서 commit에 넣을 계획이다(`orch` root_todo).

### `orchestrator-current.json`

| 필드 | 현재 내용 | 문제 |
|---|---|---|
| `status` | "main ddbb909" | `base_head`는 8e4e533이다 |
| `base` | cf1e561 | 오래된 값 |
| `in_progress` | G04-F3-HOLD "PAUSED (Codex … 12-10)" | Codex 시기 내용 |
| `waiting` | D19 | Codex 시기 내용 |
| `next[0]` | | Codex 시기 내용 |
| `next[3]` | "PRIV-QTIMER-S3, G1U projection" | 둘 다 공개됐다 |
| `heavy_queue` | "p9 G-P13b-a mutants (granted)" | 07:52:43Z에 끝났다 |

### `v1-gap-plan.md`

- D27·D28 절이 공개 전 스냅샷에서 끝난다.
- 후속 push 표에 상태 열이 없다.
- `:78`의 "UI의 요약 후보 선택"은 이미 처리됐다(G-P12).

### `release-checklist.md:3, 61-63`

frozen smoke가 NOT_RUN으로 적혀 있다. 그러나 `product-results.md:41`과 `asg:563-569, 663`은 PASS다.

### 미추적 보류 문서

- `g10-export-split-cases.md:3`과 `g14-retention-diagnostics-cases.md:3`의 머리말이 "승인 대기"로 남아 있다. 그러나 `asg:526, 536`은 APPROVED(개정 포함)다.
- `g09a-readiness-review.md`와 `g09a-readiness-cross-review.md`는 b77cc10 기준이다(§4 1단계 4번).

### `s3-bundle-plan.md`

GS-P01과 GS-P03의 a/b/c 분할(GD-21, GD-P03-11)이 반영되지 않았다. 다만 분석 문서라서 고칠 대상이 아닐 수 있다[추론].

## 6. root에 올리는 결정 후보

1. **v1 범위 확정.** 아래 항목을 v1에 넣을지 정한다. 넣지 않는 항목은 quality-system:112에 따라 보류 기록(이유·담당·기한)을 남긴다.
   - "이후" 9항목(§2 E)
   - GS-P07~P10
   - GS-P04b
   - G-P17b
   - G09a 잔여 legacy
2. **G-P14a와 GS-P09의 선후.** content.py와 ai_bridge.py를 공유한다.
3. **main.py 잔여 S3를 한 단위로 묶을지와 그 위치**(제안: G-P16b-2 뒤, GS-P11b 전). 대상은 DEF-P03-1, DEF-GS01-15a·R9S, OBS-G12C-R2-2·3이다.
4. **G-P13b-a 공개 위치.** publish_order에 넣을 위치와, 8879446 위에서 사례 문서를 다시 쌓는 방법을 정한다.
5. **UD-INSPECTOR-01과 G-P17b 기본값.** 둘 다 사용자 결정이다. G-P09a와 G-P17b의 범위가 이 결정에 달려 있으므로, U2 공개 전에 요청해 두기를 권한다.

## 7. 미확인

- **원격 CI 결과:** 7a849e2, 8a11ecf, e010f0a, 8879446, 167ceb5, 18f9ca0, 9135500. gh로 조회하지 않았다.
- **G-P06b G06R-10(S3)의 처리 여부.** `asg:521`에 "G-P07 착수 전에 처리. READY…"까지만 있다.
- **G-P11a 검토 S3 G11R-01~07이 모두 닫혔는지.**
- **GD-P01 WORKING 행의 현재 상태.**
- **G-P08b와 GS-P06b의 파일 집합.** 문서에는 "미정"이다.
- **기록만 있고 배정 위치를 확인하지 못한 것:** `orch` next[3]의 "G1U projection" 후속 내용, PRIV-QTIMER-OBS-01, OBS1의 `desktop.close` 재발생 위험, basis_a11y 영수증 수명 HEAVY 측정
- **OBS-3·OBS-4 선대입이 8a11ecf에 남아 있다는 하위 에이전트 보고.** 작성자가 다시 확인하지 않았다.
- **3.11 실측 없음.** 이 조사는 시험을 실행하지 않았다.
