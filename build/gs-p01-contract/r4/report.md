DRAFT_READY

# GS-P01-CONTRACT-R4 작성 보고

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: root r18 (1)
- 입력: pB 비작성자 재확인 `r3-review-pb/report.md` `6742f4d5…`(ACCEPTABLE, S3 3)
- 자기 최종 승인은 하지 않았다. 같은 모델 사이의 작업이다(D06 예외).
- r1~r3 파일은 고치지 않았다.

## 1. 반영 요약(상세는 response.md)

- **R3PB-01:** S1에 `GSP01C-S1-STARTED-A2` 1행을 더했다(c 70, 전체 466). STARTED를 단일 helper 제외 근거에서 뺐고, STARTED × A3은 동치류로 제외했다.
- **R3PB-02:** 단위 b b.0 RV-01 대응표를 OBS1-FIX r2(REVIEW_READY `c1cb973e…`) 기준으로 다시 썼다.
  - Q5 분할: D=A는 OB-05a·05b, D=P는 OB-09다.
  - Q6 분할: OB-01·02다.
  - M1의 보조 후보는 X9~X11, M9의 보조 후보는 X8이다.
  - R1 15행은 RM-01·RM-05·RM-02a~e로 접힌다.
  - 덮지 않는 부분은 R1c 하나만 남는다.
  - 재고정 범위를 넓혔고, D=E 행 주의 5개를 b.3에 넣었다.
- **R3PB-03:** a.4·b.4·c.4에 case ID 형식 표와 필수 변이 28의 정의·검출 행을 넣었다.
  - 고정: MC-2는 맨 앞 변형, M15는 문구 교체, M5는 C-R6 단일 상수 1 span(검출 9행)이다.
  - 정정: MO-1 검출은 11행, MO-2 검출은 55행이다(STARTED 제외, RT는 GD-10a 뒤).
  - MG10 필수 검출은 4행이다. MO-9는 해당 없음, MLT-3은 실행 조건을 적었다.
- **pB 관찰:**
  - MG9 필수 여부를 결정 요청 GD-22b로 올렸다.
  - 문구 정밀도 3건(재선택 제외 수치, `audit()` 정의 행, b 예외 12일 때 직접 요구 15)을 고쳤다.
  - 재계산 시점을 밝혔다.
- **분모:** 466(a 276, b 120, c 70). r4 ID는 r3 465개를 모두 포함하고 `GSP01C-S1-STARTED-A2` 1개만 더했다(스크립트 대조, 빠진 것 0).

## 2. root가 확인할 것

1. **결정 대기:** GD-08a·09a·10a·15a·24~27, GD-22a의 남은 10개, 새 GD-22b(MG9 필수 여부), OBS-8.
2. **RV-01 해석:** 판정 문구 "Q5/Q6->OB-01/OB-02/OB-05"를 r2 분할(Q5 → OB-05a·05b·09, Q6 → OB-01·02)로 읽었다. OB-09·OB-05a·05b는 판정 문구에 없으므로 확인이 필요하다. 보조 변이(M1 + X9~X11, M9 + X8)를 추적에 적을지, R1c 처리도 정해야 한다.
3. **C-R6 보강:** M5를 단일 span으로 만들려고 "안전 실패 집합을 모듈 상수 하나로 둔다"를 더했다. 구현 제약이 하나 늘어난 것이다.
4. **GS-P01a 배정 문구 차이(r15):** 시험 파일명, 사례 문서명, 분모(238 → 276)가 계약과 다르다. r18 (2)에서 p9는 계약 이름과 276으로 구현한다.

## 3. 검증

- **하위 에이전트 3개를 썼다(D07). 모두 비작성자 검토자가 아니다.**
  - OBS1-FIX r2 대응 조사(`research/obs1-r2-map.md`)
  - 변이 정의·ID 형식 수집(`research/mutant-defs.md`, FOUND 51 / NOT_FOUND 0)
  - r4 사실 대조(`factcheck.md`, MISMATCH 1 / NOT_FOUND 1 / OVERSTATED 3 / INCONSISTENT 8 / MATCH 21)
- **결론은 원문으로 확인한 것만 넣었다.** 대응표는 r2 `response.md:39`, `case-space.md` 87~94·106~122·211~220행, r2 후보 `main.py:505-517`로 확인했다. 변이 정의는 표본을 원 출처와 대조했다.
- **사실 대조 지적 13건을 모두 처리했다.**
  - MO-2 검출 수를 61에서 55로 고쳤다.
  - §2의 MO-9를 정리했다.
  - b.3 M5 정의를 r4로 맞췄다.
  - 덮지 않는 부분 수를 정정했다.
  - "`:766`·`:1214`를 지나는 행은 없다" 과장을 "주입·단언 행 없음"으로 좁혔다.
  - X7 치환 문자열 표기를 바로잡았다.
  - 편집 기록의 자리표시 2개를 실제 문장으로 바꿨다.
  - 재계산 범위를 r3 값으로 한정했다.
  - §5 제목과 대기 목록에 GD-22b를 넣었다.
  - 약어 C3·CS2를 풀어 썼다.
  - §3 OBS1-FIX 상태와 입력 목록을 갱신했다.
  - b.4 "28" 표현을 고쳤다.
  - NOT_FOUND 1건(report 부재)은 이 파일로 해소했다.
  - 고친 뒤의 재대조는 하지 않았다.
- **하위 에이전트 규칙 위반 1건:** OBS1-FIX r2 조사 하위 에이전트가 비교용 BASE main.py를 `C:/Users/gangd/AppData/Local/Temp/base_main.py`에 실수로 만들었다가 즉시 지웠다고 보고했다(그 조사 §8). 지정 산출 밖 쓰기다. 내용은 BASE와 같았고 지금은 없다.
- **실행:** `case_ids_r4.py`(ID 열거·assert)와 `assemble_r4.py`뿐이다. 시험·변이·Git 쓰기·자동 메모리는 0이다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 53330 | `cc36dc486c8ae2cc8b1f24cf043e6df7986552886aea9c7c9327064d263a77eb` |
| `cases.md` | 47437 | `4df90e708bce0594c59a47932ce419f65c0297032bed6cf497090450092fe488` |
| `response.md` | 5631 | `2946470ee88aa6f94fef91f9d9694fa62d1b23a8730a16e1e6102a03e5b0672f` |
| `factcheck.md` | 15744 | `0201c2a98ef0500c1fee2bc6e7e887f4ad989a980c3b715349dabfc59987b023` |
| `research/obs1-r2-map.md` | 40573 | `7e4784474a32d2b8ab1cb1840b25e5e07d6373e87ce0377a76720ae9fce27595` |
| `research/mutant-defs.md` | 33924 | `2e428b7268f3b6fbdbeefdd0fa835b06eaad6dd0d359e26f5a7cf5416665ef56` |
| `research/mutant_defs_calc.py` | 6778 | `1003b1c92d919e7b05643e800bd30f004ee5fd101d0008e3bb11f01cf5a56112` |
| `work/case-ids-r4.json` | 15850 | `6829e22df668054f03c60407d3687a24642011391a92a2e589091b7cb71a783d` |
| `work/case_ids_r4.py` | 6801 | `11bf12ccd9b79167406603d900db685c37ee633bd66c93c04f9ff8c4fbbdccb4` |
| `work/assemble_r4.py` | 1245 | `57921ed448d71cc4fa08d6dc742afc2cf67f3441d7f2701103f7f30119078c1f` |
| `work/edits-r4.json` | 52000 | `abe3b21c47bf806b7d61e3a7c25e373e1cf63ba49636ea70840b7c727d85f4b7` |
| `work/unit-a.md` | 15235 | `9bbeef70e30d60a70d0095cfedff2fab2d71e7fe52dbefe82236fa1d58033595` |
| `work/unit-b.md` | 33759 | `996bf76716c3283edcd644683085f9cd307576bed25a94c5e59e5d3f98208b10` |
| `work/unit-c.md` | 21126 | `5b30198d335986c6eacb51cb86272b86a4c7977e66128a8e07a7aefbcc9ee069` |
| `work/contract-head.md` | 17354 | `13f7ac613d00877dd0ea552c294e8db4453bc5994cba8520ea0963847f578350` |
| `work/contract-tail.md` | 7085 | `45ed235f3745e3cc082346ee4e09cd926a242e9f661c3ac413c63b8b64674da0` |
| `work/cases-head.md` | 5782 | `0ce79485caf4cb543d0b255c50df2f258a6bfbbc31845bf6f0d6d4502730ba35` |
| `work/make_report.py` | 5546 | `42a0c803bbfa3ec7c3d093836eb31b554bd97cfcd265b79db441aa531d5b4248` |
