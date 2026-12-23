# GS-P03 계약 r2 대응표 — root 판정 r1과 독립 평가에 대한 응답

- **작성:** rcy-claude-p9(w5:p9, root 배정 r29). pB의 r1을 이어받았다. 자기 최종 승인은 0이다.
- **입력:**
  - `../decisions-r1.json`(GS-P03-DECISIONS-R1, 2026-12-23T02:03:42Z)
  - `../root-eval/eval.md`(`89439833…`)
  - r1 `../contract-draft.md`·`../cases-draft.md`·`../report.md`
- **대상 산출:** [contract.md](contract.md), [cases.md](cases.md)
- **행 번호 기준:** main `ddbb909`. r2 작성 때 HEAD와 같다.

표의 "반영"은 r2 문서 위치다. "확인"은 내가 원문으로 다시 본 근거다.

## 1. decisions-r1 `fix_in_r2`

| ID | 요구 | 반영 | 확인 |
| --- | --- | --- | --- |
| R-01a | 정정 F1: G-P09a는 `cli.py`를 쓰지 않는다 | contract §1.4 "`cli.py`를 쓰는 사슬은 G-P09b → G-P10 → G-P14b", §6.1, §7 | `g09-migration-backup-cases.md:387-388`(G-P09a 12 source에 cli.py 없음, G-P09b 8 source에 있음) |
| R-01b | 정정 F2: txt는 segment 안 CRLF를 남긴다. json은 uuid를 담아 손 literal로 고정할 수 없다 | contract §1.1 형식, C-A5. cases a.3 txt literal에 `\r\n`, json은 구조 oracle ⓐ + 바이트 규약 ⓑ | `store.py:1078-1079`(txt join), `:1086-1087`(srt·vtt만 CR 정규화), `:546`(uuid4), `:27-33`(`_encode`), `tests/unit/test_content.py:108-113` |
| R-01c | 정정 F3: 기존 32행은 일반 `delete`·stderr·예외 종류를 보지 않는다 | contract §1.3 마지막 항목. cases b.1 CE에 DELETE 명령, b.3 제외 사유 정정 | `tests/e2e/test_cli_pending_deletions.py:30-41`(COMMANDS 4종), `:202-204`(stdout만), `cli.py:404-406`·`:440-444` |
| R-01d | 정정 F4: RE-03이 새로 더하는 것은 canary뿐 | contract §1.2, C-B5. cases b.2 RE-03, b.4 | `tests/integration/test_app_service.py:249-253` |
| R-01e | 정정 F5: 허용 드라이브 = {removable, fixed, RAM} | contract §3.1 GD-P03-04, C-A1 순서 2. cases TL-01(removable 양성), TP-10(network 음성) | `models/_artifact_io.py:56` |
| R-01f | 정정 F6: CODE_GROUPS code는 STT 준비 문구로, TASK_FAILED는 `panel.job_status`로 간다 | contract §1.1 실패 표시, C-A8(전용 결과 형, `job_status` 불변) | `ui/ai_bridge.py:385-433`, `jobs/failures.py:90-101`, `ui/tasks.py:69-84` |
| R-02 | GD-P03-11: 세 단위로 나눈다(a 전사 export, b 시험만, c cli catch-all) | contract 머리 표, §4·§5·§6. cases 단위별 절 | `push-units.md:7`(하나의 실패 계약), `:12`·`:13`(기능·오류 수정과 시험 보강은 다른 유형, 시험 보강은 정상본 PASS), `:45`(실패하는 시험만 push 금지 → b는 HEAD에서 모두 PASS, c의 TYPE 행은 c에 둔다) |
| R-03a | 변이: MB-04용 미리 있는 빈 디렉터리 행 | cases b.1 RE-06, b.5 MB-04 → RE-06 | `cli.py:208`(`exist_ok=False`), `:343`(`open("xb")`가 RE-03에서 `exist_ok=True` 변이를 가린다) |
| R-03b | 변이: MA-05를 TA-05로 | cases a.6 MA-05 → TA-05(실제 rename 위 barrier), a.3 TA-05 | 계약 C-A1 순서 7이 게시 전에 기존 파일을 거부하므로 TP-16은 게시 primitive에 닿지 않는다 |
| R-03c | 변이: MB-05 UNC용 `lstat` spy | cases §1 무네트워크(I7), b.2 RE-04, b.5 MB-05. contract §2 I7 | `cli.py:193-194`(문자열 검사), `:196-204`(검사가 없으면 UNC 조상마다 `lstat`) |
| R-04 | 빠진 동치류 → 약 110행(a 50, b 52, c 8) | cases §0: a 52, b 52, c 8 = **112**. 차이는 R-08 | `work/case_ids.py`, `work/case-ids.json` |
| R-05a | 교차 메모: GS-P09(`content.py`, json 필드) | contract §1.4 마지막 항목, §7 GS-P09 행(GS-P03a → GS-P09, GS-P09가 TF json 손 dict 적응) | `s3-bundle-plan.md:66` |
| R-05b | 교차 메모: G-P10(`export_target` 재사용, `export.json`·error 이름) | contract §7 G-P10 행. 주입 seam, `export.json` parse 동일성과 비결정 필드 제외 목록, RE-04·05 `ValueError` 이름, `export_target` 재사용 여부 | `g10:101`, `:107-108`, `:207-214` |
| R-05c | 교차 메모: G-P14b | contract §7 G-P14b 행. primitive import 재사용(20파일 불변). 진단 export의 파일·오류 이름은 G-P14b 소유 | `g14:151`, `:309` |
| R-06 | CR GUI 행과 RE-02를 격리된 `tests/ui`로 옮기고 HOME patch | contract §5.1·C-B1. cases b.1 파일 배치, b.2 CR-02·03·05의 `USERPROFILE`·`HOME` patch, CR-05의 conftest `LOCALAPPDATA` 해제 | `tests/ui/conftest.py:18-35`(policy store·`LOCALAPPDATA` 격리, e2e에는 conftest 없음). Windows `Path.home()`은 `USERPROFILE`을 쓴다 |

## 2. 독립 평가의 조건·권고(decisions "others: adopt")

| ID | 평가 항목 | 반영 |
| --- | --- | --- |
| R-07a | GD-P03-01 조건: 권위는 게시 시점 rename, 사전 판정은 안내, 대소문자 변형 기존 이름 행 | C-A2·C-A4. TA-05(경쟁 권위), TP-17(대소문자) |
| R-07b | GD-P03-01 완화: 고유 기본 이름, 행동 안내 문구 | C-A3과 새 결정 GD-P03-13(A: `transcript-<session 12>-<revision 8>.srt`), §4.3 EXISTS 문구, TD-01 |
| R-07c | GD-P03-02 조건 ①: `check_path`·드라이브 판정을 import 재사용 | I5, C-A1 순서 2·3, §4.1 "바꾸지 않는 파일" |
| R-07d | GD-P03-02 조건 ②: G-P14b 재사용 메모 | §7 G-P14b |
| R-07e | GD-P03-03 조건 ①: win32 아니면 fail closed | C-A4, TA-09(+1행), MA-20(선택) |
| R-07f | GD-P03-03 조건 ②: 게시 뒤 identity 불일치 정의 또는 삭제 | **요구에서 뺐다.** 이유는 C-A4 아래 문단이다(rename 성공 = 그 순간 우리 파일, 발견해도 조치 불가). 임시 정리 전 identity 확인은 유지한다 |
| R-07g | GD-P03-04 조건: 허용 집합 명시, 재분석 우선, OneDrive 실장비 게이트 | C-A1 순서 2·3, cases a.4 |
| R-07h | GD-P03-05: 필터 → 확장자 손 표, 알 수 없는 필터 거부 | C-A5 |
| R-07i | GD-P03-06: 한 규칙(항상 클릭 시점 id, 거부는 store 권위)으로 TR-02 다시 쓰기 | C-A6, cases a.3 TR-02(패널 비움에도 클릭 시점 bytes, 예외 0), TR-04(권위 거부) |
| R-07j | GD-P03-07: 잔여 창 수용 문구 | C-A7 |
| R-07k | GD-P03-08 조건: 전용 결과 형, content `status`, G-P12c 문구 조율 | C-A8, §4.3, §7 G-P12c |
| R-07l | GD-P03-09 보강: GUI cwd 상대 root는 S3 결함 인계, CR GUI 행은 현행 고정 | §8 DEF-P03-1(분모 밖, `ui/main.py` 단위로 원인 수정 + 원 반례 배정 요청), C-B1 "현행 고정" |
| R-07m | GD-P03-10 조건 ①: code 키 규칙 | 새 결정 **GD-P03-10a**(권고 A: 명령별 키 집합 유지, 기존 닫힌 함수, 새 code 0), C-C2, cases c.2 |
| R-07n | GD-P03-10 조건 ②: `gui` 포함 여부 | 새 결정 **GD-P03-10b**(권고 A: 제외), C-C3, OBS-P03-5 |
| R-07o | GD-P03-10 조건 ③: KBI·SystemExit 영향 없음 명시 | C-C3, cases c.3 |
| R-07p | GD-P03-12: G-P09a 공개 전에는 사실만 | C-A9, §7 G-P09a/b |
| R-07q | CE 주입 지점을 행마다 고정(공통 preflight는 1행) | cases b.1 명령·주입 지점 표. 공통 preflight `check_management_history`는 CE-KBI 행의 주입 지점이다 |
| R-07r | RE-01 `export.json` bytes 동일 → parse 동일로 완화 또는 G-P10 의무 | **둘 다**: parse 동일로 완화했고(C-B4, RE-01), 비결정 필드 제외 목록은 G-P10 계약 의무로 남겼다(§7) |
| R-07s | RE-02 `time_ns` 해상도: 서로 다른 값 주입, 파일 시스템 결과 단언 | cases b.2 RE-02 |
| R-07t | symlink skip은 PASS가 아니라 UNVERIFIED, junction은 `_winapi.CreateJunction` | cases §1 symlink 권한 |
| R-07u | 필수 변이 MA-13~16, MB-06 | cases a.6(필수 16), c.4(MB-06) |
| R-07v | 보안 검토 필수 명시 | contract 머리 표, §0 첫 행, §4.1 검토 |
| R-07w | GS-P03b는 G-P10 전, GS-P03c는 `cli.py` 사슬 자리 결정 뒤 | contract 머리 표, §5.1, §6.1 |

## 3. r1·평가와 다르게 한 것

| ID | 내용 | 이유 |
| --- | --- | --- |
| R-08 | a가 root 문구(50)보다 2행 많다(52). 합계 112 | TP-17(대소문자만 다른 기존 이름)은 eval §2.1이 "TP 행으로 고정한다"고 했다. 그런데 eval §3.2 합계 예시(TP 19)에는 빠져 있었다. TA-09(win32 아님)는 GD-P03-03 조건 ①을 채택하면 생기는 분기이고, 행이 없으면 MA-20이 생존한다. 줄이려면 TA-09를 정적 검토 항목으로 돌리는 방법이 있다(root 결정) |
| R-09 | b의 필수 변이 5개 구성 | MB-03(catch-all 제거)이 c로 갔으므로, b의 다섯째 필수는 링크 검사 제거 MB-07(r1 선택)을 올려 채웠다. RE-05가 검출 행이다 |
| R-10 | `tests/e2e/test_cli_output_regressions.py`(r1 이름)를 단위별 이름으로 바꿨다 | b는 `tests/e2e/test_gsp03b_cli_output.py`와 `tests/ui/test_gsp03b_output_ui.py`, c는 `tests/e2e/test_gsp03c_cli_catch_all.py`다. 단위마다 파일 집합이 겹치지 않게 했다(b·c를 따로 공개·revert할 수 있다) |
| R-11 | GS-P03a 시험 파일 이름 | `tests/unit/test_gsp03a_export_target.py`, `tests/ui/test_gsp03a_transcript_export_ui.py`. 같은 이유다 |
| R-12 | 결과 code `EXPORT_SESSION_DELETED`를 더했다 | r1 C-T6은 "삭제 중 문구"만 적었고 code 이름이 없었다. 닫힌 집합으로 만들기 위해 이름을 붙였다(§4.3) |

## 4. r2에서 새로 찾은 사실(원문 확인, 실행 0)

| ID | 사실 | 근거 | 쓰인 곳 |
| --- | --- | --- | --- |
| N-01 | `sqlite3.Error`의 `type(error).__name__`은 `"Error"`다. CE 손 표의 SQLITE 행 `error` 기대는 `"Error"`다 | `cli.py:466` `type(error).__name__` | cases b.2 |
| N-02 | 클릭 때 revision이 None이면 `:942-943`에서 return한다. dialog 뒤 `:954`에서 `self.revision["revision_id"]`를 읽는다. `show_transcript(None)`(`:622-624`)이 dialog 중 불리면 [추론] `TypeError`가 slot 밖으로 나간다 | `ui/content.py:942-954`, `:622-624` | contract §1.1, C-A6, TR-02 |
| N-03 | simulate의 첫 Library 쓰기는 `RecordingService.__init__`의 `library.create_session`이다 | `app/recording.py:112` | cases b.1 SIMULATE 주입 지점 |
| N-04 | 일반 `delete`의 `ConsentStore.revoke_session`은 없는 세션에도 upsert만 하고 던지지 않는다. 그래서 빈 Library에서도 주입 지점 `delete_session`까지 간다 | `security/consent.py:715-722` | cases b.1 DELETE |
| N-05 | `StateConflict`·`ValidationError`는 `ValueError`의 하위다. CE 주입은 기본 클래스 그대로 쓴다(하위 클래스면 `error` 이름이 바뀜) | `domain/__init__.py:25`, `:29` | cases b.2 |
| N-06 | `_export`는 매번 `library.write_manifest`를 부른다. 이 함수는 `manifest.json`을 `atomic_json`으로 다시 쓰고 `UPDATE sessions SET manifest_sync_pending=0`을 한다. 그래서 export 전후 DB·`manifest.json` bytes 불변은 HEAD에서도 보장되지 않는다 [추론, 미실행]. RE-01·C-B4는 원본 미디어(`audio.pcm`·`blocks.jsonl`) bytes만 본다 | `cli.py:219-220`, `storage/library.py:2712-2741` | contract C-B4, cases b.2 RE-01 |
| N-07 | 출력 canary 시험의 범위가 stdout뿐이라 stderr의 traceback은 지금 어디서도 보지 않는다 | `tests/e2e/test_cli_pending_deletions.py:202-204` | C-B2, c.2 |

## 5. 남은 결정 요청(root)

1. **GD-P03-10a**(code 키 규칙): 권고 A
2. **GD-P03-10b**(`gui` 제외): 권고 A
3. **GD-P03-13**(고유 기본 이름 형식): 권고 A
4. **R-08**(a 52행 수용, 또는 TA-09를 정적 검토로 돌려 51행)
5. **GS-P03c의 `cli.py` 사슬 자리**(G-P09b 전 공개 대 G-P09b 병합): root 판정 문구 그대로 열어 둔다
6. **DEF-P03-1**(GUI 빈 `LOCALAPPDATA`의 cwd 상대 root)을 받을 `ui/main.py` 단위 배정
