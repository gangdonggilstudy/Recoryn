### r2(공개 사슬 끝 `22b0eb5` + GS-P01c 후보, `build/gs-p01c/r2/runs/`)

- **사본:**
  - `cand`: `git archive 22b0eb5` + GS-P01c main.py `d6e301c6…` + r2 시험
  - `base`: `22b0eb5` + r2 시험만
  - `crlf`: autocrlf=true archive + 같은 두 파일 CRLF(src·tests .py 239개 중 LF 전용 0)
  - `mut`: 변이 전용
- **시험:** `tests/ui/test_gsp01c_warning_slot_ui.py` `7d6b7f65…`. r1 `2b8c4ef3…` 대비 +15/−0이고, 수집 70은 그대로다.
  - K1 사실에 `deletion_status` 부분 단언 2개(저장 대기 수와 같은 `삭제 대기 N건`, `재시도 필요`)를 더했다.
  - LT-07에 suspend 뒤 영수증·이력 문구 4개, LT-08에 resume 뒤 READY 1개를 더했다.

| 실행 | 결과 | 기록 |
|---|---|---|
| 후보 LF | 70/70 ×3(16.7~17.2초) | `cand-lf-1~3` |
| 후보 CRLF | 70/70 | `cand-crlf-1` |
| BASE | 70 FAIL / 0 PASS. 전제 오류 0이고, 모든 행의 사유에 결과 영역(`operation_status`) 부재가 있다 | `base-1` |
| 필수 변이 11(`work/mutants_c.py`) | 실패 행 수 R05b 2, R05d 2, MO-1 26, MO-2 66, MO-3 66, MO-4 7, MO-5 12, MO-7 8, MO-8 4, MG10 31, MG11 3. **11/11 KILLED**이고 실패 행 집합이 r1 실측과 같다. 계약 표기 목표 행 누락 0 | `mut-*` |
| 새 단언의 판별(선택, `r2/work/mutants_power.py`) | MP1(resume이 이력을 다시 감사하지 않음)은 LT-08의 "resume 감사 뒤 영수증 READY"가 잡는다. MP2(suspend·resume이 영수증을 무효화하지 않음)는 LT-07의 "suspend 뒤 영수증 UNAVAILABLE"이 잡는다. 둘 다 1 FAIL / 1 PASS(LT 2행만 실행) | `mut-MP1`, `mut-MP2` |
| 관련 모듈 회귀 37개(재적층 34 + G11b·G-P13b c-e·c-f의 MainWindow 시험) | LF **4,413/4,413**(652초), CRLF **4,413/4,413**(561초) | `reg-lf`, `reg-crlf` |
| 정적 | 시험 ruff check·format PASS. main.py는 r1과 bytes가 같다(r1 정적 결과 유효) | — |

- **재적층(G-P12c r2b 위, r46, `build/gs-p01c/restack-r46/`, GSC-R1-03):**
  - GS-P01c + G-P12c 117/117(LF·CRLF), BASE 70 FAIL, 필수 변이 11/11 같은 행
  - 관련 34 모듈 LF·CRLF 각 **4,363/4,363**
  - **HEAVY(root 승인) `tests/ui/test_basis_a11y_ui.py` LF·CRLF 각 1,254/1,254 PASS**
- 이 사슬에서 GS-P01c의 BASE main.py는 8e4e533부터 22b0eb5까지 같다. r2 시험만 바뀌었으므로 a11y는 다시 돌리지 않았다.
