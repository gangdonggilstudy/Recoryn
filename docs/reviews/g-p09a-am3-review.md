# G-P09a AM-3 G09 사례 문서 줄 근거 재고정 검토

이 문서는 비작성자 검토 보고 둘을 바이트 그대로 싣는다(원문 모두 LF). 둘 다 G-P09a 착수 묶음 (a)(b)를 본 root 하위 검토자(R1과 R2는 같은 검토자)의 반환 본문을 root가 저장한 사본이다(`build/g-p09a-start/review-root-r1/report.md`, `build/g-p09a-start/review-root-r2/report.md`). 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·지적 ID·권고·해시는 반환 본문 그대로이며 근거 서술은 요지만 옮겼다(각 원문 머리의 'root 저장 메모'). 실린 bytes는 판정 r5·r6이 입력으로 적은 sha(`f057d79fc21997a3`, `ccbd100aba5eba0e`)와 같다. 검토자는 작성자가 아니지만 작성자와 같은 모델(Claude)이므로 D06 예외의 같은 모델 비작성자 검토이고, 최종 승인이 아니다. 작성자 rcy-claude-pa(pA)의 보고 둘(r1 `build/g-p09a-start/report.md`, r2 `build/g-p09a-start/r2/report.md`)은 싣지 않고 아래에 요지와 sha를 적는다.

이 commit은 G-P09a 계약 판정 D-8·D-10(`build/g-p09a-contract/decisions-r1.json`·`decisions-r2.json`)의 AM-3이다. `docs/testing/g09-migration-backup-cases.md` 끝에 절 'G09a AM-3: U2 공개 뒤 줄 근거 재고정(문서 전용, append 전용)'을 덧붙인다. 정본 327~329·350·354·409행이 옛 tree(`6072ef1`, `494342a`, 이 저장소에서 풀리지 않는 `840f5961`)의 줄로 인용한 근거를, 이 commit의 부모 `22efcfb`의 줄로 다시 적고 그 tree를 판독한 사실을 적는다. 부모에는 U2 공개 commit `d11b5ae`가 들어 있다. 원 문장과 원 줄 근거는 고치지 않으며, 규칙과 기대도 바뀌지 않는다. 제품·시험 변경과 시험 실행은 0이다. 절의 마지막 문단은 a-1(`schema.py`의 형식 판정)이 409의 줄 근거에 기대지 않는다고 적는다(판정 D-10).

절은 pA의 template(`section.template.md` `6100b4c1fc09ceea`)을 검토된 도구 `make_am3.py`(`5ab31148d86b7916`)의 `--base <부모>`로 해석한 것이다. 도구는 r1 묶음이 `5a18f79` 판에서 손으로 읽은 인용 범위 27개(`src/recoryn/storage/library.py`·`src/recoryn/app/recording.py`·`src/recoryn/storage/_coordination.py`·`src/recoryn/storage/deletion_history.py`·`src/recoryn/security/_core.py`·`src/recoryn/security/consent.py`)를 두 blob의 줄 diff로 부모 판에 옮기고, 범위가 한 같은 블록 안에서 폭을 지키지 못하면 멈춘다(STOP). 이 공개 생성기는 그 도구를 바꾸지 않고 돌렸다. template만 자기 출력 폴더로 복사했고, 도구는 그 폴더에만 썼다.

착수 묶음 검토 R2 §2는 RR1-02를 닫으며 공개 조건 하나를 남겼다. 실제 parent로 다시 만들고 `build.json.base`가 parent와 같은지 확인하는 것이다. R2는 parent 셋(`42e23f4`, `4eea3ec`, `dd16430`)의 기대 section·candidate 해시를 표로 적었고, 그 값은 메모리 안 해석값이라 미검증이라고 적었다. 판정 r6은 그 조건과 354행 '마지막 변경' SHA 확인을, 판정 r9는 부모를 C4-DOCS -r2 `22efcfb`로 정했다. 이 부모는 R2의 표에 없다. 그래서 이 생성기는 다음을 확인했다.

- 도구 재현: 같은 도구로 r2 디스크 build(BASE `b14bf09`)를 다시 만들면 section·base·candidate·`am3.diff`·`build.json` 다섯이 검토된 bytes와 같다(section `730dbe2e`, candidate `d1c5d5bb`, build.json `1c82c1f6`).
- R2 표: 표의 세 parent를 같은 도구로 다시 만들면 STOP 0이고, 기대 해시 여섯이 모두 맞는다(`42e23f4` section `c89bfcadca03b3b0` · candidate `c0d29c05788bc87b`)(`4eea3ec` section `6462bd8cd805f4b4` · candidate `226972c8be461af7`)(`dd16430` section `1884f51b411b1997` · candidate `0724fe0e2b9e94d7`). `4eea3ec`·`dd16430`에서 `recording.py` 범위가 351-357 / 416-419 / 1225-1231로 바뀐다는 R2의 기록도 맞다.
- 부모 `22efcfb`: `42e23f4` 위에서 C4-DOCS 문서 셋(`docs/implementation/product-results.md`, `docs/implementation/release-checklist.md`, `docs/reviews/c4-release-refresh-review.md`)만 바꾼 commit이다. 인용한 src 여섯 파일과 사례 문서 blob(`7b2680e0`)이 `42e23f4`와 같다. 그래서 부모 build의 범위 대응은 `42e23f4` build와 같고, 절은 `42e23f4` 절에서 BASE id `42e23f4` 3곳을 `22efcfb`로 바꾼 것과 bytes가 같다. `build.json.base`는 `22efcfb`다. 후보는 부모 문서 bytes 전체 + `"\n"` + 절이고, 부모 대비 +29/−0줄(순수 덧붙임)이다. 절 sha는 `b7eb544de77b6d97`, 후보 sha는 `a27a862476659ada`다.
- 절이 적은 부모 사실: `d11b5ae`가 부모의 조상이다. `6072ef1`·`494342a`는 `d11b5ae`보다 앞이고, `840f5961`은 이 저장소에서 풀리지 않는다. 354행의 '두 파일의 마지막 변경 `30703fe`·`234dd31`'은 부모에서 `git log -1`로 `src/recoryn/security/_core.py` `30703fe`, `src/recoryn/security/consent.py` `234dd31`이다(판정 r6). a-1 관계 문단이 든 `tests/fixtures/g09_schema_v1.json`은 부모에 있다. 부모 정본 327~329·350·354행의 원 근거 문구는 절의 '원 근거' 열과 같다.
- 읽는 쪽: 부모의 `src`·`tests`·`scripts`·`packaging`·`.github`에서 사례 문서나 `docs/reviews`를 이름으로 읽는 파일은 없다.

작성은 pA다. r1 묶음(root 배정 r252, `report.md` `cc523db1`, 추록 `addendum.md` `02c3ec32`)은 계약 추록 A1, 재고정 표, AM-3 문서 후보를 냈다. 판정 r4는 AM-6을 빼고 최소 AM-3을 사슬 위 문서 전용 commit으로 공개하기로 했다. 검토 R1은 CHANGES_REQUESTED, S2 2 / S3 7이다. AM-3에 걸린 것은 RR1-02(S2: 절과 추록의 기준이 main `5a18f79`·공개 대기 `b14bf09`로 낡았고 BASE가 고정값), RR1-08(S3: 354행 callback 세 갈래 문구), RR1-10(S4, 선택)이다. 판정 r5는 RR1-02를 닫은 뒤 짧은 재확인을 거쳐 공개하게 했다. r2 추록(root 배정 r256, `r2/report.md` `fbc546c3`)은 template과 `--base` 인자로 도구를 다시 쓰고, 관계 문단에서 main에 없는 SHA를 빼고, 354행 세 갈래(True 거부 303-304, None은 `_durable_check` 305-306, False는 건너뜀)를 적었다. 재확인 R2는 ACCEPTABLE, S3 1이다. RR1-01·02·05·07·08이 닫혔고 RR1-10은 처리됐다. 남은 RR2-01(S3)은 a-2 회귀 추가 규칙이라 AM-3과 무관하다. 판정 r6은 착수 묶음을 받고 AM-3의 공개 조건을 적었다.

R2의 S4 제안 가운데 AM-3에 닿는 것은 둘이다. 354행에 '곧 `!= 1` 형식 검사도 건너뛴다'는 한 구절을 보강하자는 것과, 경로 옆에 해시를 두자는 것이다. 이 공개는 검토된 template bytes를 그대로 쓰므로 둘 다 반영하지 않았다. 판정 r6은 S4를 선택 제안으로 기록했다.

- 검토자와 작성자: 실린 두 보고의 검토자(root 하위 에이전트)는 이 단위의 작성자가 아니고, 작성자 pA는 검토하지 않았다. 모두 Claude이므로 D06 예외이며 최종 승인이 아니다. 이 공개 생성기의 위 확인은 검토가 아니라 공개 전 확인이다.
- 실행 범위: 이 단위는 문서만 다룬다. pA의 두 보고와 두 검토 모두 시험 실행 0이다. '확인한 사실' 열은 코드 판독이고, R1은 `b14bf09` 코드와 327·328·329·350·354·409를 대조했다. 부모와 `42e23f4`·`b14bf09`의 인용 src bytes가 같으므로 그 판독은 부모에도 그대로다. 이 commit의 정확한 tree 위 실행은 이 commit의 CI가 처음이다.
- 미검증: 이 정확한 tree의 시험 실행(CI 몫), '확인한 사실' 열의 실행 관측(판독만), R2 S4 두 제안, 실사용자 DB와 장치.
- 공개 순서(판정 r9): main `42e23f4` → C4-DOCS -r2 `22efcfb` → 이 AM-3 → G-P09a a-1(같은 사례 문서 끝에 a-1 절을 덧붙인다) → C4-LOCK.

- 착수 묶음 비작성자 검토 R1(root 하위 검토자, CHANGES_REQUESTED S2 2 / S3 7, root 저장 사본): `build/g-p09a-start/review-root-r1/report.md` SHA256 `f057d79fc21997a341d2f95d2e16c44966224983f2850516273ce54594007532`.
- 착수 묶음 추록 r2 재확인 R2(R1과 같은 검토자, ACCEPTABLE S3 1, root 저장 사본): `build/g-p09a-start/review-root-r2/report.md` SHA256 `ccbd100aba5eba0e4e7864dca2c773f46471edc1587522d37ed1fac717343a16`.
- 작성자 보고·도구·후보(pA): `build/g-p09a-start/r2/addendum-r2.md` `029ea37b4f58a43581e67a506db9e101a34f2aea76312c9e3070deecf047486b`, `build/g-p09a-start/r2/tools/repin.py` `cf0194f07147d191a3409f7c35c47ae729d0e90f2b91383453b1a94569fbf832`, `build/g-p09a-start/r2/tools/make_am3.py` `5ab31148d86b791661e3031ae3044ffd67d442f530021597e1e0a8140703c14c`, `build/g-p09a-start/r2/work/repin.md` `6a7714c785fc350e60f7238192a6284e382534c6d76a90de0c1eb58d623d8830`, `build/g-p09a-start/r2/work/repin.json` `f39e0f1be1d007e49e7577581ec047a49b9c3764de1bb36362d73837fe0cad5a`, `build/g-p09a-start/r2/am3/section.template.md` `6100b4c1fc09ceea509ef3c371c1869aa999979348381e5fec35dbbcfcf24af2`, `build/g-p09a-start/r2/am3/section.md` `730dbe2e85137a2498d23dac9582861d51b3be8a0e8d0d17706c14f3fe39a4a1`, `build/g-p09a-start/r2/am3/base.md` `0c85b948eafead448fc0a191ec8453bda5485d12acc141bc8c12ea96f63e624e`, `build/g-p09a-start/r2/am3/candidate/docs/testing/g09-migration-backup-cases.md` `d1c5d5bb91a3c12d821f4b7f5d15b92e3be24fff3e0d916c2256e8350345f9bf`, `build/g-p09a-start/r2/am3/am3.diff` `f93c46af4c3d2f62d7dcd265314b76f40dae69335c3b1142c647deea32c2ecb2`, `build/g-p09a-start/r2/am3/build.json` `1c82c1f6c7ea9667454a8abec0eb0bfb82ce3014659d287b72d0eb08ebf257a1`, `build/g-p09a-start/report.md` `cc523db13eec9b95c0a275635d26226273a946198db01e76a5deec4e906602e6`, `build/g-p09a-start/addendum.md` `02c3ec32256c90b0526c700e4d98e26ef4e8970176e6eb64d0b33e80458cbf96`, `build/g-p09a-start/r2/report.md` `fbc546c314163368059121433c657180f5787059a3b4aaabf7d7dd365b704b85`, `build/g-p09a-start/r2/sha256.txt` `7bbb545946c93d6fe641c8e5fc76762f9ec19b6bb046dd185cdde176396dd8a4`.
- 판정: `build/g-p09a-contract/decisions-r1.json` `25e4634be78f5374d723156d2ea46be4da044f01f08fc927b5f5d21a66593c7d`, `build/g-p09a-contract/decisions-r2.json` `ecafdabb3b8821d99cc33500a508b9b2bec0ef8cc6de78e64bbad320ee6a768d`, `build/g-p09a-contract/decisions-r3.json` `427b9f8e9f3a9edbe8070aa87c76ddb52c247d9a580514c4e59834d2ee649dc3`, `build/g-p09a-contract/decisions-r4.json` `5b8bcb55d0a5cb9ff4d6f6e91278fa1940a8d75bb3f8e0d8242ce448c8bf593e`, `build/g-p09a-contract/decisions-r5.json` `710b8417d59746ad4f4b68707b6b3eb06dbdf6790f8ca0144393c094bb98e117`, `build/g-p09a-contract/decisions-r6.json` `55e5ef4c593e0df46ba840ce0289d3632ed012488e49c87dd6aaf44b9f773054`, `build/g-p09a-contract/decisions-r9.json` `771fbf70dd7125de0ffda77720a85889b3946f8be49c585dd502391188156743`.
- 공개 파일(이 commit, LF SHA256):
  - docs/testing/g09-migration-backup-cases.md `a27a862476659ada9ea87d663f834aa221d0d163d97125287b0b7f54f957bcca`

## 착수 묶음 비작성자 검토 R1(root 하위 검토자, CHANGES_REQUESTED S2 2 / S3 7, root 저장 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 7

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적 ID·권고는 반환 본문 그대로이고 §1·§2·§3의 근거 서술은 요지만 옮겼다. 검토자는 파일을 쓰지 않았다(시험 실행 0). root 판정은 `build/g-p09a-contract/decisions-r5.json`이다.

# G-P09a 착수 묶음 (a)(b) 비작성자 검토 R1(root 하위 에이전트, D06, 최종 승인 아님)

- 두 S2는 a-1 착수를 막지 않는다. 하나는 재고정 도구의 분류 사각(a-2·a-3 봉인 때 다시 쓰임), 다른 하나는 AM-3 후보의 기준 commit이 낡은 문제(공개 전에 고침)다.

## 0. 대상·기준

- 대상: report `cc523db1`, addendum `02c3ec32`, repin.md `c4f8a991`, repin.json `2d8f08d4`, section `4099fc40`, section-am6 `07c427c8`, am3.diff `44ed2ad0`, base `0c85b948`, 후보 `2fdc80b7`, repin.py `ef681f25`, make_am3.py `c351b2bf`. `sha256sum -c sha256.txt` 10/10 OK.
- 기준: main `b14bf09`(2026-12-24 23:25 KST fast-forward), 옛 줄 기준 `4998604`·`5a18f79`, 사슬 끝 `42e23f4`, top은 R1 seq-top과 R3 r4 병합본. 경계 문서 r6k LF sha `95bae7e5270896b4`(455줄).

## 1. 재고정 표(144행)

- 기준별 행 수, 사슬 열 144행 SAME, top 열 SAME 135 / TOUCHED 7 / GREW 2, §3.5 수치가 모두 재현된다.
- 약 100개 범위를 줄 내용으로 대조했다(V·C·F·A·O·R·K·T·AM-3·N·top). 줄 내용은 모두 맞으나 A1 둘째 범위와 A2 첫째 범위의 분류가 틀렸다(RR1-01).
- 불변 6파일 확인, b14bf09의 `library.py` hunk는 인용 범위에 걸리지 않는다. 사슬이 바꾸는 경로(`library.py`)는 md 표에서 파일 단위로 표시되지 않는다(RR1-07).

## 2. 추록 A1

- **a-1과 UD-INSPECTOR-01:** a-1 88행(CAW 26·CAN 18·H 17·SC 12·FP 8·G1U 7)에 inspector·owner lock 행이 없다. 겹침은 3파일 직렬. 다만 a-1에 A 전제 요소 둘(비생성 lock 전제 조항, AM-4 정본 append의 A 전제 문구)이 남는다(RR1-03). (가)는 수락.
- **producer_source_pins:** 세 pin(library·store·jobs)이 모두 49f257c 값이고 소비는 `_D25_HAND` 자기 검사 한 곳뿐이다. a-1 파일 셋은 사슬·R1·R3·06-FIX 파일과 겹치지 않는다. `test_schema_catalog.py`가 생성자를 실제로 실행하므로 a-1 게이트·정확 tree QA는 a-1 공개 HEAD에서 돌린다. 이연 수락, 갱신 규칙은 RR1-06.
- **회귀 집합 14 → 18:** r6k의 "시험18"과 일치. U2 뒤 같은 runtime 파일을 바꾼 단위의 시험(`test_finalize_receipt.py`, R1·R3 시험들)은 들지 않는다(RR1-04). 18을 하한으로.
- **I-10a·U2-04d:** native 창·WAL 근거상 계약이 실제로 비어 있다. 범위를 "C1 폐쇄부터 drain ACK까지(G09D-01 10 s 포함), 어느 process든 쓰기 잠금 0(BEGIN IMMEDIATE/EXCLUSIVE, 쓰기 문, RESTART/TRUNCATE checkpoint)"으로, oracle을 연결 trace·FINALIZED·chunk 수 보존·BEGIN IMMEDIATE 변이로 바꿔 수락(RR1-05).
- **I-10b·U2-12:** 원칙 수락. 유지보수 root 보유 구간은 RAM 검사만, 보유 시간을 W 50 ms·T_post 1.0 s와 함께 profile로 기록(보장 상한 아님), 결정적 interleaving과 변이로 확인, live 녹음 중 BUSY 경로 포함. 확정은 R1 공개 HEAD에서(RR1-05).

## 3. AM-3 절

- 순수 append: 정본 blob `7b2680e0`이 5a18f79·b14bf09·42e23f4에서 같고, 후보는 base 접두 + `"\n"+section.md`, CR 0, 2546 → 2577줄, 삭제 0.
- b14bf09 코드에 대한 내용은 정확하다(327·328·329·350·354·409 대조).
- RR1-02(S2): 추록 §0.2와 AM-3 절이 main을 5a18f79로, b14bf09를 공개 대기로 적는다. 사슬 끝에서 공개하면 줄이 어긋나고(157~366 이후 +5, 5133 이후 +36), main에 없는 SHA를 정본에 적게 되며, `make_am3.py`의 BASE가 고정값이다.
- RR1-08(S3): 354행 callback 판정 세 갈래(True 거부, False는 `_durable_check` 건너뜀, None은 `_durable_check`)를 뭉뚱그렸다.
- P-5·D-10은 충족되고 a-1은 AM-3을 기다리지 않아도 된다. U2I-03·U2I-04 정정은 맞다.

## 4. 보고서의 정정 세 건

- 계약 r3 해시 귀속, 조사 메모의 library.py 문장(남는 결합은 시험 실행 수준뿐), 날짜 정정이 모두 맞다.

## 5. 발견

| ID | 심각도 | 내용 | 요청 |
|---|---|---|---|
| RR1-01 | S2 | `repin.py`의 EQ 판정이 범위 폭을 보지 않아 FIX-R24가 안에 줄을 넣은 A1(6030-6035 → 6357-6367)·A2(5803-5816 → 6112-6128, 대기 의미 변경) 두 범위가 EQ로 찍혔다. 이 도구는 P-5·P-8에서 다시 쓰인다 | GREW 분류 추가(EQ 101 / GREW 2 / INNER 3 / HAND 3), §3.2·§3.3과 A2 행 뜻 수정 |
| RR1-02 | S2 | AM-3 절과 추록 §0.2의 기준이 낡았다 | 공개 parent에서 재고정, 관계 문단 재작성, BASE 인자화, 재확인 |
| RR1-03 | S3 | (가)에서도 a-1에 A 전제 요소 둘이 남는다 | 비생성 lock 조항을 a-2·a-3이나 P1 재기준 계약으로 옮기고, AM-4를 A·B·C 중립 문구로 고정하거나 a-2로 옮기고, §5.2 수정 |
| RR1-04 | S3 | 회귀 집합 18이 U2 뒤 같은 runtime 파일을 바꾼 단위의 시험을 덮지 않는다 | 18을 하한, a-2 봉인 HEAD에서 추가 규칙 |
| RR1-05 | S3 | I-10a·b, U2-04d·12의 범위가 비고 oracle이 원인 귀속에 기댄다 | §2대로 바꾼다 |
| RR1-06 | S3 | pin 셋이 모두 49f257c 값 | 세 파일을 마지막으로 바꾸는 단위의 마지막 commit이 모든 필드와 `_D25_HAND_SHA256`을 함께 갱신 |
| RR1-07 | S3 | repin 표: 사슬 변경 파일 표시 없음, "사슬" 열 src 값이 지금은 main과 같음, AM-3가 인용하지만 표에 없는 줄, r1 §1.4 main 기준 인용 셋이 표 밖 | 열·범례 추가, 열 이름 수정, REFS 보강 |
| RR1-08 | S3 | 354행 callback 갈래 문구 | §3대로 |
| RR1-09 | S3 | AM-6을 빼면 계약 r3 §7의 "735·752·245 이력 표기는 a-1 착수 전 정리"가 지켜지지 않는다 | §7 문장 수정(AM-6 단위로 미루거나 a-1 선행에서 뺌) |
| RR1-10 | S4 | diff 절대 경로, 6092/6093, 범위 끝 빈 줄, 정본에 판정 ID만 있음 | 선택 |

## 6. 미검증

- top과 R1·R3 귀속은 디스크 후보 파일로만 봤다(R1은 아직 바뀌는 중). I-10a의 녹음 정지 경로, AM-3 확인 사실, HAND 위치는 코드 판독이다. `840f5961` 출처 미확인.

## 착수 묶음 추록 r2 재확인 R2(R1과 같은 검토자, ACCEPTABLE S3 1, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 재확인자(R1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·해시는 반환 본문 그대로이고 §1~§5 근거 서술은 요지만 옮겼다. 검토자는 파일을 쓰지 않았다(시험 실행 0). root 판정은 `build/g-p09a-contract/decisions-r6.json`이다.

# G-P09a 착수 묶음 추록 r2 재확인 R2(root 하위 에이전트, 비작성자, D06, 최종 승인 아님)

## 0. 대상

- `build/g-p09a-start/r2/` 11개 해시 OK(addendum-r2 `029ea37b`, repin.py `cf0194f0`, make_am3.py `5ab31148`, repin.md `6a7714c7`, repin.json `f39e0f1b`, template `6100b4c1`, section `730dbe2e`, base `0c85b948`, candidate `d1c5d5bb`, diff `f93c46af`, build.json `1c82c1f6`). 판정 `decisions-r5.json` `710b8417`. a-1 봉인 `build/g-p09a/a1/case-space.md` `7b63a33e`, 추록 `case-space-addendum-r1.md` `d778d2e2`.
- 기준: main `42e23f4`(2026-12-25 00:09:29 KST), 공개 대기 `4eea3ec`(R3)·`dd16430`(06-FIX).

## 1. RR1-01 — 닫힘

- `classify()`가 EQ / GREW / INNER / OPEN을 쓰고 OPEN이면 HAND 행이 없을 때 멈춘다. 계약 109범위가 EQ 101 / GREW 2 / INNER 3 / HAND 3(A1 6030-6035→6357-6367, A2 5803-5816→6112-6128 GREW). 추록 r2가 §3.2·§3.3과 A2 뜻을 고쳤다. [S4] repin.md A2 행의 뜻 열은 옛 문구.

## 2. RR1-02 — 닫힘(공개 조건 하나)

- `make_am3.py --base REV`, template 해석, 폭이 바뀌면 STOP, LF·끝 공백·append 전용 assert. 관계 문단에 main에 없는 SHA 없음.
- 디스크 build의 BASE는 `b14bf09`(이제 main 아님). 정본 blob `7b2680e`가 b14bf09·42e23f4·4eea3ec·dd16430에서 같아 어느 parent에서도 순수 append.
- 공개 조건: 실제 parent로 다시 만들고 `build.json.base`가 parent와 같은지 확인한다. 기대값(STOP 0):

| parent | section | candidate |
|---|---|---|
| 42e23f4 | `c89bfcadca03b3b0` | `c0d29c05788bc87b` |
| 4eea3ec | `6462bd8cd805f4b4` | `226972c8be461af7` |
| dd16430 | `1884f51b411b1997` | `0724fe0e2b9e94d7` |

- R3 위에서는 rec 범위가 351-357 / 416-419 / 1225-1231로 바뀌고 350행 판독은 성립한다. DEF-G15-R1이 먼저 공개되면 rec 201-204에서 STOP한다(설계대로).

## 3. RR1-05 — 닫힘

- I-10a(C1 폐쇄부터 drain ACK까지, 어느 process든 쓰기 잠금 0), U2-04d(trace·authorizer, FINALIZED·chunk 수·손실 0, BEGIN IMMEDIATE 변이), I-10b(root 구간 RAM 검사만, profile), U2-12(barrier interleaving, live BUSY, 변이)가 판정 r5와 R1 §2.4·§2.5를 따른다. [S4] 보강 제안 둘(쓰기 잠금을 native 창 이상 쥐는 변이, T_post 겹침 행의 짧은 보유와 fence 잔류 0 단언).

## 4. RR1-07·RR1-08 — 닫힘

- 열·범례·파일별 변경 단위 표, "인용 src가 사슬과 main에서 같은 bytes" assert, REFS 9범위 대조가 맞다. 354행 callback 세 갈래(303-304 / 305-306 / False)가 코드와 같다. [S4] "곧 `!= 1` 형식 검사도 건너뛴다" 한 구절 보강 제안.

## 5. RR1-10 — 처리 확인

- diff 상대 경로, N02 `6093-6110`, END_BLANK 정리(C09만 표시), 판정 파일 경로. [S4] 경로 옆 해시.

## 6. a-1 봉인 추록 r1

| 항목 | 상태 | 확인 |
|---|---|---|
| RR1-03(AD-1) | 닫힘 | 비생성 lock 입증 5항목은 P1 재기준 계약으로, 전제 문장은 a-2·a-3으로, AM-4는 a-2 첫 commit으로. a-1 정본 append는 AM-1과 결과 절뿐, 후보는 `schema.py`·`test_schema_catalog.py`만 |
| RR1-04(AD-2) | 부분: RR2-01 | 하한 18과 a-1 적용은 맞으나 a-2 추가 규칙을 U2 runtime 7로 좁혀 a-2가 바꾸는 security 5파일·`deletion_history.py`·`maintenance/__init__.py`를 바꾼 이후 단위의 시험이 빠진다 |
| RR1-06(AD-3) | 닫힘 | a-1은 pin을 갱신하지 않는다. 후보의 `_D25_HAND_SHA256`은 main과 같다. [S4] AD-3 줄 번호의 tree가 적혀 있지 않다 |
| RR1-09(AD-4) | 닫힘 | 계약 r3 §7 문장을 AM-6 문서 단위로 미룸 |

## 7. 그 밖(S4)

- 추록 r2 §0과 repin.md 열 이름의 "main b14bf09"는 낡았다(값은 유효). R3 공개 뒤 a-2 봉인 때 `--main`으로 다시 돌린다. AM-3 354행의 "마지막 변경 `30703fe`·`234dd31`"은 공개 parent에서 `git log -1`로 한 번 확인한다.

## 8. 발견

| ID | 심각도 | 내용 | 요청 |
|---|---|---|---|
| RR2-01 | S3 | a-1 봉인 추록 AD-2가 a-2 회귀 추가 규칙을 U2 runtime 7로 좁혔다 | "a-2 봉인 HEAD에서 d11b5ae 이후 a-2가 바꾸는 runtime 파일을 바꾼 단위의 시험을 더한다"로 고친다. a-2 봉인 전에 하면 되고 a-1을 막지 않는다 |

## 9. 미검증

- top과 R1은 디스크 후보다. parent별 기대 해시는 메모리 안 해석값이다. U2-04d·U2-12 행은 아직 계약 문구이고 실행은 a-2에서 한다.
