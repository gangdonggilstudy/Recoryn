# G-P13b-c-i 수동 모델 guard identity 시험(G13R-09 (i)) 검토

G-P13b 계약 r2의 단위 c-i다. 제품 코드는 바꾸지 않고 시험만 둔다. 새 `tests/unit/test_g13b_guard_identity.py` 2행은 첫 파일 guard 직전에 bundle을 바꾸고, guard identity 검사가 그 변경을 거부하는지 확인한다.
- G13B-I-01: bundle 밖 hardlink alias
- G13B-I-02: junction 교체
HEAD에서 LF·CRLF 모두 PASS이고, 필수 변이 MX1을 2/2 KILLED로 잡는다.
사례 문서는 앞 단위 d의 절 뒤에 이 단위의 절을 그대로 덧붙였다. 오케스트레이터는 두 절을 기계적으로 이어 붙였고, 각 절은 원 후보와 바이트가 같다.

이 문서는 비작성자 검토 R1(rcy-claude-p8)을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 작성자는 rcy-claude-p9다. p9는 G-P13b 계약의 작성자이기도 하며, 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p13b-ci/review-p8-r1.md`, raw SHA256 `25d92043900f5ad9c8feb84135bde684ab131da159786be36a8c45c559f9f73b`. ACCEPTABLE, 열린 발견 0.
- 작성자 증거: `build/g-p13b-ci/report.md`, raw SHA256 `2f3642acdab85398c8b7f345492262000b767318d5a1c9403a59e78388c08a00`.
- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff`, `build/g-p13b-contract/decisions-r2.json` `afd89e5d1b7e3404d3d9235bdb5f4674972d5d09a89f0fede580dad68a50335d`.
- 공개 파일(이 commit, LF SHA256):
  - tests/unit/test_g13b_guard_identity.py `f3522d453c2cf3c1fec92da492308c88ee1682f945488ba37b7c33d62947d8d2`
  - docs/testing/g13-manual-model-cases.md `483be12add6b5f9bff84f813d5faf1c448f71ccaac878e4bb11381a983ffc187`

## 검토 R1 원문

ACCEPTABLE — G-P13b-c-i 비작성자 검토 R1(rcy-claude-p8). OPEN S0 0 / S1 0 / S2 0 / S3 0. I-01·I-02를 HEAD `e76cf56` LF·CRLF로 독립 재현했다(각 2 PASS, skip 0, `test_manual_models.py`와 같은 프로세스 820/820). 정의대로 내가 따로 만든 MX1에서 2/2 KILLED. 항별 보조 변이로 두 행이 각각 link 수 항과 reparse 항을 고정함을 확인했다. 관찰 2건

# G-P13b-c-i 비작성자 검토 R1

- **검토자:** rcy-claude-p8(w5:p8). 작성자 rcy-claude-p9가 아니다. D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다. 최종 판정은 root가 한다.
- **입력:**
  - 작성자 보고 `build/g-p13b-ci/report.md` `2f3642ac…`
  - case-space `e908d079…`
  - 후보 `tests/unit/test_g13b_guard_identity.py` `f3522d45…`(CR 0), `g13-manual-model-cases.md` `f87e1b25…`
  - 계약 `build/g-p13b-contract/r2/contract.md` §3.3 C-c3, 판정 `decisions-r2.json`
- **방법:** 작성자 실행기·변이 파일은 쓰지 않았다. 내 실행기 `build/g-p13b-ci/review-p8-work/run_p8.sh`와 변이기 `mutate_p8.py`로 HEAD blob에서 직접 만들었다. 기록은 `review-p8-work/runs/`다. 사본 tree는 scratchpad에 두었고 끝난 뒤 지웠다.

## 1. 독립 재현(HEAD e76cf56)

| tree | 묶음 | 결과 | 기록 |
|---|---|---|---|
| LF(`git archive`, autocrlf=false) + 새 시험 | 새 시험 + `tests/unit/test_manual_models.py` | 820/820(10.2초). I-01·I-02 PASS, skip 0 | `p8-lf` |
| CRLF(autocrlf=true archive + 새 시험 CRLF 변환) | 같음 | 820/820(11.1초). I-01·I-02 PASS | `p8-crlf` |
| LF, 새 시험만(-v) | 2행 | 2 passed. 수집 ID `G13B-I-01`·`G13B-I-02`(계약 cases c-i와 같음) | `p8-lf-ids` |

- 실행 전 메모리는 RAM 11.7 GB, 커밋 여유 7.8 GB였다. 시험 프로세스는 한 번에 1개였다.

## 2. 변이

**MX1p8(정의 "guard identity/reparse/link checks and GUARD_IDENTITY raise removed"를 내가 따로 구현):**
- `_windows_guard`의 대조 조건(HEAD `_artifact_io.py:200-205`)을 `if False:`로 바꿨다.
- 작성자의 MX1(if 블록 삭제)과 뜻은 같고 bytes는 다르다.
- 결과: **2/2 KILLED**(G13B-I-01, G13B-I-02). 두 행 모두 `assert 'CAPABILITY_UNSUPPORTED' == 'MODEL_CHECKSUM_MISMATCH'`로 실패했다. 작성자 보고의 실패 모양(guard 통과 뒤 `check_path`가 `PATH_LINK`로 거부)과 같다.

**항별 보조 변이(선택, 이 검토가 더함):**

| 변이 | 지운 항 | 결과 |
|---|---|---|
| MXlink | `or (not directory and info.links != 1)` | I-01만 FAIL, I-02 PASS |
| MXreparse | `or info.attributes & 0x400` | I-02만 FAIL, I-01 PASS |

- 사례 문서 표의 주장과 정확히 맞는다. I-01은 "파일 guard의 link 수 항", I-02는 "폴더 guard의 reparse 항"이다.
- 두 행이 서로 다른 항을 하나씩 고정하므로 2행은 중복이 아니다.
- volume·index 항(축약 4)과 파일 reparse(축약 1)는 case-space §2의 사유(결정적 트리거 없음, 권한 필요)대로 행이 없다. 이 검토도 그 항의 변이는 돌리지 않았다.
- 매 실행 뒤 RESTORE했고, 대상 파일 hash가 HEAD blob `a4047f09…`와 같아졌다.

## 3. 계약·손 oracle 대조(C-c3)

| 계약 기대 | 시험 | 판정 |
|---|---|---|
| 첫 파일 guard 직전에 bundle 밖으로 실제 hardlink, 또는 폴더 자리에 junction | `Hook(ArtifactIo).guard`가 첫 파일 guard 직전에 1회 `os.link` / `os.replace` + `_winapi.CreateJunction`(X-20·X-22 seam) | 맞음 |
| `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY` | `raised.value.code`·`detail` 손 literal | 맞음 |
| bundle 부모는 비고 원본은 무손상 | `list(bundles.iterdir()) == []`, `digests(folder) == source` | 맞음 |
| MX1 아래에서 죽는다 | 위 §2 | 맞음 |
| (추가) 잔여물 | I-01 alias는 bytes 그대로이고 `st_nlink == 1`(bundle 쪽 이름 제거), I-02는 옮긴 폴더에 파일 0. `finally`에서 정리 | 맞음 |

- **사례 문서 append-only:** HEAD 문서 bytes가 후보의 접두사이고, 꼬리는 `work/section.md`와 같다(`\n## §G-P13b-c-i …`로 시작). CR 0이다.

## 4. 관찰(발견으로 세지 않음)

- **O-1 Windows 전용 import:** 모듈이 `_winapi`를 최상위에서 import하므로 Windows 밖에서는 skip이 아니라 수집 오류가 난다. 작성자가 적었고 CI는 windows-latest라 지금은 문제가 없다. 다른 플랫폼 CI를 더할 때는 `pytest.importorskip` 같은 처리가 필요하다.
- **O-2 공개 순서:** d와 같은 사례 문서 끝에 절을 덧붙인다. 나중에 공개하는 쪽이 먼저 공개된 절 뒤에 붙여야 한다. d 검토 O-2와 같은 사항이다.

## 5. 미검증

- volume·index 항과 파일 symlink 분기(축약, 사유는 case-space §2)
- Windows 밖 플랫폼
- 관리자 권한·개발자 모드 환경
- 쓰기: 이 파일과 `build/g-p13b-ci/review-p8-work/`(실행기, 변이기, runs 기록)만 썼다. 사본 tree·basetemp·TEMP는 scratchpad에서 지웠다. Git과 공유 파일에는 쓰지 않았다.
