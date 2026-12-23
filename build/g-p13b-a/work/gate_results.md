- **실행 tree.** `git archive 8e4e533` 488파일을 blob id로 대조하고 후보 코드·시험 4파일을 덮었다. 실행기는 `build/g-p13b-a/work/run_tests.py`이고, 기록은 `build/g-p13b-a/runs/<label>/`다. 각 실행은 1회이고 자동 retry는 0이다.

| 게이트 | LF | CRLF |
| --- | --- | --- |
| 두 모듈 전체(`tests/unit/test_manual_models.py`, `tests/ui/test_manual_model_ui.py`) | 1171/1171(22.1초) | 1171/1171(23.4초) |
| 수집 ID | G13B-A-01~21(계약 cases r2 a.3과 같음), skip 0 | 같다 |
| 관련 4모듈(`tests/integration/test_model_bundle.py`, `tests/unit/test_diarization.py`, `tests/integration/test_diarization_independent.py`, `tests/unit/test_inference.py`) | 598/598(41.4초) | 598/598(36.7초) |
| 정적(tree 안) | ruff check·format(변경 4파일), `mypy src/recoryn scripts packaging` 100파일 0 issue | — |
| CI core job 전체(CRLF checkout, coverage 예산) | root 원격 CI(gate commit `167ceb5`, branch `task/g-p13b-a-gate`). 결과는 root가 기록한다 | |

**변이(HEAVY 승인 1건, 2026-12-23, 21개를 순차 실행해 475.6초).** 변이마다 두 모듈 전체를 한 프로세스로 돌렸다.

| 결과 | 변이 → 실패한 계약 검출 행 |
| --- | --- |
| 필수 19/19 KILLED | MY8 → A-01·02, MY1 → A-03, MLA-1 → A-05·08·09, MLA-2 → A-06, MLA-3 → A-10·12, MLA-4 → A-11·13·20, MLA-5 → A-14, MLA-6 → A-15·21, MLA-7 → A-10·12, MLA-8 → A-20, MLA-9 → A-15·21, MLA-10 → A-17, MLA-11 → A-07, MLA-12 → A-07, MLA-13 → A-13, MLA-14 → A-11, MLA-15 → A-16, MLA-16 → A-11·13, MLA-17 → A-18 |
| 선택 MLA-19 KILLED | A-04(그리고 A-16) |
| 선택 MLA-10b SURVIVED | 해제의 표 제거가 `users`만 다시 보고 객체 동일성은 보지 않는 부분 변형이다. 같은 record에 다른 `_Use`가 들어오려면 그 사이에 retire와 재복제가 끝나야 하는데, 결정적 트리거가 없다(검토 r2 O-3, 예상대로 생존) |
| 선택 MLA-18 미생성 | 조회를 lock 안에서 하는 결함이다. hook이 실패하면 모듈 lock이 풀리지 않아 같은 프로세스의 나머지 시험이 멈출 수 있다. 그래서 만들지 않았다 |

- 실행 전 L34를 확인했다. 실행 중 최저값은 RAM 8.2 GB, commit 4.9 GB였다. TEMP 잔여는 0이다.
- **남은 위험·미검증.**
  - 실제 수 GB 사본 해제의 UI 스레드 시간(D5 A)은 재지 않았다.
  - 실제 NTFS cluster 할당 여유는 실측하지 않았다(상한 추정).
  - TEMP와 녹음 라이브러리가 다른 볼륨이면 해제해도 녹음 공간은 늘지 않는다.
  - 실제 모델·STT·네트워크는 쓰지 않았다.
