DRAFT_READY — G-P13b 계약 r2. 검토 r1(CHANGES_REQUESTED S2 2 / S3 11)의 13항목을 root 판정 `decisions-r1.json`대로 반영했다. 기준은 main `e76cf56`이다. 단위는 a·b·c(c-e·c-f·c-i)·d이고, 50행(unit 28 / ui 22)과 필수 변이 33이다(산술은 `work/case_ids.py`가 cases 표에서 셈). 새 root 결정은 D13·D14·D16이다. 제품·시험 코드 변경과 시험 실행은 0이다. 닫힘 판정은 비작성자 재확인이 한다.

# G-P13b 계약 r2 작성자 보고

## 0. 배정

| 항목 | 내용 |
| --- | --- |
| 배정 | root 대기 입력(GS-P03b REVIEW_READY 다음). 작성자는 rcy-claude-p9(w5:p9)다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 입력 | 검토 `../review-root-r1/report.md`, 판정 `../decisions-r1.json`, r1 `../contract.md`·`../cases.md`(hash는 §5) |
| 산출 | `contract.md`, `cases.md`, `response.md`, 이 보고서, `work/` |

## 1. 요지(항목별 대응은 response.md)

- **S2 R1-01.** 화자 digest 대조는 `diarize()`에서 `_decode` 뒤, try 밖에 둔다. 그래서 `DIARIZATION_MODEL_CHECKSUM`이 성립한다.
  - b 파일 집합(8)에 `tests/unit/test_diarization.py`를 넣었다. `test_diarization_independent.py`의 적응 범위를 `:301-330`·`:441-527`로 넓혔다.
  - fake child 적응(받은 description digest를 실음, 기대 변경 0)을 root 승인 항목으로 표에 적었다. 바꾸지 않는 곳과 그 이유도 적었다.
  - 대조 위치 변이 MGb-8을 필수로 두었다.
- **S2 R1-02.** 해제 절차 ①~⑤(조회·닫기는 lock 밖, lock 안 재확인)를 정했다.
  - `disk_usage` hook 행 A-17과 역순 행 A-18을 더했다. 필수 MLA-10·MLA-17을 두었다.
  - hook 안 획득은 스레드 `join(5)`로 기다린다. 교착은 FAIL이 된다.
- **S3.**
  - (가) 사용 중 불일치는 Job을 거부하고 복제는 0이다.
  - A 가족은 부분 가족별 Ω → F → E와 축약 근거로 다시 짰다. 공용 예비량 함수를 쓴다.
  - (나) 같은 볼륨은 한 번에 모두 해제한다. (다) hysteresis 256 MiB와 두 볼륨 등급 경계를 둔다.
  - E 18행(모달 중 tick 추가)과 ME3·ME4 필수
  - F-02 손 기대 `[0, 0, 2000]`과 MF-5, F-01 요약 key
  - G 7행
  - 단위 d 분리, c 부분 단위
  - 진행 중 단위 표, 가짜 vault 의무
  - 표 기반 ID 산술

## 2. 수

| 항목 | r1 | r2 |
| --- | ---: | ---: |
| 행 | 33 | 50(a 21, b 7, c-e 18, c-f 2, c-i 2, d 0) |
| 층 | unit 16 / ui 16 / integration 1 | unit 28 / ui 22 |
| 필수 변이 | 20 | 33(a 19, b 6, c 8) |

`work/case_ids.py`가 대조한 것은 다음과 같다(모두 PASS).
- ID 고유·연속
- E 직적 순서
- §0 합계와 층
- a.4 경계값(4 GiB: 805306368/805306367, 100 GiB: 10468982784/10468982783)
- 변이 ↔ 검출 행 상호 참조(표 밖 예외 0)

## 3. 사실 대조

- **방법.** 읽기 전용 하위 에이전트 1개가 e76cf56 bytes로 인용 145개를 대조했다.
- **결과.** OK 144 / LINE 0 / WRONG 0 / UNVERIFIABLE 1(build/ 문서)이다.
- **반영.** 인용 밖 지적 10건 중 9건은 문서를 고쳤고, 1건(변이 이름 표기)은 규칙 주석으로 대신했다(`work/factcheck.md`, `work/factcheck-fixes.diff`).
- **한계.** 같은 모델의 자기 세션 대조이므로 비작성자 검토를 대체하지 않는다.

## 4. root 결정(새로 필요한 것)

| ID | 권고 |
| --- | --- |
| D13 | A: `models/artifacts.py:37-39` 주석 정정을 단위 d에 넣는다(주석만, 동작 0) |
| D14 | A: (가) 거부 code는 두 역할 모두 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`다(`_exact_listing`의 기존 code). B이면 A +1행 |
| D16 | A: (g) 대조는 `complete` 응답만 한다(`_decode` config 결속과 같은 범위). G-07이 가른다 |

## 5. 미검증·운영

- **실행하지 않은 것.** 시험·변이·실제 모달·실제 NTFS hardlink·junction·Qt escape 규칙·수 GB 해제 시간·cluster 할당 여유 실측이다.
- **공개 시점 재확인.** c-e·c-f UI 행과 ME3·MF-1·MF-5 span은 X1·G11b 공개 뒤 HEAD에서 다시 확인한다.
- **하위 에이전트.** Agent 도구로 1개를 띄웠고, Workflow 도구는 쓰지 않았다. 띄우기 전 L34는 RAM 12.6 GB, commit 9.1 GB였다. 시험 프로세스는 0이다.
- **쓰기 범위.** `build/g-p13b-contract/r2/`뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

### 입력(sha256, LF)

| 파일 | sha256 |
| --- | --- |
| `../review-root-r1/report.md` | `46d4c627c313dd30d0aa26cb4aa2e0aab8f4b081daea2fa433b8bb2f2c3ad487` |
| `../decisions-r1.json` | `3325bf919cd9d76191a45aefd150420ca1ad4c65b7db6f3af86c99e78b0503a4` |
| `../contract.md` | `1a9202e9276e40f9acc23ad3e7ee46df5a088b13ae228c20afd630d6a781f918` |
| `../cases.md` | `c39cb1abf9349b54ae617234cd7aed1e9b1b621d25ed9258e75055fa4ef77fc4` |

### 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 27932 | `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff` |
| `cases.md` | 25109 | `79b38c94fbe5f21254ef5ceb3774af59d44b7a3322c342a2d2a4d2669b1f6d4d` |
| `response.md` | 6583 | `3e8d7a80e462274fc3a0ca6075cdfd3e8c6056b30565741f86e3cab86802c876` |
| `checkpoint.md` | 1300 | `6830833d4875eebceb64fc5010e04a0421147b74ae07d3e5a753c7d19bb2591d` |
| `work/case_ids.py` | 6950 | `edbb4630a8bf29fffe2e2371030f1c0a7219c975c3111ebf06349fc87dcb68dd` |
| `work/case-ids.json` | 1741 | `597b5ce001061d59eabb7b55194c0b0dd5acd20c9b2b960a6a37944d9a9f13ab` |
| `work/factcheck.md` | 3593 | `331f7c6da55d30a6a577232e662995c49110bbddaa020ad443d8291fc34e5092` |
| `work/factcheck-fixes.diff` | 20120 | `2af8d504dc50467dddcb7bbd0587dedd1fe7117513507e314f33512f3fe50d2a` |
| `work/make_report.py` | 5886 | `707c93e611082c5251cd067c6ae7d0e18f2329f11e76cd529c154c4aa8e23277` |
