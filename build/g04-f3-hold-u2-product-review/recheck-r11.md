**HOLD(U2P-R-12: R20·R21 gate CI 3.11 대기) — OPEN: S0 0 / S1 0 / S2 1 / S3 3.**
- **U2P-R-18:** CLOSED.
- **R19 (A):** 안전 논증은 수용한다. 독립 실측에서 R18 대비 차이는 정확히 판정이 수용한 한 가지뿐이다.
- **R19 E1·W, R20 분할:** 수용한다.
- **R20 (P):** 낡거나 교체된 index는 전체 검증을 거친다. 정적 반례 0건이고, MR20-P4 동치는 성립한다.
- **(보충) R21 T1:** 실제 손실을 덮지 않는다. 기록이 있는 writer의 journal·pcm 삭제(음성 대조 12행)는 R21 gate tree에서 모두 T1 단언으로 FAIL한다. 기록 0건 writer의 journal 결손은 받아들여지고 복구도 통과한다.
- **새 발견 S3 3건:**
  - U2P-R-19: safety §8 서술 정밀도
  - U2P-R-20: (P) 조건 2개의 행 공백(M-P9·M-P10 생존)
  - U2P-R-21: T1 단언을 고정하는 상시 음성 대조 행이 없다(단언을 지운 변이가 정규 120행을 통과할 수 있고, 내 대조 4행 중 2행에서는 그 단언이 유일한 방어)

G04-F3-HOLD-U2-PRODUCT-RECHECK-R11 비작성자 재확인이다(root 배정 r57).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R19·R20 작성자 rcy-claude-pa(w5:pA)가 아니다. D06 예외이며 자기 최종 승인은 0이다.
- **하위 에이전트:** 1개를 썼다(Agent 도구, (P) 적대적 정적 검토, `recheck-r11-evidence/p-review-sub.md` `5f6b565f…`). Workflow는 0이다. 결론은 원문과 내 변이 실행으로 확인한 것만 넣었다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 판정 `g04-f3-hold-u2-scope/decision-r20.json` | `22d25708…` |
| FIX-R19 보고 / FIX-R20 보고 | `4d4ab019…` / `678758e6…` |
| R20 spec `spec-exact24-r20.json` | `e0fa1e19…`(base ddbb909, 24파일) |
| R20 `_library_db.py` | `ca06e347…`(R19와 같음) |
| R20 `library.py` | `0c6ad96e…`(R19 `e8a381ca…` 대비 (P)) |
| R20 `safety.md` / `case-space.md` | (fix-r20) §7·§8 / §9 |
| R18 spec(비교용) | `6d958ba3…` |

## 판정 요약

| ID·항목 | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **HOLD** | 종결 근거는 R20 gate CI의 3.11 결과와 R19 gate의 G17-C-067~069(pA 분석 중)다. 로컬 근거(작성자 HEAVY: shard 47.3~48.8 s, 합계 191.3 s)는 인용만 했다 |
| U2P-R-18 | S3 | **CLOSED** | safety.md 63행이 세 판의 번호를 모두 적는다: "R17 `:860`·`:871`, R18 `:862`·`:873`, R19 `:883`·`:895`". R19 원문의 `_open` 두 `identity.check()`는 883·895행이다(grep, 882·894행은 새 `check_path`) |
| R19 (A) 결속 때만 조상 junction 거부 | — | **수용** | §1 |
| R19 E1 중복 `check_path` 제거 | — | **수용** | `safe_path`가 마지막에 `check_path(candidate)`를 부른다(`_safe.py` BASE 145행). 제거된 줄은 같은 경로를 다시 검사하던 순수 중복이다 |
| R19 W 두 번째 관측 restamp | — | **수용** | §2 |
| R20 (P) 관리 사전 검증 재사용 | — | **수용** | §3 |
| R20 depth-4 4-node 분할 | — | **수용** | §4 |
| **U2P-R-19** | S3 | OPEN | safety.md §8의 조건 목록·근거·'범위 밖' 서술이 코드보다 좁거나 부정확하다(§3.3) |
| **U2P-R-20** | S3 | OPEN | (P)에서 동작을 바꾸는 조건 2개(`memo.journal is None`, 현재 stamp stat 오류 → 재사용 안 함)에 행이 없다. 지운 변이 M-P9·M-P10이 작성자 행 14개를 모두 통과한다(§3.4) |

## 1. R19 (A): 사용 때 identity 확인 경량화

**코드**(diff 원문).
- `_DatabaseIdentity.check`는 `os.lstat(self.path)` 1회 → `_final_component(info)`(check_path의 구성요소 규칙: 링크·reparse, hard link, 특수 파일) → (dev, ino) 비교다.
- `_open`은 connect 앞(882)과 configure 뒤(894)에 `check_path(self.identity.path)`를 둔다.
- `identity.check()` 2회(883·895)는 그대로다.
- `read()`(119~123, owner 생성)는 `check_path` + `resolve(strict)` + stat으로 그대로다.

**독립 실측**(`probes/test_review_r11.py` `03896b5e…`, 실제 NTFS).
- `_DatabaseIdentity.read()` 뒤 경로를 바꾸고 사용 확인(`check`)과 결속 확인(`check_path`)을 각각 본다.
- 같은 모듈을 R18 tree와 R20 tree에서 돌렸다. 둘 다 7/7 PASS다(R18 행은 기록만 하고 use 단언은 하지 않는다).

| 사건 | R18 use | **R20 use** | 결속(`check_path`) |
|---|---|---|---|
| 그대로 | ok | ok | ok |
| 파일 교체(os.replace) | DATABASE_REPLACED | DATABASE_REPLACED | ok |
| hard link 추가 | ValidationError(Hard-linked) | ValidationError(Hard-linked) | 거부 |
| **조상 junction → 같은 파일** | ValidationError(reparse) | **ok** | 거부 |
| 조상 junction → 다른 파일 | ValidationError(reparse) | **DATABASE_REPLACED** | 거부 |
| 마지막 구성요소가 junction | ValidationError(reparse) | ValidationError(reparse) | 거부 |
| 삭제 | FileNotFoundError | FileNotFoundError | ok |

- **판단.** R18 대비 사용 시점 의미 변화는 "같은 파일을 가리키는 조상 junction"을 받아들이는 것 하나다. decision-r20 1_A가 수용한 바로 그것이다.
  - 같은 파일이므로 열린 handle과 결과가 달라질 일이 없다.
  - 결속 시점(`read`·`_open`)에서는 여전히 거부한다.
- **다른 파일을 가리키는 조상 redirection:** 오류 종류가 바뀐다(ValidationError → `_LaneError("DATABASE_REPLACED")`). 그래도 사용 시점에 거부된다. safety §7.2 "조상을 다른 파일로 돌리는 링크·reparse → (dev, ino) 변화로 거부"와 맞다.
- **도달 가능성:** 작성자 ID03(열린 동안 상위 rename이 PermissionError)과 내 r10 `rename-probe.json`(DB rename·replace·unlink·상위 폴더 rename 모두 거부)이 같은 결론이다. 제품 owner가 OPEN인 동안에는 이 표의 조상 사건을 만들 수 없다.
- **확인 횟수·위치:** r9 warm-pool GW probe를 R20에서 다시 돌렸다. k번째 확인 실패마다 fail-closed였고, 확인 수는 list_plain 4, list_fenced 13, get 11, chunks 13, audit 20으로 R17과 같다. safety §7.2 "횟수와 위치는 R18과 같다"를 독립 확인했다.
- **관찰:** connect 뒤 `check_path`(894)를 지운 내 변이 M-A6은 작성자 R19·R20 행과 내 r9·r11 probe 28개를 모두 통과했다. 이 검사가 따로 잡는 것은 "connect 창 안에 생긴 같은 파일 조상 junction"뿐이다. 다른 파일 redirection은 895의 (dev, ino)가 잡는다. 그래서 위 판단(같은 파일은 무해)과 같은 근거로 사실상 동치로 보고 발견으로 세지 않는다.

## 2. R19 E1·W

- **E1:** `_list_journal`에서 `safe_path(self.root, "deletion-journal")` 바로 뒤의 `check_path(journal)`를 뺐다. `safe_path`는 마지막에 `check_path(candidate)`를 부르므로(`_safe.py` 145행) 같은 경로를 두 번 검사하던 중복이다. 작성자 E1 행(안정 전 1회·안정 뒤 2회)과 MR19-E1 KILLED가 계수를 고정한다.
- **W:** `_writer_intent`의 두 번째 관측만 thread-local `_writer_revisit.on` 아래에서 `_journal_restamp()`(`os.stat(root / "deletion-journal")`, safe_path 없음)를 쓴다. flag는 `finally`에서 끈다.
  - 디렉터리 교체나 junction redirection은 (dev, ino, mtime)을 바꾸므로 cached-names 조건(`stamp == _intent_stamp`)이 깨진다. 그러면 목록 경로로 가고, 거기서 `safe_path`가 다시 전체를 검사한다.
  - 작성자 W1(검사 1회·표식 잔존 0)과 W2(두 관측 사이 `.tmp-` 게시를 봄)가 PASS이고, MR19-W1·W2가 KILLED다.

## 3. R20 (P): 관리 사전 검증 재사용

### 3.1 코드(R20 `library.py`, 원문 확인)

- **재사용 판단 `_verified_health_index()`(3244~3276):** 다음 중 하나라도 해당하면 None이다.
  - 기억 None
  - 닫힘
  - history 없음
  - 미안정
  - 내용 실패
  - **`memo.journal is None`**
  - `_intent_failure`
  - 세대 불일치
  - epoch 불일치
  - index 객체 불일치
  - stamp None, 또는 `_intent_stamp`와 다름
  - 현재 `_journal_stamp()`와 다름(stat 오류도 None)
- **생략 시점(3180~3184):** root(`self._mutex`) 안에서 판단한다. None이면 root 밖에서 기존 `_journal_prefetch(fresh=True)`다.
- **결정 시점(3212~3218, D/C 구간 = 같은 `self._mutex`):** `self._verified_health_index() is verified`, `verified.journal is not None`, 이 세션 세대 == `known.journal_generation`이다. 아니면 HISTORY_UNAVAILABLE이다.
- **기억 기록:** 비캡처 최상위 호출이 fresh 관측을 `_accept_observation`으로 받아들인 직후(3224)뿐이다.

### 3.2 "낡거나 교체된 index는 전체 검증을 거친다" — 성립

하위 검토가 반례 0건이라고 보고했고, 나는 다음을 원문으로 확인했다.
- **조건 필드는 단조다.** `_history_version`은 `+= 1`만 있다(5213 등). 그래서 무효가 된 기억은 되살아나지 않는다.
- **journal 쓰기는 `_publish_intent` 하나다.** 5229행 쓰기 전에 5213행 `_history_version += 1`이 있고, 메모리 index 제자리 수정(5247)도 그 뒤다. 따라서 프로토콜 안의 모든 journal 변화는 세대 조건으로 막힌다.
- **작성자 P2~P7:** stamp·세대·미안정·다른 게시·객체 교체·판단과 결정 사이 교체가 모두 전체 검증 또는 거부로 가는 것을 R20 tree에서 LF·CRLF로 다시 돌렸고 PASS다. P8은 재사용 경로의 세션 세대 비교다.
- **MR20-P4(epoch 조건 제거) 동치:** 성립한다. `_published_observation`을 쓰는 곳은 740·1104·5227·5658행이다.
  - 740·1104·5658은 index 객체를 바꾼다.
  - 5227은 같은 함수 첫머리 5213의 세대 증가가 막는다.
  - 서술 문제는 §3.3에 적었다.
- **BASE 대비:** 재사용 경로의 수락 조건은 BASE 관리 health(`job_authority`: 본문·목록 없이 stamp·authority만)보다 엄격하다(하위 §3). 본문을 읽는 빈도는 BASE(0회)와 R19(매회) 사이다. 게시 주기마다 첫 관리 health가 fresh로 1회 읽는다.

### 3.3 U2P-R-19 · S3 OPEN — safety.md §8 서술 정밀도

1. **조건 목록 누락:** §8.1 목록에 코드의 `memo.journal is None`(3262)이 없다. 이 조건은 동작을 바꾼다(§3.4).
2. **사건표 근거:**
   - §8.2 278행은 게시 경로로 `_set_index`를 든다. 그러나 R19·R20 `library.py`에는 이 함수가 없다(grep 0, BASE 937행에만 있음).
   - "새 index 객체(740, 1104, 5656행)"의 1104는 `_published_observation` 대입 줄이다. 객체 대입은 1106이다.
   - "journal 쓰기로 stamp가 바뀐다(5227행)"도 부정확하다. 5227 경로는 index를 같은 객체로 제자리 수정한다(5247). 파일 시스템과 무관하게 막는 것은 5213의 세대 증가다.
3. **'범위 밖'이 실제보다 좁다:** 문서는 "stamp를 바꾸지 않는 본문 제자리 수정"만 든다. 실제로 재사용이 받아들이는 범위는 "최종 디렉터리 (dev, ino, mtime)이 같은 모든 외부 변화"다. 항목 추가·삭제 뒤 `os.utime`으로 mtime을 되돌린 경우나, 디렉터리를 바꿨다 되돌린 경우가 포함된다.
   - 이는 BASE 관리 health의 범위와 같다. BASE 시험 GS11-A(`tests/integration/test_deletion_history_authority.py` 208·273·307행, "explicit unnotified window")가 이미 고정하고 있다.
   - `_index_current`보다 GS11-A를 기준으로 드는 편이 정확하다(BASE 관리 health는 `_index_current`를 쓰지 않는다).
- **제안:** §8.1에 3262 조건을 더하고, §8.2의 세 근거를 고치고, '범위 밖'을 위 범위와 GS11-A 인용으로 바꾼다. 코드 변경은 필요 없다.

### 3.4 U2P-R-20 · S3 OPEN — 동작을 바꾸는 조건 2개의 행 공백

| 조건 | 지웠을 때(정적) | 내 변이(R20 tree, 작성자 R19·R20 행 14개) |
|---|---|---|
| 3262 `memo.journal is None` | 본문 읽기 중 일시 OSError가 나면 1047~1049행에서 journal None·stamp S인 관측이 되어 수락된다. 이 조건이 없으면 그 기억이 재사용 쪽으로 가서 3216에서 매번 HISTORY_UNAVAILABLE이다. 다른 게시나 세대 변화가 올 때까지 일시 오류가 지속 거부로 굳는다(가용성) | **M-P9 생존**(14/14 PASS) |
| 3271~3275 현재 stamp의 stat 오류 → None | stat이 OSError·ValueError를 내면 3181(try 밖)에서 `_health_authority` 밖으로 분류 없이 나간다. 지금은 fresh 경로로 가서 HISTORY_UNAVAILABLE로 분류된다 | **M-P10 생존**(14/14 PASS) |

- 두 경우 모두 fail-open은 아니다. 각각 가용성 문제와 오류 분류 문제다. 그래도 조건이 지키는 동작을 고정하는 행이 없다.
- **제안:**
  - P9 행: 기억을 만든 fresh 관측에서 `_read_journal`이 OSError를 한 번 낸다. 다음 호출이 전체 검증으로 가서(1/1/2) 회복하는지 단언한다.
  - P10 행: 재사용 판단의 `_journal_stamp()`가 OSError를 한 번 낸다. 결과가 분류된 HISTORY_UNAVAILABLE 또는 전체 검증인지 단언한다.
  - 하위 검토가 든 나머지 7개 조건은 제품 경로상 중복이라 동치이므로 발견으로 세지 않는다.

### 3.5 관찰(발견 아님)

- 재사용 경로는 판단과 결정 사이의 **모든** 게시에서 거부한다. R19 fresh 경로는 더 이른 epoch의 게시를 허용했다(1098). 그래서 관리 health 3개 이상이 동시에 돌면 HISTORY_UNAVAILABLE이 나는 창이 조금 넓다. fail closed이고 다음 호출에서 회복한다.
- `_health_verified`는 직전 journal dict를 붙잡는다. verify가 root 밖에서 하려던 해제가 다음 기억 교체(root 안)로 미뤄진다. close는 기억을 비우지 않는다(객체 수거 때 해제). 안전과는 무관하며 측정하지 않았다.
- P4는 첫 관측이 2.5 s 안에 끝나야 의도대로 미안정이 된다. 느린 runner에서는 거짓 실패할 수 있다(거짓 통과는 아니다).

## 4. R20 depth-4 4-node 분할

- **diff 원문:** `trace_indexes(4, k) = indexes[k::4]`이고, node ID는 `G05-TRACE-depth-4-shard-{k+1}of4`다. 다음은 그대로다.
  - 모델과 행마다 하는 불변식 검사
  - worker의 `wait(600)`
  - 실행 ID 대조(`executed == sorted(TRACE_IDS[index] for index in indexes)`)
  - 분모 시험
- shard 크기 검사만 `len(indexes)`로 바뀌었다.
- **census `test_depth4_shards_partition_the_depth`:** [601, 600, 600, 600], 합집합 2,401, 중복 0, ID 순서 고정이다. 내 실행에서 LF·CRLF PASS였고, depth-0~2와 분모 시험도 PASS다.
- **판단:** decision-r20 3_split("한도 증가가 아니라 node당 작업량")과 맞다. node마다 600 s 한도를 갖는 것은 판정이 수용한 성격이다.
- depth-4 shard 본 실행은 HEAVY라 돌리지 않았다. 작성자 HEAVY 결과(4/4 PASS, 47.3~48.8 s)를 인용한다.

## 5. 실행 기록

**실행 방식.** 사본마다 1회, retry 0이다.
- BASE는 `git archive ddbb909`다(blob 대조).
- 그 위에 R20 정확 24 LF overlay(비교용은 R18 23)를 얹었다. CRLF는 `.py`만 바꿨다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 차단을 썼다.
- TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r11\`다.
- 메모리 gate는 RAM 8·커밋 3이다(시작 RAM 14.5 GB, 커밋 10.5 GB). 동시 시험 프로세스는 1개다.

| 실행 | 선택 | 결과 | wall(s) |
|---|---|---|---:|
| all-r20-lf / crlf | 작성자 R19 6 + R20 P1~P8 + property light 5 + r11 7 + r10 3 + r9 7 + r8 57 = 93 | 93/93 / 93/93 | 35.9 / 34.7 |
| r11-r18-lf | r11 7(R18 tree) | 7/7 | 4.7 |
| mut-M-A6 | 작성자 14 + r11 7 + r9 7 | 28/28(생존, §1 관찰) | 13.1 |
| mut-M-P9 / M-P10 | 작성자 14 | 14/14 / 14/14(생존, U2P-R-20) | 7.5 / 6.3 |
| gs02-r20-crlf | 원 GS02 harness 8 | 8/8 | 97.9 |

- **도구:** `prepare.py` `12c766e1…`, `runner.py` `3fb27082…`, `probes/test_review_r11.py` `03896b5e…`
- **보존:** `retained/`(identity·GW·EXPLAIN 관측), 실행별 `phases.jsonl`·`results.xml`·`audit.json`
- **정리:** 사본 tree와 TEMP는 지웠다.
- **변이 실행 분류:** 3개, 각 15 s 안이다. 작성자 R18~R20 변이와 같은 가벼운 규모로 보고 HEAVY 요청 없이 돌렸다. root가 받아들이지 않으면 참고로 써 달라.
- **도구 오류:** prepare 편집 중 heredoc이 `\n`을 실제 줄바꿈으로 바꿔 SyntaxError가 났다(실행 전). Edit 도구로 고쳤다.

## 6. 미실행·한계

- depth-4 shard 본 실행, 전체 suite, coverage는 돌리지 않았다(HEAVY, root·작성자 소관). 3.11 실행, 원격 CI, G17-C-067~069의 원인 분석 자체는 다루지 않았다(그 결론인 T1 시험 수정은 §7 보충에서 판정했다).
- (A)의 POSIX 경로, 네트워크 드라이브, 3.11의 `os.lstat` 경로는 실측하지 않았다. 실측은 Windows 11 로컬 NTFS, Python 3.13.1이다.
- (P) 반례 탐색은 하위 에이전트의 정적 검토와 내 원문 확인이다. 실제 thread 경합 행은 돌리지 않았다.
- 쓰기 범위는 이 문서, `recheck-r11-evidence/`, C: TEMP다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.

## 7. 보충 — R21 T1(root 대기 입력, decision-r21 `4030645f…`)

**대상.**
- FIX-R21 보고 `fix-r21/report.md` `dfcf3c59…`, 분석 `analysis.md` `d8bee15f…`
- 판정 T1 채택(T2는 후속 G17-C-STAGE14)
- R21 정확 25파일 gate `18f9ca0204717d00c0da17ba08d4e95248a672d6`(parent ddbb909). gate의 `tests/integration/test_append_durability_crash.py` LF `b8792d15…`는 후보와 같다.

**T1 diff(6줄, `fix-r21/g17.diff`).** writer 폴더에 `audio.pcm`이나 `blocks.jsonl`이 없으면 `assert info["records"] == []` 뒤 `continue`한다. 그 writer는 기대 sequence를 내지 않는다.
- `records`는 자식 프로세스의 계측 writer가 journal 기록을 쓸 때마다 남긴 값이다(시험 69·96행). 파일을 읽어 만든 값이 아니다.
- 따라서 "snapshot 때 journal에 기록이 있었던 writer"의 결손은 이 단언으로 FAIL한다.
- journal을 아예 만들지 못하는 제품 회귀는 그 track의 기대가 비어 뒤쪽 `assert values in ([0], [0, 1])`에서 FAIL한다.

**독립 대조**(`probes/g17_t1_tail.py` `f4fa66c1…`, `prepare_t1.py` `e85d3645…`).
- 방식: gate 시험 모듈을 바이트 그대로 복사한 변형에 행을 덧붙였다. 덧붙인 행은 `shutil.copytree` 직후 한 writer의 파일 하나를 지우고, **바꾸지 않은 원 행 함수**를 그대로 부른다.
- 사례: (1 track, stage 5, kill), (2, 10, kill), (2, 13, sync-prefix), (2, 7, tear)
- tree: R21 gate archive(blob 대조)

| 손상 | R21 gate(T1) LF·CRLF | T1의 `records == []`를 지운 변이 |
|---|---|---|
| 첫 기록 writer의 journal 삭제(4) | **4/4 FAIL**, 모두 `assert info["records"] == []` | 4/4 FAIL(뒤쪽 `values in ([0], [0, 1])`) |
| 첫 기록 writer의 pcm 삭제(4) | **4/4 FAIL**, T1 단언 | 4/4 FAIL(뒤쪽 단언) |
| **마지막 기록 writer**의 journal 삭제(4) | **4/4 FAIL**, T1 단언 | **2/4만 FAIL**(1t-s5: `values`, 2t-s13: `actual in allowed`). **2t-s10-kill·2t-s7-tear는 통과**: 손실이 다른 어느 단언에도 걸리지 않는다 |
| 기록 0건 writer의 journal 삭제(4) | 4/4 PASS(해당 writer가 있는 2사례는 staging writer 1개씩 삭제 뒤 복구 통과, 없는 2사례는 손상 0) | 4/4 PASS |
| 원 행 G17-C-067·068·069 | 3/3 PASS(로컬에서는 경쟁이 나지 않을 수 있음) | — |

- 위 표의 "FAIL"은 대조가 기대대로 실패를 냈다는 뜻이다. 대조 행 자체는 PASS로 셌다.
- 실행 기록: 대조 시험 결과 LF 19/19·CRLF 19/19, 변이 tree에서는 대조 14/16(변이를 잡은 2행이 FAIL), wall 각 11~13 s

**판단.**
- T1은 실제 손실을 덮지 않는다. 손실이 있으면 기록이 있는 writer의 파일 결손은 반드시 T1 단언으로 FAIL한다.
- 받아들이는 것은 snapshot 때 journal 기록이 0건인 writer의 결손뿐이다. 그 writer의 데이터는 snapshot 기준으로 내구 보장 대상이 아니다(기존 `records` 경계와 같은 원리).

### U2P-R-21 · S3 OPEN — T1 단언을 고정하는 상시 음성 대조 행이 없음

- T1 분기는 경쟁이 날 때만 실행된다(작성자 보고 §3-1).
- 그래서 정규 120행에서는 `assert info["records"] == []`를 지운 회귀가 검출되지 않을 수 있다. 내 대조에서 그 단언이 없으면 마지막 기록 writer의 journal 손실 2/4가 통과했다. 이 단언이 그 경우의 유일한 방어라는 뜻이다.
- **제안:** T2(G17-C-STAGE14, decision-r21 후속)에 결정적 음성 대조 행을 포함한다. 기록이 있는 writer의 journal이나 pcm을 지운 이미지가 T1 단언에서 FAIL하는지 단언하는 행이다. 또는 T1 단계에서 위 대조와 같은 상시 행을 1개 더한다. 시험만 바뀐다.

**보충 범위 밖:** R21 gate의 원격 CI 3.11 결과(U2P-R-12 판단 자료), T2 구현, 3.11에서 두 파일 생성 사이 창의 실측
