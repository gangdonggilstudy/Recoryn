# GS-P03 계약 r3 대응표 — r2 비작성자 검토와 판정 r2에 대한 응답

- **작성:** rcy-claude-p9(w5:p9). G11b-LIVE-TICK-DEFENSE REVIEW_READY(`b78b52c6…`) 뒤에 썼다. 자기 최종 승인은 0이다.
- **입력:**
  - 검토 `../r2-review-root/report.md`(`9ae9c543…`, ACCEPTABLE이지만 S2 6 / S3 10)
  - 판정 `../decisions-r2.json`(GS-P03-DECISIONS-R2)
  - r2 `../r2/`(contract `cfac5ef9…`, cases `6bd4acb0…`)
- **대상:** [contract.md](contract.md), [cases.md](cases.md)
- **계약서 작성 방식:** r2를 복사한 뒤 `work/edit_contract.py`로 고쳤다(정확히 한 번 적용되는 수정 28개 + 행 번호 정정 1개).
- **경우의 수 작성 방식:** 바뀌는 곳이 많아 새로 썼다.
- **행 번호 기준:** main `ddbb909`. r3 작성 중 main이 `9b7ad0a`로 움직였다. 인용에 걸리는 것은 `ui/main.py` +26행뿐이다(contract 머리 기준 문단).

## 1. S2(6건)

| ID | 판정 | 반영 | 확인한 원문 |
| --- | --- | --- | --- |
| S2-1 삭제 신호 사실 | 채택 | contract §1.1 "삭제 권위(정정)"를 다시 썼다. GUI 경로 신호는 `StateConflict("Session has a deletion intent")`, `ValidationError(DHU)`, `KeyError`이고, `CONTENT_SESSION_DELETED`는 도달하지 않는다. §4.3에 "store 예외의 분류 규칙"을 더했다: 정확 args 일치만, 메시지 파싱 금지, G-P12c `_DELETED_CODES` 재사용, 없으면 `desktop.py:366-367` 선례. code `EXPORT_HISTORY_UNAVAILABLE`를 새로 두었다. C-A7 재읽기 API를 `self.store.transcript(revision_id)`로 고정했다. cases에서 TR-03·04 기대를 고쳤고, TR-05(규칙 2)를 더했으며, TW-01을 규칙 3에 대응시켰다. 변이 MA-24·25를 필수로 더했다 | `store.py:286-288`, `:370-371`, `:375`, `:450`. `library.py:1005-1041`, `:1124-1139`. `app/desktop.py:366-367`. `build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`. `jobs/failures.py:91` |
| S2-2 MA-01·15 등가 | 옵션 1 | cases a.6: MA-01·15를 "등가, 정적 검토"로 분류했다. MA-23(순서 1 전체 제거)을 필수로 두었다. cases §1 I7 spy에 드라이브 probe를 넣고, TP-02~05에 probe 호출 0 단언을 넣었다. 필수 구성을 다시 적었다(필수 17). contract §4.2에 "판정 순서 1 안의 두 검사 겹침" 문단을 더했다 | `_artifact_io.py:216-220`(겹친 두 검사 선례) |
| S2-3 TA 층·MA-13 | 채택 | cases에 TW 가족 3행을 더했다(실제 `DesktopAI.operation`: store 거부 KeyError, 쓰기 `OSError(canary)`, 게시 경쟁 EXISTS). MA-13을 TW-02로 재대응했다. TA는 unit(결과 code·파일 시스템만)으로 다시 정의했다. 층별 수는 unit 31 / UI 26이다. TP 표시 기대는 TP-14·16으로 한정했다. contract C-A8에 "실제 operation 실패 경로를 타지 않음"을 명시했다 | `ai_bridge.py:426-432` |
| S2-4 export.json 사상 | 채택 | contract C-B4, cases RE-01·02: 사상은 `export.json`을 뺀 모든 파일이다. `export.json`은 G-P10이 목록화할 비결정 키를 뺀 parse 비교다(HEAD는 뺄 키 0). §7 G-P10 행에도 같은 정의를 적었다 | `cli.py:283-284` |
| S2-5 b 선행 | 채택 | contract 단위 표·순서 문장·§5.1: **b는 G-P09b 착수 전**이다. §7에 G-P09b 행을 새로 두었다(`cli.py`·`ui/main.py`, reader 수명, 회귀 행 목록) | `g09-migration-backup-cases.md:356`, `:388`, `assignments.md:526` |
| S2-6 c 삭제 계열 | 옵션 1 | cases c.1에 LISTD-TYPE(주입 `pending_deletions`, `cli.py:418`)과 RETRY-TYPE(주입 `deletion_generation`, `:142`)을 더했다. c는 10행이다. contract C-C2에 세 payload 분기 모두 행이 있음을 적었다. 필수 변이 MB-11(삭제 계열 분기 누락)을 더했다 | `cli.py:130-137`, `:142`, `:418`, `:467-468` |

## 2. S3(10건, 모두 채택)

| ID | 반영 | 확인한 원문 |
| --- | --- | --- |
| S3-1 golden bytes 제외 사유 | contract §0 GF-18 행: "독립 golden bytes는 P08 배분이라 범위 밖" | `s3-bundle-plan.md:65` |
| S3-2 `--help`도 `--root` 없음 | contract §1.3 문장 정정 | `tests/integration/test_network_boundary.py:49` |
| S3-3 기존 primitive 재사용·재확인·잔여 위험·worker 순서 | contract C-A4를 worker 순서 ①~⑧로 다시 썼다. `_safe.open_file`·`write_all`·`sync`를 재사용하고, ⑦에서 재읽기 + `check_path` + 포함 검사를 한다. §4.2에 잔여 위험 문단을 더했다(협력 프로세스 경계, 보안 검토 대상) | `_safe.py:117-118`, `:155-170`, `:178-189`, `:205-206` |
| S3-4 장치 이름 집합 | contract C-A1 순서 5: 저장소의 세 집합(`_safe.identifier`, `schema._mb_name`, `domain` 식별자 검사)의 합집합 하나를 `export_target` 상수로 둔다(`CLOCK$` 포함) | `_safe.py:27-35`, `schema.py:922-926`, `domain/__init__.py:45-46` |
| S3-5 알 수 없는 필터 | cases TF-15 행 +1(선택 변이 대신 행). 선택 변이 MA-26을 TF-15에 대응시켰다 | — |
| S3-6 TR-01·RE-05 fixture | TR-01은 두 revision의 bytes가 다르다. RE-05는 junction 대상이 라이브러리 밖이다 | — |
| S3-7 G-P10 메모 | §7 G-P10 행: RE-06 `FileExistsError`, GS-P03c seam, `export.json` 정의, G-P10 11파일은 C00 승인 집합이라 적응을 넣으려면 G-P10 계약 개정이 필요함 | `assignments.md:526` |
| S3-8 G-P14b 순서 | §7 G-P14b 행: GS-P03a가 먼저면 import 재사용, 아니면 primitive 소유를 다시 정함 | `assignments.md:536` |
| S3-9 결과 표시 guard | contract C-A8: 완료·실패 문구는 클릭 때 `session_id`·`view_generation`이 같을 때만 쓴다. cases TR-02 기대에 넣었고, 선택 변이 MA-27을 두었다 | `ui/content.py:606-607` |
| S3-10 b → c, TA-09 시점 | contract 단위 표와 §6.1에 b → c를 적었다. C-A4 ②: win32 guard는 임시 생성 전이다. cases TA-09: 임시·rename·store 읽기 0. MA-07 검출 행에서 TA-09를 뺐다 | — |

## 3. root 판정 반영

| 판정 | 반영 |
| --- | --- |
| GD-P03-10a A | contract §3.2 머리, C-C2 |
| GD-P03-10b A | 같음, C-C3 |
| GD-P03-13 A(`transcript-<session12>-<revision8>.<ext>`) | §3.2 표, C-A3. ext는 처음 필터 SRT의 `srt`다 |
| R-08 a 수용(+S2-3 UI 행 재계산) | cases §0 표: a 57 |
| order b → c, b는 G-P09b 전, a는 G-P12c 뒤·GS-P09 전 | contract 단위 표 아래 순서 문장, §4.1, §5.1, §6.1 |
| DEF-P03-1 보류 | §8 그대로 둔다(나중 배정) |

## 4. 판정 문구와 다른 행 수(root 확인)

- **판정 문구 "합 114":** a 52 + b 52 + c 10이다.
- **r3는 119다.** a가 57이기 때문이다.
  - +3: TW. S2-3이 요구했고, 판정이 "+UI rows recounted"로 미리 허용했다.
  - +1: TF-15. S3-5에서 선택 변이 대신 행을 택했다. 줄이려면 MA-26 선택 변이만 남기고 행을 뺀다.
  - +1: TR-05. S2-1 분류 규칙 2(삭제 이력 확인 불가 → G-P12c 문구)의 유일한 검출 행이다. 빼면 MA-25가 살아남는다.

## 5. r3에서 새로 확인한 사실(원문, 실행 0)

| ID | 사실 | 근거 |
| --- | --- | --- |
| N3-01 | `Library._writer_intent`는 `:1005`에서 시작한다. `deleted_sessions` 행 확인은 `:1027-1041`이다 | `storage/library.py` |
| N3-02 | G-P12c 후보는 `content.py` 모듈 상수 `_DELETED_CODES = frozenset({"Session has a deletion intent", "CONTENT_SESSION_DELETED"})`를 둔다. GS-P03a는 같은 파일이라 공개 뒤 그대로 재사용할 수 있다. 미공개 후보이므로 공개본에서 다시 확인한다 | `build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54` |
| N3-03 | `_safe.identifier`의 예약 이름은 상수가 아니라 함수 안 집합이다. `export_target`은 그 집합을 포함하는 상수를 따로 두고 출처를 주석으로 남긴다 | `_safe.py:27-35` |
| N3-04 | `_retry_deletion`의 첫 Library 호출은 `deletion_generation`이다. ConsentStore는 그 뒤에 연다. 그래서 RETRY-TYPE 주입은 consent 상태를 바꾸기 전에 발화한다 | `cli.py:140-148` |

## 6. 남은 것

- 비작성자 검토는 pB·p9가 아닌 세션이 한다(decisions-r2 "next_review").
- 배정표 GS-P03 행, c의 `cli.py` 사슬 자리(G-P09b 전 공개 대 병합), DEF-P03-1 배정은 root 사항이다.
