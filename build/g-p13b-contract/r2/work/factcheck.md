# G-P13b r2 인용 factcheck(읽기 전용 하위 에이전트 1개)

- **수행.** 이 세션(p9)이 Agent 도구로 띄운 general-purpose 하위 에이전트 1개다. 읽기 전용이고, 파일·git 쓰기와 pytest·네트워크는 0이다. 기준은 `git show e76cf56:<path>`의 bytes다. 시작 전 L34는 RAM 12.6 GB, commit 9.1 GB였다.
- **저장.** 하위 에이전트는 본문만 돌려주었다. 이 파일은 작성자(p9)가 그 반환을 요약해 저장한 것이다. 같은 모델의 자기 세션 대조이므로 비작성자 검토를 대체하지 않는다.

## 결과

`FACTCHECK — OK 144 / LINE 0 / WRONG 0 / UNVERIFIABLE 1`

- **인용.** 두 문서에서 경로:줄 인용 145개를 뽑았다(contract 118, cases 27).
- **UNVERIFIABLE 1.** `build/d06-onboarding/next-wave-survey.md:170`이다. build/는 `.gitignore:13`에 걸려 e76cf56에 없다. 작업 트리 170행은 문서 서술과 맞다.
- **요청한 동작 주장.** 모두 OK다.
  - `_decode` 변환, `complete` 결속, `except`·`finally`, Process args index 6
  - `_exact_listing` OSError code, `diarization_files` digest 폐기, `_retire` 조기 return, `close`의 guard → 소유 이름 순서
  - fake child 3곳의 complete 응답, 직접 호출 2곳의 결과 미사용, `ui` fixture의 vault 미변경
  - (e)(f) span, a.4 경계값 재계산

## 인용 밖 지적과 반영(`factcheck-fixes.diff`)

| 지적 | 반영 |
| --- | --- |
| `Count`는 X-15 함수 안의 지역 클래스(`test_manual_models.py:1183-1188`)이고, 기존 `Disk`는 경로를 보지 않는다. 그래서 "기존 helper를 쓴다"는 부분 오류다 | 계약 §3.1을 고쳤다. 모듈 수준 helper(`by_hand`·`Disk`·`manifest`)를 쓰고, 경로 선택형 Disk와 복제 수 io는 새로 만든다. cases A-05의 `Count`도 "복제 수 io(X-15 선례)"로 고쳤다 |
| OBS-13b-2의 48행은 검토 문서에 없는 수다(출처 귀속 부정확) | 작성자 계산식(역할 2 × event 4 × 실효 답 2 × generation 3)과 근거 줄을 적었다 |
| `:834`·`:858`은 일괄·live 공용 `_transcribe`(`ai_bridge.py:743-909`) 안에 있다 | 계약 §1과 MF-1 설명을 "순수 함수 밖 호출부"로 고쳤다. MF-1이 일괄 key도 바꾼다는 점을 적었다 |
| `_decode`의 "모든 오류"는 실제로 다섯 예외 종류다 | 다섯 종류를 적었다 |
| 짧은 인용(`:937`·`:932`·`:82`·`:801-802`·`:610`·`:622-623`)이 앞 파일과 다른 파일을 가리킬 수 있다 | 파일 이름을 붙였다 |
| A-18 hook: 제품 `Guard.release`는 들어오자마자 `_release`를 None으로 바꾼다(`_artifact_io.py:89-92`) | hook은 시험 io가 감싼 Guard의 `release` 진입에 건다고 적었다 |
| ME-2 검출 행이 두 표에서 다르다(행 표 12, 변이 표 6) | 변이 표를 12행(No 6 + Esc 6)으로 맞췄다. `case_ids.py`의 역방향 예외는 0이 되었다 |
| 공통 단언 "기본 버튼 No"가 있으면 E 18행 모두가 ME-1·ME-2를 죽인다(추론) | cases c.2에 "검출 행의 뜻" 주석을 더했다. 표는 답의 효과로 죽이는 행만 적는다 |
| MX1 span 표기가 두 곳에서 다르다(`:200-206`, `:201-204`) | `:200-206`(조건 네 항 `:201-204`와 거부 `:206`)으로 하나로 정했다 |
| 변이 이름의 하이픈 표기가 섞여 있다 | 이름은 바꾸지 않는다. 판정 R1-06이 ME3·ME4를 그대로 쓰기 때문이다. 대신 출처별 이름 규칙을 cases c.2에 적었다 |
| 수치 점검 | 행 수(§0·a.2), 변이 수(a 19·b 6·c 8), 파일 수(§3.1 5·§3.2 8), D14 B +1이 서로 맞다. 모순은 없다 |
