DRAFT_READY

# GS-P01-CONTRACT-R3 작성 보고(재개 r16 갱신판)

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: root r12. 한도 체크포인트 뒤 재개 r16에서 이어서 끝냈다.
- 입력
  - pA 비작성자 검토 `r2-review-pa/report.md` `5e045f20…`(ACCEPTABLE, S3 2)
  - root 판정 R2 `decisions-r2.json` `cc12dc1f…`
  - 재개 때 새로 생긴 OBS1-FIX 비작성자 검토 R1 `gs-p01-obs1-fix/review-pa-r1/report.md` `8b2d7229…`
- 자기 최종 승인은 하지 않았다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- r1·r2 파일은 고치지 않았다. 이 보고는 체크포인트 때의 r3 report(`6cea4d42…`)를 대체한다.

## 1. 반영 요약(상세는 response.md §1~§6)

- **판정 R2**
  - GD-23 A: T·D에서 nonce를 교체한다. G2B 6행의 oracle을 닫았다.
  - GD-22a: MG10·MG11을 필수로 올렸다. GS-P01 필수는 28(a 6, b 11, c 11)이고, OBS1-FIX 대응 3은 따로 추적한다. 권고는 10개다.
  - RV-01: 대응표를 넣었다.
  - RV-02: contract §2.1에 영수증 전제와 fixture 범위를, b.3·c.3에 단위별 항목을 넣었다.
  - GD-11a: I2 명시 예외로 적었다.
- **재개분**
  - OBS1-FIX 검토 R1의 확인 내용을 RV-01 절에 반영했다.
  - 독립 재계산 지적 A1~A6을 반영했다. r1 선택 변이 5개를 복원했다.
  - 최종본 재대조 지적 P1~P10을 반영했다.
- **분모:** 465행(a 276, b 120, c 69). 작성자 열거와 독립 재계산이 같다(79/79).
  - `work/case-ids-r3.json`은 r2 `case-ids-r2.json`과 byte 단위로 같다(`04c24b88…`).
- **새 관찰 OBS-8:** 목록 조회가 실패해 선택이 사라지면 이전 세션 상세가 남는다. root 판단으로 넘겼다.

## 2. root가 확인할 것

1. **GS-P01a 배정 r15(pA)의 문구가 계약과 다르다.** 시험 파일명, 사례 문서명(단위별 문서인지 통합 문서의 G02B 절인지), 분모(238은 r1 값이고 r2·r3는 276)다. pA에게 r3 기준을 알려야 한다(response §6).
2. **판정 대기:** GD-08a·09a·10a·15a·24·25·26·27, GD-22a의 남은 10개, OBS-8.
3. **OBS1-FIX r2 공개 뒤 재고정:** RV-01 대응표의 인용 행은 OBS1-FIX r1 문서 기준이다. r2 공개판으로 다시 고정해야 한다.

## 3. 검증

- **분모 독립 재계산**(하위 에이전트, `recount.md`): 작성자 스크립트 없이 문서 산식만으로 계산했고 RECOUNT MATCH 79 / MISMATCH 0이다.
- **사실 대조 1차**(`factcheck.md`, 체크포인트 전 판 대상): MISMATCH 2 / NOT_FOUND 1 / OVERSTATED 1 / MATCH 62. 모두 반영했다.
- **최종본 사실 재대조**(`factcheck-r2.md`): MISMATCH 4 / INCONSISTENT 6 / MATCH 66, 조립 누락 0.
  - 10건 모두 원문으로 확인하고 고쳤다(`work/edits-r3.json`의 "resume-r16 factcheck-r2" 항목, 전체 75항목).
  - 대조 도중 내가 재조립해서 일부 항목은 두 판에 걸쳐 확인됐다. **그 뒤의 최종판(아래 hash)은 다시 대조하지 않았다.**
- **직접 확인한 원문 행**은 이전 판 §2와 같다. 재개분은 다음을 원문으로 확인했다.
  - OBS1-FIX 검토 R1: §1(3), RV1-02 표·`:322`/`:326`, RV1-03, RV1-05, §3
  - OBS1-FIX `case-space.md` 14~18·58~67행
  - `privacy.py:1026-1039`(같은 선택 재선택)와 `:1587-1604`
  - r1 선택 변이 정의: `research/warning.md:370`, `research/readmodel.md:327-331`
- **실행:** `case_ids_r3.py`와 `assemble_r3.py`뿐이다(하위 에이전트의 `recount_calc.py`는 산술 전용).
- **하지 않음:** pytest, probe, 변이, Git 쓰기, 자동 메모리 쓰기, 네트워크.
- **하위 에이전트:** 이번 재개에서 2개를 병렬로 썼다(실행 전 RAM 19.7 GB, 커밋 여유 6.9 GB). 둘 다 비작성자 검토자가 아니다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 47259 | `07015d90e3a51dac013792cd86e1649a3bf92ff1bc827575e9c50f8cdaa25904` |
| `cases.md` | 22836 | `5ba43021fe8fad3601163ec50f167c36fb84cca692ab2e44f54a666f5f0f3eb6` |
| `response.md` | 10111 | `2d605fe36221dc641bee247cc0c2ceec945a9fbd0c13e8d812f1e187e944130c` |
| `factcheck.md` | 15433 | `65ae21abb09683164d281b7c0f412460f676c85b382ec20ed762510eba32a202` |
| `factcheck-r2.md` | 19776 | `b7947e594e2e5957ee7bc7160ad5aa30d7a7a445fa60ef19ef09f053177371b9` |
| `recount.md` | 13388 | `ed53f4a5da8384aaf2c94dd97445a72c616e08bd0d34f7c200225387c1efaa16` |
| `recount_calc.py` | 15662 | `4fa460ede729250a0b2c98808b3539a19989c594f26c9469c96aa4c0aef7fd05` |
| `research/rv02-receipt.md` | 41840 | `eeba44e194ae85bba724b4a8c026be37b721cb07b749684be845c7192ebd15f6` |
| `work/case-ids-r3.json` | 15822 | `04c24b88b2d84f7fbba64e5a3d36b236ed10ed967c95996b23ff68fa2a00ddb0` |
| `work/case_ids_r3.py` | 6698 | `27140d9380d128a41a632dd008badb365eceeb3759ea4e752747742fd771c4c0` |
| `work/assemble_r3.py` | 1245 | `16b797fe78aeeb2285714e0774e72a28691eed4bbe701bac57a5f1f8585749ce` |
| `work/edits-r3.json` | 47459 | `6d874618bb8a67a7e513d77f53c2efafd8e7de08ee7d7f052e26b7455e4a4a24` |
| `work/unit-a.md` | 9807 | `411d90ea5641fa5617bf8eea7231998777eef9855eb2693d7de530df9a71a4fd` |
| `work/unit-b.md` | 19910 | `78485104b10203bd977f85fd426dd090a7617833832a179e5c8610eddafef60f` |
| `work/unit-c.md` | 12496 | `3078553c6f184c4d1ef45819605592195a0a8e44892968c947892ff332b8d969` |
| `work/contract-head.md` | 15610 | `8f4e3c3736fccbbab23e2d62be8d313bd0e02a9b666c8d4702887ef5ddf0da20` |
| `work/contract-tail.md` | 6745 | `254d234f339476b0b39f36195154a0aabab4334528e28317ec07b2cc301edf78` |
| `work/cases-head.md` | 5101 | `4b0aa5a78f33beea1d8bcfddd81b9448433af8a4a0325232568bf07a92cb6707` |
