ACCEPTABLE — OPEN S0 0 / S1 0 / S2 6 / S3 10

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 이 검토는 읽기 전용이라 대조할 증거 파일이 없다. 입력 hash 8개(아래)는 r2 report §6과 같다고 검토자가 보고했다. 첫 줄은 검토자 표기다. S2 6건이 열려 있으므로 root는 이를 "계약 r3 필요"로 판정한다(`build/gs-p03-contract/decisions-r2.json`).

# GS-P03 계약 r2 비작성자 검토(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. r1 작성자 rcy-claude-pb도, r2 작성자 rcy-claude-p9도 아니다. 같은 모델 사이의 검토이며(D06 예외), 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **기준.** main `ddbb909`(HEAD 확인). 미추적 문서 4개 외에는 작업 트리 변경이 없다.
- **읽기만 했다.**
  - pytest·probe·변이 실행은 0이다.
  - 제품·시험·문서 쓰기는 0이고, Git 쓰기도 0이다.
  - 실행한 것은 `work/case-ids.json`을 표준 라이브러리로 다시 세는 `python -I -c` 1회뿐이다. 제품 코드는 import하지 않았다.
  - 미추적 `docs/testing/g10-export-split-cases.md`와 `g14-retention-diagnostics-cases.md`는 읽기만 했다.
- **입력 hash.** sha256을 재계산했고 r2 `report.md` §6과 모두 일치한다.
  - `contract.md` `cfac5ef9…bcec`
  - `cases.md` `6bd4acb0…a129`
  - `response.md` `43d0c189…8010`
  - `work/case_ids.py` `737ca819…d0e4`
  - `work/case-ids.json` `a4e9f85c…d96a`
  - `report.md` `42d1c59e…8d8a`(첫 줄 `DRAFT_READY`)
  - `decisions-r1.json` `c4e92685…0d75`
  - `root-eval/eval.md` `89439833…7c7e`

## 1. root 판정·fix_in_r2 항목 상태

표의 행 번호는 r2 `contract.md`(C)·`cases.md`(K)·`response.md`(R) 기준이다. 코드 행 번호는 `ddbb909` 기준이다.

| 항목 | 상태 | 근거(file:line) |
| --- | --- | --- |
| GD-P03-01 A: 기존 파일 기본 거부 | **CLOSED** | C:153 판정 반영, C:199 C-A2(`DontConfirmOverwrite`, 대소문자 변형 포함), C:201 C-A4(게시 시점 no-replace rename이 권위). K:111-113 TP-16·17·18, K:122·192-195 TA-05(경쟁 권위) |
| GD-P03-01 A: 고유 기본 이름 | **CLOSED**(형식은 새 결정 GD-P03-13으로 열림) | C:172 GD-P03-13, C:200 C-A3, K:133·211-213 TD-01. 현행 고정 이름은 `ui/content.py:947` |
| GD-P03-11: 세 단위 분할 | **CLOSED** | C:23-29 단위 표, §4 C:174, §5 C:236, §6 C:261. K:51·261·376 단위별 절. 유형은 `push-units.md:9-14`와 맞는다 |
| GD-P03-11: a는 G-P12c 공개 뒤, 보안 검토 필수 | **CLOSED** | C:27, C:35, C:184-185, C:288. 계획 원문은 `s3-bundle-plan.md:27`(G01BR-15 "보안 검토 필수") |
| GD-P03-11: b는 시험만, G-P10 착수 전 | **CLOSED**(단, 선행 범위 S2-5) | C:28, C:244-245. HEAD에서 모든 행 PASS를 요구한다(`push-units.md:45`) |
| GD-P03-11: c는 catch-all + TYPE 행, G-P09b 전 또는 병합 | **CLOSED** | C:29, C:269-271, C:289. BASE에서 8행 FAIL, 후보에서 PASS(K:394) |
| fix ① F1 G-P09a는 `cli.py`를 쓰지 않음 | **CLOSED** | C:120, C:132, C:271. 원문 `g09-migration-backup-cases.md:387-388` |
| fix ① F2 txt는 segment 안 CRLF 유지, json은 손 literal 불가 | **CLOSED** | C:50-51, C:202. K:143 txt literal `"한글\n&<tag>\r\n\r\n끝"`, K:144-169 json 구조 oracle과 바이트 규약. 코드 `content/store.py:1078-1079`, `:1086-1087`, `:546`, `:475-477` |
| fix ① F3 기존 32행은 일반 delete·stderr·예외 종류를 보지 않음 | **CLOSED** | C:104-107, K:286(DELETE 행), K:346. 원문 `tests/e2e/test_cli_pending_deletions.py:30-41`, `:202-204` |
| fix ① F4 RE-03이 더하는 것은 canary뿐 | **CLOSED** | C:79, C:259, K:339, K:352. 원문 `tests/integration/test_app_service.py:249-253` |
| fix ① F5 허용 드라이브 {2, 3, 6} | **CLOSED** | C:129, C:156, C:210. K:116 TL-01, K:105 TP-10. 원문 `models/_artifact_io.py:56` |
| fix ① F6 실패 표시 두 경로 | **CLOSED** | C:54-56, C:205 C-A8. 원문 `ui/ai_bridge.py:386-402`, `:407-432` |
| fix ② MB-04 → 미리 있는 빈 디렉터리 행 | **CLOSED** | K:342 RE-06, K:363. HEAD에서 `cli.py:208` `FileExistsError` → `error == "FileExistsError"`. 변이본은 종료 0이 되어 죽는다 |
| fix ② MA-05 → TA-05 | **CLOSED** | K:237. 사전 판정(C:215 순서 7)이 TP-16을 게시 전에 거부한다 |
| fix ② MB-05 → `lstat` spy | **CLOSED** | C:145 I7, K:45, K:340, K:364. 변이본은 `cli.py:196-198`의 첫 `lstat`에서 spy가 막는다. `resolve`에 닿기 전이다 |
| fix ③ 빠진 동치류 → 약 110행 | **CLOSED**(편차는 root 결정 대상) | K:13-20 a 52 / b 52 / c 8 = 112. 편차 +2(TP-17, TA-09)의 이유는 R:65 R-08에 있고 근거도 타당하다(eval §2.1, GD-P03-03 조건 ①) |
| fix ④ GS-P09 교차 메모 | **CLOSED** | C:133, C:285 |
| fix ④ G-P10·G-P14b 교차 메모 | **CLOSED**(보완 S3-7·S3-8) | C:286, C:287 |
| fix ④ CR GUI 행·RE-02를 `tests/ui`로, HOME patch | **CLOSED** | C:241-249, C:255. K:267, K:301-305. 격리는 `tests/ui/conftest.py:18-35`다. Windows `Path.home()`은 `USERPROFILE`을 쓰므로 함께 patch하는 것이 맞다 |
| others(eval 조건부 권고 채택) | **CLOSED** | R:37-59(R-07a~w). GD-P03-03 조건 ②는 요구에서 빼는 쪽으로 정리했다(C:217-221). 사유가 타당하다 |

**결론.** root가 요구한 판정과 fix 항목은 모두 닫혔다. 남은 결함은 §3의 새 발견이다.

## 2. 분모·ID·oracle 재계산

### 2.1 분모와 ID

| 단위 | 산식(내 재계산) | 합 | r2 주장 |
| --- | --- | ---: | --- |
| a | TF 14(8+4+1+1) + TP 20 + TL 2 + TA 9 + TR 4 + TU 2 + TD 1 | 52 | 52, 일치 |
| b | CR 5(3+2) + CE 41(8×5+KBI) + RE 6 | 52 | 52, 일치 |
| c | CE-TYPE 8×1 | 8 | 8, 일치 |
| 합계 | | 112 | 112, 일치 |

- **ID.** `case-ids.json`을 다시 셌다. 112개이고 중복은 0이다. 접두사가 단위마다 다르다(`GSP03A`·`GSP03B`·`GSP03C`).
  - 선택 확장(b +10, c +2)과 겹치는 ID는 0이다.
- **변이 ID.** MA-01~22는 a 소속이다. b는 MB-01·02·04·05·07(+08·09 선택)이고, c는 MB-03·06(+10 선택)이다. 충돌은 0이다.
  - 필수 수는 a 16, b 5, c 2로 eval §3.4 권고와 같다.
- **층별 합.** a는 unit 31 + UI 21 = 52(K:415-416)이다. b는 e2e 49(CR 3·CE 41·RE 5) + ui 3 = 52(C:241-243)다. 모두 일치한다.

### 2.2 손 oracle 독립성(원문 대조)

- **TF srt·vtt·txt literal(K:141-143).** `store.py:1074-1098`과 `_timestamp`로 손 계산해 보니 세 literal이 정확하다.
  - 3,599,999 ms → `00:59:59,999`, 3,600,001 ms → `01:00:00,001`이다.
  - vtt에서 `html.escape`는 `&amp;&lt;tag&gt;`를 낸다.
  - txt의 CR 보존도 맞다.
  - 제품 import는 없다.
- **json 구조 oracle(K:146-169).**
  - 손 dict의 키와 값은 다음 원문과 같다.
    - `_create_transcript` body(`store.py:547-557`)
    - `kind` 기본값 `"corrected"`(`:584`)
    - Segment 8필드(`models.py:33-41`)
    - 기본 coverage(`:52-60`, `:94`)
    - `_load`가 더하는 `revision_type`·`content_hash`(`:475-477`)
  - `revision_id`는 입력 정체성으로 받고, `content_hash`는 형식만 본다. 바이트 규약은 표준 라이브러리로 재직렬화해 비교한다. 독립적이다.
- **CE 손 표(K:309-329).**
  - 키 집합·`code`·`error` 이름이 `cli.py:464-474`, `:108-117`과 맞는다. `sqlite3.Error.__name__ == "Error"`, KeyError → `NOT_FOUND`다.
  - 주입 지점 8개를 확인했다.
    - `_export` 첫 호출 `get_session`(`cli.py:216`)
    - `RecordingService.__init__`의 `create_session`(`app/recording.py:112`, 그 전 Library 호출 0)
    - `list_sessions`(`:424`), `unfinished_sessions`(`:416`), `finalize_unfinished`(`:427`), `recover_session`(`:438`), `delete_session`(`:444`)
  - 공통 preflight `check_management_history`(`library.py:1299-1306`)와 Library 생성은 이 메서드들을 부르지 않는다. 그래서 주입은 명령 고유 지점에서 처음 발화한다.
  - DELETE 앞의 `revoke_session`은 upsert만 한다(`security/consent.py:715-722`).
- **CR(K:298-307).** `cli.py:21-23`, `:40`과 `ui/main.py:1508-1513`(`defer_history=True`)에 맞는다. 빈 `LOCALAPPDATA`를 GUI 분모에서 빼고 DEF-P03-1로 넘긴 것은 결함을 현행 고정하지 않는 올바른 처리다. 근거는 `app/device_policy.py:95-100`이다.
- **RE.** 관계 oracle(두 결과 비교)이며, 계획 GF-18(`s3-bundle-plan.md:22`, `:48`)이 요구한 형태다. 단, 사상의 범위에 결함이 있다(S2-4).

## 3. 새 발견

### S2(6건): 해당 단위의 구현 계약 전에 닫아야 한다. S2-4·S2-5는 b 착수 전이다

**S2-1 [a] 삭제 권위의 실제 신호가 계약과 다르다(사실 오류).**
- C:62-64(§1.1)는 읽기 시점 삭제 거부가 `deleted_sessions`/`CONTENT_SESSION_DELETED`라고 적었다. C-A7(C:204)과 §4.3 `EXPORT_SESSION_DELETED`(C:232), TR-03·04(K:204-205)는 이 전제 위에 서 있다.
- GUI 경로는 `ContentStore._db`이고 Library와 같은 `db_path`다(`store.py:286-288`). 이 경로에서 `_live`는 먼저 `self.library.get_session`을 부른다(`store.py:370-371`).
- `Library._live`(`library.py:1124-1139`)는 `deleted_sessions` 행이 있으면 `_writer_intent`가 True가 되어(`:1027-1041`) `StateConflict("Session has a deletion intent")`를 낸다. 이력을 검증할 수 없으면 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 낸다(`:1135-1137`).
- 그래서 GUI export에서 `CONTENT_SESSION_DELETED`(`store.py:375`)는 사실상 도달하지 않는다. 세션이 없을 때는 `KeyError`다.
- G-P12c 범위 초안(`build/g-p12c/scope-draft.md:15`)도 같은 두 예외를 명시한다. root G-P12c 판정은 "KeyError 문구를 삭제 문구와 분리(거짓 삭제 안내 금지)"다.
- **요구.**
  - §1.1을 정정한다.
  - §4.3에 분류 규칙을 닫는다. 근거로 쓸 선례는 정확한 args 일치(`app/desktop.py:366-367`)다. 대안은 G-P12c가 공개할 분류기 재사용이다.
    - `StateConflict` args == `("Session has a deletion intent",)` 또는 `CONTENT_SESSION_DELETED` → `EXPORT_SESSION_DELETED`
    - `DELETION_HISTORY_UNAVAILABLE` → G-P12c와 같은 안내
    - `KeyError` → `EXPORT_FAILED`
  - C-A7의 "공개 API"를 이름으로 고정한다(예: `store.transcript(revision_id)` 재읽기).
  - 메시지 문자열 파싱은 금지된다(`jobs/failures.py:91`). 정확 일치인지 여부를 계약에 적는다.

**S2-2 [a] MA-01·MA-15는 C-A1 아래에서 등가 변이다(변이 계획 오류).**
- C-A1 순서 1(C:209)에는 `\\`·`//` 접두 검사와 "비절대(드라이브 문자 아님)" 검사가 함께 있다.
- TP-02~05의 `\\srv\share\…`, `//srv/share/…`, `\\?\C:\…`, `\\.\…`는 Windows 경로 해석에서 드라이브가 두 글자 `X:`가 아니다. 그래서 접두 검사 하나를 지워도 같은 순서 1의 드라이브 문자 검사가 같은 code `EXPORT_TARGET_UNSAFE`로, I/O 없이 거부한다. 선례 `local_path`도 두 검사를 겹쳐 둔다(`_artifact_io.py:216-220`).
- 따라서 K:233 MA-01(→TP-02)과 K:247 MA-15(→TP-03)는 죽일 수 없다. 순서 1 전체를 지워도 순서 2의 드라이브 종류 probe가 UNC anchor를 거부할 수 있다. [추론, 미실행: ntpath 해석과 UNC anchor의 `GetDriveTypeW` 값]
- **요구.** 다음 중 하나를 택한다.
  - MA-01·15를 "중복 방어, 등가"로 분류하고 정적 검토로 돌린다. 대신 "순서 1 전체 제거" 변이를 필수로 두고, TP-02~05에서 드라이브 probe도 I7 spy에 넣어 probe 호출 0을 단언한다.
  - `ExportTargetError`에 닫힌 사유 detail을 두고 TP 행이 그것을 단언한다.
- 필수 변이 수(16)의 구성을 다시 적는다.

**S2-3 [a] TA 가족의 층과 기대가 어긋난다. 그래서 MA-13과 C-A8에 검출 행이 없다.**
- TA는 "unit(게시 primitive에 장애 주입)"이고(K:79, K:415 unit 31행), 기대는 "표시는 … `EXPORT_FAILED` 손 문구, 모든 TA 행에서 canary 0, `job_status` 불변"이다(K:198-199).
  - unit 층의 primitive는 content `status`도 `job_status`도 관측하지 못한다.
  - TA-01(store 거부)도 primitive 밖(worker의 store 호출)이다.
- 그 결과 K:245 MA-13("실패 표시에 `str(error)` 포함 → TA-02~04·06")은 검출 행이 없다.
- C-A8(C:205)의 핵심도 UI 행으로 검증되지 않는다. 핵심은 "실제 `DesktopAI.operation`의 실패 경로(`ai_bridge.py:426-432`가 항상 `job_status`에 'AI 작업 중단'을 씀)를 타지 않는다"는 것이다.
  - TF·TR 등 기존 UI 행에는 canary를 담은 OSError 주입이 없다.
- **요구.**
  - 표시·canary·`job_status`를 보는 UI 행을 둔다. 최소한 store 거부, canary OSError 1종(예: TA-03 또는 TA-06), TA-05 EXISTS를 **실제 `DesktopAI.operation`**(fake 아님)로 구동한다.
  - MA-13을 그 행에 다시 대응시키고, 층별 수(unit 31 / UI 21)를 고친다.
  - TP의 "표시" 기대(K:179)는 UI에서 관측하는 TP-14·16에 한정한다고 적는다.

**S2-4 [b] RE-01·C-B4의 "parse 동일 완화"가 실효가 없다.**
- C-B4(C:258)와 RE-01(K:337)은 "두 결과의 (상대 경로 → sha256) 사상이 같다"와 "`export.json` parse 결과가 같다"를 함께 요구한다.
- 그런데 `export.json`은 출력 폴더 안의 파일이다(`cli.py:283-284`). 그래서 sha256 사상에 그대로 들어간다.
- G-P10이 비결정 필드를 더하면 bytes 사상이 먼저 깨진다. R:54 R-07r이 "parse 동일로 완화했다"고 기록했지만 실제로는 완화되지 않는다. eval §3.3이 막으려던 위험(G-P10이 자기 11파일 밖 시험을 고침)이 그대로 남는다.
- **요구.** 사상을 "`export.json`을 제외한 모든 파일"로 정의한다. `export.json`은 parse 뒤 비교하되 G-P10이 목록화한 비결정 키를 뺀다. HEAD 결과는 바뀌지 않는다.

**S2-5 [b] b의 선행 조건에 G-P09b가 빠졌다.**
- C:28·C:245는 b를 "G-P10 착수 전"으로만 묶었다. §7의 G-P09a/b 행(C:289)은 c만 다룬다. `ui/main.py` 소유자 행(C:291)에도 G-P09b가 없다.
- G-P09b의 영향.
  - G-P09b는 `cli.py`와 `ui/main.py`를 쓴다(`g09-migration-backup-cases.md:388`).
  - `cli._export`를 reader 수명에 연결한다(`:356`).
  - G-P10은 G-P09 push 뒤에 시작한다(`assignments.md:526`).
- 그래서 "G-P10 전"이라는 조건만으로는 G-P09b 뒤에 b가 공개될 수 있다. 그러면 다음 행들이 HEAD `ddbb909` 기준과 어긋날 수 있다.
  - CE-EXPORT 주입 seam(`_export` 첫 호출, `cli.py:216`)
  - RE-01·03~06
  - RE-02(GUI `export_selected`, `main.py:985-1001`)
- G-P09b의 15파일 집합(`g09:388`)으로는 b 시험을 적응할 수 없다.
- **요구.** b의 선행을 "G-P09b 착수 전 공개"로 당기거나, G-P09b 계약에 GS-P03b 적응 메모를 넣는다. §7에 G-P09b(`cli.py`·`ui/main.py`)를 더한다.

**S2-6 [c] C-C2의 삭제 계열 분기에 행이 0이다.**
- C-C2(C:278)는 catch-all이 `code`를 갖는 명령에 기존 닫힌 함수로 code를 계산한다고 계약한다. 여기에는 삭제 계열 `_deletion_error_code`도 들어간다. 이 분기는 `cli.py:467-468`에서 따로 갈라진다.
- 그런데 c의 8행(K:382)은 삭제 계열 2명령을 뺀다. 기존 32행(`test_cli_pending_deletions.py:30-41`)도 집합 밖 예외를 주입하지 않는다.
- 그래서 "catch-all이 삭제 계열에서 `code`를 빼먹음" 변이가 생존한다. 새 실패 계약의 세 payload 분기 중 하나가 미검증이다.
- **요구.** 다음 중 하나를 택한다(root 결정).
  - `GSP03C-CE-LISTD-TYPE`·`GSP03C-CE-RETRY-TYPE` 2행을 더한다(c 10, 합 114). 주입 지점은 `pending_deletions`(`cli.py:418`)와 `deletion_generation`(`:142`)이다.
  - C-C2를 좁히고 삭제 분기를 UNVERIFIED로 기록한다.

### S3(10건): 구현 계약에서 보완

- **S3-1.** §0의 GF-18 행(C:36)이 계획의 "독립 golden bytes"(`s3-bundle-plan.md:22`)를 언급 없이 뺐다. 이 항목이 P08 배분(`:65`)이라는 제외 사유를 한 줄로 적는다.
- **S3-2.** C:84의 "`--version` 호출을 빼면 모든 CLI 시험이 `--root`를 명시"는 사실과 약간 다르다. `tests/integration/test_network_boundary.py:49`도 `--help`를 `--root` 없이 부른다. "단언 0" 결론은 그대로다.
- **S3-3 [a, 보안 검토 대상].**
  - C-A4(C:201)는 임시 파일 생성·쓰기·fsync를 새로 기술한다. 기존 `_safe.open_file`(`:155-170`: O_EXCL, 열기 전후 `check_path`, identity), `write_all`(`:178-184`: 0바이트 진행 → OSError), `sync`(`:187-189`)를 재사용한다고 명시한다(I5 취지).
  - `atomic_json` 선례(`:205-206`)처럼 rename 직전에 `check_path`와 라이브러리 포함 검사를 다시 한다.
  - `check_path`의 협력 프로세스 경계(`:117-118`, 같은 사용자의 디렉터리 교체 경쟁은 막지 않음)를 잔여 위험으로 적는다.
  - worker 순서(판정 → store 읽기 → 임시 생성)를 고정한다. TR-04의 "임시 생성 0"이 이 순서에 의존한다.
- **S3-4 [a].** C-A1 순서 5의 장치 이름 집합(C:213)은 프로젝트 기존 집합 `_safe.identifier`(`:27-35`, COM0·LPT0 포함)와 다르다. `CONIN$`·`CONOUT$`와 위첨자 숫자 변형도 빠졌다. 출처 목록을 하나로 정한다(I5).
- **S3-5 [a].** C-A5는 "알 수 없는 필터 거부"를 요구한다. 그런데 TF에는 "확장자 없음 + 빈/알 수 없는 필터" 행이 없어서 "알 수 없는 필터 수용" 변이가 생존한다. +1행을 두거나 선택 변이로 명시한다.
- **S3-6 [a·b].**
  - TR-01(K:202)은 교체한 revision의 bytes가 달라야 MA-09를 TR-01로 죽인다. 지금은 TR-02로만 죽는다.
  - RE-05(K:341)는 junction 대상이 라이브러리 **밖**이어야 MB-07이 죽는다. 안이면 포함 검사가 가린다.
  - 두 조건을 fixture 정의에 적는다.
- **S3-7.** G-P10 교차 메모(C:286)를 보완한다.
  - RE-06의 `error == "FileExistsError"`와 GS-P03c의 seam(b.1과 같은 주입 지점)을 포함한다.
  - G-P10의 11파일은 C00이 승인한 집합이다("11파일 유지", `assignments.md:526`). 그러므로 "G-P10이 GS-P03b 시험 적응을 자기 파일 집합에 넣는다"는 계약 개정이 필요하다고 적는다.
- **S3-8.** G-P14b 메모(C:287)는 순서를 적지 않았다. `export_target`은 GS-P03a 공개 뒤에만 존재한다. G-P14b는 G-P10 뒤다(`assignments.md:536`). "GS-P03a가 먼저면 import 재사용, 아니면 primitive 소유를 다시 정함"을 적는다.
- **S3-9 [a].** C-A8은 완료·실패 문구의 표시 조건을 정하지 않았다. C-A6(클릭 시점 id) 때문에 세션을 바꾼 뒤 다른 세션 패널에 "완료"가 뜰 수 있다. 기존 콜백은 `session_id`·`view_generation`으로 막는다(`ui/content.py:607`). 같은 guard를 둘지 정한다.
- **S3-10.**
  - c의 회귀 근거(K:395, b CE 41행)는 b가 main에 있어야 성립한다. "b → c" 순서를 명시한다.
  - TA-09(win32 아님)의 guard 시점(임시 생성 전인지 게시 직전인지)을 정한다. "rename 0"과 MA-07 검출 행이 이 시점에 따라 달라진다.

## 4. 분할과 직렬 계획 판정

- **실패 계약.**
  - a: 전사 export의 닫힌 `EXPORT_*` 결과 하나다.
  - b: 제품 변경 0인 시험 보강이고, 계획 항목 GF-18 잔여 하나에서 나왔다.
  - c: `INTERNAL_ERROR` catch-all 하나다.
  - 세 단위가 서로 섞이지 않는다. 파일 집합도 겹치지 않는다(C:178-183, C:240-243, C:265-268).
- **a.** 다음 조건이 모두 계약에 있다.
  - G-P12c 공개 뒤에 한다.
  - GS-P09보다 먼저 한다.
  - 보안 관점 검토자를 둔다.
  - G-P12c는 아직 PLANNED다(`assignments.md:532`). 범위 초안(`build/g-p12c/scope-draft.md:28`)은 export를 범위 밖으로 둔다.
  - 단, G-P12c의 삭제 예외 분류와 맞춰야 한다(S2-1).
- **b.** 판정 문구대로 G-P10 전에 둔다. 그러나 실효 선행은 G-P09b 전이다(S2-5).
- **c.** G-P09b 전 공개 또는 병합으로 root 판정과 일치한다.
  - 병합하면 G-P09b의 승인된 15파일 집합을 개정해야 한다.
  - b보다 뒤에 와야 한다(S3-10).

## 5. r2가 요청한 root 결정에 대한 의견(참고, 결정 아님)

- **GD-P03-10a A**(명령별 키 집합 유지, 새 code 0): 동의한다. `STORAGE_ERROR`가 이미 일반 code다(`cli.py:117`, `:137`). 단, S2-6을 함께 닫는다.
- **GD-P03-10b A**(`gui` 제외): 동의한다(OBS-P03-5).
- **GD-P03-13 A**(`transcript-<session 12>-<revision 8>.srt`): 동의한다. `identifier` 규칙(`_safe.py:24-35`) 때문에 파일 이름으로 안전하다.
- **R-08**(a 52): 수용을 권한다. TA-09가 없으면 GD-P03-03 조건 ①과 MA-20이 무검증이다.
- **c의 사슬 자리, DEF-P03-1 배정, 배정표 GS-P03 행:** root 사항이다.

## 6. 미검증·한계

- 실행 0의 정적 검토다. 다음 [추론]은 실행으로 확인하지 않았다.
  - S2-2의 Windows 경로 해석과 UNC anchor의 `GetDriveTypeW` 값
  - S2-1의 GUI 경로 예외 종류(코드 읽기로는 확실하나 실행 0)
  - Windows에서 파일 아래 경로를 `lstat`할 때의 예외 종류(TP-20 기대와 관련)
- r2의 미검증 목록(C:309-318)은 그대로 유효하다.
