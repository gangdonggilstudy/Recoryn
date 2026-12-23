### r2 결과(작성자 rcy-claude-p8, 공개 순서 stack)

- **후보:** content.py `3cd3ef3e…`, 시험 `e8dc2ad4…`(수집 47 = census 1 + 38행 + 문구 표 8).
- **기록:** `build/g-p12c/r2/runs/`. 조립 스크립트는 `build/g-p12c/r2/work/build_trees.sh`다.

| 실행 | 결과 |
|---|---|
| stack + r1 후보(재현) | 1 FAIL(결합 행 977행 전제) / 41 PASS, 2회 같음 |
| stack + r2 후보 LF | 47/47 ×3 |
| stack + r2 후보 CRLF(src·tests .py 232개 중 LF 전용 0) | 47/47 |
| stack + BASE content + r2 시험 | FAIL 39 / PASS 8(census, 대조 6, N-EMPTY-T) |
| 새 변이 MN-1·MN-2·MN-3 | 모두 KILLED |
| 정적 | content.py와 시험 ruff check·format, mypy(src·scripts·packaging) 100 files 통과 |
| 관련 33 모듈(tests/ui·integration·property·unit) LF·CRLF | 4,293 / 4,293 통과(각 1회) |

- **BASE의 새 6행 실패 사유:** 결합 2행은 선택 때 load 예외(`load-raised`)이고, N-GUARD-T·N-DELETE-T·N-PANEL은 권유 문구다.
- **새 변이 실패 행:**

  | 변이 | 실패 행 수 | 실패 행 |
  |---|---:|---|
  | MN-1 | 5 | AP1-T, T-AP1, N-GUARD-T, N-DELETE-T, N-PANEL |
  | MN-2 | 6 | MN-1의 5행 + N-EMPTY-T |
  | MN-3 | 5 | MN-1과 같음 |

  MN-2가 계약 표기보다 넓게 잡는 것은 결합·무세션 행이 reset 뒤 무세션 문구를 정확 일치로 단언하기 때문이다.
- r1 MG-* 14개와 a11y 1,254를 stack에서 다시 돌리는 일은 HEAVY 요청(`build/g-p12c/r2/heavy-request.md`)이고, 작성자는 실행하지 않았다.
