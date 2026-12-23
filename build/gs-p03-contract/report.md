DRAFT_READY

# GS-P03-CONTRACT-DRAFT 작성 보고(r1)

- **작성:** rcy-claude-pb(w5:pB), root 배정 r20. 자기 최종 승인은 하지 않는다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- **기준:** main `ddbb909`. 코드·시험·문서 변경은 0이다.
- **산출:** `contract-draft.md`, `cases-draft.md`, 근거 조사 `research/code-facts.md`·`research/policy-facts.md`, `checkpoint.md`.

## 1. 요약

- **대상:** G01BR-15(전사 export의 경로 검증 부재, dialog 덮어쓰기 확인 뒤 `x` 실패, 비원자 쓰기)와 GF-18 잔여(기본 root 분기, 오디오 반복 export, 일반 CLI 오류 출력).
- **권고 구조:** 두 단위로 나눈다(GD-P03-11). `content.py`와 `cli.py`의 서로 다른 직렬 사슬을 분리하기 위해서다.
  - **GS-P03a:** 신규 `src/recoryn/app/export_target.py`(파일 대상 판정 + no-replace 원자 게시)와 `ui/content.py`의 `export()` 연결. G-P12c 공개 뒤에 한다.
  - **GS-P03b:** CLI·오디오 export 회귀 시험. `cli.py`는 GD-P03-10 A일 때 최상위 except 한 곳만 바꾼다. 그 자리(G-P09a→G-P09b→G-P10→G-P14b 사슬 안)는 root가 정한다.
- **기존 파일 정책 권고(GD-P03-01):** A 기본 거부다. dialog 덮어쓰기 확인을 끄고 `EXPORT_TARGET_EXISTS`로 안내한다. G-P09 backup, G-P10 export, G-P14b 진단 export가 모두 "덮어쓰기 없음, no-replace 게시"를 택했으므로 같은 원칙을 따른다.
- **exporter 이중화 회피:**
  - 오디오 출력·분할·`export.json` marker는 G-P10 소유이므로 손대지 않는다. `cli._output_directory`도 바꾸지 않는다.
  - 모듈 이름은 G-P10의 신규 `app/export.py`와 겹치지 않게 `export_target.py`로 했다.
  - 오디오 반복 export 시험은 v1 파일명·schema를 단언하지 않고 두 결과의 관계만 본다(G-P10의 v2 전환과 충돌 방지).
- **결정 요청:** GD-P03-01~12(contract §4). 각 항목에 선택지와 권고를 적었다.
- **경우의 수(권고안 기준, 설계 수, 실행 0):**
  - GS-P03a 44행: TF 14, TP 16, TA 7, TR 4, TU 2, TD 1
  - GS-P03b 53행: CR 5, CE 43, RE 5
  - 합계 97행. GD-P03-10 B이면 90, GD-P03-01 B이면 a가 47이다.
  - 필수 변이는 a 12, b 5다. 산술은 표준 라이브러리로 다시 계산해 맞췄다.

## 2. root가 확인할 것

1. **GD-P03-01**(기존 파일 정책, s3 계획 §6-4의 승인 대상)과 **GD-P03-11**(분할·순서)이 착수 조건이다.
2. **`cli.py`는 G-P10 11파일 말고도 G-P09b 15파일과 G-P14b 20파일에 들어 있다.** next-wave-survey §3-8은 G-P10만 적었다. GD-P03-10 hunk를 사슬 어디에 둘지 정해야 한다.
3. **배정표에 GS-P03 행이 없다.** survey §3-8의 역할 기록("p9 경로 계약")은 실제 배정(r20, pB 작성)과 다르다.
4. **문서 기록 정정:** s3 계획과 원 지적의 행 번호는 옛 기준이다(`content.py:375/386/392` → `:944/952/958`, `cli.py:420` → `:464-474`). 계약 머리에 대응을 적었다. 그 밖의 stale 기록(G10 개정 hash 끝자리 등)은 `research/policy-facts.md`에 있다.

## 3. 검증과 한계

- **하위 에이전트(D07):** 2개를 병렬로 썼다(코드 사실, 정책·선행). 쓰기 대상은 서로 다르다. 계약에 넣은 사실은 내가 ddbb909 원문으로 다시 확인했다.
  - `content.py:938-962`
  - `cli.py:18-25`·`:190-262`·`:455-480`
  - `main.py:985-1001`·`:1505-1514`
  - `models/_artifact_io.py:210-232`
  - `storage/_safe.py` 함수 목록·`:155-157`·`:207`
  - `content/store.py:1074-1086`
  - `ai_bridge.py:376-384`·`:428-434`
  - `tasks.py:66-85`
  - `g10-export-split-cases.md:101`·`:107-108`·`:156`·`:174`·`:207-214`
  - `g09-migration-backup-cases.md:94`·`:97`·`:356`·`:388`
  - `assignments.md:526`
- **[추론]으로 남긴 것(실행 0):**
  - Qt 네이티브 저장 dialog의 실제 덮어쓰기 확인과 확장자 부착
  - 볼륨 종류별 rename 의미
  - OneDrive 폴더 속성
  - 빈 `LOCALAPPDATA` GUI 경로
  - 집합 밖 예외의 traceback
  - dialog 동안 revision 변경
- **실행:** 하위 조사와 이 세션 모두 pytest·probe·변이를 실행하지 않았다. 실행한 것은 표준 라이브러리 산술 확인 1회뿐이다.
- **미추적 문서:** `docs/testing/g10-export-split-cases.md`와 `g14-retention-diagnostics-cases.md`는 읽기만 했다.
- **쓰기 범위:** `build/gs-p03-contract/`뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.
- **중간 배정:** 작업 중 r21(GS-P01-OBS1-FIX 공개 문서 검토, S1 우선)을 먼저 끝냈다(`build/gs-p01-obs1-fix/publish/docs-review-pb-r1.md`).

## 4. 산출(sha256, LF)

| 파일 | sha256 |
| --- | --- |
| `contract-draft.md` | `caa480f9ae7a3572045cc4e622ce58bddf6fbb8a9f38f4ee246b46fd502f9281` |
| `cases-draft.md` | `6655b17ce6115d5e42c72859020b6fdcd8d4841c9ffb7c9cf857cde1aa5e394c` |
| `research/code-facts.md` | `7eae3db1acf70a57cf2518741a2edc887e0b6ffcae1dd4932c41cc54e5e5490b` |
| `research/policy-facts.md` | `de064bca46f36e0cb875c74a6121f59baeed2e1e00a32a106d98388d22ddae34` |
