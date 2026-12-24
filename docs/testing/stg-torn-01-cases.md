# STG-TORN-01 사례 — 찢긴 staging descriptor의 journal 복구

- **결함:** DEF-STAGING-DESCRIPTOR-TORN(S2). `ChunkWriter._prepare`가 descriptor를 연 뒤 fsync하기 전에 crash하면 staging `descriptor.json`이 비거나 찢긴다. 이미 sync된 journal·PCM이 있는데도 복구가 그 chunk를 `INVALID_STAGING`으로 버렸고, 확정하면 영구히 빠졌다.
- **근거:** 판정 `build/stg-torn-01-contract/decisions-r1.json`, 계약 r1(pB), p9 검토(ACCEPTABLE S3 2), GS-P08 `decisions-r4.json`(버전 규칙), pA 판정 메모 `build/def-staging-torn/report.md`. 후속 FU는 판정 `build/stg-torn-01-contract/decisions-r3.json`(O-1)·`build/stg-torn-01-contract/decisions-r4.json`과 pB r2 재확인 `build/stg-torn-01/review-pb-r2/report.md`(O-1·O-2)
- **경우의 수:** `build/stg-torn-01/case-space.md`(봉인), `case-space-addendum-r1.md`(I2 정정, I3 추가). 후속 FU는 `build/stg-torn-01-fu/case-space-addendum-fu.md`(봉인)와 그 r2 덧붙임 `build/stg-torn-01-fu/r2/case-space-addendum-fu.md`
- **바꾼 곳:** `src/recoryn/storage/library.py`의 `Library._staging_prefix` 한 곳. 시험은 `tests/integration/test_stg_torn_01_recovery.py`(29행, 후속 STG-TORN-01-FU 뒤 40행)이다.

## 1. 판정 규칙

| staging `descriptor.json` | 결과 |
|---|---|
| 없음 | journal salvage |
| 경로 검사·`open_file`의 안전 거부(`ValidationError`), 읽기 `OSError` | 거부(`INVALID_STAGING`) |
| 읽은 bytes(최대 `MAX_JSON_BYTES + 1`)를 `strict_json`이 거부(크기 초과, `Invalid JSON`, 객체 아님) | descriptor 없음과 같이 journal salvage |
| 파싱된 객체이고 `schema_version`이 정수(bool 아님)이며 지원 최고 버전(1)보다 큼 | 거부(`INVALID_STAGING`). GS-P08a가 지원 집합과 거부 형식만 바꾼다 |
| 파싱된 객체, 그 밖 전부(1, 0 이하 정수, bool, 문자열, 누락, key 누락·추가, 값이 journal과 다름) | journal salvage(GS-P08 decisions-r4: 형식 불량은 salvage) |

- **descriptor 값은 쓰지 않는다.** 재구성 내용은 journal 검증 prefix에서만 나온다.
- staging 원본 세 파일은 bytes·mtime이 바뀌지 않는다.
- 찢긴 descriptor는 결과에 표시하지 않는다(새 warning·detail 없음). 결과는 descriptor가 없는 경우와 같다.
- **하드링크 descriptor:** `recover_session`이 staging을 보기 전에 세션 검사(`_require_inspection_safe`)가 `StateConflict("INSPECTION_UNSAFE")`로 복구 전체를 거부한다. 기존 동작이고 바뀌지 않았다.
- **빈 journal:** `blocks[0]`의 `IndexError`는 생기지 않는다. `scan_prefix`가 먼저 `ValidationError("No verified prefix")`를 낸다(`chunks.py:265-266`). 결과는 `INVALID_STAGING`이다.

## 2. 행(40 = STG-TORN-01 29 + 후속 E 11)

| 가족 | 행 | 기대 |
|---|---|---|
| T 파싱 실패 | T1 0 B, T2 절반, T3 NUL 64 B, T4 잘못된 UTF-8, T5 중복 key, T6 `[]`, T7 64 KiB + 1 B | RECOVERED, 내용 = 손 기대(frame 12, byte 24, sequence 1~3, block 3, hashlib sha256), staging 불변 |
| P 파싱됨 | P1 v1, P2 값이 journal과 다른 v1, P4 `{}`, P5a `"1"`, P5b `true`, P5c `false`, P6 여분 key, P7 0, P8 −1 | RECOVERED(P2는 journal 값) |
| | P3 `schema_version` 2 | `INVALID_STAGING` |
| A | A1 없음 | RECOVERED |
| I | I1 읽기 `PermissionError`, I3 `open_file`의 `ValidationError`(검사 뒤 변경) | `INVALID_STAGING` |
| | I2 하드링크 descriptor | `StateConflict("INSPECTION_UNSAFE")`, 쓰기 0 |
| F | F1 찢김 + `finalize_unfinished` | FINALIZED, chunk_count 2 |
| | F2 찢김 + 복구 2회 | 두 번째 `ALREADY_RECOVERED`, 행 수 불변 |
| Z | Z1 이미 FINALIZED인 세션의 찢긴 staging | `CANDIDATE_NOT_ADOPTED`, `FINALIZED_STAGING`, 쓰기 0 |
| J | J1 찢김 + journal 끝 잘림 | `TAIL_NOT_ADOPTED`, prefix 2 블록, tail 8 B |
| | J2 찢김 + 첫 기록 session 불일치, J3 찢김 + 검증 기록 0 | `INVALID_STAGING` |
| K | K1·K2 자식 process가 실제 `seal()` 중 descriptor 쓰기에서 `os._exit`(빈 파일, 절반) | RECOVERED, 내용 = 의도한 descriptor(chunk_id만 `recovered-` + 40 hex) |
| E(후속) | E-T1~T7, E-P1·E-P2(`recover_session`), E-F1(`finalize_unfinished`), E-Z1(FINALIZED 분류) | 같은 입력의 형제 library에서 descriptor가 없는 경우(A1)와 결과 dict 전체가 같음. 카탈로그 같음, 두 쪽 staging 불변 |

- **복구 결과:** 복구 갈래 행은 `warnings`를 손 literal과 정확히 비교한다(정상 `[]`, J1 `["STAGING_TAIL_NOT_ADOPTED"]`, F2 두 번째 `[]`). 찢긴 descriptor에만 warning을 더하는 변이(MT-14)를 잡는다.
- **detail 전체(후속 STG-TORN-01-FU):** staging detail은 dict 전체를 손 literal과 비교한다. key는 `kind`, `source`(staging 폴더 이름), `status`, `chunk_id`(복구 행은 카탈로그의 실제 id, 거부·분류는 `None`), `frames`, `tail_bytes` 여섯이다.
  - 거부 행의 warnings는 정확히 `["INVALID_STAGING"]`이다.
  - F1은 recovery warnings `[]`와 detail 전체를 본다.
  - Z1은 warnings `["FINALIZED_STAGING"]`와 detail 전체를 본다.
  - E 행이 "결과는 descriptor가 없는 경우와 같다"를 결과 전체로 지킨다. 새 detail key를 더하는 검토 변이 PB-D가 이것으로 잡힌다.
- **독립 oracle:**
  - 내용은 블록 표에서 손으로 쓰고, sha256은 `hashlib`로 계산한다.
  - recovery id는 형식·차이·안정성만 단언하고 `_recovery_id`를 부르지 않는다.
  - DB는 raw SELECT로 센다.

## 3. 결과(작성자, 이 PC, BASE U2 R25 gate `813f35b`)

| 실행 | 결과 |
|---|---|
| BASE(BASE `library.py` + 새 시험) | 19 FAIL / 10 PASS(정정 부록 예상과 같음) |
| 후보 LF ×3 / CRLF | 29 / 29 / 29 / 29 passed |
| 정적 3종 | ruff 0, format 263, mypy 102 OK |
| 변이 14(MT-14 = pB 검토 변이) | CONTROL 29 passed. 13 KILLED(기대 행 누락 0). MT-9는 등가 변이다: key 검사가 파싱 보호 구간 안에 들어가 거부가 salvage로 바뀌므로 P6 기대(RECOVERED)와 같다. 같은 검사를 보호 구간 밖에 둔 MT-9b는 P6 1행으로 잡힌다 |
| 회귀 12파일(복구, durability, packet split, storage, fencing, lanes) | LF 2,100 / CRLF 2,100 passed |
| 후속 STG-TORN-01-FU(시험만, STG 후보 제품 위) | 40 passed LF ×3 / CRLF. BASE `813f35b` 제품 28 FAIL / 12 PASS. 변이 6 KILLED(기대 행 그대로): PB-D 20행, FU-DZ·FU-WZ(Z1·E-Z1), FU-WF(F1·E-F1), FU-DR(거부 5행), MT-14 20행. 대조: PB-D는 STG 시험(29행)에서는 산다 |

## 4. 한계

- 실디스크·전원 장애는 자동 검증하지 않는다. process crash와 합성 bytes(0 B, 절반, NUL)로 흉내 낸다.
- 이미 확정된 세션의 손실은 되돌리지 않는다. 분류만 고친다.
- 공개는 U2 공개 뒤이고, 그때 공개 commit 위로 다시 맞춘다.
