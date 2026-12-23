REVIEW_READY — G-P13b-a r2. pB 비작성자 검토 R1(ACCEPTABLE, S3 1)의 GPA-PB-01을 반영해 판정 O-1의 순서를 고정하는 공식 행 G13B-A-22를 더했다(시험만, 제품 변경 0). BASE main `8a11ecf`에서 두 모듈 LF·CRLF 각 1172/1172이고, 신규 ID는 G13B-A-01~22다. 검토자 변이 PB-O1은 A-22에서만 KILLED다(r1에서는 1171행 모두 통과). tree 안 ruff·mypy는 PASS다. 재확인은 다른 세션이 한다.

# G-P13b-a r2 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 배정 r71. 작성자는 rcy-claude-p9다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 입력 | pB 검토 R1 `../review-pb-r1/report.md` `a0b775a8…`(ACCEPTABLE S3 1: GPA-PB-01), probe `../review-pb-r1/tools/test_pb_o1_probe.py` `9462f59e…`, PB-O1 정의 `../review-pb-r1/tools/prepare.py:58-63` |
| BASE | main `8a11ecf`(dbff6b4·7a849e2·8a11ecf 공개 뒤). `8e4e533` 이후 단위 a 대상 중 바뀐 파일은 `ui/ai_bridge.py`(G11b)뿐이다. `tick()` → `_selected_tick()` → `refresh_cleanup` 결선은 그대로다(`ai_bridge.py:1372-1377`). 사례 문서 BASE는 r1과 같은 compose `483be12a…`(d·c-i 절 포함)다 |
| 경우의 수 | r1 `../case-space.md`(`c1c77183…`)는 그대로 두었다. 갱신분 `case-space-r2.md`(`c4e65888…`)를 시험 코드보다 먼저 봉인했다(2026-12-23T09:08:03Z, UI 모듈은 r1 bytes) |
| 원격 gate | r1 후보의 gate `167ceb5`는 core3.11·3.13·optional 모두 success다(root 통지, 배정 r71) |

## 1. 바뀐 것

| 파일 | 변경 |
| --- | --- |
| `tests/ui/test_manual_model_ui.py` | G13B-A-22 `test_the_same_tick_counts_the_cleanup_its_release_left` 추가. 남의 파일이 든 대기 사본을 낮은 free에서 tick 1회로 닫으면 `CLEANUP_PENDING`이 되고, 같은 tick의 `cleanup_status`는 `PENDING_TEXT`다. stray를 지운 뒤 `release_idle() == 0`이고 다음 tick의 문구는 빈 문자열이다 |
| `docs/testing/g13-manual-model-cases.md` | `§G-P13b-a` 상태 줄, 행 수(A 22, ui 3), A-22 설명, 재사용 경로 "불일치이고 다른 객체" 갈래 설명, r2 게이트·PB-O1 결과(`work/edit_doc_r2.py`, 문서 BASE 접두 보존) |
| 제품 2파일·unit 시험 | r1과 bytes 같음(`setup_r2.py`가 `ui/models.py`를 assert) |

## 2. 게이트(r2 후보, BASE `8a11ecf`, 기록 `runs/<label>/`)

| 게이트 | 결과 |
| --- | --- |
| 두 모듈 전체 LF | 1172/1172(19.0초), 신규 ID G13B-A-01~22, skip 0 |
| 두 모듈 전체 CRLF | 1172/1172(17.9초) |
| PB-O1(`refresh_cleanup`에서 집계를 해제 앞으로) | 실패 1건 = `G13B-A-22`(`'' == '임시 모델 사본 정리 대기 1개 …'`). 나머지 1171행 PASS → **A-22에서만 KILLED** |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS, `mypy src/recoryn scripts packaging` 100파일 0 issue |

- **tree.** `git archive 8a11ecf` 496파일을 blob id로 대조하고 후보 4파일과 사례 문서를 덮었다.
- **실행 방식.** 시험 프로세스는 1개씩 순차로 돌렸다. 실행 전 L34 최저값은 RAM 10.3 GB, commit 7.6 GB였다. TEMP 잔여는 0이다.
- **다시 돌리지 않은 것.** r1 필수 변이 19개는 제품이 같으므로 다시 돌리지 않았다(r1 HEAVY `../runs/mutants-summary.json`, 19/19 KILLED). 관련 4모듈 598행도 r1(LF·CRLF 598/598) 결과를 쓴다. r2는 UI 시험 1행만 더했다.

## 3. 미검증·운영

- **측정하지 않은 것.** 수 GB 사본 해제의 UI 스레드 시간(D5 A), 실제 NTFS 할당 여유, TEMP와 녹음 볼륨이 다른 경우는 측정하지 않았다.
- **r2 tree의 CI core 전체.** root 원격 CI 몫이다(r1 gate `167ceb5`는 success3).
- **중간 배정.** U2 문서 r5는 사실 대조 반영 직전에 checkpoint를 남기고 멈췄다(`build/g04-f3-hold-u2-docs/r5/checkpoint.md`). 이 단위 뒤에 재개한다.
- **도구 사용.** 이 단위에서 하위 에이전트는 0이고, Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** `build/g-p13b-a/r2/`와 C: TEMP(삭제), 그리고 U2 r5 checkpoint 한 곳뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `case-space-r2.md` | 3426 | `c4e6588824ae72aee370e90c32368bd1533b68aaa915436b5c0efa8b1ce48694` |
| `work/case-space-r2-seal.txt` | 172 | `dcfa60ce6478c240212f0778355ee46c009933dcd0c65fbe52dfca1703dd7256` |
| `candidate/src/recoryn/models/_artifact_io.py` | 39360 | `332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c` |
| `candidate/src/recoryn/ui/models.py` | 35883 | `5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6` |
| `candidate/tests/unit/test_manual_models.py` | 72671 | `d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca` |
| `candidate/tests/ui/test_manual_model_ui.py` | 31759 | `cfc9eecd6808ddd7102fa17dcbee3c457af0a764100651c3a3fc4d45bc2acbd2` |
| `candidate/docs/testing/g13-manual-model-cases.md` | 121496 | `73f079bdab61ffccf6efad437f6617b029dae8bdbc54efc2795cd2f3a81415d7` |
| `response.md` | 1970 | `bd256c513f2b2554ed4ef307aaedb6aa8b8192d97317bf5fa984d936c78563da` |
| `work/setup_r2.py` | 2871 | `8e94690187f4aa5fb9b3cf071ec636001099f5d462bb817b46773454bed7f0b3` |
| `work/run_tests.py` | 5615 | `aeb5c2f87b1ad584a66597f4e95ee2cbaeab8159bd9dba3862d8c0508db25a36` |
| `work/run_static.py` | 2024 | `8bfb126009efb1de7d9454317d1535e4d3ac8124a2ba59c9dd148125429d4bc1` |
| `work/edit_doc_r2.py` | 4734 | `98940edd7d6b040bd80332e01dd9d0a76b23e0fb9edea4118f7d8a4810bbd531` |
| `work/mutants/mutants.json` | 303 | `818bb00ceccf46dbc7b72c92056755e232aeaa11d20a0ef647a2061e606e29cf` |
| `checkpoint.md` | 938 | `0c2d5664869a9a8d2fbd321e2fd1832af69a1d8096f2901ed5282d0f9372b84d` |
| `work/make_report.py` | 5631 | `9857d382516d709fe0103952b65a02889af3607bd797e0552440e455a16803d2` |
