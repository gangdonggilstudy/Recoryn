
## §G-P13b-a (대기 봉인 사본의 해제 조건, 기준 `8e4e533`)

상태: **구현(기능·오류 수정), 작성자 게이트 통과, 비작성자 검토 대기**. 작성 rcy-claude-p9(root 배정 r60). 근거는 계약 G-P13b r2 단위 a(`build/g-p13b-contract/r2/`)와 판정 `decisions-r1.json`·`decisions-r2.json`이다. 위의 모든 절은 bytes 그대로 두고 이 절만 추가했다. 경우의 수는 코드보다 먼저 봉인했다(`build/g-p13b-a/case-space.md`).

### 1. 바뀐 동작

| 항목 | 전(HEAD) | 후 |
| --- | --- | --- |
| G13R1-01 공간 | 대기 사본은 공간과 무관하게 남는다 | UI tick의 `refresh_cleanup`이 `release_low_space()`를 먼저 부른다. 이 함수는 대기 봉인 사본마다 그 사본 폴더의 볼륨을 조회한다. `free < max(1 GiB, 10 %) − 256 MiB`이거나 조회가 OSError이면 그 사본을 닫는다. 모든 조회가 닫기보다 먼저라, 낮은 볼륨의 대기 사본은 한 번에 모두 닫힌다. 그다음 정리 대기 수를 센다 |
| G13R1-02 이름 목록 | 재사용 때 원본만 다시 본다 | 재사용 직전에 사본 폴더의 이름 목록을 소유 이름과 대조한다(`listdir` OSError도 불일치). 판정과 표 제거는 한 lock 구간에서 한다. 대기 사본은 retire한 뒤 새로 복제해 이번 Job을 진행한다. 쓰는 중인 사본이면 복제 없이 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다. 그 사본은 마지막 release 뒤 다음 획득에서 retire된다 |
| 예비량 식 | `_reserve` 안에 한 번 | `_reserve_bytes(total)` 한 벌을 `_reserve`와 해제가 함께 쓴다. `_reserve` 동작은 그대로다(X-14) |
| G13R1-03 수명 규칙 | 시험 없음(MY8·MY1 생존) | 제품은 그대로다. A-S 4행이 두 변이를 죽인다 |

- **사용 중 사본.** 어떤 해제 경로도 닫지 않는다. 해제 함수는 사용 중 사본을 조회조차 하지 않는다. 조회 중에 Job이 가져간 사본은 lock 안 재확인(`users == 0`이고 같은 객체)으로 남는다.
- **hysteresis.** 복제는 `free ≥ size + reserve`를 요구한다. 복제 직후 free는 `reserve − 할당 여유` 이상이다. 할당 여유는 파일 수 × cluster 크기 이하로, Whisper 8개 × 2 MiB = 16 MiB 이하다. 그래서 복제 직후에는 해제되지 않는다. 사용자가 공간을 비우기 전에는 해제와 복제가 되풀이되지 않는다(A-19).
  - **봉인 뒤 정정.** case-space §1은 Whisper 8개를 "필수 3 + 선택 3 + license 2"로 적었다. 맞는 내역은 "필수 3 + 선택 최대 2(두 vocabulary 동시 거부) + license 최대 3"이다. 합계와 결론은 같다.
- **볼륨.** 제품은 TEMP에 복제하므로 조회하는 곳은 TEMP 볼륨이다. TEMP와 녹음 라이브러리가 다른 볼륨이면 해제해도 녹음 공간은 늘지 않는다(OBS-13b-4).

### 2. 행(A 21, 계약 cases r2 a.3과 같은 ID)

- unit 19(`tests/unit/test_manual_models.py`, G13B-A-01~19)
- ui 2(`tests/ui/test_manual_model_ui.py`, G13B-A-20·21, `world.bridge.tick()` 구동)

손 경계(GiB = 2³⁰, MiB = 2²⁰):

| 볼륨 | total | reserve | 유지(free = reserve − 256 MiB) | 해제(1 byte 아래) |
| --- | ---: | ---: | ---: | ---: |
| 최소값 지배 | 4294967296 | 1073741824 | 805306368 | 805306367 |
| 비율 지배 | 107374182400 | 10737418240 | 10468982784 | 10468982783 |

- **seam.** `Space(ArtifactIo)`가 경로 선택형 free, `listdir`·`disk_usage` 오류, 복제 수, 일회성 hook을 제공한다. hook은 첫 `disk_usage`, 첫 `remove`, 감싼 Guard의 첫 `release` 진입이다. hook은 준비 획득 뒤에 건다. 경쟁 hook 안의 획득은 별도 스레드에서 `join(5)`로 기다린다.

### 3. 작성자 게이트

[게이트 결과]
