# G-P13b 계약 r1 검토 대응(r2)

- **입력.** 비작성자 검토 `../review-root-r1/report.md`(CHANGES_REQUESTED S2 2 / S3 11)와 root 판정 `../decisions-r1.json`
- **작성.** rcy-claude-p9. 각 항목을 판정대로 반영했다. 판정이 정하지 않은 세부는 새 결정 D13·D14·D16으로 올렸다(계약 §5).
- **닫힘 여부는 비작성자 재확인이 판정한다.**

| ID | 등급 | 판정 | r2 반영(위치) |
| --- | --- | --- | --- |
| GP13B-R1-01 | S2 | option 2 | 대조를 `diarize()`에서 `_decode` 뒤, try 밖에 둔다. 그래서 `DIARIZATION_MODEL_CHECKSUM`이 성립한다(계약 §3.2 첫 항목). `tests/unit/test_diarization.py`를 b 파일 집합에 넣었다. `test_diarization_independent.py`의 적응 범위를 `:301-330`·`:441-527`로 넓혔다. fake child는 받은 description의 `artifact_digest`를 싣는다(§3.2 fixture 적응 표, root 승인 항목, 기대 변경 0). 바꾸지 않는 곳과 이유도 적었다(계약 시험 `:385-400`, decode 표, `_worker` 직접, bridge fake 3곳). `diarization_files` 반환형 변경이 직접 호출 2곳에 영향 없음을 적었다. 대조 위치 변이 MGb-8(try 안)을 필수로 두었다(G-02) |
| GP13B-R1-02 | S2 | 채택 | C-a1에 해제 절차 ①~⑤를, C-a3에 경쟁 기대를 적었다. hook 행 A-17(`disk_usage` 안 획득)과 역순 행 A-18(guard release 직전 획득)을 더했다. 필수 MLA-10(재확인 없이 닫음)과 MLA-17(표에서 빼지 않고 닫음)을 두었다. 스레드 `join(5)` 규약으로 교착을 FAIL로 바꾼다(cases §1) |
| GP13B-R1-03 | S3 | (가) | C-a4 ⓑ: 사용 중 불일치는 복제 없이 이번 Job을 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다. 마지막 release 뒤 다음 획득에서 retire한다. 행 A-07과 변이 MLA-11(공유)·MLA-12(복제)를 더했다. code 구체값은 D14로 올렸다(권고 A, `_exact_listing` 기존 code) |
| GP13B-R1-04 | S3 | 채택 + (나) | cases a.1 인자표를 상태 × evidence × 트리거 × 이름 목록 × free × 볼륨 등급 × 역할 × 구동 × 경쟁 × 사본 수로 다시 적었다. a.2에 부분 가족별 Ω → F → E와 축약 근거를 적었다(A-S 12→10→4, A-L 16→12→5, A-R1 16→16→6, A-R2 2→2→1, A-R3 3→3→2, A-R4 1, A-T 2). 공용 예비량 함수(C-a6)와 변이 MLA-13·14를 두었다. 볼륨 등급 행 A-10~13, 같은 볼륨 사본 2개 행 A-16(MLA-15), 역할 행 A-08(화자 재사용), `listdir` OSError 행 A-09를 더했다. 조회 경로는 경로 선택형 Disk fake로 모든 해제 행에서 단언하고, MLA-16(부모 경로 조회)을 두었다 |
| GP13B-R1-05 | S3 | (다) | 해제는 `free < reserve − 256 MiB`일 때만 한다(C-a1). 경계 행은 정확히 `reserve − 256 MiB`(유지)와 1 byte 아래(해제)이고, 두 볼륨 등급 모두에 둔다(A-10~13, 손 계산 a.4). 근거는 C-a7에 적었다. 폭 없음 변이 MLA-7을 두었다 |
| GP13B-R1-06 | S3 | 채택 | ME-1 span을 `ui/models.py:731-737` 지역 변이로 고정했다. ME-2는 `Yes \| Cancel`과 `!= No`로 구체화했다. ME3(`ui/main.py:772`)와 ME4(`ui/models.py:752` 뒤 `attestationChanged.emit(None)`)를 필수로 올렸다. 모달 중 축에 `window._tick()` 값을 더해 E가 12에서 18이 되었다. ME4 oracle은 privacy `_fact_epochs`·`_command_nonces`와 Job 수 불변이다 |
| GP13B-R1-07 | S3 | 채택 | F-02 기대를 손으로 `calls == [0, 0, 2000]`으로 정했다. 검출 변이 MF-5(`ai_bridge.py:858` 경로 key)를 두었다. F-01에 `config_key("summary", session_id=…)` 불변 단언을 더했다. MF-4는 checkpoint 쪽 절반(`app/ai.py:400` `seen = set()`)만 남기고, `_live_snapshots` 절반은 등가로 뺐다(`ai_bridge.py:1032`). MF-1 span도 `:858`로 구체화했다 |
| GP13B-R1-08 | S3 | 모두 반영 | G-03은 다른 bytes(`variant=b"-other"`)이고 두 `by_hand` digest가 다름을 먼저 단언한다. G-04(누락)와 G-05(초과, 회귀)를 다른 ID로 나눴다. G-06 기대 code를 손 literal `DIARIZATION_MANIFEST_INVALID`로 적었다. MGb-3은 지웠다(정리 절반은 `finally`라 만들 수 없고, 나머지 절반은 MGb-1과 같다). G-01은 손 canonical digest(`by_hand`)도 단언한다. 미완료 응답 행 G-07과 MGb-7, child digest 누락 MGb-9를 더했다 |
| GP13B-R1-09 | S3 | D12 B, (바) | G13R1-04는 별도 문서 단위 G-P13b-d다(계약 §3.4, 유형 정책·설계). c는 c-e·c-f·c-i로 따로 공개할 수 있다(§3.3). 주석 정정 위치는 D13으로 올렸다 |
| GP13B-R1-10 | S3 | 채택 | 기준을 `e76cf56`으로 바꿨다. 진행 중 단위 표(G11b, X1-TICK-FIX, GS-P01b·c, priv-qtimer-s3, G-P09b)와 영향을 적었다(계약 §4). I4 근거 문장을 HEAD 순서(`main.py:1447`·`:1448`)로 고치고, X1 뒤에도 I4는 유지된다고 적었다. c-e·c-f UI 행과 변이 span은 공개 시점 HEAD에서 다시 고정한다 |
| GP13B-R1-11 | S3 | 채택 | 새 MainWindow fixture는 가짜 CredentialVault가 의무다(I6, §3.3). c-f는 import한 `ui` fixture가 vault를 바꾸지 않으므로 모듈 autouse fixture로 먼저 바꾸고, 행 시작에서 단언한다. a의 UI 행은 기존 `world` fixture의 가짜 vault(`:460-472`)를 쓴다 |
| GP13B-R1-12 | S3 | (가)~(바) 판정 | 계약 §5에 판정 완료 표로 옮겼다. (마) 배정표 정정은 root가 U2 문서 commit에서 한다(§0). r2에서 새로 생긴 결정은 D13·D14·D16이다 |
| GP13B-R1-13 | S3 | 채택 | `work/case_ids.py`가 cases 표를 읽어 ID·단위·층·변이 검출 행을 센다. §0 합계, E 직적 순서, a.4 경계값, 변이 ↔ 행 상호 참조를 대조한다. 층별 수를 손 상수로 두지 않는다. 구현 단계의 ID 감사는 수집된 node ID에서 센다(cases §0) |

## 수의 변화(r1 → r2)

| 항목 | r1 | r2 |
| --- | ---: | ---: |
| 행 | 33(a 12, b 5, c 16) | 50(a 21, b 7, c-e 18, c-f 2, c-i 2, d 0) |
| 층 | unit 16 / ui 16 / integration 1 | unit 28 / ui 22 |
| 필수 변이 | 20(a 11, b 4, c 5) | 33(a 19, b 6, c 8) |

- **인용 factcheck.** 읽기 전용 하위 에이전트 1개가 e76cf56에서 대조했다. 결과는 OK 144 / LINE 0 / WRONG 0 / UNVERIFIABLE 1(build/ 문서)이다. 인용 밖 지적 10건 중 9건은 문서를 고쳤고, 변이 이름 표기 1건은 이름을 유지하고 규칙 주석을 더했다(`work/factcheck.md`, `work/factcheck-fixes.diff`).
- b의 G-04는 r1에서 integration(decode 표 확장)이었다. r2에서는 신규 unit 모듈에 둔다. 공용 시험 파일의 변경을 fixture 적응으로만 한정하려는 것이다.
