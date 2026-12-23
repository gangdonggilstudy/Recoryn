
## §G-P13b-c-i (guard identity, 시험만, 기준 `e76cf56`)

상태: **시험 보강(시험만)**. 작성 rcy-claude-p9(root 배정 r57). 근거는 계약 G-P13b r2 §3.3과 cases c-i, 판정 `decisions-r2.json`이다. 위의 모든 절은 bytes 그대로 두고 이 절만 추가했다. 제품 변경은 0이다. 경우의 수는 코드보다 먼저 봉인했다(`build/g-p13b-ci/case-space.md`).

### 1. 공백과 행

- **공백(G13R-09 (i)).** 변이 MX1(guard의 handle-이름 identity·reparse·link 대조 제거)이 생존했다. X-20·X-22의 hook은 bytes 덮어쓰기와 새 이름 추가만 했고, 파일 identity를 바꾸는 행이 없었다(검토 `docs/reviews/g13-manual-model-review.md:163`).
- **seam.** `ArtifactIo.guard` override가 첫 파일 guard 직전에 실제 OS 변경을 한 번 한다(X-20·X-22와 같은 seam). hardlink와 junction은 관리자 권한 없이 만든다.
- **신규 모듈.** `tests/unit/test_g13b_guard_identity.py`(2행)

| ID | 주입 | 기대(손 literal) |
| --- | --- | --- |
| G13B-I-01 | bundle의 첫 파일에 bundle 밖 hardlink alias를 만든다(link 수 2) | `MODEL_CHECKSUM_MISMATCH`, `detail == "GUARD_IDENTITY"`(파일 guard의 link 수 항). bundle 부모는 빈다. 원본 모델 bytes는 그대로다. alias는 시험 소유로 남는다 |
| G13B-I-02 | bundle 폴더를 옮기고 그 자리에 junction을 만든다 | 같은 code·detail이다(폴더 guard의 reparse 항). bundle 부모는 빈다. 옮긴 폴더에는 파일이 남지 않는다. 원본 모델 bytes는 그대로다 |

- **분모.** 대조 항 4 × guard 종류 2 = Ω 8 → F 7(폴더는 link 수를 보지 않음) → E 2다.
- **축약한 것.**
  - volume·index 항 4: 결정적 트리거가 없다(판정 D11 A, 관찰).
  - 파일 reparse 1: 파일 symlink는 권한이 필요하다.
  - 근거는 `build/g-p13b-ci/case-space.md` §2다.

### 2. 결과(작성자 게이트, HEAD `e76cf56`)

| 게이트 | LF | CRLF |
| --- | --- | --- |
| 신규 2행 + `tests/unit/test_manual_models.py`(같은 프로세스) | 820/820(11.1초) | 820/820(10.9초) |
| MX1(`_artifact_io.py:200-206` 제거) | 2/2 KILLED | — |
| 정적(tree 안) | ruff check·format PASS | — |

- **MX1 아래 실패 모양.** 두 행 모두 code가 `CAPABILITY_UNSUPPORTED`다. guard가 통과한 뒤 `_verify_bundle`의 `hash_file` → `local_path` → `check_path`가 hardlink와 junction 조상을 `PATH_LINK`로 거부하기 때문이다. 다중 방어가 같은 창을 닫는다는 F6의 서술과 맞는다. 다만 guard 자신의 거부(`GUARD_IDENTITY`)는 이제 시험된다.
- **미검증.** volume·index 항 단독 변이, 파일 symlink(권한 필요), Windows 밖 플랫폼(`guard`가 `GUARD_UNSUPPORTED`)은 확인하지 않았다.
