# STG-TORN-01 찢긴 staging descriptor의 journal 복구 검토

녹음 chunk를 봉인(seal)하는 `ChunkWriter._prepare`가 staging `descriptor.json`을 연 뒤 fsync하기 전에 crash하면, journal과 PCM은 이미 sync되어 있는데 descriptor만 비거나 찢긴다. 지금까지 복구는 이 descriptor를 검증하다 실패해 그 staging을 `INVALID_STAGING`으로 두었고, 미완료 세션을 확정하면 그 chunk가 빠진 채 FINALIZED가 됐다. 이 단위는 `Library._staging_prefix` 한 곳을 고친다(import 2개 포함 +16/−1). 권위 없는 staging descriptor의 bytes를 `strict_json`이 거부하면(크기 초과, 잘못된 JSON, 객체 아님) descriptor가 없는 것과 같이 보고, 검증된 journal prefix에서 그 chunk를 복구한다. 파싱된 descriptor는 `schema_version`이 지원 최고 버전(1)보다 큰 정수(bool 아님)일 때만 거부한다. 경로 검사, 안전 열기의 거부, 읽기 `OSError`는 지금처럼 거부다. descriptor 값은 재구성에 쓰지 않는다. 찢긴 descriptor를 포함한 staging 원본 세 파일은 bytes·mtime이 바뀌지 않고 제자리에 남는다. 이미 확정된 세션의 과거 손실은 되돌리지 않고 분류만 고친다. 녹음 경로는 바뀌지 않는다.

이 문서는 비작성자 구현 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 계약: rcy-claude-pb가 계약 r1을 썼다(root 배정 r121). 계약 검토는 rcy-claude-p9 R1(ACCEPTABLE S3 2)이고, 판정 r1이 계약을 받았다. 그 S3 2건과 GS-P08 판정 r4의 버전 규칙(지원 최고 버전보다 큰 정수만 미지원, 0 이하 정수·bool·비정수는 형식 불량으로 salvage)은 구현 작성자가 코드보다 먼저 쓴 경우의 수 봉인본에서 닫았다.
- 구현 작성자는 rcy-claude-pa다(root 배정 r138·r141·r147).
- 구현 검토 R1: rcy-claude-pb(계약 작성자, 구현 작성자 아님)가 r1을 검토했다. CHANGES_REQUESTED, S3 1건(PB-STG-01: 행이 복구 결과의 warnings를 보지 않아, 찢긴 descriptor에만 새 warning을 더하는 검토 변이 PB-W가 29행을 모두 통과한다)이다. 제품 변경은 요구하지 않았다.
- 판정 r2: 복구 갈래 행(T, 복구 갈래 P, F2, J1)에서 warnings를 손 literal로 단언하고, PB-W를 변이 MT-14로 더해 죽음을 보인다.
- 구현 재확인 R2: rcy-claude-pb가 r2를 재확인했다. ACCEPTABLE, S3 0이다. MT-14는 warnings 단언에서 11행으로 죽는다. 판정 r3는 구현을 받고, U2가 main에 들어간 뒤 공개하게 했다.
- R2 관찰 O-1(SB-6의 "새 detail 0" 갈래가 행에 묶이지 않아 검토 변이 PB-D가 산다)은 공개를 막지 않으며, 판정 r3로 후속 STG-TORN-01-FU에 넘겼다. 판정 r4가 그 FU를 받았고, FU는 이 commit 뒤에 따로 공개한다. 이 commit의 사례 문서 근거 줄(4~5줄)은 작성자가 쓴 그대로다. 그 줄이 판정 r3와 pB R2를 가리키도록 고치는 일도 판정 r4에 따라 FU가 한다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(U2 R25 gate `813f35b` tree + 후보): BASE `library.py` + 새 시험은 19 FAIL / 10 PASS(정정 부록 예상과 같음), 후보 새 모듈은 LF ×3·CRLF 29/29, ruff·format·mypy 통과다. HEAVY(root r147): 변이 CONTROL 29 passed, MT-1~8·MT-10~14의 13개 KILLED다. MT-9는 key 검사가 파싱 보호 구간 안에 들어가 등가이고, 같은 검사를 구간 밖에 둔 MT-9b는 P6 1행에서 KILLED다. 회귀 12파일은 LF·CRLF 각 2,100 passed다. 재확인자는 BASE 19/10, 후보 LF·CRLF 29/29, MT-14 11행 실패, MT-9 생존(등가)과 MT-9b P6 실패를 재현했다.
- 작성자·검토자 실행은 모두 U2 R25 gate `813f35b`에서 했다. 바꾸는 `library.py`의 blob은 `813f35b`, U2 공개 commit `d11b5ae`, 이 commit의 부모에서 같다(`5613406cfd`). U2 공개 commit 위의 재실행은 하지 않았고, 이 commit의 CI가 정확 tree를 다시 돌린다.
- 공개 bytes는 pB R2가 재확인한 판과 같다(`library.py` `158b48a4…`, 시험 `d103f1e8…`, 사례 문서 `bb4c1b8e…`). `library.py`는 R1 판과도 같고, 시험과 사례 문서는 R1 뒤에 바뀌었다.
- 한계: 실디스크·전원 장애는 자동 검증하지 않았다. 실제 자식 process crash와 합성 bytes로 흉내 냈다.

- 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/stg-torn-01/review-pb-r1/report.md` SHA256 `611d96f374601825416de8d73fc12239d5c8a8f7bbfdd7c36b85d6d60aa6ca7c`.
- 구현 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE): `build/stg-torn-01/review-pb-r2/report.md` SHA256 `8f11959f549ba52c8732f4b2826e1095197b05d22ff415f152ef1b9bf853fd5f`.
- 작성자 증거와 판정: `build/stg-torn-01/report.md` `850a6941cd332a1ba5a3c49bff5cfdbab7ed908601d99d2ccb60f55fda9bb415`, `build/stg-torn-01/spec-exact3-stg-torn-01.json` `dc1b3241a5026620745bc4c6d2054aea94a6cee646e3da1262da266ab27a9d66`, `build/stg-torn-01/case-space.md` `a3ea4fc651a819164e1269df0adf112fc6e4b938aa4b1dd5b098895861950e8a`, `build/stg-torn-01/case-space-addendum-r1.md` `78a11b270d3022efdba7fe09b72111103e9cddbcc932cd24bcbbf491a3c6f798`, `build/stg-torn-01/case-space-addendum-r2.md` `6106fb87176da041526c6976166cadfd83cd7730cd9eebfc3a4b69f8df234f13`, `build/stg-torn-01/mutants-result.json` `c38060bcdc51bf2aec462339c37cf490f9013a58aae39ec080b782e6300daa52`, `build/stg-torn-01-contract/r1/contract.md` `5f2cd41643ac9652b511bed57b8dc87853ef31df94b80c83bf0547f6f67a6119`, `build/stg-torn-01-contract/review-p9-r1/report.md` `d533e03da39686e6ed684bfe8da731fd701e5147412659f80700ef5d82f3e29a`, `build/stg-torn-01-contract/decisions-r1.json` `5f0750776dd748ffcc4751f121598281855f09bbfa4723a45663b66a60082438`, `build/stg-torn-01-contract/decisions-r2.json` `65c6eebf78ca69d7dab2ec3b34f8dd7e14fdc98c6c4a9bd0c87fca1249467c15`, `build/stg-torn-01-contract/decisions-r3.json` `27d2945ce23e29bcc78d54e236aac36bfcd84ac0d22315241faf44d95e443087`, `build/stg-torn-01-contract/decisions-r4.json` `7e60efde8675c7776d8d3c9d15a5a39ff4b29bda7f3173b160e22bc424bd6d8a`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/storage/library.py `158b48a4c7233748c582e5dbc9e02383a7b958a03998009bc265b73ce94948a5`
  - tests/integration/test_stg_torn_01_recovery.py `d103f1e84c2c9a49133ff18eae5c8cc159092733753f160c6766445bf80cd277`
  - docs/testing/stg-torn-01-cases.md `bb4c1b8ebfe7e1b7c34286d05d2ecaa30198e231e5eecf2fcaa38ab4e9d72eb5`

## 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED

# STG-TORN-01 구현 비작성자 검토 r1(pB)

- **배정:** root r140. 구현 작성자 rcy-claude-pa, 검토 rcy-claude-pb(계약 작성자이고 구현 작성자 아님). 자기 최종 승인 아님.
- **대상:** `build/stg-torn-01/`

  | 파일 | sha256 앞 16 | 비고 |
  |---|---|---|
  | `case-space.md` | `a3ea4fc6` | 봉인 |
  | `case-space-addendum-r1.md` | `78a11b27` | |
  | `heavy-request.md` | `3d0dfc18` | |
  | `candidate/src/recoryn/storage/library.py` | `158b48a4` | |
  | `candidate/tests/integration/test_stg_torn_01_recovery.py` | `3c143a89` | |
  | `candidate/docs/testing/stg-torn-01-cases.md` | `3b9db776` | |
  | `diffs/library.py.diff`, `mutants/MT-1~13.json`, `tools/` | — | |

  - 보고서는 HEAVY 뒤에 나온다.
- **근거:**
  - 계약 r1 `build/stg-torn-01-contract/r1/contract.md`
  - p9 검토 `review-p9-r1/report.md` `d533e03d`
  - 판정 `decisions-r1.json` `5f075077`
  - GS-P08 `decisions-r4.json`(버전 규칙)
- **BASE:** U2 R25 gate `813f35b`
- **판정:** S3 1건(PB-STG-01)이다. 제품 변경은 필요 없다. 시험 단언 보강과 변이 하나다. 남은 조건은 HEAVY 결과(변이 13 + 회귀 12파일 LF·CRLF) 확인이다.

## 1. 배정 항목별 판단

| 항목 | 판단 | 근거 |
|---|---|---|
| `_staging_prefix`: 파싱 실패·권위 없는 결함 → journal salvage | **맞다** | 후보 diff는 `_staging_prefix` 한 곳 13줄 + import 2다. 열기·읽기(`open_file(…, "rb")`, `read(MAX_JSON_BYTES + 1)`)는 try 밖이고 `strict_json`만 감싼다. BASE `strict_json`(`_safe.py:73-87`)은 크기 초과·`ValueError`·`UnicodeError`·`RecursionError`·객체 아님을 모두 `ValidationError`로 낸다. 그래서 try는 정확히 "읽은 bytes의 파싱 실패"만 잡는다(SB-1). 후보는 BASE `read_json`(`:173-175`)과 같은 열기·한도를 쓴다 |
| 지원 밖 정수 버전만 거부 | **맞다** | `type(version) is int and version > SCHEMA_VERSION`(BASE `SCHEMA_VERSION = 1`). bool은 `type(...) is int`에서 빠지고, 0·−1·문자열·누락·비객체는 salvage다. GS-P08 decisions-r4 규칙과 같다(SB-3) |
| 원본 bytes·mtime 불변 | **맞다** | descriptor는 `"rb"`로만 연다. salvage 경로(`_salvage`)는 바뀌지 않았다. 모든 행이 staging 세 파일의 sha256·`st_mtime_ns`를 전후 비교한다(MT-4가 지킴) |
| salvage 조건이 기존 `_salvage`와 같고 descriptor 값을 쓰지 않음 | **맞다** | `_salvage`·`_recovery_id`·채택 규칙은 바뀌지 않았다. descriptor에서 읽는 값은 `schema_version` 하나이고, 판정에만 쓴다. P2(값이 journal과 다른 v1)와 MT-7이 지킨다 |
| FINALIZED 세션 분류 | **맞다** | `_finalized_staging`도 같은 `_staging_prefix`를 부른다(`:4514`). Z1이 `CANDIDATE_NOT_ADOPTED`, `FINALIZED_STAGING` 유지, 쓰기 0을 단언한다(MT-6이 지킴) |
| 읽기 `OSError` 처리 | **맞다** | 열기·`read`의 `OSError`와 `open_file`의 안전 거부는 try 밖이라 지금처럼 `INVALID_STAGING`이다. I1(`PermissionError`)·I3("File changed during open")이 지킨다. 실제 하드링크는 세션 검사가 먼저 `INSPECTION_UNSAFE`로 거부한다(부록 r1, I2). 확인했다 |
| 녹음 경로 무영향 | **맞다** | `_staging_prefix`의 호출자는 `_salvage`(`:4449`)와 `_finalized_staging`(`:4514`)뿐이다(복구 전용). `ChunkWriter`·`chunks.py`는 바뀌지 않았다. diff의 BASE 대비 변경은 17줄이다 |
| 새 행의 BASE FAIL·후보 PASS | **재현됨** | §2 |
| oracle 독립 | **맞다** | 내용은 블록 표 손 기대(sha256은 `hashlib`). recovery id는 형식(`recovered-` + 40 hex)·원래 id와 다름·반복에서 같음만 본다. 카탈로그는 raw SELECT, staging은 전후 지문, K는 실제 자식 process `os._exit`다. `intended()`가 제품 `ChunkDescriptor`를 쓰는 것은 입력 구성이다. K의 `want` 비교도 손 기대(`expected()`) 비교와 함께 있다 |
| 변이 계획 | **대체로 맞다** | 13개 모두 봉인 §4의 자리를 정확 치환한다(span 1회). 표본 둘을 돌렸다(§2). **빠진 것 하나가 PB-STG-01이다** |

## 2. 독립 재현(가벼운 실행만)

### 2.1 도구

- **위치:** `review-pb-r1/tools/`

  | 파일 | sha | 하는 일 |
  |---|---|---|
  | `build_tree.py` | `d4709c60` | `git -c core.autocrlf=false archive 813f35b` → 후보 3파일 sha 단언 → 덮기(base는 BASE `library.py` 유지) → 변이 정확 치환 → CR 0 단언 → CRLF |
  | `run.sh` | `977c04f2` | L34, import 출처 단언, `-W error::ResourceWarning`, junit |
  | `test_pb_review_st1.py` | `6ffa9da7` | 검토용 probe 시험. 제품 무관 |
  | `PB-W.json` | `a49a75ec` | 검토 변이 |

- **변이 정의:** 작성자의 `mutants/*.json`은 데이터로만 읽었다.
- **L34:** RAM 14.1 GB / 커밋 8.8 GB, 시험 프로세스 1개씩

### 2.2 결과

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| BASE + 새 모듈 | 19 failed / 10 passed. PASS는 P1·P2·P3·P6·A1·I1·I2·I3·J2·J3이고, 부록 r1 예상과 같다 | `base-new` |
| 후보 LF / CRLF | 29/29 / 29/29 | `cand-new`, `cand-new-crlf` |
| 변이 MT-10(try가 `open_file`까지) | 1 failed: **I3** → KILLED(기대 행) | `mt10` |
| 변이 MT-11(첫 기록 session 확인 제거) | 1 failed: **J2** → KILLED. 다른 세션 s2의 블록이 s1로 복구됐다(`recovered` 1). heavy-request의 "생존 가능" 예상과 다르다 | `mt11` |
| 검토 probe ST-1(복구 결과 전체가 descriptor 없음과 같은가) | 후보 8/8, BASE 0/8 | `cand-st1`, `base-st1` |
| **검토 변이 PB-W**(파싱 실패한 descriptor일 때 새 warning `DESCRIPTOR_UNREADABLE`을 더함) | **작성자 모듈 29/29 통과(생존).** 검토 probe는 5 failed(T1·T3·T5·T6·T7) | `pbw-new`, `pbw-st1` |
| ruff check / format --check(후보 2파일) | 통과 / 통과 | — |

## 3. 지적

### PB-STG-01(S3, 수정 요청): SB-6·ST-1("결과는 descriptor가 없는 경우와 같다, 새 warning·detail 0")이 행으로 묶여 있지 않다

- **봉인과 문서:**
  - 봉인 `case-space.md` SB-6: "찢긴 descriptor는 결과에 표시하지 않는다(새 warning·detail 0)"
  - 계약 ST-1과 사례 문서 20행: "결과는 descriptor가 없는 경우와 같다"
- **시험:** `assert_recovered`는 `INVALID_STAGING` 부재, staging detail의 (kind, status), 내용, 지문만 본다. warnings 목록 전체와 detail의 나머지 필드는 보지 않는다.
- **결과:** 찢긴 descriptor에서만 새 warning을 더하는 변이 PB-W가 29행을 모두 통과해 살아남았다. 검토 probe(결과 전체를 descriptor 없음과 비교)는 그것을 잡는다. 후보 제품 자체는 ST-1을 만족한다(probe 8/8).
- **고칠 것(제안):**
  - T·P(복구 갈래)·F2·J1 행에서 warnings를 손 literal로 단언한다. 정상 복구는 `[]`(probe에서 확인), J1은 `["STAGING_TAIL_NOT_ADOPTED"]`, F2 두 번째는 `[]`이다.
  - 또는 같은 고정물의 descriptor 없음 run(A1)과 결과 전체를 비교한다(root 경로 정규화. probe `test_pb_review_st1.py` 방식).
  - PB-W를 변이 MT-14로 더해 실행으로 KILLED를 보인다.
- 제품 변경은 필요 없다.

## 4. 관찰(차단 아님)

- **O-1 고정물 문구:** 봉인 §3 공통 장치는 "`abort()` 없이 남긴다(writer는 닫음)"인데, 시험 `staging()`은 `writer.abort()`를 부른다. `abort()`는 staging을 남기고 핸들만 닫는다. 시험이 두 파일 존재를 단언하므로 동작은 같다. 사례 문서나 부록에 한 줄 맞추기를 권한다.
- **O-2 GS-P08a 경계:** 거부 조건이 `version > SCHEMA_VERSION`이다. GS-P08a가 지원 집합을 {1, 2}로 넓힐 때, `SCHEMA_VERSION`이 "지원 최고 버전"이 아니라 "writer 버전"으로 남으면 의미가 갈라질 수 있다. GS-P08a가 이 갈래를 사전 거부로 바꿀 때 비교 기준을 "지원 집합의 최댓값"으로 적기를 권한다(계약 §6).
- **O-3 MT-11 예상:** heavy-request는 MT-11 생존 가능성을 적었다. 실제로는 J2가 잡는다. 확인 첫 기록의 session 검사를 지우면 다른 세션 블록이 채택된다. HEAVY 결과에서 같은 값이 나오면 그 문장을 고치면 된다.

## 5. 남은 조건

- HEAVY 묶음 1(변이 13, PB-STG-01을 반영하면 14)과 묶음 2·3(회귀 12파일 2,100행 LF·CRLF)의 결과
- 작성자 보고서(REVIEW_READY)와 spec
- U2 공개 commit 위 재정렬(BASE `813f35b`는 gate tree)
- 실디스크·전원 장애 비자동 검증(계약 §7 한계 그대로)

## 6. 운영

- 하위 에이전트 0, Workflow 0
- **쓰기:** `build/stg-torn-01/review-pb-r1/`(report, tools, runs)과 scratchpad `stgr/`(지움)뿐이다.
- Git 쓰기·자동 메모리 쓰기·공유 src/tests/docs 쓰기 없음. 미추적 보류 4건은 그대로다.

## 구현 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE — STG-TORN-01 r2 재확인(rcy-claude-pb, R1 검토자, root 배정 r155) / OPEN S0 0 · S1 0 · S2 0 · S3 0. PB-STG-01은 판정 r2대로 닫혔다. 복구 갈래 행이 warnings를 손 literal과 정확히 비교하고, MT-14(= PB-W)는 그 단언에서 11행으로 죽는다. 재현: BASE 19 FAIL / 10 PASS, 후보 LF·CRLF 29/29, MT-14 11 failed, MT-9 생존(등가 판정이 맞음), MT-9b P6 1행. 막지 않는 관찰 2건이 있다. 그중 O-1: SB-6의 "새 detail 0" 갈래는 아직 행에 묶이지 않아, 검토 변이 PB-D가 산다. 검토자 판정이며 최종 승인 아님

# STG-TORN-01 r2 재확인(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r155. 구현 작성자 rcy-claude-pa, 재확인 pB(R1 검토자) |
| 대상 | `build/stg-torn-01/report.md` `850a6941cd332a1b`(REVIEW_READY) |
| 근거 | 내 R1 `review-pb-r1/report.md` `611d96f3`(PB-STG-01), 판정 `build/stg-torn-01-contract/decisions-r2.json`, 부록 r2 `case-space-addendum-r2.md` `6106fb87` |
| 후보 | `library.py` `158b48a4`(R1과 같은 bytes, 제품 변경 없음), 시험 `d103f1e8`(r1 `3c143a89`에서 바뀜), 사례 문서 `bb4c1b8e`. `sha256.txt`·spec과 같다 |
| BASE | U2 R25 gate `813f35b` |

## 1. 판정 r2 항목

| 판정 r2 요구 | 확인 | 근거 |
|---|---|---|
| T·P(복구 갈래)·F2·J1 행에서 warnings를 손 literal로 단언(정상 `[]`, J1 `["STAGING_TAIL_NOT_ADOPTED"]`, F2 두 번째 `[]`) | **충족** | `assert_recovered`가 `result["warnings"] == list(warnings)`로 정확히 비교한다. 기본값 `()`, J1은 `("STAGING_TAIL_NOT_ADOPTED",)`를 넘긴다. 복구 갈래 T1~T7·P1·P2·P4~P8·A1, F2 첫째, J1, K1·K2가 이 함수를 쓴다. F2 둘째는 `second["warnings"] == []`다. 손 literal이고, 제품에서 유도하지 않는다 |
| (부록 r2) staging detail의 `frames`·`tail_bytes`를 손 값과 비교 | **충족** | `(detail["frames"], detail["tail_bytes"]) == (4 * len(seqs), tail)`, J1은 `(8, 8)` |
| PB-W를 MT-14로 더하고 KILLED를 보임 | **충족** | `mutants/MT-14.json`의 두 치환은 내 `PB-W.json`(`a49a75ec`)과 글자까지 같다(id·기대 문구만 다름). 작성자 결과 11행(T1~T7, F2, J1, K1, K2)이 부록 r2의 기대와 같고, 내 재현도 같다 |

- **재현(MT-14):**
  - 11 failed / 18 passed. 실패 행은 T1~T7, F2, J1, K1, K2다.
  - 실패 위치는 모두 `assert_recovered`의 warnings 단언이다. 메시지는 `AssertionError: assert ['DESCRIPTOR_UNREADABLE'] == []`다.
  - R1에서 29/29로 살았던 같은 변이가 이제 죽는다.
- **분모·BASE:** 29행, BASE 19 FAIL / 10 PASS다. 부록 r2의 "바뀌지 않음"과 같고, 재현도 같다.

## 2. 함께 확인한 것

- **MT-9 등가(작성자 판정):** 맞다.
  - MT-9는 key 집합 검사를 파싱 보호 구간 `try: version = strict_json(raw).get(...)` 안에 넣는다. 그래서 그 `ValidationError`가 `except ValidationError: version = None`에 잡혀 salvage가 된다.
  - 후보도 v1 + 여분 key를 salvage하므로, 모든 입력에서 결과가 같다.
  - 재현: MT-9 29 passed. 보호 구간 밖에 둔 MT-9b는 P6 1행(`assert result["recovered"] == 1`)에서 죽는다(1 failed / 28 passed).
- **작성자 HEAVY 기록 대조:**
  - 회귀 LF `heavy-reg-a-lf` 1,585 + `heavy-reg-b-lf` 515, CRLF `heavy-reg-a-crlf` 1,585 + `heavy-reg-b-crlf` 515. 각각 2,100 passed이고, `nodes/regress.json`은 12파일이다.
  - CONTROL 29 passed, `mutants-result.json` killed 13이다.
- **제품 bytes:** `library.py`는 R1과 같다. 그래서 R1의 제품 판단(파싱 실패만 salvage, 지원 밖 정수 버전만 거부, 원본 불변, 녹음 경로 무영향)은 그대로다.

## 3. 관찰(차단 아님)

- **O-1(SB-6의 detail 갈래):**
  - 봉인 SB-6과 사례 문서 20행은 "찢긴 descriptor는 결과에 표시하지 않는다(새 warning·detail 없음). 결과는 descriptor가 없는 경우와 같다"고 적는다.
  - r2 행이 묶는 것은 warnings, staging detail의 `(kind, status)`·`frames`·`tail_bytes`다. detail의 나머지 key나 새 key는 보지 않는다.
  - **검토 변이 PB-D**(`tools/PB-D.json`): 찢긴 descriptor일 때 staging detail에 `"descriptor": "UNREADABLE"`을 더한다. 결과는 **29 passed(생존)**다.
  - 판정 r2는 "warnings 손 literal" 또는 "결과 전체를 A1과 비교" 가운데 하나를 요구했고, 작성자는 앞의 것을 택했다. 그래서 판정상으로는 닫혔다.
  - 문서의 "결과는 descriptor가 없는 경우와 같다"를 행으로 지키려면, 나중에 staging detail dict 전체를 손 literal(`kind`·`source` 정규화·`status`·`chunk_id` 형식·`frames`·`tail_bytes`)로 비교하거나 A1과 비교한다. 문장을 지금 시험 범위에 맞춰 줄여도 된다.
- **O-2:** F1(`finalize_unfinished`)과 Z1(FINALIZED 분류)은 아직 warnings를 포함 여부로만 본다(`"INVALID_STAGING" not in`, `"FINALIZED_STAGING" in`). 판정 r2 범위(T·P·F2·J1) 밖이라 문제 삼지 않는다. 다만 그 두 경로에서만 새 warning을 더하는 변이는 지금 행으로는 잡히지 않는다[판독. 실행하지 않음].

## 4. 실행(이 PC, `git archive 813f35b` + 후보 overlay, import 출처 단언, `-W error::ResourceWarning`)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| BASE(BASE `library.py` + 새 시험) | 19 failed / 10 passed | `base` |
| 후보 LF / CRLF | 29 passed / 29 passed | `cand`, `candcr` |
| MT-14 | 11 failed / 18 passed(T1~T7, F2, J1, K1, K2, warnings 단언) | `mt14` |
| MT-9 / MT-9b | 29 passed(등가) / 1 failed(P6) | `mt9`, `mt9b` |
| PB-D(검토 변이) | 29 passed(생존, O-1) | `pbd` |

- **자원:**
  - 가벼운 실행(L34)이다. RAM 7.1~7.4 GB, 커밋 4.2~4.6 GB였고, 각 실행은 11초 이하였다. pytest는 한 번에 하나씩 돌렸다.
  - GS-P09a HEAVY 구동기는 커밋 6 GB 미만(L35)이라 첫 묶음 전에 대기 중이었다. 겹치지 않게 그 대기 중에 구동기를 멈추고(묶음 0개) 이 재현을 했다. 끝난 뒤 다시 띄운다.
- **도구(`tools/`):**
  - `build_tree.py` `9d0a0a2f`: R1 생성기에서 시험·문서 hash만 r2로 바꿨다.
  - `run.sh` `5f1bd334`
  - `PB-D.json` `1bb88daa`
- 작성자 `mutants/*.json`은 데이터로만 읽었다.

## 5. 미검증

- 회귀 12파일 LF·CRLF 재실행(작성자 HEAVY 기록만 대조)
- U2 공개 commit 위 재정렬과 재실행(root r147: 공개 뒤)
- 실디스크·전원 장애(계약 §7 한계)

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/stg-torn-01/review-pb-r2/`와 scratchpad(끝나고 지움)뿐이다.
