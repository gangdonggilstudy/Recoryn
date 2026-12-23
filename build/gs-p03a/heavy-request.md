# GS-P03a HEAVY 요청 — 변이 묶음(rcy-claude-pb)

- **무엇:** 필수 변이 17개(MA-02~16 중 계약 목록, MA-23·24·25)와 선택 10개(MA-17·18·20·21·22·26·27·29·30·31), 모두 27개
- **어떻게:** 변이마다 8a11ecf + 후보 5파일 + 변이 1개 tree를 만든다. 신규 2모듈(61 node)만 한 프로세스로 돌리고, 끝나면 tree를 지운다. 순차 실행이고, 동시 시험 프로세스는 1개다.
- **도구:**
  - 정의 `tools/mutants.py`(치환 문자열과 검출 행 손 표 `DETECT`)
  - 실행 `tools/run_mutants.py`
  - 준비 `tools/prepare.py`
  - 실행기 `tools/runner.py`(메모리 gate RAM 8 GB·커밋 3 GB)
  - 27개 모두 후보에 정확히 한 번씩 맞는 것을 미리 확인했다(적용성 점검, 실행 0).
- **예상 시간:** 변이 1개당 wall 약 9~12 s(정상본 61 node가 8.9~9.2 s)이므로 모두 약 5~6분이다.
- **판정:** 각 변이의 `DETECT` 행이 모두 FAIL이면 KILLED다. 결과는 `runs/mutants-summary.json`에 남긴다.
- **현재 L34:** 직전 실행의 gate 기록은 RAM 13.9 GB, 커밋 여유 9.5 GB다.
- **승인 뒤 할 일:** 결과를 사례 문서와 report.md에 넣고 REVIEW_READY를 낸다.
