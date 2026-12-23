DRAFT_READY

# GS-P03-CONTRACT-R4 작성 보고

## 0. 작성자와 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r40(우선순위). G-P13b 계약 초안을 안전한 지점에서 멈춘 뒤 썼다(`build/g-p13b-contract/checkpoint.md`) |
| 작성자 | r1 rcy-claude-pb, r2~r4 rcy-claude-p9. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다. 다음은 root 쪽 비작성자 재확인이다 |
| 입력 | 재검토 `../r3-review-root/report.md`(`43bcd764…`, S2 1 / S3 5), 판정 `../decisions-r3.json`·`../decisions-r4.json`, r3 산출 `../r3/` |
| 기준 | 행 번호는 main `ddbb909`다. `9b7ad0a` 대응은 계약 머리 기준 문단에 있다(r3와 같다) |

## 1. 요약

- **S2-N1:** MB-11을 "삭제 계열 catch-all의 `code` 키 누락"으로 좁혔다. 함수 바꿔치기는 등가로 분류해 정적 검토로 돌렸다. C-C2에 관측 조건을 적었다.
- **S3-N1:** 삭제 완료 `KeyError(revision_id)` 갈래를 적었다. TR-03·04는 의도 대기 fixture를 쓴다. `EXPORT_FAILED` 문구는 원본 보존을 단정하지 않는다.
- **S3-N2:** `export_target`은 PySide6 없는 모듈이다. worker는 read·recheck callable을 받고 닫힌 실패 종류를 돌려준다. content.py가 code·문구로 바꾸고 `_DELETED_CODES`를 재사용한다. TA는 실패 종류를 본다.
- **S3-N3:** TP-14·16 표시 UI 행 TV 2개를 더했다.
- **S3-N4:** decisions-r3를 반영했다. c는 별도 단위로 G-P09b 전에 공개하고, G-P09b 회귀에 c 10행이 들어간다. DEF-P03-1의 owner는 root다. a → GS-P09는 확정이다.
- **S3-N5:** 표기 정정 4건을 반영했다.
- **행 수:** a 59(unit 31 / UI 28), b 52, c 10, 합 **121**(decisions-r4)이다. 필수 변이는 a 17, b 5, c 3이다.
- 위치와 근거는 response.md에 있다.

## 2. 검증

- **원문 재확인(내가 직접).**
  - `library.py:3919-3922`, `schema.py:57`, `store.py:446-455`
  - `tests/unit/test_content.py:166-183`
  - G-P12c 후보 `content.py:45-64`
  - `ui/content.py:14-19`, `pyproject.toml:13-16`
  - `cli.py:108-117`·`:130-137`(S2-N1 등가)
- **산술·ID.** `work/case_ids.py`(표준 라이브러리만)를 돌렸다. a 59(unit 31 / UI 28), b 52, c 10, 합 121, 중복 0이다. 결과는 `work/case-ids.json`이다.
- **수정 적용.** `work/edit_contract.py` 29개, `work/edit_cases.py` 18개가 모두 정확히 한 번 적용됐다. 각 스크립트는 입력이 r3 hash인지 확인한 뒤 고친다.
- **하위 에이전트:** 0이다. 이번 수정은 재검토가 대조를 마친 인용 위에서 좁은 범위만 바꿨다.
- **실행:** pytest·probe·변이 실행은 0이다.

## 3. 미검증·한계

- r3의 미검증 목록은 그대로다.
- 실패 종류 이름(§4.3)은 구현 계약에서 고정한다.
- G-P12c 후보 기준 사실(`_DELETED_CODES`, 문구)은 공개본으로 다시 고정한다.

## 4. 운영

- **쓰기 범위:** `build/gs-p03-contract/r4/`와 `build/g-p13b-contract/checkpoint.md`(멈춤 기록)뿐이다. r1~r3 파일, Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 47829 | `3702cc7c9a6115e7fa1b59129bd9770479a6f1693c4252a283c59550bc73d036` |
| `cases.md` | 33653 | `ffe6cc40e5e03bf3b7f278ada4f742408265709004ce190ecb2237affe60374f` |
| `response.md` | 4969 | `41a4985cd46456a3a85f659e8023900e31988aee4989f52fce5a8a1351761008` |
| `work/edit_contract.py` | 12182 | `5c61dd1fcfbd6253487f7155ebe742f99b11d73f9c9b26e511ea782b8405fe5f` |
| `work/edit_cases.py` | 6606 | `25f81758e067b6fee5b07d501ed11b93f49f8f273fa05bf844f758c03355ad37` |
| `work/case_ids.py` | 2239 | `02366d80bfcd66057c5f65ea71453c2bd90db7c094edcd02e78f417aae08e43b` |
| `work/case-ids.json` | 2939 | `6909ff5d052d9264d1f72f20ca0525894c38e2380de8fe6516fe5d4c3e1b7df5` |
| `work/make_report.py` | 3990 | `992dd5730cc13989c619d66f15b1e1d0f9c6a26503153ee4d77ef12120a88b93` |
