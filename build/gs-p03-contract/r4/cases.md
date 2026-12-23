# GS-P03 경우의 수 r3 — 단위 a(전사 export)·b(CLI·오디오 회귀, 시험만)·c(CLI catch-all)

상태: **초안 r4(DRAFT)**. 행은 모두 **계획**이고 실행 집합 E는 0이다.
- 형식은 [시험 경우의 수 설계](../../../docs/testing/case-space.md)를 따른다.
- 행 수는 root 판정 r1·r2와 계약 r3 기준이다.
  - r1: GD-P03-01 A, GD-P03-11 A′
  - r2: GD-P03-10a·10b·13 A, R-08 수용, S2·S3 전부 채택
- 작성: r1 rcy-claude-pb, r2·r3 rcy-claude-p9. 자기 최종 승인은 0이다.
- ID 생성과 산술은 `work/case_ids.py`(표준 라이브러리만)로 다시 계산했다. 결과는 `work/case-ids.json`이다.
- r3 대비 바뀐 곳은 [response.md](response.md)에 있다(r2 대비는 `../r3/response.md`).
- root 판정 decisions-r4: a 59 / b 52 / c 10 = 121을 받았다.

## 0. 합계

| 단위 | 가족별 분모 | 층 | 합계 |
| --- | --- | --- | ---: |
| GS-P03a | TF 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3, TV 2 | unit 31(TP·TL·TA) / UI 28(TF·TR·TU·TD·TW·TV) | **59** |
| GS-P03b | CR 5, CE 41(8 × 5 + KBI 1), RE 6 | e2e 49 / ui 3 | **52** |
| GS-P03c | CE-TYPE 10(명령 10 × TypeError) | e2e 10 | **10** |
| 합계 | | | **121** |

**r2(112)에서 바뀐 수(+7).**

| 단위 | 변경 | 근거 |
| --- | --- | --- |
| a +3 | TW-01~03. 실제 `DesktopAI.operation`으로 구동하는 UI 행 | S2-3, root 판정 "+UI rows recounted" |
| a +1 | TF-15. 확장자 없음 + 알 수 없는 필터 | S3-5. 선택 변이 대신 행을 택했다 |
| a +1 | TR-05. 실제 `.tmp-` 잔여 → 삭제 이력 확인 불가 | S2-1 분류 규칙 2 |
| c +2 | LISTD-TYPE, RETRY-TYPE | S2-6, root 판정 c 10 |
| a +2(r4) | TV-01·02. TP-14·16의 표시 문구를 보는 UI 행 | r3 재검토 S3-N3, decisions-r4 |

- S2-1 분류 규칙의 다른 두 갈래는 이미 행이 있다. 규칙 1은 TR-03·04, 규칙 3(KeyError)은 TW-01이다.
- root 판정이 적은 "합 114"는 a 52 + b 52 + c 10이다. 여기에 S2-3의 UI 행 3, S3-5의 행 1, S2-1 규칙 2의 행 1을 더하면 119다(decisions-r3 수용). r4는 S3-N3의 UI 행 2를 더해 121이다(decisions-r4 수용).

**선택지별 차이.** 선택 삭제 계열 2명령을 b의 CE에 넣으면 b는 +10(2 × 5)이다. c는 이미 그 2명령을 포함한다.

## 1. 공통 oracle 규약

- **기대값의 출처는 손 literal과 손 표다.** 다음 제품 함수나 상수를 import·호출해 기대값을 만들지 않는다.
  - `ContentStore.export_transcript`·`_encode`·`_timestamp`
  - `cli._error_code`·`_deletion_error_code`·`_REFUSAL_CODES`·`_DELETION_CODES`
  - `export_target`의 판정 함수·code 상수·장치 이름 상수
  - `_artifact_io.DRIVE_ALLOWED`
  - G-P12c의 `_DELETED_CODES`
  - (시험 대상인 `cli._default_root`·`cli.main`·`ContentPanel.export`는 부른다. 기대는 손으로 쓴다.)
- **파일 시스템 진실은 시험이 직접 잰다.**
  - 실행 전후 대상 디렉터리 목록(이름 집합)
  - 각 파일의 sha256과 크기
  - 기존 파일의 bytes·mtime
  - 라이브러리 원본 미디어(`audio.pcm`·`blocks.jsonl`) bytes
- **출력 canary.** 주입 예외 메시지에 canary `GSP03_CANARY C:\GSP03\secret tok-5f1e`를 넣는다. 다음 어디에도 canary, `Traceback`, root 절대 경로(원문과 JSON escape 둘 다)가 없어야 한다.
  - CLI stdout·stderr(capsys)
  - UI `status`·`job_status` 문자열
- **경쟁.** barrier·`threading.Event`로 순서를 강제한다. sleep·시간 대기로 순서를 만들지 않는다.
- **삭제 이력 영수증.** Library를 쓰는 행은 행마다 새 Library를 연다(GS-P01 계약 §2.1과 같은 원칙). template를 복제하는 경우 복제 뒤 `deletion_history_status() == READY`를 단언한다.
- **무네트워크(I7).** UNC·`//` 입력을 쓰는 행은 `Path.lstat`·`os.lstat`·`os.stat` spy를 둔다. 인자가 `\\`·`//`로 시작하면 spy가 즉시 `AssertionError`를 낸다.
  - **단위 a는 드라이브 종류 probe(주입 io의 `drive_type`)도 같은 spy에 넣는다**(S2-2).
  - TP-02~05는 lstat·stat·drive probe 호출이 모두 0임을 단언한다.
  - 정상본에서는 spy 호출이 0이어야 하고, 변이본은 네트워크 접근 없이 죽는다.
- **symlink 권한.** symlink 행은 만들 수 없는 환경에서 skip한다. skip은 PASS로 세지 않고 UNVERIFIED로 집계해 보고한다. junction은 `_winapi.CreateJunction`(선례 `tests/e2e/test_cli_finalize.py:249`)으로 권한 없이 만든다.
- **시간 예산.** 모듈마다 60초 이하를 목표로 한다. 동시 시험 프로세스는 2개 이하다. 변이 묶음은 HEAVY라서 root 승인 1건씩 돌린다.

---

## 단위 GS-P03a — 전사 export

### a.1 인자와 동치류

| 인자 | 동치류(대표) |
| --- | --- |
| 대상 문자열 | 정상 절대 로컬 / 상대 / UNC `\\srv\share\t.srt` / `//srv/share/t.srt` / `\\?\C:\…` / `\\.\…` / ADS `t.srt:s` / 장치 이름 `CON.srt` / 끝 점 `t.srt.` / 끝 공백 `t.srt ` |
| 드라이브 종류(주입 probe) | removable 2 / fixed 3(실제 tmp) / network 4 |
| 조상·대상 | 정상 / 조상 symlink / 조상 junction / 대상 자체가 링크 |
| 라이브러리 관계 | 밖 / 안 / 안(대소문자 변형 경로) |
| 대상 상태 | 없음 / 기존 일반 파일 / 기존 파일(대소문자만 다름) / 기존 디렉터리 / 부모 없음 / 부모가 파일 |
| 형식 | srt·vtt·txt·json × 소문자·대문자, 확장자 없음 × 필터 4, 확장자 없음 × 알 수 없는 필터, 미지원 `.doc`, 확장자·필터 불일치 |
| 장애 지점(worker 순서 ②~⑧) | store 거부 / 임시 생성 실패 / 쓰기 중 ENOSPC / 짧은 쓰기(0바이트 진행) / fsync 실패 / 게시 경쟁(대상 출현) / 게시 기타 OSError / 임시 정리 실패 / win32 아님 |
| store 예외 분류(계약 §4.3) | 삭제 의도 `StateConflict` / 삭제 이력 확인 불가 `ValidationError(DHU)` / `KeyError` |
| 시점 | dialog 중 표시 revision 교체 / dialog 중 패널 비움 / 읽은 뒤·게시 전 삭제 의도 / 읽기 전 삭제 의도 / 읽기 전 `.tmp-` 잔여 |
| UI | dialog 취소 / AI lane busy / dialog 호출 인자(옵션·기본 이름) / 실제 `DesktopAI.operation` 결과 경로 |

**직적 전수는 만들지 않는다.**
- 경로 판정은 형식과 독립이다. 판정이 쓰기 전에 끝나고, 형식 판정(순서 6)은 경로 판정(순서 1~5) 뒤다. 그래서 경로 거부 행은 형식 1개(srt)로 둔다.
- 형식 행은 정상 경로 1개로 둔다.
- 장애 행은 정상 경로·srt 1개로 둔다.

### a.2 가족과 분모

| 가족 | 분할·산식 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| TF 형식 | {srt, vtt, txt, json} × {소문자, 대문자} 8 + 확장자 없음 × 필터 4 + 확장자 없음 × 알 수 없는 필터 1 + 미지원 `.doc` 1 + 불일치(`.txt` + SRT 필터) 1 | UI(실제 `ContentPanel.export`, `getSaveFileName` monkeypatch) | **15 / 0** |
| TP 경로 거부 | 아래 목록 20 | unit(`export_target`, 드라이브 종류는 주입 probe). **표시(content `status`)는 TV 가족이 TP-14·16에 대해 관측한다**(S3-N3) | **20 / 0** |
| TL 허용 양성 | removable 드라이브(주입 2), 재분석 없는 일반 폴더(동기화 허용 A의 대표) | unit | **2 / 0** |
| TA 원자성 장애 | 아래 목록 9 | unit(게시 primitive와 worker 함수에 장애 주입, 결과 code·파일 시스템만 관측) | **9 / 0** |
| TR 시점·권위 | 아래 목록 5 | UI(barrier) | **5 / 0** |
| TU UI | dialog 취소, AI lane busy | UI | **2 / 0** |
| TD dialog 호출 인자 | `DontConfirmOverwrite`와 고유 기본 이름 | UI(`getSaveFileName` 인자 spy) | **1 / 0** |
| TW 실제 operation 결과 경로 | store 거부(KeyError), canary OSError, 게시 경쟁 EXISTS | UI(**실제 `DesktopAI.operation`**, fake 아님. MainWindow의 ai_bridge 패널) | **3 / 0** |
| TV 거부 표시 | TP-14(라이브러리 안), TP-16(기존 파일)의 UI 대응 | UI(실제 `ContentPanel.export`, `getSaveFileName` monkeypatch) | **2 / 0** |
| 합계 | | | **59 / 0** |

**ID와 동치류 대응.**

| ID | 동치류 |
| --- | --- |
| GSP03A-TF-01·02 | `t.srt`·`t.SRT` |
| GSP03A-TF-03·04 | `t.vtt`·`t.VTT` |
| GSP03A-TF-05·06 | `t.txt`·`t.TXT` |
| GSP03A-TF-07·08 | `t.json`·`t.JSON` |
| GSP03A-TF-09~12 | `t` + 필터 SRT·VTT·Text·JSON |
| GSP03A-TF-13 | `t.doc` |
| GSP03A-TF-14 | `t.txt` + SRT 필터 |
| GSP03A-TF-15 | `t` + 알 수 없는 필터 문자열 `"Other (*.*)"` |
| GSP03A-TP-01 | 상대 `t.srt` |
| GSP03A-TP-02 | `\\srv\share\t.srt` |
| GSP03A-TP-03 | `//srv/share/t.srt` |
| GSP03A-TP-04 | `\\?\C:\…\t.srt` |
| GSP03A-TP-05 | `\\.\…\t.srt` |
| GSP03A-TP-06 | ADS `t.srt:s` |
| GSP03A-TP-07 | `CON.srt` |
| GSP03A-TP-08 | 끝 점 `t.srt.` |
| GSP03A-TP-09 | 끝 공백 `t.srt ` |
| GSP03A-TP-10 | 네트워크 드라이브(주입 4) |
| GSP03A-TP-11 | 조상 symlink |
| GSP03A-TP-12 | 조상 junction |
| GSP03A-TP-13 | 대상 자체가 링크 |
| GSP03A-TP-14 | 라이브러리 안 |
| GSP03A-TP-15 | 라이브러리 안(대소문자 변형 경로) |
| GSP03A-TP-16 | 기존 일반 파일 |
| GSP03A-TP-17 | 기존 파일(대소문자만 다름) |
| GSP03A-TP-18 | 기존 디렉터리 |
| GSP03A-TP-19 | 부모 없음 |
| GSP03A-TP-20 | 부모가 파일 |
| GSP03A-TL-01 | removable(주입 2) |
| GSP03A-TL-02 | 일반 폴더 |
| GSP03A-TA-01 | store 거부(무결성 오류 주입) |
| GSP03A-TA-02 | 임시 생성 실패 |
| GSP03A-TA-03 | 쓰기 중 ENOSPC |
| GSP03A-TA-04 | fsync 실패 |
| GSP03A-TA-05 | 게시 경쟁: 사전 판정 뒤·rename 전 대상 출현 |
| GSP03A-TA-06 | 게시 기타 OSError |
| GSP03A-TA-07 | 임시 정리 실패(TA-03 경로 + unlink 실패) |
| GSP03A-TA-08 | 짧은 쓰기(write가 0바이트 진행) |
| GSP03A-TA-09 | win32 아님(platform 주입) |
| GSP03A-TR-01 | dialog 중 표시 revision 교체(두 revision의 bytes가 다름) |
| GSP03A-TR-02 | dialog 중 패널 비움(세션 변경, revision None) |
| GSP03A-TR-03 | 읽은 뒤·게시 전 삭제 의도 |
| GSP03A-TR-04 | 읽기 전 삭제 의도(dialog 중 삭제 의도 생성) |
| GSP03A-TR-05 | 읽기 전 실제 `.tmp-` 잔여(삭제 이력 확인 불가) |
| GSP03A-TU-01 | dialog 취소 |
| GSP03A-TU-02 | AI lane busy |
| GSP03A-TD-01 | dialog 호출 인자 |
| GSP03A-TW-01 | 실제 operation + store 거부(revision 삭제 뒤 `KeyError`) |
| GSP03A-TW-02 | 실제 operation + 쓰기 단계 `OSError(canary)` |
| GSP03A-TW-03 | 실제 operation + 게시 경쟁(TA-05와 같은 barrier) |
| GSP03A-TV-01 | UI에서 라이브러리 안 대상(TP-14와 같은 입력) |
| GSP03A-TV-02 | UI에서 기존 일반 파일 대상(TP-16과 같은 입력) |

### a.3 기대(손 oracle)

**TF 고정 손 전사.** 세션 `"gsp03a"`에 `create_transcript`로 두 segment를 만든다: `Segment("s", 0, 1, "한글")`, `Segment("hour", 3_599_999, 3_600_001, "&<tag>\r\n\r\n끝")`. 기대 bytes는 아래 Python 문자열 literal의 UTF-8 encode다(BOM 0).

| 형식 | 손 literal |
| --- | --- |
| srt | `"1\n00:00:00,000 --> 00:00:00,001\n한글\n\n2\n00:59:59,999 --> 01:00:00,001\n&<tag>\n끝\n"` |
| vtt | `"WEBVTT\n\n1\n00:00:00.000 --> 00:00:00.001\n한글\n\n2\n00:59:59.999 --> 01:00:00.001\n&amp;&lt;tag&gt;\n끝\n"` |
| txt | `"한글\n&<tag>\r\n\r\n끝"` — **segment 안 CR이 남는다**(정정 F2, LF 일괄 기대 아님) |
| json | **구조 oracle**(아래). bytes 손 literal은 쓰지 않는다 |

**json 구조 oracle**(정정 F2, root eval §3.3 ⓐ+ⓑ).
- ⓐ parse 결과가 손 dict와 같다.
  - `revision_id`는 `create_transcript`가 돌려준 값이다(입력 정체성).
  - `content_hash`는 형식(소문자 hex 64자)만 본다.
  - 나머지 키는 손 값이다.
  - r2 검토가 원문(`store.py:546-557`, `models.py:33-41`, `store.py:52-60`, `:475-477`)과 대조해 맞다고 확인했다. 구현 계약에서 실행 전에 다시 고정한다.

```text
{"schema_version": 1, "revision_id": <R>, "session_id": "gsp03a", "kind": "corrected",
 "segments": [
   {"segment_id": "s", "start_ms": 0, "end_ms": 1, "text": "한글", "speaker": null,
    "provenance": "audio", "track_id": null, "timing_quality": "model"},
   {"segment_id": "hour", "start_ms": 3599999, "end_ms": 3600001, "text": "&<tag>\r\n\r\n끝",
    "speaker": null, "provenance": "audio", "track_id": null, "timing_quality": "model"}],
 "parent_revision_id": null, "complete": true,
 "coverage": {"schema_version": 1, "planned": ["s", "hour"], "completed": ["s", "hour"],
              "failed": [], "missing": []},
 "audio_revision_id": null, "revision_type": "transcript", "content_hash": <64 hex>}
```

- ⓑ 바이트 규약.
  - 원문 bytes가 BOM 없이 시작한다.
  - 끝 개행이 없다.
  - 원문 = `json.dumps(json.loads(원문), sort_keys=True, ensure_ascii=False, separators=(",", ":"))`의 UTF-8이다. 표준 라이브러리 재직렬화이고, 제품 import는 0이다.

**TF 공통.**
- 대상 디렉터리에는 최종 파일 하나만 생기고 임시 파일은 0이다.
- 표시는 완료 문구다. `job_status`는 불변이다.
- TF-09~12: 최종 이름 = `t` + `.srt`·`.vtt`·`.txt`·`.json`이다.
- TF-13·15: `EXPORT_TARGET_UNSUPPORTED_FORMAT` 문구, 파일 0이다.
- TF-14: 이름 `t.txt`, bytes는 txt literal이다.

**TP.**
- 결과 code 기대는 계약 C-A1 순서표대로다.
  - TP-01~13·19·20: `EXPORT_TARGET_UNSAFE`
  - TP-14·15: `EXPORT_TARGET_INSIDE_LIBRARY`
  - TP-16·17·18: `EXPORT_TARGET_EXISTS`(기존 디렉터리도 같은 이름이 있는 경우다)
- **표시 문구는 TV-01·02가 본다**(S3-N3). TP 행은 unit에서 `ExportTargetError.code`를 본다.
- 대상 디렉터리 목록은 전후가 같다. 기존 파일은 bytes·mtime이 불변이다. 라이브러리 원본은 불변이다.
- 판정 중 쓰기 시도 0은 io spy로 잰다(`open`·`os.open`·`mkdir`·`rename` 호출 0).
- **TP-02~05는 I7 spy의 lstat·stat·드라이브 probe 호출이 모두 0이다**(S2-2). 순서 1이 I/O 전에 거부한다는 증거다.

**TL.** 게시에 성공하고, 최종 bytes는 srt literal이다. TL-01은 주입 probe가 2를 돌려주고 경로는 실제 tmp다.

**TA**(unit: worker가 돌려준 **닫힌 실패 종류**와 파일 시스템만 본다, S3-N2. code·표시는 content.py 매핑이고 TW·TV가 본다).
- 최종 이름은 0이다. 이 export가 만든 임시 파일은 정리된다.
- 실패 종류(계약 §4.3):
  - TA-01: `READ_REFUSED`(주입한 무결성 예외 객체를 그대로 담음)
  - TA-05: `PUBLISH_EXISTS`
  - TA-09: `PLATFORM_UNSUPPORTED`
  - TA-02~04·06~08: `IO_FAILED`
- worker는 unit에서 PySide6 없이 import된다(read·recheck callable은 시험이 넘긴다).
- TA-05:
  - 사전 판정 뒤 barrier에서 시험이 같은 이름(다른 bytes)을 만든다.
  - rename이 실패하고, 그 파일의 bytes는 시험이 쓴 그대로다.
- TA-07: 남은 임시 이름이 결과에 기록되고, 다른 파일은 그대로다.
- TA-09: worker 순서 ②에서 멈춘다. 임시 생성 0, rename 0, store 읽기 0이다(S3-10).
- 결과 객체 안의 모든 문자열에 canary가 0이다.

**TR**(UI).
- TR-01:
  - fixture: 두 revision의 bytes가 다르다(S3-6). 클릭 시점 revision A와 교체 revision B는 segment 문자열이 다르다.
  - dialog monkeypatch 안에서 `show_transcript(B)`를 부른다.
  - A의 bytes가 나간다.
- TR-02:
  - dialog monkeypatch 안에서 세션을 바꿔 `show_transcript(None)`이 된다(G-P12c Q4 전제).
  - 예외 0이고, 클릭 시점 revision의 bytes가 나간다(store 권위가 허용).
  - **새 세션 패널의 `status`에는 완료 문구를 쓰지 않는다**(C-A8 guard, S3-9). `status`는 세션 변경 뒤 값 그대로다.
- **TR-03·04 fixture(S3-N1).** 삭제 의도는 **대기 상태로 유지한다.** 예를 들어 같은 세션의 ChunkWriter를 열어 둔 채 `delete_session`을 부르면 `deleted`가 False로 남는다(선례 `tests/unit/test_content.py:170-175`). 소유자 없는 세션에서 부르면 즉시 완료되어 `KeyError` → `EXPORT_FAILED`가 되고 행 기대가 깨진다.
- TR-03:
  - 임시 쓰기 뒤·⑦ 재확인 전 barrier에서 삭제 의도를 만든다(대기 유지).
  - ⑦의 `store.transcript` 재읽기가 `StateConflict("Session has a deletion intent")`를 낸다.
  - 결과는 `EXPORT_SESSION_DELETED` 문구, 최종 이름 0, 임시 정리다.
- TR-04: dialog 중 삭제 의도를 만든다(대기 유지). ③ store 읽기에서 같은 `StateConflict`로 거부되고, 임시 생성도 0이다. `EXPORT_SESSION_DELETED` 문구다.
- TR-05:
  - dialog 중 실제 `deletion-journal/.tmp-` 잔여를 만든다.
  - ③에서 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`가 나고, `EXPORT_HISTORY_UNAVAILABLE` 문구(G-P12c와 같은 체계·같은 사실을 export에 맞춘 손 문구, S3-N5)다.
  - 삭제 중 문구가 아니고, 임시 생성 0이다.
- 모든 TR 행에서 `job_status`는 불변이다.

**TU.**
- TU-01: 파일 0, `status` 불변이다.
- TU-02: `operation`이 False를 돌려주게 주입한다. busy 안내 문구가 나오고 파일 0이다.

**TD.** `getSaveFileName` 호출 인자에서 다음을 본다.
- options에 `DontConfirmOverwrite`가 있다.
- 기본 이름이 `transcript-<session 앞 12>-<revision 앞 8>.srt` 손 literal이다(GD-P03-13 A, 처음 필터 SRT).

**TW**(UI, 실제 `DesktopAI.operation`, S2-3).
- 공통: content `status`는 code의 손 문구다. 다음이 모두 0이다.
  - `job_status`의 "AI 작업 중단"
  - STT 준비 문구(`_show_preparation`)
  - canary, `Traceback`
- 공통: `job_status` 텍스트는 export 전후 같다.
- TW-01:
  - 클릭 뒤 dialog monkeypatch 안에서 그 revision 행을 지운다(세션은 남김, 삭제 의도 없음). ContentStore에는 revision을 지우는 공개 API가 없으므로 fixture가 같은 DB에 직접 SQL로 지운다.
  - ③에서 `KeyError`가 나고 `EXPORT_FAILED` 문구다. **삭제 문구가 아니고, 원본 보존을 단정하는 말도 없다**(분류 규칙 3, S3-N1).
- TW-02: ⑤ `write_all`에 `OSError(canary)`를 주입한다. `EXPORT_FAILED` 문구, 최종 이름 0, 임시 정리, canary 0이다.
- TW-03: TA-05와 같은 barrier로 대상을 만든다. `EXPORT_TARGET_EXISTS` 문구이고, 시험이 만든 파일은 불변이다.

### a.4 제외와 사유

- 형식 × 경로 거부: 판정이 형식과 독립이다(쓰기 전).
- 경로 거부 × 장애: 거부되면 게시 단계에 도달하지 않는다.
- 게시 뒤 identity 불일치: 요구에서 뺐다(계약 C-A4).
- POSIX rename 의미: win32가 아니면 fail closed다(TA-09).
- Qt 네이티브 dialog 실동작: `getSaveFileName`을 monkeypatch하고, 실제 동작은 실장비 관찰로 둔다.
- OneDrive 자리표시자 reparse: 실장비 관찰 게이트다(GD-P03-04 조건 ②).
- `StateConflict("CONTENT_SESSION_DELETED")`: GUI 경로에서 사실상 도달하지 않는다(계약 §1.1). 같은 root mutex 안에서 `Library._writer_intent`가 같은 `deleted_sessions` 행을 먼저 본다. 다른 프로세스의 경쟁은 남는다. 분류 규칙 1이 함께 받지만 행은 두지 않는다.

### a.5 기존 시험 대응(재사용, 중복 신설 안 함)

- `tests/unit/test_content.py:107-122`: store 수준 형식 oracle이다. TF는 파일 쓰기·이름·표시를 본다.
- `tests/e2e/test_ai_workflow.py:139`: 고정 전사 SRT 재생성 동일성(GF-18 원래 시험)이다.

### a.6 변이(필수 17, 실행 0)

**등가로 분류(정적 검토, S2-2).**
- MA-01(`\\` 접두 검사만 제거)과 MA-15(`//` 접두 검사만 제거)는 등가다. 같은 순서 1의 "드라이브 문자 아님" 검사가 같은 code로 I/O 없이 거부하기 때문이다.
- 두 검사가 함께 있음은 비작성자 검토에서 코드로 확인한다.
- 대신 MA-23(순서 1 전체 제거)을 필수로 둔다.

**필수.**

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MA-02 | ADS 검사 제거 | TP-06 |
| MA-03 | 라이브러리 포함 검사 제거 | TP-14, TP-15 |
| MA-04 | 조상 재분석 검사(`check_path` 호출) 제거 | TP-11, TP-12 |
| MA-05 | 게시를 `os.replace`로 | TA-05, TW-03(TP-16은 사전 판정이 게시 전에 거부하므로 검출하지 못한다) |
| MA-06 | 임시 없이 최종 이름에 직접 쓰기 | TA-03(부분 파일이 최종 이름에 남음) |
| MA-07 | 임시 정리 생략 | TA-03·04·05·06·08(TA-02는 정리할 대상이 없고 TA-09는 임시를 만들지 않음) |
| MA-08 | 게시 전 삭제 권위 재확인(⑦ 재읽기) 생략 | TR-03 |
| MA-09 | revision을 dialog 뒤에 읽기 | TR-01(bytes가 다른 fixture), TR-02 |
| MA-10 | `DontConfirmOverwrite` 생략 | TD-01 |
| MA-11 | 확장자 없을 때 필터 확장자 미부착 | TF-09~12 |
| MA-12 | 장치 이름 검사 제거 | TP-07 |
| MA-13 | 실패 표시에 `str(error)` 포함 | **TW-02**(canary, S2-3 재대응) |
| MA-14 | 드라이브 종류 검사 제거 | TP-10 |
| MA-16 | busy 안내 생략 | TU-02 |
| MA-23 | 판정 순서 1 전체 제거 | TP-01~06. 특히 TP-02~05는 드라이브 probe 호출 0 단언으로 죽는다(I7) |
| MA-24 | 분류: `KeyError`를 삭제 의도로 분류 | TW-01 |
| MA-25 | 분류: 삭제 이력 확인 불가를 삭제 의도나 `EXPORT_FAILED`로 분류 | TR-05 |

**선택.**

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MA-17 | fsync 생략 | TA-04의 fsync 호출 spy |
| MA-18 | 끝 점·공백 검사 제거 | TP-08, TP-09 |
| MA-19 | 대소문자 변형 처리 제거 | TP-15, TP-17 |
| MA-20 | win32 guard 제거 | TA-09 |
| MA-21 | 기본 이름 고정 | TD-01 |
| MA-22 | 쓰기에 개행 변환(text mode) | TF-01~06·09~12·14 |
| MA-26 | 알 수 없는 필터를 SRT로 받아들임 | TF-15 |
| MA-27 | 결과 표시 guard(`session_id`·`view_generation`) 제거 | TR-02 |
| MA-28 | worker 순서에서 임시 생성을 store 읽기 앞으로 | TR-04, TR-05(임시 생성 0) |
| MA-29 | `EXPORT_FAILED` 문구가 원본 보존을 단정 | TW-01(S3-N1) |
| MA-30 | 거부 code → 문구 표에서 INSIDE_LIBRARY·EXISTS 문구 뒤바뀜 | TV-01, TV-02(S3-N3) |

## 단위 GS-P03b — CLI·오디오 export 회귀(시험만)

### b.1 가족과 분모

| 가족 | 분할·산식 | 층·파일 | Ω=F / E |
| --- | --- | --- | --- |
| CR 기본 root | CLI `_default_root` {LOCALAPPDATA 설정, 없음, 빈 문자열} 3 + GUI `run(None)` {설정, 없음} 2. GUI 빈 문자열은 결함 인계(DEF-P03-1, 보류)이고 분모 밖 | CLI 3: `tests/e2e/test_gsp03b_cli_output.py`. GUI 2: `tests/ui/test_gsp03b_output_ui.py`(`Library` spy, 창 생성 전 멈춤) | **5 / 0** |
| CE 잡히는 예외 출력 | 명령 8 × 예외 {ValueError, RuntimeError, OSError, sqlite3.Error, KeyError} 5 = 40 + KeyboardInterrupt 1 | e2e in-process `cli.main`, capsys, 명령별 고유 호출에 canary 예외 주입 | **41 / 0** |
| RE 오디오 반복·거부 | CLI 서로 다른 새 대상 2곳 1, GUI 두 번(주입 `time_ns` 두 값) 1, 같은 대상 재export 1, UNC 1, 링크(junction) 조상 1, 미리 있는 빈 디렉터리 1 | CLI 5: e2e. GUI 1: ui | **6 / 0** |
| 합계 | | | **52 / 0** |

**CE 명령과 주입 지점**(정정 F3, root eval §3.2, r2 검토 확인).
- 주입 지점을 명령별 고유 호출로 고정한다.
- 공통 preflight `check_management_history`(`cli.py:411-412`)는 KBI 행의 주입 지점이다.
- fixture는 행마다 새 빈 Library다. 주입이 첫 고유 호출에서 던지므로 세션 존재와 무관하다. session id는 손 literal `"s1"`이다.

| 명령 ID | argv(`--root <tmp>` 뒤) | 주입 지점(클래스 메서드 monkeypatch) |
| --- | --- | --- |
| EXPORT | `export s1 --output <tmp>/out` | `Library.get_session`(`_export` 첫 호출, `cli.py:216`) |
| SIMULATE | `simulate --seconds 0.05` | `Library.create_session`(`RecordingService.__init__`, `app/recording.py:112`) |
| INSPECT | `inspect s1` | `Library.get_session` |
| LIST | `list` | `Library.list_sessions` |
| LISTU | `list --unfinished` | `Library.unfinished_sessions` |
| FINALIZE | `finalize s1` | `Library.finalize_unfinished` |
| RECOVER | `recover s1` | `Library.recover_session` |
| DELETE | `delete s1`(일반, `deletion=False`) | `Library.delete_session`(앞선 `ConsentStore.revoke_session`은 그대로 실행됨) |

**ID.**
- `GSP03B-CR-01`~`05`(CLI 설정·없음·빈 값, GUI 설정·없음)
- `GSP03B-CE-<명령 ID>-<예외>`. 예외는 `VALUE`·`RUNTIME`·`OS`·`SQLITE`·`KEY`다.
- `GSP03B-CE-KBI`
- `GSP03B-RE-01`~`06`(CLI 두 대상, GUI 두 번, 같은 대상, UNC, junction 조상, 빈 기존 디렉터리)

### b.2 기대(손 oracle)

**CR.**

| ID | 환경 | 기대 |
| --- | --- | --- |
| CR-01 | `LOCALAPPDATA=<tmp>\LAD` | `cli._default_root() == Path(<tmp>\LAD\Recoryn)`. `_parser().parse_args(["list"]).root`도 같다 |
| CR-02 | `LOCALAPPDATA` 없음, `USERPROFILE`=`HOME`=`<tmp>\home` | `<tmp>\home\.local\share\recoryn`. parser 기본값도 같다 |
| CR-03 | `LOCALAPPDATA=""`, 홈은 CR-02와 같음 | CR-02와 같다 |
| CR-04 | GUI, `LOCALAPPDATA=<tmp>\LAD` | `Library` spy가 받은 경로 = `<tmp>\LAD\Recoryn`, `defer_history=True` |
| CR-05 | GUI, `LOCALAPPDATA` 없음(conftest 값을 이 행에서 지움), 홈은 CR-02와 같음 | `<tmp>\home\Recoryn` |

- 모든 CR 행에서 기대 경로와 실제 홈 아래 `Recoryn`·`.local` 생성은 0이다.
- GUI 행은 spy가 sentinel 예외를 던져 창을 만들기 전에 멈춘다.

**CE(40행 손 표).**
- 종료 코드는 1이다.
- stdout은 JSON 한 줄이다.
- `message`는 `"Operation failed; media preserved"`다.
- `error`는 예외에 따라 정해진다.

  | 예외 | `error` |
  | --- | --- |
  | VALUE | `"ValueError"` |
  | RUNTIME | `"RuntimeError"` |
  | OS | `"OSError"` |
  | SQLITE | `"Error"`(`sqlite3.Error.__name__`) |
  | KEY | `"KeyError"` |

- 키 집합과 `code`는 명령에 따라 갈린다.
  - LISTU·FINALIZE·RECOVER: 키 `{"error","code","message"}`. `code`는 KEY면 `"NOT_FOUND"`, 그 밖은 `"STORAGE_ERROR"`다.
  - EXPORT·SIMULATE·INSPECT·LIST·DELETE: 키 `{"error","message"}`다.
- stdout·stderr에 canary·`Traceback`·root 절대 경로가 0이다.
- 주입 지점 호출 수는 1 이상이다.
- EXPORT 행은 `<tmp>/out` 생성 0이다.
- DELETE 행은 원본 미디어 불변이다. `security.sqlite` 생성은 현행 동작으로 기록만 하고 단언하지 않는다.

**CE-KBI.** `list`에서 `check_management_history`에 `KeyboardInterrupt(canary)`를 주입한다. stdout은 `{"error": "INTERRUPTED", "recovery_available": true}`, 종료는 130, canary는 0이다.

**RE.** fixture는 행마다 확정 세션 1개가 있는 Library 복제본이다(구현 계약에서 template 고정).

| ID | 기대 |
| --- | --- |
| RE-01 | **`export.json`을 뺀 모든 파일**의 (상대 경로 → sha256) 사상이 두 출력 폴더에서 같다(S2-4). `export.json`은 parse 뒤 비교하고, G-P10이 목록화할 비결정 키를 뺀다(HEAD에서는 뺄 키 0이라 parse 결과 전체가 같다). 원본 미디어(`audio.pcm`·`blocks.jsonl`) bytes가 불변이다. DB·`manifest.json`은 비교하지 않는다(r2 N-06). v1 파일명·schema 값은 단언하지 않는다 |
| RE-02 | `getExistingDirectory` → `<tmp>/exports`, `time.time_ns`를 두 손 값으로 주입한다. 폴더 `Recoryn-<sid12>-<t1>`·`Recoryn-<sid12>-<t2>`가 생기고 두 폴더의 사상(RE-01과 같은 정의)이 같다. 표시 문구는 단언하지 않는다(GS-P01c가 바꿀 수 있음) |
| RE-03 | 같은 대상 재export는 종료 1이고, 출력에 root·대상 경로·`Traceback`이 0이다. 첫 결과 사상은 불변이다(새로 더하는 것은 출력 canary뿐, F4) |
| RE-04 | `--output \\srv\share\out`. 종료 1, `error == "ValueError"`. I7 spy 호출 0, 폴더 생성 0 |
| RE-05 | junction 조상 아래 `out`. **junction 대상은 라이브러리 밖의 tmp 폴더다**(S3-6, 안이면 포함 검사가 가려 MB-07이 살아남는다). 종료 1, `error == "ValueError"`. junction 대상 아래 생성 0 |
| RE-06 | 미리 만든 빈 `<tmp>/empty`. 종료 1, `error == "FileExistsError"`. 디렉터리가 존재하고 비어 있다 |

### b.3 제외와 사유

- **삭제 계열 2명령**(`list --delete-pending`, `delete --retry-only`)의 잡히는 예외: 기존 32행이 4 fixture × 2 mode로 stdout canary와 닫힌 `code`를 본다. 일반 `delete`는 그 32행에 없어서 CE에 넣었다(정정 F3). 예외 종류 × stderr 축은 선택이다(§0). 집합 밖 예외는 c가 본다.
- **RE의 4 GiB 분할**: G-P10 범위다.
- **GUI 빈 `LOCALAPPDATA`**: 결함 인계(DEF-P03-1, 보류)다. 결함을 현행 고정하지 않는다.

### b.4 기존 시험 대응

- `tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-260`: 같은 대상 거부, 첫 결과·원본 불변, 라이브러리 내부 거부. RE-03은 출력 canary만 더한다.
- `tests/e2e/test_cli_finalize.py:108`, `:121-137`: 성공 출력의 root 미노출과 refusal 키 집합. CE는 예외 종류 축과 stderr를 더한다.
- `tests/ui/test_recovery_ui.py:549-576`: GUI 오디오 export 1회. RE-02는 반복과 동일성을 더한다.
- `tests/e2e/test_cli_pending_deletions.py:176-209`: 삭제 계열 32행. CE와 겹치지 않는다.

### b.5 변이(필수 5, 실행 0, 대상은 HEAD `cli.py`)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MB-01 | `_default_root`가 빈 `LOCALAPPDATA`를 설정으로 취급 | CR-03 |
| MB-02 | 잡히는 예외 payload에 `str(error)` 포함 | CE 40행(canary) |
| MB-04 | `_output_directory`의 `exist_ok=True` | RE-06(RE-03은 첫 WAV `open("xb")`가 막아 생존한다) |
| MB-05 | `_output_directory`의 UNC 검사 제거 | RE-04(I7 spy가 무네트워크로 죽인다) |
| MB-07 | `_output_directory`의 링크 검사 제거 | RE-05(junction 대상이 라이브러리 밖) |

**선택.**

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MB-08 | finalize·recover·`list --unfinished`의 `code` 키 제거 | CE-LISTU·FINALIZE·RECOVER 15행 |
| MB-09 | `KeyboardInterrupt` payload 변경 | CE-KBI |

## 단위 GS-P03c — CLI catch-all

### c.1 가족과 분모

| 가족 | 분할·산식 | 층·파일 | Ω=F / E |
| --- | --- | --- | --- |
| CE-TYPE 집합 밖 예외 | 명령 10(b.1의 8 + 아래 삭제 계열 2) × `TypeError(canary)` 1 | e2e in-process, `tests/e2e/test_gsp03c_cli_catch_all.py` | **10 / 0** |

**삭제 계열 2명령의 주입 지점**(S2-6). 나머지 8명령은 b.1과 같다.

| 명령 ID | argv(`--root <tmp>` 뒤) | 주입 지점 |
| --- | --- | --- |
| LISTD | `list --delete-pending` | `Library.pending_deletions`(`cli.py:418`) |
| RETRY | `delete s1 --retry-only` | `Library.deletion_generation`(`_retry_deletion` 첫 호출, `cli.py:142`) |

**ID.** `GSP03C-CE-<명령 ID>-TYPE`(명령 ID는 EXPORT·SIMULATE·INSPECT·LIST·LISTU·FINALIZE·RECOVER·DELETE·LISTD·RETRY).

### c.2 기대(손 oracle)

- 종료 코드는 1이다.
- stdout은 JSON 한 줄이다. `error`는 `"INTERNAL_ERROR"`, `message`는 `"Operation failed; media preserved"`다.
- 키 집합과 `code`(GD-P03-10a A):
  - LISTU·FINALIZE·RECOVER: `{"error","code","message"}`, `code == "STORAGE_ERROR"`(`_error_code` 분기)
  - LISTD·RETRY: `{"error","code","message"}`, `code == "STORAGE_ERROR"`(`_deletion_error_code` 분기. canary args는 닫힌 집합에도 identifier 문구에도 맞지 않는다)
  - 그 밖: `{"error","message"}`
- stdout·stderr에 canary·`Traceback`·root 절대 경로가 0이다.
- **BASE(ddbb909)에서는 10행 모두 FAIL해야 한다**(TypeError가 `main` 밖으로 나감). 후보에서는 PASS다.
- 단위 b의 CE 41행은 c 후보에서도 PASS해야 한다(회귀, b → c 순서 S3-10).

### c.3 제외와 사유

- `gui` 분기: GD-P03-10b A로 제외한다(OBS-P03-5).
- `BaseException` 하위 중 `KeyboardInterrupt`·`SystemExit`: `Exception` 밖이라 동작이 그대로다. KBI는 b의 CE-KBI가 회귀다.
- 예외 종류 축 확장(`wave.Error` 등): 처리 경로가 `TypeError`와 같은 `except Exception` 한 곳이므로 대표 1종으로 둔다.

### c.4 변이(필수 3)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MB-03 | 최상위 catch-all 제거 | CE-TYPE 10행 |
| MB-06 | INTERNAL_ERROR payload에 예외 문자열 포함 | CE-TYPE 10행(canary) |
| MB-11 | **삭제 계열 catch-all에서 `code` 키 누락**(S2-N1로 좁힘) | CE-LISTD·RETRY-TYPE 2행(S2-6) |

**등가(정적 검토, S2-N1).** 삭제 계열에 `_error_code`를 쓰거나 finalize 계열에 `_deletion_error_code`를 쓰는 함수 바꿔치기는 c의 `TypeError(canary)` 입력 아래에서 두 함수 모두 `STORAGE_ERROR`라 등가다(`cli.py:108-117`, `:130-137`). 비작성자 검토에서 코드로 확인한다(계약 C-C2 관측 조건).

선택: MB-10 `code` 키를 집합 밖 예외 전부에서 빼기 → CE-LISTU·FINALIZE·RECOVER·LISTD·RETRY-TYPE 5행.

## 2. 시간 예산과 실행 방식

- **GS-P03a.**
  - unit 31행(TP 20, TL 2, TA 9)은 1초 단위로 끝난다.
  - UI 28행(TF 15, TR 5, TU 2, TD 1, TW 3, TV 2)은 모듈 60초 이하가 목표다. TW 3행은 MainWindow와 실제 `DesktopAI`가 필요하므로, 같은 UI 모듈 안에 별도 fixture를 둔다(파일 집합은 계약 §4.1 그대로). 구현 때 잰다.
- **GS-P03b.**
  - CE 41행은 in-process이고 빈 Library라 빠르다.
  - RE 5행(CLI)은 확정 세션 template를 복제한다.
  - UI 3행(CR GUI 2, RE-02)은 별도 모듈이다.
  - 각 모듈 60초 이하가 목표다.
- **GS-P03c.** 10행 in-process로, 수 초다.
- **변이 묶음은 HEAVY다.** 단위마다 root 승인 1건씩 돌린다.
