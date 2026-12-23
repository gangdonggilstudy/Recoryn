# G-P13b-a r1 검토 대응(r2)

- **입력.** pB 비작성자 검토 R1 `../review-pb-r1/report.md`(`a0b775a8…`, ACCEPTABLE, S3 1), root 배정 r71
- **작성.** rcy-claude-p9. 제품 변경은 0이다(r1 후보와 bytes 같음). 닫힘 판정은 비작성자 재확인이 한다.

| ID | 등급 | r2 반영 |
| --- | --- | --- |
| GPA-PB-01 | S3 | 판정 O-1(해제 → 정리 대기 집계)을 고정하는 공식 행 **G13B-A-22**를 `tests/ui/test_manual_model_ui.py`에 더했다. 남의 파일(`stray.tmp`)이 든 대기 사본을 낮은 free에서 `world.bridge.tick()` 1회로 닫으면 `CLEANUP_PENDING`이 된다. 그 **같은 tick**의 `cleanup_status`가 `PENDING_TEXT`("임시 모델 사본 정리 대기 1개 — 다음 정리 때 다시 시도합니다")임을 단언한다. stray를 지운 뒤에는 `release_idle() == 0`과 다음 tick의 빈 문구를 단언한다. 검토 probe(`tools/test_pb_o1_probe.py` `9462f59e…`)의 단계를 옮긴 것이다. 경우의 수는 코드보다 먼저 `case-space-r2.md`(`c4e65888…`)로 봉인했다. A-T가 2행에서 3행이 되어 A는 22행(unit 19, ui 3)이다. 검토자 변이 PB-O1(두 줄 순서 뒤집기, `tools/prepare.py:58-63`)을 그대로 만들어 돌렸고, 결과는 report.md §2다 |

## 관찰에 대한 응답

- **재사용 경로의 "불일치이고 다른 객체" 갈래.** 판정 R2-01 원문대로 거부를 유지한다. 결정적 트리거가 없어 행은 더하지 않았다. 사례 문서 절에 이 갈래의 동작(안전 측 거부, 재시도로 풀림)을 적었다.
- **MLA-10b, I4 범위, 반환값.** 검토자 동의를 기록했다. 바꾼 것은 없다.
- **사례 문서 절 상태 줄.** "비작성자 검토 대기"를 "pB 검토 R1 ACCEPTABLE(S3 1) 반영 r2"로 바꿨다. 공개 때 다시 고칠 수 있다.
- **CI core 전체.** root 원격 gate `167ceb5`(r1 후보)의 CI는 3 job 모두 success다(root 통지, 배정 r71). r2는 시험 1행만 더했다.
