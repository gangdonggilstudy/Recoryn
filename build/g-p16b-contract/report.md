**DRAFT_READY — G-P16b 계약·경우의 수 초안(G16R-01~04). e76cf56 재감사에서 다섯 항목 모두 OPEN이다. 단위를 둘로 나누는 것을 권고한다. G-P16b-1(store·controller)은 main.py 사슬과 무관해 지금 착수할 수 있고, G-P16b-2(UI 배선)는 GS-P01c 뒤 직렬이다. root 결정 9건이 필요하다. 구현·실행 0이며 자기 최종 승인 아님.**

# G-P16b 계약 초안 보고(rcy-claude-pb, root 배정 r51)

- **작성자:** rcy-claude-pb(w5:pB). G-P16b의 계약 작성자다. 이 단위의 비작성자 검토는 다른 세션이 한다.
- **기준:** main `e76cf5630f30…`
- **중간 중단:** root 지시로 G-P12c r2·r2b 재확인을 먼저 했다(`build/g-p12c/review-pb-r2/report.md` `b2696ac5…`). 중단 지점은 `checkpoint.md` 갱신 2에 남겼고, 그 지점에서 재개했다.

## 1. 산출(`build/g-p16b-contract/`)

| 파일 | sha256 | 내용 |
|---|---|---|
| `contract.md` | `6254a629…` | 재감사 표, 범위·단위 분할·직렬 조건, 계약 C-R1~C-R7, root 결정 GD-P16b-01~09, 미검증 |
| `cases.md` | `8007da3c…` | 새 가족 7개(RB 12, RR 28, UO 14, PF 10, RT 8, KB 32, RG 4 = 108), 바뀌는 기존 행 46(U 45 + X-01)과 01b 시험 6곳, 행 기대 손 표, 필수 변이 PM-01~19와 검출 행, 보강 X-B1~B3, 배치·RV-02 fixture·시간, 단위별 게이트 |
| `research/code-facts.md` | `6bed523c…` | 하위 에이전트의 코드 사실 조사(e76cf56 file:line) |
| `checkpoint.md` | — | 진행 기록 |

## 2. 입력(e76cf56 blob sha256 앞 16자리)

| 입력 | sha256 |
|---|---|
| `docs/collaboration/assignments.md`(541행 G16b) | `dc167e8be9c0eac9` |
| `docs/reviews/g16-device-policy-review.md` | `e8897ffebfcfe984` |
| `docs/testing/g16-device-policy-cases.md` | `c80c0f733919aea5` |
| `docs/reviews/test-g16s-audit-01-review.md` | `c391a82145a0658e` |
| `src/recoryn/app/device_policy.py` | `5d0921c9b50b6447`(G16 검토 tree와 같음) |
| `src/recoryn/ui/main.py` | `91d9ee8f64dad571` |
| `build/d06-onboarding/next-wave-survey.md` §10 | `3e81037dd7ac2bdb` |

## 3. 요지

- **재감사:** 다섯 항목 모두 OPEN이다(contract §1, 근거 file:line).
  - 01a 읽기 재시도 없음·다시 읽기 없음
  - 01b `observed is None`이면 비교를 건너뜀
  - 02 `check_path`가 FileNotFound 구성요소를 건너뛰고 부재로 처리
  - 03 시험 공백(GM8 생존)
  - 04 닫힌 콤보 `activated` = 저장
- **계약:**
  - C-R1: load 안에서 읽기 PermissionError를 상한 재시도하고, 실패하면 새 code READ_BUSY를 낸다.
  - C-R2: 일시 code `{LOCK_TIMEOUT, READ_BUSY}`만 backoff 5·15·45 s로 다시 읽는다. 저장·AI 작업 0, generation 규칙 유지, UI 배선은 `_tick` 밖 single-shot QTimer다.
  - C-R3: None = 미관측. 파일이 있으면 CONFLICT/UNOBSERVED이고, 부재면 저장한다.
  - C-R4: 상위 구성요소가 비디렉터리이면 UNAVAILABLE/PATH_UNSAFE다.
  - C-R5: replace 일시 거부 행을 시험으로 고정한다.
  - C-R6: 닫힌 콤보의 훑기는 현재 실행에 적용하되 저장·알림을 하지 않는다(BROWSING). 저장은 Enter·목록 선택·FocusOut·창 닫기에서 확정할 때만 한다. 코드의 `activated.emit()`과 목록 선택은 확정으로 남겨 S 180행 helper의 기대를 지킨다.
- **분모:** G16 636 + 새 108 = 744. 각 가족 안은 곱 전수이고, 가족 사이는 전수라고 주장하지 않는다.
- **변이:** 필수 19개(단위 1에 13개, 단위 2에 6개). PM-12 = GM8이므로 이번에는 검출되어야 한다.
- **RV-02:** GD-P16b-08로 적용을 권고한다. UI 새 행은 행마다 새 Library·창으로 시작해 READY를 단언하고, module 창이면 TEST-G16S-AUDIT-01의 `audit()`를 행마다 부른다.

## 4. root 결정 요청(contract §4)

| ID | 결정 | 권고 |
|---|---|---|
| GD-P16b-01 | 미관측 저장 표현 | store의 None 의미를 "미관측"으로 바꾼다(시험 6곳 갱신). 파일이 없으면 저장 허용 |
| GD-P16b-02 | 일시 code | `{LOCK_TIMEOUT, READ_BUSY}`(IO_ERROR 제외) |
| GD-P16b-03 | 재조회 일정 | 5·15·45 s 3회 |
| GD-P16b-04 | 늦은 복원 적용 | 사용자 선택이 없었으면 새 요청에 적용 |
| GD-P16b-05 | 새 문구 | 재시도 꼬리 " · 잠시 뒤 다시 확인합니다", UNOBSERVED CONFLICT "저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: X). 다시 선택하면 저장합니다", BROWSING "선택 중 · Enter로 저장" |
| GD-P16b-06 | 위치 code | PATH_UNSAFE 재사용, POSIX 경로는 시험 밖으로 명시 |
| GD-P16b-07 | 확정 입력 | Enter·목록 선택·FocusOut·창 닫기(닫기 전 1회 저장) |
| GD-P16b-08 | RV-02 적용 | 적용 |
| GD-P16b-09 | 단위 분할 | G-P16b-1(지금)·G-P16b-2(사슬 뒤) |

## 5. 미검증·한계

- 구현·시험 실행 0이다. 동작 근거는 코드 읽기와 G16 검토 실측(반례 A~D)이다.
- Qt의 휠·목록 확정 신호 세부는 단위 2 착수 첫 행(RG 4)에서 실측으로 고정한다. 결과가 다르면 C-R6 입력 집합을 다시 정한다.
- G16R-02의 save 예외 형, `device-policy.json` 자리가 디렉터리일 때의 결과, POSIX 경로, `run()` 기본 library root와 상위 파일의 상호작용은 실측하지 않았다.
- RV-02 정본은 버전 관리 밖 GS-P01 r4 계약이다. 공개 판은 GS-P01b 공개 문서를 따른다.
- main.py 줄 번호는 e76cf56 기준이다. G-P16b-2 착수 때 X1 → GS-P01b → G-P12c r2 → GS-P01c tree에서 다시 고정한다.

## 6. 운영

- **하위 에이전트:** 1개(Agent 도구, 코드 사실 조사). 결론은 store·controller·신호 연결·`check_path`·시험 표본 7곳을 원문으로 대조해 반영했다.
  - 하위 에이전트는 diff를 보려고 scratchpad에 임시 파일 1개를 만들었다 지웠다고 스스로 보고했다(지정 밖 쓰기, 저장소 영향 0). root에 그대로 알린다.
- **Workflow·시험 실행:** 0
- **쓰기 범위:** 이 폴더뿐이다. Git, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
