# G-P09a a-2a 검토 기록

- 단위: G-P09a 물리 형식 2의 a-2a(봉인 186행). 일반 생성자의 형식 gate, 등록된 물리 2를 관리 쓰기 0으로 열기, 새 `recoryn.maintenance`(타입·P1/P2 판정·분류), `inspect_current`(TEMP 진단 사본, source 쓰기 0), 삭제 이력 공용 규칙, JobStore 경로 검사(UNSAFE_PATH)를 더한다. 작성 rcy-claude-pa, 공개 root rcy-claude04.
- 주요 판정(a-2 r1~r14): ID-01·04·05는 a-2b로, `recoryn.maintenance`와 의존 간선 store·security → maintenance·jobs → security, security 거부는 `UNSUPPORTED_SCHEMA`, 등록 물리 2는 그 store의 role 구성요소가 등록 profile에 있을 때만 REGISTERED(r7), security `connect`의 role 기본값 None(r8), 배치 C non-G1U legacy는 INDETERMINATE(r5).
- 동작 변경:
  - 기존 형식(물리 0/1)은 아래 설계된 예외 하나를 빼면 일반 생성자 결과와 곁 효과가 BASE와 같다. 검토자가 실측한 13칸은 LEGACY·FUTURE3·CORRUPT와 security 표만 부분인 S×PARTIAL이고, 물리 0/1 전체를 실측한 것은 아니다.
  - 예외: library 파일이 P1(GS11 `storage.projection` 8 object 중 일부만 있거나, 8개가 모두 있어도 모양이 틀림) 또는 P2(투영은 정확하나 `capture.health` 5 object가 없거나 일부만 있음)이면(정의는 a-2 설계 r2 §2.4.2와 `recoryn.maintenance`) 일반 생성자가 이제 bootstrap 쓰기 전에 거부하고 DB 주 파일 bytes는 바뀌지 않는다(봉인 D의 L·P·C×PARTIAL 칸). 형식 검사 앞의 `mkdir`·`.writer.lock` 같은 곁 효과는 BASE와 같다(SD-A9). 배치 C처럼 security store가 같은 파일을 쓰면 security 생성자도 그 파일을 거부한다. 이 정의 밖의 경우(health 5개가 모두 있고 모양만 틀림, 투영 없이 health 일부)는 BASE와 같다.
  - security 표만 부분인 파일(S×PARTIAL)은 BASE와 같다. 봉인 fixture(`security_cost_usage_events` 하나 삭제)에서 ConsentStore는 열되 빠진 표를 다시 만들지 않고, CostLedger는 `LEDGER_ROLLBACK_DETECTED`로 거부한다(봉인 추록 r1 R1-4의 BASE probe).
  - JobStore는 이제 UNC·`\\?\` 경로를 `UNSAFE_PATH`로 거부한다. 물리 2 파일은 a-3 migration 전에는 현장에 없다.
- 시험: 봉인 186행 + 보강·감사 = test_migration_backup 227 node. HEAVY(작성자, r3 최종 제품 bytes): 회귀 45 모듈(봉인 38 + security 6 + 새 모듈) LF·CRLF 각 11081 passed, 변이 39 중 38 KILLED, MAG-14는 r4가 행을 보강해 KILLED(검토자 실행). 검토자 실행: test_migration_backup 227, test_cost_cap 890, security 76 passed.
- 부모: `c2059556`. `93ea258b`와 부모 사이 commit(64af9192, 15ccbc20, 1269917e, 13d92aad, 3c9440a4, f9f99cf5, f2c5057e, c2059556) 가운데 이 경로를 바꾼 것은 `library.py`(DEF-HISTORY-CLOCK-STEP)뿐이고, 3-way 병합(충돌 0)으로 합쳤다.
- 다시 공개: 처음 공개한 `8b794f4e`(부모 `f2c5057e`)는 문서 검토 r1이 옛 형식 호환 문구를 과장으로 짚어 버렸고(판정 a-2 r12), 둘째 `d741444e`(부모 `c2059556`)는 root가 고친 문구가 security 부분 파일 동작을 봉인 추록 전 문구로 잘못 적어 버렸고(판정 a-2 r13), 셋째 `73a975e6`(부모 `c2059556`)는 그 동작을 봉인 fixture 밖까지 넓혀 적어 버렸다(판정 a-2 r14). 세 검토 사본은 아래 끝의 셋이다. 이 commit은 같은 a-2a 파일 bytes에 문구와 표제만 고쳤다.
- 미검증: 공개 inspector P1(사용자 결정 UD-INSPECTOR-01 대기), a-2b(ID-01·04·05 등), a-3 migration, Windows 실장비. 이 정확 tree의 전체 suite와 Python 3.11은 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/g-p09a/a2/decisions-r1.json` `fb6667219ec0d55c`
  - `build/g-p09a/a2/decisions-r2.json` `4794a18ab33ab15f`
  - `build/g-p09a/a2/decisions-r3.json` `6c1fd7212906ffab`
  - `build/g-p09a/a2/decisions-r4.json` `e3a03ed2051ac577`
  - `build/g-p09a/a2/decisions-r5.json` `b8095cc57dda4174`
  - `build/g-p09a/a2/decisions-r6.json` `9bd1654126df0105`
  - `build/g-p09a/a2/decisions-r7.json` `383e2be9a472acb0`
  - `build/g-p09a/a2/decisions-r8.json` `b4719cc9dbaaff32`
  - `build/g-p09a/a2/decisions-r9.json` `509970785ee32948`
  - `build/g-p09a/a2/decisions-r10.json` `bda8dc80c69e9a93`
  - `build/g-p09a/a2/decisions-r11.json` `02ef97f3740c5c66`
  - `build/g-p09a/a2/decisions-r12.json` `2220f8ee7361d328`
  - `build/g-p09a/a2/decisions-r13.json` `7ee7bbc0fbdac1c5`
  - `build/g-p09a/a2/decisions-r14.json` `e18fbf0cb2465f66`
  - `build/g-p09a/a2/seal/case-space.md` `c813ee1af91876f2`
  - `build/g-p09a/a2/seal/addendum-r1.md` `3a0665630ce6c635`
  - `build/g-p09a/a2/seal/addendum-r2.md` `5b792f322ae01d30`
  - `build/g-p09a/a2/seal/am4.md` `18922eda5563d530`
  - `build/g-p09a/a2a/r2/seal-addendum-r3.md` `fd5e0245c4cbc9a1`
  - `build/g-p09a/a2a/r3/seal-addendum-r4.md` `4cea6b8c5e4b92ad`
  - `build/g-p09a/a2a/r4/seal-addendum-r5.md` `9866cdcfc77368d7`
  - `build/g-p09a/a2a/r3/heavy-hv1.md` `f81d28026089e75b`
  - `build/g-p09a/a2a/r4/report.md` `d07185c5deae8fbf`
  - `build/g-p09a/a2a/r4/sha256.txt` `0df474b9db5e5d49`
  - 공개 `docs/testing/g09-migration-backup-cases.md` `d3b782baf1e355ab`
  - 공개 `src/recoryn/app/maintenance.py` `c30818c7af135abf`
  - 공개 `src/recoryn/content/store.py` `211325a8c54786d8`
  - 공개 `src/recoryn/jobs/__init__.py` `8eb34c8ca1f12181`
  - 공개 `src/recoryn/maintenance/__init__.py` `8696fb16b9301f00`
  - 공개 `src/recoryn/security/__init__.py` `4e8a2128d4df71e0`
  - 공개 `src/recoryn/security/_core.py` `2acf155d05bdc129`
  - 공개 `src/recoryn/security/consent.py` `ead4064c6355b6e6`
  - 공개 `src/recoryn/security/ledger.py` `071a7909c31cefff`
  - 공개 `src/recoryn/storage/deletion_history.py` `127e5fa40408a84f`
  - 공개 `src/recoryn/storage/library.py` `52d0d4f4dfc949fa` (병합)
  - 공개 `tests/g09a_layouts.py` `715a40da0a1db88b`
  - 공개 `tests/integration/test_migration_backup.py` `6879608738e3426d`

## a-2 설계 검토 r1(root 하위 검토자, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 3

> root 저장 메모: 하위 검토자(a-1을 본 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§2·§4 근거 서술은 요지만 옮겼다. 재현 산출은 같은 폴더의 `rerun/`이다. root 판정은 `build/g-p09a/a2/decisions-r1.json`이다.

# G-P09a a-2 설계 초안 비작성자 검토 R1(D06, 작성 rcy-claude-pa, 최종 승인 아님)

## 0. 대상·방법

- `build/g-p09a/a2/design/` — `design.md` `312e2fea`, `am4-draft.md` `58f1d463`, `tools/rows.py`·`overlap.py`, `work/` 5파일, `sha256.txt` 9개 OK.
- 기준: 계약 r3, 추록 A1·r2, 판정 r1~r9, `allocation.json`(a-2 311행), 정본 42e23f4 판, 사슬 a-1 `10820e2`·AM-3 `76f5c1d`·C4-LOCK `1872e6c`.
- 재현: `rows.py`는 "311, named 95, axis 216, missing 0", 산출 4개(rows.json `f57c8ee9`, rows-summary `7b035007`, overlap.json `f151b91b`, overlap.md `793894aa`)가 설계 사본과 바이트가 같다. RR2-01 목록은 git log로 다시 뽑았다.
- 시험 실행 0, 쓰기는 `review-root-r1/rerun/`뿐.

## 1. 행 311 — 정확

- ID 순서·family·rule·regression 차이 0, 고유 311. 묶음 D 160, B 33, AD 20, CT 16, I 15, C2-S 12, FX 10, O 8, HA 8, NW 6, REG 6, ID 5, ACK 4, C2-A 3, LEASE 3, OP 2. 회귀 단위 a-3 303, 없음 8.
- 축 216(D 160 = 배치 4 × schema 5 × hook 8, B 33 = L 6 + S·P·C 각 9, I 15, O 8)과 명명 95(정본 표 67 + 절 정의 28, FX 대응 포함)가 정본과 맞다.

## 2. 설계 정합

- 맞음: D-2 최소 읽기 hook, D-4 생성자 입장 gate를 `_bootstrap_write` 앞에, D-12 두 번째 입구 없음, D-9 code·phase·disposition·재시도 0, 계약 §4 gate·live 판정, §1.2 범위 밖.
- RR2-01 적용(8파일 재현, 합 18 + 8 + 4 + 4 = 34, 봉인 HEAD 재추출 규칙). RR1-05 문구 이어짐([S4] U2-04d oracle 2의 "녹음 쪽 손실 계수 0" 누락).
- **RA2-01(S2) UD-INSPECTOR-01:** 설계는 A안을 전제하지 않지만 C 분기의 a-2 몫이 빠졌다(계약 r3 §0.1 P-2 a-2 칸 "C일 때 필요(workflow 검사)", §5.2 C열: 정본 837~849 workflow 검사, P1 고유 +0~42행 C18·P12·E12). C이면 분모·SD-A1 분할·primary 파일이 바뀐다. 요청: 봉인 때 UD 상태 기록, C이면 workflow 검사 행·node의 하위 단위 배치, 봉인 뒤 결정이면 봉인 재개.
- **RA2-02(S2) PARTIAL 거부와 미분류 legacy:** D 표는 PARTIAL에서 일반 생성자 "거부·CREATE 0(M02)"을 적지만, 지금 생성자는 알려진 옛 profile의 빠진 표를 CREATE IF NOT EXISTS로 채운다(`library.py:350-432`, 미관리 0/1 호환). 부분 표만 거부하려면 profile 분류와 None 닫힘이 필요한데, a-1 봉인 SD-2(명명 legacy 오보고)·SD-3(무타입·L 계열 G1U 미분류)과 a-1 H22·H06(기대 None, H22 회귀 단위 a-2)이 설계에 0회 나온다. 그대로면 실제 legacy DB가 일반 생성자에서 거부되거나 M02가 생존한다. 요청: PARTIAL 판정 범위(정본 407행의 부분·틀린 GS11 파생 DDL과 알려진 component 집합의 엄격 부분집합 구분), None 처리, 호환 유지 회귀 행(미분류 legacy가 일반 생성자로 열리고 쓰기는 BASE와 같음), H22·H06 회귀 이어받기.

## 3. AM-4 초안 — 정확하고 최소

- 정본 511행(05P·05C) 불변, D-5 단언 셋(lock 생성 0, "사용 중 아님" 판정 0, 배타성 주장 0)을 P·C에 각각, 소속 05C a-2·05P a-3, 위치 a-2 첫 commit. [S4] "위 NW12 표"에 줄 번호(511).

## 4. 겹침

- 재실행이 표와 같다. R3 r5와 R1 seq-top이 `recording.py`·`library.py`의 해당 함수를 바꾸고 다른 a-2 runtime 13파일은 겹침 0. "R1 뒤 봉인"은 타당하다.
- **RA2-05(S3):** a-1 `10820e2`·AM-3 `76f5c1d` 사슬(a-2는 a-1의 `_format_open_versions`를 부르고 정본 append는 AM-3 → a-1 → a-2 순), 판정 r8·r9, R1 seq-top r4(runtime은 r3와 같고 isolation만 다름)를 반영한다. C4-LOCK과는 겹침 0.

## 5. Oracle·변이

- **RA2-03(S3):** FUTURE3에서 D-4 입장 gate와 형식 거부를 섞었다(지금 생성자는 형식 검사 전에 `mkdir`과 `.writer.lock` O_CREAT를 한다). 쓰기 기대를 entry별로(current-only 새 파일 0, 일반 생성자 DB bytes 보존·곁 효과 BASE와 같음) 나누고 형식 검사 앞당김은 별도 결정으로 둔다. "칸별 정확 기대는 봉인에서 현재 코드와 대조해 확정"은 기대를 정본 §8과 GS11 손 사실로 정하고 코드 probe는 차이 찾기에만 쓰게 고친다. B·O MAINTENANCE_BUSY 행에 phase·disposition NULL 단언(정본 1071, D-9).
- **RA2-04(S3):** I-10 자원 가운데 D permit만 MA-02로 덮인다. 유지보수가 drain 대기 중 root를 쥠(A2·A4 재획득, F2 게시 root → U2-04a·04b), `_sql_gates_lock`을 쥠(A3 → U2-04a), BUSY 뒤 자동 재시도(D-9) 변이를 더한다. 봉인에서 `MA-G*` 목록을 채운다.

## 6. 발견

| ID | 심각도 | 요청 |
|---|---|---|
| RA2-01 | S2 | UD-INSPECTOR-01 C 분기의 봉인 조건과 분기 계획 |
| RA2-02 | S2 | PARTIAL 판정 범위, None 처리, 호환 회귀 행, H22·H06 회귀 |
| RA2-03 | S3 | oracle 정밀성·독립성 |
| RA2-04 | S3 | root·gates·F2 보유 변이, 자동 재시도 변이 |
| RA2-05 | S3 | §0·§7 기준과 사슬 갱신 |
| — | S4 | U2-04d 손실 계수 0, AM-4 줄 번호 |

- 수락: 행 311 재현, RR2-01, RR1-05, AM-4, R1 뒤 봉인, SD-A2~A6 방향. SD-A1(분할)은 root 결정 사항(D-3·D-11의 3분할과의 관계, RA2-01이 C 분기에서 a-2a에 영향).

## 7. 미검증

- 시험 실행 0, 미분류 legacy 입력의 실제 분류 결과 미실행(RA2-02는 a-1 봉인 기록 근거), 같은 모델 검토.

## a-2 설계 재확인 r2(root 하위 검토자, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(R1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §2·§3 서술은 요지만 옮겼다. 재현 산출은 같은 폴더의 `rerun/`이다. root 판정은 `build/g-p09a/a2/decisions-r2.json`이다.

# G-P09a a-2 설계 r2 재확인 R2(D06, 작성 rcy-claude-pa, 최종 승인 아님)

## 0. 대상·방법

- `build/g-p09a/a2/design-r2/` — design `e9def44b`, am4 `18922eda`, report `71640bbb`, `tools/partition.py` `69b17b29`, `work/partition.{md,json}`, `sha256.txt` 6개 OK. 판정 a-2 r1 `fb666721`, R1 보고 `b246f813`.
- 설계 r1↔r2 diff, `partition.py` 재실행(출력만 `rerun/`), P2 역사 근거는 `git log -S`와 `git show 494342a:library.py`. 시험 실행 0.

## 1. RA2-01 — 닫힘

- 봉인 머리에 UD 상태 원문(42e23f4 `assignments.md` 98행 `PENDING_USER_P1_HOLD`)과 root-verdict `2d8bd6c4`, 이후 사용자 결정 sha를 적는다. 분모: PENDING·A·B 311, C 311 + k(0~42). C 행은 표면에 따라 a-2a(C0 결과), a-2b(입장·lock·actor), a-3(plan). 봉인 뒤 C 결정이면 봉인을 다시 연다. [S4] C 분기의 "`schema.py` 변경 0"은 가정이다.

## 2. RA2-02 — 닫힘, 실제 미분류 legacy에 안전

- 일반 생성자는 분류기의 None·INVALID를 거부 근거로 쓰지 않고 양성 증거로만 거부한다: P1(GS11 8객체 일부 또는 틀린 DDL), P2(GS11 전부 있는데 health 없음·일부), F2u, F2r, F3. 명명 profile의 엄격 부분집합(H18·H17·H07)은 BASE대로 채운다.
- P2 근거 검증: health 3표는 31bc88b(11-25), GS11은 494342a(11-26)에서 처음 나오고, 494342a 생성자는 둘을 한 `BEGIN IMMEDIATE…COMMIT`으로 만든다. GS11 DDL은 그 뒤 불변, c8b9833은 health DDL 불변. 정상 생성·crash로 "GS11만 있고 health 없음"은 생길 수 없다. F2u·F3는 BASE도 거부(동작 변화 0).
- None: 일반 생성자는 BASE대로 연다. `inspect_current`는 INDETERMINATE / SCHEMA_INSPECTION_UNAVAILABLE(SD-A7), 입장 0·쓰기 0.
- 새 행 PT-01~04, CP-01~05, NC-01(fixture는 a-1 손 literal), MA-24~29.
- 남는 위험(공개): S 배치 부분 security 표는 BASE대로 다시 만들어진다(M02-S, SD-A8, 현상 유지).

## 3. RA2-03·04·05 — 닫힘

- 03: current-only 모든 칸 새 파일 0·DB bytes 불변, 일반 생성자 거부 칸은 DB 주 파일 불변·곁 효과는 BASE gate 앞 집합(`library.py:331-337`), 형식 검사 앞당김은 SD-A9(기본 안 함), 기대 출처는 정본·GS11·NW·§10.2·a-1 H(probe 값은 기대로 옮기지 않음), BUSY 칸 phase·disposition None·입장 trace 1회.
- 04: MA-19(A2·A4 root), MA-20(F2 게시 root), MA-21(A3 `_sql_gates_lock`), MA-22(BUSY 뒤 자동 재시도), MA-23(phase·disposition 채움). [S4] MA-19를 자리별로 나누면 판별력이 분명하다.
- 05: 사슬 22efcfb → 76f5c1d → 10820e2 → 1872e6c, 봉인 HEAD 조건에 a-1 `_format_open_versions` 의존, 판정 r8 `0bc30ff6`·r9 `771fbf70`·a-2 r1 `fb666721`·R1 seq-top r4 `1c9bb67a` 해시 확인.

## 4. SD-A1 분할 — 정확

- 재실행 `partition.json` `8df343a2`·`partition.md` `541e155a`가 설계 사본과 같다. 311개 ID가 배분 순서대로 한 번씩: a-2a 189(D 160, I 15, NW 6, ID 5, C2-A 3), a-2b 122(B 33, AD 20, CT 16, C2-S 12, FX 10, O 8, HA 8, REG 6, ACK 4, LEASE 3, OP 2). 분모 밖 U2-01~03·10·PT·CP·NC는 a-2a, U2-04a~d·05~09·11·12는 a-2b. a-2a는 R1·R3와 겹침 0.

## 5. 후퇴 없음

- rows.json `f57c8ee9`와 311행 대응, RR2-01 34파일 규칙(commit마다 전체), RR1-05 문구(손실 계수 0 더함), AM-4 단언 셋, R1 뒤 봉인 모두 그대로.

## 6. 관찰과 root 결정 항목

- S4: C 분기 `schema.py` 0 가정, MA-19 분리, `NORMAL_STAMP_CORRUPT_JOURNAL` 일반 open을 "거부(BASE와 같음)"로 적었으나 BASE 동작을 probe로 확인해 문구를 맞출 것.
- root 결정: SD-A7(None → INDETERMINATE), SD-A8(S 배치 PARTIAL은 BASE대로, 대안 `schema.py` helper), SD-A9(형식 검사 앞당김 안 함), SD-A10(corrupt journal → QUARANTINED, 정본 147).

## 7. 미검증

- 시험·probe 실행 0(P2는 git 판독 근거), 실제 사용자 DB, 같은 모델 검토.

## a-2 봉인 확인(root 하위 검토자, root 저장 사본, 요약, 줄끝 정규화)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 확인자(a-2 설계 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 재현 산출은 같은 폴더의 `rerun/`, `probe-i5-rerun.json`이다. root 판정은 `build/g-p09a/a2/decisions-r3.json`이다.

# G-P09a a-2 봉인 확인(D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 `build/g-p09a/a2/seal/`: report `75ca643e`, case-space `c813ee1a`, seal.txt 13:13:30Z, am4 `18922eda`, `sha256.txt` 12개 OK. 판정 a-2 r1 `fb666721`·r2 `4794a18a`.
- 설계 r2와 일치: `rows.py`·`regression.py` 재실행 산출이 바이트까지 같다. 311행 a-2a 189 / a-2b 122, 분할 해시 `8df343a2`. SD-A7~A10 반영. UD 행이 `assignments.md:98`(5bf2dd2b)과 글자까지 같다(PENDING_USER_P1_HOLD), C 결정이면 봉인 재개 조항.
- 봉인 때 할 일 넷: §8 C 분기 `schema.py`-0 가정과 계약 파일 집합 변경은 계약 변경으로 올린다는 문장, MA-19를 19a(A2)·19b(A4)로 나눔(U2-04a 자원별 단언), I5 BASE probe 재실행 JSON이 봉인 것과 같음(열림 + 이력 UNAVAILABLE + journal bytes 불변, MA-30이 고정), 회귀 집합 38파일(18 + 12 + 4 + 4) 재현.
- AM-4는 `18922eda`와 같은 bytes, 최소 범위. 봉인 해시 일치, 봉인 시각 뒤 src·tests 변경 0.
- R1 반영 main: library·recording 바이트가 seq-top r4와 같고, R1이 바꾼 함수가 설계 가정과 같으며 a-2a 대상 함수·파일과 겹침 0. MAG site 줄이 HEAD와 일치.
- [S4] I5 probe의 이력 판정은 `defer_history=True` 생성자로만 쟀다. 시험(L·P·C)에서 두 생성자 모두 단언한다.
- [운영 알림] 검토자 importlib 실행이 `-B` 없이 pA 폴더 세 곳에 pyc를 남겼고 모두 지움(세 폴더 sha256 검사 OK).
- 미검증: probe는 배치 L의 Library 경로 한 번, P·C 배치·시험·변이 미실행, 같은 모델 검토.

## a-2a 코드 검토 r1(CHANGES_REQUESTED S2 3·S3 8, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 3 / S3 8

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·ID·심각도·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `my.diff` `d730b586`, `graph.py` `4b65659c`, `probe_side.py` `70ec3992`, `probe_profile.py` `d54255ba`, `probe_ro.py` `62c3ce26`, `logs/side-basetree.json` `d98855cb`, `logs/side-tree.json` `7dccefc9`, `logs/probe_profile.json` `2a411053`이다.

# G-P09a a-2a 비작성자 코드 검토 r1(D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 `build/g-p09a/a2a/`(후보 11파일, sha256.txt 일치), 기준 main `5bf2dd2b`, 봉인 `c813ee1a` + 추록 r1 `3a066566`·r2 `5b792f32` + `am4.md` `18922eda`, 판정 r1~r6. HEAVY(회귀 38, 변이 27)는 범위 밖.
- **순서:** 봉인 13:13:30Z → 판정 r4 13:46:03Z → 추록 r1 13:47:19Z → 후보 첫 생성 13:48:37Z(11개 모두 추록 뒤) → AQ-8 요청(pending 표시 예고) → 판정 r5·추록 r2 → 판정 r6 → JobStore 경로 검사 첫 실행 14:18:39Z. 분할 a-2a 186 / a-2b 125(차이는 ID-01·04·05의 commit뿐), 수집 node 209 = 봉인 186 + 보강 20 + 감사 2 + MAG 1. 정본은 append 전용.
- **제품:** Library gate는 lock·connect 뒤·bootstrap 앞(SD-A9), 물리 2는 `user_version=1` script 생략, 읽기 6곳 `not in _format_versions`(legacy는 BASE와 같음). Jobs·Content gate bootstrap 앞. security `connect`가 형식·P1·P2 → `UNSUPPORTED_SCHEMA`. maintenance 타입·code 7개 정본과 같음. `inspect_current`는 TEMP 사본, `-shm`이면 BUSY, source 쓰기 0. `check_path(..., lstat=None)` None 경로 = BASE, 기존 12곳 위치 인자, test_security 76 통과.
- **BASE 일치 실측:** LEGACY·FUTURE3·CORRUPT × L·S·P·C 12칸 + S×PARTIAL 13칸 모두 생성자 결과·곁 효과 파일 집합 SAME. 다른 칸은 설계로 바뀐 CURRENT2 4칸과 L·P·C×PARTIAL 3칸뿐.
- **import 그래프:** 새 간선 storage·jobs·content → maintenance, security → maintenance, jobs → security(`_core`), maintenance → schema, **app → maintenance·schema**(R1-08). 새 순환 0.
- **실행(5bf2dd2b + 후보 LF, 단일 모듈, commit 8.19~8.35 GB):** test_migration_backup 209, test_security 76, test_jobs 79, test_storage 94, test_content 103, test_consent_scope 112, test_deletion_history_index 104, test_library_db_lanes 86, test_management_commit_isolation 27, test_deletion_history_authority 298 — 모두 passed. ruff 통과.
- **겹침:** a-2a + CLOCK-STEP r3 + TPOST r2 `library.py` 3-way 충돌 0, 순서 무관 같은 bytes.

| ID | 심각도 | 요지 |
|---|---|---|
| R1-01 | **S2** | 등록 판정이 파일 단위라 여는 store의 구성요소가 없는 등록 물리 2도 연다: consent만 등록된 `F2_S_CONS`를 CostLedger가 OPEN하며 cost 표 7개를 CREATE → 이후 ConsentStore `UNSUPPORTED_SCHEMA`(보안 DB 사용 불가); `F2_L`에서 JobStore·ContentStore가 빈 채로 OPEN → 첫 사용 `no such table`. 봉인 CURRENT2 "관리 쓰기 0"과 어긋나고 U2-02·03이 이 OPEN을 정답으로 고정. 권고 A: role 구성요소가 등록 profile에 없으면 REGISTERED로 보지 않음(BASE 거부 type). 함께: U2-02·03 양성 fixture를 `F2_LJ`·`F2_LC`로, CURRENT2 schema 불변 단언, 정본 append 문장 정정 |
| R1-02 | **S2** | MA-10은 등가 변이(일부 집합이면 shape wire ValueError → P1), MA-01은 봉인 결함(gate를 bootstrap 뒤로)을 만들지 않음 — MA-01을 gate 이동으로, MA-10은 지금 MA-01 편집으로, 등가 제거, MA-10 행에 P×PARTIAL |
| R1-03 | **S2** | 빠진 MAG 짝·변이: security의 "registry 없는 물리 2 거부" 음성 행 0(MAG-04·05·19), MAG-20(`scope_view`) 행·변이 없음, MAG-12·13은 직접 호출로 관측 가능(AQ-7 근거는 캡처 시작 경로에만 맞음), MAG-03·17 변이 없음, MAG-04·05·16 DEDUP 기록 없음 — 더하거나 a-2b로 넘기는 이유를 추록에 |
| R1-04 | S3 | OLD_ROOT_EPOCH fixture가 다른 경로 복사본이라 단언이 항상 참 — 같은 경로 epoch fixture |
| R1-05 | S3 | `_check_history`가 OSError를 QUARANTINED로 분류(SD-A3·`read_format_one` 문서와 어긋남), `_inspect_file` catch가 넓어 버그를 INDETERMINATE로 덮을 수 있음, 진단 사본 삭제 `rmtree(ignore_errors=True)` 미단언 |
| R1-06 | S3 | CRLF 증거가 최종 bytes가 아님(최종 209 전체는 작성자 실행에 없음; 이 검토가 LF 209 확인) — HEAVY에 CRLF 최종 bytes |
| R1-07 | S3 | `lstat` 기본 None(판정 r6 문구는 `Path.lstat`, 동작은 BASE와 같아 타당 — root 기록 필요), jobs가 사설 `security._core` import, JobStore가 이제 UNC·`\\?\` 경로를 `UNSAFE_PATH`로 거부(Library는 받음) — 결과 절에 동작 변경 기록 |
| R1-08 | S3 | 기록 밖 간선 app → maintenance·schema(사설 `_schema._inspect_schema_with_legacy_jobs`, `_types._budgets()`) — maintenance helper로 옮기거나 root 기록 |
| R1-09 | S3 | D oracle이 얇음: 거부 칸 곁 효과 집합 미단언, CURRENT2 schema 불변 미단언, 감사 node가 수집 node가 아닌 목록을 해시 |
| R1-10 | S3 | 추록 R1-3의 MAG-20 음성 type이 봉인 §5.2 `{"state": "unavailable"}`와 다름, R2-2 판정 근거 없음(무해), C0 변이와 봉인 ID 대응 없음, 정본 append "실행 대기"와 "관리 쓰기 0" 문장 |
| R1-11 | S3 | JobStore 물리 읽기와 bootstrap 사이 경합 창(현 호출부 영향 0), 물리 2에서 `scope_view`가 호출마다 분류기 전체 — 기록 |

- AQ-5 수용, AQ-6 구현 일치, AQ-7 중간 상태 기록은 맞으나 MAG-12·13 근거는 부정확.
- 미검증: HEAVY 회귀 38·변이 27, UI 회귀, 실장비.

## a-2a 재확인 r2(CHANGES_REQUESTED S2 1·S3 2, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 2

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `r1-r2-product.diff` `1d6b1711`, `test-r1-r2.diff` `78f8ca8a`, `probe_content.py` `ef5af684`, `logs/probe_content.json` `8c202406`, `logs/probe_profile.json` `08317b23`, `logs/test_cost_cap.log` `b6ca5a66`, `logs/base-cost.log` `49d910e9`, `failed_cost_cap.txt` `d6588abf`다. 검토자는 수 초짜리 python probe 하나를 커밋 여유 2.9 GB에서 시작했다고 스스로 밝혔다(pytest는 모두 3.61 GB 이상).

# G-P09a a-2a r2 재확인(r1 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 `r2/`(sha256.txt OK), 판정 r7, 추록 r3 `fd5e0245`(16:24:34Z), 기준 main `93ea258b`(a-2a 파일은 5bf2dd2b와 같음).
- **r1 11건 모두 닫힘:** R1-01(`registry_fact(conn, role)`, `F2_S_CONS`×CostLedger는 `UNSUPPORTED_SCHEMA`·표 0·C0 CURRENT 유지, RC-01~06, U2-02/03 `F2_LJ`/`F2_LC`), R1-02(MA-01 gate 이동 변이, MA-10, 등가 제거), R1-03(MAG 짝·변이, a-2b로 넘긴 것 0), R1-04~11(같은 경로 epoch, OSError → INDETERMINATE, catch `DatabaseError`, 진단 사본 삭제 단언, CRLF 222, `check_path` 공개 export, app → schema 0, 거부 칸 효과 ∅, CURRENT2 schema_state, 수집 id 감사).
- **순서·범위:** 판정 r7 16:17:01Z → 추록 r3 16:24:34Z → 후보 16:25:10Z~. 변이 37 편집 정확 1회, node 222(봉인 186행 1:1), 새 순환 0, 정본 앞부분 `5bcc0bfe` 불변, library.py 3-way 무충돌 결론 유지.
- **작성자 편차 둘 수용:** MAG-12/13 음성은 owner가 연결마다 version을 먼저 검사하므로 `_format_versions`만 바꿔 guard를 고립(guard 제거 변이는 음성, `!= 1` 유지 변이는 등록 2 양성이 잡음). ContentStore 거부 시 `-shm`만 바뀜(외부 commit 직후 첫 독자의 WAL 색인 갱신, 데이터·schema 쓰기 아님; 호출 없는 대조와 RC-06은 ∅).
- **실행(93ea258b + r2 LF, 출처 단언, commit 3.61~4.00 GB):** test_migration_backup 222, security 76, jobs 79, consent_scope unit 112, content 103, storage 94, gateway 31, consent_scope integration 685 통과. **integration/test_cost_cap 12 failed / 878 passed**(BASE에서 같은 12 node 통과). ruff 통과.

| ID | 심각도 | 요지 |
|---|---|---|
| R2-01 | **S2** | `_core.connect(path, *, role)`의 `role`이 기본값 없는 필수 키워드라, hash로 고정된 G06 legacy v1 ledger 원문(`connect(self.db_path)`)이 TypeError → `SECURITY_STATE_UNAVAILABLE`. `test_cost_cap` 12 실패(G06-DB-02~06·13~15, COV2-IO-upgrade, COV2-WITNESS-000~002), BASE 통과. 회귀 38에 없어 HEAVY로 못 잡고 CI가 깨짐. 요청: `role: str \| None = None`(None은 물리 2를 REGISTERED로 보지 않음, 0/1은 BASE와 같음), role 없는 connect 행(등록 2 거부, legacy 열림), a-2a 회귀에 security 모듈(integration `test_cost_cap`·`test_consent_scope`·`test_gateway`, property `test_cost_cap_case_space`·`test_security_case_space`·`test_consent_scope_case_space`) 추가 |
| R2-02 | S3 | 위 편차 둘을 추록 r4나 결과 절에, 정본 "아무것도 쓰지 않는다"에 `-shm` 단서 |
| R2-03 | S3 | COST1(`security.cost.legacy`만) × CostLedger 거부 경계 RC 행 없음 — RC-07 또는 a-3 입력 기록 |

- 미검증: HEAVY 회귀 38·변이 37, UI, 실장비.

## a-2a 재확인 r3(ACCEPTABLE S3 0, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `r2-r3-all.diff` `ed580b5d`, `logs/mb.log` `bc847ff8`, `logs/cost.log` `5bd4a05d`, `logs/sec.log` `e8af2e06`이다.

# G-P09a a-2a r3 재확인(r1·r2 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 `r3/` report `079822ee`(sha256.txt OK), 판정 r8, 추록 r4 `4cea6b8c`(17:11:25Z), 기준 main `93ea258b`.
- R2-01 닫힘: `_core.connect(path, *, role=None)` — role 없으면 구성요소가 없어 등록으로 보지 않음, 물리 0/1은 BASE와 같고 물리 2는 `UNSUPPORTED_SCHEMA`. RL-01·RL-02, MAG-70, 회귀 45(봉인 38 + security 6 + test_migration_backup). R2-02 닫힘(추록 r4 R4-2와 정본 문장). R2-03 닫힘(RC-07 `F2_S_COST1` × CostLedger 거부, MAG-71).
- 순서: 판정 r8 17:10:06Z → 추록 r4 봉인 17:11:25Z → 후보 17:11:48Z~. r2 → r3 diff는 위 항목과, 범위 밖 하나(consent/ledger 모듈 수준 `connect(path)` 래퍼 — G06-DB-14가 인자 하나짜리 lambda로 바꿔 끼우는 seam을 살림, 동작 변경 0, 보고서 §2 공개, 수용). 변이 37 → 39(MAG-70·71).
- 실행(93ea258b + r3 LF, 출처 단언, commit 4.61~4.81 GB): test_migration_backup 225 passed(봉인 186행 1:1), integration/test_cost_cap **890 passed**, unit/test_security 76 passed, ruff 통과.
- 지적 없음. 남은 것: HEAVY(회귀 45 LF·CRLF + 변이 39)를 최종 bytes로.

## a-2a 재확인 r4(ACCEPTABLE S3 1, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `logs/mb.log` `151ac532`, `logs/mut-MAG-14.log` `d292ddb7`다.

# G-P09a a-2a r4 재확인(r1~r3 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 범위·순서: r3 대비 `tests/integration/test_migration_backup.py` 하나만 바뀜(제품 13파일 bytes 같음, 변이는 MAG-14 대상 행만). 판정 r10 18:12:17Z → 추록 r5 봉인 18:12:44Z → 시험 수정 18:16:36Z.
- 새 행 `test_mag_14q_query_only_read_site[legacy1|registered2]`: 세션을 `_sql_fenced`에 넣어 `_query_only_read`의 version 검사(:2071~2073)에 실제로 닿음, 음성 행은 이 site 하나만 떼어 봄.
- 실행(93ea258b + r4 LF, commit 9.67~9.91 GB): test_migration_backup 227 passed, 변이 MAG-14 1회 `[registered2]` 1 failed → KILLED.
- S3(기록): 음성 행이 판정의 `_format_versions` 방식이 아니라 해당 site의 `readonly_snapshot` loan에서만 `PRAGMA user_version`을 3으로 보이게 하는 방식이고, code도 추록 r5 R5-1의 `Unsupported library schema`가 아니라 `DELETION_HISTORY_UNAVAILABLE`(허용 집합을 바꾸면 이력 경로가 먼저 막음). 이 site만 떼어 보고 guard를 지우면 음성 행이 실패하므로 수용, root 기록 필요.
- 다른 38 변이·회귀 45는 제품 bytes가 같아 r3 HEAVY를 승계.

## 첫 공개 commit `8b794f4e` 문서 검토 r1(CHANGES_REQUESTED S2 1·S3 1, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `merge/*.hunks`, `logs/mb.log` `2dbb6a73`, `logs/unf.log` `0a70c179`다.

# G-P09a a-2a 공개 commit `8b794f4e` 문서 검토 r1(a-2a r1~r4 검토자, D06, 최종 승인 아님)

- 사실 확인: `library.py`는 검토자가 직접 한 3-way 병합(충돌 0)과 bytes가 같고, 부모 `f2c5057e` 대비 차이는 a-2a hunk뿐, r4 후보 대비 차이는 CLOCK-STEP hunk 셋뿐. 나머지 12파일은 r4/sha256.txt와 일치, trailer·서명 0, 실린 검토 7편은 root 저장 사본과 bytes 같음(seal 사본은 줄끝만 바뀜).
- 정확 tree LF 실행(commit 9.17·9.25 GB): test_migration_backup 227 passed, test_unfinished_recovery 63 passed.
- **S2 호환성 과장:** 메시지의 'Legacy physical 0 and 1 files behave as before'와 머리말의 '기존 형식(물리 0/1)의 일반 생성자 결과와 곁 효과는 BASE와 같다(검토자가 13칸 실측)'는 사실이 아님. GS11 투영이나 capture health가 부분이거나 모양이 틀린(P1·P2) 물리 1 파일은 이제 bootstrap 전에 거부됨(설계로 바꾼 L·P·C×PARTIAL 칸), 배치 C에서는 security store도 거부. 검토자의 13칸은 LEGACY·FUTURE3·CORRUPT와 S×PARTIAL이지 물리 0/1 전체가 아님 — main 전 두 문장에 예외를 적을 것.
- S3 표제: 절 제목 '원문'이지만 a-2/a-2a 사본은 root 요약 저장본 — 'root 저장 사본(요약)'으로.
- 그 밖의 사실(판정 r1~r11, JobStore UNC 거부, HEAVY 11081×2, 변이 38/39 + MAG-14 KILLED, 미검증 목록)은 맞음.

## 둘째 공개 commit `d741444e` 문구 재확인(CHANGES_REQUESTED S2 1·S3 1, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 산출은 같은 폴더의 `doc.md`·`msg.txt`다.

# G-P09a a-2a 재공개 commit `d741444e` 문구 재확인(a-2a 검토자, D06, 최종 승인 아님)

- 사실 확인: `8b794f4e` 대비 blob이 다른 것은 `docs/reviews/g-p09a-a2a-review.md` 하나, `library.py`는 publish/candidate와 같음, 부모 `c2059556`은 a-2a 경로를 건드리지 않음, trailer·서명 0, 메시지 줄 ≤ 72, 절 제목만 바뀌고 본문 사본 그대로, 새 마지막 사본은 `review-root-publish/report.md` `ca48d9cb`와 bytes 같음.
- **S2 S×PARTIAL을 잘못 적음:** 머리말의 'security 표만 부분인 파일은 BASE처럼 열고 빠진 표를 다시 만든다'는 봉인 §3.2의 옛 괄호 문구로, 추록 r1 R1-4와 판정 r5가 BASE probe로 이미 정정함 — ConsentStore는 열지만 빠진 표를 다시 만들지 않고 CostLedger는 `LEDGER_ROLLBACK_DETECTED`로 거부. 메시지의 'A file with only some security tables still opens as before'도 CostLedger에 대해 틀림.
- S3 표현 범위: 메시지의 'refused before any write'는 지나침(SD-A9: Library는 gate 전에 mkdir·`.writer.lock`) — 'before any database (bootstrap) write'면 맞음. P2 문구도 부정확: P2는 투영이 정확할 때만이고 health 표가 없거나 일부인 경우, health 5개가 모두 있고 모양만 틀린 경우와 투영 없이 health가 일부인 경우는 BASE처럼 열림 — '(P1·P2, 정본 정의)'로 한정. 'Security stores that share such a file refuse it too'는 봉인 배치 C 메모와 맞음.

## 셋째 공개 commit `73a975e6` 문구 재확인(CHANGES_REQUESTED S3 1, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정은 반환 본문 그대로이고 서술은 요지만 옮겼다. 산출은 같은 폴더의 `doc.md`·`msg.txt`·`msg-full.txt`다.

# G-P09a a-2a 셋째 공개 commit `73a975e6` 문구 재확인(a-2a 검토자, D06, 최종 승인 아님)

- 확인: `d741444e` 대비 바뀐 blob은 review 문서 하나, trailer·서명 0, 메시지 줄 ≤ 72, 마지막 사본은 `review-root-publish-r2/report.md` `62316621`와 같은 bytes. P1·P2 범위(`partial_evidence`와 같음), 'database file unchanged', 같은 파일을 쓰는 security 거부, 머리말의 정의 밖 두 경우는 코드·봉인 §3.2·배치 C 메모·SD-A9와 일치.
- S3 범위 과장: 메시지의 'A file with only some security tables behaves as before: ConsentStore opens it without recreating the missing tables and CostLedger refuses it…'는 봉인 fixture(v2 cost 표 하나 삭제, R1-4)에서만 맞음. consent 쪽 표가 빠지면 BASE ConsentStore는 `CREATE IF NOT EXISTS`로 다시 만들고(`consent_meta`/`grants_v2` 한쪽만 있으면 거부), cost 표가 온전하면 CostLedger는 엶(검토자 r2 제안에서 온 과장). 제안: 괄호를 '봉인 경우(v2 cost 표 하나 삭제)'로 한정, 머리말 S×PARTIAL 줄에 fixture 명시, 'open as before' → 'behave as before', 머리말 'BASE처럼 열린다' → 'BASE와 같다'(투영 없이 health 일부인 몇몇 모양은 BASE도 index 생성에서 실패할 수 있음).
