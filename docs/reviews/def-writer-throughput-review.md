# DEF-WRITER-THROUGHPUT 검토 기록

- 단위: 녹음 소비자가 writer(track·epoch)마다 capture 큐에서 최대 100 ms를 묶어 `ChunkWriter.append_batch`로 쓰고, RAM 전용 writer 부하 감시가 느린 writer를 표시한다. 설계·분석 rcy-claude-p8·rcy-claude-p9, 구현 rcy-claude-p9, 비작성자 검토 rcy-claude-p8·rcy-claude-pb·root 하위 검토자, 공개 root rcy-claude04.
- 증거: 깨끗한 HEAVY A~F(기준 `1c919eb`, F 전체 suite 33,785 passed), `5ff8dd44` 재기준(시험 두 파일 3-way 충돌 0, 두 모듈 LF·CRLF 재실행), pB 병합 재확인 ACCEPTABLE S3 1. `5ff8dd44..3be2fc3b`은 문서만 바꿔 이 21파일과 겹침이 0이다.
- 변이 판정 기준(판정 r19): 봉인 표 기준으로 센다. 종료 코드가 0이 아니고 STOPPED가 아니며, 봉인 표의 죽일 행 가운데 적어도 한 행의 node가 모두 실패하면 KILLED다. 이 기준으로 16/16이다. 슬롯 기록이 처음 쓴 '목표 node 모두' 문장 기준으로는 13/16이다(MB6 B-06, MB11 N-02, MB13 B-02b 통과). MB6에서 B-06이 통과한 원인은 열린 관찰로 남긴다.
- 병합 기록의 줄 수(사후 관찰 O-1): 작성자 대조 파일은 빈 `+` 줄을 빼고 셌다. 빈 줄을 넣고 세면 R18 쪽 hct 95·mci 45, WRITER 쪽 mci 15다. 병합 결론은 같다.
- 잔류 process(판정 r18 P-T1): TRG r2 G20이 남긴 유휴 고아 spawn worker 하나가 그 뒤 실행과 함께 있었다. 결과가 그것에 기댄 근거는 없어 다시 돌리지 않았다. 대신 job object로 묶는 검사 도구를 dummy로 증명하고 이후 HEAVY에 쓴다.
- 뒤에 올 것: TRG가 나중에 게시하며 `test_append_durability_crash.py`를 그때 main과 3-way로 다시 맞추고, 합친 tree에서 한 번 돈다(판정 r19).
- 부모: `3be2fc3b`. 21파일만 얹은 tree는 `f8de23d2`(637파일)이고, 이 문서를 더한 commit tree는 공개 기록에 적는다. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮긴다.
- 원문 89개(범주별: 설계·봉인·검토·구현·HEAVY 보고·사후 관찰·판정). 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣는다. 로컬 절대 경로가 든 것과 판정·봉인 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 설계 | `build/def-writer-throughput/checkpoint.md` | `42e21c00cb08b88e` | 1530 | hash만 | 분석 기록(p8) |
| 설계 | `build/def-writer-throughput/proposal.md` | `52cb2e1c228994fc` | 19517 | hash만 | 설계 r1 |
| 설계 | `build/def-writer-throughput/proposal-r2.md` | `786c100c0ddecb9d` | 20887 | hash만 | 설계 r2 |
| 설계 | `build/def-writer-throughput/proposal-r3.md` | `6a17641682ff75c0` | 28137 | hash만 | 설계 r3(W1·N1·내구성, 판정 r8·r9 수락) |
| 설계 | `build/def-writer-throughput/proposal-r4.md` | `100b5bfa2174c028` | 8094 | hash만 | CI 추록 r4 |
| 설계 | `build/def-writer-throughput/proposal-r5.md` | `d9eb40da1eb5ae57` | 5225 | hash만 | 추록 r5 |
| 설계 | `build/def-writer-throughput/ci-measure/report.md` | `366c5ee9b6d058d3` | 6009 | hash만 | CI 측정 |
| 설계 | `build/def-writer-throughput/ci-measure/r2/report.md` | `bb77852b112613be` | 3328 | hash만 | CI 측정 r2(판정 r7 수락) |
| 봉인 | `build/def-writer-throughput/impl/case-space.md` | `bf4eb030622463b0` | 17900 | hash만 | 구현 경우의 수 |
| 봉인 | `build/def-writer-throughput/impl/seal.txt` | `c822c5758dda282d` | 149 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-1.md` | `4a5599dec3527e8d` | 1866 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-1-seal.txt` | `c07cb789ece45e23` | 185 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-2.md` | `31fd74579e172ce1` | 5528 | hash만 | 적응 seam |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-2-seal.txt` | `fc124434eed3a2fe` | 168 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-3.md` | `352ffc4487020f8a` | 2997 | hash만 | MW1 |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-3-seal.txt` | `7ab429fe200d896d` | 161 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-4.md` | `9141c495206b2147` | 4299 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/case-space-addendum-4-seal.txt` | `21955037c4460533` | 184 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/r2/case-space-addendum-5.md` | `aea961e7e7ba05b5` | 2603 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/r2/case-space-addendum-5-seal.txt` | `e2184dcd0a864b0f` | 163 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/r3/case-space-addendum-6.md` | `e45aac76369bf16f` | 4073 | hash만 |  |
| 봉인 | `build/def-writer-throughput/impl/r3/case-space-addendum-6-seal.txt` | `34c16b6888779f3c` | 180 | hash만 |  |
| 검토 | `build/def-writer-throughput/review-p9-r1/report.md` | `b60a2049ede170e6` | 16521 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-p9-r2/report.md` | `77ea1cfe166ee1d0` | 11607 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-p9-r3/report.md` | `c9328cdc74146fcb` | 8448 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-p9-r4/report.md` | `e0b91168ca6b6a5f` | 4073 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-p8-r4/report.md` | `6ca9bfe3f0a85a77` | 9775 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-pb-r2/report.md` | `41da172a56533edb` | 4128 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/conformance-p8/report.md` | `5417fe331387baae` | 13327 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/conformance-pb/report.md` | `13297d7ba3aff544` | 10831 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/ci-measure/review-root-r1/report.md` | `e05c765ee78783ed` | 1732 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/ci-measure/review-root-r2/report.md` | `36939b247358d3ce` | 2194 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/impl/review-root-r1/report.md` | `f44583b5eadd7b10` | 3565 | 아래 원문 |  |
| 검토 | `build/def-writer-throughput/review-pb-r6/report.md` | `414ad0f2afd334fb` | 6556 | 아래 원문 | r6 델타 재확인(판정 r16) |
| 검토 | `build/def-writer-throughput/review-pb-r6/procs-recheck.txt` | `5352d16d297d50e7` | 66 | hash만 |  |
| 검토 | `build/def-writer-throughput/impl/r7/review-pb/review-plan.md` | `1924cf5f5b3a3340` | 2945 | 아래 원문 | r7·TRG r3 병합 재확인 계획(pB) |
| 검토 | `build/def-writer-throughput/impl/r7/review-pb/review-plan-seal.txt` | `1793f8d6e4040e11` | 181 | hash만 |  |
| 검토 | `build/def-writer-throughput/impl/r7/review-pb/review.md` | `a9bb8b50ffc6fa0f` | 6548 | 아래 원문 | r7·TRG r3 병합 재확인(pB); S3 판정은 root |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/report.md` | `46e9211fa82aba19` | 10172 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/report-r2.md` | `988d5d89a28cb64a` | 3935 | 아래 원문 | B 단계 기대(:35-36) |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r2/report.md` | `50d877dca9ef6323` | 4186 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r3/report.md` | `b4ac18d1cfc71746` | 4373 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r4/rebase-note.md` | `fea15c0cba39933d` | 2224 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r4/rebase-note-seal.txt` | `8b7e69ab2e445936` | 147 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r5/rebase-note.md` | `640025c25d8c8181` | 4101 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r5/rebase-note-seal.txt` | `5a0262bfc02e6227` | 142 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r5/report.md` | `aa534d3bbf59adb1` | 6355 | 아래 원문 | r5 HEAVY(판정 r14: 최종 증거 아님) |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/rebase-note.md` | `9dd8ab7804bf3d70` | 5365 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/rebase-note-seal.txt` | `78117ca8a5ace9f4` | 203 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/report.md` | `de12b6ce062166a6` | 6613 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/slot-note.md` | `d0c49fa648c19814` | 3638 | 아래 원문 | HEAVY 슬롯 기록(실행 전 봉인) |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/slot-note-seal.txt` | `4731a12d44b69398` | 171 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/report.md` | `099d7fa97e1192ec` | 4970 | 아래 원문 | 깨끗한 A~F(F 33,785 passed) |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/junit-check.txt` | `8fa09aa7c463796a` | 5359 | hash만 | A 변이 junit 대조 |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/memory.txt` | `8544af76e230232e` | 6743 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r7/rebase-note.md` | `4d52fb43208f82c4` | 4416 | 아래 원문 | 5ff8dd44 재기준(실행 전 봉인) |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r7/rebase-note-seal.txt` | `04b3524cdb20c62a` | 119 | hash만 |  |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r7/merge-record.md` | `4e3efca6e35befd2` | 2584 | 아래 원문 | 충돌 0 |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r7/report.md` | `82d6562e7e6481f8` | 4106 | 아래 원문 |  |
| 사후 관찰 | `build/def-writer-throughput/impl/case-space-post-1.md` | `7dc2770e8de299a9` | 1896 | 아래 원문 |  |
| 사후 관찰 | `build/def-writer-throughput/impl/case-space-post-2.md` | `79b773a5211e0680` | 1617 | hash만 |  |
| 사후 관찰 | `build/def-writer-throughput/impl/r5/post-1.md` | `37d252dcd8a94001` | 2779 | 아래 원문 | MB8 |
| 사후 관찰 | `build/def-writer-throughput/impl/r5/post-2.md` | `e35a35f41a4e9364` | 3871 | 아래 원문 | G04-F1 |
| 사후 관찰 | `build/def-writer-throughput/impl/r5/post-3.md` | `cbc1d08bd4925504` | 2693 | 아래 원문 | 동시 실행(L34) |
| 사후 관찰 | `build/def-writer-throughput/impl/r6/post-1.md` | `32d058d9b0bf02f0` | 4197 | 아래 원문 | P-R6-1 F-07 |
| 사후 관찰 | `build/def-writer-throughput/impl/r6/heavy/post-1.md` | `87b9364aba8f0177` | 677 | 아래 원문 | hash 표시 정정 |
| 사후 관찰 | `build/def-writer-throughput/impl/r6/heavy/post-2.md` | `2c64fe99663607d3` | 3504 | 아래 원문 | P-H1 KILLED 기준, P-H2 r521 정정 |
| 사후 관찰 | `build/def-writer-throughput/impl/r7/post-1.md` | `1f5dd43201ed5061` | 1225 | 아래 원문 | P-R7-1 X0 |
| 사후 관찰 | `build/test-residual-guard/impl/r2/heavy/post-1.md` | `6af346918966352e` | 2199 | 아래 원문 | P-T1 고아 worker(판정 r18) |
| 판정 | `build/def-writer-throughput/decisions-r1.json` | `ae3b24eb50887b1e` | 1091 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r2.json` | `1b2c7b78ca246278` | 1020 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r3.json` | `c9ab577a9dfb79c7` | 623 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r4.json` | `f5912b5f55ff38e1` | 1003 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r5.json` | `ebdeefdae2fa2447` | 677 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r6.json` | `be9c83d822ea5d8f` | 608 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r7.json` | `65599d66c24bb8a2` | 698 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r8.json` | `6505a256e566b865` | 700 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r9.json` | `9ccdd3e0b8bc1502` | 632 | hash만 | 설계 완료 |
| 판정 | `build/def-writer-throughput/decisions-r10.json` | `7adabed7d6d24a70` | 677 | hash만 | 구현 수락(본질) |
| 판정 | `build/def-writer-throughput/decisions-r11.json` | `d92215d199b2ed50` | 741 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r12.json` | `f2da7dcd54d01352` | 773 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r13.json` | `31f30fcd31389acf` | 993 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r14.json` | `bca4635d52b69479` | 1360 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r15.json` | `b1a0dadb2c38391a` | 1186 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r16.json` | `d7f13263a8e60132` | 904 | hash만 | r6 수락 |
| 판정 | `build/def-writer-throughput/decisions-r17.json` | `91da3c754914068f` | 991 | hash만 | 5ff8dd44 재기준 |
| 판정 | `build/def-writer-throughput/decisions-r18.json` | `6903c80d0def0f68` | 1558 | hash만 | HEAVY 결과 수락, P-T1 |
| 판정 | `build/orchestrator-resource/decision-heavy-procs-r1.json` | `e11d3e1b4e87b425` | 1223 | hash만 | 잔류 검사 도구 수락 |
| 판정 | `build/def-writer-throughput/decisions-r19.json` | `9235a18b20865521` | 1808 | hash만 | P-H1 기준, R-1·TRG 합친 실행, 공개 방법 |

- 공개 파일:
  - `docs/testing/writer-throughput-cases.md` `4d80de8418306c5f`
  - `src/recoryn/app/recording.py` `eac92b392429bf44`
  - `src/recoryn/app/status.py` `0420d57273a3786c`
  - `src/recoryn/capture/queue.py` `bf89360918909ff3`
  - `src/recoryn/storage/chunks.py` `6de9e1966e9f1768`
  - `tests/e2e/test_recording_control.py` `68169f2c995f6e2f`
  - `tests/integration/test_app_service.py` `776b2b7b15de9bb7`
  - `tests/integration/test_append_durability_crash.py` `2310fc6cd75c1ae6`
  - `tests/integration/test_append_fencing.py` `45f531790361aff2`
  - `tests/integration/test_health_checkpoint_thread.py` `d2bc3be51d549af1`
  - `tests/integration/test_health_crash.py` `b4ba269cccfecc13`
  - `tests/integration/test_management_commit_isolation.py` `97a2d02080105bf3`
  - `tests/integration/test_packet_split.py` `391e9bcea9f83cf7`
  - `tests/integration/test_seal_mutex.py` `98c6b6b1466913d6`
  - `tests/integration/test_unfinished_recovery.py` `abb84bae19666d64`
  - `tests/integration/test_writer_batch.py` `a4e5acf90a202e78`
  - `tests/ui/test_g11b_live_tick_defense_ui.py` `bf101f76dae1589d`
  - `tests/ui/test_operation_busy_ui.py` `fb910b78acd4d608`
  - `tests/ui/test_x1_tick_isolation_ui.py` `39f3bb747b31dc30`
  - `tests/unit/test_library_db_lanes.py` `48a2ee67e6095bd0`
  - `tests/unit/test_writer_load.py` `2925a9909b1faaff`

## 검토: `build/def-writer-throughput/review-p9-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 4 — DEF-WRITER-THROUGHPUT 제안 비작성자 검토 r1(rcy-claude-p9, root 배정 r285). 작성은 rcy-claude-p8, 대상은 `proposal.md` `52cb2e1c228994fc`와 `runs/`·`tools/`(`sha256.txt` 27개 모두 일치), 판정 `decisions-r1.json`. 검토자 판정이며 최종 승인이 아니다.
- **맞는 것:**
  - **측정:** 내 독립 탐침(이 PC, 합성)이 다시 맞췄다.
    - 계측 없는 `ChunkWriter.append` 평균 2.51~2.55 ms, p50 2.37~2.42 ms(제안 2.46/2.30)
    - 실제 fence 경로를 쓰는 묶음 시제품의 블록당 비용(제안 모형): k=2 1.32 ms(1.28), k=5 0.51 ms(0.57), k=10 0.26 ms(0.33), k=25 0.12 ms(0.19)
    - 모든 k에서 `audio.pcm`·`blocks.jsonl`이 bytes로 같고 strict scan이 1000 레코드를 받는다.
  - **W1의 저장 경로 불변식:**
    - `submit`·계수(수락·탈락은 submit에서만)·원본 분리·파일 형식·복구(`scan_prefix`가 꼬리 길이에 가정 없음)를 W1이 바꾸지 않는다.
    - 삭제 fence는 payload 쓰기를 root mutex 아래 한 번으로 둔다. 판독과 맞다.
  - **G1A-35 근거:** 이 손실 범위에서는 충분하다.
  - **겹침:** R1 `_consume` 1182·1191-1192, R3 `_Backlog`·status 겹침이 맞다. `chunks`·`_safe`·`_coordination`·`queue`는 `4eea3ec` = `42e23f4` = 새 main `10820e2b` blob이다.
- **고칠 것 넷(S3):**
  - **S3-1:** N1의 ρ̂ = λ̄·c̄가 W1과 맞지 않는다. W1이 손실 없이 따라가는 CI급 디스크에서도 ρ̂ ≈ 1(묶음 상각) 또는 1.4~2.4(호출당)가 되어, 알림이 계속 뜬다.
  - **S3-2:** 내구성 창 비교가 "진행 중 단위"만 본다. root Q1이 요구하는 트랙당 ms 표(지금 대 W1, 따라감·밀림·정체, RAM 큐 포함)가 없다. "파일 저장 완료"라는 말도 UI의 "원본 저장 완료"와 겹친다.
  - **S3-3:** X7 전원 장애 모형이 자식 프로세스 kill이다. kill은 OS 캐시를 남기므로 fsync 내구성을 시험하지 못하고, 변이 "fsync 순서 뒤바꿈"을 죽이지 못한다.
  - **S3-4:** `ChunkWriter.append`/`_append`를 바꿔 끼우는 기존 시험 12파일이 §8에 없다. 밀림이 생기면 묶음 경로가 그 patch를 우회해 시험 뜻이 조용히 약해질 수 있다.

# DEF-WRITER-THROUGHPUT 제안 비작성자 검토 r1(p9)

## 0. 입력

| 항목 | 값 |
| --- | --- |
| 제안 | `proposal.md` `52cb2e1c228994fc`(p8, 제품 코드 0) |
| 판정 | `decisions-r1.json`(Q1 k_max는 검토 뒤 결정, 내구성 창은 트랙당 ms로 지금과 비교하고 "파일 저장"과 분리, Q2 CI 측정 한 번 허용, Q3 R1·DESKTOP·07·07B 뒤, G1A-35 문장 유지) |
| 근거 | R3 r5 root 검토 `build/def-g15-r3/review-root-r5/report.md` `b315f5bbedfbb60c` 59행 S3-6 |
| 코드 | `4eea3ec`(R3 r4 제품)의 `storage/chunks.py`·`_safe.py`·`_coordination.py`·`app/recording.py`·`capture/queue.py`·`app/status.py`. 앞 넷과 queue는 `42e23f4`·`10820e2b`(새 main)와 blob이 같다 |
| 내 실행 | 탐침 1회(`tools/probe_batch.py`, `runs/probe-batch.json`), 약 9 s, 시작 RAM 19.7 GB·commit 9.9 GB. pytest 아님, HEAVY 아님 |

## 1. 확인

### 1.1 블록당 비용 분해 측정의 타당성

- **계측 방식(`tools/measure.py`):**
  - 모듈 속성을 이 프로세스 안에서만 감싼다(`os.fsync`, `chunks.sync`·`write_all`·`sha256`·`canonical`·`write_fence`, `ChunkWriter` 검사 메서드).
  - 감싸기 비용은 µs 단위다. 내 계측 없는 실행(U·U2)이 평균 2.55/2.51 ms, p50 2.42/2.37 ms로 제안의 A-c(2.46/2.30)와 같은 크기다. 계측이 결과를 부풀리지 않았다.
- **cProfile 수(`runs/profile-A.txt`, 500 append):** `nt.stat` 74,500(블록당 149), `check_path` 5,000(10), `_journal_stamp` 2,000(4), `nt.fsync` 1,000(2). 제안 서술과 같다.
  - `check_path`는 조상 구성요소마다 `lstat`한다(`_safe.py:114-131`). 그래서 비용이 경로 깊이에 비례한다는 설명이 맞다.
- **fsync 위치:** `_append`(`chunks.py:439-503`)에서 fsync(`sync`)는 fence 밖이고, payload 쓰기만 root mutex 아래다. fence ②·③은 세대가 같으면 `_check_media_write`를 다시 하지 않는다. 그래서 "fence 진입 3회 + fsync 2회가 고정 비용"이라는 분해가 코드와 맞다.
- **끝에서 끝 모형(§2.3):** `runs/summary.json`의 F0~F6 수치가 제안 표와 같다. 모형 수락 = 8/c + 256, 첫 탈락 = 256/(λ − 1/c)를 손으로 다시 계산해도 같다(F2: 1375, 4.27 s).
  - 이것은 "소비자 처리량이 병목"이라는 큐 모형을 이 PC에서 확인한다. CI의 c 값은 확인하지 않는다(R-1).
- **W1 모형의 독립 확인(내 탐침):**
  - 제품 코드를 바꾸지 않았다. `ChunkWriter._append`와 같은 레코드·검증을 블록마다 하고, 실제 `write_fence` 3회·쓰기 2회·`sync` 2회를 묶음마다 하는 하네스 시제품이다.

| 실행 | 블록당 평균 / p50(ms) | 제안 모형 | bytes(`audio.pcm` / `blocks.jsonl`) | strict scan |
| --- | --- | --- | --- | --- |
| U(지금 `append`) | 2.550 / 2.415 | 2.464 | `21de1752` / `c6579241` | 1000 |
| P-1 | 2.526 / 2.415 | 2.464 | 같음 | 1000 |
| P-2 | 1.321 / 1.262 | 1.28 | 같음 | 1000 |
| P-5 | 0.512 / 0.494 | 0.569 | 같음 | 1000 |
| P-10 | 0.263 / 0.250 | 0.333 | 같음 | 1000 |
| P-25 | 0.121 / 0.114 | 0.19 | 같음 | 1000 |
| U2(지금, 다시) | 2.510 / 2.373 | | 같음 | 1000 |

- 고정 비용이 묶음 하나에 한 번이라는 가정이 실제 fence 경로에서 맞았다. 블록당 가변 비용은 모형(0.096 ms)보다 작았다.
- §9.2의 "형식 동일" oracle은 실현할 수 있다.

### 1.2 W1과 녹음 저장 경로 불변식

| 불변식 | 판독 | 판단 |
| --- | --- | --- |
| 저장 경로 독립(AI) | W1은 `_consume`·`ChunkWriter`·`queue` 안이다. AI·STT 경로와 닿지 않는다 | 유지 |
| 원본 분리 | writer 키 = (track, epoch), 묶음은 같은 writer 블록만(규칙 2) | 유지 |
| 손실 계수 | 수락·탈락은 `submit` → `_observe_block`(1042-1119)에서만 센다. 탈락은 `QUEUE_DROP` gap과 `dropped_frames`다. W1은 submit을 바꾸지 않는다 | 유지. 저장 실패 때 "수락했지만 저장 못 함"의 양은 묶음만큼 커질 수 있다(R-4) |
| 복구 | 비strict `scan_prefix`(187-262)는 레코드마다 offset·payload sha를 보고, 첫 불일치에서 멈춘다. `st_size != byte_count`면 `complete=False`이고 마지막 완전 packet까지 받는다. 꼬리 길이에 1블록 가정이 없다 | 유지 |
| 삭제 fence | payload 쓰기는 fence ① 안 한 번이다. 세대가 바뀌면 fence ②·③에서 `_check_media_write`로 거절하고 writer가 실패한다. 의도 게시 뒤 새 payload 0 | 유지(묶음이어도 같은 순서) |

### 1.3 G1A-35가 원인이 아니라는 근거

- **근거:**
  - 소비자를 fsync 지연으로 늦춘 F2~F6에서도 `submit()` p99 ≤ 0.16 ms다.
  - 수락 수가 소비자 비용만으로 된 큐 모형과 2~3% 안에서 맞는다.
  - 그래서 이번 `QUEUE_DROP`은 소비자 처리량이 원인이다. 판정(문장 유지, 실시간 지터는 W04)에 동의한다.
- **한계(제안도 적음):** feeder는 Python thread와 sleep 박자다. WASAPI 폴링 thread, 장치 주기, 상주 프로그램은 보지 않았다.

### 1.4 R3 r5 S3-6 수치와의 정합

- 정합은 맞지만 독립 확인은 아니다(R-1). "CI 7~12 ms"는 S3-6의 "실시간 40~70% 처리"에서 c = 1/(200 × 처리 비율)로 거꾸로 구한 값과 같다(1/(200·0.7) = 7.1 ms, 1/(200·0.4) = 12.5 ms).
  - 그래서 이 값을 다시 넣어 "손실 29~58%, S3-6과 같다"가 나오는 것은 정의상 당연하다.
- 독립 근거는 이 PC의 fsync 주입 끝에서 끝 실행(모형 2~3%)뿐이다. CI의 비용 구성은 Q2 측정이 정한다.

### 1.5 바뀔 파일과 R1·R3 겹침

- **R1:** `_consume`의 `_checkpoint_health()` 호출이 `4eea3ec` 1182행(빈 큐)과 1191-1192행(packet 끝)이다. 맞다.
- **R3:** `_Backlog`(70행~)·H2 단계와 `status.py`(R3가 `32f2a7ba` → main `8b9e405c`)가 겹친다. 맞다.
- `queue.py`는 R3 무변경이다(blob 같음). 새 main `10820e2b`는 `schema.py` 등만 바꿔 이 단위 파일과 겹치지 않는다.
- 빠진 것은 기존 시험 12파일(S3-4)이다.

## 2. 발견

### S3-1 — N1의 여유 ρ̂ = λ̄·c̄가 W1과 맞지 않아, 손실 없는 안정 상태에서 알림이 계속 뜬다

- **사실:**
  - W1에서 소비자는 한 회차에 쌓인 n개를 고정 비용 F + 가변 n·v로 쓴다.
  - F·λ ≥ 1이면(2트랙 λ = 200/s에서 F ≥ 5 ms, 제안의 CI 추정 7~12 ms) 회차가 끝날 때마다 새 블록이 와 있어 소비자는 쉬지 않는다.
  - 고정점은 n* = λF/(1 − λv)다. F = 7~12 ms이면 n* ≈ 1.4~2.5로, k_max(25)보다 한참 작고 큐는 작으며 탈락은 0이다.
  - 그런데 상각 c̄ = (F + n*v)/n* = 1/λ이라 ρ̂ = λ̄·c̄ = 1.0이다. 호출당 c(n=1)를 쓰면 ρ̂ = 1.4~2.4다.
- **결과:** "ρ̂ ≥ 0.8이 2 s → '저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다'"가 W1이 손실 없이 따라가는 동안 계속 뜬다. 제안 스스로 "W1에서는 묶음이 k_max에 닿고도 큐가 늘 때가 진짜 부족"이라고 적었는데, N1 식은 그것을 보지 않는다.
- **고칠 것(제안):** 여유를 W1의 최대 처리 능력에 맞춰 정의한다.
  - 예 1: 묶음 시간 = F + k·v를 회귀해 F̂·v̂를 얻는다. 그리고 ρ̂ = λ̄·(F̂/k_max + v̂)를 쓴다. 이것은 k_max 묶음일 때의 이용률이다.
  - 예 2: 관측 묶음 크기 k̄가 k_max의 절반 이상으로 2 s 이어지면 알린다.
  - X8에 "느린 디스크, W1 안정 묶음(k ≈ 2) → 알림 없음"과 "k_max 도달 + 큐 증가 → 알림" 행을 더한다.

### S3-2 — 내구성 창 비교가 진행 중 단위만 본다(root Q1의 트랙당 ms 비교가 없음)

- **사실:**
  - §1·§5는 "진행 중 블록 하나 → 묶음 하나(≤ k_max)"만 비교한다. 지금 쪽의 RAM 큐 노출은 괄호로만 있다.
  - 판정 Q1은 "트랙당 ms로, 지금의 블록 단위 동작과 비교하고 '파일 저장'과 분리"를 요구한다.
  - 큐 상한은 전체 256블록이다. 그래서 트랙당 노출은 트랙 수에 따라 다르다(1트랙 2.56 s, 2트랙 1.28 s).
  - 묶음으로 꺼낸 블록은 큐 자리를 비우므로, W1은 정체 때 "큐 + 묶음"만큼 더 붙잡는다.
- **내 판독으로 채운 비교(10 ms 블록, 2트랙, 트랙당 ms):**

| 상태 | 지금: OS에 쓰였지만 fsync 전 | 지금: RAM(큐) | W1: OS에 쓰였지만 fsync 전 | W1: RAM(큐) |
| --- | --- | --- | --- | --- |
| 따라감(이 PC, ρ ≈ 0.5) | ≤ 10 | ≈ 0~10 | ≤ 10(k=1) | ≈ 0~10 |
| 밀림(CI급, 블록당 7~12 ms) | ≤ 10 | 큐가 차 1280, 그리고 30~60% 탈락 | ≈ 15~25(n* ≈ 1.4~2.5) | ≈ n* 블록, 탈락 0 |
| 디스크 정체(fsync가 T 동안 멈춤) | ≤ 10 | 1280까지 찬 뒤 탈락 | ≤ 250(k_max) | 1280까지 찬 뒤 탈락 |

- **고칠 것(제안):**
  - 이 표(또는 측정판)를 제안에 넣는다.
  - 두 종류를 나눠 적는다. "OS에 쓰였지만 fsync 전"은 프로세스 장애에는 살아남고 전원 장애에는 잃는다. "RAM 큐"는 둘 다에 잃는다.
  - "파일 저장 완료"라는 말은 UI의 "■ 원본 저장 완료"(ENDED)와 겹친다. 다른 말(예: "OS 쓰기 완료")을 쓴다.
  - k_max는 블록 수가 아니라 frame(ms)으로 정의한다. 장치 주기에 따라 블록 길이가 다르기 때문이다. 전체 상한 K와의 관계(트랙당 ≤ k_max)도 적는다.

### S3-3 — X7의 "자식 프로세스 kill"은 전원 장애를 모형화하지 못한다

- **사실:**
  - 프로세스를 죽여도 OS가 이미 받은 쓰기(페이지 캐시)는 남는다.
  - 그래서 "kill 뒤 복구 frame ≥ 마지막 fsync 묶음 끝"은 fsync가 있든 없든 성립한다. 변이 "fsync 순서 뒤바꿈"(§9.3)과 fsync 제거를 죽일 oracle이 없다.
  - AGENTS 불변식은 "파일 저장 완료와 전원 장애 내구성도 구분한다"다.
- **고칠 것(제안):**
  - kill 행은 "프로세스 장애(OS 쓰기 완료)"로 이름 붙인다.
  - 전원 장애는 모의 층으로 따로 시험한다. 하네스에서 쓰기와 fsync를 기록해 두고, 각 장애 지점의 "디스크 상태"를 만든다(fsync까지의 내용 + 그 뒤 쓰기의 임의 앞부분이나 찢긴 꼬리). 그 상태에 `scan_prefix`·복구를 돌린다.
  - oracle은 둘이다. 채택 블록 ⊇ journal fsync가 끝난 블록, 채택 블록의 payload는 모두 해시 일치.
  - 그러면 "journal을 payload fsync 전에 씀" 같은 변이가 죽는다.

### S3-4 — `ChunkWriter.append`/`_append`를 바꿔 끼우는 기존 시험 12파일이 바뀔 파일·겹침에 없다

- **사실(`git grep` 10820e2b -- tests):**
  - `tests/e2e/test_recording_control.py`(slow·fail·stalled append)
  - `tests/integration/test_app_service.py`(held·fail)
  - `test_append_durability_crash.py`(자식 스크립트 안)
  - `test_append_fencing.py`(`_append`)
  - `test_health_crash.py`
  - `test_management_commit_isolation.py`
  - `test_packet_split.py`
  - `test_seal_mutex.py`
  - `test_unfinished_recovery.py`(`_append`)
  - `tests/unit/test_library_db_lanes.py`
  - (R3 r5 후보 `test_management_commit_isolation.py`도 같다)
- **위험:**
  - `_consume`가 k > 1에서 `append_batch`를 부르면, 이 patch들은 밀림이 생긴 뒤의 쓰기를 가로채지 못한다.
  - 예: 일부러 소비자를 늦추는 `slow_append`는 밀림을 만들자마자 묶음 경로로 우회되어 더는 늦추지 못한다.
  - 실패·crash 지점 주입도 k > 1 경로에서는 닿지 않는다. 시험이 통과해도 뜻이 약해질 수 있다.
- **고칠 것(제안):**
  - §8에 이 파일들을 넣는다.
  - 묶음 경로의 patch 지점을 정한다. 예: `append`가 블록 열을 받는 한 진입점이거나, 묶음 경로도 거치는 단일 메서드.
  - 파일마다 "의도가 k > 1에서도 유지되는지"를 경우의 수 행으로 둔다(범위 승인 대상).

## 3. 기록(심각도 없음)

- **R-1(CI c 값의 출처):** "CI 7~12 ms"는 S3-6에서 거꾸로 구한 값이다(§1.4). "S3-6과 같다"를 "S3-6에서 구함"으로 고친다.
  - S3-6 관측은 짧은 구동(R3 행은 약 20 s)이라 큐 256블록이 처음 손실을 미룬다. 그래서 거꾸로 구한 c는 실제보다 약간 작다.
- **R-2(처리량 oracle):** "주입 지연 4 ms에서 탈락률 < 지금의 절반"은 실시간 비교라 CI에서 흔들린다. 결정적 행을 권한다.
  - writer를 gate로 막고 N 블록을 넣은 뒤 풀어, 묶음 크기 열과 탈락 수(= max(0, N − 큐 상한 − K))를 손 literal로 본다.
- **R-3(분모 정리):** X4는 값 셋에 행 넷, X7은 값 하나에 행 셋, X2는 분모에 없다. 값↔행 대응을 적는다. 더하면 좋은 경우 둘:
  - 두 writer가 같은 회차에서 회전할 때의 hand-off 순서(지금은 큐 순서)
  - `get_many` 도중 close/EOF(pause·stop drain)
- **R-4(실패 계수):** X5 실패 행의 oracle은 "저장 = 수락"일 수 없다. `_fail`(421-429)로 수락을 멈추고 writer를 abort하면 진행 중 묶음과 큐가 저장되지 않는다. 실패 때 그 양이 어떤 표시(STORAGE 손실·미상)로 남는지 손 literal로 적는다.
- **R-5(packet과 k_max):** 규칙 3(packet 경계에서만 끊음)과 k_max가 충돌하면 무엇이 이기는지 적는다. 실제로 `MAX_PCM_BLOCK_BYTES`가 16 MiB라 조각 packet은 드물다.
- **R-6(N2 앞섬):** 2트랙에서 큐 50%(0.64 s) + 0.5 s 지속이면 정체 시작 약 1.14 s 뒤에 알린다. 탈락은 1.28 s에 시작하므로 앞섬은 약 0.14 s다. "마지막 경고"라는 서술대로이며, 사실상 동시라고 적는다.
- **R-7(W3):** fence 비용의 대부분은 조상 `lstat`(블록당 149회)다. W1이 그것을 나눠 쓰므로 W3를 별도 보안 검토 단위로 미루는 권고에 동의한다.

## 4. 운영

- **쓰기:** `build/def-writer-throughput/review-p9-r1/` 안에만 썼다(이 보고, `tools/probe_batch.py`, `runs/probe-batch.json`). scratch(`4eea3ec` src 사본, 측정 라이브러리)는 지웠다.
- **0인 것:** 제품·시험 변경, 실음성, 네트워크, 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리
- GS-P11b r3 보고는 이 검토를 끝낼 때(`gs-p11b/r3/report.md`)까지 아직 없었다.

## 검토: `build/def-writer-throughput/review-p9-r2/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2 — DEF-WRITER-THROUGHPUT 제안 r2 재확인(rcy-claude-p9, root 배정 r296). 작성은 rcy-claude-p8, 대상은 `proposal-r2.md` `786c100c0ddecb9d`, 판정 `decisions-r2.json`·`decisions-r3.json`(k_max 트랙당 100 ms 잠정). 검토자 판정이며 최종 승인이 아니다. 실행 0, main `1872e6c6` 판독과 손 계산만 했다.
- **k_max 표(§4)는 수락한다.**
  - 산식 F ≤ k(1 − 200v)/200(= 4.9 ms × k, v = 0.1 ms)과 네 행의 F_max(24.5·49·122.5·245 ms)를 손으로 다시 맞췄다.
  - N1 시작점(묶음 ≥ k_max/2 ⇔ F ≳ 24.5 ms at 100 ms)도 맞았다.
  - k_max는 ms 정의라 블록 길이가 달라도 F_max ≈ k_max/2 · (1 − 2v/d)로 거의 그대로다.
  - 100 ms는 CI급(7~12 ms)에 4~7배 여유다. 판정 r3의 잠정값을 확정해도 된다. 아래 S3-1은 노출 분류 문구이고 이 선택을 바꾸지 않는다.
- **r1 지적 반영:**
  - **S3-1(N1):** W1 처리 능력 기준으로 고쳤다. 안정 묶음 n* ≈ 1.4~2.5블록/트랙이면 알림이 없다(N-02가 r1 식과의 대조).
  - **S3-3:** kill은 "프로세스 장애"로 이름을 바꿨다. 순서 기록 가짜가 "fsync 순서 뒤바꿈"을 죽인다. 실제 전원 장애는 실장비 항목이다(판정 r2와 같음).
  - **R-1~R-7:** 모두 반영했다.
- **남은 것 둘(S3):**
  - **S3-1:** 정체 행이 진행 중 묶음을 "OS 쓰기 완료(fsync 전)"로 분류한다. payload fsync가 멈춘 동안에는 journal이 아직 쓰이지 않았으므로, 그 묶음은 프로세스 장애에도 잃는다. 정체 때 트랙당 "채택 전" 노출은 큐 ≤ 1280 ms + 묶음 ≤ k_max다.
  - **S3-2:** `append`를 하위 클래스로 덮는 seam 2파일이 §7.2와 감사 시험에서 빠졌다(`tests/ui/test_g11b_live_tick_defense_ui.py`, `tests/ui/test_x1_tick_isolation_ui.py`). 내 r1의 "12파일"도 실제로는 10개 고유 파일이었다. 이 계수 실수를 바로잡는다.

# DEF-WRITER-THROUGHPUT 제안 r2 재확인(p9)

## 0. 입력

| 항목 | 값 |
| --- | --- |
| 제안 r2 | `proposal-r2.md` `786c100c0ddecb9d`(p8, 실행 0) |
| 판정 | `decisions-r2.json`(S3 넷, k_max는 r2 표 뒤), `decisions-r3.json`(k_max 트랙당 100 ms 잠정, p9 재확인이 표를 받으면 확정) |
| 내 r1 | `review-p9-r1/report.md` `b60a2049ede170e6`(S3 4, R-1~R-7) |
| 코드 | main `1872e6c6`(`chunks.py`·`_safe.py`·`_coordination.py`·`queue.py`는 `4eea3ec`·`42e23f4`와 blob이 같다), `recording.py`는 `4eea3ec` |

## 1. 확인

### 1.1 k_max 표(§4)와 산식

- **손실 0 조건:** 2트랙이 각 k블록이면 회차 시간은 2F + 2kv이고, 그동안 200·(2F + 2kv)블록이 온다. 이를 2k 이하로 두면 k(1 − 200v) ≥ 200F, 곧 F ≤ k(1 − 200v)/200이다.
  - v = 0.1 ms면 4.9 ms × k다. k = 5·10·25·50이면 24.5·49·122.5·245 ms다. 표와 같다.
- **ms 정의 일반화(블록 길이 d):** 한 회차가 트랙마다 k_max ms의 오디오를 써야 하므로 2F + 2(k_max/d)v ≤ k_max다. 곧 F_max ≈ k_max/2 · (1 − 2v/d)다.
  - 블록 길이가 바뀌어도 F_max가 거의 그대로다. ms로 정의한 것이 옳다.
- **N1 시작점:** 트랙당 안정 묶음은 n_t = 200F/(1 − 200v)다. n_t ≥ k_max/2(100 ms면 5블록)이면 F ≥ 24.5 ms다. 표의 "F ≳ 25 ms"와 같다.
  - 알림(F ≈ 25 ms)이 손실 시작(F ≈ 49 ms)보다 처리 능력의 절반 지점에서 먼저 온다.
- **밀림 행(§3.2):** n* = 2λF/(1 − λv), λ = 200이다. F = 7·12 ms면 2.86·4.90(합), 트랙당 1.43·2.45블록이다. 표와 같다.
- **판정 r3 문구(기록 R-3):** "about 49 ms per round"의 F는 writer 하나·묶음 하나의 고정 비용이다. 두 writer의 회차는 2F ≈ 98 ms ≈ k_max다.

### 1.2 r1 S3별

| r1 | r2 | 판단 |
| --- | --- | --- |
| S3-1 N1 식 | 주 신호를 묶음 포화(묶음 평균 ≥ k_max/2가 2 s)로 바꿨다. 보조로 이용률 Û = λ̄(F̂/k_max + v̂)를 둔다. N-02(CI급 안정 → 단계 0, r1 식이면 알림)를 대조로 둔다 | 닫힘. 정체·표본 부족 처리는 기록 R-1·R-2 |
| S3-2 노출표 | §3.1 세 말(RAM 큐 / OS 쓰기 완료(fsync 전) / fsync 완료), §3.2 트랙당 ms 표, "파일 저장 완료" 말 폐기, k_max ms 정의 | 대부분 닫힘. 정체 행 분류는 S3-1 |
| S3-3 전원 장애 모형 | kill → "프로세스 장애"로 이름을 바꿨다. 순서 기록 가짜(필수)와 장애 지점 디스크 상태 모형(권장)을 두고, 실제 전원 장애는 실장비 항목이다 | 닫힘. 순서 oracle "payload `write_all` 1 → payload `sync` → journal `write_all` 1 → journal `sync`, journal 쓰기가 payload sync보다 앞선 기록 0"이 뒤바꿈 변이를 죽인다. 기록 R-6 |
| S3-4 patch 파일 | §7.2 12행(교체 10파일 + 직접 `append` 2파일), 순번 seam 6파일, 감사 시험, `WRITE_BATCH_MS`로 묶음 1 강제 | 하위 클래스 seam 2파일이 빠졌다(S3-2) |

- **순번 seam 6파일:** 내 grep(`setattr(chunks…,"sync"|"write_all")`, `os.fsync =`, `chunks.write_all =`)과 같다.
  - `test_append_durability_crash.py:121`, `test_seal_mutex.py:556·856·1023`, `test_stg_torn_01_recovery.py:466`, `test_process_crash.py:51`, `test_unfinished_recovery.py:912`, `test_management_commit_isolation.py:1177`
  - 그 밖의 `test_append_durability_crash.py:621`(`open_file` 결함, writer 열기 1회)과 `tests/unit/test_gsp07_derived_catalog.py:820`(파생 catalog의 `os.fsync` spy)은 chunk 쓰기 순번과 무관해 보인다.
- **r1 기록 R-1~R-7:** 모두 반영했다.
  - R-1: CI c를 거꾸로 구한 값으로 밝힘
  - R-2: T-01·T-02 결정적, T-03 기록만
  - R-3: 축 값↔행, B-06·C-04 추가
  - R-4: F행 계수 손 literal
  - R-5: packet 경계 우선, 초과 ≤ packet 하나
  - R-6: N2 앞섬 0.14 s
  - R-7: W3 별도

## 2. 발견

### S3-1 — 정체 행에서 진행 중 묶음의 분류가 틀렸다(프로세스 장애에도 잃는 구간)

- **사실:**
  - W1 순서(§6)는 payload 쓰기 → payload fsync → journal 쓰기 → journal fsync다.
  - 복구(`scan_prefix`, `chunks.py:187-262`)는 journal 레코드가 있고 payload 해시가 맞는 블록만 채택한다. payload만 쓰이고 journal이 없으면 "Unjournaled PCM tail"로 버린다.
  - 그래서 진행 중 묶음은 둘 중 하나다.
    - **(a)** payload를 쓰고 fsync하는 중: journal이 없어 **프로세스 장애에도 잃는다**.
    - **(b)** journal까지 쓰고 fsync하는 중: 프로세스 장애에는 살아남고, 전원 장애에는 잃을 수 있다.
  - 정체(fsync가 T초 멈춤)는 (a)·(b) 어디서든 생긴다.
- **표의 문제:**
  - §3.2 정체 행은 W1 "OS 쓰기 완료(fsync 전) ≤ k_max", "RAM 큐 1280까지"로 적는다. §3.1 정의상 그 말은 "프로세스 장애에 살아남음"이다.
  - 그래서 (a)에서 멈춘 묶음(≤ k_max)이 어디에도 "프로세스 장애에 잃음"으로 잡히지 않는다.
  - 두 트랙 묶음을 한 번에 꺼내므로(K = Σk_max), 아직 쓰지 않은 다른 트랙의 묶음(≤ k_max)도 큐 밖 RAM에 있다.
- **고쳐 적을 값(트랙당, 2트랙, k_max = 100 ms):**

| 정체 | 프로세스 장애에 잃는 양(채택 전) | 그 가운데 "journal까지 OS 쓰기 완료, fsync 전" |
| --- | --- | --- |
| 지금 | ≤ 1280(큐) + 10(진행 중 블록) | ≤ 10(journal fsync에서 멈출 때만) |
| W1 | ≤ 1280(큐) + 100(꺼낸 묶음) | ≤ 100(journal fsync에서 멈출 때만) |

- **덧붙일 판단:** 정체 때 W1이 더 붙잡는 ≤ k_max는, 지금 설계라면 큐가 가득 차 **탈락했을** 블록이다. 그래서 W1은 정체에서도 전체 손실을 늘리지 않는다. 탈락할 것을 붙잡아 두었다가, 정체가 풀리면 쓴다.
- **고칠 것(제안):**
  - §3.1에 "진행 중 묶음(journal 쓰기 전)" 칸을 두거나, 정체 행을 위 표처럼 나눈다.
  - 판정 r3의 "정체 때 OS 쓰기 완료(fsync 전) 노출 ≤ 100 ms/트랙"은 상한으로는 맞다. 다만 프로세스 장애 노출은 큐 + 묶음이라는 문장을 함께 둔다.
  - k_max 선택(100 ms)은 바뀌지 않는다.

### S3-2 — `append`를 하위 클래스로 덮는 seam 2파일이 목록과 감사에서 빠졌다

- **사실(main `1872e6c6`):**
  - `tests/ui/test_g11b_live_tick_defense_ui.py:118-145`와 `tests/ui/test_x1_tick_isolation_ui.py:112-139`는 `class Seam(recording_module.ChunkWriter)`에서 `append(self, block)`를 덮는다.
    - 완료 수 `finished`를 세고, `armed`면 `OSError`를 주입한다.
    - `monkeypatch.setattr(recording_module, "ChunkWriter", Seam)`로 소비자에 끼운다.
  - 행은 `writes.snapshot() == (source.sequence, [])`를 기다린다(g11b 245, x1 199). 제어 행은 `armed = True`로 같은 실패를 만든다(g11b 533, x1 363).
  - 소비자가 늘 `append_batch`만 부르면 `Seam.append`는 불리지 않는다. 기다림이 실패해 크게 드러나긴 하지만, §7.2 목록에 없어 범위·적응 계획에서 빠진다.
  - §7.2의 감사 시험("`ChunkWriter.append`·`_append` 교체를 grep")은 이 형태를 잡지 못한다. 클래스 속성 교체가 아니라 하위 클래스 메서드 정의이기 때문이다.
- **내 r1 정정:** r1 S3-4는 "12파일"이라 적었지만, 내가 나열한 것은 10개 고유 파일(+ R3 r5 후보의 같은 isolation 파일)이었다. 계수 실수다.
  - 정확한 영향 seam은 교체 10파일 + 하위 클래스 2파일 = **12파일**이다. 그 밖에 직접 `append`를 부르는 2파일(§7.2 #11·#12, 바뀌지 않음)과 순번 seam 6파일이 있다.
- **고칠 것(제안):**
  - §7.2에 두 파일을 넣는다. 적응은 `Seam`이 `append_batch`를 덮어, 블록마다 `finished`를 세고 `armed`로 주입하는 것이다.
  - 감사 시험은 두 형태를 모두 잡게 한다. 예: AST로 `ChunkWriter`(또는 `*.ChunkWriter`에 묶인 이름)를 base로 둔 클래스가 `append`/`_append`를 정의하면 실패, 또는 `append_batch`도 함께 정의해야 통과.

## 3. 기록(심각도 없음)

- **R-1(정체와 N1):** 정체(fsync가 멈춤) 동안에는 끝나는 묶음이 없어, 2 s 창의 묶음 평균이 비거나 낡는다. 진행 중 묶음의 경과 시간을 넣을지, 그 경우 N2(큐 50%, 앞섬 약 0.14 s)에 맡길지 적는다.
- **R-2(보조 신호의 "모름"):** 따라가는 평상시에는 묶음이 늘 1이라 F̂·v̂ 회귀가 퇴화(분산 0)한다. 이것을 "모름"으로 화면에 올리면 평상시 늘 모름이 된다. 퇴화는 "해당 없음"으로 두고, "모름"은 계산 실패에만 쓴다고 적는다.
- **R-3(판정 문구):** 1.1의 "per round" 해석(F는 writer당, 회차는 2F)
- **R-4(`WRITE_BATCH_MS = 0`):** 0이어도 묶음마다 packet 하나는 쓴다고 적는다(상한 검사가 첫 packet 뒤). 0 frame 묶음이나 빈 반복이 생기지 않게 한다.
- **R-5(T-01 결정성):** 첫 블록만 제출하고, gate 진입(첫 `append_batch`)을 확인한 뒤 나머지를 제출한다고 적는다. 그래야 첫 묶음 크기 1이 시점에 기대지 않는다.
- **R-6(순서 가짜):** 기록은 `chunks.sync` 호출만이 아니라 그 안의 `os.fsync`(fd → 파일)까지 한다고 적는다. 그래야 `sync`는 부르되 fsync를 빼는 변이도 D-01이 죽인다. 상태 모형 D-02로 죽인다면 그렇게 적는다.

## 4. 운영

- **쓰기:** `build/def-writer-throughput/review-p9-r2/report.md` 하나만 썼다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0

## 검토: `build/def-writer-throughput/review-p9-r3/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1 — DEF-WRITER-THROUGHPUT 제안 r3 재확인과 r4 CI 측정 추록 검토(rcy-claude-p9, root 배정 r346). 대상은 `proposal-r3.md` `6a17641682ff75c0`(p8)와 `proposal-r4.md` `100b5bfa2174c028`(pB, CI 측정 `ci-measure/ci-results/`), 판정 `decisions-r4`~`r7`. 검토자 판정이며 최종 승인이 아니다. 실행 0(로그 판독과 독립 재계산만).
- **r3: 내 r2 지적 둘이 닫혔다.**
  - **S3-1:** 정체 행에 "진행 중 묶음(journal 쓰기 전)" 칸을 두고, 트랙당 채택 전 = 큐 ≤ 1280 + 묶음 ≤ 100 ms로 적었다. "탈락할 블록을 붙잡을 뿐"이라는 판단도 있다.
  - **S3-2:** 하위 클래스 seam 2파일과 AST 감사 (나)가 들어갔고, 계수를 정정했다.
  - **R-1~R-6:** 모두 반영했다.
- **r4: 측정 수치가 맞다.** pB의 `summarize_ci.py`를 쓰지 않고 로그 60줄에서 내 파서로 중앙값을 다시 냈다. A의 total·p95·fsync·fence·lstat, B·C, E의 c와 탈락률, D의 원시 fsync가 모두 표와 같다. §2 탈락률 예측과 §3 ρ·여유·정상 묶음·N1까지 배수도 손으로 다시 맞췄다.
- **k_max 100 ms:** CI 네 조건에서 손실 0 조건의 여유가 2.6~6.3배다. 판정 r4를 유지할 근거로 충분하다.
- **남은 것(S3-1):** 경우의 수 N-02("fsync +4 ms 주입, W1 안정 → 단계 0")에 CI 실측 c를 넣으면 트랙당 정상 묶음이 문턱 k_max/2 = 50 ms에 닿거나 넘는다. 3.11+cov에서 A의 c로 49 ms, E의 c로 55 ms다. 이 행은 CI에서 흔들리거나 실패한다. 주입 크기를 측정한 F̂에 맞추거나 기대를 바꿔야 한다.

# DEF-WRITER-THROUGHPUT r3 재확인 + r4 CI 측정 검토(p9)

## 0. 입력

| 항목 | 값 |
| --- | --- |
| 제안 r3 | `proposal-r3.md` `6a17641682ff75c0`(p8, 내 r2 S3 둘·R-1~R-6 반영판) |
| 추록 r4 | `proposal-r4.md` `100b5bfa2174c028`(pB, r3 §4의 CI 측정) |
| 측정 로그 | `ci-measure/ci-results/measure-311.log` `0bc4965a3b5cc79b`, `measure-313.log` `584864b298e68de5`(각 `WRITER_MEASURE` 30줄), `summary.json` `de695689f6c81444` |
| 판정 | r4(k_max 100 ms 확정, r3에 S3 둘), r5~r7(측정 commit 절차·수락) |
| 내 r2 | `review-p9-r2/report.md` `77ea1cfe166ee1d0` |

## 1. r3 확인

| r2 지적 | r3 | 판단 |
| --- | --- | --- |
| S3-1 정체 행 분류 | §3.1에 "진행 중 묶음(journal 쓰기 전): 프로세스 장애에도 잃음"(다른 트랙의 꺼낸 묶음 포함)과 "채택 전 = RAM 큐 + 진행 중 묶음"을 정의했다. §3.2 정체 행 분류표는 지금 ≤ 1280 + 10, W1 ≤ 1280 + 100이고, journal까지 쓰인 몫은 journal fsync에서 멈출 때만이다. "탈락할 것을 붙잡을 뿐" 판단도 있고, §4 확정 문구가 전원 장애 쪽 상한임을 밝혔다 | 닫힘 |
| S3-2 seam 2파일 | §7.2 #13·#14(`test_g11b_live_tick_defense_ui.py`, `test_x1_tick_isolation_ui.py`)는 `Seam`이 `append_batch`를 덮도록 적응한다. AST 감사 (나)는 base가 `ChunkWriter`·`<module>.ChunkWriter`이거나 같은 함수에서 그 식에 묶인 이름인 `ClassDef`가 `append`·`_append`를 정의하고 `append_batch`를 정의하지 않으면 실패로 본다. 정상본·결함 짝 행도 있다. 계수는 12 = 교체 10 + 하위 클래스 2이고, 변경 파일은 고유 16이다 | 닫힘. main `1872e6c6` grep에서 다른 하위 클래스 seam은 없다 |
| R-1 정체 중 N1 | 진행 중 묶음 경과 ≥ 1 s → 같은 단계, N-07 | 반영. CI 실측 append p99 28 ms·max 229 ms(E 3.11)에서 1 s는 충분히 멀다 |
| R-2 회귀 퇴화 | "해당 없음", N-06 | 반영 |
| R-3 F의 뜻 | writer·묶음당, 회차 2F | 반영 |
| R-4 `WRITE_BATCH_MS = 0` | 첫 packet 뒤 상한 검사 | 반영 |
| R-5 T-01 결정성 | 첫 블록 → gate 진입 확인 → 나머지 | 반영 |
| R-6 순서 가짜 | `os.fsync`(fd → 파일)까지 기록 | 반영 |

## 2. r4 검산

### 2.1 독립 재계산(로그 → 중앙값, 내 파서)

| 조건 | A total(p95) | fsync | fence 진입 | lstat(회) | B | C | E c / 탈락률 | D 원시 fsync 2회 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3.11 | 13.69(18.34) | 8.45 | 5.08 | 3.88(101.9) | 13.75 | 5.02 | 15.28 / 53.1·52.3·53.2% | 8.00 |
| 3.11+cov | 16.12(20.57) | 8.75 | 6.97 | 4.38(101.6) | 16.15 | 6.90 | 18.96 / 70.3·60.1·60.2% | 8.39 |
| 3.13 | 7.82(9.96) | 5.36 | 2.20 | 1.14(103.4) | 7.85 | 2.25 | 8.00 / 20.9·22.9·22.5% | 4.98 |
| 3.13+cov | 8.97(11.13) | 5.39 | 3.30 | 1.31(102.8) | 9.33 | 3.48 | 10.30 / 37.5·38.8·36.3% | 5.33 |

- r4 §1·§2 표와 같다. 0.01 단위 반올림 차이(18.34/18.35, 2.25/2.26, 70.3/70.4)만 있다.

### 2.2 계산 확인(손 계산)

- **§2 예측 탈락률:** 1 − (T/c + Q)/(λT)다. 3.11은 1 − (523.6 + 256)/1600 = 51.3%, 3.11+cov 57.6%, 3.13 21.5%, 3.13+cov 35.5%로 맞다.
- **§3 ρ = λc와 수렴 손실:** 2.74(63.5%)·3.22(69%)·1.56(36%)·1.79(44%)로 맞다.
- **§3 여유 F_max/c:** 100 ms에서 49/13.69 = 3.58, 49/15.28 = 3.21, 3.04·2.58, 6.27·6.13, 5.46·4.76이다. 50·250 ms 칸도 맞다.
- **정상 묶음(트랙당 λc/(1 − λv) 블록):** 28(31)·33(39)·16(16)·18(21) ms로 맞다. N1까지 배수 50/묶음도 맞다.
- **fsync 비중:** 62%·54%·69%·60%다. lstat 한 번은 38 µs(3.11)·11 µs(3.13)다. coverage 증가는 +2.43·+1.15 ms다. 모두 맞다.
- runner 인스턴스 차이(원시 fsync 8.0 대 5.0 ms)를 Python 판 효과로 읽지 않는다는 주의는 옳다.

## 3. 발견

### S3-1 — N-02("fsync +4 ms, W1 안정 → 단계 0")는 CI 실측 비용에서 알림 문턱에 닿는다

- **사실:**
  - r3 §5.3 N-02는 fsync마다 +4 ms를 주입하고 "단계 0, 묶음 평균 ≈ n* < k_max/2"를 기대한다.
  - 주입은 fsync 2회/묶음이라 F를 약 8 ms 늘린다. CI 실측 c에 더하면 트랙당 정상 묶음은 다음과 같다.

| 조건 | F = c + 8 ms(A / E) | 트랙당 정상 묶음 = 200F/(1 − 200v)×10 ms | k_max/2 = 50 ms 대비 |
| --- | --- | --- | --- |
| 3.11 | 21.7 / 23.3 | 44 / 48 ms | 0.89~0.95 |
| 3.11+cov | 24.1 / 27.0 | **49 / 55 ms** | **0.98~1.10** |
| 3.13 | 15.8 / 16.0 | 32 / 33 ms | 0.65 |
| 3.13+cov | 17.0 / 18.3 | 35 / 37 ms | 0.69~0.75 |

- **결과:** 3.11(+cov) runner에서 N-02는 2 s 창 평균이 문턱 근처를 오가거나 넘는다. "단계 0" 단언이 흔들리거나 실패한다.
  - r4 §4가 "정상 상태 알림 0 단언은 하지 않거나 여유를 적어 두는 편이 안전"이라 짚었지만, 경우의 수(r3 §5.3)의 행은 그대로다.
  - 이번 R3-FU-FLAKE와 같은 종류의 고정 가정(CI runner 처리량)이다.
- **고칠 것(제안, 하나):**
  - (a) N-02의 주입을 host의 측정 F̂(묶음 시간 회귀나 사전 측정)에 맞춰 정한다. 예: 기대 정상 묶음이 k_max/4 이하가 되는 주입. 기대값도 같은 F̂로 손 계산한다.
  - (b) N-02의 기대를 "r1 식이면 알림, r2 식이면 단계가 묶음 크기 기준과 일치"로 바꿔, 측정한 묶음 평균과 문턱의 관계로 단언한다.
  - N-03(포화 주입)도 같은 F̂ 기준으로 "포화"가 되게 적으면 일관된다.

## 4. 기록(심각도 없음)

- **R-1(r4 "SQL 블록당 0문"):** A에서만 맞다. 3.11의 B(writer 둘 교대)에서는 블록당 SQL이 최대 4문이다.
  - 회차 평균은 0.156·0.196·2.302·0.296이다(`sql_statements_per_block`, 3.13은 0). 요약 `B.sql_per_block`은 3.11+cov 0.298이다.
  - B total이 A와 같아 결론에는 영향이 없다. 다만 "삭제 의도 검사는 메모리, SQL 0"을 일반 사실로 쓰지 말고 "A에서 0, B 3.11에서 가끔 최대 4문(원인 미확인)"으로 적는다.
- **R-2(r3 옛 표현):**
  - §9 X8 행이 아직 "N-01~N-05"다. §5.3은 N-07까지다.
  - §10 열린 문제 1 "k_max 값(작성자 권고 100 ms)"은 판정 r4로 닫혔다.
  - §4 표의 "CI급(7~12 ms) 여유" 칸은 r4 §3(2.6~6.3배)으로 갈음된다고 적으면 좋다.
- **R-3(r4 계측 감싸기 몫):** 이 PC 비율(6~10%)로 CI 몫을 추정한 것은 보수 쪽이라 결론과 무관하다. 무감싸기 CI 값은 재지 않았다는 r4 §5 서술대로다.

## 5. 운영

- **쓰기:** `build/def-writer-throughput/review-p9-r3/report.md` 하나만 썼다. 로그 재계산은 메모리 안 파싱이고 파일을 쓰지 않았다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0

## 검토: `build/def-writer-throughput/review-p9-r4/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — DEF-WRITER-THROUGHPUT 추록 r5 재확인(rcy-claude-p9, root 배정 r361). 작성은 rcy-claude-pb, 대상은 `proposal-r5.md` `d9eb40da1eb5ae57`, 판정 `decisions-r8.json`, 내 r3 재확인 `review-p9-r3/report.md` `c9328cdc74146fcb`(S3 1: N-02). 검토자 판정이며 최종 승인이 아니다. 실행 0, 손 계산만 했다.
- **S3-1(N-02 알림 문턱) 닫힘:** 고정 주입(+4 ms)을 행 안에서 잰 F̂ 기준으로 바꿨다.
  - F̂ ≤ 12.25 ms면 목표 F* = 9 ms(트랙당 정상 묶음 B ≈ 18 ms, 문턱 50 ms까지 2.7배)로 주입해 "단계 0"을 본다.
  - F̂ > 12.25 ms면 고정 단계를 단언하지 않고 "같은 스냅숏의 창 평균 m과 단계 s가 규칙과 일치"를 본다.
  - 그래서 CI 3.11(+cov)(F̂ 13.7~19.0 ms)에서도 흔들리지 않는다.
  - N-03은 같은 F̂로 F ≈ 75 ms(포화)를 만든다.
- **내 r3 기록 R-1~R-3:** 반영했다(SQL 문장, 옛 표현 셋, 감싸기 몫).
- **기록 셋(심각도 없음):** 규칙 일치 갈래가 비교할 신호의 범위, N-03이 손실 regime이라는 점, 목표 갈래의 30 ms 여유. 구현 때 적으면 좋다.

# DEF-WRITER-THROUGHPUT 추록 r5 재확인(p9)

## 1. 검산

- **식:** B(F) = 10 ms × λF/(1 − λv), λ = 200/s, v = 0.1 ms → 10 × 200/0.98 = 2,040.8 ms/s × F
  - F = 9 ms → 18.4 ms, F = 12.25 ms → 25.0 ms, F = 24.5 ms → 50.0 ms. 맞다.
- **목표 구간:**
  - 묶음이 생기는 조건은 ρ = λ(F + v) > 1, 곧 F ≳ 4.9 ms다. F* = 9 ms에서 ρ = 1.82다.
  - 상한 B ≤ k_max/4 = 25 ms ⇔ F ≤ 12.25 ms. 맞다.
- **주입:** 묶음당 fsync 2회라 d = (F* − F̂)/2다.
  - 이 PC(F̂ ≈ 2.5 ms)는 d = 3.25 ms다.
  - 3.13 CI(F̂ 7.82~10.30 ms, r4 §1의 A·E)는 d = 0.59~0 ms, B ≈ 18.4~21.0 ms다.
  - 3.11 CI(13.69~18.96 ms)는 F_cap을 넘어 규칙 일치 갈래다.
  - 본문 수치와 맞다.
- **F̂ 측정:** "앞 1 s, 묶음 ≥ 100개, F̂ = median(t − n·v)"는 따라가는 평상시 n = 1에서도 정의된다. 보조 신호의 회귀 퇴화(r3 R-2)와 섞지 않는 선택이 맞다.
- **N-02 기대(목표 갈래):** "창 평균 ≤ k_max/4 + 5 ms = 30 ms"와 단계 0이다.
  - r1 식(ρ̂ = λ̄·c̄ ≥ 1.0)이면 알림이 뜬다는 대조를 같은 자료로 계산한다.
  - 변이 "N1을 r1 식으로"를 빠른 host에서 죽인다.
- **N-03:** d = (75 − F̂)/2 → F ≈ 75 ms → B(F) ≈ 153 ms > k_max = 100 ms로 묶음이 k_max에 닿아 창 평균 ≥ 50 ms, 단계 상승이다. 맞다.

## 2. 기록(심각도 없음, 구현 때)

- **R-1(규칙 일치 갈래의 신호 범위):** "s = (m ≥ k_max/2 ? 상승 : 0)"은 주 신호(묶음 포화)만의 규칙이다. 단계 s는 보조 신호(이용률 Û ≥ 0.8, N2 큐 ≥ 50 %, 정체 1 s)와 합친 값이다.
  - CI 3.11+cov(F ≈ 19 ms)에서 Û = 200 × (F/10 + v) ≈ 0.40이다. W1 안정 상태의 큐는 회차 도착분뿐이라 실제로 겹칠 일은 드물다.
  - 그래도 행이 결정적이려면 비교 대상을 "주 신호 상태"로 읽거나, 규칙을 네 신호의 합으로 적는 편이 맞다.
- **R-2(N-03은 손실 regime):** F ≈ 75 ms는 F_max 49 ms(k_max 100 ms)를 넘는다. 그래서 큐가 차고 탈락이 생긴다. 이 행이 보는 것은 "포화하면 알림"이다.
  - N1의 본래 뜻인 "손실보다 먼저 알림"을 보려면 F ∈ (24.5, 49) ms(예: 35 ms, B ≈ 71 ms ≥ 50, 손실 0)인 행이 하나 더 있으면 좋다.
  - 그 행은 "알림 뒤 탈락 0"을 단언한다.
- **R-3(목표 갈래 여유):** F̂가 F_cap 근처(12 ms)면 B ≈ 24.5 ms라, "≤ 30 ms" 단언까지 F 표류 여유가 약 2.7 ms(약 20 %)다.
  - 2 s 창 평균이라 대개 충분하지만, F_cap을 조금 낮추거나(예: 10 ms) 여유를 넓히는(예: ≤ 35 ms) 편이 더 안전하다.
  - 핵심 단언(단계 0, B < 50 ms)과는 무관하다.

## 3. 운영

- **쓰기:** `build/def-writer-throughput/review-p9-r4/report.md` 하나만 썼다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0

## 검토: `build/def-writer-throughput/review-p8-r4/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2, 관찰 2 — DEF-WRITER-THROUGHPUT r4 재기준 비작성자 확인(rcy-claude-p8, root 배정 r417). 작성 rcy-claude-p9. 대상 `build/def-writer-throughput/impl/r4/rebase-note.md` `fea15c0cba39933d`, 봉인 `rebase-note-seal.txt`(18:14:17Z), 후보 `impl/r4/candidate`(21파일), `candidate.diff` `20f1776e2e9a428f`. 판독과 scratch 안 `git merge-file`만 했다(pytest 0, p9 파일 쓰기 0). 검토자 판정이며 최종 승인이 아니다

- **(1) 재기준 주장은 모두 맞다:**
  - 겹친 세 파일의 바뀐 줄이 r3(대 `64af9192`)와 r4(대 `f2c5057e`)에서 집합으로도 순서로도 같다.
  - 나머지 18파일은 r3 bytes 그대로다.
  - 변이 16은 r4 후보에서 모두 정확히 한 번 일치하고 r3 변이 파일과 같다.
- **(2) 사슬 맨 위 `c95dab89` 위 3-way:** 겹치는 WRITER 파일 둘(`test_health_checkpoint_thread.py`, `test_append_fencing.py`) 모두 충돌 0이고, ruff·ast 통과다.
  - 작업 중인 a-2b1 후보와는 `recording.py` 생성자에서 충돌 하나가 예고된다. 인접 편집이라 기계적으로 풀린다.
- **(3)** C 목록 26모듈은 겹치는 시험 둘을 담는다. 그러나 묶음이 `f2c5057e` tree에서 돌아 TPOST가 더한 행(+247줄)·FU1 시계 시험·a-2a/GF-14의 `library.py` 변경을 실행하지 않는다(S3-1).

## 0. 방법

| 항목 | 값 |
|---|---|
| 기준 | r3 base `64af9192`, r4 base `f2c5057e`, 사슬 맨 위 `c95dab89`(`f2c5057e` → `c2059556` FU1 → `f73b4a8a` a-2a → `f8a73fdf` TPOST → `c95dab89` GF-14) |
| 바뀐 줄 대조 | `diff -U0 base candidate`의 `+`/`−` 줄을 정렬·비정렬 두 방식으로 비교(scratch) |
| 나머지 파일 | r3·r4 후보 파일 목록 같음(21) + 파일별 `cmp` |
| 변이 | `r4/mutants/*.json`의 old 문자열을 r4 후보 대상 파일에서 셈, r3 `mutants/` 파일 bytes와 비교 |
| 겹침 | `git diff --name-only f2c5057e c95dab89` ∩ WRITER 21파일 → `git merge-file`(ours = WRITER r4, base = `f2c5057e`, theirs = `c95dab89`) |
| a-2b1 예고 | `build/g-p09a/a2b/b1/candidate`(작업 중, 읽기만)의 `chunks.py`·`recording.py`를 base `c95dab89`(두 파일 blob이 `f2c5057e`·`f73b4a8a`·`c95dab89`에서 같음)로 3-way |

## 1. (1) 재기준 대조

| 파일 | r3 바뀐 줄 | r4 바뀐 줄 | 집합 같음 | 순서 같음 |
|---|---:|---:|---|---|
| `src/recoryn/app/status.py` | 12 | 12 | 예 | 예 |
| `tests/integration/test_health_checkpoint_thread.py` | 28 | 28 | 예 | 예 |
| `tests/integration/test_unfinished_recovery.py` | 8 | 8 | 예 | 예 |

- **나머지 18파일**(`chunks.py`·`queue.py`·`recording.py`, 적응 시험, 새 시험 2, 사례 문서): r3 bytes와 같다(`cmp` 차이 0).
- **변이 16**(MB1~MB15, MW1): 대상 old 문자열 일치 수가 모두 1이다(MB2는 편집 둘 각 1). r3 변이 JSON과 bytes가 같다.
- **봉인 순서:** 봉인 18:14:17Z(KST 03:14:17)다. r4 도구·변이 파일(03:13:52~53)은 봉인 전 준비물이다. 봉인 문장 "before any r4 run"과 맞다(실행 기록은 봉인 뒤).

## 2. (2) `c95dab89` 위 겹침

| 파일 | 사슬에서 바꾼 commit | 3-way(WRITER r4, `f2c5057e`, `c95dab89`) |
|---|---|---|
| `tests/integration/test_health_checkpoint_thread.py` | `f8a73fdf` TPOST(+247 −4) | 충돌 0, ruff·ast 통과 |
| `tests/integration/test_append_fencing.py` | `f73b4a8a` a-2a | 충돌 0, ruff·ast 통과 |

- **seam 감사(AU) 쪽:** `ChunkWriter.append`·`_append` 교체 seam 줄 수가 `f2c5057e` 26 = `c95dab89` 26이다. 사슬은 새 seam을 더하지 않았다.
- **사슬의 새·변경 시험:** `test_health_post_commit_record.py`·`test_migration_backup.py`·`test_gf14_sync_root.py`·`g09a_layouts.py`는 `ChunkWriter`·`sync`·`write_all`·`os.fsync` 순번에 기대지 않는다. `test_history_clock_step.py`는 `ChunkWriter(root, sample)`를 직접 쓴다(`append` = 묶음 1, 뜻 같음).
- **작업 중 a-2b1과의 예고:**

| 파일 | a-2b1 변경(작업 중) | WRITER 변경 | 3-way 결과 |
|---|---|---|---|
| `storage/chunks.py` | import, `ChunkWriter.__init__` birth(`_birth_open(CHUNK_WRITER)`·`_birth_finish`), `_release`·`abort`의 `_retire_resource` | `append`·`append_batch`·`_prepare_block`·`_write_batch` | 충돌 0. 쓰기 경로와 birth 경로가 다른 자리 |
| `app/recording.py` | import, `__init__`의 birth `try` 감싸기(`create_session` 앞뒤) | `__init__`에 `self._writer_load = _WriterLoad()` 한 줄(`create_session` 바로 앞), `_consume`·`_WriterLoad`·`health_snapshot` | **충돌 1**(생성자, 인접 편집) |
| `ui/main.py` | control 시작 문구 | 없음 | 겹침 0 |

- **`recording.py` 해소 방법(기계적):** `self._writer_load = _WriterLoad()`를 a-2b1의 birth 블록(`library_scope = …`) **앞**에 두고, a-2b1의 `try:` 블록은 그대로 둔다. `_WriterLoad()`는 RAM 객체 생성뿐이라 birth·`create_session`과 순서 의미가 없다. 나중에 공개되는 쪽이 푼다.

### 2.1 의미 충돌 위험 목록

| # | 자리 | 위험 | 판단 |
|---|---|---|---|
| M-1 | TPOST 행(health root 대기 기록) × WRITER 묶음 | consumer fence가 블록마다 → 묶음마다(묶음당 fence 3)로 줄어 health thread와의 root 경합 모양이 바뀐다. TPOST 행의 기본 실행 단언은 구조이고 시간 상한은 STRICT다(FU-F4 규칙) | 낮음. 병합 tree에서 R1 모듈 재실행 필요(S3-1) |
| M-2 | FU-F6A 구조 규칙(consumer 비건강 SQL = target snapshot뿐, 첫 health 시도 뒤) × WRITER | WRITER `_write_batch`는 같은 `write_fence`를 쓴다(① 새 관측, ②·③ 세대 계속). 대체 경로(`_read_target_snapshot`)는 바뀌지 않는다. 대체 수만 줄어든다 | 낮음. G2·G3 성립 |
| M-3 | WRITER 적응 두 함수(T1, `test_a_consumer_failure_keeps_the_control_force_checkpoint`) × TPOST | 병합본에서 두 함수는 WRITER 판(append_batch seam)이고, TPOST는 이 두 함수를 바꾸지 않았다(병합 충돌 0) | 낮음 |
| M-4 | a-2b1 birth × WRITER 실패 경로 | WRITER `_write_batch` 실패 → `_failed`·`_cleanup_failure` → consumer `_fail` → `writer.abort()` → a-2b1 `_retire_resource`. 순서가 BASE와 같다 | 낮음 |
| M-5 | 앞으로의 a-2b2 effect 입장(CHUNK_WRITER port) | a-2b2가 쓰기마다 effect 입장을 넣으면 소비자의 유일한 진입점인 `append_batch`/`_write_batch` 경로에 넣어야 한다(`append`만 감싸면 소비자 쓰기를 놓침) | 관찰 O-1 |
| M-6 | a-2a·GF-14의 `library.py`(형식 gate·동기화 root 거부) × WRITER 새 시험 | `test_writer_batch`·`test_writer_load`·D-03 자식은 tmp root의 Library를 쓴다. 동기화·네트워크 root가 아니다 | 낮음. 병합 tree 단일 모듈 재실행으로 확인 |

## 3. (3) `heavy.sh` C 목록

- **26모듈**(`r4/tools/heavy.sh:26-37`)은 적응 14파일 + 영향 모듈(`test_seal_backpressure`·`test_track_health`(UI 포함)·`test_ui_status_wording_ui` 등) + 순번·직접 writer 시험을 담는다. 겹치는 시험 둘(`test_health_checkpoint_thread`, `test_append_fencing`)이 들어 있다.

### S3-1 HEAVY는 `f2c5057e` tree라 사슬 위 겹침을 실행하지 않는다

- r4 묶음(A~F)은 `f2c5057e` + 후보로 돈다(`run.py` BASE). 그래서 TPOST가 `test_health_checkpoint_thread.py`에 더한 행, FU1 `test_history_clock_step.py`, a-2a·GF-14의 `library.py`·`ui/main.py` 변경 위의 WRITER 동작은 이 묶음의 증거가 아니다.
- **권고(공개 게이트):** root가 WRITER를 `c95dab89`(또는 그때 사슬 맨 위) 위로 올릴 때, 병합 tree에서 단일 모듈로 다음을 다시 돈다.
  - 병합 두 파일 모듈(`test_health_checkpoint_thread.py`, `test_append_fencing.py`)
  - `tests/unit/test_health_post_commit_record.py`(TPOST)
  - `tests/integration/test_history_clock_step.py`(직접 `ChunkWriter`)
  - WRITER 새 두 모듈
- 그 tree의 전체 suite(F)도 다시 돈다.
- a-2b1이 먼저 공개되면 `recording.py` 해소 뒤 `RecordingService`를 만드는 C 목록 모듈과 a-2b1의 `test_maintenance_crash.py`(HC-05 녹음 start 경로)를 같은 방식으로 돈다.

### S3-2 C 목록 밖의 실제 녹음 경로 모듈

- WRITER 구현 보고 §7이 "적응하지 않은 녹음 시험(데스크톱·UI·H2)의 동작 차이는 아직 모른다"고 적었다. 실제 `DesktopRecorder`와 소비자를 쓰는 다음 모듈은 C 목록에 없고 F(전체 suite)에만 들어간다.
  - `tests/ui/test_pause_retry_ui.py`
  - `tests/ui/test_capture_start_ui.py`
  - `tests/integration/test_desktop_stop_retry.py`
  - `tests/integration/test_desktop_pause_retry.py`
- 이 모듈들은 묶음이 ack 대기·drain 타이밍을 바꿀 수 있는 자리다. C(목표 묶음)에 넣으면 실패를 일찍·작게 본다.

## 4. 관찰

- **O-1(M-5):** a-2b2가 CHUNK_WRITER effect 입장을 쓰기마다 둔다면, WRITER 공개 뒤에는 `append_batch`(또는 `_write_batch`)에 둔다. a-2b2 계약 때 이 문장을 넣기를 권한다.
- **O-2(a-3 봉인 초안 쪽 이름):**
  - 작업 중 a-2b1 `ui/main.py`는 `ControlReason.HEADER_CORRUPT`·`HEADER_UNREADABLE` 등의 이름을 쓴다(추록 r7 R7-2 인용).
  - 판정 a-3 r6 Q-H는 원인 값을 CORRUPT·UNREADABLE·ENVIRONMENT로 적었다. 내 a-3 봉인 초안(`build/g-p09a/a3/seal-draft/` `fe0e0448`)도 그 이름을 쓴다.
  - 봉인 확인 때 a-2 추록 r7의 실제 enum 이름으로 맞춰야 한다(이름만, 뜻 같음).

## 5. 운영

- **쓰기:** `build/def-writer-throughput/review-p8-r4/report.md` 하나. scratch(`…/scratchpad/wr4`)는 끝나고 지운다.
- **0인 것:** pytest, p9·pA 파일 쓰기, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/def-writer-throughput/review-pb-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — DEF-WRITER-THROUGHPUT 구현 r2+r3 재확인(rcy-claude-pb, root 배정 r386·r391). 작성 rcy-claude-p9. 대상은 r2 `impl/r2/report.md` `50d877dca9ef6323`(델타 `delta-from-impl.diff` `39472d5f`, 판정 r11), r3 `impl/r3/report.md` `b4ac18d1cfc71746`(델타 `delta-from-r2.diff` `25a72a2b`, 판정 r12). 내 정합 보고 `conformance-pb/report.md` `13297d7b`(DEVIATES S3 1)의 지적이 닫혔는지, r3이 내 영역(N1·k_max·N-02~N-04·STRICT 분리)을 바꾸지 않았는지 봤다. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다.

## 1. 내 S3-1(N-04) — 닫힘(판정 r11의 형태로)

| 단언 | r1 | r2(델타 `39472d5f`) | 판정 r11 대비 |
|---|---|---|---|
| 스냅숏 규칙 | 없음 | 주입부터 끝까지 모든 표본 `consistent`(모든 host, 기본) | r5의 "F̂ > F_cap host는 스냅숏 규칙"보다 넓다(모든 host). 결정적이라 흔들림 0 |
| N-03 상승 30 s 안 | 기본 | 그대로(기본) | F ≈ 75 ms면 F̂ < 75 ms인 모든 host에서 포화한다. 처리량 가정 아님 |
| **N-04 해제 30 s 안** | 기본, 모든 host | **STRICT이고 calm 갈래에서만** `fall is not None and fall <= 4.0` | 판정 r11("the release-within-30 s assertion moves under STRICT_TIMING") 그대로다 |
| `gap ≥ 2.0` | 늘(`gap is not None` 요구) | `gap`이 정의될 때만 | 해제 규칙이 보장하는 논리 하한이라 기본에 남는 것이 맞다 |
| 갈래 | — | `branch = "calm" if measured <= 0.01225 else "rule"`(r5 F_cap, N-02와 같은 측정) | 맞다. 속성으로 남긴다 |

- **내 제안과의 차이(수용):** 나는 F̂ ≤ F_cap host에서 기본 실행의 해제 단언을 남기자고 했다. 판정 r11이 해제 단언을 통째로 STRICT로 옮겼고, r2는 판정을 따랐다.
  - 이로써 기본 실행의 F_cap 의존이 없어져 더 결정적이다.
  - 해제 동작의 판별력은 가짜 시계 단위 행 WL-07(변이 MW1)이 결정적으로 갖는다.
- rule 갈래에서는 해제를 기다리는 `realtime(…, 30.0, tick=…)`가 최대 30 s를 쓴다. 실패는 아니고 시간 비용뿐이다.

## 2. r3이 내 영역에 닿는가 — 닿지 않음

- `delta-from-r2.diff`의 시험 hunk는 `IOHooks`(fence 감싸기·지연), 새 B-07, D-01 fence 수 단언뿐이다. N-01~N-07, `fixed_cost`, `consistent`, 상수(`PER_BLOCK_S`, 0.01225, 0.009, 0.075, 50.1, 30.0)는 바뀌지 않았다.
- 제품 코드 0(`r3/candidate/`의 제품 파일은 r2와 같은 bytes, 보고 §1). k_max·N1 문턱·묶음 상한은 내 정합 대조표 그대로다.
- **B-07과 r4/r5 모형의 정합:**
  - fence 진입 3번 × 3 ms = 묶음당 +9 ms라 F ≈ F̂ + 9 ms다. B(F) = 2 041 × F이고, 이 PC(F̂ ≈ 2.3 ms)에서 ≈ 23 ms ≈ 2.3블록이다. p9 측정은 평균 2.63~2.67블록(잠 해상도만큼 큼)이다.
  - CI 3.11+cov(F̂ ≈ 19 ms)에서도 F ≈ 28 ms < F_max 49 ms라 손실이 없을 구간이다. 그래도 탈락 0은 STRICT에서만 단언한다(FU-F4 규칙과 일치).
  - 기본 단언 "묶음 > 1"은 F ≥ 9 ms > 4.9 ms(묶음 regime 문턱, r5 §1)라 모든 host에서 성립한다.
- **문서 추록:** r3 사례 문서 추록 절이 r2 갈래(판정 r11)를 적는다. STRICT 줄이 "상승 ≤ 2.2 s. calm 갈래에서만 해제 ≤ 4 s다. rule 갈래는 해제를 요구하지 않는다(r5)"로 코드와 같다.
  - p8 정정 E-2("T-03은 fsync마다 2 ms = 묶음당 4 ms")는 r5 §0의 "fsync가 묶음당 2회라 F가 약 8 ms"(+4 ms/fsync 기준)와 같은 셈법의 다른 값이라 모순이 없다.

## 3. 내 기록 R-1~R-5(심각도 없음)

- 그대로다(r3 보고 §5).
- 그중 R-3(F̂ 표본 ≥ 100 미강제)과 R-4(STRICT T-04 "알림 뒤 탈락 0")는 다음 단위나 HEAVY STRICT 실행에서 판단할 선택 사항으로 남긴다.

## 4. 운영

- **쓰기:** `build/def-writer-throughput/review-pb-r2/report.md` 하나만 썼다.
- 실행 0(이 재확인은 내 HEAVY 묶음 사이의 판독이다), 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0

## 검토: `build/def-writer-throughput/conformance-p8/report.md`

DEVIATES — S3 2, 관찰 3, 설계 정정 3 — DEF-WRITER-THROUGHPUT 설계 정합 확인(제안 r3 쪽, rcy-claude-p8, root 판정 r9·r10, 순서 r379)

- **대상:** p9 구현 r2(`impl/report.md` `46e9211fa82aba19`, `impl/report-r2.md` `988d5d89a28cb64a`, `impl/candidate.diff` `d018f81222e61057`)를 제가 쓴 제안 r3(`proposal-r3.md` `6a17641682ff75c0`)와 대조했다. 판독만 했다(실행 0).
- 추록 r4·r5(N1 문턱·주입 크기·STRICT 분리)는 pB 정합(`conformance-pb/report.md`, 판정 r11) 몫이라 다시 보지 않았다.
- 자기 최종 승인 아님

- **맞는 것:**
  - 제품 구조(§7.1)
  - `get_many`의 packet·상한 규칙(R-4·R-5)
  - hand-off 순서(B-06)
  - N1의 정체 신호(R-1)와 "해당 없음/모름" 구분(R-2)
  - 문구 literal
  - D-01(R-6 `os.fsync`까지)·D-02·D-03의 장애 이름
  - seam 적응과 AST 감사 두 형태·짝
  - T-01·T-02·T-03 oracle
  - F 공통 oracle(R-4)
  - C-01~C-04
  - 변이 대응
- **다른 것(S3 둘):**
  - 설계 경우의 수의 X2 값 "fence 지연"(설계 B-04) 행이 없다. 묶음당 fence 진입 수를 보는 단언도 없다.
  - 설계 §7.2 #11·#12(직접 writer 시험에 묶음 명령 추가)를 새 모듈 행으로 대체했다. 봉인에 기록은 됐으나 root 판정은 없다.

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 설계 | `proposal-r3.md` `6a17641682ff75c0`(§3 내구성 말, §4 k_max, §5 N1, §6 내구성 시험, §7 파일·seam, §8 처리량 oracle, §9 경우의 수·변이) |
| 판정 | r4(k_max 트랙당 100 ms), r9(설계 완료, 정합 p8·pB), r10(구현 수락 취지, RW-01), r11(pB N-04) |
| 구현 | 경우의 수 `impl/case-space.md` `bf4eb030622463b0`와 추록 1~4·post-1·2 |
| 후보 | `chunks.py` `6de9e1966e9f1768`, `queue.py` `bf89360918909ff3`, `recording.py` `eac92b392429bf44`, `status.py` `25166a03d3112eda`, `test_writer_batch.py` `3cbaa2beb7c22890`, 사례 문서 `f4a980778eab5eaa` |
| 기준 | 사슬 `64af9192`(기존 시험 판독: `test_append_durability_model.py`, `test_storage.py`, `test_stg_torn_01_recovery.py`, `test_process_crash.py`) |
| 방법 | 설계 절마다 구현 코드·행·변이를 판독 대조, `git --no-optional-locks show·grep` |

## 1. 맞는 것

| 설계(r3) | 구현 | 판정 |
|---|---|---|
| §7.1 `append_batch`가 소비자의 유일한 진입점, `append(block)` = `append_batch((block,))`, 블록별 검증·레코드 `_prepare`, 묶음 쓰기 `_write_batch` | `chunks.py`: `append` → `append_batch((block,))`. 블록마다 `_prepare_block`(검증 순서·레코드 bytes 같음). `_write_batch`: fence ① → payload `write_all` 1 → `sync` → fence ②(세대 계속) → journal `write_all` 1 → `sync` → fence ③ → 계수 | 맞음. 이름 `_prepare_block`은 기존 `_prepare`(봉인 준비)와 겹쳐 바꾼 것으로 타당(구현 §3.1) |
| §6 순서 "payload 쓰기 → payload fsync → journal 쓰기 → journal fsync" | 위와 같음. I/O 시작 뒤 실패면 failed + `_cleanup_failure` | 맞음 |
| §4 k_max는 트랙당 ms, 전체 상한 Σ, 넘는 블록은 큐에 남음 | `_batch_cap` = ⌊`WRITE_BATCH_MS` × rate/1000⌋(호출 때 읽음). `get_many`는 FIFO 앞부분이고, 이미 시작한 writer가 상한을 넘을 packet에서 멈춤 | 맞음. 멈춤이 "그 블록 이후 전부"라 다른 writer 블록도 한 회차 늦어질 수 있다. 다만 큐 순서·B-06을 지키는 엄격한 해석이고 상한 Σ를 넘지 않는다 |
| R-5 packet 경계가 k_max보다 우선, 초과는 packet 하나 이하 | 첫 packet의 나머지 조각 통째, writer 첫 packet은 상한을 넘어도(Q-03, B-02a·b, MB13) | 맞음 |
| R-4 `WRITE_BATCH_MS = 0`이어도 packet 하나 | 상한 0이면 writer마다 첫 packet(Q-02). 1트랙은 지금과 같음 | 맞음 |
| §7.1 소비자 writer별 쓰기, X4 B-06 hand-off 순서 = 큐 순서 | `_consume`: writer별로 쌓고 chunk 끝(packet 끝)이면 곧바로 `append_batch` + hand-off, 나머지는 처음 나온 순서. `_append_staged`가 N1 begin/end | 맞음(B-06, MB6) |
| §5.2 R-1 정체 = 진행 중 묶음 경과 ≥ 1 s | S4 `in_batch_s` ≥ 1 s(WL-06, N-07) | 맞음 |
| §5.2 R-2 회귀 퇴화는 "해당 없음", "모름"은 계산 실패만 | 표본 < 10 또는 n 분산 0 → "not_applicable", 예외 → "unknown"(WL-03·04, N-05·06) | 맞음 |
| §5.2 문구 "저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다", RAM만, 실패가 녹음을 멈추지 않음 | `status.writer_load_lines` 고정 literal(장치·경로·id 없음), `_WriterLoad` 고장 → level None·broken, 녹음 경로로 예외 0(WL-09, MB7) | 맞음 |
| §6 D-01 순서 기록 가짜(R-6 `os.fsync` fd → 파일) | `IOHooks`: `write_all`·`sync`·`os.fsync` 기록. 묶음마다 4단계 순서, 크기, fsync 2 | 맞음 |
| §6 D-02 장애 지점 디스크 상태 모형 | 모든 cut × (pcm·journal 각 none·half·all) 9 = 153 상태. 채택 ⊇ journal fsync 끝난 블록, 앞부분, payload 일치 | 맞음 |
| §6 "프로세스 장애"(이름), 전원 장애는 실장비 | D-03 자식 kill(journal 쓰기 중간), 복구 = 완전한 레코드까지. 사례 문서 "범위 밖"에 전원 장애 = 실장비, 묶음 상한 ≤ 100 ms | 맞음 |
| §7.2 seam 적응, 블록 단위 뜻 유지 | 클래스 속성 11 + 하위 클래스 3, `append_batch`를 감싸 블록마다 옛 hook + `real(self, (block,))`. 순번 seam은 `WRITE_BATCH_MS = 0` | 맞음. 설계 뒤에 생긴 둘(R1 `test_health_checkpoint_thread`, `test_operation_busy_ui` `Counted`)을 더했다 |
| §7.2 감사 시험 (가) 클래스 속성 교체(문자열 자식 스크립트 포함), (나) 하위 클래스(같은 함수 안 묶인 이름), 허용 #11·#12, 정상본·결함 짝 | AU-01·AU-02·AU-03(짝, 적응 형태 통과) | 맞음 |
| §8 T-01(첫 블록 → 진입 사건 → 나머지 → 풀기), 묶음 열 `[1, min(rest, k), …]`, 탈락 `max(0, N − 1 − 큐 상한)` | `[1] + [10]×25 + [6]`, 300 − 256 = 44(추록 4가 봉인 산술 43을 바로잡음. 식은 설계와 같음) | 맞음 |
| §8 T-02 bytes = 묶음 없는 기준 | `WRITE_BATCH_MS = 0` 기준과 bytes·순서 비교 | 맞음 |
| §8 T-03 측정만(단정 없음) | junit 속성만 | 맞음(주입 크기는 §4 E-2) |
| §9 R-4 F 공통 oracle | `storage_failed`, 트랙마다 `STORAGE_FAILED`, 저장 frame = 끝난 묶음 합, 수락 − 저장 = 진행 중 묶음 + **꺼냈지만 못 쓴 블록** + 큐 잔량 | 맞음. 설계식을 W1 실제(여러 writer를 꺼냄)에 맞게 정밀화했다 |
| §9 X1·X3·X4·X5·X6·X7·X8 | T-01·T-02·B-03 / T-01·N-03 / B-01·B-02·B-05·B-06 / F-01~F-06 / C-01~C-04 / D-01~D-03 / N-01~N-07 | 맞음 |
| §9 변이 12 | MB1 묶음 끔, MB2 회전 넘음, MB3 순서, MB4 fsync 제거, MB5 실패 삼킴, MB6 writer 순서, MB7 알림 예외, MB8 fence ②, MB9 옛 append, MB10 블록 수, MB11 r1 식 + MB12~14·MW1 | 11/12 대응. 나머지 하나는 §3 O-1 |
| §10 수락 − 저장 표시 정책 그대로, W3 별도 | 제품 표시 변경 0 | 맞음 |

## 2. 다른 것(S3)

### S3-1 X2 "fence 지연" 값과 묶음당 fence 수

- **설계:**
  - §9 X2 디스크 = 지연 0 / fsync 지연 / **fence 지연**, 행 "B-04(fence 지연 주입)"
  - 근거는 §1 원인 분해다. 블록당 2.46 ms 가운데 fence 진입 3회가 1.57 ms로 가장 크다. W1이 이를 묶음당 3회로 상각한다.
- **구현:**
  - B-04는 "k_max는 ms(20 ms 블록 → 5블록)"로 쓰였다(설계는 이것을 B-01 ms 경계로 두었다).
  - fence 지연을 넣는 행은 없다. `IOHooks`는 `write_fence`를 세지 않는다.
  - T-04의 F 주입은 fsync 쪽이다.
  - 봉인·추록에 이 축 값을 뺀다는 기록도 없다.
- **놓치는 것:**
  - I/O 순서와 bytes는 그대로 둔 채 fence를 블록마다 들어가게 되돌리는 회귀(처리량 회귀)를 어떤 행도 잡지 않는다.
  - D-01은 `write_all`·`sync` 순서만 보고, MB8은 fence ② 제거만 본다.
- **권고(하나):**
  - (가) D-01에 묶음마다 `write_fence` 진입 = 3을 더한다(`IOHooks`가 `chunks.write_fence`를 감싸 세기). 결정적이고 작다.
  - (나) fence 지연 주입 행을 더한다(T-04 모양: 기본 실행은 묶음 > 1 구조, STRICT는 탈락 0).
  - (가)를 권한다. 둘 다 시험만 바꾸고 제품은 0이다.

### S3-2 #11·#12 직접 writer 시험의 묶음 명령

- **설계 §7.2:**
  - #11 `tests/unit/test_append_durability.py`: "`append_batch` 명령을 더한 모델 행 추가"
  - #12 `tests/property/test_append_durability_model.py`: "묶음 명령을 alphabet에 추가"
- **구현:**
  - 두 파일을 바꾸지 않았다.
  - 묶음 쪽은 새 모듈 A-01(k = 1·2·5·10·25 bytes 동일), A-02(검증 실패 앞부분), D-01·D-02가 맡는다.
  - 경우의 수 §2.3이 "기존 파일 변경 0을 우선함"으로 **봉인 때 기록**했다. root 판정은 없다(판정 r10·r11, 코드 검토 r1, pB 정합 어디에도 없음).
- **놓치는 것:**
  - property 모형(`ALPHABET = accept, append, sync_ok, sync_error, delete, seal, close`)은 독립 참조 모형과 무작위 명령 열을 비교한다.
  - 지금 그 모형이 보는 쓰기는 묶음 1뿐이다(`append` 위임).
  - 따라서 여러 블록 묶음이 `sync_error`·`delete`(fence)·`seal`·`close`와 섞이는 순서를 독립 모형으로 보는 행이 없다.
  - 결정적 행(F-01~F-06, D-02)이 같은 성질의 대표 지점을 본다. 그래서 손실은 무작위 탐색의 폭이다.
- **권고(root 결정):**
  - (가) #12 alphabet에 `append_batch(k)`(k ∈ {2, 5, k_max 블록})를 더하고, 참조 모형에 "묶음 전체 또는 검증 실패 앞부분 확정, sync 실패면 writer failed·확정 불변"을 더한다. 1~2파일, 작다.
  - (나) 대체를 받아들이고 판정에 이유를 기록한다.
  - 작성자 권고는 (가)다. 묶음 원자성의 독립 oracle이 단위 수준에 하나 생긴다. (나)도 결정적 행이 대표 지점을 덮어 받아들일 만하다.

## 3. 관찰(심각도 없음)

- **O-1 설계 변이 "해시 검사 없이 꼬리 채택":**
  - 구현 변이 목록에 없다.
  - **실질 공백은 아니다.**
    - 이 검사는 W1이 바꾸지 않은 `scan_prefix`(`chunks.py`의 `payload_sha256` 비교)에 있다.
    - 기존 `tests/unit/test_storage.py`의 손상 행(`value["payload_sha256"] = "0" * 64` → `verify_bundle` 거부, `scan_prefix` 앞부분만)이 이미 죽인다.
  - 설계 §6의 "상태 모형(D-02)이 죽인다"는 제 주장은 부정확했다. D-02는 payload fsync가 journal 쓰기보다 앞서는 순서를 지킨 상태만 만든다. 그래서 journal은 있고 payload가 어긋난 상태가 생기지 않는다(§4 E-3).
- **O-2 N1 문구의 접근성:**
  - 설계 §5.2는 "H2 양식, 접근성 검토 대상"이라 했다. 구현·보고에 접근성 확인 기록이 없다. UI 실화면도 미검증이다(구현 보고 §7이 밝힘).
  - 판정 r10의 HEAVY 묶음(문구 정확 비교 모듈)과 별도로, 낭독·대비 확인을 UI 쪽 후속(예: UI-STATUS-WORDING)에 넣기를 권한다.
- **O-3 프로세스 장애 노출의 공개 기록:**
  - 사례 문서 "범위 밖"은 전원 장애 상한(트랙당 ≤ 100 ms)만 적는다.
  - 설계 §3.2 S3-1의 프로세스 장애 쪽 내용은 없다. 그 내용은 다음과 같다. "채택 전 = 큐 ≤ 1280 ms + 꺼낸 묶음 ≤ 100 ms/트랙. W1이 더 붙잡는 양은 지금이라면 큐가 차서 탈락했을 블록이라 전체 손실을 늘리지 않음."
  - 녹음 손실 기대를 시험·문서로 밝히는 제품 원칙에 맞추어, 사례 문서에 한 줄 더하기를 권한다. D-03이 "journal까지 OS 쓰기 끝난 블록 채택"을 보인다는 근거를 함께 적는다.

## 4. 설계 정정(작성자, 구현 쪽 문제 아님)

- **E-1:** 설계 §7.2가 순번 seam으로 적은 `test_stg_torn_01_recovery.py`·`test_process_crash.py`는 자식이 `ChunkWriter.append`를 **직접** 부른다(`64af9192` 판독: `writer.append(block(seq))`, `writer.append(block)`).
  - 소비자 상한(`WRITE_BATCH_MS`)과 무관하게 묶음 1이라 바꿀 필요가 없다.
  - 구현의 판단(변경 0)이 맞다. 설계 "고유 16파일"은 실제로 14 + 설계 뒤 생긴 2다.
- **E-2:** 설계의 "fsync +4 ms(CI급)"(T-03·N-02)는 fsync당인지 묶음당인지 모호했다.
  - 구현 T-03은 fsync마다 2 ms = 묶음당 4 ms(`test_t03_measured_loss_with_four_ms_per_batch`)다.
  - 측정만 하는 행이라 결과 판정에 영향이 없다. 경우의 수 §2.2 T-03 문구("fsync +4 ms")와 구현 보고 §4("+2 ms")는 같은 것을 다르게 적었다. 다음 고칠 때 "fsync마다 2 ms(묶음당 4 ms)"로 맞추기를 권한다.
- **E-3:** O-1. D-02가 해시 변이를 죽인다는 설계 문장은 순서 보존 모형에서는 성립하지 않는다. 그 변이는 기존 `test_storage.py`가 잡는다.

## 5. 운영

- **쓰기:** `build/def-writer-throughput/conformance-p8/report.md` 하나. 출력 경로는 판정 r9·r10의 "design conformance by p8"과 pB 정합(`conformance-pb/`) 모양을 따랐다.
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/def-writer-throughput/conformance-pb/report.md`

DEVIATES — S3 1(N-04 해제 단언이 F̂ > F_cap host에서도 기본 실행에 걸림, r5와 다름), 기록 5 — DEF-WRITER-THROUGHPUT 설계 정합 확인(rcy-claude-pb, root 배정 r377). 추록 r4(k_max 표)·r5(N-02 F̂ 주입)의 작성자로서 p9 구현(`impl/report.md` `46e9211fa82aba19`, 코드 검토 `impl/review-root-r1/report.md` `f44583b5eadd7b10` ACCEPTABLE S3 1)을 대조했다. 판독만 했다(실행 0). 제안 r3 쪽 정합은 p8이 본다. 자기 최종 승인 아님.

- N1 단계와 문턱(S1 k_max/2, S2 Û ≥ 0.8 2 s, S3 50 % 0.5 s, S4 1 s, 해제 2 s), 묶음 상한 100 ms, N-02·N-03 주입 크기, STRICT 분리는 설계와 맞다.
- 다른 곳은 하나다. **N-04의 기본 실행 단언 `fall is not None`(30 s 안 해제)이 모든 host에 걸린다.** r5는 F̂ > F_cap host에서 "같은 스냅숏 규칙"으로 보라고 했다.
  - 해제에는 주입 없는 정상 묶음 B(F̂) < 50 ms, 곧 F̂ < 24.5 ms가 필요하다.
  - CI 실측 F̂는 최대 19.0 ms(3.11+cov, 묶음 약 39 ms)라 여유가 1.29배뿐이다. r5가 N-02에서 없앤 것과 같은 고정 처리량 가정이다.

## 0. 입력

| 항목 | 값 |
|---|---|
| 설계 | 제안 r3 `proposal-r3.md` `6a176416`(p8, §5.2 N1), 추록 r4 `100b5bfa`(k_max 표·CI 실측), 추록 r5 `d9eb40da`(N-02·N-03·N-04) |
| 판정 | r4(k_max 100 ms), r8(N-02), r9(설계 완료, 정합 p8·pB), r10(구현 수락, RW-01 뒤 정합) |
| p9 r5 재확인 | `review-p9-r4/report.md` `e0b91168`(ACCEPTABLE, 기록 R-1~R-3) |
| 구현 | `impl/candidate/`: `src/recoryn/app/recording.py`(`_WriterLoad`·`_fit_batches`·`_batch_cap`·`_consume`), `capture/queue.py`(`get_many`), `storage/chunks.py`(`WRITE_BATCH_MS`), `app/status.py`(`writer_load_lines`), `tests/integration/test_writer_batch.py`, `tests/unit/test_writer_load.py`, `mutants/` |

## 1. 대조표

| 설계 항목 | 설계 | 구현 | 판단 |
|---|---|---|---|
| k_max(r4, 판정 r4) | 트랙당 100 ms, ms(frame) 정의 | `chunks.WRITE_BATCH_MS = 100`. `_batch_cap` = `WRITE_BATCH_MS × rate / 1000` frame. 상한은 take마다 다시 읽는다 | 맞음. 변이 MB10(블록 수로 해석) |
| 묶음 상한 100 ms(r3 §4, R-5) | writer별 frame 상한. packet 경계가 우선(초과는 packet 하나 이하). 전체 상한 Σ k_max | `get_many`: writer별 누적 frame + 다음 packet > 상한이면 take를 거기서 멈춘다(뒤 블록은 순서대로 큐에 남음). writer의 첫 packet은 상한을 넘어도 통째로 꺼낸다. `_consume`은 take마다 writer별로 쓴다 | 맞음. MB2·MB13 |
| N1 S1(주) | 2 s 창 묶음 길이(ms) 평균 ≥ k_max/2 | `_batch_ms`(창 안 기록의 frame/rate 평균) ≥ `_limit_ms()/2`. 문턱 50 ms를 상수가 아니라 `WRITE_BATCH_MS`에서 계산한다 | 맞음(기록 R-1) |
| N1 S2 | Û = λ̄·(F̂/k_b + v̂) ≥ 0.8이 2 s. 퇴화는 "해당 없음", 예외만 "모름" | `_fit_batches`(최소제곱, 표본 < 10 또는 n 분산 0이면 None = `not_applicable`), 예외는 `unknown`. λ̄ = 창 블록 수 / 2 s, k_b = 기록 평균. `_LOAD_UTILIZATION = 0.8`, 유지 2 s | 맞음 |
| N2 S3 | 큐 점유 ≥ 50 %가 0.5 s | `_LOAD_QUEUE_FRACTION = 0.5`, 유지 0.5 s. 값은 take 뒤 snapshot이다 | 맞음(기록 R-2) |
| S4 정체(R-1) | 진행 중 묶음 경과 ≥ 1 s | `_LOAD_STALL_S = 1.0`(`batch_since`) | 맞음 |
| 해제 | 넷 모두 2 s 아님 → 단계 0 | latch + `calm_since`, `_LOAD_CALM_S = 2.0`. 사건 앞에서 켜진 신호도 calm을 다시 시작한다(추록 3, WL-07·MW1) | 맞음 |
| 단계 | 단계 0 / 상승(한 단계) | level 0 / 1, 저장 실패·고장은 None(알림 없음) | 맞음 |
| 문구 | "저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다" | `status.writer_load_lines`: 같은 literal, level 1에서만 한 줄 | 맞음 |
| **N-02 F̂(r5 §2)** | 앞 1 s 주입 없이, 묶음 ≥ 100개, F̂ = median(t − n·v), v = 0.1 ms | `realtime(…, 1.0)` 뒤 `fixed_cost`: median(s − n × `PER_BLOCK_S`), `PER_BLOCK_S = 0.0001` 손 literal. 표본 수는 junit 속성으로만 남긴다 | 맞음(기록 R-3: "≥ 100개" 미강제) |
| **N-02 갈래** | F̂ ≤ F_cap 12.25 ms면 d = max(0, (F* − F̂)/2), F* = 9 ms. 아니면 d = 0, 규칙 일치 | `branch = "calm" if measured <= 0.01225 else "rule"`, `delay_s = max(0, (0.009 − F̂)/2)` 또는 0 | 맞음 |
| **N-02 관측·기대** | W1 안정 뒤 2 s 창 셋. calm은 단계 0, 창 평균 ≤ 30 ms, r1 식이면 알림(대조). rule은 m ≥ k_max/2 ↔ s | 6 s 동안 snapshot을 표본한다. 모든 실행에서 `consistent`(보이는 S1·S4 → level 1, 한 방향)이고, STRICT calm이면 level 0 전부, `max(batch_ms) ≤ 30.0`, r1 율 `busy ≥ 0.8`(r1 식 문턱 0.8, `proposal.md` §6) | 맞음. 규칙 일치를 한 방향으로 한 것은 p9 r4 R-1(단계가 네 신호의 합이고 latch 2 s라 역방향은 단언 불가)을 받은 것이다 |
| **N-03(r5)** | d = max(0, (75 ms − F̂)/2) → F ≈ 75 ms, B ≈ 153 ms > k_max. 2 s 안 상승 | `delay_s = max(0, (0.075 − F̂)/2)`. 기본은 30 s 안 상승, STRICT는 `rise ≤ 2.2` | 맞음 |
| **N-04(r5)** | 주입 제거 뒤 2 s 뒤 해제. **F̂ > F_cap host에서는 해제 뒤 창 평균이 문턱 아래인지를 같은 스냅숏 규칙으로 본다** | 기본 실행에서 **모든 host**에 `fall is not None`(30 s 안 level 0)과 `gap ≥ 2.0`을 단언한다. STRICT는 `fall ≤ 4.0`. F̂로 갈래를 나누지 않는다 | **다름(S3-1)** |
| STRICT 분리 | (설계 문서에는 없음. root의 FU-F4 규칙: 실시간 상한은 STRICT에서만, 구조 단언은 늘) | `RECORYN_WT_STRICT_TIMING=1`에서만 실시간 상한(T-04 탈락 0, N-01·N-02·N-06 level 0, N-02 ≤ 30 ms, N-03 rise ≤ 2.2·fall ≤ 4.0, N-07 rise ≤ 1.2). 기본 실행은 구조 단언(`consistent`, 묶음 > 1, `gap ≥ 2.0`, frame 수)과 junit 속성 | 맞음. N-04 `fall is not None`만 예외(S3-1) |
| 제품 상수 비-import(r5 §5) | k_max·v는 손 literal | `PER_BLOCK_S`, 50.1 ms·1.001 s 여유, 30.0, 0.01225, 0.009, 0.075가 literal이다. `WRITE_BATCH_MS`는 B 행에서 patch 대상으로만 쓰고 oracle 값으로 읽지 않는다. `test_writer_load`는 100을 명시 patch한다 | 맞음 |
| r1 대 r2 판별력 | 빠른 host N-02가 r1 식 변이를 죽인다(r5 §3) | 기본 실행의 N-02는 level 0을 단언하지 않는다(STRICT). 대신 MB11(r1 식)은 가짜 시계 단위 행 WL-11이 결정적으로 죽인다(`mutants/MB11.json` why) | 같은 결과를 더 결정적인 자리에서 얻는다. 수용 |

## 2. 발견

### S3-1 — N-04의 기본 단언이 host 처리량에 기댄다(r5 N-04 갈래 누락)

- **사실:**
  - `test_n03_n04_…`는 주입을 없앤 뒤 `realtime(…, 30.0, tick=…)`로 level 0을 기다린다.
  - 그리고 모든 실행에서 `assert rise is not None and fall is not None`과 `assert gap is not None and gap >= 2.0`을 단언한다.
  - F̂로 갈래를 나누지 않는다.
- **왜 문제인가:**
  - 주입을 없애면 F는 host 고유값 F̂로 돌아온다. 해제(S1 꺼짐)에는 정상 묶음 B(F̂) = 2 041 × F̂ < 50 ms, 곧 **F̂ < 24.5 ms**가 필요하다.
  - S2 Û = 200 × (F̂/10 + 0.1 ms)는 F̂ = 24.5 ms에서 0.51이라 문턱 0.8 밖이다. 그래서 가르는 것은 S1이다.
  - r4 CI 실측 F̂(블록당 c)은 3.11 13.7~15.3 ms, 3.11+cov 16.1~19.0 ms다. 최악 조건에서 B ≈ 39 ms로 문턱까지 **1.29배**다.
  - r4 §1의 runner 인스턴스 차이(원시 fsync 8.0 대 5.0 ms)를 보면, 더 느린 3.11+cov 인스턴스에서 B가 50 ms 근처를 오갈 수 있다. 그러면 30 s 안에 level 0이 안 나오거나 calm 2 s가 끊긴다.
  - r5가 N-02에서 없앤 것과 같은 "CI runner 처리량 고정 가정"이다. B(F) 모형은 이번 구현 측정으로도 맞았다: T-04 F = 30 ms에서 묶음 평균 6.2블록, 이론 6.1.
- **r5 원문:** N-04 "2초 뒤 해제(r3와 같음). 다만 F̂ > F_cap host에서는 해제 뒤 창 평균이 문턱 아래인지를 같은 스냅숏 규칙으로 본다".
- **고칠 것(제안):**
  - `measured > 0.01225`(F̂ > F_cap)면 제거 뒤 표본에 `all(consistent(load))`를 단언한다. `fall`·`gap`은 junit 속성으로만 남기고 `fall is not None`·`gap ≥ 2.0` 단언은 건너뛴다.
  - F̂ ≤ F_cap이면 지금 단언을 그대로 둔다. 이때 B(F̂) ≤ 25 ms라 해제가 보장된다.
  - N-03의 `rise is not None`은 그대로 둔다. F̂ < 75 ms인 모든 host에서 포화하기 때문이다.
  - 변이 영향: N-04가 죽이던 MW1(고요 시계)은 WL-07이 결정적으로 덮는다. 빠른 host의 기본 실행에서는 그대로다.

## 3. 기록(심각도 없음)

- **R-1(S1 평균 단위):** r3 §5.2는 "writer별 묶음 길이의 평균"이다. 구현은 서비스 하나의 `_WriterLoad`에 모든 writer의 묶음을 모아 평균낸다.
  - 모든 트랙이 같은 시간율(10 ms 블록)로 도착하므로 W1 정상 상태에서 writer별 평균과 같다.
  - 다만 chunk 끝에서 즉시 쓰는 작은 묶음이 섞여 평균을 조금 낮춘다. 포화 때 writer당 2 s에 약 20묶음 대 1개라 약 5 % 이하다.
  - 알림이 늦어지는 쪽이지만 S3·S4가 따로 있다. 설계 문장을 "모든 writer의 묶음 평균"으로 맞추거나 그대로 두는 것은 p8(r3 작성자) 판단이다.
- **R-2(N2 점유 시점):** `took()`은 take 뒤 큐 점유를 쓴다. take가 writer당 최대 k_max(2트랙 20블록 = 256의 7.8 %)를 빼므로, 꺼내기 전 점유보다 그만큼 늦게 켜진다. 설계에 시점이 정해져 있지 않으니 사례 문서에 적으면 좋다.
- **R-3(F̂ 표본 수):** r5 §2의 "최소 묶음 100개"를 강제하지 않는다. 1 s 고정이고 표본 수는 속성으로만 남는다.
  - 빠른 host는 W1이 따라가 약 200개라 문제없다.
  - 3.11+cov(F̂ ≈ 19 ms)는 묶음이 약 4블록이라 1 s에 약 50개다. median이라 견고하지만 문장과 다르다. 표본 < 100이면 0.5 s 더 재거나 문장을 "≥ 1 s"로 바꾸면 된다.
- **R-4(p9 r4 R-2 미채택):** "알림 뒤 탈락 0" 행(F ∈ (24.5, 49) ms)은 따로 두지 않았다. T-04(F = 30 ms, B ≈ 61 ms ≥ 50)가 같은 구간이지만 level 1을 단언하지 않는다.
  - STRICT T-04에 "level 1 표본 ≥ 1 그리고 탈락 0"을 더하면 N1의 본래 목적(손실 전에 알림)을 한 행에서 본다. 선택 사항이다.
- **R-5(p9 r4 R-3):** calm 갈래 여유(F_cap 12.25 ms, ≤ 30 ms)는 r5 값 그대로다. STRICT에서만 단언하므로 기본 실행의 흔들림과는 무관하다.

## 4. 운영

- **쓰기:** `build/def-writer-throughput/conformance-pb/report.md` 하나만 썼다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0
- 미추적 보류 4건은 그대로다.

## 검토: `build/def-writer-throughput/ci-measure/review-root-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 1

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·심각도는 반환 본문 그대로이고 서술은 요지만 옮겼다.

# DEF-WRITER-THROUGHPUT CI 측정 후보 검토(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `ci-measure/` report `366c5ee9`, 시험 `9b8d716c`, core.yml 교체본 `8c5cc60f`, publish-spec `c5505bfd`, 판정 r5 Q2.
- 맞음: 제품 변경 0(새 시험 하나 + core.yml 교체본, `merge: false`), 기본 skip(`RECORYN_MEASURE_WRITER != "1"`, main core.yml은 설정 안 함, coverage 영향 없음), 합성 입력·네트워크 0·사용자 자료 0(출력에 경로·사용자 이름 없음), proposal-r3 §1·§4 분해 대체로 충족.
- 로컬 확인(commit 5.13 GB, 한 프로세스): 변수 없음 5 skipped, 변수 켬 5 passed + `WRITER_MEASURE` 5줄, 블록당 SQL 0. 증거 `run.log` `439e3888`.

| ID | 심각도 | 요지 |
|---|---|---|
| RV-WT-01 | **S2** | 측정 workflow 이름이 main core.yml과 같은 "Recoryn offline validation"이고 `on: push:`에 branch 필터가 없어, 정상 workflow로 오인되거나 실수로 main에 병합되면 core 검사가 사라진 채 같은 이름이 초록으로 돈다. 요청: 이름 `Recoryn writer measurement (task branch only, never merge)`, `branches: ['task/def-writer-throughput-measure']`, 첫 단계 branch guard(`exit 1`) |
| RV-WT-02 | S3 | `fence_enter` 1.2 ms 중 `_append_check` 0.26 ms 밖의 약 0.9~1.0 ms(조상 경로 lstat, 경로 깊이 비례)를 F로 옮길 계수가 없다. 요청: `fence_calls_per_block`, `lstat_calls_per_block`·`lstat_ms` 추가 |

## 검토: `build/def-writer-throughput/ci-measure/review-root-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `skip.log` `d311f10a`, `run.log` `9823bfb6`다.

# DEF-WRITER-THROUGHPUT CI 측정 후보 r2 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `r2/` report `bb77852b`, core.yml `23ece096`, 모듈 `379db62e`, publish-spec `b433eb7c`(sha256.txt 7개 일치), 판정 r6.
- **RV-WT-01 닫힘:** 이름 `Recoryn writer measurement (task branch only, never merge)`, `on`은 `push.branches: ['task/def-writer-throughput-measure']`뿐(workflow_dispatch·pull_request·schedule·workflow_call·tags 0, tag push도 안 돎), 분기 `.github`에는 이 파일 하나, 첫 단계 guard가 checkout 앞에서 다른 ref면 `exit 1`, report와 spec이 셋을 적음.
- **RV-WT-02 닫힘:** 계수는 `threading.get_ident() == owner`일 때만(쓰는 thread), `Fence.__enter__`·`os.stat`(follow_symlinks=False)·`os.lstat` 감싸기는 함수 범위 monkeypatch라 teardown에서 되돌려짐, 3.11·3.13 모두 `Path.lstat` → `os.stat(follow_symlinks=False)`라 조상 루프(`_safe.py:123`)가 두 판에서 세어짐.
- **로컬(commit 5.82 GB, 한 프로세스):** 변수 없음 5 skipped, 변수 켬 5 passed + `WRITER_MEASURE` 5줄. 블록당 fence 3, lstat 111(경로 깊이 9, pB 161), lstat 0.62 ms, SQL 0. fence 진입 1.2 ms ≈ check 0.27 + lstat 0.62 + 나머지 0.33. 출력에 경로·사용자 이름 없음.

| ID | 심각도 | 요지 |
|---|---|---|
| RV2-WT-01 | S3 | guard 거부 문구 `"…ref=$env:GITHUB_REF: this …"`에서 PowerShell이 끝의 `:`까지 변수 이름으로 읽어 ref가 빈 값으로 찍힌다(5.1 재현). `exit 1` 판정은 맞다. `${env:GITHUB_REF}`로 고친다(root가 분기에 올릴 때 고쳐도 됨) |

- 관찰: 감싸기 자체 비용이 total·fence_enter에 조금 든다(무감싸기 값과 견줄 때 적어 둘 것). 3.12+ Windows의 `os.path.exists` 계열은 C 경로라 계수 밖이나 append hot path는 `Path.lstat`만 쓴다.

## 검토: `build/def-writer-throughput/impl/review-root-r1/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `wl.log` `819e44a0`, `wb.log` `536cab4d`, `wb-d03-pythonpath.log` `9698af69`다.

# DEF-WRITER-THROUGHPUT 구현(가벼운 부분) 비작성자 코드 검토 r1(D06, 작성 rcy-claude-p9, 최종 승인 아님)

- 대상 `impl/` report `46e9211f`, candidate.diff `344ed2b4`(21파일), sha256.txt 66개 OK, 경우의 수 `bf4eb030`, 추록 1~4, post-1, check.json `968e4d7e`. 설계 proposal r3(p8)·r4·r5(pB), 판정 r1~r9. 기준 사슬 맨 위 `64af9192`.
- **봉인 선행:** seal 15:54:01Z(sha 일치), 제품 편집 도구·후보 제품은 그 뒤. 추록 1~4·post-1 순서와 해시 일치(post-1은 "원인은 oracle, 제품 0").
- **제품(4파일):** `chunks.py`(`WRITE_BATCH_MS = 100`, `append` → `append_batch`, `_write_batch`: fence ① → payload 한 번 → sync → fence ② → journal 한 번 → sync → fence ③, 설계 §6 순서), `queue.py` `get_many`(writer별 frame 상한, 새 writer 첫 packet 예외, 순서 보존, cap은 lock 0), `recording.py` `_consume`(chunk 완성이면 즉시 쓰고 hand-off, EOF까지 모두 씀 — 정상·drain·stop·pause 수락 블록 손실 0; 실패 때 꺼냈지만 못 쓴 블록은 봉인 §1.1이 받아들인 노출), `_WriterLoad`(잎 lock, N1 S1~S4·해제 2 s 래치, MW1 수정 반영), `status.py`(level 1 고정 문구, id·경로 0). 새 lock은 잎 하나, lock 순서·thread 소유 불변.
- **적응 14파일:** 모두 필요(소비자가 `append_batch`만 불러 옛 seam이 우회됨), 블록마다 옛 hook을 불러 뜻 유지, check.json 단언 감사에서 수·순서 같음, seam 감사 기준 17곳 → 후보 0. 설계 목록의 `test_stg_torn_01_recovery`·`test_process_crash`는 자식이 `writer.append` 직접 호출이라 그대로가 맞음.
- **새 시험:** `test_writer_load` 13(가짜 시계, 2진 정확 값), `test_writer_batch` 54(Q·A·T·B·F·C·D·N·AU). 실시간 상한은 `RECORYN_WT_STRICT_TIMING`에서만, 기본 실행은 구조 단언(FU-F4 규칙).
- **변이:** MB1~MB14 + MW1 = 15, 봉인과 같음(실행 안 함). `tools/mutants.sh`는 새 두 모듈만 돌아 MB9의 적응 seam 죽일 행은 돌지 않음(T-01이 죽임).
- **겹침:** 제품 파일은 a-2a·CLOCK-STEP·TPOST와 0. `test_health_checkpoint_thread.py`는 WRITER·FU-F4·TPOST r2 3-way 충돌 0, `test_unfinished_recovery.py`·`test_append_fencing.py` 줄 겹침 없음. a-2b는 앞으로 `recording.py`를 바꿀 예정이라 그때 3-way 필요.
- **실행(64af9192 + 후보 LF, 출처 단언, commit 4.46~5.36 GB):** `test_writer_load` 13 passed, `test_writer_batch` 53 passed + 1 failed(D-03, RW-01), D-03 한 행 PYTHONPATH = tree src면 1 passed.

| ID | 심각도 | 요지 |
|---|---|---|
| RW-01 | S3 | D-03 자식이 `env=dict(os.environ)`으로 떠 부모 PYTHONPATH에 기댐 — editable 설치가 다른 tree를 가리키면 자식 출처 guard가 실패(이 검토의 exact-tree 실행에서 재현). 기존 자식 시험처럼 자식 env에 `PYTHONPATH = str(package.parent)` 명시. HEAVY 전에 고칠 것 |

- 관찰: N1 줄이 exact 문구 비교 시험(`test_seal_backpressure`, `test_track_health_ui` 등)에 끼어들 수 있음(HEAVY 영향 묶음이 정함), 실패 때 저장되는 블록 집합이 옛 판과 다를 수 있음(봉인 §1.1 범위).

## 검토: `build/def-writer-throughput/review-pb-r6/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — DEF-WRITER-THROUGHPUT r6 비작성자 델타 재확인(rcy-claude-pb, root 순서 r461, 판정 `decisions-r15.json` `b1a0dadb2c38391a`). 작성 rcy-claude-p9. 대상은 `impl/r6/report.md` `de12b6ce062166a6`, `candidate.diff` `b02a075897b5db22`. 자기 최종 승인 아님. 깨끗한 HEAVY A~F는 p9의 다음 슬롯 차례다.

# DEF-WRITER-THROUGHPUT r6 재확인

## 0. 판정 요지

- **재기준(`c95dab89` → `1c919eb`)이 충실하다.**
  - 겹친 두 파일을 base `c95dab89`, r5 후보, `1c919ebc`로 내가 직접 `git merge-file`했다. 결과가 r6 후보와 bytes가 같고 충돌은 0이다.
  - 제품 bytes(`src/`)는 r5와 같다. r5 → r6에서 바뀐 것은 시험 넷과 사례 문서뿐이다(`diff -rq`).
- **G04-F1 적응은 oracle을 바꾸지 않는다.**
  - 바뀐 것은 `written` 셈, `journaled(blocks)`, enospc 갈래에서 블록 0·1 뒤의 `wait_for`뿐이다. assert 문은 그대로다.
  - 기준 제품(`1c919eb`) + r6 시험 파일에서도 그 node가 통과한다. 적응이 기준 쪽에서 중립이다.
- **F-05·F-06 oracle 넓힘:** 게시 뒤 `write` 전부 0으로 넓혔다. 앞 판보다 강하다. 한계(F-05로는 MB8을 못 가름)는 사례 문서 r6 절이 밝힌다.
- **MB8 → F-07 사상이 맞다.** 근거는 판독과 실행 둘 다다(§1, §2).
- **동시 abort 계약 행의 근거(판정 r15의 질문):** 정당하다. 다만 사례 문서에 기준 근거 한 문장이 빠졌다(S3-1).

## 1. 판독

- **F-05가 MB8을 가르지 못하는 이유(P-R6-1):** `1c919ebc:src/recoryn/storage/_coordination.py` `write_fence`가 근거다.
  - `generation`이 주어지고 현재 세대와 같으면 빠른 길로 진입한다(`:280`).
  - 세대가 바뀌었으면 판정을 다시 하고, 삭제 의도가 있으면 진입 자체가 `StateConflict("Writer session has a deletion intent")`다(`:302-303`).
  - 그래서 F-05(의도 게시)에서는 fence ② 진입이 journal 쓰기를 막고, MB8이 지우는 안쪽 검사는 중복이다. p9 분석과 같다.
- **MB8이 바꾸는 것:** 후보 `chunks.py` `_write_batch`의 fence ② 안 `_check_media_continuation(generation)`이다.
  - 세대가 같을 때 남는 갈래는 `_closing`뿐이다(`_check_media_continuation`의 `elif self._closing`).
  - `abort()`는 `_operation_lock`을 기다리기 전에 `_writers_lock` 아래에서 `_closing = True`를 세운다. 그래서 묶음 도중의 abort는 진입을 통과한 fence ② 안쪽에서만 막힌다.
- **제품에 묶음 도중 동시 abort 경로가 없음(p9 주장 확인):** `1c919eb` + 후보의 ChunkWriter `abort()` 호출자는 셋이다.
  - consumer `_consume`의 finally: 자기 writer, 같은 스레드
  - seal 루프: `_hand_off` 뒤의 writer. consumer는 넘긴 writer에 더 쓰지 않는다
  - `library.py` finalize 경로: 같은 스레드
  - 그 밖의 `.abort()`(`app/media.py`, `storage/derived.py`, `ui/ai_bridge.py`)는 파생 production이고 ChunkWriter가 아니다.
- **그런데도 F-07이 정당한 이유:** 이 계약은 W1이 만든 것이 아니라 **기준에 이미 있다.**
  - `1c919ebc:src/recoryn/storage/chunks.py` `abort()`(`:670-675`)에 "Reject new work before waiting, without holding root or registry while waiting"이 있다. `_closing`을 lock 대기 전에 세운다.
  - 블록마다 append 경로도 journal 쓰기 직전에 같은 `_check_media_continuation(generation)`을 한다(`:483-485`).
  - W1은 이 안쪽 검사를 묶음마다 한 번으로 옮겼다. F-07은 그 옮김이 기준 계약을 지키는지 보는 계약 행이다. 제품 경로 행이 아니고, 지금 실패해도 사용자에게 보이는 결함은 아니다.

## 2. 실행(슬롯 밖 가벼운 실행, 한 번에 하나, 시작마다 커밋 여유 확인, 끝난 뒤 내 프로세스 0)

- **tree:** `git -c core.autocrlf=false archive 1c919ebc`(LF)
  - CAND = 그 위에 r6 후보 21파일
  - BASE = 제품은 그대로, r6의 `test_unfinished_recovery.py`만 얹음
  - MB8 = CAND + `mutants/MB8.json`(diff로 한 줄만 다름을 확인)

| 실행 | 시작 때 여유 | 결과 | p9 보고 |
|---|---|---|---|
| L1 CAND `test_writer_batch.py` 전체 | 6.72 GB | **56 passed**(77 s) | L5 같음 |
| L2 MB8 × F-07 | 6.79 GB | **1 failed**. 목표 단언 `assert [... ] == []`에서 `('write', 'blocks.jsonl', 2, 6123)` | L6 같음 |
| L3 MB8 × F-05 | 6.78 GB | 1 passed(생존) | L7 같음(P-R6-1) |
| L4 CAND G04-F1-enospc | 6.78 GB | 1 passed | L4 같음 |
| L5 **BASE** G04-F1-enospc(r6 시험 파일) | 6.63 GB | 1 passed | 새로 봄: 적응이 기준에서 중립 |

- 로그: `runs/l1~l5-*.log`(첫 줄에 커밋 여유와 tree)
- 각 단계 뒤 내 python 프로세스는 0이다(`ui-stale-warning/impl/r2/tools/run_single.py procs`).

## 3. 지적

| ID | 심각도 | 자리 | 요지 | 고침 |
|---|---|---|---|---|
| S3-1 | S3 | `docs/testing/writer-throughput-cases.md` "### r6" F-07 항목 | "지금 제품에서 묶음과 동시에 다른 스레드가 abort를 부르는 경로는 없다. F-07은 `ChunkWriter`의 동시 abort 계약을 본다"까지만 적었다. 그 계약이 어디서 왔는지(기준에 이미 있음)가 없어, 제품 경로가 없는 행을 왜 두는지가 문서만으로는 약하다 | 한 문장을 더한다: "이 계약은 기준에 이미 있다(`chunks.py` `abort()`의 '기다리기 전 `_closing`'과 블록마다 append의 journal 직전 안쪽 검사). W1이 그 검사를 묶음마다 한 번으로 옮겼으므로, F-07은 그 옮김이 기준 계약을 지키는지 본다. 지금 이 행이 실패해도 제품 경로로 드러나는 결함은 아니다." HEAVY 전 문서만, 코드 0 |

## 4. 관찰

- **O-1:** F-07은 한 번씩만 돌렸다(L1 안, L2). barrier는 consumer hook 안의 `wait_for(writer._closing)`이고, consumer가 `_operation_lock`을 쥔 채라 순서가 결정적이다. HEAVY A가 MB8 × F-07을 다시 본다.
- **O-2:** r6 보고 §3.2의 `write_all`·`sync` seam 전수는 다시 하지 않았다. G04-F1 하나가 `RecordingService` 경로의 순번 seam이라는 주장은 L4·L5와 맞는다.

## 5. 운영

- **쓰기:** `build/def-writer-throughput/review-pb-r6/`(이 보고, `runs/`)와 scratch뿐이다. scratch는 정리한다.
- **판독:** 경로 지정 읽기(`impl/r5`·`impl/r6`, 판정 r14·r15)와 `git --no-optional-locks`(`show`, `grep`, `rev-parse`)
- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, HEAVY·여러 모듈 실행, `build/` 재귀 검색

## 검토: `build/def-writer-throughput/impl/r7/review-pb/review-plan.md`

**WRITER r7·TRG r3 병합 재확인 계획(rcy-claude-pb, root 배정 r583, writer 판정 r17·r18, 실행 전 봉인).** 비작성자 판독이다. 자기 최종 승인 아님.

# WRITER r7·TRG r3 병합 재확인 계획

## 1. 입력(경로 지정 읽기)

- WRITER r7 `build/def-writer-throughput/impl/r7/`
  - `report.md` `82d6562e`
  - `merge-record.md`, `rebase-note.md`
  - `candidate/`(21파일)
  - r6 `candidate/`의 두 파일
- TRG r3 `build/test-residual-guard/impl/r3/`
  - `report.md` `a56ede88`
  - `rebase-note.md`
  - `candidate/`(5파일)
- 읽기 git(`--no-optional-locks`, `-c core.autocrlf=false`): `1c919eb`, `5ff8dd44`의 파일과 사슬 diff

## 2. 판독(작성자 도구를 쓰지 않는다)

| ID | 확인 |
|---|---|
| M1 | 입력 hash: base `1c919eb`, theirs `5ff8dd44`, ours r6, 병합본 r7의 hct·mci가 보고 값과 같다 |
| M2 | 3-way 다시 하기: `git merge-file -p`를 두 방향(ours·theirs 자리 바꿈)으로 돌려 stdout을 `scratch/`에 둔다. 두 결과와 r7 후보가 bytes로 같다 |
| M3 | 바뀐 줄 양방향 대조. 내 Python difflib 도구로 본다. (병합본 − theirs) = (ours − base), (병합본 − ours) = (theirs − base). 바뀐 줄 목록이 같아야 한다 |
| M4 | 의미 판독(R18 쪽을 아는 사람으로서): R18의 대기 예산 넓힘·stall 진단(`noted_join` seam, `tests/stall_diagnostics.py`)과 WRITER 적응(`append` → `append_batch` 블록 감싸기)이 같은 함수에서 서로를 바꾸지 않는가 |
| M4 접점 | WRITER 후보가 `RecordingService._join_workers`의 이름·서명·호출 자리를 유지하는가. `stall_diagnostics.py`가 읽는 `Library` 내부를 WRITER가 바꾸지 않는가(후보 파일 목록 대조) |
| M5 | `test_append_durability_crash.py`: WRITER r7 판과 TRG r3 판을 base `5ff8dd44`에 대해 3-way 병합한다(두 방향). 충돌 수와 결과를 보고, 두 변경이 같은 줄이나 같은 fixture를 건드리는지 의미 판독한다 |
| M5 판단 | "나중 게시 쪽이 병합" 계획이 맞는지 판단하고, 필요한 재실행을 제안한다 |

## 3. 실행(정확 LF tree 1회)

- **tree:** `git -c core.autocrlf=false archive 5ff8dd44` + WRITER r7 `candidate/` 21파일. 내 도구로 만들고 `scratch/`에 둔다. 줄끝은 Python 바이트 셈으로 확인한다.
- **실행:** `test_health_checkpoint_thread.py`, `test_management_commit_isolation.py`. 모듈마다 pytest 하나씩 차례로 돌린다(다중 모듈 묶음이 아님). 시작마다 commit 여유를 확인하고(L34), timeout은 1800 s다.
- **기대:** hct 53 passed, mci 27 passed(작성자 X1·X3과 같은 수). 다르면 고치기 전에 적는다.
- 끝나면 표지(`rcy-pb-wr7-`) 프로세스 수를 세고, basetemp와 `scratch/`를 지운다.

## 4. 산출

`build/def-writer-throughput/impl/r7/review-pb/`

- `review.md`(판정 표: 심각도 S0~S3)
- `runs/`(로그·junit)
- `tools/`
- `sha256.txt`

## 검토: `build/def-writer-throughput/impl/r7/review-pb/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

# WRITER r7·TRG r3 병합 재확인(rcy-claude-pb, root 배정 r583, writer 판정 r17·r18)

- **성격:** 비작성자 판독과 정확 LF tree 1회 실행이다. 최종 승인 아님.
- **계획:** `review-plan.md` `1924cf5f`. 2026-12-27T04:23:27Z에 봉인했고, 판독·실행은 그 뒤다.
- **입력:**
  - WRITER r7 `report.md` `82d6562e`, `merge-record.md`, `rebase-note.md`, `candidate/`(21파일), r6 `candidate/`
  - TRG r3 `report.md` `a56ede88`, `rebase-note.md`, `candidate/`(5파일)
  - 읽기 git: `1c919eb`, `5ff8dd44`
- **도구:** 작성자 도구를 쓰지 않았다. `tools/merge_check.py`(difflib + `git merge-file -p` stdout만)와 `tools/tree.py`(정확 LF tree)를 새로 썼다.

## 판정 표

| ID | 심각도 | 요지 |
|---|---|---|
| R-1 | S3 | `test_append_durability_crash.py`의 "나중 게시 쪽이 병합" 계획은 맞다. 병합은 충돌 0이고 결과가 한 가지로 정해진다. 다만 WRITER의 자식 스크립트 변경과 TRG의 guard·`faulthandler_exit_on_timeout` 설정은 아직 한 tree에서 함께 돈 적이 없다. **권고:** 나중 게시 쪽이 (가) 그때의 main에 대해 3-way를 다시 하고(main이 그대로면 결과 `fdd45d84`), (나) 이 모듈을 WRITER src와 TRG `conftest`·`pyproject` 위에서 한 번 돌린다 |

- 관찰 O-1(세지 않음)은 §3 M3에 적었다.

## 1. 기계 확인(M1~M3, `runs/merge-check.json`)

| 파일 | base `1c919eb` | theirs `5ff8dd44`(R18) | ours r6 | 병합 두 방향 종료 코드 | 두 방향 결과 | r7 후보 |
|---|---|---|---|---|---|---|
| hct | `f204c363` | `25510cf4` | `8bec2153` | 0 / 0 | 같음 `d2bc3be5` | `d2bc3be5`, **같음** |
| mci | `ed091204` | `62f1d0fc` | `3c41cde6` | 0 / 0 | 같음 `97a2d020` | `97a2d020`, **같음** |

- **M1:** 입력 hash가 작성자 `merge-record.md`와 모두 같다.
- **M2:** `merge-file -p`를 ours 먼저와 theirs 먼저 두 방향으로 했다. 둘 다 충돌 0이고 bytes가 같으며, r7 후보와도 같다.
- **M3 바뀐 줄 양방향(difflib n=0, 빈 줄 포함):** 두 파일 모두 참이다.
  - (병합본 − theirs) = (r6 − base)
  - (병합본 − r6) = (theirs − base)
- **관찰 O-1(결함 아님):**
  - 작성자 `merge-record.md`의 줄 수는 R18 쪽 hct 93·mci 43, WRITER 쪽 mci 14다.
  - git·GNU `diff -U0`로 세면 95·45·15다. 차이는 빈 `+` 줄이다. 작성자의 대조 파일이 빈 줄을 빼고 담았다(`ours-minus-base.test_management_commit_isolation.txt` 14줄과 내 15줄의 차이는 빈 `+` 한 줄).
  - 같은 작성자의 `rebase-note.md`는 95·45라고 적었다.
  - 내 대조는 빈 줄을 넣고도 같으므로 병합 결론은 바뀌지 않는다. 기록 수치만 방법을 밝히면 된다.

## 2. 의미 판독(M4, R18 쪽을 아는 검토자로서)

| 지점 | 판독 |
|---|---|
| 함께 바뀐 함수 | hct에서는 두 함수(`test_a_consumer_failure_keeps_the_control_force_checkpoint`, `test_a_writer_error_ends_the_health_thread_before_another_attempt`)를 둘 다 바꿨다. R18은 대기 예산만 바꿨다(`stop(timeout=30)` → `DRAIN_BUDGET`, `joiner.join(15)` → `join(DRAIN_BUDGET)`, docstring 한 줄). WRITER는 append seam만 바꿨다(`ChunkWriter.append` → `append_batch` 블록마다 감싸기, 보류 block 10의 `release.wait(30)` 유지). 같은 줄이 없고 서로의 뜻을 바꾸지 않는다. mci에서 함께 바뀐 함수는 0이다(WRITER는 `watch_append`만, R18은 다른 7곳) |
| R18 seam `noted_join` | `RecordingService._join_workers`를 감싼다. WRITER r7 `recording.py`의 `_join_workers`(`:1576`)는 main(`:1365`)과 본문이 글자까지 같다. 호출 두 곳(`stop` 경로 `_join_workers(timeout)`, 잠금 유지 경로 `_join_workers(None)`)도 앞뒤 맥락이 같다. 그래서 seam이 그대로 걸리고, WRITER_ACK_PENDING 메모도 그대로 붙는다 |
| `tests/stall_diagnostics.py`(R18) | thread 역할 `recoryn-{writer,health,sealer}-`와 `Library._job_authorities`·`_publication_waits`를 읽는다. WRITER r7은 세 역할 이름을 그대로 쓴다(`recording.py` `:1026`·`:1030`·`:1081`). `status.py`·`queue.py`·`chunks.py`에 새 thread 이름은 0이고, WRITER 파일은 그 `Library` 내부를 읽지 않는다. `library.py`는 WRITER 후보 밖이다 |

## 3. 공동 파일 `test_append_durability_crash.py`(M5)

| 항목 | 값 |
|---|---|
| base `5ff8dd44` | `ce2c8d21` |
| WRITER r7 | `2310fc6c`(바뀐 줄 12) |
| TRG r3 | `36dd6442`(바뀐 줄 2, r2와 같은 bytes) |
| 병합 두 방향 | 종료 코드 0 / 0, 결과 같음 `fdd45d84`, 바뀐 줄 양방향 참 |

- **WRITER가 바꾼 곳:** 80~93행. 자식 스크립트의 `ChunkWriter.append` 감싸기를 `append_batch` + 블록마다 `append_one`으로 바꿨다. 한 기록 단위 journal 쓰기를 유지한다.
- **TRG가 바꾼 곳:** 278행 주석 한 줄이다(faulthandler 600 → "per-test 1200 s, exit"). 코드 변경은 0이다.
- **판단:** 두 변경은 떨어져 있고 의미가 겹치지 않는다. TRG가 실제로 바꾼 것(pyproject의 `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`, conftest guard)은 이 모듈 실행 전체에 걸린다. 그래서 R-1의 (나) 한 번 실행을 권한다. TRG `rebase-note.md` §1 관찰(WRITER 12, TRG 2, 충돌 0)과 같은 결과다.

## 4. 정확 LF tree 1회(계획 §3)

- **tree:** `git -c core.autocrlf=false archive 5ff8dd44` + r7 후보 21파일(덧붙인 파일 CR 0, 병합 두 파일 hash 단언, `runs/tree-lf.txt`)

| 모듈 | 시작(UTC) | RAM / commit 여유 | 결과 |
|---|---|---|---|
| `test_health_checkpoint_thread.py` | 04:25:49 | 19.76 / 10.24 GB | **53 passed**(313.75 s) |
| `test_management_commit_isolation.py` | 04:31:12 | 19.83 / 10.04 GB | **27 passed**(67.89 s) |

- 수가 작성자 X1(53)·X3(27)과 같다.
- 한 번에 pytest 하나였고, 각각 timeout 1800 s였다.
- **잔류:** 두 실행은 r585 알림 전 단일 모듈 실행이라 `heavy_procs.py run` 래퍼 밖에서 돌았다.
  - 끝난 뒤 `heavy_procs.py check --owner pB --also-regex 'rcy-pb-'` = **0**(`runs/heavy-procs-check.txt`)
  - job 증거가 아니라 명령줄 규칙 확인이다.

## 5. 운영

- **읽기:** 경로 지정만이다. 읽기 git은 `--no-optional-locks`이고, `merge-file -p`는 stdout만 쓴다.
- **쓰기:** 이 폴더뿐이다. 임시 판독 사본·tree·basetemp는 `scratch/`에 두었고 끝에 지웠다.
- **0인 것:** Git 쓰기, 자동 메모리 쓰기, 하위 에이전트, `build/` 재귀 검색

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/report.md`

# DEF-WRITER-THROUGHPUT 구현 보고(가벼운 부분) — rcy-claude-p9

- **배정:** root r364(판정 r9). 설계 정합은 p8·pB, 코드 검토는 root 하위 검토자가 맡는다.
- **기준:** 사슬 맨 위 `64af9192`
- **판정 제안: REVIEW_READY(가벼운 부분).** 다음은 HEAVY 슬롯 차례(지금 pA → pB → p9)에 TEST-RESIDUAL-GUARD 묶음과 함께 돈다(§6):
  - 변이 15
  - 적응 파일 모듈 전체
  - 영향 모듈 묶음
  - STRICT 실시간 행
  - 남은 CRLF 선택 8
  - 전체 suite
- 자기 최종 승인은 하지 않는다.

## 1. 봉인 사슬(코드보다 먼저)

| 파일 | sha256(앞 16) | 시각(UTC) | 내용 |
| --- | --- | --- | --- |
| `case-space.md` | `bf4eb030622463b0` | 2026-12-25 15:54:01 | 코드 변경 전. 제품 규칙·행·변이·적응 계획 |
| `case-space-addendum-1.md` | `4a5599dec3527e8d` | 15:57:39 | 제품 코드 뒤·시험 전. 이름(`_prepare_block`)과 구현 세부 |
| `case-space-addendum-2.md` | `31fd74579e172ce1` | 16:03:26 | seam 본문 판독 뒤. 파일별 적응 확정, 바뀌지 않는 둘 |
| `case-space-addendum-3.md` | `352ffc4487020f8a` | 16:09:35 | `test_writer_load` 첫 실행 전. **실행 전 손 검토로 찾은 제품 수정 1**(§3)과 WL 값 |
| `case-space-addendum-4.md` | `9141c495206b2147` | 16:22:48 | `test_writer_batch` 첫 실행 전. 행 구체값과 바로잡음(T-01 탈락 43 → 44 등) |
| `case-space-post-1.md` | `7dc2770e8de299a9` | wb1 뒤·고치기 전 | 실패 7의 원인은 모두 시험 oracle이고, 제품 변경은 0 |

- 봉인 표지는 각 `*-seal.txt`에 있다.
- `golden-base.txt` `eef7fc9ca3bd31fe`는 기준 블록마다 쓰기의 sha256이다(후보도 같음).

## 2. 후보(21파일, `candidate.diff` `344ed2b4dd7a732e`, +2237/−117, 기준 archive 왕복 적용 일치)

| 파일 | sha256(앞 16) | 변경 |
| --- | --- | --- |
| `src/recoryn/storage/chunks.py` | `6de9e1966e9f1768` | `WRITE_BATCH_MS = 100`. `append` → `append_batch((block,))` |
| | | `append_batch`: 블록마다 `_prepare_block`(지금과 같은 검증·레코드). `_write_batch`(fence ① → payload 1쓰기 → fsync → fence ② → journal 1쓰기 → fsync → fence ③). 검증 실패면 앞부분을 쓰고 예외 |
| `src/recoryn/capture/queue.py` | `bf89360918909ff3` | `get_many(cap, timeout)`: FIFO 앞부분, writer별 frame 상한, packet 통째, 첫 packet은 상한을 넘어도 꺼냄 |
| `src/recoryn/app/recording.py` | `eac92b392429bf44` | `_consume`: 꺼냄을 writer별로 쌓고, chunk 끝이면 즉시 쓰고 hand-off(큐 순서), 나머지는 처음 나온 순서. `_batch_cap`, `_append_staged` |
| | | N1 `_WriterLoad`(S1~S4, 해제 2 s, 사건 갱신·순수 읽기, 고장은 None)와 `_fit_batches`. `health_snapshot()["writer_load"]` |
| `src/recoryn/app/status.py` | `25166a03d3112eda` | `writer_load_lines`(단계 1이면 고정 literal 한 줄). `track_health_lines`가 H2 줄 뒤에 붙인다 |
| `tests/unit/test_writer_load.py`(새) | `2925a9909b1faaff` | WL-01~11, 13 node |
| `tests/integration/test_writer_batch.py`(새) | `7092f1f386e2938c` | A·Q·T·B·F·C·D·N·AU, 54 node |
| `docs/testing/writer-throughput-cases.md`(새) | `f4a980778eab5eaa` | 경우의 수·oracle·변이·범위 밖 |
| 적응 14파일 | `check.json` 참조 | 아래 |

**적응 14파일:**
- `test_recording_control`, `test_app_service`, `test_append_durability_crash`(자식만), `test_append_fencing`(`_append` → `_write_batch`), `test_health_checkpoint_thread`, `test_health_crash`(자식), `test_management_commit_isolation`, `test_packet_split`, `test_seal_mutex`, `test_unfinished_recovery`(자식), `test_library_db_lanes`, UI 셋
- 공통 형태: `append_batch`를 감싸 블록마다 옛 hook과 `real(self, (block,))`를 부른다.

## 3. 설계와 다른 점

1. **이름:** 설계 §7.1의 `_prepare`는 이미 봉인 준비 메서드다(`_seal`이 쓰고, `test_seal_backpressure`가 교체하며, lane 지도에도 있다). 그래서 **`_prepare_block`**으로 했다. 소비자 쪽은 `_append_staged`다.
2. **제품 수정(실행 전 손 검토, 추록 3):** `_WriterLoad._event`가 사건 앞에서 켜진 신호를 보면 `calm_since`도 지운다.
   - S2~S4는 사건 사이 시간만으로 켜지므로, 이것이 없으면 "켜지기 전 고요"가 해제 시계가 된다.
   - **예:** 정체 0~1.25 s의 해제가 3.25 s가 아니라 2.0 s가 된다.
   - WL-07과 변이 MW1이 고정한다.
3. **seam 범위:** 설계 §7.2 목록에 없던 둘을 더했다.
   - `test_health_checkpoint_thread`(R1)의 두 함수
   - `test_operation_busy_ui` `Counted`(커밋 2b8275a)
   - 목록에 있던 `test_stg_torn_01_recovery`·`test_process_crash`는 자식이 `writer.append`를 직접 부른다(묶음 1). 묶음 경로를 지나지 않아 **바꾸지 않았다.**
4. **N1 S2의 λ̄와 k_b:**
   - λ̄ = 창 안 쓰인 블록 수/2 s
   - k_b = 기록마다 (k_max frame/블록당 frame)의 평균
   - 퇴화(표본 < 10, n 분산 0)는 "not_applicable", 계산 예외만 "unknown"이다.
5. **`WRITE_BATCH_MS = 0`:** 봉인 규칙대로 "writer마다 첫 packet"이다. 1트랙은 지금과 같다. 2트랙 이상은 한 번에 트랙 수만큼 꺼낸다(추록 2 §4).

## 4. 실행(후보 exact tree: `git archive 64af9192` + overlay, import 출처 단언, `-W error::ResourceWarning`, offscreen)

| 실행 | 범위 | LF | CRLF |
| --- | --- | --- | --- |
| `smoke-dur` | 기존 `test_append_durability`(직접 writer) | 52 passed | — |
| `wl1-lf` / `wl-crlf` | `test_writer_load` | 13 passed | 13 passed |
| `wb1-lf` | `test_writer_batch` 첫 실행 | 7 failed / 47 passed → 사후 관찰 1 | — |
| `wb2-lf` / `wb-crlf` | `test_writer_batch` | 54 passed(75 s) | 54 passed(76 s) |
| `ad-*-lf` | 적응 함수 14선택(234 node) | 모두 통과 | 6선택 통과 |

**`ad-*-lf` 선택별 node 수:** rc 7, as 14, adc G17-C-001~014, af G17-D 60, hct 2, hc 36, mci 14, ps GS06-G 8, sm 13, ur 1, dbl L21 1, g11b 25, x1 16, ob 23

**CRLF(`ad-*-crlf`):**
- 통과한 6선택: rc 7, as 14, adc 14, af 60, hct 2, mci 14
- 나머지 8(hc·ps·sm·ur·dbl·g11b·x1·ob)은 실행기의 L34 가드가 시작을 거절했다(커밋 여유 2.37~2.82 GB, r374). 슬롯 차례로 미룬다.
- mci는 가드가 3 GB 이상을 잰 순간에 시작했다(36 s).

**측정(junit 속성, `wb2-lf`, 이 host F̂ ≈ 2.3 ms; STRICT 아님 — 상한은 단언하지 않았지만 모두 STRICT 경계 안):**
- **T-04:** F = 30 ms 주입에서 탈락 0, 묶음 평균 6.2블록(이론 B(30 ms) = 61 ms ≈ 6.1)
- **T-03:** fsync +2 ms에서 탈락 0, 묶음 평균 1.52
- **N-02(calm 분기):** 창 평균 최대 21.6 ms(≤ 30), 단계 1 표본 0, r1 busy 0.954(옛 규칙이면 알렸음)
- **N-03/04:** 상승 1.91 s(≤ 2.2), 해제 2.86 s(≤ 4), 고요 간격 2.59 s(≥ 2)
- **N-07:** 상승 1.02 s(≤ 1.2), 해제 2.01 s

**정적(`check.json` `968e4d7e5e1545e0`):**
- ruff check·format: 후보 21파일
- mypy strict: `src/recoryn` 91파일, 문제 0
- 단언 감사: 적응 14파일 모두 기준 단언이 같은 순서·같은 수(자식 스크립트 문자열 포함)
- seam 감사: 후보의 AU 감사 함수가 기준 14파일 전부(17곳)를 잡고, 후보에서는 0
- CR 0

## 5. 변이(15, 정확히 한 번 일치 확인, 아직 안 돌림)

`mutants/*.json`(`tools/make_mutants.py`):

| 변이 | 내용 |
| --- | --- |
| MB1 | 묶음 끔 |
| MB2 | 회전 넘는 묶음 |
| MB3 | journal 쓰기·fsync를 payload fsync 앞에 |
| MB4 | payload fsync 빼기 |
| MB5 | 실패 삼킴 |
| MB6 | writer 역순 |
| MB7 | 알림 예외 전파 |
| MB8 | fence ② 빼기 |
| MB9 | 옛 append |
| MB10 | k_max를 블록 수로 |
| MB11 | r1 식 |
| MB12 | 최댓값 |
| MB13 | packet 쪼갬 |
| MB14 | 검증 실패 앞부분 버림 |
| MW1 | 고요 시계 재설정 빼기 |

- **실행:** `tools/mutants.sh`가 변이마다 새 두 모듈 전체를 직렬로 돌린다(실행 전마다 L34 확인).

## 6. 슬롯 차례에 할 일(이 순서, 한 번에 pytest 하나)

1. **변이 15**(`tools/mutants.sh`, 약 20분)
2. **적응 14파일 모듈 전체 LF**(`light_adapted.sh`의 선택을 풀어서)
   - 특히 `test_seal_backpressure`(H2, 문구 줄·문자열 수집)와 `test_track_health_ui` 등 `track_health_lines`를 실제 snapshot으로 쓰는 모듈을 영향 묶음에 넣는다
   - `test_stg_torn_01_recovery`·`test_process_crash`·기존 큐 단위 시험도 넣는다
3. **남은 CRLF 선택 8**
4. **STRICT 실시간 행:** `--env RECORYN_WT_STRICT_TIMING=1`로 `test_writer_batch`의 T-04·N-01~N-07
5. **전체 suite 탐침:** TEST-RESIDUAL-GUARD 묶음과 함께
6. 끝나면 root에 heavy 종료를 알린다

## 7. 남은 위험·미검증

- **전체 suite를 아직 돌리지 않았다.** 소비자 경로가 바뀌었으므로, 적응하지 않은 녹음 시험(데스크톱·UI·H2)의 동작 차이는 아직 모른다.
  - **예상 차이:** 소비자가 한 번에 여러 블록을 꺼내므로 seam이 멈춘 동안의 큐 점유가 낮아질 수 있다.
  - **새 알림 줄:** 실제 snapshot 문구를 정확히 비교하는 시험에서, 지연 주입으로 S3/S4가 켜지면 N1 줄이 더 나올 수 있다.
- **STRICT 실시간 상한:** 이번 기본 실행의 측정값은 경계 안이지만, STRICT 단언 실행은 아직이다.
- **실제 전원 장애:** D-02 모형과 D-03 프로세스 kill이 보인 것은 "journal fsync까지 끝난 블록 채택·검증된 앞부분"까지다. 전원 장애의 묶음 상한(트랙당 ≤ 100 ms 손실 가능)은 실장비 항목이다.
- **N1 문구의 UI 표시:** `track_health_lines`를 통한 경로로만 확인했다. UI 실화면은 미검증이다.

## 8. 도구·산출

**도구(`tools/`):**
- `run.py`: exact-tree 실행기. BASE 64af9192, `--edit`, `--env`, L34 가드
- `build_candidate.sh`, `edit_chunks.py`, `edit_product.py`: 기준 → 후보 재생성. 출력이 지금 후보와 같다
- `adapt_tests.py`
- `golden.py`
- `make_mutants.py`, `mutants.sh`
- `light_adapted.sh`
- `check.py`
- `make_diff.py`

**산출:**
- `base/`: 기준 사본 4
- `candidate/`
- `runs/`
- `sha256.txt`

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/report-r2.md`

# DEF-WRITER-THROUGHPUT 구현 r2 보고(RW-01 고침과 HEAVY 계획 보강) — rcy-claude-p9

- **배정:** root 판정 r376(`decisions-r10.json`)
- **입력:** 코드 검토 `review-root-r1/report.md` `f44583b5eadd7b10`(ACCEPTABLE S3 1)
- **판정 제안:** REVIEW_READY. RW-01만 고쳤고, 재확인은 같은 검토자가 한다. 자기 최종 승인은 하지 않는다.
- **다음:** 설계 정합(p8 r3, pB r4·r5), HEAVY 묶음(내 슬롯 차례)

## 1. RW-01 고침(사후 관찰 2를 고치기 전에 기록)

- **`case-space-post-2.md` `79b773a5211e0680`:**
  - D-03 자식이 `env=dict(os.environ)`로 부모 PYTHONPATH에 기댔다.
  - 내 실행기는 늘 PYTHONPATH를 tree로 두어 숨겨졌다.
  - 실행기에 `--plain`(PYTHONPATH 없음, pytest `pythonpath` 설정만)을 더해 재현했다: `runs/d03-plain-before` 1 failed. 자식이 저장소 `src`의 recoryn을 보았다.
- **고침:** `tests/integration/test_writer_batch.py` `3cbaa2beb7c22890`(r1 `7092f1f386e2938c`). 다른 자식 시험(`test_process_crash`)처럼 자식 env에 다음을 넣었다. 출처 guard는 그대로다.
  - `PYTHONPATH = str(package.parent)`(부모가 import한 tree의 `src`)
  - `PYTHONDONTWRITEBYTECODE = "1"`, `PYTHONNOUSERSITE = "1"`
- **r1 대비 바뀐 것:** 이 한 곳뿐이다. `candidate-r1.diff` `344ed2b4…` 대 `candidate.diff` `d018f81222e61057`(+2241/−117, 기준 archive 왕복 일치)의 차이는 D-03 env 7줄이다.

| 실행(단일 모듈, 시작 commit 5.1 GB 이상) | 결과 |
| --- | --- |
| `d03-plain-before`(고치기 전, `--plain`) | 1 failed(재현) |
| `d03-plain-after`(`--plain`) | 1 passed |
| `d03-after`(일반) | 1 passed |
| `wb3-plain-lf`(`test_writer_batch` 전체, `--plain`) | **54 passed**(75 s) |

- **정적:** ruff check·format 통과. `check.json` `7da7f1c30a86067f`를 다시 만들었다: 단언 보존, 기준 seam 14파일, 후보 seam 0, CR 0.

## 2. HEAVY 묶음 계획 보강(판정 r10)

`tools/heavy.sh`(슬롯 차례에만, 한 번에 pytest 하나, 시작마다 L34 가드)의 순서는 다음과 같다.

| 단계 | 내용 |
| --- | --- |
| A | 변이 15 × 새 두 모듈(`mutants.sh`) |
| B | **MB9를 적응 seam 14선택에 돌린다**(`adapted_selections.txt`, `--edit MB9`) |
| | 예상: MB9(소비자가 `append` 호출)는 `append` → `append_batch((block,))`라 블록마다 감싼 seam이 그대로 본다. 그래서 적응 선택은 통과하고, 죽이는 것은 T-01·T-02일 것이다. 결과는 그대로 적는다 |
| C | 영향 모듈 전체 LF(25모듈) |
| | 적응 14 |
| | 새 N1 줄이 끼어들 수 있는 exact 문구 모듈: `test_seal_backpressure`, `test_track_health`, `test_track_health_ui`(`test_unfinished_recovery`·`test_x1`은 적응 14에 있음) |
| | 바뀌지 않는 writer·큐·장애 모듈: `test_stg_torn_01_recovery`, `test_process_crash`, `test_append_durability`, `test_append_durability_model`, `test_queue_model`, `test_capture`, `test_gsp06b_single_block_entry`, unit `test_packet_split` |
| D | r374 때 L34 가드가 거절한 CRLF 8선택 |
| E | STRICT 실시간 행(`RECORYN_WT_STRICT_TIMING=1`, `test_writer_batch`) |
| F | 전체 suite LF(TEST-RESIDUAL-GUARD 묶음 뒤 같은 차례) |

## 3. 산출 해시

| 파일 | sha256(앞 16) |
| --- | --- |
| `case-space-post-2.md` | `79b773a5211e0680` |
| `candidate.diff`(r2) | `d018f81222e61057` |
| `candidate-r1.diff`(r1 보존) | `344ed2b4dd7a732e` |
| `check.json` | `7da7f1c30a86067f` |
| `tools/run.py`(`--plain` 추가) | `sha256.txt` |
| `tools/heavy.sh` | `sha256.txt` |
| `tools/adapted_selections.txt` | `sha256.txt` |

- 다른 후보 20파일은 r1(`report.md` `46e9211f` §2)과 같은 bytes다.
- r1 보고 `report.md`는 바꾸지 않았다.

## 4. 운영

- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리, 변이·여러 모듈 실행
- **실행:** 모두 단일 모듈, 한 번에 하나, 시작마다 commit ≥ 3 GB

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r2/report.md`

# DEF-WRITER-THROUGHPUT 구현 r2 보고(N-04 갈래) — rcy-claude-p9

- **배정:** root r380, 판정 `decisions-r11.json`
- **입력:** pB 설계 정합 `conformance-pb/report.md` `13297d7ba3aff544`(DEVIATES S3 1)
- **판정 제안:** REVIEW_READY. 재확인은 pB가 한다. 자기 최종 승인은 하지 않는다.
- **HEAVY 묶음:** 이 r2 bytes로 슬롯 차례에 돈다(`r2/tools/heavy.sh`).

## 1. 봉인(코드보다 먼저)

| 파일 | sha256(앞 16) | 시각(UTC) |
| --- | --- | --- |
| `r2/case-space-addendum-5.md` | `aea961e7e7ba05b5` | 2026-12-25T17:00:04Z |

- 시험 편집 전에 봉인했다. 표지는 `case-space-addendum-5-seal.txt`다.
- 앞선 봉인 사슬(`case-space.md` `bf4eb030`, 추록 1~4, 사후 관찰 1·2)은 그대로다.

## 2. 바뀐 것(N-03/N-04 한 행, 제품 0)

- **기준:** `r2/candidate/`는 `impl/candidate/`(r1 + RW-01)의 복사본이다. 다른 곳은 `tests/integration/test_writer_batch.py` 하나뿐이다.
  - 파일: `3cbaa2beb7c22890` → `56f141c655f3481c`
  - 델타: `delta-from-impl.diff` `39472d5f170f4e77`
- **갈래:** `branch = "calm" if F̂ <= 0.01225 else "rule"`. N-02와 같은 측정과 F_cap(r5)을 쓰고, 속성으로 남긴다.

| 단언 | r1 | r2 |
| --- | --- | --- |
| 스냅숏 규칙(모든 host, 기본) | 없음 | 주입부터 끝까지 모든 표본 `consistent`(보이는 S1·S4 ⇒ 단계 1) |
| N-03 상승 30 s 안(기본) | 있음 | 그대로. F ≈ 75 ms면 F̂ < 75 ms인 host에서 포화한다 |
| **N-04 해제 30 s 안** | 기본, 모든 host | **STRICT이고 calm 갈래에서만** `fall is not None and fall ≤ 4.0` |
| | | rule 갈래는 STRICT에서도 해제를 요구하지 않는다(r5) |
| 해제 논리 하한 `gap ≥ 2.0` | 늘(`gap is not None` 요구) | `gap`이 정의될 때만. 논리로 보장되는 하한이라 기본에 둔다 |
| STRICT 상승 ≤ 2.2 s | 있음 | 그대로 |

- **pB 제안과 다른 점 하나:** pB는 F̂ ≤ F_cap host에서 기본 실행의 해제 단언을 남기자고 했다. 판정 r11은 "30 s 안 해제 단언은 STRICT_TIMING으로"이므로 판정을 따랐다. 기본 실행의 calm 갈래는 해제를 기다려 속성으로 기록하고, 논리 하한만 단언한다.

## 3. 실행(단일 모듈, 한 번에 하나, 시작 commit 4.42 GB 이상, L34 가드)

| 실행 | 결과 | N-03/N-04 속성 |
| --- | --- | --- |
| `wb-r2-lf` | 54 passed(74.5 s) | calm, F̂ 2.161 ms, 상승 1.90 s, 해제 2.84 s, 고요 간격 2.58 s |
| `wb-r2-crlf` | 54 passed(74.3 s) | calm, F̂ 2.295 ms, 1.92 s / 2.87 s / 2.57 s |
| `n0304-r2-plain`(PYTHONPATH 없음) | 1 passed | calm, F̂ 2.182 ms, 1.91 s / 2.92 s / 2.64 s |

- 이 host는 calm 갈래다. **rule 갈래(F̂ > 12.25 ms)는 이 PC에서 실행되지 않았다.** 그 갈래의 단언(스냅숏 규칙, `gap`이 있으면 하한)은 calm 갈래의 부분집합이다.
- **정적:**
  - ruff check·format 통과
  - `check.json` `6c7f72e860c7d873`: 단언 보존, 기준 seam 14파일, 후보 seam 0, CR 0
  - 변이 15개는 r2 후보에서도 정확히 한 번 일치한다(제품 bytes 같음)
- **diff:** `candidate.diff` `1f28ec9ca6368769`(21파일, +2248/−117, 기준 `64af9192` archive 왕복 적용 일치)

## 4. HEAVY(슬롯 차례, r2 bytes)

- **도구:** `r2/tools/`(`run.py`, `heavy.sh`, `mutants.sh`, `light_adapted.sh`, `adapted_selections.txt`, `check.py`, `make_diff.py`)는 `impl/tools/`의 복사본이다. 경로만 `impl/r2`로 바꿨다. 변이 JSON은 `r2/mutants/`다.
- **순서:** `heavy.sh` A~F(판정 r10 내용 포함)
  - A: 변이 15
  - B: MB9 × 적응 seam 14선택
  - C: 영향 25모듈 전체(exact 문구 모듈 포함)
  - D: 남은 CRLF 8선택
  - E: STRICT
  - F: 전체 suite

## 5. 남은 것

- **pB 기록 R-1~R-5:** 심각도가 없고 판정 r11의 고칠 항목이 아니다. R-3(F̂ 표본 수 ≥ 100 미강제)은 그대로다. 표본 수는 속성으로 남는다.
- **rule 갈래 실행:** 느린 host(CI 3.11+cov, F̂ ≈ 19 ms)에서 처음 실행된다.

## 6. 운영

- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리, 변이·여러 모듈 실행
- **쓰기:** `build/def-writer-throughput/impl/r2/`뿐

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r3/report.md`

# DEF-WRITER-THROUGHPUT 구현 r3 보고(설계 X2 fence 지연·정정 추록) — rcy-claude-p9

- **배정:** root r385, 판정 `decisions-r12.json`
- **입력:** p8 설계 정합 `conformance-p8/report.md` `5417fe331387baae`(DEVIATES S3 2)
- **판정 제안:** REVIEW_READY
- **재확인:** pB가 r2·r3 델타를 함께 본다.
  - r2: `r2/report.md` `50d877dca9ef6323`, `r2/delta-from-impl.diff` `39472d5f`
  - r3: 이 보고, `delta-from-r2.diff`
- **HEAVY 묶음:** r3 bytes로 슬롯 차례에 돈다.
- 자기 최종 승인은 하지 않는다.

## 1. 봉인(코드·문서보다 먼저)

| 파일 | sha256(앞 16) | 시각(UTC) |
| --- | --- | --- |
| `r3/case-space-addendum-6.md` | `e45aac76369bf16f` | 2026-12-25T17:12:53Z |

- 시험·문서·변이 편집 전에 봉인했다. 표지는 `case-space-addendum-6-seal.txt`다.
- **기준 bytes:** `r3/candidate/`는 `r2/candidate/`의 복사본이다. 제품 코드는 바꾸지 않았다.

## 2. 바뀐 것(`delta-from-r2.diff` `25a72a2b94b113fb`)

| 파일 | r2 → r3 | 변경 |
| --- | --- | --- |
| `tests/integration/test_writer_batch.py` | `56f141c6` → `265d70ce0ec023ad` | `IOHooks`가 `chunks.write_fence`를 감싼다: 묶음별 진입 수 `fences`, fence 안 지연 `fence_delay_s`. 쓰기·sync 사건과 따로 두어 D-01·D-02 모형은 그대로다 |
| | | **D-01:** 묶음마다 fence 진입 = 3 |
| | | **새 행 B-07(설계 X2 "fence 지연", 설계 이름 B-04):** 2트랙 실시간 4 s, 진입마다 3 ms |
| | | 기본: 모든 묶음의 fence 3, 묶음 > 1, 저장 = 수락. STRICT: 탈락 0 |
| `docs/testing/writer-throughput-cases.md` | `f4a98077` → `faf0de4df049ca8e` | 끝에 "추록(구현 r2·r3, 판정 r11·r12)" 절. 앞 본문은 그대로다(아래 표) |
| `mutants/MB15.json`(새) | `76f459c1d4cf75e5` | 묶음의 둘째 블록부터 블록마다 fence에 한 번 더 들어간다(I/O 순서·bytes 같음). 죽일 행: D-01·B-07 |
| | | 변이 16, 모두 r3 후보에서 정확히 한 번 일치 |

**문서 추록 절의 내용:**

| 출처 | 내용 |
| --- | --- |
| r2 | N-03/N-04 갈래(판정 r11) |
| r3 | D-01 fence 수·B-07·MB15 |
| 판정 r12 (2) | §7.2 #11·#12 대체 수용(A-01·A-02·D-01·D-02가 맡음) |
| p8 E-1 | 바뀌지 않는 순번 seam 둘. 적응 14 = 설계 영향 seam 12 + 설계 뒤에 생긴 2 |
| p8 E-2 | T-03은 fsync마다 2 ms = 묶음당 4 ms |
| p8 E-3 | 해시 꼬리 변이는 D-02가 아니라 기존 `test_storage.py`가 잡는다 |
| p8 O-3 | 프로세스 장애 노출 한 줄 |

- 정정 셋에 더해 r2 갈래와 O-3을 함께 적은 것은 문서 본문이 r1 그대로였기 때문이다. 판정 r12의 범위를 넓히는 내용은 아니다.

## 3. 실행(단일 모듈, 한 번에 하나, 시작 commit 4.58 GB, L34 가드)

| 실행 | 결과 | 측정(속성) |
| --- | --- | --- |
| `wb-r3-lf` | **55 passed**(83.5 s) | B-07: 탈락 0, 묶음 평균 2.65(최대 7). N-03/04: calm, F̂ 2.34 ms, 상승 1.91 s, 해제 2.92 s |
| `wb-r3-crlf` | **55 passed**(83.5 s) | B-07: 탈락 0, 평균 2.67. N-03/04: calm, 1.91 s / 2.91 s |
| `d01b07-r3-plain`(PYTHONPATH 없음) | 2 passed | B-07: 탈락 0, 평균 2.63 |

- B-07의 묶음 평균은 모형 B(F ≈ 9 + 2.3 ms) ≈ 2.3블록과 맞는다. 잠 해상도만큼 조금 크다.
- **정적:**
  - ruff check·format 통과
  - `check.json` `b6673206b036daf0`: 단언 보존, 기준 seam 14파일, 후보 seam 0, CR 0
  - `candidate.diff` `323d97cd734375a4`(21파일, +2332/−117, 기준 `64af9192` archive 왕복 적용 일치)

## 4. HEAVY(슬롯 차례, r3 bytes)

`r3/tools/heavy.sh` A~F를 돈다(경로 `impl/r3`, 변이 목록에 MB15).

| 단계 | 내용 |
| --- | --- |
| A | 변이 16 × 새 두 모듈 |
| B | MB9 × 적응 seam 14선택 |
| C | 영향 25모듈 전체(exact 문구 모듈 포함) |
| D | CRLF 8선택 |
| E | STRICT(B-07 탈락 0 포함) |
| F | 전체 suite |

## 5. 남은 것

- **p8 관찰:**
  - O-1: 변이 공백 아님, 문서 E-3으로 반영
  - O-2: N1 문구 접근성·실화면 → UI 후속 권고, 이 단위 범위 밖
- **pB 기록 R-1~R-5:** 심각도 없음, 그대로다.
- **rule 갈래(N-02·N-04):** 이 PC(calm)에서 실행되지 않았다.

## 6. 운영

- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리, 변이·여러 모듈 실행
- **쓰기:** `build/def-writer-throughput/impl/r3/`뿐

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r4/rebase-note.md`

# DEF-WRITER-THROUGHPUT r4 — r3를 사슬 맨 위 `f2c5057e`로 다시 얹기(실행 전 봉인) — rcy-claude-p9

- **배정:** root 슬롯 r403("UI-STATUS-WORDING 3c9440a4가 status.py를 바꿨으니 그 위로 다시 맞춘 뒤 묶음")
- **내용:** r3의 뜻·행·변이는 그대로다. 새 기준 `f2c5057e`(사슬: `64af919` → `15ccbc2` → `1269917` → `13d92aa` → `3c9440a` → `f9f99cf` → `f2c5057`) 위로 옮겼을 뿐이다.

## 1. 겹친 파일(3-way, `git merge-file`, 충돌 0)

| 파일 | 사슬에서 바꾼 commit | 결과 |
| --- | --- | --- |
| `src/recoryn/app/status.py` | `3c9440a`(UI-STATUS-WORDING) | `f2c5057e` 판 + WRITER의 `writer_load_lines` 정의와 `track_health_lines`의 한 줄 |
| `tests/integration/test_health_checkpoint_thread.py` | `13d92aa`(FU-F4)·`f2c5057`(FU-F6A) | `f2c5057e` 판 + WRITER 적응 두 함수 |
| `tests/integration/test_unfinished_recovery.py` | `15ccbc2`(CLOCK-STEP) | `f2c5057e` 판 + WRITER 자식 스크립트 적응 |

- **확인:** 세 파일 모두 "`f2c5057e` 대비 바뀐 줄 집합" = "r3의 `64af9192` 대비 바뀐 줄 집합"이다(정렬한 변경 줄 md5 같음). ruff check·format 통과
- **나머지 후보 파일:** 사슬이 바꾸지 않았다. `chunks.py`·`queue.py`·`recording.py`, 적응 11파일, 새 시험 2, 사례 문서는 r3 bytes 그대로다.
- **변이 16:** r4 후보에서도 정확히 한 번 일치한다(제품 대상 파일 bytes 같음).

## 2. 도구(`r4/tools/`, r3 복사)

- **바꾼 것:** 경로 `impl/r4`, 기준 `f2c5057e`(`run.py`·`check.py`·`make_diff.py`)
- **`heavy.sh` C 목록:** UI-STATUS-WORDING의 문구 모듈 `tests/ui/test_ui_status_wording_ui.py`를 더했다(26모듈). 새 N1 줄과 겹칠 수 있는 문구 시험이다.
- **golden(A-01):** 기준 per-block writer의 digest다. `chunks.py`가 사슬에서 바뀌지 않았으므로 그대로다.

## 3. HEAVY 묶음(이 bytes로, 슬롯 r403)

| 단계 | 내용 |
| --- | --- |
| A | 변이 16 × 새 두 모듈 |
| B | MB9 × 적응 seam 14선택 |
| C | 영향 26모듈 전체 LF |
| D | CRLF 8선택 |
| E | STRICT `test_writer_batch` |
| F | 전체 suite LF |

- 회차마다 L34 가드가 돌고, 변이는 n = 1이다.

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r5/rebase-note.md`

# DEF-WRITER-THROUGHPUT r5 — r4를 사슬 맨 위 `c95dab89`로 다시 얹기(실행 전 봉인) — rcy-claude-p9

- **배정:** root 판정 r418, `decisions-r13.json` `31f30fcd31389acf`(p8 확인 `review-p8-r4/report.md` `6ca9bfe3f0a85a77`, ACCEPTABLE S3 2)
- **내용:** r4(= r3)의 뜻·행·변이는 그대로다. 새 기준 `c95dab891e1719fa1a756f595a9a862891f2c7a6`(사슬: … → `f2c5057` → `c205955` FU1 → `f73b4a8` a-2a → `f8a73fd` TPOST → `c95dab8` GF-14) 위로 옮겼다. 그래서 HEAVY 묶음은 공개 tree(TPOST 행, FU1 시계 행, a-2a·GF-14 `library.py`)에서 돈다(S3-1).

## 1. 겹친 파일(3-way, `git merge-file`, ours = r4 후보, base = `f2c5057e`, theirs = `c95dab89`, 충돌 0)

| 파일 | 사슬에서 바꾼 commit | 결과 sha256(앞 16) |
| --- | --- | --- |
| `tests/integration/test_health_checkpoint_thread.py` | `f8a73fd`(TPOST, +247 −4) | `18cbcf9475afee3b` |
| `tests/integration/test_append_fencing.py` | `f8a73fd`(TPOST, +6 −2) | `2565bda131be12c9` |

- **겹침 범위:** 후보 21파일 ∩ `git diff --name-only f2c5057e c95dab89` = 위 둘뿐이다. 도구가 단언해서 확인했다.
- **바뀐 줄 대조:** 두 파일 모두 다음 셋이 성립한다.
  - "`c95dab89` 대비 r5 바뀐 줄" = "`f2c5057e` 대비 r4 바뀐 줄"이다. 집합과 순서가 같다(32줄 / 10줄).
  - "r4 → r5 바뀐 줄" = "`f2c5057e` → `c95dab89` 바뀐 줄"이다. 사슬의 바뀜이 빠짐없이 들어갔다.
  - ruff check·format 통과
- **나머지 19파일:** r4 bytes 그대로다(`chunks.py`·`queue.py`·`recording.py`·`status.py`, 적응 12, 새 시험 2, 사례 문서). 사슬은 이 파일들을 바꾸지 않았다.
- **변이 16:** r4 변이 JSON과 bytes가 같다. r5 후보에서 모두 정확히 한 번 일치한다(MB2는 편집 둘 각 1).
- **관찰:** p8 표 §2는 `test_append_fencing.py`의 사슬 commit을 `f73b4a8a`(a-2a)로 적었다. `git log f2c5057e..c95dab89 -- <파일>`로 보면 두 파일 모두 `f8a73fd`(TPOST)다. 병합 결과(충돌 0)와 뜻은 같다.

## 2. 정적(이 bytes)

| 항목 | 값 |
| --- | --- |
| `candidate.diff` | `8fb2b92d86166e9a`, 21파일 +2332/−117(r4와 같은 수), `c95dab89` archive 왕복 적용 일치 |
| `check.json` | `09c535e0d56c923d`: 적응 14파일 단언 순서 보존 true, seam 기준 14 → 후보 0, CR 0 |
| mypy | `c95dab89` + 후보 tree `src` 94파일 문제 0 |

- **check.py 실행 방법:** 후보 tree를 `PYTHONPATH=<tree>/src;<tree>`로 주고 `python -P`로 돈다(스크립트 폴더가 `sys.path[0]`가 되지 않게).

## 3. 도구(`r5/tools/`, r4 복사)

- **바꾼 것:** 경로 `impl/r5`, 기준 `c95dab89`(`run.py`·`check.py`·`make_diff.py`·`heavy.sh`·`mutants.sh`·`light_adapted.sh`)
- **`heavy.sh` C 목록 26 → 32모듈:**
  - S3-2(판정 r13): `tests/ui/test_pause_retry_ui.py`, `tests/ui/test_capture_start_ui.py`, `tests/integration/test_desktop_stop_retry.py`, `tests/integration/test_desktop_pause_retry.py`
    - 판정의 "test_desktop_stop"은 p8 보고 §3이 적은 `test_desktop_stop_retry.py`로 읽었다. `tests/integration/test_desktop_stop.py`는 없다.
  - p8 S3-1이 병합 tree 재실행 목록에 적은 사슬 맨 위 행 둘: `tests/unit/test_health_post_commit_record.py`(TPOST), `tests/integration/test_history_clock_step.py`(FU1, `ChunkWriter` 직접 사용)
  - 병합 두 파일 모듈은 이미 C 목록에 있다.
- **golden(A-01):** 기준 per-block writer의 digest다. `chunks.py`가 사슬에서 바뀌지 않았으므로 그대로다.

## 4. HEAVY 묶음(이 bytes로, 슬롯 r403/r418)

| 단계 | 내용 |
| --- | --- |
| A | 변이 16 × 새 두 모듈 |
| B | MB9 × 적응 seam 14선택 |
| C | 영향 32모듈 전체 LF |
| D | CRLF 8선택 |
| E | STRICT `test_writer_batch` |
| F | 전체 suite LF(`c95dab89` + 후보) |

- 회차마다 L34 가드가 돌고, 변이는 n = 1이다. 단계 사이에 pytest는 늘 하나다.
- a-2b1과의 `recording.py` 인접 편집은 공개 순서(WRITER 먼저, a-2b1이 다시 얹음)로 처리한다. 이 묶음은 a-2b1을 담지 않는다.

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r5/report.md`

# DEF-WRITER-THROUGHPUT r5 HEAVY 묶음 보고(사슬 맨 위 `c95dab89`, 슬롯 r403·r418) — rcy-claude-p9

- **배정:** root r403(HEAVY 슬롯), r418(판정 `decisions-r13.json` `31f30fcd31389acf`: S3-1 `c95dab89` 위 r5, S3-2 C 목록 + 데스크톱 넷)
- **작성자 보고:** 묶음은 끝까지 돌았다. 열린 S3 2(P-R5-1 MB8 생존, P-R5-2 G04-F1 적응 누락)다. 둘 다 시험 쪽이고 제품 bytes 문제는 보지 못했다. 고침은 root 결정을 기다린다. 자기 최종 승인이 아니다.
- **실행 bytes:** `c95dab89` + `r5/candidate/` 21파일(`candidate.diff` `8fb2b92d86166e9a`). 묶음 중 bytes 변경은 0이다.

## 0. 먼저 알릴 것: 동시 pytest(L34 위반, 사후 3 P-R5-4)

- 내가 멈췄다고 여긴 TRG r1 변이 루프가 살아서, 이 묶음 A~F(04:43–06:57)와 G04-F1 반복(06:57–06:59) 내내 전체 suite를 하나 더 돌렸다.
- **판단:**
  - 통과(B·C·D·E·F)는 더 나쁜 조건에서 얻은 것이다.
  - 변이 죽임 15는 모두 봉인 표의 "죽일 행"이 실패한 것이다(MB10은 B-04, MB14는 A-02 하나만 실패).
  - G04-F1은 같은 조건에서 기준 3/3 통과, 후보 10/10 실패다.
  - STRICT 값은 부하 아래 측정이다.
- **깨끗한 재실행은 root가 정한다.** 사후 1·2를 고친 r6의 다음 HEAVY 차례에 A~F를 다시 도는 것을 제안한다.

## 1. 재기준과 봉인(실행 전)

| 파일 | sha256(앞 16) | 내용 |
| --- | --- | --- |
| `rebase-note.md` / `-seal.txt` | `640025c25d8c8181`(19:32:22Z) | 겹친 두 파일 3-way 충돌 0, 바뀐 줄 r4와 같음, 나머지 19파일 r4 bytes, 변이 16 한 번씩 |
| | | 정적: `check.json` `09c535e0d56c923d`, mypy 94파일 0 |
| | | C 목록 32모듈 |
| `post-1.md` / `-seal.txt` | `37d252dcd8a94001`(20:08:31Z) | 단계 A 뒤: P-R5-1 MB8 |
| `post-2.md` / `-seal.txt` | `e35a35f41a4e9364`(20:47:07Z) | 단계 C 뒤: P-R5-2 G04-F1, P-R5-3 이름표 겹침 |
| `post-3.md` / `-seal.txt` | `cbc1d08bd4925504`(22:04:10Z) | P-R5-4: 묶음 전체가 TRG r1 루프(전체 suite)와 동시에 돌았다(L34 위반) |

## 2. HEAVY 결과(`runs/heavy.txt`, `runs/mutants.txt`)

- 직렬로 돌았고 pytest는 늘 하나였다.
- 시작마다 L34 가드를 두었다. 시작 자원 최솟값은 RAM 13.57 GB, commit 6.08 GB였고 hold는 0이었다.
- F 중에는 commit 여유가 3.45 GB까지 줄었다(06:54 확인, 이 suite pytest commit 1.9 GB + TRG r1 suite 동시).

| 단계 | 내용 | 결과 |
| --- | --- | --- |
| A | 변이 16 × 새 두 모듈(68 node) | **죽임 15 / 생존 1(MB8)**. MB1 21·MB2 2·MB3 3·MB4 5·MB5 4·MB6 8·MB7 2·MB9 21·MB10 1·MB11 5·MB12 6·MB13 2·MB14 1·MB15 2·MW1 2 실패 |
| B | MB9 × 적응 seam 14선택 | **14/14 통과.** `report-r2.md` §B 예상과 같다(`append` → `append_batch((block,))`라 블록 seam이 그대로 본다. MB9는 A에서 T-01·T-02 등 21개로 죽음) |
| C | 영향 32모듈 전체 LF | **31 통과, 1 실패:** `test_unfinished_recovery` 1 failed / 62 passed(G04-F1) |
| | | 데스크톱 넷(S3-2): `test_pause_retry_ui` 8, `test_capture_start_ui` 493, `test_desktop_stop_retry` 40, `test_desktop_pause_retry` 24, 모두 통과 |
| | | 사슬 맨 위(S3-1): `test_health_checkpoint_thread` 53(TPOST 행 포함), `test_append_fencing` 185, `test_health_post_commit_record` 8, `test_history_clock_step` 18(FU1), 모두 통과 |
| D | CRLF 8선택 | **8/8** |
| E | STRICT `test_writer_batch` | **55/55**(아래 §3) |
| F | 전체 suite LF | **1 failed, 33,667 passed**(64분). 실패는 C와 같은 G04-F1 하나다 |

- **G04-F1 반복(단일 node, 직렬):** 기준 `c95dab89` **3/3 통과**, 후보 **10/10 실패**(모두 `DID NOT RAISE RecordingError`). 시각 flake가 아니라 늘 재현된다. 세 `submit`이 consumer에서 늘 묶여 5번째 `write_all`이 오지 않는다(`runs/g04f1-repeats.txt`).

## 3. STRICT 측정(junit 속성, `runs/wb-strict-lf`)

| 행 | 값 |
| --- | --- |
| T-03 | 수락 1600, 탈락 0, 묶음 1044, 평균 1.53, 최대 4 |
| T-04 | f̂ 2.346 ms, 지연 13.827 ms, 탈락 0, 평균 6.21 |
| B-07 | 탈락 0, 평균 2.65, 최대 8 |
| N-01 | level 1 표본 0 |
| N-02 | calm, 묶음 ms 최대 21.7, level 1 표본 0 |
| N-03/04 | calm 갈래, 오름 1.918 s(≤ 2.2), 내림 2.916 s(≤ 4.0), 간격 2.628 s |
| N-07 | 오름 1.024 s, 내림 2.006 s |

## 4. 열린 것(root 결정)

| ID | 내용 | 제안 |
| --- | --- | --- |
| **S3 P-R5-1** | MB8(fence ② 검사 빼기)이 생존한다 | F-05 oracle이 게시 뒤 payload 쓰기만 보고, fence ③이 같은 실패를 내서 가리지 못한다 |
| | | F행 `if published:` 단언을 "게시 뒤 `write` 사건 0"(payload·journal)으로 넓힌다. 사례 문서 §5·추록 4의 F-05·F-06 문장도 맞춘다 |
| | | 뒤 확인: 새 모듈 LF, MB8 × 새 두 모듈 |
| **S3 P-R5-2** | `test_unfinished_recovery.py` G04-F1-enospc는 `write_all` 호출 순번 seam이다(`calls == 5` = 셋째 블록 payload). WRITER에서 늘 실패한다. 적응 감사 AU가 `append` 교체 seam만 보아 놓쳤다 | enospc 분기에서 블록마다 `submit` → 확인 대기 → 다음 `submit`. 그러면 묶음이 [b0], [b1], [b2]가 되어 뜻과 oracle(복구 2블록)이 그대로다 |
| | | AU에 "`RecordingService` 경로의 `write_all`·`sync` 순번 seam"을 더할지 정한다 |
| | | `write_all`·`sync` 교체 전수에서 이 경로의 미적응은 이것 하나다(`post-2.md` 표) |
| | | 뒤 확인: 이 모듈 LF·CRLF, 전체 suite(다음 HEAVY 차례) |
| 관찰 P-R5-3 | C 목록의 integration·unit `test_packet_split`이 이름표가 같아 run 폴더가 겹쳤다(결과 줄은 둘 다 남음) | 다음 도구 판에서 이름표에 상위 폴더를 붙인다 |

- **a-2b1:** `recording.py` 인접 편집은 판정대로 공개 순서(WRITER 먼저)다. 이 묶음은 a-2b1을 담지 않았다.

## 5. 운영

- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기, 묶음 중 bytes 변경
- **동시 pytest:** 0이 아니다(§0, 사후 3). 내 운영 결함이다.
- **쓰기:** `build/def-writer-throughput/impl/r5/` 안에만 썼다.
- **도구:** `tools/`는 r4 복사본이다. 경로·기준을 바꾸고 `heavy.sh` C 목록을 32모듈로 늘렸다. `check.py`는 `PYTHONPATH=<tree>/src;<tree>`와 `python -P`로 돈다.

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r6/rebase-note.md`

# DEF-WRITER-THROUGHPUT r6 — 재기준(`1c919eb`)과 시험 추록 7(코드 전 봉인) — rcy-claude-p9

- **배정:** root 판정 r452, `decisions-r14.json` `bca4635d52b69479`
  - r5 HEAVY는 동시 실행(P-R5-4) 때문에 최종 근거가 아니다.
  - r6에서 할 일: G04-F1 적응, MB8 해결, 단계마다 자기 잔류 루프 확인
  - 깨끗한 A~F는 다음 HEAVY 슬롯 차례에 돈다.
- **입력:** `r5/post-1.md` `37d252dc`(MB8), `r5/post-2.md` `e35a35f4`(G04-F1·이름표), `r5/post-3.md` `cbc1d08b`(동시 실행)
- **제품 bytes:** r5와 같다(`chunks.py`·`queue.py`·`recording.py`·`status.py`). r6은 시험·문서·도구만 바꾼다.

## 1. 재기준(기계적 단계, 이 메모 전에 함)

- **새 기준:** 사슬 맨 위 `1c919eb`다(`f8a73fd` → `b3178bf` CI-SHARDS → `c049ba0` DEF-CI-FLAKE-R17 → `1c919eb` GF-14 r3). `c95dab8`은 `1c919eb`로 대체됐다.
- **겹침:** 후보 21파일 ∩ `git diff --name-only c95dab89 1c919eb`는 다음 둘이다. 도구가 단언했다.

| 파일 | 사슬 변경 | 3-way 결과 sha256(앞 16) |
| --- | --- | --- |
| `tests/integration/test_append_fencing.py` | `c049ba0`: `await_condition` 상한 5 → 15 s | `45f531790361aff2` |
| `tests/integration/test_health_checkpoint_thread.py` | `c049ba0`: `CommitSeam.pauses`, R1-L5 판정 근거 | `8bec215360225f9c` |

- **병합:** ours = r5, base = `c95dab89`, theirs = `1c919eb`, 충돌 0이다.
- **바뀐 줄 대조:** 두 파일 모두 "`1c919eb` 대비 r6"과 "`c95dab89` 대비 r5"가 같다(10줄 / 32줄, 집합·순서). 사슬 쪽 바뀐 줄도 빠짐없이 들어갔다.
- **나머지:** 나머지 19파일은 r5 bytes 그대로다. ruff 통과, 변이 16 모두 한 번씩 일치한다.
- **사슬의 `pyproject.toml`**(coverage paths)은 WRITER 후보 파일이 아니다. 겹치지 않는다.

## 2. 시험 추록 7(이 봉인 뒤 코드)

### 2.1 G04-F1 적응(P-R5-2, `tests/integration/test_unfinished_recovery.py` `_storage_failure`)

- **seam 종류:** `RecordingService` 경로의 `write_all` 호출 순번이다. 적응 감사 AU(`append` 교체)는 이 종류를 보지 않는다.
  - `c95dab89` 전수에서 미적응은 이 하나였다(`r5/post-2.md` 표).
  - `1c919eb`에서 `git grep`으로 같은 전수를 다시 하고 보고에 적는다.
- **바꿈(enospc 분기만):**
  - 감싼 `write_all`이 원래 쓰기가 돌아온 뒤 `written`을 하나 늘린다.
  - 블록 0·1은 `submit` 뒤 `wait_for(lambda: written >= 2 * (index + 1))`로 그 블록의 journal 쓰기가 끝나기를 기다린 뒤 다음 블록을 넣는다. 블록 2는 그대로 넣는다.
  - 그러면 꺼냄은 [b0], [b1], [b2]이고, 호출 5는 기준(블록마다 append)과 W1 모두에서 b2 payload다.
- **그대로인 것:** 뜻과 oracle(`stop()` → `RecordingError`, INTERRUPTED, 복구 2블록)은 같다.
  - 다른 분기(seal_failed·health_failed·commit_denied)의 동작은 같다.
  - assert 문은 더하지도 빼지도 않는다(`check.py` 단언 감사).
- **기대:**
  - 후보 LF에서 모듈 전체 63 passed
  - G04-F1 단일 node 반복 5/5 통과
  - HEAVY B(MB9 = 블록마다 append)와 D(CRLF)에서도 통과. `adapted_selections`의 `ur` 선택에 `G04-F1-enospc`를 더한다.

### 2.2 MB8 해결(P-R5-1, `tests/integration/test_writer_batch.py` F행)

- **바꿈:** `if published:` 단언이 게시 뒤 **payload·journal 모든 `write` 사건 0**을 본다.
  - 앞: `e[:2] == ("write", "audio.pcm")`
  - 뒤: `e[0] == "write"`
- **근거:**
  - fence ②(`_check_media_continuation`, journal 쓰기 전)가 막는 것은 의도 게시 뒤의 journal 쓰기다.
  - 제품(r5와 같음)은 F-05에서 ②로 멈춰 쓰기가 0이고, F-06에서 ①로 멈춰 0이다.
  - MB8은 게시 뒤 journal을 써서 F-05가 실패한다.
- **기대:**
  - 후보에서 `test_writer_batch` 55 passed
  - MB8 × F-05 단일 node는 실패(죽임)
  - 봉인 표의 MB8 → F-05 사상은 이제 성립한다.
- **문서:** `docs/testing/writer-throughput-cases.md` 끝 추록에 "### r6(판정 r14)" 절을 더한다.
  - F-05·F-06 oracle(게시 뒤 쓰기 0)
  - G04-F1 적응(seam 종류와 기다림)
  - MB8 사상 성립
  - 앞 본문은 그대로 둔다.

## 3. 도구(`r6/tools/`)

- **`own_procs.py`(새):** 내 잔류 프로세스를 센다.
  - 대상 1: 명령줄에 `rcy-p9-`나 `build/def-writer-throughput/impl/r*/tools/run.py`·`build/test-residual-guard/impl/*/tools/run.py`가 든 python
  - 대상 2: `heavy_mutants.sh`·`survivors.sh`·`mutants.sh`를 돌리는 bash
  - 하나라도 있으면 목록을 찍고 1로 끝난다.
- **`heavy.sh`:** 단계 A~F마다 시작 전에 `own_procs.py`를 부른다. 0이 아니면 `HEAVY-STOPPED <단계>`를 적고 멈춘다(결정 r14 L34 알림).
- **C 이름표:** `full-<상위 폴더>-<모듈>`로 한다(P-R5-3).
- **가벼운 실행:** 슬롯 밖에서는 한 번에 하나다. 시작 전에 `own_procs.py` 0과 commit ≥ 3 GB를 확인한다.

## 4. 실행 계획

| 언제 | 실행 |
| --- | --- |
| 지금(가벼움, 단일 모듈·node) | L1 `test_unfinished_recovery.py` 후보 LF |
| | L2 `test_writer_batch.py` 후보 LF |
| | L3 MB8 × `test_f_a_failure_inside_a_batch[F-05]` 1회 |
| | L4 G04-F1 node 후보 LF 5회 |
| 다음 HEAVY 슬롯(root 알림) | 깨끗한 A~F(`heavy.sh`, 단계마다 `own_procs` 0 확인) |

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r6/report.md`

# DEF-WRITER-THROUGHPUT r6 보고(G04-F1 적응·MB8 해결·잔류 점검, 기준 `1c919eb`) — rcy-claude-p9

- **배정:** root 판정 r452, `decisions-r14.json` `bca4635d52b69479`
- **작성자 보고:** REVIEW_READY(델타 재확인은 pB). 자기 최종 승인이 아니다.
- **남은 일:** 깨끗한 HEAVY A~F는 다음 슬롯 차례에 한다(root 알림). r5 HEAVY는 최종 근거가 아니다.
- **제품 bytes:** r5와 같다. r6은 시험 2파일·사례 문서·도구만 바꿨다.

## 1. 봉인과 사후 관찰(코드보다 먼저)

| 파일 | sha256(앞 16) | 시각(UTC) | 내용 |
| --- | --- | --- | --- |
| `rebase-note.md` / `-seal.txt` | `9dd8ab7804bf3d70` | 22:28:02Z | 재기준 `1c919eb`, 추록 7(G04-F1 적응, F-05 oracle 넓힘), 도구, 실행 계획 |
| `post-1.md` / `-seal.txt` | `32d058d9b0bf02f0` | 22:36:30Z | **P-R6-1:** 넓힌 F-05로도 MB8이 산다. 추록 8: 새 행 F-07, MB8 사상 → F-07 |

## 2. 재기준(`c95dab89` → `1c919eb`)

- **사슬:** `f8a73fd` → `b3178bf` CI-SHARDS → `c049ba0` DEF-CI-FLAKE-R17 → `1c919eb` GF-14 r3
- **겹친 두 파일:** `c049ba0`이 바꿨다. 3-way 충돌은 0이다.
  - `test_append_fencing.py`: 대기 상한 5 → 15 s
  - `test_health_checkpoint_thread.py`: `pauses` 기록
- **바뀐 줄:** r5와 집합·순서가 같고(10 / 32줄), 사슬 쪽 바뀐 줄도 빠짐없이 들어갔다. 나머지 19파일은 r5 bytes 그대로다.

## 3. 바뀐 것

| 파일 | sha256(앞 16) | 변경 |
| --- | --- | --- |
| `tests/integration/test_unfinished_recovery.py` | `abb84bae19666d64` | **G04-F1-enospc 적응(P-R5-2).** 감싼 `write_all`이 끝난 쓰기 수 `written`을 센다. 블록 0·1은 `submit` 뒤 `wait_for(journaled(i + 1))`(그 블록의 journal 쓰기 끝)를 기다린 뒤 다음 블록을 넣는다 |
| | | 그래서 꺼냄이 블록마다 하나이고, 호출 5는 기준과 W1 모두에서 셋째 블록 payload다 |
| | | oracle은 그대로다. assert 문을 더하거나 빼지 않았다 |
| `tests/integration/test_writer_batch.py` | `a4e5acf90a202e78` | **F-05·F-06:** 게시 뒤 payload·journal `write` 0(앞 판은 payload만) |
| | | **새 F-07:** 묶음 도중 다른 스레드의 `ChunkWriter.abort()` 요청 뒤 journal 쓰기 0, `storage_failed`, 확인 묶음 [1], 도우미 스레드 종료. 56 node |
| `docs/testing/writer-throughput-cases.md` | `440396515edfbbd2` | 끝에 "### r6" 절: F-05·F-06 oracle과 그 한계, F-07과 MB8 사상 정정, G04-F1 적응 |

### 3.1 MB8 해결 근거(P-R6-1)

- **F-05로는 가르지 못한다:** `write_fence(…, generation=…)`가 진입할 때 세대를 비교하고 의도를 판정한다(`_coordination.py` `write_fence`). 그래서 F-05(의도 게시)에서는 fence ② **진입**이 journal 쓰기를 막는다. MB8이 지우는 안쪽 검사는 이 경우 중복이다.
  - 내 봉인 메모 §2.2와 r5 사후 1의 분석은 이 점을 놓쳤다.
- **MB8이 바꾸는 유일한 것:** 안쪽 검사의 `_closing` 갈래다.
  - `abort()`는 lock을 기다리기 전에 `_closing`을 세운다.
  - 세대가 그대로면 진입은 통과한다. 그다음 기준은 journal을 쓰지 않고, MB8은 journal을 쓴 뒤 fence ③에서 실패한다.
  - F-07이 이 차이를 본다.
- **제품 범위:** 지금 제품에서 묶음과 동시에 다른 스레드가 abort를 부르는 경로는 없다. `abort()` 호출은 모두 그 writer를 가진 스레드거나 넘겨진 writer다. F-07은 `ChunkWriter`의 동시 abort 계약을 본다. 검토자가 이 근거를 확인해 주기를 바란다.

### 3.2 `write_all`·`sync` 순번 seam 전수(`1c919eb`, `git grep`)

- c95dab89 때와 같은 집합이다.
- `RecordingService` 경로의 순번 seam은 G04-F1 하나다. 나머지는 적응된 `sync` seam(14파일 안)이거나 `ChunkWriter` 직접 사용, 또는 무관한 GPU 모듈이다.

## 4. 도구(`tools/`)

| 파일 | 내용 |
| --- | --- |
| `own_procs.py` `0c3df1651025130d`(새) | 내 잔류 프로세스를 센다: `rcy-p9-`·p9 runner 경로가 든 python, TRG·WRITER 루프 스크립트를 돌리는 bash |
| | 더미 python(`rcy-p9-probe`)과 더미 `survivors.sh` bash로 시험했다: 셋을 잡아 exit 1, 끝난 뒤 0 |
| `heavy.sh` `b7c88132b4a737cf` | 단계 A~F마다 시작 전 `guard`(`own_procs` 0 아니면 `HEAVY-STOPPED`) |
| | C 이름표를 `<상위 폴더>-<모듈>`로 바꿨다(P-R5-3) |
| `adapted_selections.txt` `02d68d24bfd59190` | `ur` 선택에 `G04-F1-enospc`를 더했다. HEAVY B(MB9 = 블록마다 append)와 D(CRLF)가 적응 행을 본다 |
| `light_r6.sh` / `light_r6b.sh` | 가벼운 실행. 매 실행 전 `own_procs` 0 |

## 5. 정적

- **`candidate.diff`:** `b02a075897b5db22`, 21파일 +2392/−118, `1c919eb` archive 왕복 일치
- **`check.json`:** `891fe5801caf4df1`
  - 적응 14파일 단언 순서 보존 true
  - seam 기준 14 → 후보 0
  - CR 0
- **mypy:** `1c919eb` + 후보 `src` 94파일 0(제품 bytes가 r5와 같다)
- **변이 16:** r6 후보에서 모두 정확히 한 번 일치
- **ruff:** 바뀐 시험 둘 check·format 통과

## 6. 가벼운 실행(슬롯 밖, 한 번에 하나, 매번 `own_procs` 0)

- 시작 자원: RAM ≥ 14.2 GB, commit ≥ 7.59 GB

| 실행 | 결과 | 기대 |
| --- | --- | --- |
| L1 `test_unfinished_recovery.py` 후보 LF | **63 passed** | 같음 |
| L2 `test_writer_batch.py` 후보 LF(F-07 전) | 55 passed | 같음 |
| L3 MB8 × F-05 | 1 passed(생존) | **어긋남 → P-R6-1** |
| L4 G04-F1 단일 node × 5 | **5/5 passed**(r5 후보는 10/10 실패) | 같음 |
| L5 `test_writer_batch.py` 후보 LF(F-07 포함) | **56 passed** | 같음 |
| L6 MB8 × F-07 | **1 failed(죽임)**: 요청 뒤 `('write', 'blocks.jsonl', 2, 6123)` | 같음 |
| L7 MB8 × F-05 | 1 passed(P-R6-1 재현) | 같음 |

- **동시 실행:** 각 단계 끝마다 `own_procs` 0을 확인했다. TRG r2 실행은 이 실행들 뒤에 직렬로 돌렸다.

## 7. 다음 HEAVY(root 알림 뒤)

- `heavy.sh` A~F를 돈다. 단계마다 `guard`가 돈다.
- **A:** 변이 16 × 새 두 모듈. MB8은 F-07로 죽을 것으로 기대한다.
- **B:** MB9 × 14 선택(G04-F1 포함)
- **C:** 32모듈. 이름표 고침
- **D:** CRLF 8
- **E:** STRICT
- **F:** 전체 suite(`1c919eb` + r6)
- a-2b1은 판정대로 공개 순서(WRITER 먼저)다.

## 8. 운영

- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기, `build/` 재귀 grep·검색(경로 지정 읽기만), 동시 pytest
- **쓰기:** `build/def-writer-throughput/impl/r6/`뿐이다. 실행 tree는 run.py가 지운다.

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r6/heavy/slot-note.md`

**WRITER r6·TRG r2 HEAVY 슬롯 기록(rcy-claude-p9, root 슬롯 r508, 슬롯 기록 `orchestrator-resource/heavy-slot.json` 01:05:24Z).** 실행 전에 쓰고 봉인한다(`slot-note-seal.txt`). 자기 최종 승인 아님.

## 0. 순서(r508)

1. `tools/slot_docfix.py`로 문서 두 줄 고침(판정 writer r16 S3): WRITER `docs/testing/writer-throughput-cases.md` F-07 문장, TRG `docs/testing/test-residual-guard-cases.md` §7 CRLF 줄 → 정확 tree 확정(WRITER `make_diff.py`·`check.py`, TRG `check.py`, 새 hash 기록)
2. WRITER r6 깨끗한 A~F(`tools/heavy.sh`, 단계마다 `own_procs` 확인)
3. TRG r2 변이 22(`test-residual-guard/impl/r2/tools/heavy_mutants_r2.sh`, 회마다 `own_procs`)
4. root에 알림 → 결과 보고(`impl/r6/heavy/`, `test-residual-guard/impl/r2/heavy/`) → b-3b-R 봉인 r2 재개(이미 REVIEW_READY로 보고됨)

## 1. 실행 도구 고침(실행 전, L34 r508)

- **사실(실행 전 판독):** 두 단위의 `tools/run.py`는 시작 때만 `assert ram >= 6 and commit >= 3`이다.
  - 미달이면 AssertionError로 끝나고, `heavy.sh`·`mutants.sh`는 그 줄을 로그에 남긴 채 다음 단계로 넘어간다(단계가 조용히 빠짐).
  - 실행 중 커밋 여유 감시도 없다.
- **r508 규칙:** 시작마다·변이 회마다 커밋 여유를 확인한다. 3 GB 미만이면 기다리고, 2 GB 미만이면 멈춘다. pA가 단일 모듈 실행을 돌리고 있어 특히 본다.
- **고침(두 `run.py`에 같은 글자, `tools/slot_runpy_patch.py`가 정확 치환·횟수 단언):**
  - `wait_memory()`: 시작 전 RAM ≥ 6 GB·커밋 ≥ 3 GB가 될 때까지 60 s마다 다시 잰다(상한 4 h, 넘으면 기존과 같은 "hold: RAM/commit (L34)"). 기다린 표본은 `summary.json`의 `waits`에 남는다.
  - `run_guarded()`: pytest를 `Popen`으로 돌리고 10 s마다 커밋 여유를 잰다.
    - 2 GB 미만이면 `taskkill /T /F`로 프로세스 트리를 끊는다. 그 시도는 결과로 세지 않는다(`low_commit_stops`에 시각·값).
    - 커밋 ≥ 3 GB를 다시 기다린 뒤 깨끗한 basetemp로 처음부터 다시 돈다. 세 번 끊기면 STOPPED(`returncode: null`, tail `STOPPED-LOW-COMMIT`)로 끝낸다.
    - timeout은 기존처럼 트리를 끊고 `killed_after_timeout`이다.
  - stdout·stderr는 파일로 바로 쓴다(pipe 막힘 0). 그 밖의 tree 구성·overlay·blob 확인·edit 적용·pytest 인자는 바뀌지 않는다.
- **결과 읽기:**
  - STOPPED 줄과 hold 줄은 결과가 아니다. 그 단계·변이는 다시 돈다(같은 슬롯 안).
  - 변이의 KILLED는 `returncode != 0`이고 STOPPED가 아니며, junit에서 목표 node가 모두 실패인 경우다.
- **`heavy.sh`·`mutants.sh`·`heavy_mutants_r2.sh`·`own_procs.py`는 바꾸지 않는다.** `run.py` 바뀌기 전 hash: WRITER `e8619a6f5960c87e`, TRG는 고치기 직전에 잰다(`slot_runpy_patch.py`가 출력).

## 2. 정확 tree

- WRITER: `1c919eb` archive + r6 candidate(문서 한 줄 고친 뒤). `make_diff.py`가 `candidate.diff`를 다시 쓰고 왕복을 확인한다. `check.py`는 archive + overlay tree(`rcy-p9-wt-check`, 쓰고 나서 지움)에서 `PYTHONPATH=<tree>/src;<tree>`, `-P`로 돈다.
- TRG: `93ea258b` archive + r2 candidate. `check.py`가 `candidate.diff`·ruff·CR·봉인 hash를 본다.
- 정확 tree의 hash(overlay sha, diff sha)는 `heavy/` 보고에 적는다.

## 3. 자원

- **L34:** pytest는 한 번에 하나다. 변이는 n=1이고, 각 단계 전에 `own_procs` 0을 확인한다(dummy 증명된 도구).
- 잔류·자원 사건은 `heavy/` 보고에 시각과 함께 적는다.

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r6/heavy/report.md`

# DEF-WRITER-THROUGHPUT r6 HEAVY 보고(A~F, 기준 `1c919eb`, root 슬롯 r508) — rcy-claude-p9

- **작성자 보고:** 깨끗한 A~F가 끝났다. 판정은 root 몫이고, 자기 최종 승인이 아니다.
- **슬롯 기록:** `slot-note.md` `d0c49fa6`(실행 전 봉인), 사후 1 `87b9364a`(hash 표시 정정), **사후 2 `2c64fe99`**(P-H1 KILLED 문장, P-H2 r521 정정)
- **실행:** `tools/heavy.sh`(바꾸지 않음) 01:10:40Z–03:26:17Z, 종료 0. 로그는 `runs/heavy.txt` `8e8e7591`, `runs/mutants.txt` `e7318a20`, 콘솔은 `heavy/heavy-console.txt`다.

## 1. 정확 tree(슬롯 1단계, 문서 한 줄 고친 뒤)

| 대상 | sha256(앞 16) | r6 `sha256.txt`(슬롯 전) |
| --- | --- | --- |
| `candidate/docs/testing/writer-throughput-cases.md` | `4d80de8418306c5f`(F-07 계약 문장) | `440396515edfbbd2` |
| `candidate.diff`(21파일 +2393/−118, 왕복 ok) | `cf1295ff56953071` | `b02a075897b5db22` |
| `check.json`(adapted 14, 단언 순서 유지, seam 0, CR 0) | `8f26bc8ca9cfdd84` | `891fe5801caf4df1` |
| `tools/run.py`(슬롯 L34 고침, `slot_runpy_patch.py`) | `f63ecdeabf35be0a` | `e8619a6f5960c244` |

- r6 `sha256.txt`는 r6 보고 때의 기록이라 고치지 않았다. 지금 값은 이 표와 `heavy/sha256.txt`에 있다.
- 실행마다 overlay hash가 `summary.json`에 남는다(예: `recording.py` `eac92b392429bf44`, `chunks.py` `6de9e1966e9f1768`).

## 2. 결과

| 단계 | 시각(Z) | 결과 |
| --- | --- | --- |
| A 변이 16 × 새 두 모듈(69 node) | 01:10–01:36 | **rc 1 16/16.** 실패 수: MB1 21·MB2 2·MB3 3·MB4 6·MB5 4·MB6 8·MB7 2·MB8 1·MB9 21·MB10 1·MB11 5·MB12 6·MB13 2·MB14 1·MB15 2·MW1 2 |
| | | 봉인 죽일 행(junit, `junit-check.txt`): 변이마다 적어도 한 행은 node가 모두 실패했다. 셋은 적힌 행 일부가 통과했다(MB6 B-06, MB11 N-02 "빠른 host", MB13 B-02b) → **사후 2 P-H1** |
| | | MB8은 r6 사상대로 F-07로 죽었다(1/1). r5에서 산 변이다 |
| B MB9 × 적응 선택 14 | 01:36–01:43 | **14/14 통과.** 기대와 같다(`report-r2.md:35-36`: `append` → `append_batch((block,))`라 블록 seam이 그대로 봄) |
| C 영향 모듈 32 전체 LF | 01:43–02:17 | **32/32 rc 0** |
| D CRLF 선택 8 | 02:17–02:22 | **8/8 rc 0** |
| E STRICT `test_writer_batch` | 02:22–02:23 | **56 passed** |
| F 전체 suite LF | 02:23–03:26 | **33,785 passed**(junit tests 33785, failures 0, errors 0, skipped 0), 1:02:31 |

- C의 두 공유 파일: `test_health_checkpoint_thread` 53 passed(323.7 s), `test_management_commit_isolation` 27 passed(71.0 s)

### 2.1 STRICT 측정(junit 속성, `runs/wb-strict-lf`)

| 행 | 값 |
| --- | --- |
| T-03 | 수락 1600, 탈락 0, 묶음 1058, 평균 1.51, 최대 3 |
| T-04 | f̂ 2.138 ms, 지연 13.931 ms, 탈락 0, 평균 6.25 |
| B-07 | 탈락 0, 평균 2.63, 최대 4 |
| N-01 | level 1 표본 0 |
| N-02 | calm, 묶음 ms 최대 21.3, r1 rate 0.958, level 1 표본 0 |
| N-03/04 | calm 갈래, 오름 1.923 s, 내림 2.836 s, 간격 2.541 s |
| N-07 | 오름 1.016 s, 내림 2.018 s |

- r5 값은 TRG 루프와 함께 돈 부하 아래 측정이었다(r5 사후 3). 이번 값은 내 잔류 0에서 잰 것이다.

## 3. 자원(L34)

- **잔류:** `guard` A~F 여섯 번 모두 `own_procs 0`이다(`runs/heavy.txt`).
- **커밋 여유(`memory.txt`, 실행 72개의 시작 값):** 최소 8.21 GB, 기다림 0, 실행 중 2 GB 미만 멈춤 0, timeout 0
- pytest는 한 번에 하나였다(heavy.sh 직렬). 이 묶음 동안 내가 따로 돌린 것은 b-3b-R 문서 도구(python `-I`, pytest 0)뿐이다.
- 다른 세션의 실행은 내 도구가 세지 않는다. 그 몫은 커밋 여유 값으로만 보인다.

## 4. 사후 2 요약(root 결정)

- **P-H1:** 봉인 표 기준(적힌 죽일 행 가운데 실패 행 있음)이면 KILLED 16/16, 슬롯 기록 문장(목표 node 모두 실패)이면 13/16이다. r5 사후 3은 앞 기준으로 읽었다.
- **P-H2:** r521 때 내가 "두 파일에 죽일 행이 있는 WRITER 변이 = MB9"라고 보고한 것은 잘못이다. 맞는 값은 **0**이다. 두 파일은 MB9를 건 채 통과해야 하는 적응 seam이다.
  - 재기준 때 제안: 두 모듈 LF·CRLF에 더해, B의 `hct`·`mci` 선택을 MB9를 건 채 다시 돈다(기대는 통과).

## 5. 다음(슬롯 안, 판정 r17)

1. TRG r2 변이 22(`heavy_mutants_r2.sh`): 진행 중, 결과는 `test-residual-guard/impl/r2/heavy/`
2. WRITER r6 → `5ff8dd44`: 두 파일 3-way 병합 기록(실행 전 봉인) → 병합 tree에서 두 모듈 LF·CRLF(+ P-H2 제안)
3. TRG `pyproject.toml`·conftest 3-way와 작은 재실행

## 6. 운영

- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기, build/ 재귀 검색
- **판독 사본:** 0
- **쓰기:** `impl/r6/heavy/`(이 보고, 사후 2와 봉인, `junit-check.txt`, `memory.txt`, `tools/heavy_read.py`, `sha256.txt`), `impl/r6/runs/`(heavy.sh가 씀)

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r7/rebase-note.md`

# DEF-WRITER-THROUGHPUT r7 재기준 기록(r6 → `5ff8dd44`, 판정 r17) — rcy-claude-p9

- **실행 전에 쓰고 봉인한다**(`rebase-note-seal.txt`). 자기 최종 승인 아님.
- **입력:**
  - 판정 `decisions-r17.json` `91da3c754914068f`
  - r6 HEAVY 보고 `r6/heavy/report.md` `099d7fa9`, 사후 2 `2c64fe99`(P-H2: 두 파일에 죽일 행이 있는 WRITER 변이는 0)
- **r7 = r6 + 두 공유 파일의 3-way 병합.** 다른 내용 변경은 0이다.

## 1. 사실(실행 전 판독, 읽기 git만)

- `5ff8dd44` = `5ff8dd447dcded74068caa81e7f74ebb9e02bf76`, `1c919eb` = `1c919ebcb485633247eb4a1604123b2c349f665c`
- 사슬 `1c919eb..5ff8dd44`가 바꾼 파일은 넷이다: `docs/reviews/def-ci-flake-r18-review.md`(새), `tests/stall_diagnostics.py`(새), `tests/integration/test_health_checkpoint_thread.py`(95줄), `tests/integration/test_management_commit_isolation.py`(45줄).
- r6 후보 21파일과 겹치는 것은 **두 테스트 파일뿐**이다(`git diff --name-only`와 후보 목록의 교집합).
- 그 뒤 `5ff8dd44..13583c88`(HEAD)은 후보 21파일 가운데 하나도 바꾸지 않는다. 기준은 판정대로 `5ff8dd44`다.

## 2. 병합 방법

1. **판독 사본(단위 폴더, r503):** `r7/merge/base/<파일>` = `git show 1c919eb:<파일>`, `r7/merge/theirs/<파일>` = `git show 5ff8dd44:<파일>`. ours는 r6 `candidate/<파일>`이다. 셋 모두 CR 0을 확인한다.
2. `git merge-file -p --diff3 ours base theirs`(stdout만, 저장소·index 쓰기 0)로 병합한다. 종료 코드가 충돌 수다.
   - **충돌 0:** 그 출력이 r7 후보 파일이다.
   - **충돌 있음:** hunk마다 ours·base·theirs와 해결, 그 이유를 `merge-record.md`에 적고 손으로 해결한다.
   - **해결 규칙:** R18의 뜻(봉인기 대기 예산 넓힘, stall 진단)과 WRITER 적응(`append` → `append_batch` 블록마다 감싸기)을 둘 다 남긴다. 둘의 합 밖으로 assert를 더하거나 빼지 않는다.
3. **충돌 없는 병합도 기록한다.** `merge-record.md`에 파일마다 종료 코드, 출력 sha256, theirs 대비 diff 줄 수를 적는다. 적응 hunk가 r6의 ours − base와 같은지도 적는다.
4. **r7 후보:** r6 후보 19파일은 bytes 그대로 복사하고, 두 파일만 병합본으로 둔다.

## 3. 도구(r6 사본 + 정확 치환, `tools/make_r7.py`가 각 1회 단언)

- `run.py`: `BASE` `1c919eb` → `5ff8dd44`, `UNIT` r6 → r7, docstring. 슬롯 L34 고침(기다림·실행 중 멈춤)은 그대로다.
- `make_diff.py`·`check.py`: 기준·단위 경로만 바꾼다.
- `heavy.sh`·`mutants.sh`·`own_procs.py`·`adapted_selections.txt`는 복사만 한다(이번 재실행은 아래 줄 명령으로 한다).

## 4. 확인(실행 전 기대)

| ID | 내용 | 기대 |
| --- | --- | --- |
| K1 | `make_diff.py`(`5ff8dd44` 대비 `candidate.diff`, 왕복) | 왕복 같음. 두 파일의 diff는 r6 diff의 그 두 파일 hunk와 같은 적응 줄이다(맥락 줄만 다를 수 있음) |
| K2 | `check.py`(정확 tree `5ff8dd44` + r7 overlay) | adapted 14, 단언 순서 유지, seam 0, CR 0 |
| K3 | ruff(두 병합 파일) | 통과 |

## 5. 재실행(슬롯 안, L34: 시작마다 커밋 여유, 한 번에 하나, 각 실행 전 `own_procs` 0)

| ID | 실행 | 기대 |
| --- | --- | --- |
| X0 | 두 모듈 `--collect-only -q`: 기준 `5ff8dd44`과 r7 후보 | node id 목록이 같다(WRITER는 이 두 파일에서 시험을 더하거나 빼지 않음) |
| X1 | `test_health_checkpoint_thread.py` 전체 LF(후보) | 모두 통과 |
| X2 | 같은 모듈 CRLF | 모두 통과 |
| X3 | `test_management_commit_isolation.py` 전체 LF | 모두 통과 |
| X4 | 같은 모듈 CRLF | 모두 통과 |
| X5 | 봉인 죽일 행이 두 파일에 있는 WRITER 변이 | **0개**(사후 2 P-H2). 돌 것 없음 |
| X6(제안, P-H2) | MB9 × B의 `hct` 선택, MB9 × `mci` 선택(`adapted_selections.txt` 그대로) | 둘 다 통과(블록 seam이 그대로 봄, r6 B와 같음) |

- timeout은 모듈마다 1800 s다(r6 C에서 `hct` 331.7 s, `mci` 72.3 s).
- **결과 읽기:** STOPPED·hold 줄은 결과가 아니고 다시 돈다. 기대와 다른 것은 고치기 전에 `post-*.md`에 먼저 적는다.

## 6. 그다음

- TRG: `pyproject.toml`·conftest 3-way와 작은 재실행. 기록은 TRG 단위 폴더에 따로 쓴다.
- 보고 → pB 병합 재확인 → 문서 검토 → 게시(판정 r17)

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r7/merge-record.md`

# DEF-WRITER-THROUGHPUT r7 병합 기록(재기준 기록 §2, 판정 r17) — rcy-claude-p9

- **봉인된 방법:** `rebase-note.md` `4d52fb43`(봉인 03:31:34Z) §2
- **판독 사본:** `merge/base/`(`1c919eb`), `merge/theirs/`(`5ff8dd44`). ours는 r6 `candidate/`다. 여섯 파일 모두 CR 0이다.
- **병합:** `git --no-optional-locks merge-file -p --diff3 ours base theirs > merge/out/<파일>`(stdout만, 저장소·index 쓰기 0)

## 1. 결과

| 파일 | base | theirs(R18) | ours(r6) | 종료 코드(충돌 수) | 병합본 |
| --- | --- | --- | --- | --- | --- |
| `tests/integration/test_health_checkpoint_thread.py` | `f204c36352661505` | `25510cf457768800` | r6 후보 `8bec215360225f9c` | **0** | `d2bc3be51d549af1` |
| `tests/integration/test_management_commit_isolation.py` | `ed0912045ae1b88b` | `62f1d0fc04b6c58f` | r6 후보 `3c41cde6e2bf972f` | **0** | `97a2d02080105bf3` |

- **충돌 0, 손 해결 0.** 그래서 해결 기록할 hunk가 없다.
- **적응 줄 대조:** 병합본 − theirs의 바뀐 줄(`diff -U0`의 `+`/`-` 줄)과 r6 후보 − base의 바뀐 줄이 글자까지 같다(`cmp` 같음). 파일은 `merge/ours-minus-base.*.txt`, `merge/out-minus-theirs.*.txt`다.
  - `hct` 28줄: 두 함수의 `append` → `append_batch` 블록마다 감싸기
  - `mci` 14줄: `watch_append`의 같은 감싸기
- **R18 쪽 줄:** base → theirs 바뀐 줄은 `hct` 93줄, `mci` 43줄이다. 병합본에 그대로 들어 있다.

## 2. R18이 들인 것과 WRITER의 접점(판독)

- **새 seam 하나:** `hct`에 `monkeypatch.setattr(RecordingService, "_join_workers", noted_join)`가 생겼다(원래 join을 감싸 `WRITER_ACK_PENDING`에 stall 메모를 더함).
  - WRITER 후보 `recording.py`에도 `_join_workers(self, timeout: float | None) -> None`이 있다(`:1576`, base `:1365`). 이름과 서명이 같다.
  - `ChunkWriter.append` 교체가 아니라서 AU 감사(append 교체 seam) 대상이 아니다.
- **새 파일 `tests/stall_diagnostics.py`:** `Library` 내부(`_job_authorities`, `_publication_waits`)와 thread 이름 `recoryn-<role>-`만 읽는다. WRITER가 바꾼 파일(`recording.py`·`status.py`·`queue.py`·`chunks.py`)의 내부는 읽지 않는다. 기준 tree(`5ff8dd44` archive)에서 오므로 overlay 대상이 아니다.
- R18 바뀐 줄에서 `append`·`ChunkWriter`·`write_all`·`sync`를 교체하는 줄은 0이다(지정 grep: `done.append`·`lines.append` 등 list append뿐).

## 3. r7 후보

- r6 후보 19파일은 bytes 그대로, 두 파일은 위 병합본이다(`tools/make_r7.py`가 단언).

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r7/report.md`

# DEF-WRITER-THROUGHPUT r7 보고(r6 → `5ff8dd44` 재기준, 판정 r17) — rcy-claude-p9

- **작성자 보고:** 재기준과 재실행이 끝났다(REVIEW_READY). 다음은 pB 병합 재확인 → 문서 검토 → 게시(판정 r17)이다. 자기 최종 승인이 아니다.
- **r7 = r6 + 두 공유 파일의 3-way 병합.** 다른 내용 변경은 0이다.

| 파일 | sha256(앞 16) | 내용 |
| --- | --- | --- |
| `rebase-note.md` / `-seal.txt` | `4d52fb43208f82c4` | 실행 전 기록(봉인 03:31:34Z) |
| `merge-record.md` | `4e3efca6e35befd2` | 충돌 0, 적응 줄 대조, R18 접점 |
| `post-1.md` / `-seal.txt` | `1f5dd43201ed5061` | P-R7-1: X0 `-qq` → 다시 돎(봉인 04:07:32Z) |
| `candidate/`(21파일) | 병합 두 파일 `d2bc3be51d549af1`(hct)·`97a2d02080105bf3`(mci), 나머지 19는 r6 bytes | |
| `candidate.diff` | `38efa23c86222ff8` | `5ff8dd44` 대비 21파일 +2393/−118, 왕복 ok |
| `check.json` | `41764b381a769eba` | adapted 14, 단언 순서 유지, base seam 14, 후보 seam 0, CR 0 |
| `tools/make_r7.py` | `1c8bc36008632836` | r6 → r7 복사·치환(각 1회 단언) |
| `tools/run.py` | `c741517b5be94900` | r6 `f63ecdea`에서 BASE·UNIT·docstring만(슬롯 L34 고침 유지) |
| `tools/rerun.sh` | `16bbad78bf03aeaa` | X0~X6·Y1~Y3 직렬, 각 실행 전 `own_procs` |
| `runs/rerun.txt` | `94435f6407659071` | 결과 줄 |

## 1. 병합(판정 r17 "conflicts and how they were resolved")

- **충돌 0, 손 해결 0**(두 파일 모두 `git merge-file` 종료 코드 0).
- 병합본 − theirs의 바뀐 줄이 r6 후보 − base의 바뀐 줄과 글자까지 같다(hct 28줄, mci 14줄).
- r6·r7 `candidate.diff`의 `+`/`-` 줄 전체도 같다(맥락·줄 번호만 다름).
- R18의 새 seam(`RecordingService._join_workers` 감싸기)은 WRITER 후보에도 같은 서명으로 있다(`recording.py:1576`). `tests/stall_diagnostics.py`는 WRITER가 바꾼 내부를 읽지 않는다(`merge-record.md` §2).

## 2. 재실행(정확 tree `5ff8dd44` + r7 overlay, 슬롯 안 직렬)

| ID | 실행 | 결과 |
| --- | --- | --- |
| K1~K3 | make_diff 왕복, `check.py`, ruff(두 병합 파일) | 모두 통과 |
| X0 | 두 모듈 collect-only, 기준 vs 후보 | **node id 80 = 80, 목록 같음**(`r7-x0ids-*`). 처음 실행은 `-qq`라 개수만(53·27 같음) → P-R7-1 |
| X1 | `test_health_checkpoint_thread` LF | **53 passed**(323.6 s) |
| X2 | 같음 CRLF | **53 passed**(324.6 s) |
| X3 | `test_management_commit_isolation` LF | **27 passed**(70.7 s) |
| X4 | 같음 CRLF | **27 passed**(70.9 s) |
| X5 | 봉인 죽일 행이 두 파일에 있는 WRITER 변이 | **0개**(r6 사후 2 P-H2). 돌 것 없음 |
| X6 | MB9 × `hct` 선택 / MB9 × `mci` 선택 | **2 passed / 14 passed**(기대: 통과, r6 B와 같음) |

- r6 C(`1c919eb` 위)와 비교하면 hct 53, mci 27로 수가 같다.

## 3. 자원(L34)

- 실행 전마다 `own_procs` 0(가드 12번과 끝 1번)
  - **단, 사실은 잔류 1이 있었다:** TRG r2 HEAVY G20 변이가 남긴 고아 pool worker(PID 18848, 유휴 16 MB)를 도구가 놓쳤다. X0~X6은 그것과 함께 돌았다(TRG `r2/heavy/post-1.md` P-T1 `6af34691`, 04:09Z에 끝냄).
- 시작 커밋 여유는 최소 9.93 GB였다. 기다림 0, 실행 중 멈춤 0, timeout 0. 한 번에 pytest 하나였다.
- TRG Y1~Y3도 같은 스크립트에서 직렬로 돌았다(TRG r3 보고).

## 4. 남은 것(root)

- r6 HEAVY 사후 2 P-H1(KILLED를 셀 기준)
- WRITER·TRG가 함께 바꾸는 `test_append_durability_crash.py`: 3-way 충돌은 0이고, 나중에 게시하는 쪽이 병합한다.
- r6 HEAVY(A~F)는 `1c919eb` 위의 증거다. 판정 r17대로 두 파일 밖의 증거는 그대로 유효하고, 두 파일은 이 재실행이 덮는다.

## 5. 운영

- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`, `merge-file -p`는 stdout만), 자동 메모리 쓰기, build/ 재귀 검색
- **판독 사본:** `merge/base/`·`merge/theirs/`(단위 폴더)
- **쓰기:** `impl/r7/`뿐이다. r6 폴더는 HEAVY 보고(`r6/heavy/`) 밖에서는 바꾸지 않았다.

## 사후 관찰: `build/def-writer-throughput/impl/case-space-post-1.md`

# DEF-WRITER-THROUGHPUT 구현 사후 관찰 1(`runs/wb1-lf` 뒤, 고치기 전) — rcy-claude-p9

- **실행:** `runs/wb1-lf`, 후보 LF, `test_writer_batch.py` 단일 모듈
  - 결과: 7 failed, 47 passed, 72.1 s
- **봉인:** `case-space.md` `bf4eb030…`, 추록 1~4(`4a5599de…`, `31fd7457…`, `352ffc44…`, `9141c495…`)
- **결론:** 일곱 실패의 원인은 모두 내 **시험 oracle**이다. 제품 코드는 바꾸지 않는다.

| ID | 관찰 | 원인 | 고침 |
| --- | --- | --- | --- |
| P-1 | F-01~F-06 여섯 행이 `{t: media_loss_unknown}` = 둘 다 False로 실패(781행, 앞쪽 단언이라 뒤 단언은 아직 확인 안 됨) | `_fail`은 트랙마다 `_track_event(track, "STORAGE_FAILED")`를 부른다. 이것은 상태 전이(`transition_track`)만 해 (state, reason)이 ("UNAVAILABLE", "STORAGE_FAILED")가 된다. `media_loss_unknown`은 `_gap` 사실의 효과인데, 내가 `_gap`(935행 근처)을 `_track_event`로 잘못 읽었다 | 트랙마다 `(state, reason) == ("UNAVAILABLE", "STORAGE_FAILED")`를 단언한다. 봉인 oracle "트랙마다 STORAGE_FAILED 사건"과 뜻이 같다 |
| P-2 | D-02가 `ValidationError("No verified prefix")`로 실패 | `scan_prefix`(비strict)는 채택 레코드가 0이면 빈 결과가 아니라 이 예외를 낸다 | 이 예외는 채택 0으로 본다. 그때 fsync된 journal 레코드도 0이어야 한다. 0이 아니면 실패다. 나머지 단언은 그대로 |
| P-3 | 경고 6: `record_property is incompatible with junit_family 'xunit2'` | 저장소 설정이 xunit2다. 기존 시험(`test_append_durability_crash`)은 `request.node.user_properties.append`를 쓴다 | 같은 방식으로 바꾼다(junit 속성 기록은 같다) |

**나머지 47 passed:**
- A·Q·T·B·C·D-01·D-03·N·AU 행이다.
- 이 기본 실행은 STRICT가 아니라, N·T-04의 시간 상한은 단언하지 않았다.

## 사후 관찰: `build/def-writer-throughput/impl/r5/post-1.md`

# DEF-WRITER-THROUGHPUT r5 사후 관찰 1(HEAVY 단계 A 뒤) — rcy-claude-p9, 고침 전에 씀

- **봉인:** `case-space.md` `bf4eb030…`, 추록 1~6, 사후 관찰 1·2(r1), `r4/rebase-note.md`, `r5/rebase-note.md` `640025c25d8c8181`는 바꾸지 않는다.
- **실행:** `runs/mut-MB1` … `runs/mut-MW1`, `runs/mutants.txt`
  - 변이마다 새 두 모듈 68 node, LF, n = 1, `c95dab89` + r5 후보
- **판정 규칙(봉인):** 새 두 모듈의 pytest 종료 코드가 0이 아니면 죽임이다.

## P-R5-1. MB8(fence ② 빼기)이 살아남았다(68 passed)

**관측:**
- `mut-MB8`: `68 passed in 83.81s`. 봉인 표 §9는 MB8 → F-05로 적었다.
- 나머지 MB1~MB7·MB9~MB15는 모두 죽었다(실패 1~21개). MW1은 이 기록 때 돌고 있었다.

**원인:**
- `_write_batch`는 fence를 셋 둔다.
  - ① `write_fence` + `_check_media_write`(payload 전)
  - ② `_check_media_continuation`(journal 쓰기 전)
  - ③ `_check_media_continuation`(fsync 뒤 상태 갱신 전)
- MB8은 ②의 검사 줄만 뺀다. `write_fence` 진입은 남아서 D-01·B-07의 "fence 3회" 단언(`chunks.write_fence` 감싸기)도 그대로 성립한다.
- F-05는 묶음 2의 payload fsync 뒤에 삭제 의도를 게시한다.
  - 기준에서는 ②가 실패시켜 journal을 쓰지 않는다.
  - MB8에서는 journal 쓰기 + fsync를 하고 ③이 같은 세대 변화로 실패시킨다.
  - 밖에서 보이는 결과(storage_failed, 묶음 1만 확인, 대기열 5, 게시 뒤 `audio.pcm` 쓰기 0)가 같다.
- F-05의 oracle은 봉인(§5 "게시 뒤 새 payload bytes 0", 추록 4 "게시 뒤 `audio.pcm` 쓰기 0")대로 payload만 본다. 게시 뒤 `blocks.jsonl` 쓰기는 보지 않는다.

**판단:**
- 봉인의 MB8 → F-05 사상은 oracle이 payload만 봐서 성립하지 않는다.
- fence ②가 막는 것은 의도 게시 뒤의 **journal 쓰기**다. `test_append_fencing.test_no_media_write_starts_after_each_blocking_authority`의 "media write"에는 journal도 든다.
- 그러므로 F-05 oracle에 "게시 뒤 `write blocks.jsonl` 0"을 더하면 MB8을 가른다. 기준·r5 제품은 ②에서 멈추므로 성립한다.
  - F-06은 ①에서 멈추므로 쓰기가 0이고, 같은 단언이 그대로 성립한다.

## 처리

- **이 묶음(B~F)은 r5 bytes 그대로 끝까지 돈다.** 시험 bytes를 묶음 중에 바꾸지 않는다.
- **고침 제안(root 결정):** `test_writer_batch.py` F행의 `if published:` 안 단언을 다음처럼 넓힌다. 문서 §5·추록 4의 F-05·F-06 문장도 "payload·journal 쓰기 0"으로 맞춘다.

  ```python
  assert [e for e in hooks.events[published[0]:] if e[0] == "write"] == []
  ```

  뒤 확인은 단일 모듈 두 번(r6 후보 LF, MB8 + 새 두 모듈)이다.

## 사후 관찰: `build/def-writer-throughput/impl/r5/post-2.md`

# DEF-WRITER-THROUGHPUT r5 사후 관찰 2(HEAVY 단계 C 뒤) — rcy-claude-p9, 고침 전에 씀

- **봉인:** `r5/rebase-note.md` `640025c25d8c8181`, 사후 관찰 1 `37d252dcd8a94001`은 바꾸지 않는다.
- **실행:** `runs/heavy.txt`의 `C-*` 32줄(`c95dab89` + r5 후보, LF, 모듈마다 pytest 하나)
- **결과:** 31모듈 통과, 1모듈 실패(1 node)

## P-R5-2. `test_unfinished_recovery.py::test_storage_failure_cause_chain[G04-F1-enospc]` 실패

**관측:**
- `full-test_unfinished_recovery`: `1 failed, 62 passed`
- `Failed: DID NOT RAISE RecordingError`(`:1258`, `service.stop(timeout=60)`)

**원인(손 분석):**
- 이 행은 `chunks.write_all`을 감싸 호출 수를 센다. `calls == 5`("the third block's payload")에서 ENOSPC를 낸다.
- **기준(블록마다 append):** 호출은 b0 payload 1, journal 2, b1 payload 3, journal 4, b2 payload 5다. 5번째가 늘 b2 payload다.
- **WRITER(묶음마다 payload 1 + journal 1):**
  - 세 블록이 묶음 셋([b0], [b1], [b2])으로 나뉠 때만 5번째 호출이 b2 payload다.
  - [b0], [b1, b2]나 [b0, b1, b2]처럼 묶이면 5번째 호출이 오지 않는다. 그러면 실패가 없고 `stop()`이 정상 끝난다.
  - 세 `submit`이 연달아 오므로 어느 묶음이 될지는 consumer 깨어남 시각에 달렸다.
- 제품 동작은 설계(W1 묶음)대로다. 시험의 seam 가정(호출 순번 = 블록 순번)이 깨졌다.

**왜 앞서 못 봤나:**
- 적응 감사 AU(`check.py`·`test_writer_batch.audit`)는 `ChunkWriter.append`·`_append` 교체 seam만 찾는다. `write_all` 호출 순번 seam은 대상이 아니었다.
- r1~r3 가벼운 실행은 이 파일에서 `-k recovery-work`(자식 스크립트 적응)만 돌렸다. 모듈 전체는 이번이 처음이다.

**같은 종류 전수(`c95dab89` `tests/`에서 `write_all`·`sync` 교체 grep):**

| 파일 | 경로 | 판단 |
| --- | --- | --- |
| `test_unfinished_recovery.py:1224` | `RecordingService` → consumer | **영향**(이 실패) |
| `test_management_commit_isolation.py:1210`, `test_seal_mutex.py:556·1023`, `test_library_db_lanes.py:3730` | `sync` 교체 | 적응 14파일 안. C에서 통과 |
| `test_stg_torn_01_recovery.py:451`, `test_storage.py:652`, `test_append_durability.py:96` | `ChunkWriter` 직접 | 영향 없음(직접 `append` = 묶음 1) |
| `test_gpu_runtime.py` | GPU 모듈 `write_all` | 무관 |

**판단:**
- 적응이 빠진 seam 하나다. 뜻(세 번째 블록 payload ENOSPC → 앞 두 블록 확인, 복구 2블록)은 그대로 두고, 주입 지점을 묶음과 무관하게 바꿔야 한다.

**고침 제안(root 결정, 묶음 중에는 고치지 않음):**
- enospc 분기에서 `submit`을 블록마다 하고, 앞 블록의 확인을 기다린 뒤 다음을 넣는다. 그러면 묶음이 [b0], [b1], [b2]로 정해지고 `calls == 5`가 다시 b2 payload가 된다. 다른 적응 시험의 확인 대기 방식을 따른다.
- 또는 주입 조건을 "payload 스트림 누적 bytes가 두 블록을 넘는 첫 `write_all`"로 바꾼다. 이때는 [b1, b2]가 한 묶음이면 복구 블록이 1이 되므로, 앞 방법(확인 대기)이 oracle(복구 2)을 지킨다.
- 적응 감사 AU에 "`RecordingService` 경로의 `write_all`·`sync` 호출 순번 seam" 항목을 더할지는 root가 정한다.

## P-R5-3. 같은 이름표 두 모듈(도구 결함, 결과에는 영향 없음)

- **관측:** C 목록의 `tests/integration/test_packet_split.py`와 `tests/unit/test_packet_split.py`는 `basename`이 같다. 그래서 둘 다 `full-test_packet_split`로 돌았고, run 폴더는 뒤 실행(unit 130 passed)이 덮었다.
- **판단:** `heavy.txt`에 두 줄(integration 117 passed, unit 130 passed)이 모두 남았다. 판정에는 영향이 없다. r4에서 온 결함이다. 다음 판 도구는 이름표에 상위 폴더를 붙인다.

## 사후 관찰: `build/def-writer-throughput/impl/r5/post-3.md`

# DEF-WRITER-THROUGHPUT r5 사후 관찰 3(묶음 끝 정리 때 발견) — rcy-claude-p9

- **봉인:** `rebase-note.md` `640025c25d8c8181`, 사후 1 `37d252dc`, 사후 2 `e35a35f4`는 바꾸지 않는다.
- **같은 사건의 TRG 기록:** `build/test-residual-guard/impl/case-space-post-4.md`(P-6)

## P-R5-4. 묶음 A~F 전체가 TRG r1 변이 루프와 동시에 돌았다(L34 위반)

**관측:**
- 내가 멈췄다고 여긴 TRG r1 변이 루프가 살아 있었다. 그 루프는 빈 node로 전체 suite를 30분씩 돌렸다(TRG 변이 G4~G9를 적용한 conftest).
- 그 루프가 이 묶음 내내 함께 돌았다.

| 이 묶음 | 시각(KST, summary 끝 시각 기준) | 함께 돈 TRG r1 실행(04:28부터 30분씩) |
| --- | --- | --- |
| A 변이 16 | 04:43–05:09 | G4(–04:58), G5 |
| B MB9 × 14 | 05:09–05:14 | G5 |
| C 32모듈 | 05:14–05:46 | G5(–05:28), G6 |
| D·E | 05:46–05:52 | G6 |
| F 전체 suite | 05:52–06:57 | G6(–05:58), G7, G8 |
| G04-F1 반복 13 | 06:57–06:59 | G8(–06:59:34) |

- G9(06:59:55–07:08)는 내 pytest와 겹치지 않았다.

- 시작 자원 단언(RAM ≥ 6, commit ≥ 3 GB)은 매번 통과했다(최소 commit 6.08 GB). 06:54에 본 commit 여유는 3.45 GB였다.
- 07:08에 루프를 멈췄다. 남은 프로세스는 0이다.

**판정에 미친 영향(판단):**
- **통과**(B 14, C 31, D 8, E 55, F 33,667): 두 번째 suite가 CPU·디스크를 나눠 쓴 더 나쁜 조건에서 통과했다. 판정의 방향은 보수적이다.
  - 단, 서로 다른 temp tree·basetemp를 썼어도 사용자 수준 공유 자원이 서로 간섭했을 가능성은 완전히 배제하지 못한다.
- **STRICT 값(§3 보고):** 부하 아래 측정이다. 상한 안이지만 깨끗한 측정값은 아니다.
- **변이 죽임 15:** 거짓 죽임인지 봤다. 변이마다 실패 행에 봉인 표 §3의 "죽일 행"이 들어 있다.
  - MB1 T-01, MB2 B-01, MB3·MB4 D-01·D-02, MB5 F-01, MB6 T-02, MB7 N-05·WL-09, MB9 T-01
  - MB10 B-04(이것 하나만), MB11 WL-11, MB12 WL-01, MB13 Q-03·B-02, MB14 A-02(이것 하나만), MB15 B-07·D-01, MW1 WL-07
  - 무작위 시간 행의 실패로 보이지 않는다.
- **생존 MB8:** 코드 분석으로 원인이 섰다(사후 1).
- **G04-F1 실패:** 기준 3/3 통과, 후보 10/10 실패다. 같은 부하 조건에서 갈리고, 원인은 코드 분석(사후 2)으로 섰다.

**처리:**
- 결과 파일은 섞이지 않았다(이 단위 `runs/`에 TRG 루프가 쓰지 않음).
- 깨끗한 재실행은 하지 않았다. root가 정한다. 사후 1·2를 고친 r6 HEAVY 차례에 A~F를 다시 돌면 그것이 깨끗한 증거가 된다(약 2시간 10분).

## 사후 관찰: `build/def-writer-throughput/impl/r6/post-1.md`

# DEF-WRITER-THROUGHPUT r6 사후 관찰 1 + 추록 8(L3 뒤, 고침 전 봉인) — rcy-claude-p9

- **봉인:** `r6/rebase-note.md` `9dd8ab7804bf3d70`(22:28:02Z)은 바꾸지 않는다. 이 기록이 §2.2를 바로잡고, 새 행을 봉인한다.
- **실행:** `runs/light.txt`

| 실행 | 결과 | 봉인 기대 |
| --- | --- | --- |
| L1 `test_unfinished_recovery.py` 후보 LF | 63 passed | 같음 |
| L2 `test_writer_batch.py` 후보 LF | 55 passed | 같음 |
| **L3 MB8 × F-05** | **1 passed(생존)** | 실패(죽임). **어긋남** |
| L4 G04-F1 단일 node × 5 | 5/5 passed | 같음 |

## P-R6-1. F-05를 넓혀도 MB8이 산다: fence ② **진입**이 이미 세대를 검사한다

**관측:** `L3-mb8-f05`는 `edits: ["MB8.json"]`(적용됨)인데 `1 passed`다. 게시 뒤 `write` 사건이 0이었다는 뜻이다.

**원인(코드 판독, `src/recoryn/storage/_coordination.py` `write_fence`, `1c919eb`):**
- `write_fence(root, session_id, generation=generation)`는 진입할 때 `write_generation(root)`를 `generation`과 비교한다.
- 다르면 의도 판정(`check(session_id)`)을 하고, 의도가 있으면 `StateConflict("Writer session has a deletion intent")`를 낸다.
- F-05는 payload fsync 뒤에 의도를 게시하므로 세대가 바뀐다. 그래서 fence ② **진입**이 journal 쓰기 전에 실패한다.
- MB8이 지우는 안쪽 `_check_media_continuation(generation)`의 세대 갈래는 이 경우 중복이다.
- 내 봉인 메모 §2.2의 근거("fence ②의 검사가 게시 뒤 journal 쓰기를 막는다")는 틀렸다. 막는 것은 fence 진입이다. r5 사후 1의 MB8 원인 분석도 같은 점을 놓쳤다.

**MB8이 실제로 바꾸는 것:** `_check_media_continuation`의 나머지 갈래 `elif self._closing: raise ValueError("Writer is closing")`이다.
- `ChunkWriter.abort()`는 `_writers_lock`만 쥐고 `_closing = True`를 먼저 세운 뒤 `_operation_lock`을 기다린다("Reject new work before waiting"). 다른 스레드가 묶음 도중에 부를 수 있다는 계약이다.
- 세대가 그대로면 fence ② 진입은 통과한다.
  - 기준: 안쪽 검사가 `_closing`을 보고 journal을 쓰지 않는다.
  - MB8: journal을 쓰고 fsync한 뒤 fence ③에서야 실패한다.
- **지금 제품의 호출자:** `writer.abort()`는 모두 그 writer를 가진 스레드가 부르거나(consumer 실패 경로, salvage `finally`), 넘겨진 writer에 대해 부른다(sealer). 묶음과 동시에 다른 스레드가 부르는 경로는 지금 없다.
- 그러므로 MB8은 `RecordingService` 수준에서는 지금 관측되지 않는다. `ChunkWriter`의 동시 abort 계약 수준에서는 관측된다.

## 처리(추록 8, 이 봉인 뒤 코드)

- **F-05·F-06 넓힌 oracle(게시 뒤 쓰기 0)은 유지한다.** 기준과 r6 제품 모두 성립하는 더 강한 단언이다(L2 통과). 다만 MB8을 가르는 행은 아니다.
- **새 행 F-07(`test_writer_batch.py`, 56 node):** 묶음 도중 다른 스레드가 `abort()`를 요청하면, 진행 중인 묶음은 journal을 쓰지 않는다.
  - 2트랙 gate rig, `alternating(25)`, 대상 묶음 2(F행과 같음)
  - `after("sync", "audio.pcm", 2)` hook(consumer 스레드, `_operation_lock` 보유 중)에서 도우미 스레드가 `rig.local.writer.abort()`를 부른다.
  - `writer._closing`이 참이 되기를 기다린 뒤(abort는 그 뒤 lock을 기다린다) 그때의 사건 수를 적고 돌아간다.
  - **기대:**
    - `storage_failed`
    - 확인 묶음은 `rig.done == [1]`
    - 요청 뒤 `write` 사건 0(journal 포함)
    - 도우미 스레드는 10 s 안에 끝남
  - **MB8에서:** 요청 뒤 `("write", "blocks.jsonl", 2, …)`가 생겨 실패한다(죽임).
- **봉인 표 MB8 사상 정정:** MB8 → F-05에서 **MB8 → F-07**로 바꾼다. 사례 문서 r6 절의 "이제 F-05가 MB8을 죽인다" 문장을 이 내용으로 바꿔 쓴다(r6 절은 아직 검토 전이다).
- **다시 돌릴 것(가벼움, 한 번에 하나):**
  - L5: `test_writer_batch.py` 후보 LF(56 passed 기대)
  - L6: MB8 × F-07 단일 node(실패 기대)
  - L7: MB8 × F-05 단일 node(통과 기대, 이 관찰의 재현)

## 사후 관찰: `build/def-writer-throughput/impl/r6/heavy/post-1.md`

**슬롯 사후 관찰 1(rcy-claude-p9, 01:08Z, 고침 전 기록).**

- `slot-note.md`(봉인 `d0c49fa6`, 01:07:54Z) §1의 "WRITER `run.py` 바뀌기 전 hash `e8619a6f5960c87e`"는 표시 착오다.
  - 앞서 `grep -n … sha256.txt | cut -c1-16,65-`로 본 값을 옮겼다. 그 출력은 `11:` 접두 때문에 hash 앞 13자와 끝 3자가 붙은 문자열이었다.
- 실제 값은 `impl/r6/sha256.txt`의 `tools/run.py` 줄 전체이고, 지금 파일의 sha256과 같다(아래 명령 출력으로 확인). 앞 16자는 `e8619a6f5960c244`다.
- 봉인된 기록은 고치지 않는다. 이 관찰이 그 한 값을 대신한다. 다른 사실은 바뀌지 않는다.

## 사후 관찰: `build/def-writer-throughput/impl/r6/heavy/post-2.md`

# DEF-WRITER-THROUGHPUT r6 HEAVY 사후 관찰 2(A~F 결과 판독 때 발견) — rcy-claude-p9

- **봉인:** `slot-note.md` `d0c49fa6`, 사후 1 `87b9364a`는 바꾸지 않는다. 이 관찰은 고치기 전에 쓴다. 고칠 것은 없고, 판정은 root 몫이다.
- **판독 도구:** `heavy/tools/heavy_read.py`(runs/ 읽기만). 출력은 `junit-check.txt`, `memory.txt`다.

## P-H1. 슬롯 기록의 KILLED 문장보다 약하게 죽은 변이 셋

**슬롯 기록 §1 "결과 읽기":** "변이의 KILLED는 `returncode != 0`이고 STOPPED가 아니며, junit에서 목표 node가 모두 실패인 경우다."

**관측(A, 변이 16 × 새 두 모듈):**
- 16개 모두 rc 1이다. 변이마다 봉인 표의 죽일 행 가운데 적어도 한 행은 node가 모두 실패했다.
- 그러나 셋은 봉인 표에 적힌 행 일부가 통과했다.

| 변이 | 봉인 죽일 행(`case-space.md` §3) | junit |
| --- | --- | --- |
| MB6 writer 순서 섞임 | T-02, B-06 | T-02 1/1 실패, **B-06 0/1** |
| MB11 N1을 r1 식으로 | WL-11, N-02(빠른 host) | WL-11 1/1 실패, **N-02 0/1** |
| MB13 `get_many`가 packet을 쪼갬 | Q-03, B-02 | Q-03 1/1 실패, B-02는 `b02a` 실패·**`b02b` 통과** |

**판독:**
- WRITER 봉인 경우의 수(`case-space.md`, 추록 1~4)에는 "목표 행 전체" 규칙이 없다(지정 grep 0). r5 사후 3은 "실패 행에 봉인 표의 죽일 행이 들어 있다"로 읽었고, 같은 세 변이를 같은 꼴로 적었다(MB6 T-02, MB11 WL-11, MB13 Q-03·B-02).
- "모두"는 이 슬롯 기록이 처음 쓴 문장이다. 그 문장대로면 셋은 KILLED가 아니고, 봉인 표 기준으로는 KILLED다.
- **행별 뜻(판단):**
  - N-02는 봉인 표가 "(빠른 host)" 조건을 붙인 행이다.
  - B-02b("첫 packet은 혼자 cap을 넘을 수 있음")는 쪼갬이 아니라 cap 초과에 대한 행이다. MB13이 바꾸는 쪼갬은 B-02a가 본다.
  - B-06(넘김이 완료 블록의 큐 순서를 지킴)은 MB6에서 통과했다. 원인은 분석하지 않았다.

**처리:** 고치지 않는다. 보고에 두 기준을 함께 적는다(봉인 표 기준 16/16, 슬롯 기록 문장 기준 13/16). 어느 쪽으로 셀지는 root가 정한다.

## P-H2. r521 보고의 정정: 두 파일에 죽일 행이 있는 WRITER 변이는 0이다

**내가 root에 보고한 것(r521 확인):** "봉인 기준 두 파일에 죽일 행이 있는 WRITER 변이는 MB9 하나다. 적응 seam의 `hct`·`mci` 두 칸이 그 행이다."

**맞는 판독:**
- 봉인 표 MB9 줄(`case-space.md:223`)은 "AU 짝은 아님. 적응한 seam(예: `test_recording_control` slow)과 T-01"이다.
- 이 줄의 운용은 `report-r2.md:35-36`이 정했다. B 단계는 MB9를 적응 선택 14에 걸고, 그 선택은 **통과**를 기대한다. 이유는 `append` → `append_batch((block,))`라서 블록마다 감싼 seam이 그대로 보기 때문이다. 죽이는 것은 새 모듈 T-01·T-02다.
- r5 보고 B와 이번 B도 14/14 통과이고, MB9는 A에서 21개 실패로 죽었다(T-01 1/1).
- 그래서 판정 r17의 "봉인 죽일 행이 두 파일에 있는 WRITER 변이"는 **0**이다. 두 파일(`hct`·`mci`)은 MB9를 건 채 통과해야 하는 적응 seam이다.

**재기준 때의 제안(root 결정):** 병합 tree에서 두 모듈 LF·CRLF에 더해, B의 `hct`·`mci` 두 선택을 MB9를 건 채 다시 돈다(기대는 통과). 병합된 두 파일의 적응 seam이 여전히 블록 단위인지 보는 값싼 확인이다.

## 사후 관찰: `build/def-writer-throughput/impl/r7/post-1.md`

# DEF-WRITER-THROUGHPUT r7 사후 관찰 1(재실행 판독 때 발견) — rcy-claude-p9

- **봉인:** `rebase-note.md` `4d52fb43`은 바꾸지 않는다. 고치기 전에 쓴다.

## P-R7-1. X0이 node id가 아니라 파일별 개수를 냈다

- **기록 §5 X0의 기대:** 두 모듈 `--collect-only -q`에서 기준 `5ff8dd44`과 r7 후보의 node id 목록이 같다.
- **관측:**
  - `run.py`가 이미 `-q`를 넣는다. 여기에 `rerun.sh`가 `-q`를 하나 더 주어 `-qq`가 되었다.
  - 그래서 출력은 파일별 개수뿐이다: `test_health_checkpoint_thread.py: 53`, `test_management_commit_isolation.py: 27`.
  - 두 출력은 bytes까지 같다(`r7-x0-base`·`r7-x0-cand` stdout).
- **판독:** 개수가 같다는 것은 id가 같다는 것보다 약하다. 정적 근거로는 병합본 − theirs의 바뀐 줄(`merge/out-minus-theirs.*.txt`)에 `def test_`·parametrize 줄이 0이다. 그래도 기록이 정한 값은 id 목록이다.
- **고침:** `-q`를 하나만 주고 X0 두 실행을 다시 돈다(라벨 `r7-x0ids-base`·`r7-x0ids-cand`, 각 10 s 안팎, 슬롯 안, `own_procs` 0 확인 뒤). 그다음 stdout의 node id 줄을 비교한다. 처음 두 실행 결과도 남긴다.

## 사후 관찰: `build/test-residual-guard/impl/r2/heavy/post-1.md`

# TRG r2 HEAVY 사후 관찰 1(재실행 뒤 정리 때 발견) — rcy-claude-p9

- **봉인:** `heavy/slot-note.md` `f0410425`와 공통 슬롯 기록 `d0c49fa6`은 바꾸지 않는다. 고치기 전에 쓴다.

## P-T1. G20 변이가 남긴 고아 worker를 `own_procs`가 놓쳤다(L34 잔류)

**관측:**
- 재실행이 끝난 뒤 TEMP에 `rcy-p9-rg-mutr2-G20`이 남았다. 지우려 하자 `tmp/bt/test_rg_a09_an_idle_process_po0/project`가 "Device or resource busy"였다.
- 프로세스 PID 18848이 살아 있었다.
  - 명령줄: base Python `Python313\python.exe -B -s -X utf8 -c "from multiprocessing.spawn import spawn_main; spawn_main(parent_pid=43760, …)" --multiprocessing-fork`
  - 생성 03:38:29Z로 G20 실행 중이다. 부모 43760은 이미 없다. 작업 집합 16.2 MB, 자식 0
- **원인(판독):**
  - G20 = "process pool 깨움 없음"이다(`mutants/G20.json`이 `_threads_wakeups` 순회를 빈 목록으로 바꿈). 목표 행 A09는 닫지 않은 `ProcessPoolExecutor`다(`case-space.md:120`·`:187`).
  - 변이 아래에서 pool worker가 깨워지지 않았고, 시험 process가 끝난 뒤 worker가 고아로 남았다.
  - `own_procs.py`는 명령줄의 `rcy-p9-`나 runner 경로로 내 python을 찾는다. multiprocessing worker는 base Python(`sys._base_executable`)으로 뜨고, 명령줄에 둘 다 없어 0으로 셌다.
- **영향:**
  - 03:38:29Z부터 이 관찰까지, `own_procs 0`이라 적은 이후의 가드(TRG 변이 G21과 끝, WRITER r7 X0~X6, TRG r3 Y1~Y3)는 사실 잔류 1개와 함께 돌았다.
  - 유휴 process라 CPU 부하는 없고, 커밋 여유는 그 사이 9.89 GB 이상이었다. 결과 판정을 바꿀 근거는 보지 못했다(판단).
  - 그래도 L34 "잔류 0"은 지켜지지 않았다.

**처리:**
1. 이 관찰을 봉인한 뒤 PID 18848을 `taskkill /T /F`로 끝내고, TEMP tree를 지운다. 둘 다 내 실행이 남긴 것이다.
2. 결과 재실행은 하지 않는다. root가 정한다.
3. **도구 제안(다음 판):** `own_procs.py`에 "부모가 없는 `multiprocessing.spawn` worker"와 "cwd·명령줄이 내 TEMP tree를 가리키는 process" 규칙을 더하고, dummy로 증명한다.
