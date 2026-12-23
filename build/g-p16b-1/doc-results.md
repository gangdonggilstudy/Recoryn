### 11.12 구현 결과(G-P16b-1, 기준 `8e4e533`)

#### 11.12.1 파일별 구현

| 파일 | 내용 |
| --- | --- |
| `src/recoryn/app/device_policy.py` | store: load 읽기 상한 재시도(READ_BUSY, 별도 deadline), 미관측 저장 UNOBSERVED, 위치 자리 판정(`PolicyIo.lstat`, `_check_places`). controller: `browse`·`commit`·`revert`, BROWSING 그림자와 응답 우선순위 #1~#5, 요청 표지와 R3-I1, 재조회 API(`enable_retry_poll`·`next_retry_at`·`poll_retry`, `monotonic=`), 문구 keyword(`reason`·`retrying`·`source`·`read_state`), BROWSING·그림자 INVALID의 reset. `select(policy, *, user)`는 browse(+commit)로 유지 |
| `tests/unit/test_device_policy.py` | RB 16, TX 10, census 1 |
| `tests/integration/test_device_policy.py` | RR 45, UO 15, PF 17, RT 8, KC 19, X-B1·X-B3, census 1, 01b 5곳, X-02 재기대 |
| `tests/ui/test_device_policy_ui.py` | :700 01b 한 곳(관측 revision을 넘김) |

#### 11.12.2 실측

- **BASE FAIL**(BASE 제품 + 후보 시험): RB 6(RB-04·05·07·08·10·11), RR 45, UO 5(UO-03·05·08·13·14), PF 15, RT 0, TX 10, KC 19 = **100**. §11.8의 손 예상과 같다.
  - 보강 행 X-02 재기대·X-B1·X-B3도 FAIL이다. UO-15는 예상대로 BASE PASS다.
- **작성 중 정정 1건:** 첫 BASE 실측에서 UO-13~15가 BASE에 없는 `monotonic=` keyword 때문에 TypeError로 실패했다. 시험 장치가 poller 없는 행에도 시계를 넘겼기 때문이다. 시계는 poller가 있을 때만 넘기도록 고쳐 의미 차이로 실패하게 했다.
- **영향 실측:** 새 제품 + 기존 시험은 21 FAIL이었고, 모두 §11.6의 01b 목록(R-64~72, X-02, X-04, X-09, X-10, U-65~72)이다. N reset 12행은 R3-03으로 그대로 PASS다.

| 게이트 | 결과 |
| --- | --- |
| G16 3파일 LF(3회) | 784 passed ×3(31.6~32.4 s). BASE 650 passed 23.5 s |
| G16 3파일 CRLF(1회) | 784 passed |
| 회귀 목록(§11.6) LF | 896 passed |
| ruff check · ruff format --check · mypy | 통과(244파일 · 100 source files) |
| 시간 | +8.6 s 중 X-B1 8.2 s. 나머지 새 행은 약 0.4 s(목표 +10 s 안) |

#### 11.12.3 변이(HEAVY, root 승인)

- **방법:** 8e4e533 archive + 후보 5파일 사본에서 한 번에 하나씩 적용했다. 단일 프로세스, 순차 실행이다.
  - 노드는 unit·integration 두 파일이다. 실제 시간 행 X-B1은 제외해 520 노드다.
  - span은 모두 정확히 1회 출현을 확인했다.
- **판정:** exit 1, failed > 0, error 0, 기대 검출 행 전부 실패일 때 KILLED다.
- **CONTROL:** 520 passed
- **결과:** 필수 **33/33 KILLED**, 선택 **4/4 KILLED**. 기대 검출 행 누락 0, error 0, 합계 약 11.5분이다.

| ID | 주입 | 결과(failed 수) | 기대 검출 행 |
| --- | --- | --- | --- |
| PM-01 | 읽기 재시도 제거 | KILLED 7 | RB-04·05·07·08 |
| PM-02a | 부재 결과도 재시도 | KILLED 6 | RB-16, PF-16 |
| PM-02b | ValidationError도 재시도 | KILLED 1 | RB-15 |
| PM-03 | READ_BUSY 대신 IO_ERROR | KILLED 3 | RB-10·11, RR-40 |
| PM-04 | 재조회 일정 제거 | KILLED 35 | RR-01~24, RR-37·38 |
| PM-05 | 영구 code도 재조회 | KILLED 14 | RR-25~34 |
| PM-06 | 늦은 응답이 generation·BROWSING 무시 | KILLED 16 | RR-04·16, KC-01·02 |
| PM-07 | 재조회가 저장 요청 | KILLED 31 | RR-01~24 |
| PM-08 | 미관측 비교 복귀(BASE) | KILLED 10 | UO-03·05·08·13 |
| PM-09 | 미관측이면 부재도 CONFLICT | KILLED 3 | UO-01 |
| PM-10 | 미관측에서도 멱등 생략 | KILLED 1 | UO-03 |
| PM-11 | 자리 검사 제거 | KILLED 15 | PF-01~15 |
| PM-12 | replace 재시도 제거 | KILLED 6 | RT-01~04 |
| PM-13 | replace 재시도를 모든 OSError에 | KILLED 1 | RT-08 |
| PM-20 | 요청이 재조회 일정을 끝내지 않음 | KILLED 1 | RR-35 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | KILLED 22 | KC-01·03·05·07, RR-04·16 |
| PM-23 | REFUSED current 미채택 | KILLED 1 | UO-15 |
| PM-24 | LOCALAPPDATA·잠금 자리 미검사 | KILLED 6 | PF-01~03·13~15 |
| PM-25 | 잠금·읽기 deadline 공유 | KILLED 2 | RB-08 |
| PM-27 | UNOBSERVED에 REVISION 문장 | KILLED 8 | TX-04·05, UO-13·14, RR-36·41·44·45 |
| PM-28 | 닫힌 뒤 대기 재조회 work가 I/O | KILLED 1 | RR-39 |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | KILLED 2 | KC-06·08 |
| PM-37 | revert가 진입 generation을 되돌리지 않음 | KILLED 4 | KC-11·12·13 |
| PM-38 | BROWSING 중 CONFLICT 즉시 채택 | KILLED 1 | KC-05 |
| PM-40 | 암묵 commit이 BROWSING·source 무시 | KILLED 2 | KC-15·16 |
| PM-41 | poller 없이 일정·꼬리 | KILLED 1 | RR-43 |
| PM-42 | 재조회가 요청 표지 무시 | KILLED 2 | RR-36 |
| PM-48 | 대기 저장이 REVISION을 냄 | KILLED 2 | UO-14, RR-45 |
| PM-49 | 첫 요청이 미표시 재조회 채택을 유지 | KILLED 2 | RR-41·44 |
| PM-50 | LOADING 중 비훑기 명시 commit이 저장 | KILLED 1 | KC-18 |
| PM-51 | BROWSING·그림자 INVALID의 reset 거부 | KILLED 15 | KC-19, G16-N reset 12 |
| PM-52 | BROWSING INVALID·FUTURE 문구가 저장 약속 | KILLED 7 | TX-09·10, RR-06·08·18·20 |
| PM-53 | 요청마다 표지 lock 획득 | KILLED 1 | RR-45 |
| PM-44(선택) | revert가 그림자 CONFLICT 미채택 | KILLED 1 | KC-06 |
| PM-45(선택) | 비BROWSING revert가 origin 복귀 | KILLED 1 | KC-17 |
| PM-46(선택) | NO_STORE가 BROWSING 진입 | KILLED 1 | KC-14 |
| PM-47(선택) | program BROWSING이 user 문구 | KILLED 3 | TX-08, KC-16 |

- PM-21은 도달 불가 방어로 등가 선언했다(§11.7). 실행하지 않았다.
- **기존 G16 변이 M01~M19·GM1~GM10의 회귀 재실행은 하지 않았다.** root 판정(r71)에 따라 정확 tree QA 때 정한다.

#### 11.12.4 남은 위험·미검증

- Qt 신호 사실과 main.py 배선(재조회 타이머, 입력 분류, 닫기 확정)은 단위 2에서 실측한다. 단위 1만 공개된 동안은 poller가 없어 재조회가 일어나지 않는다.
- 작성자 해석 I-1~I-8(§11.2)은 비작성자 검토 대상이다.
- 정확 tree CRLF 전체 회귀와 coverage 7종은 root HEAVY다.
- 전원 장애 내구성은 주장하지 않는다. 실제 Credential Manager·네트워크는 쓰지 않았다.
