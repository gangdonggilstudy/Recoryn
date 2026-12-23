"""Write build/gs-p03-contract/r2/report.md (first line verdict) with the output hash table appended."""

import hashlib
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
FILES = ["contract.md", "cases.md", "response.md", "work/case_ids.py", "work/case-ids.json",
         "work/factcheck.md", "work/make_report.py"]

BODY = """DRAFT_READY

# GS-P03-CONTRACT-R2 작성 보고

## 0. 작성자와 이어받기

| 항목 | 내용 |
| --- | --- |
| 배정 | root r29(2026-12-23). r1 작성자 pB가 U2 r9에 우선 배정돼 p9가 r2를 맡았다 |
| 작성자 | r1은 rcy-claude-pb(w5:pB), r2는 rcy-claude-p9(w5:p9) |
| 이어받은 지점 | pB r1 산출 전체(`contract-draft.md` `caa480f9…`, `cases-draft.md` `6655b17c…`, `report.md` `4a77698d…`, `research/` 2개). r1 문서는 고치지 않았다 |
| 기준 | main `ddbb909`(r2 작성 때 HEAD, r1 이후 src·tests 변경 0). root 판정 `decisions-r1.json`, 근거 평가 `root-eval/eval.md` |
| 독립성 | 같은 모델 Claude(D06 예외). 자기 최종 승인은 0이다. 비작성자 검토를 요청한다 |

## 1. 요약

- **세 단위로 나눴다**(GD-P03-11 A′). 단위마다 계약 절과 경우의 수 절이 따로 있다.

  | 단위 | 내용 | 행 | 선행 |
  | --- | --- | ---: | --- |
  | GS-P03a | 안전한 전사 export(`app/export_target.py` 신규, `content.py` `export()`) | 52 | G-P12c 공개 뒤. 보안 검토 필수 |
  | GS-P03b | CLI 기본 root, 잡히는 예외 출력, 오디오 반복·거부(시험만, HEAD에서 모두 PASS) | 52 | G-P10 착수 전 |
  | GS-P03c | `cli.main` catch-all + 집합 밖 예외 행(BASE 8 FAIL → 후보 PASS) | 8 | G-P09b 전 또는 G-P09b에 병합 |
  | 합계 | | **112** | |

- **root가 말한 "약 110(a 50)"보다 a가 2행 많다.** 더한 행은 TP-17(대소문자만 다른 기존 이름, eval §2.1)과 TA-09(win32 아니면 fail closed, GD-P03-03 조건 ①)다. response R-08에 줄이는 방법을 적었다.
- **fix_in_r2 네 묶음을 모두 반영했다.** 항목별 위치와 원문 근거는 response §1에 있다.
  - 정정 F1~F6
  - 변이 계획 보강: MB-04는 RE-06, MA-05는 TA-05, MB-05는 `lstat` spy
  - 빠진 동치류
  - 교차 메모(GS-P09·G-P10·G-P14b)와 GUI 행 `tests/ui` 이동·HOME patch
- **평가의 조건부 권고를 채택했다**(decisions "others"). 위치는 response §2다.
  - GD-P03-03 조건 ②(게시 뒤 identity 확인)는 정의하는 대신 **요구에서 뺐다**. 이유는 contract C-A4 아래에 있다.
  - GD-P03-09의 GUI 빈 `LOCALAPPDATA`는 분모에서 빼고 S3 결함 DEF-P03-1로 인계한다. 결함을 현행 고정하지 않기 위해서다.

## 2. root가 정할 것

1. **GD-P03-10a** 집합 밖 예외의 `code` 키. 권고 A: 명령별 키 집합 유지, 기존 닫힌 함수 재사용, 새 code 값 0, `error`만 `INTERNAL_ERROR`
2. **GD-P03-10b** `gui` 분기 제외. 권고 A
3. **GD-P03-13** 고유 기본 이름 형식. 권고 A: `transcript-<session 12>-<revision 8>.srt`
4. **R-08** a 52행 수용, 또는 TA-09를 정적 검토로 돌려 51행
5. **GS-P03c의 `cli.py` 사슬 자리**(G-P09b 전 공개 대 병합)
6. **DEF-P03-1**을 받을 `ui/main.py` 단위 배정
7. **배정표:** GS-P03 행이 아직 없다(r1 보고 §2-3과 같다). 세 단위의 파일 집합은 contract §4.1·§5.1·§6.1이다

## 3. 검증

- **원문 재확인(내가 직접).** F1~F6 근거와 r2에서 새로 쓴 사실 N-01~N-07을 확인했다(response §1·§4).
  - `cli.py` 전체(1~474)
  - `content.py:941-961`·`:622-624`
  - `store.py`의 `_encode`·`_live`·`_create_transcript`·`export_transcript`
  - `ai_bridge.py:370-433`
  - `tasks.py:60-84`
  - `failures.py:85-101`
  - `_artifact_io.py:56`·`:213-230`
  - `_safe.py` 함수 목록·`check_path`
  - `main.py:985-1001`·`:1508-1512`
  - `tests/ui/conftest.py`
  - 기존 시험 4곳
  - g09·g10·g14·assignments·push-units·s3 계획 해당 행
- **산술·ID.** `work/case_ids.py`(표준 라이브러리만)가 단위별 ID를 만든다. a 52 / b 52 / c 8 = 112, 중복 0, 선택 확장(삭제 계열 b +10, c +2)과 겹침 0이다. 결과는 `work/case-ids.json`이다.
- **인용 사실 대조(하위 에이전트 1개, Agent 도구, 읽기 전용).**
  - 결과는 `work/factcheck.md`이고, 첫 줄은 `FACTCHECK — OK 95 / LINE 6 / WRONG 0 / UNCHECKABLE 0`이다.
  - LINE 6건은 원문으로 다시 확인해 모두 고쳤다(push-units `:9-14`, s3 계획 `:48`, test_app_service `:249-253` 두 곳, conftest `:18-35` 두 곳).
  - 지정 점검 (a)~(e)는 모두 OK였다: srt·vtt·txt literal, json 손 dict, CE 손 표, 주입 지점 8행, G-P09a/b `cli.py`.
  - 부수 관찰 O1을 원문(`storage/library.py:2712-2741`)으로 확인하고 반영했다. `_export`가 매번 `write_manifest`로 `manifest.json`을 다시 쓰고 `UPDATE sessions`를 하므로, C-B4·RE-01의 DB hash·라이브러리 bytes 불변 기대를 원본 미디어 bytes로 좁혔다(N-06).
  - 부수 관찰 O2(`--version`만 `--root` 없이 부름)도 문장에 반영했다.
  - 사실 대조 파일은 반영 전 문서 기준이다.
- **하위 에이전트 쓰기 범위.** 지정 파일 하나만 썼음을 확인했다. TEMP의 새 파일 `h_main.py`는 다른 프로젝트(Synqestra) 것이다.
- **실행.** pytest·probe·변이 실행은 0이다. 실행한 것은 ID 산술 스크립트 1회뿐이다.

## 4. 미검증·한계

- 다음은 실장비나 실행으로 확인하지 못했다.
  - Qt 네이티브 저장 dialog의 덮어쓰기 확인과 확장자 부착
  - 볼륨 종류별 rename no-replace 의미
  - OneDrive 자리표시자의 reparse 노출
  - dialog 중 실제 `load`와 `content.py:954` TypeError(N-02 [추론])
  - 집합 밖 예외의 실제 traceback
  - `write_manifest`가 DB bytes를 실제로 바꾸는지(N-06 [추론])
- G-P09·G-P10의 최종 API, G-P12c 최종 범위, G-P14 개정본이 정해지면 각 단위의 구현 계약에서 행 번호와 seam을 다시 고정한다.
- json 손 dict, 결과 code 문구, 고유 기본 이름은 구현 계약에서 실행 전에 다시 고정한다.

## 5. 운영

- **쓰기 범위:** `build/gs-p03-contract/r2/`뿐이다. r1 파일, Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.
- **미추적 문서:** `docs/testing/g10-export-split-cases.md`·`g14-retention-diagnostics-cases.md`는 읽기만 했다.
- **메모리:** 하위 에이전트 시작 때 RAM 10.2 GB·커밋 6.1 GB로, L34 기준을 넘었다. 동시 하위 에이전트는 1개였다. Workflow 도구는 쓰지 않았다.
- **체크포인트:** `checkpoint.md`를 단계마다 갱신했다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
"""


def main() -> None:
    rows = []
    for name in FILES:
        data = (R2 / name).read_bytes()
        rows.append(f"| `{name}` | {len(data)} | `{hashlib.sha256(data).hexdigest()}` |")
    text = BODY + "\n".join(rows) + "\n"
    (R2 / "report.md").write_bytes(text.encode("utf-8"))
    print(hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
