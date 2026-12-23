# HEAVY 요청 — G-P13b-a(rcy-claude-p9, root 배정 r60)

요청 시각은 이 파일을 쓴 2026-12-23(KST 오후)이다. 승인 전에는 아래 작업을 돌리지 않는다. 승인 범위 밖의 다른 시험도 그동안 돌리지 않는다.

## 1. 지금까지(가벼운 실행, 끝남)

| 게이트 | 결과 |
| --- | --- |
| 신규 21행 + 두 모듈 전체(`tests/unit/test_manual_models.py`, `tests/ui/test_manual_model_ui.py`) | LF 1171/1171(22.1초), CRLF 1171/1171(23.4초). 수집 ID = G13B-A-01~21 |
| 관련 4모듈(`test_model_bundle`, `test_diarization`, `test_diarization_independent`, `test_inference`) | LF 598/598(41.4초), CRLF 598/598(36.7초) |
| 정적(tree 안) | ruff check·format(변경 4파일), `mypy src/recoryn scripts packaging` 100파일 0 issue |
| 변이 배선 확인 | MY8 1개만 돌렸다(20.4초): KILLED, 실패 행은 정확히 A-01·A-02 |

## 2. 요청 A — 필수 변이 묶음(19 + 선택 2)

- **명령.** `D:/project/Recoryn/.venv/Scripts/python -I -X utf8 -B build/g-p13b-a/work/run_mutants.py`(cwd 저장소 루트)
- **내용.** `work/mutants/` 21개(필수 19, 선택 MLA-10b·MLA-19)를 한 번에 하나씩 돌린다. 변이마다 두 모듈 전체(1171 node)를 한 pytest 프로세스로 돈다. MY8은 이미 돌았으므로 다시 돌아도 같다.
- **비용.** 변이당 약 21초이므로 21개에 약 8분이다. 동시 프로세스는 1개다. 실행기가 매 실행 전에 L34(RAM ≥ 6 GB, commit ≥ 2 GB)를 확인하고, 미달이면 멈춘다. TEMP는 C:이고 실행 뒤 지운다.
- **산출.** `runs/m-<ID>/`, `runs/mutants-summary.json`이다. 판정 기준은 계약 검출 행이 하나라도 실패하는 것이다.
- **선택 MLA-18**(lock 안 조회)은 만들지 않았다. hook이 실패하면 모듈 lock이 풀리지 않아 같은 프로세스의 나머지 시험이 멈출 수 있기 때문이다.

## 3. 요청 B — CI core job 전체(CRLF tree + coverage 예산)

- **근거.** 제품 2파일이 바뀐다. 작성자 READY 게이트에 전체 CRLF suite와 coverage 예산을 넣는 규칙이 있다. 큐레이션한 선택 실행은 대체가 아니다.
- **내용.**
  - tree: `8e4e533` 위에 후보 5파일을 덮는다(`build/g-p13b-a/candidate/`, hash는 아래)
  - core.yml 순서: `ruff check src tests scripts packaging`, `ruff format --check …`, `mypy src/recoryn scripts packaging`, `pytest -q -p no:cacheprovider -W error::ResourceWarning --cov=recoryn --cov-branch --cov-report=json:coverage.json --cov-fail-under=85`, `python scripts/check_coverage.py coverage.json`
- **실행 주체.** 무거운 전체 실행은 root만 돌린다는 규칙에 따라 root의 `build/orchestrator-tools/qa_crlf_tree.py` 사용을 권한다. root가 작성자 실행을 승인하면 내 실행기로도 돌릴 수 있다.
- **비용.** 이전 전체 실행 기준으로 약 40분이고, 프로세스는 1개다.

## 4. 후보 파일(sha256, LF)

| 파일 | sha256 |
| --- | --- |
| `src/recoryn/models/_artifact_io.py` | `332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c` |
| `src/recoryn/ui/models.py` | `5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6` |
| `tests/unit/test_manual_models.py` | `d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca` |
| `tests/ui/test_manual_model_ui.py` | `5004b0ee92242b970056c9851e2906960a9609caefae6692607e9962d02df0ac` |
| `docs/testing/g13-manual-model-cases.md` | `daf3f2d2c6ad997dbdf35d0c106b1af5ffb74538470b53f0cc81ca97917b2905` |

- **사례 문서.** 표의 사례 문서 hash는 아직 HEAD 사본의 것이다. 절 `§G-P13b-a`(초안 `work/section.md`)는 HEAVY 결과를 채운 뒤 덧붙인다. 시험·스크립트가 `docs/` 아래 `.md` 본문을 읽는 곳은 없다(`git grep` 확인). 그래서 문서만 바뀌어도 실행 결과는 유효하다. 코드·시험 4파일의 hash는 최종 값이다.

## 5. 승인 뒤 할 일

결과를 사례 문서 절 `§G-P13b-a`의 게이트 표와 `report.md`에 채운다. 첫 줄 REVIEW_READY는 두 요청 결과를 확인한 뒤에만 쓴다.
