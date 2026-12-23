EVAL — GS-P03 contract: AGREE 11 / DISAGREE 1 / factual 6

# GS-P03 계약 초안 r1 root 독립 평가

- 평가자: rcy-claude04 root가 지정한 독립 평가 하위 에이전트. 작성자(rcy-claude-pb)가 아니다. 같은 모델 사이의 검토이며 인간 전문가나 실장비 검증을 대체하지 않는다.
- 기준: main `ddbb909`(HEAD 확인). 읽기만 했다. pytest·probe·변이 실행 0, 제품·시험·문서 쓰기 0, Git 쓰기 0.
- 입력 hash(sha256, 재계산 일치): `contract-draft.md` `caa480f9…9281`, `cases-draft.md` `6655b17c…394c`, `report.md` `4a77698d…bb1f`(첫 줄 DRAFT_READY).
- 미추적 `docs/testing/g10-export-split-cases.md`, `g14-retention-diagnostics-cases.md`는 읽기만 했다.

## 1. 사실 대조

### 1.1 확인됨(요지)

| 초안 주장 | 근거(file:line) | 판정 |
| --- | --- | --- |
| 전사 export는 dialog 결과를 검증 없이 `path.open("x")`로 최종 이름에 쓴다. 필터 `chosen`은 버린다 | `ui/content.py:941-961`(944 dialog, 952 Path, 953 suffix, 954 revision, 958 open "x") | 정확 |
| 미지원 형식은 파일 생성 전 store가 거부한다 | `content/store.py:1074-1081`(데이터 생성 뒤 open) | 정확 |
| 실패하면 `OPERATION_FAILED_MEDIA_PRESERVED`가 되고 "AI 작업 중단"으로 표시된다 | `ui/tasks.py:69-84`, `ui/ai_bridge.py:385-400`, `:432` | 대체로 정확(F6 보충) |
| AI lane이 바쁘면 `False`를 돌려주고 안내가 없다 | `ai_bridge.py:381-382`, `content.py:961` | 정확 |
| `_output_directory`: UNC 문자열·조상 링크/재분석·라이브러리 내부를 거부하고 `mkdir(exist_ok=False)`. 드라이브 종류·ADS·장치 이름 검사는 없다 | `cli.py:192-209` | 정확 |
| `export.json`이 마지막 marker이고 실패하면 marker 없이 부분 폴더가 남는다 | `cli.py:282-287`, `tests/e2e/test_health_export.py:75-90` | 정확 |
| UNC·링크 거부 분기를 직접 고정하는 시험은 0건이다 | tests 전체에서 "Network export paths"·"Linked export paths"·`_output_directory` 0건 | 정확 |
| GUI는 private `cli._export`를 부르고 `time_ns` 폴더를 만들며 절대 경로를 표시한다 | `ui/main.py:985-1001` | 정확 |
| CLI 기본 root의 세 분기와 GUI `run(None)`의 다른 대체값, 빈 문자열이면 cwd 상대 경로 | `cli.py:21-23`, `main.py:1508-1512`. GUI 진입점은 `pyproject.toml:41` `recoryn-desktop = recoryn.ui:launch` → `launch()` → `run(None)`이다(실제 도달함) | 정확(추론도 코드상 타당) |
| 기본 root 시험 0건, 모든 CLI 시험이 `--root`를 명시한다 | tests에 `_default_root` 0건. 다만 `_parser()`가 `default=_default_root()`(`cli.py:40`)로 매 파싱 때 평가하므로 "호출 0"이 아니라 "단언 0"이다 | 정확(표현만 보충) |
| 오류 payload `{"error": 타입 이름, "message": 고정}`, code는 일부 명령에만, 집합 밖 예외는 잡히지 않는다 | `cli.py:461-474`, `:404-406` | 정확 |
| G-P10: 11파일, `_output_directory` 유지, 새 이름만 허용하는 원자 게시, 파일명·schema v2 | `g10:58`, `:72`, `:101`, `:107-108`, `:207-214` | 정확 |
| G-P09 backup: root 밖 새 로컬 디렉터리, 동기화 위치 거부, `backup.json` marker, 유지보수 입장 gate, G-P09b가 `cli._export`를 reader 수명에 연결 | `g09:70`, `:94`, `:97`, `:356`, `:388` | 정확 |
| G-P14b는 `cli.py`를 포함하고 진단 export에 "새 로컬 파일, no-replace 원자 게시" 정책을 둔다 | `g14:151`, `:309` | 정확 |
| `local_path`가 가장 엄격한 사용자 경로 helper다 | `models/_artifact_io.py:213-232` | 정확 |
| `atomic_json`은 `os.replace`로 덮어쓴다 | `storage/_safe.py:192-207` | 정확 |
| G-P12c는 `export()`를 범위 밖으로 둔다 | `build/g-p12c/scope-draft.md:28`, `root-eval/eval.md:212-217` | 정확 |
| 배정표에 GS-P03 행이 없다 | `assignments.md`에 GS-P03 0건. GS 계획 승인은 `:543` | 정확 |
| 계획 행 번호 대응(`content.py:375/386/392`→`944/952/958`, `cli.py:420`→`464-474`) | HEAD 대조 | 정확 |

### 1.2 정정(factual 6)

| ID | 초안 위치 | 문제 | 근거 | 영향 |
| --- | --- | --- | --- | --- |
| F1 | contract §1.4 마지막 줄 | "G-P09a → G-P09b → G-P10 → G-P14b … **모두 `cli.py`를 쓴다**"는 틀렸다. G-P09a의 12 source에는 `cli.py`가 없다. 순서 자체(G-P09a/b 선행 → G-P10 → G-P14)는 맞다 | `g09:387`(G-P09a 행), `:388`(G-P09b만 cli.py), `assignments.md:526`·`:536` | 낮음. 같은 초안 §5·report §2의 "G-P09b·G-P10·G-P14b"가 맞는 서술이다 |
| F2 | C-T4 기대, cases a.3 TF | "bytes는 … UTF-8, **LF**"는 txt에서 틀렸다. store의 txt는 segment 본문의 `\r\n`을 그대로 둔다. 쓰기 모드 `newline="\n"`도 CR을 바꾸지 않는다. TF 고정 전사가 "segment 안 CRLF"를 포함하므로 txt 기대 bytes에는 CR이 있다. json은 `revision_id`(uuid4)와 `content_hash`를 담으므로 순수 손 literal로는 bytes를 고정할 수 없다 | `content/store.py:1078-1079`, `:475-477`. `tests/unit/test_content.py:112`(`"한글\n&<tag>\r\n\r\n끝"`) | 중간. oracle 실현 가능성 문제다(§3.3) |
| F3 | cases b.3 제외 사유, contract §1.3 "code는 삭제 … 에만" | 기존 32행이 "삭제 계열(delete, pending-deletions)" canary를 이미 본다는 것은 틀렸다. 32행 = {plain `list`, `list --unfinished`, `list --delete-pending`, `delete --retry-only`} × fixture 4 × mode 2다. **일반 `delete`**(retry 아님, `deletion=False`라 code 없음, ConsentStore를 연다)는 없다. stderr와 예외 종류 축도 보지 않는다 | `tests/e2e/test_cli_pending_deletions.py:30-41`, `:202-204`. `cli.py:404-406`, `:440-445` | 중간. CE 분모가 GF-18 "삭제 분기"를 빠뜨린다(§3.1) |
| F4 | cases b.4 "RE-03은 첫 결과 불변과 출력 canary를 더한다" | 같은 대상 재export 뒤 첫 결과 bytes 불변과 원본 불변은 이미 단언돼 있다. 새로 더하는 것은 canary뿐이다 | `tests/integration/test_app_service.py:249-252` | 낮음 |
| F5 | GD-P03-04 "드라이브 종류가 **로컬 고정**이면 허용" | C-T1은 `local_path`와 같은 규칙이라고 했다. 그런데 `local_path`는 removable·fixed·RAM disk {2, 3, 6}을 허용한다. "고정"을 글자대로 구현하면 USB 대상이 거부된다 | `models/_artifact_io.py:56`, `:223` | 낮음~중간. 허용 집합을 명시해야 한다 |
| F6 | contract §1.1 실패 표시 | OSError·FileExistsError에는 맞다. 다만 `normalize_failure`가 `CODE_GROUPS` 안의 code를 내면(MemoryError→OOM, StateConflict `DELETION_HISTORY_UNAVAILABLE` 특례 등) `_show_preparation(kind="stt")`로 STT 준비 문구가 나간다. "AI 작업 중단"은 content `status`가 아니라 `panel.job_status`에 쓰인다 | `ai_bridge.py:385-400`, `:409-420`, `:432`. `jobs/failures.py:90-101` | 낮음. C-T7 결과 형식 조건(§2 GD-P03-08)과 연결된다 |

## 2. 결정 판정(GD-P03-NN)

| ID | 판정 | 근거와 조건 |
| --- | --- | --- |
| GD-P03-01 기존 파일 | **AGREE A**(기본 거부) | 아래 §2.1. 조건: 권위 있는 거부는 게시 시점의 no-replace rename이 한다. 사전 판정은 안내용이다. `DontConfirmOverwrite`로 모순을 없앤다 |
| GD-P03-02 경로 정책 위치 | **AGREE A**(조건) | 새 `app/export_target.py`는 G-P10 `app/export.py`와 이름·파일이 겹치지 않는다. 조건 ① 조상 링크/재분석 판정은 `storage/_safe.check_path`를 **import해 재사용**한다(수정 0). 드라이브 종류 판정도 `_artifact_io`의 `DRIVE_ALLOWED`·probe를 재사용하거나 같은 상수를 참조한다. 같은 판정의 여섯 번째 복제본이 되지 않게 한다(I5, 계획 G01BR-15 "공통 경로 정책을 복제하지 않는다"). ② G-P14b(`g14:151`)가 거의 같은 "새 로컬 파일 + 같은 디렉터리 TEMP + no-replace 게시 + cleanup 실패 별도 표시"를 요구한다. root가 지금 교차 계약 메모로 "G-P14b는 이 primitive를 재사용한다"를 기록한다. import만 하면 G-P14b 20파일은 늘지 않는다 |
| GD-P03-03 no-replace primitive | **AGREE A**(조건) | CPython `os.rename`은 Windows에서 대상이 있으면 실패하고, G-P10 `g10:107`과 같다. CI는 Windows뿐이다(`.github/workflows/core.yml:12`·`:53`). 조건 ① win32가 아니면 fail closed(`EXPORT_FAILED`) 또는 `os.link`+unlink 경로를 둔다. POSIX에서 조용히 덮어쓰는 primitive를 남기지 않는다. ② "게시 뒤 identity 확인"이 불일치하면 무엇을 할지 정의한다(이미 게시된 이름은 지울 수 없다). 정의하지 않으면 요구를 빼고, 정의하면 TA 행을 더한다 |
| GD-P03-04 동기화 폴더 | **AGREE A**(조건) | 동기화 감지 수단이 코드베이스에 없다(G-P09도 정책만 적음). B는 새 휴리스틱을 발명해야 한다. 사용자가 고른 위치이고 Recoryn 자체 전송이 아니므로 네트워크 불변식과 충돌하지 않는다. 조건 ① 허용 드라이브 = {removable, fixed, RAM}을 명시한다(F5). ② 재분석 조상 거부가 우선한다. OneDrive 자리표시자 폴더가 reparse 속성을 보이면 결과는 `EXPORT_TARGET_UNSAFE`다. 이것은 실장비 관찰 게이트로 둔다 |
| GD-P03-05 형식 | **AGREE A** | 확장자 우선, 없으면 필터 확장자, 미지원은 거부. 필터 문자열 → 확장자 대응은 손 표로 둔다. 알 수 없는 필터는 거부한다 |
| GD-P03-06 revision 시점 | **AGREE A**(명확화) | `getSaveFileName`은 modal 중첩 event loop라 250 ms tick → `panel.load`가 dialog 동안 돌 수 있다(G-P12c scope:20-27 C 경로). 그래서 클릭 시점 고정이 의미가 있다. 다만 TR-01("바뀌면 클릭 시점 것을 export")과 TR-02("None이면 export하지 않음")는 패널 상태에 따라 규칙이 갈린다. 한 규칙으로 정한다. 권고: 항상 클릭 시점 id를 쓰고 거부는 store 권위(C-T6)만으로 한다. TR-02의 기대는 그 권위 결과로 다시 쓴다 |
| GD-P03-07 게시 직전 권위 | **AGREE A** | G-P10 "완료 직전 권위"와 같다. 재확인 뒤 rename 사이의 잔여 창은 "의도보다 먼저 끝난 export"와 같은 의미로 수용한다고 적는다. 삭제가 외부 export를 지우지 않는 원칙(`g10:105`)과 일치한다 |
| GD-P03-08 실패 표시 | **AGREE A**(조건) | `tasks.py`를 바꾸지 않아 GS-P01c GD-09와 충돌하지 않는다. 조건: worker 결과 형은 `NormalizedFailure`·`AIStatus`가 아닌 전용 형이어야 한다. 그렇지 않으면 `ai_bridge.py:409-420`이 `_show_preparation`으로 보낸다(F6). 표시는 content `status`이고, G-P12c 삭제 안내와 같은 label이므로 문구를 조율한다(G-P12c eval:216) |
| GD-P03-09 GUI 기본 root | **AGREE A**(보강) | `ui/main.py`는 GS-P01 사슬 소유다. 보강: `app/device_policy.user_location`은 빈 `LOCALAPPDATA`를 "사용 불가, never cwd"로 다룬다(`device_policy.py:95-100`, `tests/integration/test_device_policy.py:412-415`). GUI의 cwd 상대 root는 이 제품 원칙과 어긋나는 결함이므로, 관찰이 아니라 S3 결함 행으로 `ui/main.py` 소유 단위에 넘긴다. CR GUI 행은 "현행 고정(characterization)"으로 표기한다 |
| GD-P03-10 CLI 집합 밖 예외 | **AGREE A**(조건) | I4를 닫는다. 조건 ① code를 가진 명령(finalize·recover·`list --unfinished`·deletion 2종)에서 INTERNAL_ERROR payload에 `code`를 붙일지 정한다. 기존 닫힌 집합(`_error_code`, `_DELETION_CODES`)에 값을 더할지(예: STORAGE_ERROR 재사용 대 INTERNAL_ERROR 신설)도 정한다. 지금 초안은 키 집합 손 표(b.2)와 모순된다. ② `gui` 분기(`cli.py:393-400`)를 포함할지 정한다. ③ `KeyboardInterrupt`·`SystemExit`는 `Exception` 밖이라 영향이 없음을 명시한다. ④ 배치는 GD-P03-11 판정을 따른다 |
| GD-P03-11 분할·순서 | **DISAGREE → A′(세 단위)** | a/b 분리 자체는 맞다. 그러나 b는 "시험 보강"(CR·CE 잡히는 집합·RE, `cli.py` 무변경)과 "기능·오류 수정"(catch-all hunk + CE-TYPE 행, 새 실패 계약 INTERNAL_ERROR)이라는 다른 유형 둘을 섞는다. 둘은 직렬 제약도 다르다. 시험만이면 언제든 가능하고, hunk는 `cli.py` 사슬 안에 둬야 한다. push 단위 규칙(`push-units.md:7` 하나의 실패 계약, `:45` 실패하는 시험만 선행 공개 금지)에 따라 다음과 같이 나눈다. **GS-P03a**(초안대로), **GS-P03b**(시험 보강만, G-P10 착수 전 공개 권장), **GS-P03c**(catch-all hunk + TYPE 행, G-P09b 착수 전 또는 그 단위에 병합, root 결정) |
| GD-P03-12 유지보수 gate | **AGREE A** | `g09:70`은 유지보수가 "내보내기 입장"을 막는다고 한다. 전사 export도 내보내기다. G-P09a 공개 전에는 사실로만 기록하고 구현 계약에서 API를 다시 고정한다 |

### 2.1 "기존 파일 기본 거부" 대 "명시 원자 교체" 판단

- **A를 택한다.**
  - 프로젝트의 모든 export 계열이 no-replace를 택했다. G-P09 backup(`g09:94`), G-P10 export(`g10:101`·`:107`), G-P14b 진단(`g14:151`)이다. 전사만 교체를 허용하면 같은 앱 안에서 정책이 갈리고, 공통 primitive(GD-P03-02)도 두 가지 의미를 가져야 한다.
  - "조용한 덮어쓰기·손실 금지" 불변식에서 B는 조용하지는 않다. 그러나 확인 주체가 Qt **네이티브** dialog다. 시험은 이를 monkeypatch로 대체할 수밖에 없어 확인 자체를 검증할 수 없다. dialog가 닫힌 뒤 교체까지의 사이에 확인한 파일과 다른 파일이 생기거나 바뀌면, 사용자가 확인하지 않은 파일을 덮는다. Windows에는 identity CAS rename이 없다. 이 창을 닫을 수 없다.
  - B의 추가 의미: hardlink 대상(다른 이름은 옛 내용 유지), 읽기 전용·다른 프로그램이 연 대상(PermissionError), ACL·ADS·속성 소실, 교체 중 실패. 이들은 초안 추정 +3행보다 크다. 교체 UX는 나중에 별도 결정으로 되돌릴 수 있다. 반대로 A에서 B로 가는 것은 확장이고, B에서 A로 가는 것은 회귀다.
- **A의 비용과 완화.** dialog 기본 이름이 고정 `"transcript.srt"`(`content.py:947`)라서 같은 폴더에 두 번째 export는 항상 거부된다. 구현 계약에서 다음을 권한다(필수 아님).
  - 기본 이름에 세션·revision 짧은 id 또는 시각을 넣는다. 오디오 export의 `time_ns` 선례가 있다.
  - 거부 문구는 "같은 이름의 파일이 있어 내보내지 않았습니다 · 다른 이름을 고르세요"처럼 행동을 안내한다.
- **A의 정확성 조건.** NTFS는 대소문자를 구분하지 않으므로 대소문자만 다른 기존 이름도 거부된다. 이것을 TP 행으로 고정한다. 사전 판정과 rename 사이에 대상이 생기면 rename 실패가 최종 권위다(TA-05).

## 3. 경우의 수·oracle·변이

### 3.1 산술 재계산

| 항목 | 초안 | 재계산 | 판정 |
| --- | --- | --- | --- |
| TF | 8+4+1+1 | 14 | 일치 |
| TP | 열거 16 | 16 | 일치 |
| TA / TR / TU / TD | 7 / 4 / 2 / 1 | 동일 | 일치 |
| GS-P03a | 44 | 14+16+7+4+2+1=44 | 일치 |
| CR | 3+2 | 5 | 일치 |
| CE | 7×5+7+1 | 43 | 일치 |
| RE | 5 | 5 | 일치 |
| GS-P03b / 합계 | 53 / 97 | 53 / 97 | 일치 |
| 선택지 B(GD-10) / B(GD-01) | b 46·합 90 / a 47 | 동일 | 일치 |
| ID 유일성 | TF 01~14 등, CE `<명령>-<예외>` 7×6+KBI | 43개 유일, 충돌 0 | 일치 |

산술은 맞다. 문제는 분할 누락이다.

### 3.2 분할 누락(분모 수정 권고)

- **CE 명령 축(F3):** 일반 `delete`를 더한다. GF-18 원문(`s3-bundle-plan.md` §3 GF-18 "일반 오류·삭제·확정/복구 분기")이 삭제 분기를 요구한다. 8×5=40, +TYPE 8(c 단위), +KBI 1. `list --delete-pending`·`delete --retry-only`의 예외 종류 × stderr 축은 선택이다. 넣으면 10명령이다.
- **CE 주입 지점:** "명령의 첫 저장소 호출"은 비-simulate 6명령에서 모두 공통 `check_management_history()`(`cli.py:411-412`)가 된다. 그러면 명령 축이 payload 분기(code 유무) 2~3개 동치류로 줄어든다. 공통 preflight 1행과 명령별 고유 호출 주입(get_session, unfinished_sessions, finalize_unfinished, recover_session, list_sessions, `_simulate`의 첫 Library 쓰기)으로 행마다 주입 지점을 고정한다.
- **TP 누락 동치류:**
  - 끝 공백(`t.srt `). C-T1에는 있고 TP에는 없다.
  - 순방향 슬래시 UNC(`//srv/share/t.srt`). `local_path`는 두 접두를 모두 막는다.
  - 부모가 파일. C-T1 "부모 존재·디렉터리"의 후반부다.
  - **허용 쪽 양성 행:** removable 드라이브(주입), reparse 없는 일반 폴더(동기화 허용 A의 대표). 양성 행이 없으면 "fixed만 허용" 같은 과잉 거부 변이가 생존한다.
- **TA 누락:** short write. a.1에는 있고 TA에는 없다. GD-P03-03 조건 ②를 정의하면 게시 뒤 identity 불일치 행도 필요하다.
- **권고 합계(예시, GD 권고안 + 위 보강):**
  - GS-P03a = TF 14 + TP 19 + 허용 2 + TA 8 + TR 4 + TU 2 + TD 1 = **50**
  - GS-P03b = CR 5 + CE 41(8×5+KBI) + RE 6(§3.4 빈 기존 디렉터리 행 추가) = **52**
  - GS-P03c = CE-TYPE 8
  - 합계 **110**. 선택 deletion 2명령을 넣으면 b는 +10, c는 +2다.

### 3.3 oracle 독립성

- 제품 함수 import 금지 목록과 파일 시스템 직접 측정은 적절하다.
- **TF txt/json(F2):**
  - txt 기대 bytes는 CR을 포함한 손 literal이어야 한다. "LF" 문구를 고친다.
  - json은 uuid4 `revision_id`와 `content_hash`가 들어가므로 둘 중 하나를 쓴다. ⓐ 구조 oracle: parse 뒤 손 dict와 비교하고, `revision_id`는 생성 반환값을 입력 정체성으로 쓴다. ⓑ 바이트 규약만 손 단언: `sort_keys`, `separators`, BOM 없음, 끝 개행 없음.
  - GS-P09가 provenance 필드를 더하면 json 기대가 바뀐다. ⓐ가 덜 깨진다.
- **RE-01:** 두 결과를 서로 비교하는 관계 oracle이고 계획(`s3-bundle-plan.md` §3 GF-18)이 요구한 형태다. 다만 "export.json **bytes** 동일"은 G-P10 v2가 비결정 필드(생성 시각·export id 등)를 더하면 G-P10이 자기 11파일 밖 시험을 고쳐야 한다. parse 뒤 동일로 완화하거나, G-P10 계약에 "GS-P03b RE 시험 적응 의무"를 적는다.
- **RE-04/05의 `error == "ValueError"`:** G-P10이 `_output_directory`를 `app/export.py`로 옮기며 `ValidationError`(ValueError 하위)로 바꾸면 이름이 바뀐다. 같은 교차 계약 메모가 필요하다.
- **CR:** "없음·빈 값" 행은 `USERPROFILE`·`HOME`도 tmp로 patch한다. spy가 실패해도 실제 홈에 `Recoryn`이나 `.local/share/recoryn`이 생기지 않게 한다. GUI `run(None)` 행은 `LOCALAPPDATA` 없음이면 `Path.home()`이다.
- **RE-02:** Windows의 `time.time_ns()` 해상도(Python 3.11, 약 15.6 ms) 때문에 빠른 연속 export 두 번이 같은 폴더 이름을 만들 수 있다. `time_ns`를 서로 다른 값으로 주입하고, 표시 문구가 아니라 파일 시스템 결과를 단언한다. 표시 경로는 GS-P01c가 바꿀 수 있다.

### 3.4 변이 계획

| ID | 초안 검출 행 | 판정 |
| --- | --- | --- |
| MA-05 `os.replace` | TP-14, TA-05 | **TP-14는 검출 못 한다.** 판정 단계(C-T1 "대상 부재")가 게시 전에 거부하므로 게시 primitive에 닿지 않는다. 검출은 TA-05(게시 경쟁)뿐이다. TA-05는 실제 rename 위의 barrier 행이어야 한다 |
| MB-04 `exist_ok=True` | RE-03 | **생존한다.** 같은 대상 재export는 `exist_ok=True`여도 첫 WAV `open("xb")`(`cli.py:343`)에서 FileExistsError로 종료 1이 되고, 첫 결과도 불변이다. 검출하려면 "**미리 있는 빈 디렉터리**를 대상으로 하면 거부되고 디렉터리가 빈 채로 남는다"는 행(RE-06)이 필요하다 |
| MB-05 UNC 검사 제거 | RE-04 | 검출은 된다(`error`가 OSError 계열로 바뀜). 다만 변이본은 UNC `lstat`으로 SMB 이름 해석, 즉 **네트워크 접근**과 시간 초과를 일으킬 수 있다. `Path.lstat` spy가 UNC 인자면 즉시 실패하게 해서 무네트워크로 죽인다 |
| 그 밖의 MA·MB | — | 대응 행과 맞다(MA-01/02/03/04/06/07/08/09/10/11/12, MB-01/02/03) |

필수로 더할 것:
- MA-13 실패 표시에 `str(error)` 포함 → TA canary 행(I4)
- MA-14 드라이브 종류 검사 제거 → TP-08(네트워크 불변식)
- MA-15 `//` 접두 검사 제거 → 신규 TP 행
- MA-16 busy 안내 생략 → TU-02
- MB-06(c 단위) INTERNAL_ERROR payload에 예외 문자열 포함 → CE-TYPE

권고 필수 수: a 16, b 5(MB-04 행 교체), c 2.

### 3.5 시험 배치 위험

- CR GUI 2행과 RE-02는 MainWindow·`run()`을 쓰는 UI 층이다. 그런데 GS-P03b 파일은 `tests/e2e/…`다. `tests/ui/conftest.py:18-36`의 `LOCALAPPDATA`·`default_policy_store` 격리가 e2e에는 없다. 실제 사용자 `%LOCALAPPDATA%\Recoryn\preferences`를 건드릴 수 있으므로 신규 `tests/ui/` 파일로 옮기거나 같은 격리를 재현한다.
- symlink 행(TP-09, RE-05 등)은 Windows 개발 환경에서 권한이 필요하다. junction은 `_winapi.CreateJunction`으로 권한 없이 만든다. symlink 불가 환경에서 skip을 PASS로 세지 않는다(UNVERIFIED로 집계).

## 4. 충돌·직렬 계획

| 상대 단위 | 겹침 | 권고 |
| --- | --- | --- |
| G-P12c(진행 중, `ui/content.py` 포함 4파일) | 같은 파일. hunk는 분리되고 `status` label을 공유한다 | GS-P03a는 G-P12c 공개 뒤에 한다(초안과 같음). G-P12c Q4(세션 변경 시 비움)를 TR-02 기대의 전제로 적는다. 문구 체계를 맞춘다 |
| GS-P09(content·Job provenance, `content.py`·store·`ai_bridge.py`) | 같은 파일이다. 전사 JSON 필드가 바뀔 수 있다 | 초안 §5 충돌 표에 **누락**됐다. GS-P03a → GS-P09 순서를 권한다. TF json은 구조 oracle로 두거나, GS-P09 계약에 GS-P03a 시험 적응을 넣는다 |
| G-P10(APPROVED, hold 문서, `cli.py`·`app/export.py`·`library.py`) | GS-P03b는 시험만이고 c는 `cli.py` hunk다 | GS-P03b는 G-P10 착수 전 공개(survey §3-8 "G10 착수 전에 공개하거나 계약을 조정"). G-P10 계약에 다음 교차 메모를 남긴다: RE·CE 주입 seam, `export.json` 동일성, `error` 이름이 G-P10 뒤에도 성립하도록 유지하거나 G-P10이 적응 파일로 포함한다 |
| G-P09a / G-P09b | G-P09a는 `cli.py`를 쓰지 않는다(F1). G-P09b는 `cli.py`(8 source)를 쓰고 `cli._export`를 reader 수명에 연결한다 | GS-P03c hunk는 G-P09b 착수 전 공개 또는 G-P09b에 병합한다(root 결정). GD-P03-12 gate는 G-P09a 공개 뒤 구현 계약에서 고정한다 |
| G-P14b(`cli.py`, 진단 export) | 파일 대상 no-replace primitive의 의미가 겹친다 | GD-P03-02 조건 ②로 `export_target` 재사용을 지금 기록한다. 이중 구현을 막는다 |
| GS-P01a/b/c, OBS1-FIX, X1-tick-fix(`ui/main.py`) | 쓰기 겹침 0. GS-P03b의 CR GUI·RE-02가 `main.py` 동작을 **읽는다** | 표시 문구가 아니라 파일 시스템·spy 결과를 단언한다. 행 번호가 아니라 공개 호출로 구동한다. GS-P01c의 α-M은 window lane이다. GS-P03a는 DesktopAI lane이므로 결과 형 조건(GD-P03-08)을 따로 둔다 |
| U2·AUDIT·RECEIPT-02·G1U | 쓰기 겹침 0 | 초안과 같다 |

**분할 권고(GD-P03-11 A′):**
1. **GS-P03a** 안전한 전사 export: `app/export_target.py` 신규, `ui/content.py` `export()`, 신규 unit·ui 시험, 사례 문서. G-P12c 공개 뒤에 한다. 계획 G01BR-15에 "**보안 검토 필수**"가 있으므로 검토자 배정에 보안 관점을 명시한다(초안에 누락).
2. **GS-P03b** CLI·오디오 export 회귀(시험만): CR(UI 행은 tests/ui로), CE 잡히는 집합(+일반 delete), RE(+빈 기존 디렉터리). G-P10 착수 전이면 언제든 가능하다.
3. **GS-P03c** CLI catch-all: `cli.py` 최상위 except 1곳, CE-TYPE 행, code 키 규칙. `cli.py` 사슬 안 자리는 root가 정한다.

## 5. 종합 판정

- **판정: CONDITIONAL — 결정 승인 가능, 계약 r2 필요.**
- **지금 승인할 수 있는 것:** GD-P03-01 A(§6-4 착수 조건), 그리고 GD-P03-02~10·12의 조건부 권고안.
- **r2 전 반영할 것:**
  1. F1~F6 정정
  2. GD-P03-11을 세 단위로 분할
  3. CE에 일반 `delete`를 더하고 주입 지점을 행마다 고정
  4. TP·허용·TA 누락 동치류
  5. MA-05 검출 행을 TA-05로 정정. MB-04용 빈 기존 디렉터리 행. MB-05 무네트워크 spy. 필수 변이 MA-13~16·MB-06
  6. txt CR과 json oracle 방식
  7. catch-all의 code 키 규칙과 `gui` 범위
  8. GUI 행을 tests/ui로 옮기고 HOME patch
  9. G-P10·G-P14b·GS-P09 교차 계약 메모
  10. 보안 검토 요구
- **착수 순서:**
  - GS-P03b는 r2 승인 뒤 바로 가능하다(G-P10 전).
  - GS-P03a는 G-P12c 공개 뒤에 한다.
  - GS-P03c는 `cli.py` 사슬 자리 결정 뒤에 한다.
- **미검증(초안과 같음):** Qt 네이티브 dialog의 덮어쓰기 확인·확장자 부착, 볼륨 종류별 rename 의미, OneDrive 자리표시자의 reparse 노출, dialog 중 실제 tick 발생, 집합 밖 예외의 실제 traceback. 이번 평가도 실행 0이다.
