DRAFT_READY

# GS-P03-CONTRACT-R3 작성 보고

## 0. 작성자와 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 대기 입력("G11b 다음"). G11b-LIVE-TICK-DEFENSE REVIEW_READY(`b78b52c6…`) 뒤에 시작했다 |
| 작성자 | r1 rcy-claude-pb, r2·r3 rcy-claude-p9. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다. 다음 검토는 pB·p9가 아닌 세션이다(decisions-r2) |
| 입력 | r2 검토 `../r2-review-root/report.md`(`9ae9c543…`, S2 6 / S3 10), 판정 `../decisions-r2.json`, r2 산출 `../r2/` |
| 기준 | 행 번호는 main `ddbb909` 기준이다. 작성 중 main이 `9b7ad0a`로 움직였다(12:23 KST, `2b8275a` OBS1-FIX, `9b7ad0a` G1U). 인용에 걸리는 것은 `ui/main.py` +26행뿐이다. contract 머리 기준 문단에 대응을 적었다 |

## 1. 요약

- **S2 6건, S3 10건, root 판정을 모두 반영했다.** 위치와 원문 근거는 response.md §1~§3에 있다.
  - **S2-1:** GUI 삭제 신호 사실을 정정했다. 분류 규칙을 정확 args 일치로 정했다(메시지 파싱 금지, G-P12c `_DELETED_CODES` 재사용). 새 code `EXPORT_HISTORY_UNAVAILABLE`를 두었고, 재읽기 API를 `store.transcript(revision_id)`로 고정했다.
  - **S2-2:** MA-01·15는 등가로 분류했다. 순서 1 전체 제거 MA-23과 드라이브 probe 호출 0 단언을 필수로 두었다.
  - **S2-3:** 실제 `DesktopAI.operation` UI 행 TW 3개를 더했다. MA-13을 TW-02에 다시 대응시켰다. 층별 수는 unit 31 / UI 26이다.
  - **S2-4:** RE 사상에서 `export.json`을 빼고 parse로 비교한다.
  - **S2-5:** b는 G-P09b 착수 전이다. §7에 G-P09b 행을 더했다.
  - **S2-6:** c에 삭제 계열 2행과 필수 변이 MB-11을 더했다.
- **행 수**

  | 단위 | 행 |
  | --- | ---: |
  | a | 57 |
  | b | 52 |
  | c | 10 |
  | 합계 | **119** |

  - 판정 문구 "합 114"보다 5행 많다(response §4).
  - TW +3은 판정이 허용했다.
  - TF-15 +1은 S3-5에서 행을 택한 것이다.
  - TR-05 +1은 S2-1 분류 규칙 2의 유일한 검출 행이다.
- **필수 변이:** a 17, b 5, c 3이다.

## 2. root가 정할 것

1. **행 수 119(a 57) 수용.** 줄이려면 TF-15를 빼고 선택 변이 MA-26만 남긴다(118).
2. **GS-P03c의 `cli.py` 사슬 자리**(G-P09b 전 공개 대 병합). 병합하면 G-P09b 15파일 개정이 필요하다.
3. **배정표 GS-P03 행과 DEF-P03-1 배정**(보류 중).

## 3. 검증

- **원문 재확인(내가 직접).**
  - S2-1: `store.py:286-288`·`:370-375`·`:450`·`:608`, `library.py:1005-1041`·`:1124-1139`·`:1290-1291`, `app/desktop.py:366-367`, G-P12c 후보 `content.py:54`·`:61`
  - S3-3: `_safe.py:114-131`·`:155-170`·`:178-189`·`:192-210`
  - S3-4: `_safe.py:27-35`, `schema.py:922-926`, `domain/__init__.py:45-46`
  - 그 밖: `content.py:605-607`, `cli.py:140-148`·`:418`, `s3-bundle-plan.md:65`, `test_network_boundary.py:49`, `assignments.md:536`
- **산술·ID.** `work/case_ids.py`(표준 라이브러리만)를 돌렸다.
  - a 57(unit 31 / UI 26), b 52, c 10, 합 119
  - 중복 0, 선택 확장(b +10)과 겹침 0
  - 결과는 `work/case-ids.json`(`85876237…`)이다.
- **인용 사실 대조(하위 에이전트 1개, Agent 도구, 읽기 전용).**
  - 결과는 `work/factcheck.md`이고, 첫 줄은 `FACTCHECK — OK 101 / LINE 1 / WRONG 1 / UNCHECKABLE 1`이다.
  - 꼭 보라고 한 (a)~(g)(삭제 권위, 분류 선례, worker 순서, 장치 이름, 삭제 계열 주입·code, 산술, response 근거 열)는 모두 OK였다.
  - **WRONG 1:** "ddbb909 = r3 작성 때 HEAD"가 틀렸다. main 이동을 git reflog로 확인했고, 기준 문단을 고쳤다.
  - **LINE 1:** 세션 없음 `KeyError`는 `library.py:1290-1291`이다. 고쳤다.
  - **UNCHECKABLE 1:** Windows 예약 이름은 저장소 밖 사실이다. 대신 저장소 선례 `schema.py:922-926`을 인용했다.
  - **부수 관찰 7건**도 원문으로 확인해 반영했다(`work/edit_factcheck.py`).
    - 예약 이름 세 곳의 합집합(`CLOCK$` 포함)
    - G-P12c의 `args[0]` 비교와 인자 1개 조건
    - `STORAGE_ERROR` 문장의 범위
    - 겹침 문단 제목
    - "사실상" 도달하지 않음
    - TW-01 fixture의 직접 SQL 삭제
    - `get_session` 호출 이유(`:608` 연결 동일성)
  - 대조 파일은 반영 전 문서 기준이다.
- **하위 에이전트 쓰기 범위.** 지정 파일 하나만 썼다고 보고했고, `git status`와 산출 폴더 목록으로 확인했다.
- **실행.** pytest·probe·변이 실행은 0이다. 실행한 것은 ID 산술 스크립트뿐이다.

## 4. 미검증·한계

- r2의 미검증 목록(Qt 네이티브 dialog, 볼륨별 rename, OneDrive reparse, dialog 중 tick, traceback, `write_manifest` DB bytes)은 그대로다.
- S2-2 추론(Windows 경로 해석과 UNC anchor의 `GetDriveTypeW` 값)은 실행으로 확인하지 않았다. 대신 MA-23과 probe 호출 0 단언을 두어, 실행 때 판별되게 했다.
- G-P12c `_DELETED_CODES`는 미공개 후보의 상수다. GS-P03a 구현 계약에서 공개본으로 다시 확인한다.

## 5. 운영

- **쓰기 범위:** `build/gs-p03-contract/r3/`뿐이다(G11b 산출은 그 단위 폴더). r1·r2 파일, Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.
- **하위 에이전트·메모리:** 하위 에이전트는 1개였고, 시작 때 RAM 11.7 GB·커밋 8.2 GB였다. Workflow 도구는 쓰지 않았다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 43901 | `9dc46af5a9bd49dce0b0d6b1e923c965520346dd3618a322a94cb58b49f1996b` |
| `cases.md` | 31713 | `bf75a29cc188825fc21b053d3d0464f570df6a8c0c9101b4dfff38da6269a1cc` |
| `response.md` | 8193 | `79155b226e4b6fed3a8b5f843d2e49a18be08affa9bcf5322f019b71bf4beed2` |
| `work/edit_contract.py` | 19653 | `822bd70f71e335931dbda5032e1aeeeff18a35cbb757facb4836e27bda408eab` |
| `work/edit_factcheck.py` | 6803 | `3da242aedd0337ebc05f97f63a26588e13085ab6697192036514067903f42908` |
| `work/case_ids.py` | 2226 | `07bb39cbf6a49bcc5449e01fd410cf9287bddf3c5be789efd111dced18059506` |
| `work/case-ids.json` | 2901 | `85876237eb99bd2bdbfe1216cb613f35debf8e5366cfc56bf10ea9f4f492ab4a` |
| `work/factcheck.md` | 35771 | `18b5d2b33206dbd80556c98c8ac09857cc29418778ee934ac921aa8dcffd400f` |
| `work/make_report.py` | 6377 | `2a40d10662b4c7e9d004ead7e785e69628b6a00110dea145d62a30747a60102b` |
