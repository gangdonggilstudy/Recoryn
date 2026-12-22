# 체크포인트: G04-F3-HOLD-U2-PRODUCT-RECHECK-R8(rcy-claude-pb, w5:pB)

root 긴급 공지(공유 계정 주간 한도 97%, 초기화 12-25 15:00 KST)에 따라 2026-12-23에 멈췄다. 재개 지시는 root가 이 파일 기준으로 준다.

## 배정과 순서

1. **현재 배정:** G04-F3-HOLD-U2-PRODUCT-RECHECK-R8(root r10). 대상은 pA FIX-R16(`build/g04-f3-hold-u2-implementation/fix-r16/`, report `a886ca0a…`, spec `99b37185…`, BASE fb6c500)이다.
2. **그다음:** G09a-D28-G1U 구현 재개. 체크포인트는 `build/g09a-d28-g1u/impl/checkpoint.md`에 있다. 그 파일 끝에 AM0 봉인, r3 범위, BASE 4d7b297 알림을 적어 두었다.

## 끝난 것(r8)

- **보고서 초안:** `build/g04-f3-hold-u2-product-review/recheck-r8.md`(초안 raw sha256 `2dc769c44cb777cf13e75b6ce50fafe128959a0c32b621cf20d5c7d1950e60b6`).
  - 첫 줄: CHANGES_REQUESTED, OPEN S0 0 / S1 0 / S2 1 / S3 3.
  - CLOSED: R07, R08, R09, R10, PERF-01(P1·P2).
  - 새 발견: U2P-R-11(S3), U2P-R-12(S2), U2P-R-13(S3), U2P-R-14(S3).
- **실행(모두 끝남, 결과는 보고서 §8):**
  - probes18 LF·CRLF 18/18
  - r8probes LF·CRLF 55/57(2 FAIL = U2P-R-11)
  - r15lib-tmp-uv2 2/4
  - GS02 3사본 24/24
  - m05 대조 2/2, 변이 KILLED
  - I10 지연 5종
  - d08-repeat 20/20
  - perf(N=1,000·8,000)
- **입력 hash:** `inputs.json`(시작 시점), `final-inputs.json`(멈춤 시점; 도구·probe·perf 산출).

## 진행 중이던 것

- **미완 실행:** `new89-crlf`(신규 89 CRLF, 백그라운드, 한도 공지 전에 시작, 끊지 않음).
  - 결과는 `new89-crlf/stdout.log`, `phases.jsonl`, `process.json`, 콘솔 `new89-crlf.console.log`에 남는다.
  - 끝나지 않았거나 세션이 끊겼다면 `process.json`이 없다. 그 경우 '중단(RESOURCE/한도)'으로 기록하고, 같은 실행을 바로 반복하지 않는다.
- **보고서 미완 항목:** §8 표의 `new89 CRLF` 행이 자리표시(`<!-- NEW89 -->`)다.

## 갱신(멈춤 직후)

- `new89-crlf`가 끝났다: 89/89 PASS, phase 267, 부모 wall 167.1 s, D08 PASS. 보고서 §8 행을 채웠다. 사본 tree와 TEMP는 지웠다.

## 재개 시 할 일(순서)

1. (끝남) new89 CRLF 결과는 기입했다.
2. root의 원격 CI(정확 tree `2e38575`, `task/g04-f3-hold-u2-r16-gate`) 결과를 받는다.
   - 결과에 따라 U2P-R-12의 심각도(S2 유지 또는 S3로 하향)를 보고서 §6과 판정 요약에 반영한다.
   - 첫 줄의 OPEN 수도 맞춘다.
3. 보고서 최종 raw sha256을 `final-inputs.json`에 갱신(새 파일 `final-inputs-2.json`)한다. 그다음 첫 줄 판정과 요약을 root에 보고하고 대기한다.
4. 이어서 G1U를 재개한다(`build/g09a-d28-g1u/impl/checkpoint.md`의 '다음 할 일'과 root 알림 절).

## 주의할 점

- **메모리 규칙(최신):**
  - 새 시험·빌드·하위 에이전트는 RAM 6 GB 미만 또는 커밋 여유 2 GB 미만이면 보류한다. RAM 8 GB 이상이고 커밋 3 GB 이상이면 재개한다.
  - 무거운 실행은 root 승인 1건만 한다. 동시 시험은 2개 이하, 하위 에이전트도 2개 이하다.
  - `runner.py`는 RAM 8 GB 이상, 커밋 3 GB 이상에서만 시작한다.
- **쓰기 범위:** `recheck-r8.md`, `recheck-r8-evidence/`, C: TEMP뿐이다. Git, 공유 src·tests·docs, FIX-R16 산출, 배정표, 자동 메모리에는 쓰지 않는다.
- 끝난 실행의 사본 tree는 지웠다. spec·로그·관측(`retained/`)은 남겼다. 다시 만들려면 `prepare.py <group>`을 쓴다. `prepare.py`는 label 폴더가 이미 있으면 거부하므로 새 label이 필요하다.
- `prepare.py` hash가 `inputs.json`(시작 시점 `9c515284…`)과 `final-inputs.json`(`2b2f6c30…`)에서 다르다. 실행 중에 그룹(d08, m05, r15uv2)을 추가했기 때문이다. 각 실행의 spec에 사본 파일 hash가 있다.
- 자기 결과를 최종 승인하지 않는다. 한국어로 보고한다.
