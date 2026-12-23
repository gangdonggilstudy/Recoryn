# GS-P03 계약 r4 대응표 — r3 재검토와 판정 r3·r4에 대한 응답

- **작성:** rcy-claude-p9(w5:p9, root 배정 r40). G-P13b 계약 초안을 안전한 지점에서 멈춘 뒤 썼다(`build/g-p13b-contract/checkpoint.md`). 자기 최종 승인은 0이다.
- **입력:**
  - 재검토 `../r3-review-root/report.md`(`43bcd764…`, CHANGES_REQUESTED S2 1 / S3 5)
  - 판정 `../decisions-r3.json`, `../decisions-r4.json`
  - r3 산출 `../r3/`(contract `9dc46af5…`, cases `bf75a29c…`)
- **작성 방식:** r3를 복사한 뒤 수정 스크립트로 고쳤다. 수정은 모두 정확히 한 번 적용되는지 검사했다.
  - `work/edit_contract.py`: 계약서 수정 29개
  - `work/edit_cases.py`: 경우의 수 수정 18개
- **행 번호 기준:** main `ddbb909`(r3와 같다. `9b7ad0a` 대응은 계약 머리 기준 문단).
- **재검토가 확인한 r2 검토 16건 CLOSED, 119행, ID·층, r3 새 사실 10건 OK**는 그대로다.

## 1. 발견별 대응

| ID | 판정 | 반영 | 확인한 원문 |
| --- | --- | --- | --- |
| S2-N1 [c] MB-11 등가 하위 변이 | 옵션 1 | cases c.4: MB-11을 "삭제 계열 catch-all에서 `code` 키 누락"으로 좁혔다. 함수 바꿔치기(양방향)는 canary 입력 아래 등가로 분류해 정적 검토로 돌렸다. contract C-C2에 관측 조건을 적었다: 함수 선택은 첫 인자가 닫힌 code나 identifier 문구일 때만 보이고, c 행은 키 집합과 `STORAGE_ERROR`만 본다. b·c 분모는 바뀌지 않는다 | `cli.py:108-117`, `:130-137` |
| S3-N1 [a] 삭제 완료 KeyError | 채택 | ⓐ contract §1.1에 "삭제 완료 갈래"를 더했다(`DELETE FROM sessions` → CASCADE → `_live`보다 먼저 `KeyError(revision_id)`). `StateConflict` 의도는 대기 중일 때만 나온다. ⓑ cases: TR-03·04 fixture가 의도를 대기 상태로 유지한다(열린 ChunkWriter 선례). ⓒ contract §4.3 `EXPORT_FAILED` 문구: 원본 보존을 단정하지 않는다. cases TW-01 기대에 넣었고, 선택 변이 MA-29를 두었다. KeyError → `EXPORT_FAILED` 매핑은 그대로다 | `library.py:3921`, `schema.py:57`, `store.py:449-454`, `tests/unit/test_content.py:166-183`, G-P12c 후보 `content.py:45-49` |
| S3-N2 [a] 모듈 위치·계층 | 판정대로 | contract §4.1 파일·계층 항목: `export_target`은 PySide6를 import하지 않는다. C-A4: worker는 read·recheck callable을 받는다. C-A7: content.py가 `store.transcript(revision_id)`를 recheck callable로 넘긴다. §4.3에 "worker의 닫힌 실패 종류"(`DONE`·`TARGET_REFUSED`·`READ_REFUSED`·`RECHECK_REFUSED`·`IO_FAILED`·`PUBLISH_EXISTS`·`PLATFORM_UNSUPPORTED`)와 content.py 매핑을 적었다. 분류(`_DELETED_CODES` 재사용)는 content.py에서 한다. cases TA는 unit에서 실패 종류를 본다(TA-01 `READ_REFUSED`). §7 G-P14b 행: CLI에서 PySide6 없이 import할 수 있다 | `ui/content.py:16-18`, `pyproject.toml:15` |
| S3-N3 [a] TP-14·16 표시 UI 행 | 채택(a 59) | cases에 TV 가족 2행을 더했다(TV-01 라이브러리 안, TV-02 기존 파일). TP 표시 문장을 TV로 돌렸다. 층은 unit 31 / UI 28이다. 선택 변이 MA-30(거부 문구 뒤바뀜)을 두었다. 합계는 121이다 | `work/case-ids.json` |
| S3-N4 decisions-r3 동기화 | 채택 | contract 단위 표·순서 문장: c는 별도 단위로 G-P09b 전 공개(b → c → G-P09b), G-P09b 15파일 불변. §6.1 선행 정리. §7: GS-P09 행 "확정", G-P09a/b 행에서 "또는 병합" 삭제, G-P09b 행에 GS-P03c 10행 회귀(CE-EXPORT-TYPE `_export` seam) 추가. §8 DEF-P03-1: owner root, GS-P03b 뒤 자기 단위. §9 "이 r2도" → "이 r4도". §3.2 머리에 decisions-r3·r4 요약 | `decisions-r3.json` |
| S3-N5 표기 | 채택 | §1.1 "정확히 일치하는 args만" → "`args[0]`만 비교"(`:61`). §4.3 재사용 범위: 상수 `_DELETED_CODES`만 쓰고 분류 함수 `_unreadable_reason`은 쓰지 않는다(DHU 형 무관 `:62`, KeyError 문구가 다름). `EXPORT_HISTORY_UNAVAILABLE` 문구: "같은 체계·같은 사실, export에 맞춘 손 문구"(cases TR-05도 같다). C-A1 순서 5: `_mb_name` 집합에 CON·PRN·AUX·NUL도 적고 base 비교(`:924`)를 적었다 | G-P12c 후보 `content.py:45-64`, `schema.py:922-926` |

## 2. 행 수

| 단위 | r3 | r4 | 변화 |
| --- | ---: | ---: | --- |
| a | 57 | 59 | +2 TV(S3-N3) |
| b | 52 | 52 | — |
| c | 10 | 10 | — |
| 합계 | 119 | **121** | decisions-r4 수용 |

필수 변이 수는 a 17, b 5, c 3으로 같다. MB-11의 정의만 좁혔다. 선택 변이 MA-29·30을 더했다.

## 3. 남은 것

- 비작성자 재확인은 root 쪽이 한다(decisions-r4 "author": p9 r4, then root non-author recheck).
- 판정 decisions-r4 "unit_b"에 따라, b는 r4가 DRAFT_READY가 되면 구현을 시작할 수 있다.
- G-P12c `_DELETED_CODES`·문구는 미공개 후보 기준이다. GS-P03a 구현 계약에서 공개본으로 다시 고정한다(r3와 같다).
