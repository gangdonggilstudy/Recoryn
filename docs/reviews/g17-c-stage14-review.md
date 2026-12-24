# G17-C-STAGE14 pcm과 journal 생성 사이의 결정적 crash kill 검토

G17 append crash family C는 append 경로의 checkpoint 13곳(C01~C13)에서 자식 프로세스를 죽이고 복구를 확인한다. U2 FIX-R21의 T1 분기(기록 0건 writer 허용)는 경쟁이 날 때만 실행됐다. 이 단위는 stage 14를 더해, 대상 writer의 `ChunkWriter._open`이 `audio.pcm`을 만든 뒤 `blocks.jsonl`을 열기 직전에 결정적으로 kill한다. 그 순간 대상 staging에는 크기 0인 `audio.pcm`만 있고 journal은 없다. 새 6행(`G17-C-079..084`, 트랙 1·2 × persistence 3)은 착지 이미지를 확인하고, 1차·2차 복구가 모두 journal 없는 staging을 한 번 격리하며(`quarantined == 1`, `INVALID_STAGING` 경고 1개) 트랙마다 복구 chunk가 1개이고 크기 0 `audio.pcm`을 포함한 모든 원본이 bytes 그대로임을 단언한다. 제품 코드는 바뀌지 않는다. 시험 파일은 +42/−3이다. 사례 문서는 앞 절을 고치지 않고 §24만 덧붙인다(append-only). C 계획 분모는 156에서 168로, 17a 실행은 78에서 84로 바뀌고, §24.3에 C ID 산식과 상위 계획 분모 새 값(2,620 = 1,170 + 1,450)을 덧붙였다.

이 문서는 비작성자 구현 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 출발점: 판정 `build/g04-f3-hold-u2-scope/decision-r21.json` T2.
- 작성자는 rcy-claude-p9이다(경우의 수 초안·봉인·구현, root r96·r147). 초안 비작성자 검토 rcy-claude-p8 R1(ACCEPTABLE S3 3)을 코드보다 먼저 쓴 봉인본(2026-12-23T22:10:24Z)에서 닫았다.
- 구현 검토 R1: rcy-claude-pb가 r1을 검토했다. CHANGES_REQUESTED, S3 1건(PB-C14-01: §24.3이 C 분모만 고치고, 그에 묶인 상위 계획 분모와 C ID 산식을 적지 않았다)이다. kill 지점(pcm 생성 뒤·journal open 직전)은 원문 대조와 kill 이미지로 확인했고, 검토 변이 PB-M1·M4·M5는 새 6행에서 모두 지정 단언으로 죽었다.
- 판정 r1: §24.3에 C ID 산식, 새 합계 2,620 = 1,170 + 1,450, §15.3 crash 126, §7.2 kill 56·모사 112, 그 수들을 §24.3이 대체한다는 문장을 덧붙이고, 같은 내용을 봉인 추록으로 적는다(봉인본은 그대로).
- 작성자 r2(사례 문서만): §24.3 안에 19줄을 끼워 넣었다. 시험 파일은 r1 bytes 그대로다.
- 구현 재확인 R2: pB를 대신해 root가 띄운 하위 검토자가 r2를 재확인했다. ACCEPTABLE, S3 0이다. R2 원문 머리의 'root 저장 메모' 줄은 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장하며 붙인 것이다. 판정 r2는 구현을 받고, U2가 main에 들어간 뒤 공개하게 했다. 판정 목록 밖에 더한 두 가지(R2 O-2: §6 전체 식별 행, §12·§13·§15.4 이후의 수는 고치지 않는다는 문장)는 산술이 맞아 남기고, O-1·O-4는 열린 메모로만 둔다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(U2 R25 gate `813f35b` + 후보, 가벼운 게이트): 새 6행 6 passed, BASE 모듈 122 passed, 후보 모듈 LF·CRLF 128/128, 변이 MS14-1~6은 각각 6행 모두에서 지정 단언으로 실패, ruff 통과다. 제품 변경이 0이라 BASE FAIL 대조는 없고, 음성 대조는 변이다. R1 검토자는 새 6행 LF·CRLF 6/6을 재현했다. 전체 suite·coverage는 로컬에서 돌리지 않았고(L35), 이 commit의 CI가 정확 tree를 돌린다.
- 바꾸는 두 파일의 부모 blob은 작성자 BASE `813f35b`, U2 공개 commit `d11b5ae`와 같다(시험 `c2e6946bf9`, 사례 문서 `1ad7edcd43`). 사례 문서는 부모 bytes 뒤에 §24만 덧붙인 것이다.
- 범위 밖: 17b(batch) stage 14, 실제 전원 차단에서 파일 생성 순서가 남는 방식.

- 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/g17-c-stage14/review-pb-r1/report.md` SHA256 `798899e67006c72765b89dd58af677116d304eb9e1aa293b4e3d4e1ccdaef3e4`.
- 구현 재확인 R2(root 하위 검토자, pB 대행, r2 대상, ACCEPTABLE): `build/g17-c-stage14/impl/review-root-r2/report.md` SHA256 `70a74d765aba773e03d5ebc3e380348db71495a22a0ae37b34ab873e4be75406`.
- 작성자 증거와 판정: `build/g17-c-stage14/impl/report.md` `5eb27c49973c1a772c6c27a52581f232f550e7ec81ea82e68e282728ce88fa9c`, `build/g17-c-stage14/impl/r2/report.md` `59b08e261bfe4248a1b66c6c2986abb19e633318a154a04bd772e71923e484ad`, `build/g17-c-stage14/impl/case-space-sealed.md` `42f8bcb93d69ae7312e2efc8e5ef3e2ff7077bb1921cdfa536bb04826c58b63a`, `build/g17-c-stage14/impl/case-space-seal.txt` `0aae347f9d1fc475fe114aa9cd684d115d09432c8a0d6e680aec61eca2c70dde`, `build/g17-c-stage14/impl/r2/case-space-addendum.md` `011413116dec0dc551b3cec0fe8d5eff60865099130d29790469b925e765b141`, `build/g17-c-stage14/impl/r2/id-audit.json` `7efd686c9c10e14582f7681c6b8f80a178beeeb88adac754d63ed01b33512184`, `build/g17-c-stage14/review-p8-r1/report.md` `f992dc6b0ed8a857cd3400b0241b4c22e9197b109834721e0fb5e1912d87411e`, `build/g17-c-stage14/decisions-r1.json` `9a65ab22302c35af71a6d9cb5cf13b1c468017900b9efae544db62e7fefa4565`, `build/g17-c-stage14/decisions-r2.json` `4c999d2d32fb47f307613e4652ebf3bc13208cba62bdc6aaffa9328e0a0fa077`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_append_durability_crash.py `d0d220ab6107b4755ed3cd988468ff35c51e6bbe24a3d4348e49ca2df05b6b09`
  - docs/testing/g17-append-durability-cases.md `1dab2e2b58766f24e1464ec28f2d1741824bae8ede885207013d0e969ca883d8`

## 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — G17-C-STAGE14 구현 비작성자 검토 R1(rcy-claude-pb, root 배정 r151) / OPEN S0 0 · S1 0 · S2 0 · S3 1. stage-14 kill은 정확히 pcm 생성 뒤·journal open 직전에 떨어진다(원문 대조와 이미지 직접 확인). 새 6행은 LF·CRLF 6/6, 검토자 변이 3개도 모두 지정 단언에서 죽었다. p8 S3 3건은 봉인과 코드에서 닫혔고, 시험 파일 변경은 FIX-R25·R26과 겹치지 않는다. 남은 것은 사례 문서 하나다: §24.3이 C 분모는 고쳤지만, 그에 묶인 상위 계획 분모와 C ID 산식을 새로 적지 않았다(PB-C14-01). 검토자 판정이며 최종 승인 아님

# G17-C-STAGE14 구현 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r151. 작성자 p9, 초안 검토 p8, 이 검토 pB(작성자 아님) |
| 대상 | `build/g17-c-stage14/impl/report.md` `5eb27c49973c1a77`(REVIEW_READY 가벼운 게이트) |
| 봉인 | `impl/case-space-sealed.md` `42f8bcb9…`(seal 파일과 대조 OK) |
| 후보 | 시험 `tests/integration/test_append_durability_crash.py` LF `d0d220ab…`(BASE 대비 +42/−3, 확인), 사례 문서 `docs/testing/g17-append-durability-cases.md` LF `20143f6a…`(BASE bytes 접두 + §24, 확인) |
| diff | `impl/candidate.diff`를 BASE 원본에 적용하면 두 파일 모두 후보와 bytes가 같다(확인) |
| BASE | U2 R25 gate `813f35b`. 제품 변경 0 |

## 1. 지정 항목

### 1.1 stage-14 kill이 실제로 그 지점에서 일어나는가 — **성립**

**원문 대조(`813f35b`).**
- `ChunkWriter._open`(`chunks.py:407-420`)은 `audio.pcm` open(`:415`) 다음에 `blocks.jsonl` open(`:416`)을 한다.
  - `_open`은 `append`의 `write_fence(self.root, self.session_id)` 본문 안(`:473-478`)에서 불린다.
  - `_writers.add`는 두 open 뒤 `finally`에서 한다.
- `IOTrace.open`(`tests/unit/test_append_durability.py:110-118`)은 `"xb"`마다 다음 순서로 돈다.
  1. root mutex 보유를 단언한다.
  2. `open_hook(Path(path))`를 부른다.
  3. 원래 open을 한다.
  - `chunks.open_file`이 이 함수로 바뀌어 있으므로, hook 시점에 `audio.pcm`은 이미 있고(0 B) `blocks.jsonl`은 아직 없다.
- **child(후보 `:120-127`):** `open_cut`은 `blocks.jsonl`이 아니면 곧바로 돌아간다. 그다음 `freeze` 안에서 `armed`이고 `info['sequence'] == 1`일 때만 `checkpoint()`를 부른다. hook은 `stage == 14`에서만 건다.
  - `sequence`는 `append` hook이 원래 append 전에 기록한다(child `append`).
  - `armed`는 sequence 0 chunk가 모두 catalog된 뒤에만 켜진다.

**이미지 직접 확인(`runs/probe-image.json`).** 모듈의 `_checkpoint_attempt(…, 14)`로 실제 kill 이미지를 만들고, `sessions/` 아래 파일 전체를 나열했다.

| 트랙 | 대상 staging | sequence 0 | sequence-1 writer |
|---|---|---|---|
| 1 | `staging/<id>/audio.pcm` 0 B 하나뿐(`blocks.jsonl`·descriptor 없음) | `tracks/mic/…` 세 파일(pcm 8, journal 593, descriptor 498), synced·cataloged | mic 하나, `records []`, sync 0 |
| 2 | 같음 | mic·system 모두 세 파일, synced·cataloged | **mic 하나뿐**(system의 sequence-1 writer는 만들어지지 않음) |

- 소비자 한 thread가 cut에서 멈춘다는 봉인 §2(G17C14-R1-01 반영)와 맞는다.
- **검토자 변이 PB-M1**(cut을 `audio.pcm` 생성 직전으로 옮김 → 빈 staging 디렉터리)은 6행 모두 `assert_stage14_landing`의 `stat`에서 죽었다. 착지 단언이 "빈 디렉터리"와 "pcm만 있음"을 가른다.
- 작성자 MS14-4(journal 먼저)·MS14-5(journal open 뒤 cut)도 같은 착지 단언에서 죽는다(기록 대조).
- cut이 의존하는 `IOTrace.open`은 U2 경로 밖 파일(main blob `56f39ddd`)이다. 나중에 main이 hook 위치를 바꾸면 착지 단언이 잡는다(위 세 변이가 그 근거).

### 1.2 C 분모와 ID 식이 사례 문서와 맞는가 — **부분 성립(PB-C14-01)**

- **맞는 것:**
  - 시험 `C + C14`(`:283`, `:344`)의 ID `G17-C-001..084`
  - 봉인 §4 표와 §24.3 표: 079~084 = (1,14,kill)…(2,14,tear). 목록 순서와 같다.
  - C 계획 156 → 168, 17a 실행 78 → 84, 실제 kill 26 → 28, 모듈 node 122 → 128(작성자 실행과 내 수집 128이 같음)
- **맞지 않는 것:** PB-C14-01(§2)

### 1.3 새 6행 oracle의 독립성 — **성립(관찰 O-3)**

- **착지 단언:** child가 기록한 snapshot과 kill 뒤 디스크 사본으로만 판단한다. 복구 코드를 읽지 않는다.
- **복구 결과** `quarantined == 1`·`INVALID_STAGING` 1(1차·2차)과 청크 수 `{t: 1}`: 손 literal이다.
  - 청크 수 dict의 key는 `crash_expectations`가 트랙 수에서 손으로 만든 `("mic","system")[:tracks]`(`:291`)라 공허하지 않다.
- **덮어쓰기 0:** 복구 전에 시험이 읽은 bytes와 비교한다. 크기 0 `audio.pcm`의 존재도 함께 본다.
- **검토자 변이(각 단언이 따로 물리는지):**

  | 변이 | 주입 | 결과 | 실패 위치 |
  |---|---|---|---|
  | PB-M1 | 시험 cut을 `audio.pcm` 생성 직전으로 | 6 failed | `assert_stage14_landing`(`stat` FileNotFoundError) |
  | PB-M4 | 복구가 격리는 하되 `INVALID_STAGING` 경고를 빠뜨림 | 6 failed | `result["warnings"].count("INVALID_STAGING") == 1` |
  | PB-M5 | 2차 복구(세션 INTERRUPTED)가 journal 없는 staging을 건너뜀 | 6 failed | `again["quarantined"] == 1`(0 == 1) |

  - PB-M4는 MS14-1(격리·경고 둘 다 생략)이 가리던 "경고 단언의 독립 기여"를, PB-M5는 2차 복구 단언의 기여를 보인다.

### 1.4 p8 S3 3건이 봉인에서 닫혔는가 — **닫힘**

| 항목 | 봉인 | 코드 |
|---|---|---|
| G17C14-R1-01(2트랙 근거) | §2 결정성 2·§3 tracks 문장 정정, 착지 "sequence-1 writer 정확히 1개" | `assert_stage14_landing`의 `len(targets) == 1`과 docstring. 이미지에서 1·2트랙 모두 1개(§1.1) |
| G17C14-R1-02(persistence 무작동) | §3 "무작동, 균일성을 위해 둠, 판별력 기대 안 함" | §24.2에도 같은 문장 |
| G17C14-R1-03(`open_hook`) | §2 child hook | `:120-127`. `blocks.jsonl`을 `freeze` 전에 거르고, `stage == 14`에서만 건다. 기존 C 78행·T1-NEG 2행은 후보 모듈 128 통과(작성자 기록)로 바뀌지 않았다 |
| O-1 | MS14-1을 실현 가능한 정의로 바꾸고 새 단언 추가, MS14-2는 존재 확인 | 기록 대조: MS14-1 → `quarantined == 1`, MS14-2 → `read_bytes` |
| O-3 | MS14-4~6이 6행 모두 실패 | 기록 대조: 셋 다 `6 failed` |

- O-2(ID B안·append-only)는 root 결정 사항이었다. 봉인이 "root 별도 판정 없음, 권고안으로 봉인"이라고 적었으므로 root 확인이 남아 있다(O-1). PB-C14-01은 그 B안을 문서에 끝까지 반영하는 문제다.

### 1.5 U2 경로 파일 변경이 FIX-R25·R26과 겹치지 않는가 — **겹치지 않음**

- `tests/integration/test_append_durability_crash.py`는 U2 경로 집합 27개 안이다(`44fa342..813f35b`).
- blob은 R23 gate `4998604`와 R25 gate `813f35b`에서 같다(`c2e6946b`). FIX-R24·R25는 이 파일을 바꾸지 않았다.
  - FIX-R25 diff는 `test_append_fencing.py`·`test_deletion_history_races.py`·`test_seal_mutex.py` 셋이다(`build/g04-f3-hold-u2-implementation/fix-r25/diffs/`).
  - FIX-R25 후보의 이 파일은 `813f35b`와 bytes가 같다(확인).
- FIX-R26(decision-r35)은 `tests/ui/test_obs_aib_01_ui.py`·`tests/integration/test_unfinished_recovery.py` 둘이다(`fix-r26/nodes.json`, diff 두 개). 이 파일은 없다.
- 사례 문서는 U2 경로 밖이다(`44fa342`와 bytes 같음). `44fa342..2237acb`(GS-P07 사슬)도 두 파일을 바꾸지 않았다.
- 그래서 R26 gate가 이 파일 bytes를 바꾸지 않는 한, 후보 diff는 U2 공개 뒤 그대로 얹힌다.

## 2. 발견

### PB-C14-01 (S3) — §24.3이 C 분모만 고치고, 그에 묶인 상위 계획 분모와 C ID 산식을 새로 적지 않았다

- **사실:**
  - §6(`:133`)은 "구현 함수·생성기와 별개로 아래 산식으로 기대 ID 집합을 만든다"고 정한다. C 행은 `G17-C-001..156`, "모드2 × 트랙수2 × checkpoint13 × persistence3", 17a 78 / 17b 78이다(`:141`).
  - §6 합계는 **2,608 = 17a 1,164 + 17b 1,444**(`:151`)이고, §12·§13(`:385`·`:391`)과 §15.3(`:438-450`: 계획 1,164, crash 120)이 같은 수를 쓴다.
  - §7.2(`:252`)는 "실제 kill은 52행, 모델 모사는 104행"이라고 적는다.
  - 같은 문서의 F family는 모드가 바깥 축이다(17a = F001~021·F027~047, `:456`). 그 관례대로면 C의 17b는 `079..156`이다.
- **§24.3이 바꾼 것:** C 계획 156 → 168, 17a `001..084`, 17b `085..168`(예정), 17a 실행 78 → 84, kill 26 → 28
- **§24.3이 남긴 불일치:**
  1. 상위 계획 분모: 2,608 → 2,620, 17a 1,164 → 1,170, 17b 1,444 → 1,450. §15.3 crash 120 → 126, §7.2 kill 행 52 → 56, 모사 104 → 112. 어디에도 새 값이 없다. append-only(S14-D2)라 옛 표를 고치지 않으므로, 새 값을 대신 적을 곳은 §24뿐이다.
  2. ID 산식: §24.3이 쓴 "모드2 × 트랙2 × checkpoint14 × persistence3"은 개수 식일 뿐 ID 순서 식이 아니다.
     - 그 곱 순서로 ID를 매기면 (strict, 1트랙, C14, kill)은 `040`이다. 시험은 `079`를 준다.
     - §6의 산식으로 17a 기대 ID 집합을 만드는 감사(§16~§23의 `case-audit.json` 방식)는 079~084를 17b(batch C01·C02) ID로 읽어 "예상 밖 ID"로 셀 수 있다.
- **영향:** 시험 동작과 결과는 바뀌지 않는다. 사례 문서가 서로 다른 계획 합계를 동시에 갖고, 독립 ID 산식으로 재현할 수 없게 된다. root가 이번에 확인하라고 한 항목이다.
- **고칠 것(§24.3에 append):**
  - C의 ID 산식을 명시한다. 예: 17a C = `product(tracks, C01..C13, p)` → `001..078`, 그다음 `product(tracks, C14, p)` → `079..084`. 17b는 같은 모양을 84만큼 밀어서 쓰거나, "17b 단위가 정함"이라고 적는다.
  - 상위 분모 새 값을 적는다: 2,620 = 1,170 + 1,450, §15.3 crash 126, §7.2 kill 56 / 모사 112.
  - "§6·§7.2·§15.3의 해당 수는 §24.3이 대체한다"는 한 줄을 넣는다.
  - 봉인 §4의 "분모 변화"에 같은 내용을 추록으로 적는다(봉인본은 고치지 않음).

## 3. 관찰(차단 아님)

- **O-1:** S14-D1~3(B안 ID, append-only §24, 청크 수는 stage-14 6행만)은 root 판정 없이 권고안으로 봉인됐다. PB-C14-01을 고칠 때 root 확인을 함께 받는 편이 낫다.
- **O-2:** §24는 "C14"라는 이름만 쓴다. 시간 순서로는 §7.2의 C01(offer 수락 뒤 consume 전)과 C02(payload short write 중) 사이다. §7.2가 C01~C13을 시간 순서로 나열하므로, §24.2에 "시간상 C01과 C02 사이"를 한 줄 적으면 C13 뒤로 오해하지 않는다.
- **O-3:** `quarantined == 1`·`INVALID_STAGING`은 복구 코드를 읽어 정한 특성 고정 기대다(봉인 §5). 원본 보존·채택 0·보고라는 불변식과 맞으므로 받아들일 만하다. 다만 별도 계약 문구에서 나온 값은 아니다.
- **O-4:** 인접 상태 "staging 디렉터리만 있고 `audio.pcm` 없음"(mkdir 뒤 pcm open 전)은 행이 없다. T2 범위(pcm과 journal 사이) 밖이다. PB-M1이 그 이미지를 만들 수 있음을 보였으나, 그 상태의 복구 동작은 확인하지 않았다.

## 4. 실행(이 PC, `git archive 813f35b` + 후보 두 파일, import 출처 단언, L34 매번 확인)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| 새 6행 LF | 6 passed, 122 deselected(모듈 128) | `c14-lf` |
| 새 6행 CRLF | 6 passed, 122 deselected | `c14-crlf` |
| stage-14 이미지 직접 확인(1·2트랙) | §1.1 표 | `probe-image.json` |
| 검토자 변이 PB-M1·M4·M5 × 새 6행 | 셋 다 6 failed, 지정 단언 | `mut-pb-m1`, `mut-pb-m4`, `mut-pb-m5` |
| ruff check·format(시험 파일) | 통과 | `ruff.txt` |
| 작성자 기록 대조 | c14 6, BASE 모듈 122, 후보 128 LF·CRLF, MS14-1~6 각 6 failed·지정 위치 | `impl/runs/` |

- L34: 실행마다 RAM ≥ 8.8 GB, 커밋 ≥ 3.5 GB였다. pytest는 한 번에 하나씩 돌렸고, 각 실행은 4초 이하였다.
- **인프라(제품 무관):**
  - 기본 pytest 임시 폴더 `pytest-of-gangd`에 접근이 거부됐다. 그래서 `--basetemp`와 TEMP를 scratch로 돌렸다.
  - heredoc 안의 백슬래시가 줄어 첫 시도에서 PYTHONPATH가 어긋났다. import 출처 단언이 잡았고, 경로를 고쳐 다시 돌렸다.
- 도구: `tools/build.py`(`d9e81957`), `tools/run.sh`(`8a81b556`), `tools/probe_image.py`(`1c8a8c0d`)

## 5. 미검증

- 전체 suite·coverage(작성자 HEAVY 요청, L35 기간이라 지금은 돌리지 않음)
- 후보 모듈 전체(128 node)의 재실행. 작성자 기록만 대조했다.
- U2 R26 gate·공개 HEAD 위 재대조
- 실제 전원 차단의 파일 생성 순서(외부 게이트)

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/g17-c-stage14/review-pb-r1/`(보고서, checkpoint, runs, tools)과 scratchpad(끝나고 지움)뿐이다.

## 구현 재확인 R2(root 하위 검토자, pB 대행, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — G17-C-STAGE14 r2 비작성자 재확인(pB 대행, root 배정). r1 대비 사례 문서는 §24.3 안의 19줄 삽입 하나뿐이다. 판정 decisions-r1의 항목(C ID 산식, 2,620 = 1,170 + 1,450, §15.3 crash 126, §7.2 kill 56·모사 112, 대체 문장, 봉인 추록)이 모두 들어 있고 산술도 맞다. ID 산식은 시험이 실제로 매기는 84개 ID를 그대로 재현한다. 봉인본 해시와 시험 파일 bytes는 r1과 같다. PB-C14-01은 닫혔다. 검토자 판정이며 최종 승인이 아니다.

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 그대로 저장했다. 도구는 같은 폴더 `tools/a_diff.py`, `tools/a_ids.py`다.

# G17-C-STAGE14 r2 재확인(root 배정, pB 대행)

## 0. 입력

| 항목 | 내용 | 확인 |
| --- | --- | --- |
| pB R1 | `build/g17-c-stage14/review-pb-r1/report.md` `798899e67006c727…`(CHANGES_REQUESTED S3 1, PB-C14-01) | 해시 같음 |
| 판정 | `build/g17-c-stage14/decisions-r1.json` `9a65ab22302c35af…` | 해시 같음 |
| r2 보고 | `build/g17-c-stage14/impl/r2/report.md` `59b08e261bfe4248…`(작성 p9) | 해시 같음 |
| r1 문서 | `impl/candidate/docs/testing/g17-append-durability-cases.md` `20143f6a…`, blob `2e95108` | pB R1이 검토한 해시와 같음 |
| r2 문서 | `impl/r2/candidate/docs/testing/g17-append-durability-cases.md` `1dab2e2b58766f24…`, blob `93f8d9f447` | r2 보고와 같음 |
| 시험(r1) | `impl/candidate/tests/integration/test_append_durability_crash.py` `d0d220ab…`, blob `edacc830c9` | pB R1이 검토한 해시와 같음 |
| 봉인 | `impl/case-space-sealed.md` `42f8bcb93d69ae73…` | `case-space-seal.txt`에 적힌 해시와 같음 |
| BASE | `813f35b`(U2 R25 gate) | 그 문서가 r1·r2 두 문서의 bytes 접두와 같음 |

## 1. 확인 항목

### 1.1 r2 문서는 r1과 덧붙인 부분만 다르다 — 성립

- 줄 단위 difflib(`tools/a_diff.py`)로 비교했다.
  - 차이 opcode는 `insert` 하나다.
  - 위치는 r1 1132줄 뒤다. §24.3의 "봉인 대비 추록" 줄 뒤, §24.4 제목 앞이다.
  - 삽입은 19줄이다.
- `r1[:1132] + 삽입 19줄 + r1[1132:]`이 r2와 bytes까지 같다. r1의 다른 줄은 하나도 바뀌지 않았다.
- 형식:
  - CR은 r1·r2 모두 0개다(bytes에서 `b"\r"`로 셈).
  - 삽입한 줄에는 줄 끝 공백·탭이 없고, UTF-8로 디코드된다.
  - 파일은 개행으로 끝난다.
- BASE `813f35b`의 문서(`3055791c…`)는 r1과 r2 모두의 bytes 접두다. 그래서 r2 전체도 "BASE + §24 덧붙임"이라는 append-only(S14-D2)를 지킨다.

### 1.2 판정 항목이 모두 있고 산술이 맞다 — 성립

| 판정 항목 | r2 §24.3 | 확인 |
| --- | --- | --- |
| C ID 산식: 17a C = `product(tracks, C01..C13, p)` → 001..078, 이어서 `product(tracks, C14, p)` → 079..084 | 그대로 있다. 번호 식 `1 + 39·(t−1) + 3·(c−1) + p순번`과 `79 + 3·(t−1) + p순번`도 있다 | §1.3에서 시험과 대조 |
| 17b는 17b 단위가 정하거나 84만큼 민다 | "17b 단위가 정한다. 같은 모양이면 84만큼 밀어 `085..162`(C01..C13)·`163..168`(C14)" | 아래 |
| 새 합계 2,620 = 1,170 + 1,450 | 표에 있음 | 아래 다시 계산 |
| §15.3 crash 126 | 표에 있음 | 아래 다시 계산 |
| §7.2 kill 56 / 모사 112 | 표와 아래 줄에 있음 | 아래 다시 계산 |
| 대체 문장 | "§6·§7.2·§15.3의 해당 수는 §24.3이 대체한다." | 있음 |
| 봉인 추록(봉인본은 그대로) | `impl/r2/case-space-addendum.md` `011413116dec0dc5…` A(ID 산식)·B(상위 분모) | 아래 |

- **17b 이동:** 84만큼 민 범위를 다시 계산하면 085..168이고, 17a와 겹치는 ID는 0개다. §6 원래의 17b `079..156`은 079..084와 6개가 겹친다(다시 계산함). 그래서 "원래 범위를 쓰지 않는다"는 문장은 옳다.
- **봉인 추록:** 내용이 §24.3 삽입과 같다. 봉인본 해시는 그대로이고, 수정 시각 07:10도 r2(08:14)보다 앞이다.

**문서 자체의 표로 다시 계산한 값**

- **§6 표(14개 family 행을 따로 더함):**
  - F = 20+64+120+66+156+104+100+112+72+120+30+1,600+32+12 = **2,608**
  - 17a = 0+32+60+36+78+42+0+56+0+60+0+800+0+0 = **1,164**
  - 17b = 20+32+60+30+78+62+100+56+72+60+30+800+32+12 = **1,444**
  - 셋 다 문서의 합계 행과 같다.
  - C 행을 156(78/78)에서 168(84/84)로 바꾸면 **2,620 / 1,170 / 1,450**이고, 1,170 + 1,450 = 2,620이다.
  - 전체 식별 행(판정 밖에 추가한 행): 2,620 + 20 + 16 = 2,656. 맞다.
- **§7.2:**
  - 옛 값: kill 52 = 모드 2 × 트랙 2 × 13, 모사 104 = 52 × 2. 원문과 같다.
  - 14지점: kill 2 × 2 × 14 = **56**, 모사 56 × 2 = **112**.
  - 17b 몫 kill 28·모사 56도 맞다.
- **§15.3:**
  - 옛 값: unit 32(W) + fencing 152(D 60 + HB 36 + L 56) + crash 120(C 78 + F 42) + property 860(Q 60 + M 800) = 1,164. 원문과 같다.
  - C 84이면 crash = 84 + 42 = **126**, 합계 **1,170**이다.

### 1.3 ID 산식이 시험이 실제로 매기는 ID를 재현한다 — 성립

- **시험(r1 후보)의 ID 부여:**
  - `:280` `C = list(product((1, 2), range(1, 14), ("kill", "sync-prefix", "tear")))`
  - `:283` `C14 = list(product((1, 2), (14,), (...)))`
  - `:344` `parametrize(..., C + C14, ids=[f"G17-C-{i:03}" for i in range(1, 85)])`
  - 곧 `C + C14`의 i번째 원소가 `G17-C-i`가 된다. 위치로 짝짓는 방식이다.
- **독립 대조(`tools/a_ids.py`):**
  - 방법:
    1. 시험 파일을 AST로 읽었다.
    2. `C`·`C14` 대입문만 실행했다.
    3. `C + C14`를 쓰는 `parametrize`의 `ids` 식을 꺼내 84개 (ID → 행) 표를 만들었다.
  - 이 표를 두 표와 비교했다.
    - 문서의 번호 식으로 따로 만든 표
    - 문서의 product 문장을 그대로 옮긴 표
  - 결과: 두 비교 모두 같다. 누락 0, 예상 밖 0, 서로 다른 값 0이다.
  - 079..084는 (1,14,kill), (1,14,sync-prefix), (1,14,tear), (2,14,kill), (2,14,sync-prefix), (2,14,tear)다.
- **대조군:** 개수 식의 곱 순서(트랙 × checkpoint 1..14 × p)로 매기면 (1,14,kill)은 040이다. pB R1이 짚은 어긋남이 다시 계산해도 나오고, r2 산식은 그 어긋남을 없앤다.
- 작성자의 `impl/r2/id-audit.json`(`7efd686c…`, 누락·예상 밖·불일치 0)과 결과가 같다.

### 1.4 봉인 case-space 파일은 그대로다 — 성립

- `impl/case-space-sealed.md`의 sha256 `42f8bcb93d69ae7312e2efc8e5ef3e2ff7077bb1921cdfa536bb04826c58b63a`는 `impl/case-space-seal.txt`에 적힌 값과 같다.
- r2는 봉인본을 고치지 않고 별도 파일 `impl/r2/case-space-addendum.md`를 썼다.

### 1.5 시험 파일 bytes는 r1과 같다 — 성립

- r2 후보 폴더에는 사례 문서 하나만 있다.
- 시험 파일은 r1 후보 그대로다(sha256 `d0d220ab6107b475…`, blob `edacc830c9`). pB R1이 실행·검토한 해시와 같다.
- r2 보고가 말한 공개 집합(r1 시험 + r2 문서)과 맞는다. 시험 실행은 지시대로 하지 않았다.

### 1.6 r2 보고가 적은 해시 — 모두 같음

| 파일 | 해시 |
| --- | --- |
| r2 문서 | `1dab2e2b58766f24…`, blob `93f8d9f447` |
| 봉인 추록 | `011413116dec0dc5…` |
| `id-audit.json` | `7efd686c9c10e145…` |
| `r1-to-r2.diff` | `f71354d2aa8abbee…`(index `2e95108..93f8d9f`가 r1·r2 blob과 같다) |
| `base-to-r2-doc.diff` | `4661e11eeef2007a…` |

## 2. 발견

없음. PB-C14-01(S3)은 닫혔다.

## 3. 관찰(차단 아님)

- **O-1(문구):** §24.3은 "시험의 `C + C14` 순서(`enumerate(..., 1)`)"라고 적는다.
  - 실제 시험은 `ids=[... for i in range(1, 85)]`를 위치대로 짝짓는다. 결과는 1부터 세는 enumerate와 같으므로 산식의 정확성에는 영향이 없다.
  - `range(1, 85)`는 손으로 쓴 상한이다. 행이 늘었는데 상한을 고치지 않으면 pytest가 수집 단계에서 ids 길이 불일치로 멈춘다. 조용히 틀린 ID가 붙지는 않는다.
- **O-2(판정 밖 추가 두 가지):**
  - 내용:
    1. §6 전체 식별 행 2,644 → 2,656
    2. "§12·§13·§15.4 이후의 2,608·1,164는 당시 기록이라 고치지 않는다"는 문장
  - 둘 다 산술·사실이 맞고, 같은 절에 옛 값이 대체 표시 없이 남는 것을 막는다. 받아들일 만하다. 남길지는 root가 정한다.
- **O-3(§15.3의 남은 수):** 판정 항목이 아니고 차단 사유도 아니다.
  - "신규 4파일 실행 node 1,165"(= 1,164 + X-01): §18~§20의 범위 확장으로 이미 당시 기록이 된 값이다.
  - "26개 실제 kill": r1 §24.3의 "실제 kill 26 → 28"이 덮는다.
- **O-4(pB 관찰 승계):**
  - pB R1 O-2("C14는 시간상 C01과 C02 사이" 한 줄)는 r2에 반영되지 않았다(검색 0건). 판정 r1의 요구가 아니므로 열린 관찰로만 남긴다.
  - pB R1 O-1(S14-D1~3 root 확인)은 root의 일이다. r2는 B안 ID와 append-only를 전제로 쓰였다.

## 4. 실행과 도구

- 시험 실행은 지시대로 하지 않았다. 문서 diff, 해시, 산술, ID 대조만 했다.
- 도구(`tools/`):
  - `a_diff.py` `a9dc54d9…`: 줄 opcode, bytes 재구성, CR 셈
  - `a_ids.py` `6ed605bb…`: 시험 AST의 ID 표와 산식·product 문장 대조, 17b 이동, 대조군
- 인터프리터는 `.venv/Scripts/python.exe -I`다. 저장소에는 읽기 전용 Git 명령(`show`, `hash-object`, `diff --no-index`)만 썼다.

## 5. 미검증

- 시험 재실행. 시험 bytes가 r1과 같으므로 r1 실행 결과는 pB R1 기록을 따른다
- U2 R26 gate나 공개 HEAD 위에서 다시 대조하는 일
- 전체 suite·coverage(L35, 정확 commit CI)

## 6. 운영

- 하위 에이전트 0, Workflow 0, herdr 0, 네트워크 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 이 폴더의 `tools/`뿐이다. 보고서 .md 쓰기는 하네스가 거부해 root에 전문으로 넘겼다. scratchpad 임시 파일은 지웠다.
