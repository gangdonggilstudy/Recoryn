REVIEW_READY — G-P13b-a(대기 봉인 사본의 해제 조건, 기능·오류 수정). BASE main `8e4e533`, 후보 5파일(제품 2, 시험 2, 사례 문서 1). 신규 21행(unit 19, ui 2)이 두 모듈 전체 LF·CRLF 1171/1171에서 PASS다. 관련 4모듈은 LF·CRLF 598/598이다. tree 안 ruff·mypy(100파일)는 PASS다. HEAVY 변이는 필수 19/19 KILLED이고, 모두 계약 검출 행에서 실패했다(선택 MLA-10b는 예상대로 생존). CI core 전체(CRLF + coverage)는 root 원격 CI(gate `167ceb5`)가 판정한다. 작성자(p9)는 계약 작성자이므로 검토는 다른 세션이 한다.

# G-P13b-a 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 배정 r60, HEAVY A 승인. 작성자는 rcy-claude-p9다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 계약 | G-P13b r2 단위 a(`build/g-p13b-contract/r2/`, contract `ea769387…`, cases `79b38c94…`), 판정 `decisions-r1.json`·`decisions-r2.json`(R2-01, O-1, O-5) |
| BASE | main `8e4e533`. `e76cf56` 이후 바뀐 파일은 `ui/main.py`뿐이고, 대상 파일은 bytes가 같다(계약 줄 번호 유효) |
| 경우의 수 | `case-space.md`를 코드보다 먼저 봉인했다(`c1c77183…`, 2026-12-23T07:11:28Z, 후보 0). §A는 계약 cases r2 단위 a 절 bytes 그대로다 |
| 문서 BASE | `build/g-p13b-ci/publish/compose/g13-manual-model-cases.md`(`483be12a…`, d·c-i 절 포함). 그 뒤에 `§G-P13b-a`를 덧붙였다 |

## 1. 구현(후보 `candidate/`)

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/models/_artifact_io.py` | `RELEASE_MARGIN = 256 MiB`. `_reserve_bytes(total)` 한 벌(`_reserve`도 이것을 씀). `release_low_space()`. 재사용 경로의 이름 목록 검사. `__all__`. 산출 스크립트는 `work/edit_product.py`(HEAD bytes에서 정확히 한 번 바꿈) |
| `src/recoryn/ui/models.py` | `refresh_cleanup`이 `release_low_space()`를 먼저 부르고 `cleanup_pending()`을 센다(O-1) |
| `tests/unit/test_manual_models.py` | 상단 import, helper(`Space`·`HookGuard`·`bounded` 등), G13B-A-01~19 |
| `tests/ui/test_manual_model_ui.py` | G13B-A-20·21(`world.bridge.tick()`) |
| `docs/testing/g13-manual-model-cases.md` | 문서 BASE 뒤에 `§G-P13b-a`(삭제 0) |

- **`release_low_space()`.**
  1. lock 안에서 대기 봉인 사본 목록을 뜬다.
  2. lock 밖에서 사본마다 자기 io로 사본 폴더의 `disk_usage`를 조회한다. 모두 닫기보다 먼저다.
  3. `free < _reserve_bytes(total) − RELEASE_MARGIN`이거나 OSError이면 고른다.
  4. lock 안에서 `users == 0`이고 같은 객체일 때만 표에서 뺀다.
  5. lock 밖에서 `_close_now`로 닫는다. 디스크 조회 예외는 밖으로 나가지 않는다.
- **재사용 경로(R2-01).** 원본 재검사 뒤 lock 밖에서 `_exact_listing`을 한다. 한 `_LOCK` 구간에서 판정과 표 제거를 한다.
  - 일치하면 재사용한다.
  - 불일치이고 대기이며 같은 객체이면 표에서 빼고, lock 밖에서 닫은 뒤 새로 복제한다.
  - 그 밖은 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(D14 A).
- **`ai_bridge.py`는 바꾸지 않았다.** gate commit `167ceb5`의 코드·시험 4파일은 이 후보와 bytes가 같다(읽기 대조).

## 2. 게이트

| 게이트 | 결과 |
| --- | --- |
| 두 모듈 전체 | LF 1171/1171(22.1초), CRLF 1171/1171(23.4초). 신규 ID = G13B-A-01~21, skip 0 |
| 관련 4모듈 | LF 598/598(41.4초), CRLF 598/598(36.7초) |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS. `mypy src/recoryn scripts packaging` 100파일 0 issue |
| 변이(HEAVY A, 475.6초) | 필수 19/19 KILLED(계약 검출 행 실패). 선택 MLA-19 KILLED(A-04), MLA-10b SURVIVED(O-3, 예상). MLA-18 미생성(hook 실패 때 lock이 남음) |
| CI core 전체(CRLF checkout, coverage 예산) | 요청 B를 root가 원격 CI로 대신한다(gate `167ceb5`, `task/g-p13b-a-gate`). **결과 대기 — root가 기록** |

- **작성 중 고친 것.**
  - mypy가 재사용 경로의 bool 변수 `current`와 freeze 꼬리의 `_Use` 변수 `current`가 겹친 것을 잡았다. `same`으로 바꾸고 HEAD bytes에서 다시 적용했다.
  - 시험 두 파일은 ruff format으로 정리했다.
  - MLA-4 변이의 기준 문자열이 `release_idle`과 겹쳐 좁혔다.
- **HEAVY 운영.** 시작 직전 L34는 RAM 11.2 GB, commit 6.4 GB였다. 실행 중 최저값은 8.2 GB, 4.9 GB였다. 실행 중 다른 시험은 0이다. MY8 배선 확인 1회(20.4초)는 요청 전에 가볍게 돌렸다.

## 3. 정정·관찰

- **봉인 뒤 정정 1건.** case-space §1(R2-03 문구)은 Whisper 파일 수 상한 8을 "필수 3 + 선택 3 + license 2"로 적었다. 맞는 내역은 "필수 3 + 선택 최대 2(두 vocabulary 동시 거부) + license 최대 3"이다. 합계 8과 결론은 같다. 봉인본은 그대로 두고 사례 문서 절 §1에 적었다.
- **O-3.** MLA-10b(표 제거의 객체 동일성만 뺌)는 생존한다. 같은 record에 다른 `_Use`가 끼려면 그 사이에 retire와 재복제가 끝나야 하는데, 결정적 트리거가 없다. 선택 행 후보로 남긴다.
- **R2-01 선택 변이**(판정과 pop을 두 lock 구간으로 나눔)는 결정적 행이 없어 기록만 했다.
- **반환값.** `release_low_space()`의 닫은 수는 시험에서 단언하지 않는다. 같은 프로세스의 다른 대기 사본이 실제 디스크 상태로 닫힐 수 있기 때문이다.
- **미검증.**
  - 수 GB 사본 해제의 UI 스레드 시간(D5 A)
  - 실제 NTFS cluster 할당 여유
  - TEMP와 녹음 볼륨이 다를 때의 효과(OBS-13b-4)
  - 실제 모델·STT·네트워크
  - CI core 전체(root 진행 중)

## 4. 운영

- 하위 에이전트는 0이고, Workflow 도구는 쓰지 않았다. 동시 시험 프로세스는 언제나 1개였다.
- 쓰기 범위는 `build/g-p13b-a/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다. gate commit은 root가 만들었다.

## 5. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `case-space.md` | 18283 | `c1c7718356b0326d8adfea5f37da0090648b8a3d78248a334363f0033e7c27ba` |
| `work/case-space-seal.txt` | 141 | `e176f833814bdbd9c3e32ae06a5dd96037c3b05a26517b8d387d1e18741df5d9` |
| `candidate/src/recoryn/models/_artifact_io.py` | 39360 | `332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c` |
| `candidate/src/recoryn/ui/models.py` | 35883 | `5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6` |
| `candidate/tests/unit/test_manual_models.py` | 72671 | `d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca` |
| `candidate/tests/ui/test_manual_model_ui.py` | 30680 | `5004b0ee92242b970056c9851e2906960a9609caefae6692607e9962d02df0ac` |
| `candidate/docs/testing/g13-manual-model-cases.md` | 119902 | `2b70010403e653268d3961ad0adbe623f9e4ae11a7a005aab6a77b888d4e6755` |
| `heavy-request.md` | 4084 | `d545242674438560c2af6b415a168c2c6560ea3ee52c5e08ad61f072e8764143` |
| `work/edit_product.py` | 7158 | `ce47f8f081e8c43cfbe572c82111d67ac4c6dfd61aa0ef435674d8b988b08f39` |
| `work/unit-section.py` | 16002 | `c5ac01ef71e294d31668710a6debda7a81d79599a8509397cb9ec480362e8fb5` |
| `work/section.md` | 3769 | `a172ccd9d2e0d7afde22e46dc84b40c563471c802cd478c7cd491572d48d8069` |
| `work/gate_results.md` | 2664 | `9d1b0152857fcf2271286da515f974b6cc486661e0e50fea36126c7b016ea73b` |
| `work/run_tests.py` | 5604 | `a9823ed7f46654169ce3205f15f0dea3bb1cd24491cbf22e660b06856624998b` |
| `work/run_static.py` | 2018 | `0da3f3b36f5b6447c1b7110ade13884b5ed3befdad21b3e14ea8358818f33452` |
| `work/make_mutants.py` | 6332 | `4a49ee6924816165966c0f02889f4bbda234d3c46fd38c90633653d6c40fe913` |
| `work/run_mutants.py` | 2858 | `00bbd86ecb80bb42a05ea5f519199238392d7c6515f8f508a21dce6d79f67f5b` |
| `work/mutants/mutants.json` | 5624 | `e86a037a5afd0304ee75540c606127234d22a56eb4217a92ab9f73d47f85f6e2` |
| `runs/mutants-summary.json` | 12103 | `1b5cc23aa1a5320699a17b4f0c7f36075bbbf84720daa15c193be4d10d75e22f` |
| `checkpoint.md` | 1811 | `73aed617360815293eccb8cd37441c01da3fb0375fa880815940f41afeb4719b` |
| `work/make_report.py` | 7921 | `eb4831af03dbdc056bdff91920d710a0c2437f6ac2c956a75f6973f657fc48c0` |
