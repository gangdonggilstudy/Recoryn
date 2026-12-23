# 체크포인트: GS-P01-CONTRACT-R3-RECHECK(rcy-claude-pb, w5:pB, root 배정 r17)

## 고정 입력

- 대상: `build/gs-p01-contract/r3/`. report `a587f4f9…`(DRAFT_READY, 작성 p9), contract `07015d90…`, cases `5ba43021…`, response `2d605fe3…`.
- 기준:
  - `decisions-r1.json` `512c4d51…`
  - `decisions-r2.json` `cc12dc1f…`(GD-23 A, GD-22a MG10·MG11, RV-01, RV-02, GD-11a)
  - pA r2 검토 `r2-review-pa/report.md` `5e045f20…`(ACCEPTABLE, S3 RV-01·RV-02)
- 나는 계약 작성자(p9)도 r2 검토자(pA)도 아니다. 시험 실행 없는 문서 재확인이다.

## 분담(쓰기 대상 분리)

- 하위 에이전트 1: 분모·ID·변이·RV-02 집계 재계산 → `recount-pb.md`, `recount-pb-calc.py`
- 하위 에이전트 2: OBS1-FIX r1/r2 대응 → `obs1-map.md`
- 나: GD-23 A, MG10·MG11 필수, RV-02 전제·fixture 범위, GD-11a를 원문(계약과 소스)과 대조 → `report.md`

## 진행

- [x] 입력 읽기(판정 r1·r2, pA r2, r3 report·response)
- [x] 하위 에이전트 2개 시작(RAM 16.1 GB, 커밋 여유 4.9 GB)
- [ ] 내 대조(GD-23, MG10·MG11, RV-02, GD-11a)
- [ ] 하위 결과 직접 확인과 반영
- [ ] report.md(첫 줄 ACCEPTABLE/CHANGES_REQUESTED)

## 내 대조 결과(중간)

- GD-23 A: C-G3b(계약 a.2)와 G2B T·D 기대(cases a.3 79행)가 판정과 맞다. 6행 = E2·E3 × ECR 순서 × {stt-T, summary-T, summary-D}. 근거 privacy.py `:1175`·`:1546-1550`·`:1565-1570`·`:1681`은 원문 일치. 검출 변이 MG9는 선택 → 관찰(root 결정 권고).
- MG10·MG11: cases §2 필수 표와 c.3에 있고, 검출 행(G05-A1, S1-EXPORTED)이 분모 안에 있다. 산술 26+2=28, 29+2=28+3.
- RV-02: 계약 §2.1 6항, b.3·c.3 항목이 있다. library.py `:384-386`·`:1250`·`:1284-1291`·`:1370`·`:1418`·`:1455`·`:3398`·`:3831`, main.py `:170-172`·`:422-427`는 원문 일치. main.py에 Job 호출 0이므로 'Job 전이 행 없음'도 맞다. device_policy `audit()` 인용 264-275는 정의가 266부터(사소).
- GD-11a: §2 I2 예외 문단과 C-O5가 있다. `_alert_text` 대입은 fb6c500 162(초기 None)·1457, 4d7b297 1460뿐이고, `start()`가 `_health.clear()`(desktop.py 124-126)를 한다. 원문 일치.
- 발견 후보: c.3의 S1×{A2,A3} 제외 근거(단일 helper)가 helper를 거치지 않는 STARTED에는 맞지 않는다. GD-11a 근거(시작이 alert 원천을 끝냄)를 고정하는 STARTED×A2 행이 없다 → S3.
- QTIMER 행 이동표는 hunk와 일치한다.
- 하위 2(OBS1-FIX 대응) 결과: `obs1-map.md`(`70556850…`) MAP CONSISTENT 15 / DRIFT 4 / UNDETERMINED 2. DRIFT는 직접 확인했다.
  - r2 `response.md:39`(`c0aed7bc…`): Q5 {A,P} → OB-05a·05b·OB-09
  - r2 사례 문서(`438d02d5…`) 17·18·20·85·90·93행: RM-02a~e·RM-03a~e, X9~X11, OB-09·RM-05·X12
  - 판단: M1·M2·M9·Q6 대응은 유지된다. Q5 대응과 미대응 ①·②가 r2에서 바뀐다. r3의 재고정 문장(197행)이 '인용 행'만 대상으로 해서 범위가 좁다 → S3 발견 후보.
- 하위 1(재계산) 결과: `recount-pb.md`(`545785ab…`) MATCH 74 / MISMATCH 0 / UNDETERMINED 5. 스크립트(`44a240b6…`)를 다시 실행해 같은 집계를 얻었다. M6~M15 정의가 r1에만 있다는 점(r1 cases-draft 253~256)도 직접 확인했다.

## 마감

- `report.md` raw sha256 `6742f4d5dde11b7acc70abce01bbae7a7a844ac1da21184cf1d4b303509cc4c2`. 첫 줄 ACCEPTABLE, OPEN S3 3(R3PB-01 STARTED×A2, R3PB-02 OBS1-FIX r2 대응 재고정 범위, R3PB-03 옮길 정의 누락).
- 대상 r3 파일 hash는 시작 때와 같다.
- 다음: root 판정을 기다린다. FIX-R17이 REVIEW_READY가 되면 recheck-r9가 배정된다.
