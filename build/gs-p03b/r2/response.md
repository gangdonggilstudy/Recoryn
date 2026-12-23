# GS-P03b r1 검토 대응(r2)

- **입력.** 비작성자 검토 `../review-root-r1/report.md`(ACCEPTABLE, S3 5), root 판정 `../decisions-r1.json`
- **작성.** rcy-claude-p9. 제품 변경은 0이다. 판정 다섯 항목을 모두 반영했다. 닫힘 판정은 root 하위 에이전트 재확인이 한다.

| ID | 판정 | r2 반영(후보 `candidate/`) |
| --- | --- | --- |
| GP03B-R1-01 | 공개 전 수정 | e2e `run()`이 `redirect_stdout`과 `redirect_stderr`로 `(code, out, err)`를 돌려준다. `finalized()`도 바뀐 반환을 쓴다. RE 행은 모두 `clean(out + err, …)`로 본다. 점검 경로는 다음과 같다. 사용자 지정 경로가 모두 들어간다. RE-01: root·각 대상, RE-03: root·대상, RE-04: root·UNC 문자열 `\\srv\share\out`, RE-05: root·junction 대상·`link`·`link/out`, RE-06: root·빈 폴더. `clean()`은 `Path`와 `str`를 모두 받는다 |
| GP03B-R1-02 | 수정 | RE-04에서 `os.mkdir`도 같은 `guarded` spy로 감싼다(`Path.mkdir`가 `os.mkdir`을 거친다). `touched == []`로 stat·생성이 모두 0임을 단언한다. `Path.resolve()`(`nt._getfinalpathname`) 경로는 사례 문서 §7의 G-P10 교차 메모에 적었다 |
| GP03B-R1-03 | 수정 | (a) RE-02: window fixture가 root도 돌려준다. 원본 미디어를 export 전후로 비교하고, 전 값이 비지 않았음을 단언한다. (b) CE-DELETE 5행: `media(root) == {}`를 단언한다. 행마다 빈 Library라 공허한 단언임을 시험 주석과 사례 문서 §4에 적었다. (c) RE-01: `assert before`를 더했다 |
| GP03B-R1-04 | 수정 | 사례 문서 §6의 파일 수를 고쳤다. archive는 blob 대조 482파일이고, 실행 tree는 시험 2개를 더한 484파일이다. 이 문서까지 덮으면 485다. r2 실행기는 두 수를 따로 기록한다(`archive_files`·`tree_files`) |
| GP03B-R1-05 | 수정 | UI 모듈에 `pytestmark = pytest.mark.ui`를 넣었다(`pyproject.toml`에 등록된 marker) |
| N1 | 공개 | 두 시험 파일은 한 commit으로 공개한다(판정 `publish`). UI 모듈의 import 순서가 e2e 모듈이 tree에 있을 때만 ruff를 통과하기 때문이다 |
| N3 | 수락 | 변이 실행은 가벼운 실행으로 수락되었다. r2에서도 HEAVY 요청 없이 돌렸다 |

## 게이트(r2 최종 bytes, `runs/`)

| 게이트 | 결과 |
| --- | --- |
| HEAD 52행 | LF 52/52(7.0초), CRLF 52/52(6.6초). skip 0. 수집 ID = 계약 b 52(초과·누락 0) |
| 필수 변이 | 판정이 지정한 MB-04·05·07 3/3 KILLED(RE-06·RE-04·RE-05). 같은 최종 bytes에서 MB-01·02도 다시 돌렸고 KILLED다(CR-03, CE 40행) |
| 관련 기존 6모듈 | LF 110/110 |
| 정적(tree 안) | ruff check·format --check PASS |
| tree | archive 482(blob 대조), 실행 tree 485(시험 2 + 사례 문서 1) |
