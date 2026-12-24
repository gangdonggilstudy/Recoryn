# STG-TORN-01-FU 찢긴 staging descriptor 복구 결과의 전체 동치 시험 검토

STG-TORN-01(`ebed3fb`)은 권위 없는 staging descriptor의 bytes를 `strict_json`이 거부하면 descriptor가 없는 것과 같이 보고, 검증된 journal prefix에서 그 chunk를 복구하게 했다. 그 봉인의 SB-6은 찢긴 descriptor를 결과에 표시하지 않는다고 적는다(새 warning·detail 0). pB의 STG r2 재확인은 막지 않는 관찰 둘을 남겼다. O-1은 SB-6의 '새 detail 0' 갈래가 행에 묶이지 않아, 찢긴 descriptor일 때 detail에 key를 더하는 검토 변이 PB-D가 29행을 모두 통과한다는 것이다. O-2는 F1(`finalize_unfinished`)과 Z1(FINALIZED 분류)이 warnings를 포함 여부로만 본다는 것이다. 이 단위는 시험과 사례 문서만 바꾼다(제품 bytes 0). 복구 행의 `assert_recovered`는 staging detail dict 전체(6 key)를 손 literal과 비교한다. 새 E 11행(E-T1~T7, E-P1·P2, E-F1, E-Z1)은 같은 입력으로 찢긴(또는 파싱된) descriptor 쪽 library와 descriptor 없는 형제 library를 만들고, 결과 dict 전체·카탈로그·staging 불변을 비교한다. 거부 행(P3·I1·I3·J2·J3)은 warnings `== ["INVALID_STAGING"]`와 detail 전체를, F1은 recovery warnings `== []`와 detail 전체를, Z1은 warnings `== ["FINALIZED_STAGING"]`와 detail 전체를 단언한다. 행은 29 → 40이다. 사례 문서는 FU 행과 결과를 더하고(행 수, §2 제목, 복구 결과 bullet도 고침), 머리 4·5행(근거·경우의 수)이 FU 판정과 추록을 가리키게 한다.

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 첫째(R1)는 root가 저장한 사본이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 그대로 저장했다(원문 머리의 'root 저장 메모', 원문 §8). 둘째(재확인)는 rcy-claude-pb가 직접 쓴 파일이다. 저장 뒤에는 어느 것도 고치지 않았다.

- 근거: STG 판정 r3(`27d2945c`)이 O-1을 후속 STG-TORN-01-FU(pA)로 넘겼다. 이 단위는 O-2도 함께 닫는다.
- 작성자: 시험과 사례 문서 첫 판은 rcy-claude-pa다(root 배정 r162). pA는 시험을 바꾸기 전에 경우의 수 추록 `build/stg-torn-01-fu/case-space-addendum-fu.md`(`c8f76fe8…`)를 봉인했다. 첫 봉인본(`bda12dcd`)에서 시험 전 판독으로 E-Z1의 BASE 예상만 PASS에서 FAIL로 정정했고, 행과 기대는 그대로다. 첫 봉인본 bytes는 남아 있지 않다(R1 참고 1).
- 작성자 실행(`813f35b` archive + STG 후보 + FU 후보): 대조는 LF ×3·CRLF 각 40 passed다. BASE(`813f35b` 제품 + FU 시험)는 28 FAIL / 12 PASS로, 정정한 추록 예상과 행까지 같다. 변이 6개(PB-D, FU-DZ, FU-WZ, FU-WF, FU-DR, MT-14)는 STG 제품 위에서 모두 죽었다(실패 행 20·2·2·2·5·20, 기대 행 누락 0, 기대 밖 실패 0). PB-D는 STG 시험에서는 29 passed로 살고, FU 시험에서는 20행으로 죽는다. ruff·format·mypy는 통과다.
- 구현 검토 R1(root가 띄운 하위 검토자, pA 후보 대상): ACCEPTABLE S3 3이다. 제품 bytes는 그대로이고, FU 시험은 단언을 더하거나 강하게 했을 뿐 약해지거나 없어진 단언은 없다. O-1·O-2가 닫혔다. 비작성자 재현은 `-W error::ResourceWarning`으로 40 passed, PB-D 20 failed / 20 passed다. S3-1은 추록 FU-4 변이 표의 기대 행이 실제 기대(F1·E-F1 포함 20행)보다 적다는 것이다. S3-2는 F2 두 번째 결과와 J1·K 결과 전체 동치가 아직 고정되지 않는다는 것이다. S3-3은 사례 문서 4·5행이 FU 근거를 가리키지 않는다는 것이다.
- 판정 r4(`7e60efde`): FU를 받고, STG가 main에 들어간 뒤 공개한다. S3-1·S3-3은 공개 전 문서 정정이고, S3-2는 FU-5에 범위 밖으로 적는다(새 행 없음). 바뀐 봉인본은 지우지 않고 보관한다.
- r2(rcy-claude-p9, root 배정 r200, 문서만): 시험 bytes는 pA 후보 그대로다. 사례 문서는 4·5행만 바꿨다(S3-3). 추록 r2 `build/stg-torn-01-fu/r2/case-space-addendum-fu.md`는 봉인본 bytes 전체 뒤에 S3-1·S3-2 덧붙임만 더했고, 봉인본은 제자리에 있다. 추록은 이 commit에 들지 않는다. `ebed3fb` 정확 tree + r2 두 파일로 40 passed다(`-W error::ResourceWarning`).
- 재확인(rcy-claude-pb, r2 대상): ACCEPTABLE S3 0이다. 판정 r4의 세 항목과 보관 note가 반영됐음을 확인했고, `ebed3fb` 정확 tree + r2 두 파일로 40 passed다. 시험 bytes가 R1 때와 같아 변이는 다시 돌리지 않았다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- STG 공개와의 관계: `docs/reviews/stg-torn-01-review.md`가 FU에 맡긴 사례 문서 4·5줄 정정(판정 r3와 pB R2를 가리키기)을 이 commit이 한다.
- 부모 대조: 바꾸는 두 파일의 부모 blob은 공개 STG `ebed3fb`의 blob과 같다(시험 `569cee97aa`, 사례 문서 `537a329b25`). FU 시험은 그 STG 시험 bytes에 span 6개를 적용한 것이고(+67/−7줄), 사례 문서는 STG 문서 bytes에 span 5개와 4·5행 정정을 더한 것이다(+12/−5줄). 부모는 `ebed3fb` 뒤 5개 commit(`ef31494`, `7795855`, `0c79d80`, `46ce863`, `c8b9833`)을 더 담고, 그 commit들은 다른 25경로를 바꿨다. 부모의 `library.py`는 G-P08b 병합본(`b1bb00cc…`, STG 변경 포함)이라 `ebed3fb`와 다르다. 그 병합본에서 STG 29행은 G-P08b 재정렬 실행(LF·CRLF)과 그 확인 R4에서 통과했지만, FU 40행은 그 위에서 돌린 적이 없다. 그래서 FU 40행의 정확 tree 실행은 이 commit의 CI가 처음이다.
- 실행 범위: CRLF는 작성자의 1회(`813f35b` + STG 후보 + FU)뿐이고 검토자는 다시 돌리지 않았다. 이 모듈만 바뀌므로 더 넓은 회귀는 하지 않았다(STG HEAVY 12파일 회귀는 같은 STG 제품 bytes에서 통과).
- 범위 밖과 한계: 찢긴 descriptor와 무관한 갈래(정상 bundle 채택)의 detail 형식, F2 두 번째 결과의 detail 전체와 J1·K1·K2·F2의 결과 전체 동치(판정 r4 S3-2)는 범위 밖이다. 실디스크·전원 장애는 자동 검증하지 않았다.

- 구현 검토 R1(root 하위 검토자, pA 후보 대상, ACCEPTABLE S3 3): `build/stg-torn-01-fu/review-root-r1/report.md` SHA256 `3d5d5f8d80c7e059c3e28f135b164b24bedb86a382946be9e5801e87f0aa6132`.
- 재확인(rcy-claude-pb, r2 대상, ACCEPTABLE S3 0): `build/stg-torn-01-fu/review-pb-r1/report.md` SHA256 `2caaeff601b0976b4e4202ca1b11e6e1c8408b69eb4dcc8a34be568e2b619642`.
- 작성자 증거와 판정: `build/stg-torn-01-fu/report.md` `4e0a3706e476bd01f480149d3920ef13dd5319a5436b4c0d6082a10d77d56709`, `build/stg-torn-01-fu/case-space-addendum-fu.md` `c8f76fe892370ebeb804a3e7be4a8cb2b2b17e7f2434f62ff7c59a8c56908947`, `build/stg-torn-01-fu/mutants-fumut.json` `661951d15ba926059c4a37bfb15a675863d057b68e2c91c34f607dc1132cc0c3`, `build/stg-torn-01-fu/mutants-stgcontrast.json` `57d4dbaa1e706028de49acd37a890272888ba0c8a10211bfd054fd54f5b9c114`, `build/stg-torn-01-fu/r2/report.md` `83b68af00ba32ed89df26fc28290d2f5eabbbd76a68cd434963e0553152ca02b`, `build/stg-torn-01-fu/r2/case-space-addendum-fu.md` `585e43c741612e12f1f01ac0e67ea0153b2a4cbcc042b502809405683dd644c8`, `build/stg-torn-01-fu/r2/proof-r2.json` `7b65afb7fc7a1600dce67cfa08b31316ac129986db6016d90da2c91303eca681`, `build/stg-torn-01-fu/r2/spec-exact2-stg-torn-01-fu.json` `872bfd8352c725f09473d8e7b0cb6ee55dbcd827b1249e58a908e3417967604b`, `build/stg-torn-01/review-pb-r2/report.md` `8f11959f549ba52c8732f4b2826e1095197b05d22ff415f152ef1b9bf853fd5f`, `build/stg-torn-01-contract/decisions-r3.json` `27d2945ce23e29bcc78d54e236aac36bfcd84ac0d22315241faf44d95e443087`, `build/stg-torn-01-contract/decisions-r4.json` `7e60efde8675c7776d8d3c9d15a5a39ff4b29bda7f3173b160e22bc424bd6d8a`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_stg_torn_01_recovery.py `ab6878b4750cef6471b4dbb0fe729ddc0f21a7b4518189cca6d331a00238c3e2`
  - docs/testing/stg-torn-01-cases.md `ff32a03c2dd14261a542aa85bca4c78e47957990b14d1fcface95bcd26876a0a`

## 구현 검토 R1(root 하위 검토자, pA 후보 대상, ACCEPTABLE S3 3) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 그대로 저장했다. 재현 로그는 같은 폴더 `pbd-r1.log`(`20d53a21…`)다. root 판정은 `build/stg-torn-01-contract/decisions-r4.json`이다.

# STG-TORN-01-FU 비작성자 검토 r1 (root 배정, 작성자 rcy-claude-pa)

검토자 판정이며 최종 승인은 아니다. 대상은 `build/stg-torn-01-fu/`의 report `4e0a3706…`, 추록 `c8f76fe8…`, 후보 시험 `ab6878b4…`, 후보 문서 `5a69e4ff…`다. `sha256.txt` 18항목을 모두 확인했다(OK).

## 1. 결론

- 제품 bytes는 그대로다. FU 후보에는 `src/`가 없다. STG 후보 3파일(`158b48a4`, `d103f1e8`, `bb4c1b8e`)은 실행 전후 모두 같다.
- FU 시험은 STG 시험에 단언을 더하거나 같은 단언을 더 강하게 바꾼 것뿐이다. 약해지거나 없어진 단언은 없다(§2).
- O-1이 닫혔다. staging detail dict 전체(6 key)를 손 literal과 비교한다. E 11행은 A1(descriptor 없음)과 결과 전체를 비교한다.
- O-2가 닫혔다. F1은 recovery warnings `== []`와 detail 전체를, Z1은 warnings `== ["FINALIZED_STAGING"]`와 detail 전체를 본다.
- 재현 결과: 대조 40 passed, PB-D 20 failed. 실패 행과 단언 위치는 작성자 결과와 같다.

## 2. 시험 diff (STG `d103f1e8` → FU `ab6878b4`)

- **바꾼 단언(모두 이전 것을 함의):**

  | 위치 | 이전 | FU | 판단 |
  |---|---|---|---|
  | `assert_recovered` | `(frames, tail_bytes) == (4·n, tail)` | `detail == staging_detail(path, status, got["chunk_id"], 4·n, tail)` | dict 전체가 같으면 frames·tail도 같다. 단언 위치가 catalog 검사 뒤로 옮겨졌을 뿐 강도는 줄지 않았다 |
  | `assert_refused` | `warnings.count("INVALID_STAGING") == 1` | `warnings == ["INVALID_STAGING"]`, 그리고 staging detail 목록 `== [staging_detail(path, "INVALID")]` | 더 강하다 |
  | F1 | `"INVALID_STAGING" not in recovery warnings` | `recovery["warnings"] == []`, detail 전체(RECOVERED, 12) | 더 강하다. `recovered(...)[0]`을 `got`에 담은 것은 같은 동작이다 |
  | Z1 | `"FINALIZED_STAGING" in`, `"INVALID_STAGING" not in` | `warnings == ["FINALIZED_STAGING"]`, detail 전체 `{staging, c1, CANDIDATE_NOT_ADOPTED, None, 12, 0}` | 더 강하다 |

- **더한 것:** docstring 문장, `staging_detail` helper, E 11행 test 함수다. 나머지 행(T·P·A1·I·I2·F2·J·K)의 기존 단언은 bytes까지 그대로다.
- **CR:** 시험, 문서, 추록 모두 `b"\r"`가 0이다.

## 3. Oracle 독립성

- **손 literal:** `staging_detail`은 6 key dict를 손으로 만든다. 제품 `_detail`(library.py:214-229)의 key 집합과 같다.
  - `frames`: 4 × 블록 수(12, J1은 8)
  - `tail_bytes`: 0 또는 8(J1)
  - `status`: 행마다 손으로 쓴 값
  - `chunk_id`: 거부·분류 행은 `None`
- **source:** 시험이 만든 staging 폴더 이름(`path.name`)이다.
  - 제품은 복구 갈래에서 `path.name`을 쓴다. 거부 갈래에서는 `_display_name(path.name)`(`identifier` 정규화)을 쓴다.
  - 시험 staging 이름은 identifier(`c1`)라 두 값이 같다. 추록 FU-2에도 그렇게 적혀 있다.
  - 이름이 identifier가 아니면 그 앞의 `identifier(path.name)`에서 이미 INVALID/`None`이 된다. 그래서 이 근사가 틀리는 경우는 없다[판독].
- **복구 행의 chunk_id:** 카탈로그의 실제 id(`got["chunk_id"]`)와 비교한다. 같은 함수에서 `re.fullmatch(r"recovered-[0-9a-f]{40}")`로 형식도 단언한다.
  - 이 값은 제품에서 읽은 것이다. 하지만 `_recovery_id`를 다시 계산하지 않는다는 봉인 원칙에 맞다.
  - E 행이 같은 id가 A1 쪽에서도 나오는지를 독립적으로 비교한다.
- **E 행:** 형제 library 두 개를 만든다(`tmp_path/torn`, `tmp_path/absent`).
  - 비교 대상은 결과 dict 전체 `==`, 카탈로그 `to_dict()` 목록 `==`, 각 쪽 staging fingerprint 불변이다.
  - 비교 기준은 시험이 같은 실행 안에서 계산한 A1 결과이고, 제품에서 기대값을 읽어 오지 않는다.
  - 결과와 카탈로그에는 시각 값이나 절대 경로가 없다. 그래서 비교가 흔들리지 않는다[판독: `_recover_session`, `finalize_unfinished`, `ChunkDescriptor.to_dict`].

## 4. 추록 순서와 E-Z1 정정

- **mtime 순서(+0900):**

  | 시각 | 사건 |
  |---|---|
  | 08:38:52 | candidate 복사 |
  | 08:39:44.97 | 추록(정정본) |
  | 08:40:01 | run.py |
  | 08:40:53.96 | apply_fu.py |
  | 08:40:54.23 | 시험 |
  | 08:41:02~ | nodes·실행 |
  | 08:42:02 | 변이 JSON |

  checkpoint의 순서도 같다: 봉인 → 출발 bytes 복사 → 정정(시험 전) → 시험. 정정본이 시험보다 먼저다.
- **추록과 행:** FU-3의 E 11행, 조인 기존 행(T·P·A1·F2 첫 복구·J1·K, 거부 5행, F1, Z1), 그리고 I2를 바꾸지 않은 것이 시험과 일치한다. 분모는 29 → 40이다.
- **E-Z1 정정은 정당하다.**
  - BASE `813f35b`의 `_staging_prefix`는 `schema(read_json(descriptor))`를 부르고, 빈 descriptor에서 `ValidationError`를 낸다.
  - `_finalized_staging`은 이 `ValueError`를 잡아 `_detail("staging", name, "INVALID")`를 돌려준다.
  - 찢긴 쪽은 INVALID이고 A1 쪽은 `CANDIDATE_NOT_ADOPTED`(frames 12)이므로, E-Z1은 BASE에서 FAIL이다.
  - 작성자 BASE 실행(`runs/fu-base-lf`)은 28 FAIL / 12 PASS다. E-Z1이 FAIL에 있고, PASS는 E-P1·E-P2와 P1·P2·P3·P6·A1·I1·I2·I3·J2·J3다.
- 첫 봉인본 `bda12dcd`의 bytes는 남아 있지 않다(§7 참고 1).

## 5. 변이 (실행 로그 판독)

| 변이 | 편집 | 실패 | 단언 위치(로그) |
|---|---|---|---|
| PB-D | 편집이 pB 원본 `1bb88daa`와 같다(다른 것은 `expect`뿐) | 20: T1~T7, K1, K2, F2, J1, F1, E-T1~T7, E-F1 | `:169` detail 전체 11회(T·K·F2·J1). 메시지는 "Left contains 1 more item: {'descriptor': 'UNREADABLE'}". `:419` E 결과 `==` 8회. `:303` F1 detail 1회 |
| FU-DZ | `_finalized_staging`에서 key를 더함 | Z1, E-Z1 | `:337` Z1 detail 전체, `:419` |
| FU-WZ | FINALIZED 분류에서 warning을 더함 | Z1, E-Z1 | `:335` warnings `==`, `:419` |
| FU-WF | `finalize_unfinished`에서 recovery warning을 더함 | F1, E-F1 | `:299` recovery warnings `== []`, `:419` |
| FU-DR | 거부 detail에 `reason` key를 더함 | P3, I1, I3, J2, J3 | `:177` 거부 detail 목록 `==` 5회 |
| MT-14 | 편집이 STG `MT-14`와 같다 | 20(PB-D와 같은 행) | `:160` warnings `==`, F1 `:299`, E `:419` |

- 모든 변이가 error 0이고, 기대 행 누락 0, 기대 밖 실패 0이다(`mutants-fumut.json`).
- **대조:** PB-D를 STG 시험 위에 걸면 29 passed다(`runs/stgcontrast-pb-d`, 시험 overlay `d103f1e8`). pB r2의 생존 결과와 같다.
- **O-2 변이의 대조(판독, 실행하지 않음):** 이전 F1·Z1·거부 단언은 포함 여부, 개수, `(kind, status)`만 봤다. 그래서 FU-WF·FU-WZ·FU-DZ·FU-DR은 STG 시험에서 살아남는다. 이 변이들이 O-2의 빈틈을 정확히 겨냥한다는 뜻이다.

## 6. 재현 (검토자, 이 PC)

- **자원:** RAM 여유 13.0 GB, 커밋 여유 8.27 GB(기준 6 GB / 2 GB 충족)
- **tree:** scratchpad에 `git -c core.autocrlf=false archive 813f35b | tar -x`로 풀었다. 그 위에 STG 후보 `library.py`(`158b48a4`), FU 시험(`ab6878b4`), FU 문서(`5a69e4ff`)를 덮었다.
- **import 출처:** `python -I`에서 `sys.path`에 tree/src를 넣었다. `recoryn.__file__`이 tree 안인지 단언했다. K1·K2의 자식 process를 위해 `PYTHONPATH`도 같은 tree로 맞췄다.
- **결과:**

  | 실행 | 결과 |
  |---|---|
  | 대조: 모듈 하나, 한 process, `-W error::ResourceWarning` | **40 passed**(14.60 s) |
  | PB-D(편집은 `review-pb-r2/tools/PB-D.json` 그대로, 각 span 1회 확인, 변이 후 `library.py` `5c7dabc5…`), 같은 방식 1회 | **20 failed / 20 passed**(14.76 s) |

  PB-D의 실패 행과 위치(`:169` ×11, `:419` ×8, `:303` ×1)는 작성자 결과와 같다. 로그는 `review-root-r1/pbd-r1.log`(`20d53a21…`)에 있다.
- **정리:** scratch tree를 지웠다. STG 후보 3파일과 FU `sha256.txt`를 다시 확인했고 그대로다. `git status`는 시작 때와 같다(미추적 4건).

## 7. 관찰

### S3-1. 추록 FU-4 변이 표의 기대 행이 실제 `expect`보다 적다

- 추록의 PB-D 행은 잡을 행을 "T1~T7·K1·K2·F2·J1의 detail literal, E-T1~T7"(18행)로 적는다. MT-14 행은 "T·F2·J1·K, E-T"로 적는다.
- 그런데 시험 뒤(08:42)에 만든 변이 JSON의 `expect`와 결과는 F1·E-F1을 더한 20행이다.
- 이유는 F1이 이제 detail 전체와 warnings `== []`를 보기 때문이다. KILLED 판정이 더 엄격해진 쪽이라 해는 없다. 하지만 봉인 추록과 변이 기대가 글자로 맞지 않는다.
- **권고:** 공개 전에 추록 뒤에 "PB-D·MT-14는 F1·E-F1도 잡는다(F1 조임의 결과)"를 덧붙이거나, report에 차이를 적는다.

### S3-2. SB-6 전체 결과 동치를 아직 못 지키는 갈래

- F2의 두 번째 결과(ALREADY_RECOVERED)는 detail이 여전히 `(kind, status)`만 본다. 찢긴 descriptor의 재복구 때만 key를 더하는 변이는 살아남는다[판독].
- J1·K1·K2·F2에는 E 행이 없다. 그래서 warnings와 staging detail 밖의 최상위 결과 key 추가는 E 대상(T·F1·Z1)에서만 잡힌다.
- F1 시험 자체는 `chunk_id` 형식을 정규식으로 보지 않는다. 다만 A1 행이 같은 경로의 형식을 단언한다.
- 추록 FU-5에 범위 밖이 일부 적혀 있지만, F2 두 번째 결과와 J1·K의 결과 전체는 따로 적혀 있지 않다.
- **권고:** 막지 않는다. 다음 단위에서 E-F2(두 번째)·E-J1을 더하거나, FU-5에 범위 밖이라고 적는다.

### S3-3. 사례 문서 머리의 근거가 FU를 가리키지 않는다

- 사례 문서 4행(근거)과 5행(경우의 수)에는 `decisions-r3.json`, pB r2 `report.md`, `build/stg-torn-01-fu/case-space-addendum-fu.md`가 없다. FU는 §2 표, 새 bullet, §3 결과 행에만 나온다.
- 문서 변경은 대체로 덧붙이기이고 내용도 일관된다. 바뀐 곳은 6행의 행 수, §2 제목, "복구 결과" bullet에서 frames·tail 문장을 "detail 전체" bullet로 옮긴 것뿐이다.
- **권고:** 공개 전에 4·5행에 FU 근거를 한 줄 덧붙인다.

### 참고(개수에 넣지 않음)

1. 첫 봉인본 `bda12dcd`의 bytes를 보관하지 않았다. "행·기대 불변, BASE 예상 수만 정정"은 작성자 진술과 checkpoint로만 확인된다. 정정본이 시험보다 먼저라는 것과 정정 내용이 기술적으로 맞다는 것은 확인했다. 앞으로는 바뀐 봉인본을 지우지 말고 보관하기를 권한다.
2. 작성자 실행은 `-W error::ResourceWarning` 없이 돌렸다(`pytest_args: []`, pyproject에 filterwarnings 없음). 검토자 재현은 이 옵션으로 40 passed다.
3. 작성자의 실행·변이 overlay에는 문서가 FU 문서가 아니라 STG 문서(`bb4c1b8e`)로 들어갔다. 문서는 생성 시각이 08:45로 실행보다 늦다. 시험 결과에는 영향이 없다.
4. CRLF는 검토자가 다시 돌리지 않았다(배정 범위). 작성자의 `fu-crlf1` summary는 eol crlf, 시험 `ab6878b4`, 제품 `158b48a4`로 40 passed다.

## 8. 운영

- 저장소 파일 수정, Git 쓰기, herdr, 네트워크, 자동 메모리, Workflow, 하위 에이전트는 모두 0이다.
- 쓴 것은 `build/stg-torn-01-fu/review-root-r1/pbd-r1.log` 하나다. report.md는 쓰기가 거부되어 이 텍스트로 대신한다.
- 무거운 실행은 하지 않았다(모듈 1개를 2회, 각 15 s 정도).

## 재확인(rcy-claude-pb, r2 대상, ACCEPTABLE S3 0) 원문

ACCEPTABLE — STG-TORN-01-FU r2 재확인 R1(rcy-claude-pb, STG-TORN-01 r2 재확인자, root 알림 r200) / OPEN S0 0 · S1 0 · S2 0 · S3 0. 판정 r4의 S3-1·S3-2·S3-3이 모두 반영됐다.
- **시험:** bytes는 pA 후보 `ab6878b4` 그대로다.
- **사례 문서:** 4·5행만 바뀌었다(`5a69e4ff` → `ff32a03c`). 새로 가리키는 경로 다섯 개가 모두 있다.
- **추록 r2:** 봉인본 `c8f76fe8` bytes 전체 + 603 bytes 덧붙임이다. 봉인본은 그대로 보관됐다.
- **STG bytes:** STG 3파일이 공개 commit `ebed3fb`(지금 main)와 같다.
- **실행:** `ebed3fb` 정확 tree + r2 두 파일로 **40 passed**(`-W error::ResourceWarning`)다.
- 검토자 판정이며 최종 승인 아님

# STG-TORN-01-FU r2 재확인(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 알림 | root r200 |
| 기준 판정 | `build/stg-torn-01-contract/decisions-r4.json` `7e60efde` |
| 대상 | `r2/report.md` `83b68af0`, r2 후보 시험 `ab6878b4`·사례 문서 `ff32a03c`, 추록 `r2/case-space-addendum-fu.md` `585e43c7`, `make_r2.py` `0743eb37`, `proof-r2.json` `7b65afb7`, spec `872bfd83` |
| 원 후보(pA) | 시험 `ab6878b4`, 사례 문서 `5a69e4ff`, 봉인 추록 `c8f76fe8` |

## 1. 판정 r4 대조

| 판정 항목 | 결과 |
|---|---|
| **S3-1** "PB-D and MT-14 also kill F1/E-F1"을 추록에 한 줄 | 맞음. "FU-4 보강(S3-1)"이 그 문장과 근거를 적는다.<br>근거 문장도 기록과 같다: `mutants-fumut.json`에서 PB-D·MT-14 모두 `failed` 20행에 `STG-TORN-F1`과 `STG-TORN-E-F1`이 있고, `missing`·`extra`는 0이다(직접 확인) |
| **S3-2** F2 두 번째 결과와 J1/K 결과 전체 동치를 FU-5 범위 밖으로(새 행 없음) | 맞음. "FU-5 보강(S3-2)"이 F2의 ALREADY_RECOVERED detail 전체와 J1·K1·K2·F2의 결과 전체 동치를 범위 밖으로 적는다. 시험 bytes는 그대로다 |
| **S3-3** 사례 문서 4·5행이 decisions-r3, pB r2 보고서, FU 추록을 가리킴 | 맞음. 바뀐 줄은 정확히 [4, 5]다.<br>4행: `decisions-r3.json`(O-1)·`decisions-r4.json`·`build/stg-torn-01/review-pb-r2/report.md`(내 STG r2 재확인 `8f11959f`)<br>5행: 봉인 추록과 r2 덧붙임<br>다섯 경로 모두 있다. `decisions-r4.json`을 더 가리킨 것은 FU 수락 판정이라 맞다 |
| **note** 바뀐 봉인 파일은 지우지 말고 보관 | 맞음. 원 봉인 추록 `c8f76fe8`이 그 자리에 그대로 있다. r2 추록은 그 bytes 전체로 시작한다(prefix 확인) |

## 2. 공개 STG 위에 얹힘

- `ebed3fb`는 이제 main이다(`git log -1 main`). 다음 세 파일의 `git show ebed3fb:` sha256이 pA가 FU 기준으로 쓴 값과 같다.
  - `library.py` `158b48a4`
  - STG 시험 `d103f1e8`
  - STG 사례 문서 `bb4c1b8e`
- 그러므로 FU 두 파일이 공개 commit 위에 그대로 얹힌다.
- CR은 r2 문서·추록 모두 0이다.

## 3. 재현

| 실행(`review-pb-r1/runs/`) | 결과 |
|---|---|
| `fu-r2-lf`: `git archive ebed3fb` + r2 시험·문서(접두 단언), `-B`, `-W error::ResourceWarning`, import 출처 tree 단언 | **40 passed**(14.1 s). L34: RAM 13.0 GB·커밋 8.8 GB |

- 실행기는 `review-pb-r1/tools/run.py`다. 시험 bytes가 root 검토 r1 때(40 passed, PB-D 20 failed)와 같으므로 변이는 다시 돌리지 않았다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- 쓰기는 `review-pb-r1/`(보고서, checkpoint, `tools/run.py`, `runs/fu-r2-lf`)와 scratchpad(끝나고 지움)뿐이다. 작성자 산출은 읽기만 했다.
