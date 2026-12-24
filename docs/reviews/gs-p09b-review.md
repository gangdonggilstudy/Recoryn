# GS-P09b 본문 선택 필드·상속·JSON 내보내기 projection·job_progress 검토

GS-P09는 전사·요약 revision의 출처와 신선도를 다루고, 판정 r1(D-7)이 a(신선도·포인터·event_log·UI, 본문 변경 0)와 b로 나눴다. a는 `7795855`로 이 commit의 부모 사슬에 있다. 이 단위(b)는 새 revision 본문에 선택 필드를 쓰고, 편집과 화자 분리가 그 필드를 이어받게 하며, JSON 내보내기를 11 key allowlist projection으로 바꾸고, `AIService.job_progress`를 더한다. `content/store.py`는 새 전사 revision 본문 최상위에 선택 필드 `producer`, `language`, `language_detected`, `confidence_availability`, `segment_sources`, `edited_segment_id`를 쓴다. job이 게시한 요약 revision에는 `producer`만 쓴다. `create_transcript`·`create_summary`는 새 필드를 쓰지 않는다. store가 값마다 규칙을 확인하고, 규칙 밖이면 그 필드만 빠진다. 게시는 성공하고, 게시에 새 거부는 없다. `producer.provider_id`는 Job 종류별 literal이고(전사·실시간 전사 `faster_whisper`·`openai`·`gemini`, 화자 분리 `sherpa_onnx`, 요약 `ollama`·`openai`·`anthropic`·`gemini`), 그 밖이면 `producer` 전체가 없다. `model_label`은 `[A-Za-z0-9._:/-]{1,128}` 안이면서 다음에 하나도 걸리지 않을 때만 남는다: `://`·`:/` 포함, `/` 시작, 드라이브 문자와 콜론으로 시작, `/`로 나눈 조각의 `..`, `sk-`·`AIza` 시작. 로컬 STT 라벨은 64 소문자 hex `model_identity`의 앞 12자이고, 화자 분리 라벨은 같은 submit snapshot `artifact_digest`의 앞 12자다. 폴더 이름은 쓰지 않는다. `edit_segment`는 언어 사실을 유지하고, 편집한 segment의 출처만 빼고, `edited_segment_id`를 쓰며, producer는 쓰지 않는다. 화자 분리는 원 revision의 다섯 필드를 복사하고 자기 producer를 쓴다. 실시간 이어받기는 base 출처를 잇고, 감지 언어를 base 값과 합쳐 센다. `export_transcript(…, "json")`는 `transcript()` 결과에서 11 key만 남긴다. 그래서 새 필드와 모르는 key는 사용자 파일로 나가지 않고, srt·vtt·txt는 그대로다. 새 `ContentStore.job_record`는 열린 읽기 연결에서 `attempts` 또는 `job_checkpoints` 연결을 SELECT만 한다. JobStore 잠금을 잡지 않고 DDL을 더하지 않으며, SQLite 오류(no such table 제외)는 닫힌 `JOB_ORIGIN_UNAVAILABLE`이다. `AIService.job_progress`는 RUNNING·CANCEL_REQUESTED job의 메모리 사건(`live`), 전사·요약 job의 저장 coverage(`checkpoint`), 그 밖(`none`, 화자 분리 포함) 순서로 진행량을 낸다. `app/ai.py`는 전사 실행이 받은 DTO로 필드를 만들어 부분·실패 draft·최종 게시에 넘긴다(str이 아닌 DTO 값은 그 필드만 뺀다). 요약 게시에는 producer를 넘긴다. `ui/ai_bridge.py`는 화자 분리 게시에 producer와 복사 필드를 넘긴다. `tests/unit/test_gsp09a_read_model.py`는 A-7(판정 r5)대로 E-06·J0-05의 '옛 편집 행' fixture를 손으로 넣는 raw INSERT(`old_edit_row`)로 바꾼다. 또 실제 `edit_segment` 결과가 `user`로 분류된다는 하위 단언과 `content_events` 1행 단언을 더한다(A-12, 49행 그대로). `jobs/__init__.py`, `ui/content.py`, DDL, 녹음 경로는 바뀌지 않는다. 더한 제품 줄에 네트워크·subprocess·파일 쓰기는 없다.

이 문서는 root가 저장한 비작성자 검토 사본 세 개를 바이트 그대로 싣는다(세 사본 모두 LF). 저장할 때 root가 일부 표와 서술을 요지로 줄였고(각 사본의 'root 저장 메모'), 판정과 지적은 반환 본문 그대로다. 저장 뒤에는 고치지 않았다.

- 계약: rcy-claude-pb가 GS-P09 계약 r1~r4를 썼다. 판정 r4(`d6b46629`)가 계약 r4를 구조 기준으로 받았다.
- 경우의 수 봉인: rcy-claude-pb가 코드보다 먼저 `build/gs-p09b/case-space.md`를 봉인했다(`95e2829b…`, 2026-12-23T22:33:41Z, 후보 0파일). 봉인은 50행(BASE FAIL 39 / PASS 11), 변이 18, 봉인 결정 SD-1~8이다. 구현 중 결정은 추록 A-1~A-14(`impl/r3/seal-addenda.md`)에 있다.
- 구현 작성자는 rcy-claude-p9다(root 배정 r163, r1b r167, r2 r169, r3 r178). 새 시험 3파일은 작성자가 띄운 하위 에이전트 셋이 나눠 썼고, 작성자가 합쳐 다시 돌렸다(r1 보고 §2).
- 판정 r5(`f2aaf5a1`): A-7로 GS-P09a 시험 E-06·J0-05의 fixture를 raw INSERT 옛 편집 행으로 바꾸고, 그 시험 파일을 GS-P09b 파일 집합에 넣었다. GS-P09a는 바꾸지 않고 공개한다. SD-3·SD-6은 봉인대로 확인하되 비작성자 검토에 맡겼고, A-8을 받았다. HEAVY는 변이만 돌리고, 회귀 단계는 정확 tree CI gate가 대신한다.
- 구현 검토 R1(root가 띄운 하위 검토자, r1 대상): CHANGES_REQUESTED S2 1 / S3 5다. S2-1은 SD-3 규칙이 Windows 드라이브 문자 절대 경로(`C:/Users/<이름>/…`)를 `model_label`로 통과시킨 문제다(PI-3). 비작성자 재현은 새 50행 50 passed였다. 검토자는 작성자의 BASE junit(39 FAIL / 11 PASS)을 행 단위로 다시 세어 봉인 §5와 같음을 확인했다.
- 판정 r6(`1aff72e1`): S2-1은 드라이브 문자와 콜론 시작·`..` 조각 제외(A-9, r5 SD-3 문장 대체), S3-5는 `sk-`·`AIza` 접두 제외, S3-1은 `live`를 RUNNING·CANCEL_REQUESTED로 좁힘(A-10), S3-2는 DTO 값의 str 거름(A-11)이다. S3-3은 사례 문서·추록 갱신, S3-4는 GS-P09a 변이 ME-1·MJ-3 재실행과 '실제 편집은 user' 하위 단언(A-12)이다.
- 구현 재검토 R2(같은 검토자, r2 대상): ACCEPTABLE S3 2다. S3-A는 `file:/home/u/m`·`models/C:/Users/u`가 통과한다는 것이고, S3-B는 A-11의 model 거름과 섞인 경우가 고정되지 않았다는 것이다. 비작성자 재현은 99 passed다.
- 판정 r7(`a72c01aa`): S3-A는 `":/" not in label`(A-13), S3-B는 R-09의 섞인 경우 하위 단언과 변이 MR-12b(A-14)다. 영향받는 변이만 r3 bytes에서 다시 돌린다.
- 가벼운 재확인 R3(같은 검토자, r3 대상): ACCEPTABLE S3 0이다. 비작성자 재현은 99 passed이고, r2 HEAVY 15개 실행 기록을 따로 셌다.
- 판정 r8(`4c2275a8`): r3을 받았다. U2와 GS-P09a가 들어간 뒤 GS-P09a 공개 commit 위로 재정렬하고, 정확 tree CI gate(회귀 단계)와 공개 문서 검토를 거쳐 공개한다.
- 세 원문 머리의 'root 저장 메모' 줄은 하네스가 하위 검토자의 .md 쓰기를 막아, root가 반환 본문을 저장하며 붙인 것이다. 메모대로 판정·지적은 반환 본문 그대로이고, 일부 표와 서술은 요지만 옮겼다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(봉인 임시 BASE: `git archive 813f35b` + `44fa342..2237acb` 25파일의 `2237acb` 판 + GS-P09a 후보 6파일): r3 후보 99행(새 50 + GS-P09a 49)은 LF·CRLF 99/99다. BASE는 40 실패 / 59 통과다. 새 50은 39/11이고, GS-P09a에서는 A-12 하위 단언이 든 E-06만 실패한다. 변이 22개(봉인 18 + MS-2·MJ-6·MR-12·MR-12b)는 모두 지정 행에서 죽었다. MQ-1~3은 r1 bytes, HEAVY 15개(L35 두 묶음, `impl/r2/heavy/report.md`)와 MJ-6은 r2 bytes, MS-2·MR-12·MR-12b는 r3 bytes에서 돌렸다. R3 검토자는 r3 변경이 그 15개 변이가 바꾸는 줄에 닿지 않는다고 확인했다. ruff·format·mypy(103 source files)는 통과다.
- 회귀: 봉인 §8 회귀 묶음은 판정 r5대로 정확 tree CI gate가 대신한다. 로컬 전체 suite·coverage는 돌리지 않았다(L35). 남은 게이트는 이 commit의 CI다.
- 재정렬(판정 r8): 바꾸는 다섯 파일의 부모 bytes는 봉인 BASE의 그 파일과 같다. `content/store.py` `5dc4817d76`, 사례 문서 `0aff7b8817`, GS-P09a 시험 `a0061fab4a`은 GS-P09a 후보와 같고 `7795855`에 있다. `app/ai.py` `60f7719462`와 `ui/ai_bridge.py` `db4aead800`는 `2237acb`와 같다. 이 단위가 바꾸지 않는 `jobs/__init__.py`(store가 `_origin_rows`를 부른다)와 `ui/content.py`도 GS-P09a 후보와 같다. 새 3파일은 부모에 없다. 그래서 후보 8파일은 고치지 않고 부모 위에 얹힌다. 사례 문서는 부모 bytes 뒤에 GS-P09b 절만 덧붙인 것이다. 다만 부모 tree의 다른 경로에는 봉인 BASE 뒤의 공개(U2 `d11b5ae`의 R25 gate 뒤 변경, STG `ebed3fb`, G17 `ef31494`, CI-TIMING-04-FIX `0c79d80`)가 있다. 그래서 정확 tree 실행은 이 commit의 CI가 처음이다.
- 개인정보·외부 전송: `producer`의 `model_label`에는 URL 모양(`://`, `:/`), 절대 경로 모양(`/`·`//`로 시작, 드라이브 문자와 콜론으로 시작), `..` 조각, 알려진 키 접두(`sk-`, `AIza`로 시작), 백슬래시·공백이 들어가지 않고, `provider_id`는 literal뿐이다. 일반 불투명 토큰(예: 32 hex)은 model 이름과 구별할 수 없어 막지 못한다(R2 잔여). 키 모양 방어는 알려진 접두까지다. JSON 내보내기는 11 key allowlist라 새 필드는 사용자 파일로 나가지 않는다. 더한 코드에 네트워크·로그·print는 없다.
- 크기: `segment_sources`는 segment마다 약 130 B를 더한다. 그래서 16 MiB 상한 근처의 아주 긴 세션은 기존 거부 `CONTENT_REVISION_TOO_LARGE`에 닿을 수 있다(R1의 추론, 행 S-01과 변이 MS-1이 고정). 필드를 빼서 상한을 맞추지 않는다.
- 미검증: 실제 GUI 표시, 화면 낭독기, Windows 실장비, 실제 원격 제공업체·모델·음성(손 대역).

- 구현 검토 R1(root 하위 검토자, r1 대상, CHANGES_REQUESTED S2 1·S3 5): `build/gs-p09b/impl/review-root-r1/report.md` SHA256 `a8995ce21eb636a62bfed84cf4097c43708de4b3590554a3417416743bd19cdb`.
- 구현 재검토 R2(같은 검토자, r2 대상, ACCEPTABLE S3 2): `build/gs-p09b/impl/review-root-r2/report.md` SHA256 `daeb8ceabaedfefdfaa36a32a79040e9f700b8138dfea971956d6ad25fac0481`.
- 가벼운 재확인 R3(같은 검토자, r3 대상, ACCEPTABLE S3 0): `build/gs-p09b/impl/review-root-r3/report.md` SHA256 `47a832bd9182f8180418a85a08705a0bf164a4f77de19d2ae470cf73c946babf`.
- 작성자 증거와 판정: `build/gs-p09b/impl/report.md` `57d60533514ea6aaa47395b128f40819c51594ba85fc01ffef5ed7c85f5f28c6`, `build/gs-p09b/impl/r1b/report.md` `4b9fe0a47d140a1f2dbbdec219c6b4c25b320f6a11856126f97af2d9400c740d`, `build/gs-p09b/impl/r2/report.md` `2d53c4c80d949e45ce25dc18a21dc129d09204f872d310a3d0c5d2d8cb056dca`, `build/gs-p09b/impl/r3/report.md` `13b523b99ed03ec297469368cfed63a1a5044aee9499967e2131b73933567bcc`, `build/gs-p09b/impl/r3/seal-addenda.md` `d2d9f9b312a7e4d1cb85d7650b0c87903360f476b8603a731b7225b4e2cd7f7a`, `build/gs-p09b/impl/r3/r2-to-r3.diff` `ce6a484c9c32da7c833e7099cd6aab20d7379f87755e1f43628f902dac4432c4`, `build/gs-p09b/impl/r3/mutants/index.json` `767011d1f91f19dd7db1640803c7bbba0cfaa9f27bae67c75fc85773541e8790`, `build/gs-p09b/impl/r2/heavy/report.md` `a10d66b212f3ad512c1b75bc0295814610db142827c8ed6e3860e0237a35c7b0`, `build/gs-p09b/case-space.md` `95e2829b4f9ebc4a121585585b0ef2252483b20f5fb6334061a2999b50629422`, `build/gs-p09b/case-space-seal.txt` `85724636184015b9f650ac069ec985ffd7eb20d51cb86fc776c269c58a90037a`, `build/gs-p09-contract/r4/contract.md` `e56874095a12bd73258bc8a7ec3fff66e9b7e050189ca13e70ca43f368b8c394`, `build/gs-p09-contract/decisions-r1.json` `6169314e2eb4a7c63cdf93ebc909afd07df44c53d91e36ece86b23a9ac7ed014`, `build/gs-p09-contract/decisions-r4.json` `d6b46629b0d6fb9a8c0d9f78a8028da4bcd8d0b1bcc04e76825516513358918d`, `build/gs-p09-contract/decisions-r5.json` `f2aaf5a17004a653fa7262b29f6feddd01202891663e8ea3691f2980b9934cd7`, `build/gs-p09-contract/decisions-r6.json` `1aff72e175d828df7a12e54ca88bc81eaf9b16117a43b7a65cf748f9f173d383`, `build/gs-p09-contract/decisions-r7.json` `a72c01aa01b9843011aac181dc8f21b9d7c2c304aa7e9f137194c6a7ad7cf54b`, `build/gs-p09-contract/decisions-r8.json` `4c2275a8af6b1180fd169bd5f851afa2d95a2a3380e558ac5ee3134af3abaeb6`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/content/store.py `044d0071a226c6be7676bebdf6fddd2a0612fa4f8c942c6d1bc6e60fe45234f8`
  - src/recoryn/app/ai.py `71b23731f1018118963c8c73a84db96ef2534d91f15745fdc5435b4e2c9ceae0`
  - src/recoryn/ui/ai_bridge.py `f2400ad02cc30fd18430ebed045ddd4aa848099b5367666be5ad27409aed0b35`
  - docs/testing/gs-p09a-read-model-cases.md `63b048938038eb45083d32cda4e2e5fdc9b6cac108c58a063765fe3d7236b846`
  - tests/unit/test_gsp09a_read_model.py `8ddc847d90287460e0cc5c4ae15a16451300bb5def09311b1296537742e04255`
  - tests/integration/test_gsp09b_body_fields.py `279bc0df24c43d64c5bae10880805ebb4a4a30109d9dd1329d83a274d99787f7`
  - tests/integration/test_gsp09b_inheritance.py `6ea98c9e30a26ac003483b9ac5a20c5eec2c044bffa1e553ae57425660d244b5`
  - tests/integration/test_gsp09b_export.py `db0974784ec1805b80c652e4d9a49cdc0839b5690a6cb1f7805f4430afe83368`

## 구현 검토 R1(root 하위 검토자, r1 대상, CHANGES_REQUESTED S2 1·S3 5) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 5. S2 하나는 SD-3 규칙이 Windows 드라이브 문자 절대 경로(`C:/Users/<이름>/…`)를 `model_label`로 통과시키는 문제다(PI-3). 고칠 범위는 작다. 그 밖의 우선순위 (1)~(7)은 통과다. 새 50행은 비작성자가 다시 돌려 50 passed였고, BASE 39/11은 봉인 §5와 행 단위로 같다. MQ-1~3은 지정 행의 projection 단언에서 죽었다.

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 지적·판정 확인은 반환 본문 그대로이고, §3 우선순위별 확인의 세부 서술은 요지만 옮겼다. root 판정은 `build/gs-p09-contract/decisions-r6.json`이다.

# GS-P09b 구현 검토 r1(root 하위 에이전트, 비작성자)

- **역할:** root rcy-claude04의 비작성자 구현 검토자다. 구현은 rcy-claude-p9, 계약·봉인은 rcy-claude-pb다. 같은 모델 사이의 검토이며(D06), 인간 전문가 검토나 Windows 실장비 검증을 대신하지 않는다. 이 문서는 최종 승인이 아니다.
- **쓰기:** 저장소 수정 0, Git 쓰기 0, herdr 0, 네트워크 0, 자동 메모리 0. scratch 재현 tree와 스크립트는 실행 뒤 지웠다.

## 0. 입력과 해시 확인

| 입력 | 확인 |
| --- | --- |
| 봉인 `build/gs-p09b/case-space.md` | sha256 `95e2829b4f9ebc4a…`. `case-space-seal.txt`(2026-12-23T22:33:41Z)와 같다 |
| 작성자 보고 `impl/report.md` | `57d60533514ea6aa…`, REVIEW_READY(가벼운 게이트) |
| `impl/candidate.diff` | `68a63dd9a3d73f93…` |
| 후보 7파일 | 보고서 §1의 LF sha256 7개와 모두 같다. 7파일 모두 bytes에 `\r` 0 |
| 계약·판정 | 계약 r4 §2.2~2.7·§3·§4.2, cases-plan r4, `decisions-r3`·`r4`, GS-P09a 봉인 §8, `decisions-r5.json`(2026-12-24T00:12:53Z) |

## 1. 지적

### S2-1 SD-3가 드라이브 문자 절대 경로를 막지 못한다(PI-3)

- **자리:** `candidate/src/recoryn/content/store.py:81-100` `_producer`. 규칙은 `[A-Za-z0-9._:/-]{1,128}`, `"://" not in label`, `not label.startswith("/")`다.
- **관찰(정규식만 떼어 확인, 제품 import 없음):**

  | 값 | 결과 |
  | --- | --- |
  | `C:/Users/gangd/models/whisper` | 통과 |
  | `D:/models/x.gguf` | 통과 |
  | `../secret/x` | 통과 |
  | `host.example:8443/v1` | 통과 |
  | `https://host/m`, `/home/u/m`, `//srv/share/m`, `C:\Users` | 제외 |
  | `library/qwen2.5:7b` | 통과(R-03이 요구) |

- **도달 경로:** 원격 STT와 요약의 `model_label`은 DTO `model`, 곧 `ProviderConfig.model`이다. 이 값은 `checked_text`만 거친다(`providers/contracts.py:106`). openai·anthropic은 https 사용자 endpoint를 허용하고(`providers/_common.py:303-333`), gemini도 endpoint를 직접 주면 model 정규식을 거치지 않는다(`transcription/adapters.py:36-40`). ollama 요약은 `name:tag` 정규식(`models/ollama.py:30`)이 `/`를 막아 닿지 않는다. 따라서 OpenAI 호환 서버가 경로 모양 model ID를 받으면 사용자 이름이 든 Windows 경로가 SQLite 본문 `producer.model_label`에 저장된다.
- **영향:** 내보내기는 11 key allowlist라 사용자 파일로는 나가지 않는다. 그래도 PI-3("새 필드에 비밀·경로 0")에 어긋나고, `decisions-r5` SD-3의 "no URL or absolute path reaches stored fields"도 주 플랫폼에서 성립하지 않는다.
- **발생 가능성:** 낮다(사용자 endpoint, 경로 모양 model 이름, 제공업체 성공 응답이 모두 필요).
- **권고:** `_producer`에 드라이브 문자 모양 제외를 더한다(예: `re.match(r"[A-Za-z]:/", label)`; 슬래시 없는 drive-relative `C:models`와 `..` 조각의 제외 여부는 root가 정함). 추록으로 S-03 (b)에 `"C:/Users/u/m"` 하위 단언을 더하고(행 수 불변), 사례 문서의 SD-3 문구를 맞추며, 봉인 §2.1은 유지하고 추록 A-9로 확장을 적는다.

### S3-1 `job_progress`가 오래된 메모리 사건을 실행 중이 아닌 job에도 `live`로 낸다

- **자리:** `app/ai.py:48`(`_TERMINAL` = SUCCEEDED·FAILED·CANCELLED), `:328`, `:308-310`.
- **관찰:** `_observe`가 넣은 사건은 지워지지 않는다. `BLOCKED`, `BACKOFF`, 재시도 대기 `QUEUED`, 새 attempt가 사건을 내기 전 `RUNNING`의 job은 이전 attempt의 마지막 사건을 `"live"`로 보고한다.
- **판단:** 봉인 §2.6 순서 1("terminal이 아님")의 문자 그대로이고 계약은 같은 순간의 일관성을 주장하지 않는다. 결함이 아니라 관찰이다. 지금 `job_progress`를 부르는 제품 코드는 없다.
- **권고:** UI가 소비하기 전에 정한다: `live`를 RUNNING·CANCEL_REQUESTED로 좁히거나, attempt가 끝날 때 사건을 지우거나, 지금 동작을 사례 문서에 명시한다.

### S3-2 producer 계산이 비정상 DTO에서 게시를 실패시킬 수 있다

- **자리:** `app/ai.py:561`, `:570`(`{item.provider_id …}`, `{item.model …}` 집합 생성).
- **관찰:** `STTResult`에는 `__post_init__` 검증이 없어 hash할 수 없는 값이 오면 `fields()`가 `TypeError`를 내고, 그 예외가 부분·실패 draft·최종 게시를 모두 막는다. "규칙 밖이면 필드만 생략" 원칙과 맞지 않는다. 실제 어댑터 3곳은 늘 str을 낸다.
- **권고:** 집합에 넣기 전에 `isinstance(…, str)`로 거르고, str이 아닌 값은 그 필드를 없앤 것으로 다룬다.

### S3-3 사례 문서와 추록이 `decisions-r5`보다 앞선 상태다

- 사례 문서 GS-P09b 절의 "SD-6이다. SD-3과 함께 root 확인 전이다."와 A-7 "그 시험 파일은 이 단위의 파일 집합 밖이다."가 r5와 맞지 않는다. 추록 A-5·A-7에도 r5 결과를 적는다. 공개 전에 고친다.

### S3-4 A-7 fixture 변경에 따라오는 확인 둘

1. 두 행을 raw INSERT 옛 편집 행으로 바꾼 뒤 GS-P09a 변이 ME-1(E-06)과 MJ-3(J0-05)이 그대로 죽는지 다시 본다. J0-05는 "jobs 표는 있고 `job_checkpoints` 표 없음" 전제이므로 raw INSERT가 그 표를 만들지 않는지, `content_events` 행도 함께 넣어 `event_log`에 보이는지 확인한다.
2. fixture가 바뀌면 "실제 `edit_segment` 결과가 GS-P09a 분류에서 `user`가 된다"는 a·b 결합 단언이 없어진다. 추록으로 R-07이나 바뀐 E-06에 하위 단언 하나를 둔다.

### S3-5 비밀 모양 문자열이 `model_label` 규칙을 통과한다(잔여 위험)

- `sk-ant-api03-…`처럼 128자 이하의 키 모양 문자열은 통과한다. `model` 인자를 무시하는 사용자 https endpoint에서 사용자가 키를 model 칸에 잘못 넣으면 SQLite 본문에 남을 수 있다(AGENTS.md는 비밀을 SQLite에 두지 않는다고 정함).
- **권고:** 알려진 접두(`sk-`, `AIza` 등) 제외를 S2-1과 함께 할지 root가 정한다.

## 2. root 판정 확인

| ID | 판정 | 근거 |
| --- | --- | --- |
| A-7 | **맞다** | 계약 §2.2 규칙 3에 따라 b 이후의 실제 편집은 `edited_segment_id`가 있어 `user`가 된다. fixture를 raw INSERT로 바꾸는 것이 GS-P09a 봉인 E-06 의미를 지킨다. 후보에는 아직 그 변경이 없다(공개 전 열린 게이트, 후속 S3-4) |
| A-8 | **맞다** | `LANGUAGE_UNSUPPORTED`는 CAPABILITY 그룹이고 `BLOCK_REASONS`에 든다. S-05는 job `BLOCKED`/`CAPABILITY`, attempt `FAILED`, 제공업체 호출 0, revision 0을 단언하고 BASE에서 PASS다 |
| SD-3 | **방향은 맞고 계약 §2와도 맞는다. 다만 불충분하다** | 계약 §2.4의 허용 집합을 좁히기만 하고 R-03의 `library/qwen2.5:7b`를 지킨다. 그러나 드라이브 문자 경로에서 PI-3과 r5 근거 문장이 성립하지 않는다(S2-1) |
| SD-6 | **맞다(S3-1 관찰 하나)** | 계약 §2.3은 세 출처 값과 일관성 비주장만 정한다. 최종 결과는 저장 coverage라 `checkpoint`만 맞고, 화자 분리 `none`은 PI-2에 맞는다. 읽기 실패는 J-06의 닫힌 `JOB_ORIGIN_UNAVAILABLE`로 지켜진다 |

- 참고: `job_progress`의 첫 `self.jobs.get(job_id)`가 SQLite 오류를 내면 JobStore 쪽 오류가 그대로 올라간다(삼키지 않음). 오류 이름 차이만 사례 문서에 적으면 된다.

## 3. 우선순위별 확인(요지)

1. 개인정보·네트워크: 통과(S2-1·S3-5 제외). 추가된 줄에 네트워크·로그·print 0, JSON 내보내기는 `_EXPORT_KEYS` 11개 allowlist, 로컬 라벨은 64 소문자 hex `model_identity` 앞 12자, `STTResult.model`(폴더 이름)은 읽지 않음(R-05 canary).
2. 녹음 경로 무관, 실패 격리: 통과(S3-2 제외). 바뀐 파일은 store·ai·ai_bridge뿐. `segment_sources`는 segment마다 약 130 B를 더해 16 MiB 상한 근처 아주 긴 세션에서는 `CONTENT_REVISION_TOO_LARGE`가 될 수 있다[추론](계약 결정, S-01·MS-1이 고정).
3. 상속: 통과(`edit_segment` 언어 유지·편집 segment 출처만 뺌·producer 미기록, 화자 분리 다섯 필드 복사·producer 미복사).
4. JSON projection: 통과(11 key 부분집합, `_encode` sort_keys, Q-05 옛 본문 바이트 동일, Q-09 모르는 key 제외).
5. oracle·행·BASE: 통과. BASE junit 행 단위 재집계 R 15 FAIL, H 10 FAIL, Q 2 FAIL / 8 PASS, J 6 FAIL, S 4 FAIL / 1 PASS(S-05), C 2 FAIL / 2 PASS(봉인 §5와 같음). 작은 차이: R-06에 `_assert_no_secret` 호출이 없으나 producer 전체를 손 dict와 비교해 더 강하게 덮임; export 시험 완료 대기 `time.sleep(0.005)`는 순서 결정에 쓰지 않음.
6. 변이 MQ-1~3: 통과(지정 행 모두 포함). 나머지 15개 변이 파일은 의도한 한 줄 변경이고 실행은 HEAVY 대기.
7. 잠금: 통과. `job_record`는 `_connection_read()` 안에서 SELECT 하나와 `_load`만 하고 JobStore 잠금을 잡지 않는다. 새 잠금 간선 없음.

## 4. 비작성자 재현

- 자원 RAM 10.4 GB, commit 4.9 GB. 비작성자 스크립트로 tree를 직접 만들었다(`git archive 813f35b` + `44fa342..2237acb` 25파일 + GS-P09a 후보 6파일 + 후보 7파일 = 547파일, blob·sha256 확인).
- `.venv/Scripts/python.exe -I` 한 프로세스, `recoryn.__file__`·`recoryn.content.store.__file__` 출처 단언, `-W error::ResourceWarning`, 새 3모듈: **50 passed in 25.34s**.

## 5. 열린 게이트와 미검증

- A-7 fixture 변경(후보에 아직 없음, smoke4의 GS-P09a 49/49 재확인 필요), HEAVY 변이 15개와 회귀 단계(정확 tree CI gate), U2·GS-P09a 공개 뒤 재정렬.
- 미검증: 실제 GUI·화면 낭독기·Windows 실장비·실제 원격·모델·음성, lint·mypy 재실행, 추록 A-1~A-6 시각은 파일 내용으로만 확인.

## 구현 재검토 R2(같은 검토자, r2 대상, ACCEPTABLE S3 2) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2. r1 지적 여섯 건이 `decisions-r6`대로 정확히 닫혔고, 판정 밖 변경은 없다. 새로 연 S3 둘은 공개를 막지 않는다.

> root 저장 메모: 하위 재검토자의 .md 쓰기가 막혀 root가 반환 본문을 저장했다. 판정·지적·권고는 반환 본문 그대로이고 일부 표와 서술은 요지만 옮겼다. root 판정은 `build/gs-p09-contract/decisions-r7.json`이다.

# GS-P09b 구현 재검토 r2(root 하위 에이전트, 비작성자, r1과 같은 검토자)

- **역할:** 비작성자 검토다(D06). 최종 승인이 아니다. 저장소·Git·herdr·네트워크·자동 메모리 쓰기 0, scratch는 지웠다.

## 0. 입력

| 입력 | 확인 |
| --- | --- |
| r2 보고 | `build/gs-p09b/impl/r2/report.md` `2d53c4c80d949e45…` |
| r2 diff | `r2/candidate.diff` `c924ac92aa1b9856…` |
| r2 추록 | `r2/seal-addenda.md` `576505110cd90e13…` |
| 판정 | `decisions-r6.json`(2026-12-24T00:27:40Z) |
| 후보 8파일 | sha256이 보고서 §2와 같다. 모두 `\r` 0이다 |
| 추록 A-9~A-12 기록 시각 | 00:28:47Z(제품 파일 mtime보다 20초 앞, mtime 근거라 약한 확인) |
| r1b | 제품 store·ai는 r1과 bytes가 같다. r2는 r1 대비 store +7/−2, ai +13/−6. ai_bridge·inheritance·export 시험은 r1과 sha가 같다 |

## 1. 판정별 닫힘 확인

| r6 항목 | 제품 변경 | 시험 하위 단언 | 판정 |
| --- | --- | --- | --- |
| S2-1(A-9) | `_producer`에 `not re.match(r"[A-Za-z]:", label)`와 `".." not in label.split("/")`(`store.py:99-100`) | S-03 (b)에 `C:/Users/u/m`·`C:models`·`../secret/x`; 양성 대조 `library/qwen2.5:7b`는 `model_label`이 남는다 | **닫힘** |
| S3-5 | `not label.startswith(("sk-", "AIza"))` | S-03 (b)에 `sk-test-…`·`AIzaSy…` | **닫힘** |
| S3-1(A-10) | `_LIVE = {RUNNING, CANCEL_REQUESTED}`, `job.state in _LIVE`(`ai.py:48·328`) | J-03 (c): QUEUED job의 오래된 사건 → `source "none"` | **닫힘** |
| S3-2(A-11) | provider는 모두 str일 때만 집합, model은 str만 모아 모두 str이고 한 종류일 때만 label(`ai.py:561-579`) | R-09 (e) provider `["openai"]` → producer 없이 게시, (f) model `["whisper-remote-1"]` → `{"provider_id": "openai"}` | **닫힘**(S3-B 참고) |
| S3-3 | 사례 문서와 추록 A-5·A-7을 r5·r6에 맞춤 | — | **닫힘** |
| S3-4(A-12) | GS-P09a 시험에 `old_edit_row`(손 body, `content_revisions`·`content_events` 두 행 INSERT), E-06·J0-05 fixture 교체 | E-06: 실제 `edit_segment` 결과 `user`; J0-05: `job_checkpoints` 표 없음, `content_events` 1행; ME-1·MJ-3 재실행 | **닫힘** |

- 정규식 경계: 제외 `C:/…`, `c:/…`, `C:models`, `a/../b`, `x/..`, `sk-ant-…`; 유지 `qwen2.5:7b`, `gpt-4o-mini`, `models/gemini-2.0-flash`; `a:1`(한 글자 model + tag)은 제외(실패 쪽으로 닫힌 오탐, 판정 범위 안).
- 판정 밖 변경 없음(제품 diff는 위 두 곳과 docstring, ai_bridge 0).

## 2. 단언 약화·제거 여부

- 새 모듈: R-09 (e)(f), S-03 (b) 값 다섯과 양성 대조, J-03 (c) 추가뿐, 삭제된 단언 0. inheritance·export는 r1과 bytes가 같다.
- GS-P09a 시험: E-06·J0-05는 fixture 생성 한 줄만 `old_edit_row`로 바꾸고 기존 단언은 그대로, 하위 단언만 더했다(49행 수 그대로).

## 3. 실행 결과(로그를 직접 읽음)

- `all-base-lf`(40 failed / 59 passed): 새 50은 39 FAIL / 11 PASS로 r1 BASE와 행별 차이 0. GS-P09a는 `test_e06_old_edit_row` 하나만 `:480` `publication(e2, "transcript", "user")`에서 실패(의도대로, `:477` 옛 행 단언은 통과).
- `all-cand-lf` / `all-cand-crlf`: 99/99.
- 변이: MS-2(A-9 세 조건 삭제) → S-03 `:731`; MJ-6(non-terminal 복원) → J-03 (c) `:1090`; MR-12(provider 거름 `if True`) → R-09 (e) `:555`; ME-1 → E-06 `:477`·J0-05 `:662`; MJ-3 → J0-05 포함 18행. S-03의 값 다섯은 각각 한 조건만 막는 값이라 세 조건 하나하나에 민감하다.
- lint: ruff·format(4파일), mypy 103 통과(로그). 변이 목록 `r2/mutants/index.json` 21개.

## 4. 개인정보 규칙

- 막히는 것: URL(`://`), 절대 경로(`/`, `//`, 드라이브 문자), `..`, 알려진 키 접두(`sk-`, `AIza`), 백슬래시·공백. 로컬 라벨·화자 분리 라벨과 11 key 내보내기는 그대로다.

## 5. 열린 지적(S3 둘, 공개를 막지 않음)

### S3-A 홑 슬래시 URI와 중간 드라이브 경로가 남아 있다

- `file:/home/u/m`과 `models/C:/Users/u`가 규칙을 통과한다(정규식 확인). 발생 가능성은 매우 낮다.
- 권고: `":/" not in label` 한 조건을 더하면 둘 다 막힌다(`qwen2.5:7b`·`host:8443/v1`·`library/qwen2.5:7b`는 영향 없음). PI-3 범위로 보면 같이 고치는 쪽을 권한다.

### S3-B A-11의 model 거름과 "하나라도" 분기가 고정되지 않았다

- MR-12는 provider 거름만 지운다. model 거름 삭제를 보인 변이가 없고, str과 비str이 섞인 경우(두 clip 중 하나만 list)의 분기를 잡는 행이 없다.
- 권고: HEAVY 대기열에 MR-12b(model 거름 삭제)를 더하거나 R-09에 섞인 경우 하위 단언 하나를 둔다.

### 잔여(심각도 없음)

- 일반 불투명 토큰(예: 32 hex)은 model 이름과 구별할 수 없어 막지 못한다. BLOCKED·BACKOFF는 같은 조건식이 덮고 시험은 QUEUED 하나다.

## 6. 비작성자 재현

- RAM 11.5 GB, commit 6.5 GB. r1과 같은 방식의 547파일 tree, 후보 8파일 sha256 확인, `-W error::ResourceWarning`, 새 3모듈 + `tests/unit/test_gsp09a_read_model.py` 한 프로세스: **99 passed in 34.78s**.

## 7. 남은 게이트와 미검증

- HEAVY 변이 대기열(r2 목록 기준), U2·GS-P09a 공개 뒤 정확 tree CI gate·재정렬. lint·mypy 재실행 안 함(로그만). 실제 GUI·화면 낭독기·Windows 실장비·원격·모델·음성 미검증.

## 가벼운 재확인 R3(같은 검토자, r3 대상, ACCEPTABLE S3 0) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0. r2의 S3-A·S3-B가 `decisions-r7`대로 닫혔다. 판정 밖 변경, 약해진 단언, 새 지적이 모두 없다.

> root 저장 메모: 하위 재검토자의 .md 쓰기가 막혀 root가 반환 본문을 저장했다. 판정과 근거는 반환 본문 그대로이고 일부 서술은 요지만 옮겼다. root 판정은 `build/gs-p09-contract/decisions-r8.json`이다.

# GS-P09b r3 가벼운 재확인(root 하위 에이전트, 비작성자, r1·r2와 같은 검토자)

- **역할:** 비작성자 검토다(D06). 최종 승인이 아니다. 저장소·Git·herdr·네트워크·자동 메모리 쓰기 0, scratch는 지웠다.

## 0. 입력

| 입력 | 확인 |
| --- | --- |
| r3 보고 | `r3/report.md` `13b523b99ed03ec2…` |
| r2→r3 diff | `r3/r2-to-r3.diff` `ce6a484c9c32da7c…` |
| r3 추록 | `r3/seal-addenda.md` `d2d9f9b312a7e4d1…` |
| r2 HEAVY 보고 | `r2/heavy/report.md` `a10d66b212f3ad51…` |
| 판정 | `decisions-r7.json`(01:37:02Z) |
| 후보 8파일 | sha256이 보고서 §1과 같다. 모두 `\r` 0, 사례 문서는 GS-P09a 후보 bytes 접두 유지 |
| 추록 A-13·A-14 기록 시각 | 01:42:34Z(제품·시험 파일 mtime보다 20초 앞, mtime 근거라 약한 확인) |

## 1. 변경 범위(r2 대비)

- `content/store.py`: `_producer`에 `and ":/" not in label  # A-13` 한 줄과 docstring뿐이다.
- `test_gsp09b_body_fields.py`: S-03 (b)에 `file:/home/u/m`·`models/C:/Users/u`, R-09에 (g) 두 clip 가운데 하나의 provider만 `["openai"]` → `producer` 없음·language·confidence 있음, (h) 하나의 model만 `["whisper-remote-1"]` → `{"provider_id": "openai"}`. 삭제된 단언 0.
- 사례 문서: A-13·A-14, HEAVY·r3 결과, 추록 요지.
- 그대로인 파일: `app/ai.py`, `ui/ai_bridge.py`, `tests/unit/test_gsp09a_read_model.py`, inheritance, export.
- 라벨 경계: 유지 `qwen2.5:7b`·`host:8443/v1`·`library/qwen2.5:7b`; 제외 `file:/home/u/m`·`models/C:/Users/u`와 r2 값 전부. S-03의 두 새 값은 `:/` 조건만이 막는다. (h)는 `all()` 분기를 고정한다.

## 2. 실행 결과(로그를 직접 읽음)

- `all-base-lf`: 40 실패 / 59 통과, r2 BASE와 99행 차이 0(새 50은 39/11, GS-P09a는 `test_e06_old_edit_row`만 `:480`).
- `all-cand-lf` / `all-cand-crlf`: 99/99.
- r3 bytes 변이(store `044d0071…`, body_fields `279bc0df…`): MS-2 → S-03 `:744`(`C:models`), MR-12 → R-09 (e) `:555`, MR-12b → R-09 (f) `:558`.
- lint: ruff·format(2파일), mypy 103 통과(로그).

## 3. r2 HEAVY 15/15 일치

- 15개 실행 기록을 따로 셌다: 각 99 node, 변이 파일 sha = index sha, 다른 제품 파일 = r2 후보 sha, error 0, `must_kill` 누락 0. 실패 행 목록이 보고서 표와 같다.
- r3 변경은 15개 변이가 바꾸는 줄에 닿지 않으므로 r2 결과는 r3에서도 유효하다. 변이 22개(봉인 18 + MS-2·MJ-6·MR-12·MR-12b) 모두 실행·KILLED.

## 4. 비작성자 재현

- RAM 12.0 GB, commit 6.5 GB, 547파일 tree, 후보 8파일 sha256 확인, `-W error::ResourceWarning`, 4모듈 한 프로세스: **99 passed in 34.56s**.

## 5. 참고와 남은 게이트

- `:/` 조건 하나만 지우는 변이는 없다(판정 목록 밖, S-03 두 값이 논리적으로 덮음).
- 남은 게이트: U2·GS-P09a 공개 뒤 정확 tree CI gate와 재정렬. 미검증: 실제 GUI·화면 낭독기·Windows 실장비·원격·모델·음성.
