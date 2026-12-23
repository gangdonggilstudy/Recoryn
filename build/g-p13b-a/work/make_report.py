"""Write build/g-p13b-a/report.md (first line verdict) with the output hash table."""

import hashlib
import json
from pathlib import Path

UNIT = Path(__file__).resolve().parent.parent
EOL = chr(10)
FILES = [
    "case-space.md",
    "work/case-space-seal.txt",
    "candidate/src/recoryn/models/_artifact_io.py",
    "candidate/src/recoryn/ui/models.py",
    "candidate/tests/unit/test_manual_models.py",
    "candidate/tests/ui/test_manual_model_ui.py",
    "candidate/docs/testing/g13-manual-model-cases.md",
    "heavy-request.md",
    "work/edit_product.py",
    "work/unit-section.py",
    "work/section.md",
    "work/gate_results.md",
    "work/run_tests.py",
    "work/run_static.py",
    "work/make_mutants.py",
    "work/run_mutants.py",
    "work/mutants/mutants.json",
    "runs/mutants-summary.json",
    "checkpoint.md",
    "work/make_report.py",
]

BODY = """REVIEW_READY — G-P13b-a(대기 봉인 사본의 해제 조건, 기능·오류 수정). BASE main `8e4e533`, 후보 5파일(제품 2, 시험 2, 사례 문서 1). 신규 21행(unit 19, ui 2)이 두 모듈 전체 LF·CRLF 1171/1171에서 PASS다. 관련 4모듈은 LF·CRLF 598/598이다. tree 안 ruff·mypy(100파일)는 PASS다. HEAVY 변이는 필수 19/19 KILLED이고, 모두 계약 검출 행에서 실패했다(선택 MLA-10b는 예상대로 생존). CI core 전체(CRLF + coverage)는 root 원격 CI(gate `167ceb5`)가 판정한다. 작성자(p9)는 계약 작성자이므로 검토는 다른 세션이 한다.

# G-P13b-a 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 배정 r60, HEAVY A 승인. 작성자는 rcy-claude-p9다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 계약 | G-P13b r2 단위 a(`build/g-p13b-contract/r2/`, contract `ea769387…`, cases `79b38c94…`), 판정 `decisions-r1.json`·`decisions-r2.json`(R2-01, O-1, O-5) |
| BASE | main `8e4e533`. `e76cf56` 이후 바뀐 파일은 `ui/main.py`뿐이고, 대상 파일은 bytes가 같다(계약 줄 번호 유효) |
| 경우의 수 | `case-space.md`를 코드보다 먼저 봉인했다(`c1c77183…`, 2026-12-23T07:11:28Z, 후보 0). §A는 계약 cases r2 단위 a 절 bytes 그대로다 |
| 문서 BASE | `build/g-p13b-ci/publish/compose/g13-manual-model-cases.md`(`483be12a…`, d·c-i 절 포함). 그 뒤에 `§G-P13b-a`를 덧붙였다 |

## 1. 구현(후보 `candidate/`)

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/models/_artifact_io.py` | `RELEASE_MARGIN = 256 MiB`. `_reserve_bytes(total)` 한 벌(`_reserve`도 이것을 씀). `release_low_space()`. 재사용 경로의 이름 목록 검사. `__all__`. 산출 스크립트는 `work/edit_product.py`(HEAD bytes에서 정확히 한 번 바꿈) |
| `src/recoryn/ui/models.py` | `refresh_cleanup`이 `release_low_space()`를 먼저 부르고 `cleanup_pending()`을 센다(O-1) |
| `tests/unit/test_manual_models.py` | 상단 import, helper(`Space`·`HookGuard`·`bounded` 등), G13B-A-01~19 |
| `tests/ui/test_manual_model_ui.py` | G13B-A-20·21(`world.bridge.tick()`) |
| `docs/testing/g13-manual-model-cases.md` | 문서 BASE 뒤에 `§G-P13b-a`(삭제 0) |

- **`release_low_space()`.**
  1. lock 안에서 대기 봉인 사본 목록을 뜬다.
  2. lock 밖에서 사본마다 자기 io로 사본 폴더의 `disk_usage`를 조회한다. 모두 닫기보다 먼저다.
  3. `free < _reserve_bytes(total) − RELEASE_MARGIN`이거나 OSError이면 고른다.
  4. lock 안에서 `users == 0`이고 같은 객체일 때만 표에서 뺀다.
  5. lock 밖에서 `_close_now`로 닫는다. 디스크 조회 예외는 밖으로 나가지 않는다.
- **재사용 경로(R2-01).** 원본 재검사 뒤 lock 밖에서 `_exact_listing`을 한다. 한 `_LOCK` 구간에서 판정과 표 제거를 한다.
  - 일치하면 재사용한다.
  - 불일치이고 대기이며 같은 객체이면 표에서 빼고, lock 밖에서 닫은 뒤 새로 복제한다.
  - 그 밖은 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(D14 A).
- **`ai_bridge.py`는 바꾸지 않았다.** gate commit `167ceb5`의 코드·시험 4파일은 이 후보와 bytes가 같다(읽기 대조).

## 2. 게이트

| 게이트 | 결과 |
| --- | --- |
| 두 모듈 전체 | LF 1171/1171(22.1초), CRLF 1171/1171(23.4초). 신규 ID = G13B-A-01~21, skip 0 |
| 관련 4모듈 | LF 598/598(41.4초), CRLF 598/598(36.7초) |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS. `mypy src/recoryn scripts packaging` 100파일 0 issue |
| 변이(HEAVY A, 475.6초) | 필수 19/19 KILLED(계약 검출 행 실패). 선택 MLA-19 KILLED(A-04), MLA-10b SURVIVED(O-3, 예상). MLA-18 미생성(hook 실패 때 lock이 남음) |
| CI core 전체(CRLF checkout, coverage 예산) | 요청 B를 root가 원격 CI로 대신한다(gate `167ceb5`, `task/g-p13b-a-gate`). **결과 대기 — root가 기록** |

- **작성 중 고친 것.**
  - mypy가 재사용 경로의 bool 변수 `current`와 freeze 꼬리의 `_Use` 변수 `current`가 겹친 것을 잡았다. `same`으로 바꾸고 HEAD bytes에서 다시 적용했다.
  - 시험 두 파일은 ruff format으로 정리했다.
  - MLA-4 변이의 기준 문자열이 `release_idle`과 겹쳐 좁혔다.
- **HEAVY 운영.** 시작 직전 L34는 RAM 11.2 GB, commit 6.4 GB였다. 실행 중 최저값은 8.2 GB, 4.9 GB였다. 실행 중 다른 시험은 0이다. MY8 배선 확인 1회(20.4초)는 요청 전에 가볍게 돌렸다.

## 3. 정정·관찰

- **봉인 뒤 정정 1건.** case-space §1(R2-03 문구)은 Whisper 파일 수 상한 8을 "필수 3 + 선택 3 + license 2"로 적었다. 맞는 내역은 "필수 3 + 선택 최대 2(두 vocabulary 동시 거부) + license 최대 3"이다. 합계 8과 결론은 같다. 봉인본은 그대로 두고 사례 문서 절 §1에 적었다.
- **O-3.** MLA-10b(표 제거의 객체 동일성만 뺌)는 생존한다. 같은 record에 다른 `_Use`가 끼려면 그 사이에 retire와 재복제가 끝나야 하는데, 결정적 트리거가 없다. 선택 행 후보로 남긴다.
- **R2-01 선택 변이**(판정과 pop을 두 lock 구간으로 나눔)는 결정적 행이 없어 기록만 했다.
- **반환값.** `release_low_space()`의 닫은 수는 시험에서 단언하지 않는다. 같은 프로세스의 다른 대기 사본이 실제 디스크 상태로 닫힐 수 있기 때문이다.
- **미검증.**
  - 수 GB 사본 해제의 UI 스레드 시간(D5 A)
  - 실제 NTFS cluster 할당 여유
  - TEMP와 녹음 볼륨이 다를 때의 효과(OBS-13b-4)
  - 실제 모델·STT·네트워크
  - CI core 전체(root 진행 중)

## 4. 운영

- 하위 에이전트는 0이고, Workflow 도구는 쓰지 않았다. 동시 시험 프로세스는 언제나 1개였다.
- 쓰기 범위는 `build/g-p13b-a/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다. gate commit은 root가 만들었다.

## 5. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
"""


def main() -> None:
    results = json.loads((UNIT / "runs/mutants-summary.json").read_text(encoding="utf-8"))
    required = [r for r in results if r["required"]]
    assert len(required) == 19 and all(r["verdict"] == "KILLED" and r["expected_rows_failed"] for r in required)
    for label in ("g-lf", "g-crlf", "g-related-lf", "g-related-crlf"):
        assert json.loads((UNIT / "runs" / label / "summary.json").read_text(encoding="utf-8"))["returncode"] == 0
    rows = []
    for name in FILES:
        data = (UNIT / name).read_bytes()
        assert chr(13).encode() not in data, name
        rows.append(f"| `{name}` | {len(data)} | `{hashlib.sha256(data).hexdigest()}` |")
    text = BODY + EOL.join(rows) + EOL
    (UNIT / "report.md").write_bytes(text.encode("utf-8"))
    print(hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
