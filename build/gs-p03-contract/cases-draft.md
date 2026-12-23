# GS-P03 경우의 수 초안 r1 — GS-P03a 전사 export, GS-P03b CLI·오디오 export 회귀

상태: **초안(DRAFT)**. 행은 모두 **계획**이고 실행 집합 E는 0이다. 형식은 [시험 경우의 수 설계](../../docs/testing/case-space.md)를 따른다. 행 수는 계약 초안의 권고안(GD-P03-01 A, GD-P03-05 A, GD-P03-10 A) 기준이다. 다른 선택지일 때의 차이는 각 절에 적었다. 작성 rcy-claude-pb, 자기 최종 승인 0.

## 0. 합계

| 단위 | 가족별 분모 | 합계 |
| --- | --- | ---: |
| GS-P03a | TF 14, TP 16, TA 7, TR 4, TU 2, TD 1 | **44** |
| GS-P03b | CR 5, CE 43, RE 5 | **53** |
| 합계 | | **97** |

선택지별 차이:
- GD-P03-10 B(catch-all 없음): CE의 집합 밖 예외 7행이 분모에서 빠지고 관찰로 넘어간다. b는 46, 합계는 90이다.
- GD-P03-01 B(명시 교체): TP-14가 "교체 성공" 행으로 바뀐다. 교체 원자성 행 3개(교체 중 실패, 교체 대상 hardlink, 읽기 전용 대상)가 더해져 a는 47이다.

## 1. 공통 oracle 규약

- **기대값의 출처:** 손 literal과 손 표다. 다음 제품 함수나 상수를 import·호출해 기대값을 만들지 않는다: `ContentStore.export_transcript`, `cli._error_code`·`_deletion_error_code`, `_default_root`, `export_target`의 판정 함수.
- **파일 시스템 진실:** 시험이 직접 잰 값이다. 실행 전후의 대상 디렉터리 목록(이름 집합), 각 파일 sha256과 크기, 기존 파일 mtime, 라이브러리 DB·journal·세션 폴더 hash를 본다.
- **출력 canary:** 주입 예외 메시지에 canary `GSP03_CANARY C:\\GSP03\\secret tok-5f1e`를 넣는다. stdout·stderr·UI 표시 어디에도 canary와 `Traceback`이 없어야 한다.
- **경쟁:** barrier·Event로 순서를 강제한다. sleep은 쓰지 않는다.
- **삭제 이력 영수증:** Library를 쓰는 행은 행마다 새 Library를 연다(GS-P01 계약 §2.1과 같은 원칙). 공유하면 행 시작마다 `deletion_history_status() == READY`를 단언한다.
- **모듈 시간 예산:** 60초 이하. 동시 시험 프로세스는 2개 이하다.

## 단위 GS-P03a — 전사 export

### a.1 인자와 동치류

| 인자 | 동치류(대표) |
| --- | --- |
| 대상 문자열 | 정상 절대 로컬 / 상대 / UNC `\\srv\share\t.srt` / `\\?\C:\…` / `\\.\…` / ADS `t.srt:s` / 장치 이름 `CON.srt` / 끝 점 `t.srt.` |
| 드라이브 종류 | 고정 로컬 / 네트워크(주입) |
| 조상·대상 | 정상 / 조상 symlink / 조상 junction / 대상 자체가 링크 |
| 라이브러리 관계 | 밖 / 안 / 안(대소문자 변형 경로) |
| 대상 상태 | 없음 / 기존 일반 파일 / 기존 디렉터리 / 부모 없음 |
| 형식 | srt / vtt / txt / json, 확장자 소문자·대문자, 확장자 없음(필터 4), 미지원 `.doc`, 확장자·필터 불일치 |
| 장애 지점 | store 거부 / 임시 생성 실패 / 쓰기 중 ENOSPC·short write / fsync 실패 / 게시 경쟁(대상 출현) / 게시 기타 OSError / 임시 정리 실패 |
| 시점 | dialog 중 revision 교체 / dialog 중 revision None / 읽기 뒤 삭제 의도 / 읽기 전 삭제 |
| UI | dialog 취소 / AI lane busy / dialog 옵션 |

직적 전수는 만들지 않는다. 경로 판정은 형식과 독립이다(판정이 쓰기 전에 끝남). 그래서 거부 행은 형식 1개(srt)로 둔다. 형식 행은 정상 경로 1개로 둔다.

### a.2 가족과 분모

| 가족 | 분할·산식 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| TF 형식 | {srt, vtt, txt, json} × {소문자, 대문자} 8 + 확장자 없음 × 필터 4 + 미지원 `.doc` 1 + 확장자·필터 불일치(`.txt` + SRT 필터 → txt) 1 | UI(실제 `ContentPanel.export`, `getSaveFileName` monkeypatch) | **14 / 0** |
| TP 경로 거부 | 상대, UNC, `\\?\`, `\\.\`, ADS, `CON.srt`, `t.srt.`, 네트워크 드라이브, 조상 symlink, 조상 junction, 대상 링크, 라이브러리 안, 라이브러리 안(대소문자 변형), 기존 파일, 기존 디렉터리, 부모 없음 | unit(`export_target`, 드라이브 종류는 주입 io) + 기존 파일·라이브러리 안 2행은 UI도 함께 관측 | **16 / 0** |
| TA 원자성 장애 | store 거부, 임시 생성 실패, 쓰기 중 ENOSPC, fsync 실패, 게시 경쟁, 게시 기타 OSError, 임시 정리 실패 | unit(게시 primitive에 장애 주입) | **7 / 0** |
| TR 시점·권위 | dialog 중 revision 교체, dialog 중 revision None, 읽기 뒤·게시 전 삭제 의도, 읽기 전 삭제 | UI(barrier) | **4 / 0** |
| TU UI | dialog 취소, AI lane busy | UI | **2 / 0** |
| TD dialog 옵션 | `DontConfirmOverwrite` 설정 | UI(dialog 호출 인자 spy) | **1 / 0** |
| 합계 | | | **44 / 0** |

**ID:** `GSP03A-TF-01`~`14`, `GSP03A-TP-01`~`16`, `GSP03A-TA-01`~`07`, `GSP03A-TR-01`~`04`, `GSP03A-TU-01`~`02`, `GSP03A-TD-01`. 번호와 동치류의 대응은 위 표의 나열 순서다.

### a.3 기대(손 oracle)

- **TF.** 고정 손 전사 1개(2 segment)를 쓴다. 내용은 한글, `&<tag>`, segment 안 CRLF, 1시간 경계 시각 하나다.
  - 형식별 기대 bytes를 손 literal로 둔다(UTF-8, LF, BOM 없음). 최종 파일 bytes가 literal과 정확히 같다.
  - 대상 디렉터리에는 최종 파일 하나만 생기고 임시 파일은 0이다. 표시는 완료 문구다.
  - 확장자가 없으면 최종 이름 = 입력 + 필터 확장자다. 미지원 `.doc`은 `EXPORT_TARGET_UNSUPPORTED_FORMAT`이고 파일 0이다.
- **TP.** 표시 = 거부 code의 손 문구다. 대상 디렉터리 목록은 전후가 같고, 기존 파일은 bytes·mtime이 불변이다. 라이브러리 hash도 불변이다. 판정 중 쓰기 시도 0은 io spy로 잰다.
- **TA.** 최종 이름은 0이다. 이 export가 만든 임시 파일은 정리된다. 정리 실패 행에서는 남은 이름이 결과에 기록되고 다른 파일은 그대로다. 표시는 `EXPORT_FAILED` 손 문구이고 canary는 0이다.
- **TR.**
  - revision 교체: 클릭 시점 revision의 bytes가 나간다.
  - revision None: export하지 않고 안내한다.
  - 삭제 의도(게시 전): 최종 이름 0, 임시 정리, 삭제 중 문구.
  - 읽기 전 삭제: 같은 결과이고 파일 생성 0이다.
- **TU.** 취소: 파일 0, 표시 불변. busy: 안내 문구, 파일 0.
- **TD.** `getSaveFileName`의 options에 `DontConfirmOverwrite`가 있다.

### a.4 제외와 사유

- 형식 × 경로 거부: 판정이 형식과 독립이다(쓰기 전).
- 경로 거부 × 장애: 거부되면 게시 단계에 도달하지 않는다.
- POSIX rename 의미: Windows 전용 제품이다(GD-P03-03). 시험은 Windows에서 돈다.
- Qt 네이티브 dialog 실동작: 시험은 `getSaveFileName`을 monkeypatch하고 실제 동작은 관찰로 둔다.

### a.5 기존 시험 대응(재사용, 중복 신설 안 함)

- `tests/unit/test_content.py:107-130`: store 수준 형식 oracle. GS-P03a의 TF는 파일 쓰기·이름·표시를 본다.
- `tests/e2e/test_ai_workflow.py:139`: 고정 전사 SRT 재생성 동일성(GF-18 원래 시험).

### a.6 변이(필수 12, 실행 0)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MA-01 | UNC 검사 제거 | TP-02 |
| MA-02 | ADS 검사 제거 | TP-05 |
| MA-03 | 라이브러리 포함 검사 제거 | TP-12, TP-13 |
| MA-04 | 조상 재분석 검사 제거 | TP-09, TP-10 |
| MA-05 | 게시를 `os.replace`로 | TP-14(기존 파일 덮어씀), TA-05 |
| MA-06 | 임시 없이 최종 이름에 직접 쓰기 | TA-03(부분 파일이 최종 이름에 남음) |
| MA-07 | 임시 정리 생략 | TA-03~06(TA-02는 임시 생성 자체가 실패해 정리할 대상이 없음) |
| MA-08 | 게시 전 삭제 권위 재확인 생략 | TR-03 |
| MA-09 | revision을 dialog 뒤에 읽기 | TR-01 |
| MA-10 | `DontConfirmOverwrite` 생략 | TD-01 |
| MA-11 | 확장자 없을 때 필터 확장자 미부착 | TF-09~12 |
| MA-12 | 장치 이름 검사 제거 | TP-06 |

선택: fsync 생략(TA-04의 fsync 호출 spy), 끝 점 검사 제거(TP-07), 대소문자 변형 처리 제거(TP-13).

## 단위 GS-P03b — CLI·오디오 export 회귀

### b.1 가족과 분모

| 가족 | 분할·산식 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| CR 기본 root | CLI `_default_root` {LOCALAPPDATA 설정, 없음, 빈 문자열} 3 + GUI `run(None)` {설정, 없음} 2. GUI 빈 문자열은 관찰(GD-P03-09) | unit(env monkeypatch, GUI는 `Library` 생성자 spy로 경로만 포착하고 창은 만들지 않음) | **5 / 0** |
| CE CLI 오류 출력 | 명령 {export, simulate, inspect, list, list --unfinished, finalize, recover} 7 × 잡히는 예외 {ValueError, RuntimeError, OSError, sqlite3.Error, KeyError} 5 = 35 + 집합 밖 예외(TypeError) × 명령 7 = 7(GD-P03-10 A) + KeyboardInterrupt 1 | e2e(in-process `cli.main`, 명령의 첫 저장소 호출에 canary 예외 주입, capsys) | **43 / 0** |
| RE 오디오 반복 export | 서로 다른 새 대상 2곳(CLI) 1 + GUI 두 번(서로 다른 `time_ns` 폴더) 1 + 같은 대상 재export 1 + UNC 대상 1 + 링크 조상 대상 1 | e2e·UI | **5 / 0** |
| 합계 | | | **53 / 0** |

**ID:** `GSP03B-CR-01`~`05`, `GSP03B-CE-<명령>-<예외>`(명령 `EXPORT`·`SIMULATE`·`INSPECT`·`LIST`·`LISTU`·`FINALIZE`·`RECOVER`, 예외 `VALUE`·`RUNTIME`·`OS`·`SQLITE`·`KEY`·`TYPE`), `GSP03B-CE-KBI`, `GSP03B-RE-01`~`05`.

### b.2 기대(손 oracle)

- **CR.** 손 literal 경로다.
  - 설정: `<값>\Recoryn`
  - 없음·빈 값(CLI): `~/.local/share/recoryn`
  - GUI 없음: `~/Recoryn`
  - 호출 중 디렉터리 생성은 0이다(CLI help·version 선례와 같음).
- **CE.**
  - 종료 코드는 1이다(KBI는 130, payload `{"error": "INTERRUPTED", "recovery_available": true}`).
  - stdout은 JSON 한 줄이다. 키 집합은 명령별 손 표를 따른다. finalize·recover·list --unfinished는 `{"error","code","message"}`, 그 밖은 `{"error","message"}`다.
  - `error`는 예외 클래스 이름이다(집합 밖은 `INTERNAL_ERROR`). `message`는 고정 문구다.
  - stdout·stderr의 canary는 0이고 `Traceback`도 0이다.
  - 주입 지점이 1회 이상 호출됐는지는 보조로 확인한다(공허한 통과 방지).
- **RE.**
  - **두 대상:** 각 출력 폴더의 (상대 경로 → sha256) 사상이 같고 `export.json` bytes가 같다. 원본 bytes·DB hash는 불변이다. 파일명·schema 값은 단언하지 않는다(G-P10이 v2로 바꿈, 관계 oracle).
  - **같은 대상:** 두 번째는 종료 코드 1이고 출력 canary는 0이다. 첫 결과의 사상은 불변이다.
  - **UNC·링크:** 종료 코드 1이고 폴더 생성은 0이다. payload `error`는 `ValueError`다.

### b.3 제외와 사유

- 삭제 계열 CLI(`delete`, `pending-deletions`): `tests/e2e/test_cli_pending_deletions.py:176-209` 32행이 canary를 이미 본다. 다시 만들지 않는다.
- 예외 × 명령 중 실제 호출 경로가 없는 조합은 구현 계약에서 표로 확정한다. 예를 들어 simulate는 KeyError를 낼 경로가 없을 수 있다. 주입이 그 지점을 대체하므로 분모는 유지하되, 주입 지점을 행마다 적는다.
- RE의 4 GiB 분할: G-P10 범위다.

### b.4 기존 시험 대응

- `tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-260`: 같은 대상·라이브러리 내부 거부의 종료 코드. RE-03은 첫 결과 불변과 출력 canary를 더한다.
- `tests/e2e/test_cli_finalize.py:108`, `:121-137`: 성공 출력의 root 미노출과 refusal 키 집합. CE는 예외 종류 축과 stderr를 더한다.
- `tests/ui/test_recovery_ui.py:549-576`: GUI 오디오 export 1회. RE-02는 반복과 동일성을 더한다.

### b.5 변이(필수 5, 실행 0)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MB-01 | `_default_root`가 빈 `LOCALAPPDATA`를 설정으로 취급 | CR-03 |
| MB-02 | 오류 payload에 `str(error)` 포함 | CE 전 행(canary) |
| MB-03 | 최상위 catch-all 제거(GD-P03-10 A일 때) | CE-*-TYPE 7행 |
| MB-04 | `_output_directory`의 `exist_ok=True` | RE-03 |
| MB-05 | `_output_directory`의 UNC 검사 제거 | RE-04 |

선택: 링크 검사 제거(RE-05), finalize의 `code` 키 제거(CE-FINALIZE-*).

## 2. 시간 예산과 실행 방식

- GS-P03a: unit 23행(TP 16, TA 7)은 1초 단위로 끝난다. UI 행 TF 14·TR 4·TU 2·TD 1은 새 창이 필요하므로 모듈 60초 이하를 목표로 하고, 구현 때 잰다.
- GS-P03b: CE 43행은 in-process라 빠르다. RE는 실제 Library·확정 세션이 필요하므로 fixture template를 복제해 쓴다. 모듈 60초 이하가 목표다.
- 변이 묶음 실행은 HEAVY이므로 root 승인 1건씩만 한다.
