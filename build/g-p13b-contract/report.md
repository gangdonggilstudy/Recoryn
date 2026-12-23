DRAFT_READY

# G-P13b 계약 초안 r1 작성 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r39. 작성자는 rcy-claude-p9(w5:p9)다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다. 비작성자 검토는 p9가 아닌 세션이 한다(survey §6 역할: p8 검토) |
| 근거 | `docs/collaboration/assignments.md:534`(G13b, PLANNED), `docs/reviews/g13-manual-model-review.md:153-163`·`:225-237`·`:245-251`·`:300-361`, `build/d06-onboarding/next-wave-survey.md:162-183` |
| 기준 | main `9b7ad0a`. 대상 제품 3파일(`_artifact_io.py`·`app/inference.py`·`diarization/process.py`)은 검토 RECHECK 1 tree와 bytes가 같다. 그래서 검토의 변이 결과(MY8·MY1·MX1 생존)를 그대로 쓴다 |
| 실행 | 실제 모델 다운로드·실음성·유료 호출·pytest·변이 실행은 0이다. 실행한 것은 ID 산술 스크립트뿐이다 |
| 끼어든 배정 | 작업 중 root r40(GS-P03 r4)과 대기 입력(G11b r2)을 먼저 끝냈다. 멈춘 지점과 재개는 `checkpoint.md`에 있다 |

## 1. 재감사 결과(main `9b7ad0a`)

8항목 모두 **OPEN**이다(contract §1 표). 현재 사실은 file:line으로 적었다.

| 항목 | 판정 |
| --- | --- |
| G13R1-01 | OPEN |
| G13R1-02 | OPEN |
| G13R1-03 | OPEN |
| G13R1-04 | OPEN |
| G13R-09 (e) | OPEN |
| G13R-09 (f) | OPEN |
| G13R-09 (g) | OPEN |
| G13R-09 (i) | OPEN |

계약에 영향을 주는 새 사실은 다음과 같다.
- 대기 사본은 녹음 라이브러리 볼륨이 아니라 **TEMP 볼륨**에 놓인다(`_artifact_io.py:669`).
- `_LOCK`은 재진입이 안 된다. `_PENDING`은 모듈 전역이다.
- MY1 처치 행은 다른 root로 트리거해야 한다.
- child 응답 때 폐기하는 대안은 쓰지 않는다.
- (e) `Modals` helper 함정이 있다(같은 모듈의 fake).
- (f) "재전송 0"은 `stream_complete: True`가 전제다.
- (g)의 응답 계약은 `providers/contracts.py`가 아니라 `diarization/contracts.py`다.

## 2. 단위·행·결정

| 단위 | 유형 | 실패 계약 | 행 | 필수 변이 |
| --- | --- | --- | ---: | ---: |
| G-P13b-a | 기능·오류 수정 | 대기 봉인 사본 해제 조건(공간 부족·이름 목록·교체·무효). 사용 중 사본은 닫지 않음. G13R1-04 문서 정정 포함 | 12(unit 10 / ui 2) | 11 |
| G-P13b-b | 기능·오류 수정 | 화자 응답 bundle digest 결속(child 재hash → 부모 evidence 대조) | 5(unit 4 / integration 1) | 4 |
| G-P13b-c | 시험 보강(시험만) | 실제 모달 Esc·세션 변경, T27 공개 경로, guard identity(MX1) | 16(ui 14 / unit 2) | 5 |
| 합계 | | | **33** | 20 |

- **`ui/ai_bridge.py`는 세 단위 모두 바꾸지 않는다.** a는 tick이 이미 부르는 `model_panel.refresh_cleanup()`(`ui/models.py:770-777`)에 결선한다. 그래서 G11b와 파일이 겹치지 않는다. D8을 B로 정할 때만 b가 G11b 공개 뒤로 간다.
- **순서:** a → b(같은 `_artifact_io.py`와 사례 문서). c는 신규 시험 파일뿐이라 언제든 가능하다(사례 문서 절만 직렬).
- **root 결정 목록은 D1~D12다**(contract §5). 모두 권고를 붙였다. 핵심은 다음과 같다.
  - D1: tick 공간 검사
  - D2: 사본 자기 볼륨
  - D6: 이름 목록 불일치 때 retire + 새 복제
  - D7: 화자 불일치 code `DIARIZATION_MODEL_CHECKSUM`
  - D8: bridge 2차 대조 안 함
  - D11: (i)는 hardlink 행만, seam 추가 안 함
  - D12: G13R1-04를 a의 문서 절에

## 3. 검증

- **재감사 하위 에이전트 2개**(Agent 도구, 읽기 전용, 시작 때 RAM 12.0·커밋 8.1 GB):
  - `research/lifecycle-guard.md`(G13R1-01~03·(i))
  - `research/ui-response-docs.md`((e)(f)(g)·G13R1-04)
  - 결론을 내가 원문으로 다시 확인했다.
    - `_artifact_io.py:628-636`·`:716-860`·`:194-206`·`:925-933`
    - `ui/models.py:768-777`, `ai_bridge.py:1355-1360`, `main.py:207-209`
    - `inference.py:120-124`·`:226-233`·`:270-278`·`:298-305`
    - `diarization/backend.py:199-207`, `process.py:80-86`·`:222-232`
    - 시험 `test_manual_model_ui.py:128-138`·`:268-280`, `test_manual_models.py:966-986`·`:1148-1154`, `test_model_bundle.py:644`·`:1128`, `test_basis_a11y_ui.py:118-130`
    - 문서 `g13 cases:506`·`:679`, `artifacts.py:37-39`
- **인용 사실 대조 하위 에이전트 1개**(시작 때 RAM 14.7·커밋 11.0 GB):
  - 결과는 `work/factcheck.md`이고, 첫 줄은 `FACTCHECK — OK 96 / LINE 7 / WRONG 4 / UNCHECKABLE 1`이다.
  - **WRONG 4건은 원문으로 다시 확인해 고쳤다**(`work/edit_factcheck.py`).
    - ① 고아 정리 "제외"의 출처는 배정표가 아니라 root 배정과 survey `:170`이다.
    - ② child 응답 code와 T22 분기를 구분했다(`inference.py:229-232`·`:272-277`).
    - ③ b 파일 수를 7로 고쳤다.
    - ④ A-10의 판별 변이를 "—"(회귀 행)로 고쳤다. MLA-7은 A-06이 잡는다.
  - **LINE 7건도 고쳤다:** survey `:162-183`, `contracts.py:104-138`, guard `:196`·`:200-206`, decode 표 `:396-437`(두 곳), `test_manual_model_ui.py:273`, 검토 `:234-235`.
  - **부수 관찰 중 G-04 층을 integration으로 고쳤다**(b는 unit 4 / integration 1).
  - UNCHECKABLE 1건(`GetDiskFreeSpaceExW`)은 D3 근거의 세부라 그대로 두었다.
  - 대조 파일은 반영 전 문서 기준이다.
- **하위 에이전트 쓰기 범위.** 셋 모두 지정 파일 하나씩만 썼다. 산출 폴더 목록과 `git status`로 확인했다.
- **산술·ID.** `work/case_ids.py`로 확인했다. a 12 / b 5 / c 16 = 33이고, 층별 수와 중복 0을 확인했다.

## 4. 미검증·한계

- 재감사는 정적 읽기다. 다음은 실행하지 않았다.
  - 수 GB 사본 해제의 UI 스레드 시간
  - 실제 NTFS hardlink·junction guard 거부
  - 실제 모달 키 동작
  - live 재개 공개 경로
- 대조가 지적한 조건부 사항이 있다. 실제 디스크 할당이 파일 크기보다 크면, 그 차이만큼의 좁은 경계에서 Job마다 복제와 해제가 반복될 수 있다(C-a1). 구현 계약에서 할당 크기 여유를 둘지 정한다.
- 실가중치 모델, 실음성, 네트워크는 쓰지 않는다(외부 게이트).

## 5. 운영

- **쓰기 범위:** `build/g-p13b-contract/`뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다. 검토 문서 본문(동결)도 고치지 않았다.
- **하위 에이전트:** 3개였고, 동시에는 최대 2개였다. Workflow 도구는 쓰지 않았다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 21939 | `1a9202e9276e40f9acc23ad3e7ee46df5a088b13ae228c20afd630d6a781f918` |
| `cases.md` | 11635 | `c39cb1abf9349b54ae617234cd7aed1e9b1b621d25ed9258e75055fa4ef77fc4` |
| `research/lifecycle-guard.md` | 36417 | `891c4902147efc1ce8e73c4d2cb3f0bbeb7d43580550d94d17758bb838270311` |
| `research/ui-response-docs.md` | 29503 | `ad26df78bea7dac5f1a39301ea8e51759baf76e93ebc91eae3cd1dee2166e333` |
| `work/case_ids.py` | 1587 | `2846bb45a6b81e387dca300caeadd8a1fc171b5df49744d0f46fecdabcc30098` |
| `work/case-ids.json` | 1516 | `080cd6fac18ed19fb95596e69cc659e7f89c2d9a0cb571506982963d6f8a92bf` |
| `work/factcheck.md` | 25368 | `4bb193ba55288423da332b757e86c9d2832ac1a63cae4dc9f56010718d47f84a` |
| `work/edit_factcheck.py` | 5260 | `5b0ffa0c86f9ae14c68ae4273df39e00edc6d175fc80eccb73acb95fe37522e2` |
| `work/make_report.py` | 7455 | `3d24c4ee9cc7dd7191e68b68183acad9a89b377608f226a9792a8a5caca15e42` |
