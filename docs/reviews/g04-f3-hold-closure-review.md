# G04-F3-HOLD 종결 기록 검토(G04-F3-HOLD-CLOSURE)

G04-F3-HOLD는 느린 저장소에서 관리 transaction commit이 recording root를 쥐어 다른 녹음 writer를 막고 QUEUE_DROP을 일으킬 수 있던 저장 계층 S2 hold다. 해소 후보 U2(관리 commit을 recording root mutex 밖으로 옮긴 경계 재설계)는 공개 commit `d11b5ae`로 main에 들어갔다(b4a340d..d11b5ae fast-forward, 2026-12-24T03:05:57Z, 결정 R49). root는 결정 R50으로 이 hold를 OPEN_S2에서 CLOSED로 바꿨다. 이 commit은 그 종결을 저장소 문서 네 개에 적고, 같은 주제의 시험 주석 두 곳을 맞춘다. 제품 코드는 바뀌지 않는다. 네 문서는 종결 생성기(`build/g04-f3-hold-closure/make_closure.py --final --base d11b5ae…`, r6)의 산출 그대로다. 생성기는 `d11b5ae` bytes에 exact-once edit 36개(경계 9, 사례 7, 검토 3, 배정표 17)를 적용한다. 경계·사례·검토·배정표 문서의 `[공개 대기]` 17곳에 R27 gate CI(run 51481310133)와 공개 commit CI(run 51485765182)의 결과를 넣고, `OPEN_S2` 서술을 CLOSED(결정 R50)로 바꾼다. 검토 문서 `docs/reviews/g04-f3-hold-review.md`에는 'G04-F3-HOLD 종결 기록' 절을 더한다. 그 절은 기준 대조 K-01~K-12, 이 종결이 닫지 않는 것, 후속 11개를 적는다. 배정표는 G04-F3·U2 관련 행의 상태 토큰 다섯 개와 root 판정 행 꼬리(R46~R53)를 고치고, OBS-U2-M2-ABORT 행 앞에 행 네 개를 더한다. DEF-G15-R1·DEF-G15-R3는 후속 S2, CI-TIMING-OBS-05는 후속 S4다. OBS-G04F3-TEST-COMMENT 행은 이 commit이 그 주석을 고치므로 `CLOSED_IN_CLOSURE_COMMIT`(결정 R53)이다. `tests/integration/test_unfinished_recovery.py`에서는 G04-F3-HOLD를 미해결로 적던 주석 한 덩어리와 시험 docstring 한 문단만 바꾼다. 두 곳은 이제 U2(공개 d11b5ae)와 결정 R50의 CLOSED를 적고, 예산 밖 저장 지연·queue drop은 FIX5 저장 계층 한계로 남는다고 적는다. 시험 동작·단언·ID는 그대로다.

이 문서는 비작성자 검토 다섯 개를 바이트 그대로 싣는다(다섯 원문 모두 LF). 다섯 원문은 모두 rcy-claude-pb가 자기 검토 폴더(`build/g04-f3-hold-closure/review-pb-r1/`~`review-pb-r5/`)에 직접 쓴 파일이다. root가 반환 본문을 대신 저장한 사본('root 저장 메모' 줄이 있는 원문)은 하나도 없다. 오케스트레이터는 본문을 고치지 않았다.

- 종결 근거(결정 R50 `887f924f`): U2 저장 경계가 main `d11b5ae`에 있다. R27 정확 tree gate `810bec5`(parent `b4a340d`, 29경로)의 CI run 51481310133이 성공한 뒤(결정 R48: core3.11 32,585 passed 0:53:10 coverage 92.85%, core3.13 32,585 passed 1:03:50 coverage 92.87%, optional-runtime success), 공개 commit 같은 SHA CI run 51485765182도 성공했다(결정 R49: core3.11 32,585 passed 0:55:32 coverage 92.85%, core3.13 32,585 passed 1:10:52 coverage 92.86%, optional-runtime success). 남은 항목은 추적되는 후속이고, hold를 다시 열지 않는다. 공개 commit `d11b5ae`는 parent `b4a340d` 하나, tree `4356db19`, 31경로다. core 수치는 `build/ci-evidence/`의 로그 네 개와 같다. optional-runtime 결과와 두 run ID는 판정 기재로만 대조했다(pB R2 O-3).
- 작성자: 종결 문서, 기준 대조 `criteria.md`, 생성기는 rcy-claude-p9가 썼다(root 배정 r182·r192·r195·r199·r201). 최종 보고는 r6 FINAL_READY다.
- 판정 R51(`799b9c22`): 후속 ID OBS-G04F3-TEST-COMMENT를 확정했다(S3, 그 파일을 다음에 고치는 단위가 맞춘다). 제안 행 네 개를 받았고(CI-TIMING-OBS-05는 S4 = 등급 밖 CI-TIMING 관찰, 결정 R45), 설계 행 토큰을 `DESIGN_ADOPTED_IMPLEMENTED_U2_PUBLISHED`로 정했다.
- 판정 R52(`76674303`): DEF-G15-R1·R3 행은 DEF-G15-SLOWDISK(S2 유지, 실장비에서 재현되면 S1)의 R1·R3 해소 경로다. 그래서 두 행을 '후속 S2(DEF-G15-SLOWDISK R1/R3 경로)'와 `RECORDED_FOLLOWUP_S2`로 적는다.
- 판정 R53(`5ee1aa30`): 같은 종결 commit이 시험 주석을 고치므로, 배정표 OBS-G04F3-TEST-COMMENT 행의 상태를 `CLOSED_IN_CLOSURE_COMMIT`(결정 R53)으로 바꾸고 판정 꼬리에 R53을 더한다. 책임 칸('다음에 이 파일을 고치는 단위')은 이력으로 남고, 그 단위가 곧 이 commit이다. R53은 또 작성자의 시험 diff 수를 +4/−3에서 +5/−3으로 정정하고, 그 정정을 이 머리에 적게 했다(아래 시험 주석 항목).
- 판정 밖 맞춤(작성자 r6): 종결 절 '이 종결이 닫지 않는 것 → 후속' 목록에서 OBS-G04F3-TEST-COMMENT를 뺐다(값 `FOLLOWUPS` 12 → 11, `FOLLOWUP_SOURCES`에서도 뺌). 같은 commit이 고치는 항목을 '닫지 않는 것'에 남기면 사실과 어긋나기 때문이다. 작성자는 이 맞춤의 root 확인을 요청했고, pB R5가 찬성했다. root는 결정 R54(`f1db14d7`)로 이 맞춤을 확인했다. R53대로 이 commit이 그 항목을 고치므로 더는 열린 후속이 아니고, 종결 후속 목록은 11개다. R54는 종결 r6 bytes 뒤의 판정이라, 배정표 판정 꼬리는 R53에서 끝나고 R54는 이 머리와 증거 목록에만 적힌다.
- 종결 검토: rcy-claude-pb가 다섯 번 봤다. pB는 U2 제품 검토 r1~r12의 검토자이고 종결 작성자가 아니다. R1(값 채우기 전 사전 검토)은 CHANGES_REQUESTED S3 3(PB-CL-01~03)이었고 p9 r2가 닫았다. R2(값을 채운 r3)는 CHANGES_REQUESTED S3 1(PB-CL-04: 미정 ID 문구)이었고 판정 R51과 p9 r4가 닫았다. R3(r4 바뀐 줄)는 CHANGES_REQUESTED S3 1(PB-CL-05: DEF-G15-R1·R3 행 등급)이었고 판정 R52와 p9 r5가 닫았다. R4(r5 바뀐 곳, 판정 R52가 정한 가벼운 재확인)는 ACCEPTABLE S3 0이었다. R5(r6 바뀐 줄, 판정 R53이 정한 가벼운 재확인)는 ACCEPTABLE S3 0이다. R5는 바뀐 곳 셋(OBS 행 상태, 판정 꼬리 R53, 종결 절 후속 한 줄 삭제)을 전수 대조했고, 함께 들어갈 시험 주석 변경도 +5/−3과 docstring을 비운 AST 같음으로 확인했다. R2~R5는 생성기를 scratch에서 `--final --base d11b5ae…`로 다시 돌려, 네 문서와 `proof-closure.json`이 작성자 산출과 bytes까지 같음을 확인했다.
- 시험 주석 변경(OBS-G04F3-TEST-COMMENT): rcy-claude-p9가 썼다(root 배정 r198, `build/obs-g04f3-test-comment/report.md` REVIEW_READY). 비작성자 확인은 root의 기계 확인(`decision-r1.json`)과 pB R5의 대조다. 그 확인은 기준 blob `9084088`이 main `d11b5ae`와 같고, diff가 주석 한 덩어리(:229-231)와 docstring 한 문단(:451)뿐이며, 그 docstring 밖 AST가 같고, 문장이 결정 R50과 맞으며 FIX5 저장 계층 한계 단서를 남긴다는 것이다. 판정은 이 종결 문서 commit과 함께 공개하는 것이다. 작성자 실행은 그 파일 63 passed(LF, `-W error::ResourceWarning`)와 ruff check·format 통과다. 이 생성기도 docstring을 뺀 AST가 같고, 바뀐 문자열 상수가 그 docstring 하나이며, 바뀐 줄이 모두 주석이나 그 docstring 안임을 다시 확인했다. diff는 +5/−3줄이다(주석 −2/+3, docstring −1/+2). 작성자의 첫 보고(`00773037`, decision-r1이 본 판)는 '+4/−3줄'로 더한 줄을 하나 적게 셌다. 결정 R53이 이를 정정했고, 작성자 r6 보고('수치 정정')대로 시험 주석 보고의 그 수도 +5/−3으로 고쳐졌다(지금 `d0996e34`, pB R5가 본 판). 결정 R54의 note도 공개하는 시험 파일과 `d0996e34` 보고가 같은 변경이라고 적었다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 부모: 바꾸는 다섯 파일의 부모 blob은 `d11b5ae` blob과 같고, `d11b5ae`는 부모의 조상이다. 네 문서의 `d11b5ae` bytes는 proof `inputs` sha256과 같아, 작성자 r3 보고의 '공개 때 남는 일'(`--allow-drift` 재고정)은 필요 없다. 시험 파일 blob은 `90840881b6`이다. `d11b5ae`와 부모 사이의 commit 7개는 다음과 같다(오래된 것부터, 생성 시점 main `7795855`에 든 것은 'main' 표시). 모두 이 다섯 경로를 바꾸지 않는다.
  - `ebed3fb` fix: recover a chunk whose staging descriptor was torn by a crash (main)
  - `ef31494` test: kill the append crash child between the pcm and journal opens (main)
  - `7795855` feat: show summary freshness and machine transcript provenance (main)
  - `0c79d80` test: fail fast when the stage-13 crash actor misses its checkpoint
  - `46ce863` feat: record transcript provenance fields and job progress
  - `c8b9833` fix: resolve health checkpoints deferred by an external SQLite lock
  - `9793644` test: pin the torn-descriptor recovery result to the descriptorless one
- 실행: 네 문서는 문서뿐이라 시험 실행이 없다. 시험 파일은 그 파일만 가볍게 돌렸다. 공개 commit 위 재실행은 하지 않았고, 이 commit의 CI가 정확 tree를 돌린다.
- 이 종결이 닫지 않는 것: FIX5 저장 계층 한계(writer seal/fsync, 예산 밖 저장 지연), 원 CI 3.54초의 직접 원인(I/O·선점) 판별, 실장비·HDD·백신·전원 장애·음성·모델 검증(NOT RUN). 후속 11개는 검토 문서 종결 절에 있다.
- 범위 밖으로 남은 정정 후보(pB R1 O-1, R2 O-4): `docs/testing/g15-seal-mutex-cases.md:1351`, TEST-CODEC-ORDER-S3 문장 두 곳. 이 commit은 바꾸지 않는다.

- 종결 초안 사전 검토 R1(rcy-claude-pb, CHANGES_REQUESTED S3 3): `build/g04-f3-hold-closure/review-pb-r1/report.md` SHA256 `c0a9e07310b417743f13e45e57c6385ae42581b2ece2529482d72a4655f50a55`.
- 종결 최종본 재확인 R2(rcy-claude-pb, r3 대상, CHANGES_REQUESTED S3 1): `build/g04-f3-hold-closure/review-pb-r2/report.md` SHA256 `3d65d7862be18ea899d8c6468fb5e8020756142c03293bc4640e44f693666d8a`.
- 종결 r4 바뀐 줄 재확인 R3(rcy-claude-pb, CHANGES_REQUESTED S3 1): `build/g04-f3-hold-closure/review-pb-r3/report.md` SHA256 `d239d832ea2319d74006c9aeb1ce40a29fbede41b7e586b0c14ce3a141e0131e`.
- 종결 r5 바뀐 곳 재확인 R4(rcy-claude-pb, ACCEPTABLE S3 0): `build/g04-f3-hold-closure/review-pb-r4/report.md` SHA256 `51cd6b5fa72daeeef2880be9c06b70b4833ad7555946215fb565b754989da029`.
- 종결 r6 바뀐 줄 재확인 R5(rcy-claude-pb, ACCEPTABLE S3 0): `build/g04-f3-hold-closure/review-pb-r5/report.md` SHA256 `fba4529aa2aadfd77deacd1fbced9e372fb191f912ffd9f7554b524cf6866dc8`.
- 작성자 증거와 판정: `build/g04-f3-hold-closure/report.md` `1ea23360791d84545242c67107e8f944519169b303bb93ec53f2007f04dcda3f`, `build/g04-f3-hold-closure/criteria.md` `fdd3f630f3edb33cbd0654c02c55957bd22b647414ba4a459590d37eddba1782`, `build/g04-f3-hold-closure/evidence-plan.md` `5a0741d936f515d8b6eab446829c04f4f7088513e88283e578c24120773db4f8`, `build/g04-f3-hold-closure/followups.md` `e1d30dd23aa87f6cdafb17df4274a6afedb7c95190bdc79f0b31ecced26e11c9`, `build/g04-f3-hold-closure/ci-values.json` `423b2df017723dbcc0777728f837ab627f8b2478c527cbe76e02c364c19b368c`, `build/g04-f3-hold-closure/proof-closure.json` `a79da72583b77b67a23c5b7a0a1148b24e1799f7f0c958127582eaba55cbf779`, `build/g04-f3-hold-closure/candidate-diff.txt` `1846e10128510567d3b6181343d7fd43fa51eedcb2e35cee1d3265707202a146`, `build/g04-f3-hold-closure/make_closure.py` `628d3f124fe62b474b445282b609a11f35cb6263414d1b6c597bab47689a6473`, `build/g04-f3-hold-closure/new-rows-proposal.json` `acc8f8d1a85e41bd5cec917005e219be8eba55b2caa890c5a1264e1c88caacf4`, `build/g04-f3-hold-u2-scope/decision-r48.json` `b3a3b753ce75aad2ca04bdbd32f1960271ad14620aedca0e0ee7e84fce8cca10`, `build/g04-f3-hold-u2-scope/decision-r49.json` `6f8f9c39e18b8de0347484bd5a74653792f92b898dcbf8a4d0147fac16086739`, `build/g04-f3-hold-u2-scope/decision-r50.json` `887f924f71c9a8b98ad6ebef58ee826c045b00d2d92f53223d01cba9891df78a`, `build/g04-f3-hold-u2-scope/decision-r51.json` `799b9c22cee35d381b31e685155fc9a6673b17da422c298216cec36bf67433a6`, `build/g04-f3-hold-u2-scope/decision-r52.json` `766743039a7e5636b7133952bd2926f54655475213938fc34d4c30a291183f1c`, `build/g04-f3-hold-u2-scope/decision-r53.json` `5ee1aa3086e0721d0f232649a5327bb2cd563cb70e49058bf027f4f2ed680919`, `build/g04-f3-hold-u2-scope/decision-r54.json` `f1db14d78757ef495e393c61c7d654ee1821a3e745538f474ba98b228978800d`, `build/obs-g04f3-test-comment/report.md` `d0996e349a01984ce6471897824e2fc7ea190f96ee62df985d5da0714387d371`, `build/obs-g04f3-test-comment/ast-proof.json` `f7ed6ac7a3c3ed371cd55e65a245a6bcb94bbc4738db2ca7d34ffcb0af947e72`, `build/obs-g04f3-test-comment/base-to-candidate.diff` `a8956abc8627be11b35d28408a56785094ab91a0b1921fa764eec3ea79064d74`, `build/obs-g04f3-test-comment/decision-r1.json` `f48e52ca342bb34bca1c6172090e68639657ca93491730c177d1671f44c1e649`, `build/ci-evidence/u2-r27-810bec5-core311.log` `a7527336065f24005021ea7e2ae5b122feae831f6521c3de45730457d86ed6bf`, `build/ci-evidence/u2-r27-810bec5-core313.log` `7e7117960e2f4571314465e676d58c3e2f07bd380d5fe1910b39c58906c4178d`, `build/ci-evidence/u2-publish-d11b5ae-core311.log` `cc1af559c386361726c802548442a665ac91e86c681c3694ebcd241be40ff01b`, `build/ci-evidence/u2-publish-d11b5ae-core313.log` `2e7097de9bf5915c6892600c53911c517296c259a400ab3ca746b7fcc62ebf1a`.
- 공개 파일(이 commit, LF SHA256):
  - docs/implementation/g04-management-commit-boundary.md `95bae7e5270896b40eea2380b45ea5d424d15b61db54563ac7fbf2d4c2b59bde`
  - docs/testing/g04-unfinished-session-cases.md `019e9a15d9954b807f7d1963c8271b9307b084dd0d007217e244f0b90aece70f`
  - docs/reviews/g04-f3-hold-review.md `c77753478e38740723a4b87eaa0601f728547762d3275f2b222af35e6c9feb2a`
  - docs/collaboration/assignments.md `9ae7131fe2834e1abe8d3f53cf1668734c489d17e04229b80609e5f6a7fd91b0`
  - tests/integration/test_unfinished_recovery.py `9e7e049572865cfee5a38e6021b76d2aa0eb1844d37110ece11fff89f8ae6a65`

## 종결 초안 사전 검토 R1(rcy-claude-pb, CHANGES_REQUESTED S3 3) 원문

CHANGES_REQUESTED — G04-F3-HOLD 종결 초안 비작성자 사전 검토 R1(rcy-claude-pb, U2 제품 검토 r1~r12 검토자, root 배정 r186) / OPEN S0 0 · S1 0 · S2 0 · S3 3.
- **맞는 것:**
  - 기준 대조 K-01~K-12가 배정표 G04-F3-HOLD 행의 조건을 빠짐없이 덮는다. 개정 인용(AM2·AM3·D06)도 맞다.
  - R27 `[공개 대기]` 17곳은 모두 바뀐다.
  - 생성기는 재현되고, 최종 모드가 자리 표시를 거부하며, 모의 값으로는 깨끗이 통과한다.
- **고칠 것 셋:**
  - 후속 목록에 CI-TIMING-OBS-05가 빠졌다(G-P08b 판정 r6, U2 경로 시험의 D08 경쟁).
  - 배정표 115행(G04-F3-HOLD-DESIGN)의 낡은 상태 토큰이 바꿀 자리 목록에 없다.
  - 후속 목록과 일부 판단 문장이 값이 아니라 생성기 코드에 박혀 있다. 이미 낡은 상태가 넷이다.
- 값이 채워진 뒤 짧게 다시 본다. 검토자 판정이며 최종 승인 아님

# G04-F3-HOLD 종결 초안 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r186(사전 검토, 공개 값은 [공개 대기]) |
| 대상 | `build/g04-f3-hold-closure/report.md` `457eacf1`, `criteria.md` `b1667e0f`, `followups.md` `5a258205`, `evidence-plan.md`, `make_closure.py` `57688700`, `ci-values.json`, `candidate/` 4문서 |
| 기준 | 공개 후보 r3 `d11b5ae`(31경로). `810bec5..d11b5ae` 차이는 문서 6개(확인). 판정 r41·r46~r48, G-P08b 판정 r6, DEF-G15-R3 판정 r5, G17-C-STAGE14 판정 r2 |
| 방법 | 원문 대조, 생성기를 scratch(`--out`)에서 세 방식으로 실행, 저장소 전체 grep. 시험 실행은 0이다 |

## 1. 지정 항목

### 1.1 종결 기준 대조(배정표 G04-F3-HOLD 행, 경계 문서) — **빠짐없음, 맞음**

| 배정표 :125 조건(`d11b5ae`) | 대응 |
|---|---|
| 관리 finalize/recover의 저장 경계 재설계 A안 | K-01 |
| 원CI 3.54초/213블록·진단 commit 4초/153블록 재현 | K-06 |
| FIX5 writer seal/fsync는 같은 저장 계층 위험으로 분리 | §3 "닫지 않는 것" |
| G15 기존 청크 seal root 축소는 종결 근거 아님 | K-10 |
| A 재설계·독립 검토, B안/CI 성공만으로 CLOSED 금지 | K-01·K-08·K-09 |
| 정확 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록 | K-11([공개 대기]) |
| 기한 G3 성능 예산 게이트·v1 RC 전 | K-12 |

- **경계 문서:** "공개 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결"은 K-11, U2-OBS-2는 K-02(DEF-G15-R1), U2P-R-12 조건부 CLOSED는 §2 부가 조건에 대응한다.
- **개정 인용:**
  - K-03의 root 예외 둘은 AM2(seal FIFO 4→5)와 D06이다.
  - K-02·K-10의 "append당 SQLite 연결 0 = U2-AM3"은 AM3 판정 본문(`test_seal_phases.py` 비적응, 제품이 정상 append 연결 0을 되살림)과 맞는다.
  - AM4는 시험 적응 범위라 계약 예외가 아니며, 대조에 넣지 않은 것이 맞다.

### 1.2 남은 후속 목록 — **CI-TIMING-OBS-05 누락, 상태 넷 낡음(PB-CL-01·03)**

| 항목 | 초안 기재 | 지금(2026-12-24) |
|---|---|---|
| DEF-FINALIZE-RECEIPT | p9 봉인 확인 CHANGES_REQUESTED, pA 부록 r2 재확인 대기 | 부록 r2 `722a667e` 뒤 시험 25행 작성, HEAVY·보고 대기(`def-finalize-receipt/checkpoint.md`) |
| CI-TIMING-OBS-04 | CI-TIMING-04-FIX REVIEW_READY, pB 검토 대기 | pB R1 CHANGES_REQUESTED(`review-pb-r1` `83a2ea83`), p9 r2 REVIEW_READY(`cfb36122`) |
| **CI-TIMING-OBS-05** | **없음** | G-P08b 판정 r6(02:39:11Z): D08 fence-first 순서 단언의 하네스 시간 경쟁. `tests/integration/test_management_commit_isolation.py`(U2 경로 파일). G-P08b 공개 뒤 후속, 담당 p8 |
| G17-C-STAGE14 | r2 REVIEW_READY, pB 검토 대기 | 판정 r2(23:50:25Z) 수락. U2 공개 뒤 공개 |
| OBS-U2-M2-ABORT | 관찰 유지 | 같음 |
| DEF-G15-R1 | WIP(p8) `264190f8` | 같음 |
| DEF-G15-R3 | r1 REVIEW_READY `50911ee2` | r2 수락(판정 r5, 01:43:15Z). 남은 것은 HEAVY 또는 정확 tree CI, G-P08b r3 위 재정렬 |
| DEF-U2-*, U2P-PERF-01 P3~P5 | 미착수 | 같음 |
| U2P 열린 항목 | R-01~30 닫힘, R-31 = OBS-04 | 판정 r36~r48 대조 결과 같음 |

- 초안의 `followups.md`는 02:36Z쯤 쓰였다. 그 뒤 판정·검토가 이어졌다.

### 1.3 바꿀 자리 목록(상태 토큰, R27 [공개 대기]) — **[공개 대기]는 완결. 토큰 하나 빠짐(PB-CL-02)**

- **[공개 대기]:**
  - 네 문서의 괄호 자리 표시 17곳(경계 7, 사례 4, 검토 1, 배정표 5)이 모두 edit 대상이다.
  - 모의 최종 출력에서 0개다(최종 모드가 출력의 자리 표시를 거부하고, 실행은 통과했다).
  - 네 문서 밖의 "공개 대기" 다섯 문서(`v1-gap-plan.md`, `def-g16-guide-review.md`, `gs-p01c…`, `gs-p03c…` 둘, `g13-manual-model-cases.md`)는 다른 단위의 일이라 범위 밖이다(확인).
  - 남는 괄호 없는 "공개 대기"는 "당시 … 공개 대기 사슬" 같은 과거 기록이다.
- **상태 토큰:**
  - :45·:48·:104·:125는 바뀐다(모의 출력에서 옛 토큰 0).
  - 배정표 :125 행의 끝 문장("R25 gate CI·문서 검토·공개가 남았다")도 결과형으로 바뀐다(확인).
  - **:115 G04-F3-HOLD-DESIGN `DESIGN_ADOPTED_U1_WORKING_ROOT_NOTICE`는 목록에 없다.** 모의 최종 출력에도 그대로 남는다(PB-CL-02).
  - :46(제품 검토 `R27_RECHECK_ACCEPTABLE_U2P_R_30_CLOSED`)은 검토 상태라 그대로 둬도 된다.

### 1.4 생성기가 값만 채우면 되는 구조인가 — **CI·공개 사실·토큰은 그렇다. 후속 목록과 판단 문장은 아니다(PB-CL-03)**

| 실행(scratch `--out`) | 결과 |
|---|---|
| 초안 값 | exit 0. 출력 4문서가 작성자 `candidate/`와 bytes 같음 |
| 초안 값 + `--final` | exit 1: `placeholders left in values` 13키(PUB_*·MAIN_*·HOLD_STATE·CLOSE_DECISION·토큰 셋·DECISIONS_TAIL 둘) |
| 모의 값(`sim-values.json`) + `--final` | exit 0. 출력의 괄호 자리 표시 0, 옛 토큰 0, `OPEN_S2` 0 |

- **값으로 들어오는 것:** 19키(R27·공개·main·상태·토큰·판정 꼬리). 입력 bytes 고정, exact-once, 역변환, 원문 절 불변 검사가 있다.
- **코드에 박힌 것:** `closure_section()`의 K-01~K-12 문장과 "후속:" 목록(이름 10개 + 시험 주석)이다.
  - "U2P-R-01~30이 닫혔다" 같은 판단 문장도 코드 안 글이다.
  - 그래서 후속이 늘거나 판단이 바뀌면 생성기 코드를 고치고 proof를 다시 만들어야 한다.

## 2. 발견

### PB-CL-01 (S3) — 후속 목록에 CI-TIMING-OBS-05가 없다

- **사실:**
  - G-P08b 판정 r6이 PB-P08b-02(D08 fence-first 순서 단언 1/50)를 CI-TIMING-OBS-05로 기록했다.
  - 대상 파일 `test_management_commit_isolation.py`는 U2 경로 파일이다.
  - `followups.md`와 생성기의 종결 절 "후속:" 목록 모두에 없다.
- **고칠 것:** 두 곳에 더한다(담당 p8, G-P08b 공개 뒤).

### PB-CL-02 (S3) — 배정표 :115 설계 행의 낡은 상태 토큰이 바꿀 자리에 없다

- **사실:** `DESIGN_ADOPTED_U1_WORKING_ROOT_NOTICE`는 U1이 진행 중이라는 토큰이다. U1·U2가 끝나고 G04-F3-HOLD가 닫혀도 그대로 남는다(모의 출력 확인).
- **고칠 것:** 상태 토큰 목록에 :115를 더하고, 이름은 root가 정한다(예: `DESIGN_ADOPTED_IMPLEMENTED_U2_PUBLISHED`). 과거 기록으로 둘 경우에도 root가 그렇게 정한다.

### PB-CL-03 (S3) — 후속 목록과 판단 문장이 값이 아니라 코드에 있고, 상태가 이미 넷 낡았다

- **사실:**
  - 위 §1.2 표의 넷(DEF-FINALIZE-RECEIPT, CI-TIMING-OBS-04, G17-C-STAGE14, DEF-G15-R3)이 지금과 다르다.
  - 생성기의 종결 절은 후속 이름만 쓰지만, 그 목록이 코드 안 글이다.
- **고칠 것:**
  - 후속 목록(이름·한 줄 내용)을 값 파일 키(예: `FOLLOWUPS`)로 옮긴다.
  - `--final`에서 배정표의 `RECORDED_FOLLOWUP_*`·`RECORDED_OBSERVATION` 행과 판정의 새 후속(CI-TIMING-OBS-05 등)이 모두 들어 있는지 대조하는 검사를 둔다.
  - `followups.md`는 값을 채우는 시점에 다시 맞춘다.

## 3. 관찰(차단 아님)

- **O-1:** 네 문서 밖의 현재형 안내 `docs/testing/g15-seal-mutex-cases.md:1351`("sealer의 lock 안 commit 경계는 G04-F3-HOLD 계열과 함께 본다")은 종결 뒤 FIX5·G-P17 계열을 가리키도록 고칠 후보다. 범위 밖으로 둘지는 root가 정한다.
- **O-2:** 과거 검토 기록(`g04-f3-ci-fix-review.md`:15·85, `ci-timing-01-review.md`:98)의 "미해결"은 당시 기록이라 고치지 않는 것이 맞다.
- **O-3:** root가 정할 네 점(작성자 보고 §4)에 대한 의견이다.
  - (2) DEF-G15-R1·R3 배정표 행: R3은 판정 r5로 수락돼 공개 단계라 행이 있는 편이 낫다.
  - (3) 시험 주석 :451: 종결 뒤 사실과 어긋나므로 후속 행으로 두기를 권한다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 생성기 출력은 scratch에만 썼다(끝나고 지움). 작성자 `candidate/`·`proof-closure.json`은 건드리지 않았다.

## 종결 최종본 재확인 R2(rcy-claude-pb, r3 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — G04-F3-HOLD 종결 최종본 재확인 R2(rcy-claude-pb, 사전 검토 R1 검토자, root 배정 r194) / OPEN S0 0 · S1 0 · S2 0 · S3 1.
- **맞는 것:**
  - 공개 commit `d11b5ae`·CI run 51485765182·R27 run 51481310133의 값과 수치가 로그 네 개와 판정 R48·R49·R50에 모두 맞는다.
  - PB-CL-01~03은 닫혔다.
  - 상태 토큰 다섯 개(:45·:48·:104·:115·:125)가 바뀌었다. 입력의 `[공개 대기]` 17곳과 `OPEN_S2` 6곳은 0이 됐다.
  - 종결 문장은 R50 범위 안이다.
  - 생성기 재실행 결과 4문서와 `proof-closure.json`이 bytes까지 같다.
- **고칠 것 하나(PB-CL-04):** 종결 절의 후속 `OBS-G04F3-TEST-COMMENT`에 "ID는 root가 정함"이 남아 공개된다.
  - R50은 이 ID도, 행 추가 여부(`NEW_ROWS`)도 정하지 않았다.
  - root가 정하면 값 한 줄과 `--final` 재실행으로 끝난다.
- 검토자 판정이며 최종 승인 아님

# G04-F3-HOLD 종결 최종본 재확인 R2(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 배정 | root r194 |
| 대상 | `report.md` `f86303e2`(FINAL_READY r3), `ci-values.json` `68e94db9`, `proof-closure.json` `528ff105`, `make_closure.py` `03962f42`<br>`candidate/`: 경계 `95bae7e5`, 사례 `019e9a15`, 검토 `548a47d8`, 배정표 `7d1a67ed` |
| 기록 | `build/ci-evidence/u2-publish-d11b5ae-core311.log` `cc1af559`·`core313.log` `2e7097de`, `u2-r27-810bec5-core311.log` `a7527336`·`core313.log` `7e711796`<br>판정 R48 `b3a3b753`, R49 `6f8f9c39`, R50 `887f924f` |
| 내 R1 | `review-pb-r1/report.md` `c0a9e073` |
| 방법 | 로그·판정·Git 대조, 생성기 scratch 재실행(고정 base와 `main`), 음성 대조 2, 35 edit 새 문장 전수 판독. 시험 실행 0, 원격 조회 0 |

## 1. 값과 수치(지정 1)

| 값 | 생성 문서의 표기 | 기록 | 판단 |
|---|---|---|---|
| R27 run | 51481310133 | R48 | 맞음(로그에는 run ID가 없어 판정 기재로 대조) |
| R27 core3.11 | 32,585 passed(0:53:10, coverage 92.85%) | 로그 :842 `32585 passed in 3190.82s (0:53:10)`, `Total coverage: 92.85%`, SHA `810bec5dfe…`, python 3.11 | 맞음 |
| R27 core3.13 | 32,585 passed(1:03:50, coverage 92.87%) | 로그 `3830.55s (1:03:50)`, `92.87%`, python 3.13 | 맞음 |
| R27 optional | success | R48(로컬 로그 없음) | 맞음 |
| 공개 SHA | `d11b5ae4804888412e37ceccfb283fe0404ec3e3` | 두 로그의 checkout SHA, `main`·`origin/main`(로컬 ref) = `d11b5ae` | 맞음 |
| 공개 run | 51485765182, success3 | R49 | 맞음 |
| 공개 core3.11 / 3.13 | "각 32,585 passed" | 로그 `3332.67s (0:55:32)` 92.85% / `4252.63s (1:10:52)` 92.86%(R49와 같음) | 맞음. 생성 문서는 시간·coverage를 적지 않는다 |
| parent·tree·경로 | `b4a340d`, `4356db19`, 31경로 | `git rev-parse d11b5ae^ / ^{tree}`, `git diff --name-only b4a340d d11b5ae` = 31, parent 하나 | 맞음 |
| branch | `task/g04-f3-hold-u2-publish-r3` | 로컬 branch가 `d11b5ae`(R47) | 맞음 |
| main | `b4a340d..d11b5ae fast-forward`, 2026-12-24T03:05:57Z | R49. parent가 `b4a340d` 하나라 fast-forward. 3.13 job 끝(03:00:56Z) 뒤다 | 맞음 |
| 판정 꼬리 | R46 `3813a7db`·R47 `496a37f1`·R48 `b3a3b753`·R49 `6f8f9c39`·R50 `887f924f` | 다섯 파일 sha256 앞 8 | 맞음. 기존 R44 `95926689`·R45 `45deddad`와 같은 규칙 |
| 배정표 :125 경위 | "R25·R26 gate CI 실패로 열린 U2P-R-28~30을 FIX-R26·FIX-R27과 결정 R34~R44로 닫고" | R34(R25 gate run 51432264067 → R-28·29), R42(R26 gate → R-30·31), R36·R44 | 맞음 |

## 2. PB-CL-01~03(지정 2) — **모두 닫힘**

| 발견 | 확인 |
|---|---|
| PB-CL-01 | 종결 절 후속과 `FOLLOWUPS`에 CI-TIMING-OBS-05가 있다. 출처 `build/g-p08b-contract/decisions-r6.json`의 sha256 앞 16 `b66e551f…`가 맞다(직접 계산) |
| PB-CL-02 | edit `a115-token`으로 :115가 `DESIGN_ADOPTED_IMPLEMENTED_U2_PUBLISHED`가 됐다 |
| PB-CL-03 | 후속 목록이 값 `FOLLOWUPS`(12개, `{id, note}`)로 옮겨졌다. note에 상태 글이 없어 낡지 않는다.<br>`check_followups`는 RECORDED 행 6개와 고정 출처 6개를 대조한다.<br>음성 대조 둘을 직접 돌렸다(scratch). 둘 다 해당 이유로 거부됐다.<br>(가) DEF-FINALIZE-RECEIPT를 목록에서 뺌 → `RECORDED_* rows missing`<br>(나) OBS-05 출처 hash를 틀림 → `hash` |

## 3. 상태 토큰과 R27 [공개 대기](지정 3) — **빠짐없음**

- **`[공개 대기]`:** proof의 `placeholders_in_input`은 경계 7, 사례 4, 검토 1, 배정표 5로 17이고, `placeholders_left`는 모두 0이다(R1에서 센 17곳과 같음).
- **`OPEN_S2`:** 네 문서 원본(`d11b5ae`)에 6곳 있었고, 모두 edit 대상이다. 출력에는 0이다.
- **배정표에서 G04-F3·U2 관련 행 24개의 상태 첫 토큰(전수):**
  - 대기 뜻이던 다섯 개는 바뀌었다.
    - :45 `FIX_R27_ACCEPTED_PUBLISHED`
    - :48 `PUBLISHED_CI_SUCCESS`
    - :104 `U1_PARTIAL_INTAKEN_U2_PUBLISHED`
    - :115(위와 같음)
    - :125 `CLOSED`
  - :46 `R27_RECHECK_ACCEPTABLE_U2P_R_30_CLOSED`는 검토 상태라 그대로 둔다. 본문의 "CI 대기"에는 "→ run 51481310133 success3"가 붙었다.
  - :77 G17-C-STAGE14 `CASE_SPACE_REVIEWED_IMPL_AFTER_U2`는 그 단위의 공개가 바꿀 다른 단위 상태다.
- **생성기 목록 밖 대기 문구:** 4문서를 따로 넓게 훑었다(공개 뒤/전/예정, CI 대기, 남은 조건, PENDING). 걸린 것은 두 종류뿐이다.
  - 날짜가 붙은 판정 이력: "R44 … CLOSED(R27 gate CI 대기)" 등
  - 지금도 참인 순서 서술: "U2 공개 뒤 후속 단위"
  - r6k 범위의 현재형 세 곳은 O-1에 적었다.

## 4. 종결 문장과 R50 범위(지정 4) — **범위 안(PB-CL-04 하나 제외)**

- **R50 판정 내용:**
  - OPEN_S2 → CLOSED
  - 근거: U2 저장 경계가 main `d11b5ae`에 있고, R27 정확 tree gate 성공(run 51481310133) 뒤 같은 SHA CI가 성공(run 51485765182)했다.
  - 남은 항목은 추적되는 후속이고 hold를 다시 열지 않는다.
- **새 문장의 대응:**
  - 상태 문장 6곳(경계 :7, 사례 :1204·:1574, 검토 :3, 배정표 :48·:125)은 "CLOSED(종결 단위 기준 대조, 결정 R50)"만 말한다.
  - 종결 절은 다음을 그대로 남긴다.
    - FIX5 저장 계층 한계와 원 CI 3.54초의 직접 원인 판별
    - 실장비·HDD·백신·전원 장애·음성·모델 NOT RUN
    - 후속 12
  - K-08은 같은 모델 사이 검토이며 인간 전문가·실장비 검증을 대신하지 않는다고 적는다. K-09는 CI를 필요조건으로만 쓴다고 적는다.
  - 경계 :455a는 NOT RUN 목록에서 "같은 SHA CI"만 뺐다. CI가 끝났으므로 맞다.
- R50 밖의 주장(위험 해소 확대, 실장비, "현재 main")은 없다.

## 5. 생성기 재실행(지정 5) — **일치**

| 실행(scratch `--out`) | 결과 |
|---|---|
| `--final --base d11b5ae4804888412e37ceccfb283fe0404ec3e3` | exit 0. edit 9/7/3/16 = 35, 남은 자리 표시 0. 4문서와 `proof-closure.json`이 작성자 산출과 **bytes 같음** |
| `--final --base main` | exit 0. 4문서 bytes 같음. proof는 `"base"` 칸만 다름(`diff` 1줄) |

- proof 검사 결과:
  - 묵은 구절 9개 0
  - R27 run 개수 6/4/2/6
  - 종결 절 1
  - 후속 12/12(row 6 + 출처 6)
  - 입력 hash 4개가 고정값과 같음

## 6. 발견

### PB-CL-04 (S3) — 공개될 종결 절에 결정되지 않은 ID 문구가 남는다

- **사실:**
  - 종결 절(검토 문서, 후속 목록 마지막)에 다음 문장이 있다. 네 문서에서 이 ID가 나오는 곳은 여기 하나다.
    - "OBS-G04F3-TEST-COMMENT: test_unfinished_recovery.py :230·:451 주석이 G04-F3-HOLD를 미해결로 적음(그 파일을 다음에 고치는 단위가 맞춤, **ID는 root가 정함**)"
  - 배정표 행은 없다(`NEW_ROWS` = []).
  - 작성자 보고 §5가 root에 넘긴 두 점이 R50에 기록되지 않았다.
    - 3: 행 추가 여부
    - 1의 ID
  - 묵은 구절 검사는 이 문구를 보지 않는다.
- **영향:**
  - R50은 남은 항목을 "추적되는 후속"이라 했다.
  - 그런데 이 항목은 ID가 미정이라고 적힌 채 영구 문서에 들어간다. 행도 없어서, 다음 단위가 찾을 고정 이름이 없다.
- **고칠 것(root 결정 뒤 값만 바꿈):** 아래 중 하나를 고르고 `--final`을 다시 돌린다. 그러면 바뀌는 bytes는 그 note 한 줄(또는 넣은 행)뿐이다.
  - (가) root가 ID를 확정하고, note에서 "ID는 root가 정함"을 뺀다.
  - (나) `new-rows-proposal.json`의 행을 `NEW_ROWS`로 넣어 배정표 행을 만든다.
- 나머지 행 없는 셋(DEF-G15-R1·R3, CI-TIMING-OBS-05)은 고정 출처(경계 문서, G-P08b 판정 r6)가 이름을 담고 있어 이 문제가 없다. 다만 행 추가를 하지 않기로 했다면 그 결정도 기록하기를 권한다.

## 7. 관찰(차단 아님)

- **O-1 — r6k 범위의 현재형이 종결 문장과 한 문단에 섞인다.**
  - 대상: 검토 :3, 사례 :1200, 배정표 :48
    - "공개 때 root가 그때의 main HEAD 위에 공개 경로 31을 얹는다"
    - "이 판(r6k)의 사실 기준은 지금 main `b4a340d`"
  - 이 문장들은 "이 판(r6k)"으로 범위가 묶여 거짓은 아니다. 하지만 같은 문단 끝에 "CLOSED다(결정 R50)"가 붙어, 기준 시점이 섞여 보인다.
  - root r192의 main 표현 판단은 바뀐 문장만 대상으로 했다. 원하면 "당시"·"얹었다"로 바꾸는 exact-once edit 세 개로 정리할 수 있다.
- **O-2 — 로컬 인계 파일이 조금 낡았다.** `followups.md`는 공개 문서가 아니다.
  - :13 CI-TIMING-OBS-04가 "pB 재확인 대기"로 적혀 있다. 지금은 pB r2 ACCEPTABLE이다(`build/ci-timing-04-fix/review-pb-r2/report.md` `8f8967c1`).
  - :23에는 "행 이름과 등급은 root가 정한다"가 남아 있다.
- **O-3 — 판정 기재로만 대조한 값이 있다.** 다음은 로컬 로그에 없어 판정 R48·R49 기재로만 대조했다.
  - optional-runtime 결과
  - run ID 두 개
- **O-4 — R1 관찰의 범위 밖 정정 후보도 R50이 다루지 않았다.**
  - `g15-seal-mutex-cases.md:1351`
  - TEST-CODEC-ORDER-S3 문장 두 곳
  - 그대로 root 몫이다.
- **O-5 — 공개 전 다른 단위가 끼면 생성기가 멈출 수 있다.**
  - 앞선 공개(STG·G17·GS-P09a·CI-TIMING-04-FIX)가 배정표에 새 `RECORDED_*` 행을 만들면 `check_followups`가 멈춘다.
  - 작성자 r3 "공개 때 남는 일" 3단계가 이를 다룬다.

## 8. 운영

- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 원격 조회 0, 자동 메모리 쓰기 0
- 생성기 출력과 음성 대조 값은 scratch에만 썼고 끝나고 지웠다. 작성자 `candidate/`·`proof-closure.json`·값 파일은 건드리지 않았다.

## 종결 r4 바뀐 줄 재확인 R3(rcy-claude-pb, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — G04-F3-HOLD 종결 r4 바뀐 줄 재확인 R3(rcy-claude-pb, root 알림 r195) / OPEN S0 0 · S1 0 · S2 0 · S3 1. PB-CL-04 CLOSED.
- **맞는 것:**
  - r3→r4의 바뀐 곳은 정확히 셋이고, 판정 R51(`799b9c22`)과 맞는다.
    - 종결 절 note 한 줄: "ID는 root가 정함" 삭제, S3 표기
    - 배정표 :43 판정 꼬리의 R51
    - OBS-U2-M2-ABORT 행 앞의 새 행 4개
  - 생성기 재실행 결과 4문서와 proof가 bytes 같다. 새 단언의 음성 대조도 거부된다.
- **고칠 것 하나(PB-CL-05):** 새 행 DEF-G15-R1·DEF-G15-R3가 "후속 S3 / RECORDED_FOLLOWUP_S3"로 들어간다.
  - 그러나 두 항목은 root가 "S2 유지(실장비 재현 시 S1)"로 판정한 DEF-G15-SLOWDISK의 R1·R3 해소 경로다(SLOWDISK 판정 r1·r2).
  - 공개 문서 셋도 그 결함을 S2로 적는다.
  - R51은 행을 제안대로 수락했지만, 두 행의 등급을 정하지는 않았다.
  - 값 한 곳(두 행 문구)과 `--final`로 끝난다.
- 검토자 판정이며 최종 승인 아님

# G04-F3-HOLD 종결 r4 바뀐 줄 재확인 R3(pB)

## 0. 입력과 방법

| 항목 | 내용 |
|---|---|
| 알림 | root r195. 판정 R51 `decision-r51.json` `799b9c22` |
| 대상 r4 | `report.md` `8249e29a`, `ci-values.json` `26aec5c0`, `proof-closure.json` `55dc3581`, `make_closure.py` `628d3f12`<br>`candidate/`: 경계 `95bae7e5`, 사례 `019e9a15`, 검토 `b7c7d524`, 배정표 `e57ace6e` |
| 이전 | 내 R2 `review-pb-r2/report.md` `3d65d786`(r3 기준: 검토 `548a47d8`, 배정표 `7d1a67ed`, proof `528ff105`) |

- **r3 재구성:** r3 산출은 r4가 덮어써서 남아 있지 않다. 그래서 다음과 같이 재구성했다.
  - r4 값에서 R51 반영분 넷(`NEW_ROWS`, OBS note, 판정 꼬리 둘)을 r3 값으로 되돌렸다.
  - r4 생성기 scratch 사본에서 r195 단언 세 곳만 뺐다.
  - 그 사본을 `--final --base d11b5ae…`로 돌렸다.
- **결과:** 4문서가 r3 hash와 모두 같다. 그러므로 값에서 바뀐 키는 이 넷뿐이고, 나머지 생성 논리도 r3와 같다.
- 그 재구성본과 r4 출력을 줄 단위로 비교했다. 도구는 scratch `rebuild_r3.py`이고, 끝나고 지웠다.

## 1. 바뀐 줄(r3 → r4, 전수)

| 문서 | 바뀐 곳 | 판정 R51 대조 |
|---|---|---|
| 경계·사례 | 없음(bytes 같음) | — |
| 검토 :165(종결 절 후속 끝) | "…맞춤, **ID는 root가 정함**)" → "(**S3**, 그 파일을 다음에 고치는 단위가 맞춤)" | 맞음: ID 확정, S3, 다음에 그 파일을 고치는 단위, 문구 삭제 |
| 배정표 :43 | 판정 꼬리 끝에 `·R51 799b9c22`와 "종결 후속 확정(OBS-G04F3-TEST-COMMENT ID, 배정표 후속 행 4개, 설계 행 토큰)" | 맞음. hash 접두 `799b9c22`는 직접 계산과 같다 |
| 배정표 :54~:57(새) | DEF-G15-R1, DEF-G15-R3, CI-TIMING-OBS-05, OBS-G04F3-TEST-COMMENT. 위치는 OBS-U2-M2-ABORT(:58) 바로 앞. 칸 수는 이웃 행과 같다(구분자 7) | 위치·행 수 맞음. 등급은 §3 |

- **DESIGN_TOKEN:** r3와 같은 값 `DESIGN_ADOPTED_IMPLEMENTED_U2_PUBLISHED`이고, R51이 확정했다. 배정표 :115에 그대로 있다.

**새 행의 사실 대조:**

| 행 | 대조 |
|---|---|
| DEF-G15-R1 | 판정 r1 `abcb68cc`(직접 계산 같음). 작성 p8·검토 pA는 DEF-G15-R1 보고와 경계 문서와 같다. "R49 대기열 끝(DEF-FINALIZE-RECEIPT 뒤)"도 R49 `next`와 같다 |
| DEF-G15-R3 | SLOWDISK 판정 r2 `86050acd`, 계약 판정 r5 `cf09f31b`(둘 다 같음). 작성 pA. "HEAVY 또는 U2·G-P08b 뒤 정확 tree CI, G-P08b r3 위 재정렬"은 판정 r5와 같다 |
| CI-TIMING-OBS-05 | G-P08b 판정 r6 `b66e551f`, 담당 p8. "r3 tree 1/50(r2 50/50)"은 내 G-P08b r3 재확인 기록과 같다. S4(결정 R45, R51)는 R51과 같다 |
| OBS-G04F3-TEST-COMMENT | S3, 다음에 그 파일을 고치는 단위. :451 인용문이 `d11b5ae`의 시험 파일 문장과 같다. 근거 "pB 사전 검토 R1 O-3"도 맞다 |

## 2. 생성기와 새 단언

| 실행(scratch) | 결과 |
|---|---|
| r4 `--final --base d11b5ae…` | exit 0. edit 9/7/3/17 = 36. 4문서와 `proof-closure.json`이 작성자 산출과 **bytes 같음** |
| r4 생성기 + r3 문구 값(note에 "ID는 root가 정함") | exit 1 `('undecided wording added', …)`. 새 단언이 거부한다 |

- **proof 검사:**
  - `undecided_wording`(출력/입력 "root가 정" 수)은 경계 2/2, 사례 1/1, 검토 4/4, 배정표 1/1이다.
  - 후속 12/12는 RECORDED 행 10과 고정 출처 2(G17-C-STAGE14, U2P-PERF-01)로 대조된다.

## 3. 발견

### PB-CL-05 (S3) — DEF-G15-R1·R3 새 행이 열린 S2 결함의 해소 경로를 S3로 적는다

- **사실:**
  - `build/def-g15-slowdisk/decisions-r1.json`의 판정은 "not closed by U2; severity stays S2 (loss is reported; S1 if reproduced on a real device)"다. 같은 파일의 `rescope`는 세 경로를 나눈다.
    - **R1:** 소비자 건강 checkpoint COMMIT → U2 후속 계열. 지금의 DEF-G15-R1(U2-OBS-2)이다.
    - **R2:** 블록당 fsync → G-P17
    - **R3:** sealer FIFO(5) 역압 → G04 sealer 계열
  - `decisions-r2.json`(`86050acd`)은 R3 계획을 "unit DEF-G15-R3"로 정하고 `"severity": "S2 kept"`라 적었다. 이 SLOWDISK 손실은 지속 저속 sealer에서 18~43%다.
  - 공개 문서(`d11b5ae`) 셋이 DEF-G15-SLOWDISK를 S2로 적는다.
    - `docs/reviews/ci-timing-01-review.md` :3·:94·:169
    - `docs/testing/g15-seal-mutex-cases.md` :1347("S2, root 기록")
  - 배정표에는 DEF-G15-SLOWDISK 행이 없다. 새 두 행이 이 결함의 첫 배정표 기록이 된다.
  - 새 두 행은 "후속 S3 / RECORDED_FOLLOWUP_S3"다.
  - 판정 R51은 "accept the four proposed rows"라고만 했다. 등급은 CI-TIMING-OBS-05(S4)와 OBS-G04F3-TEST-COMMENT(S3)만 정했다.
- **영향:**
  - 배정표가 열린 S2 손실 위험을 S3로 기록하게 된다. 같은 tree의 다른 공개 문서와도 어긋난다.
  - G3 성능 예산 게이트·v1 RC 전의 등급별 점검이 이 행을 S3(비차단)로 볼 수 있다.
  - G04-F3-HOLD 종결 자체(R50)는 이 손실을 "닫지 않는 것"으로 남겼으므로 영향이 없다. 문제는 새 배정표 행의 등급뿐이다.
- **고칠 것(root 결정 뒤 값만 바꿈):** 아래 중 하나를 고르고 `--final`을 다시 돌린다. 바뀌는 bytes는 배정표 두 행뿐이다.
  - **(가)** 두 행을 S2로 적는다. 예: "후속 S2(DEF-G15-SLOWDISK S2의 R1/R3 경로)", `RECORDED_FOLLOWUP_S2`. `check_followups`는 `RECORDED_` 접두로 세므로 그대로 통과한다.
  - **(나)** root가 두 단위를 S3 하위 단위로 따로 정하는 판정을 기록한다. 그리고 상위 DEF-G15-SLOWDISK(S2)를 행 문구에 밝히거나, 그 행을 더한다.
- 종결 절의 FOLLOWUPS note에는 등급이 없으므로 바꿀 필요가 없다.

## 4. 운영과 정정

- **지정 산출 밖 쓰기(정정):**
  - r194 재확인 때 edit 목록을 뽑으려고 `make_closure.py`를 importlib로 불러왔다. 그때 `build/g04-f3-hold-closure/__pycache__/make_closure.cpython-313.pyc`(13:01:11 KST)가 생겼다.
  - 내 실행에서 생긴 것임을 시각으로 확인하고 지웠다.
  - 이번 재구성은 사본을 scratch에 두고 `-I`로 돌려 같은 일이 없다.
- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 원격 조회 0, 자동 메모리 쓰기 0
- 작성자 `candidate/`·`proof-closure.json`·값 파일은 읽기만 했다. scratch(`clos3/`)는 끝나고 지웠다.

## 종결 r5 바뀐 곳 재확인 R4(rcy-claude-pb, ACCEPTABLE S3 0) 원문

ACCEPTABLE — G04-F3-HOLD 종결 r5 바뀐 곳 재확인 R4(rcy-claude-pb, root 알림 r199) / OPEN S0 0 · S1 0 · S2 0 · S3 0. PB-CL-05 CLOSED.
- r4→r5에서 바뀐 곳은 둘뿐이고, 판정 R52(`76674303`)와 맞는다.
  - 배정표 :54·:55의 DEF-G15-R1·R3 두 행: 책임 칸이 "후속 S2(DEF-G15-SLOWDISK R1/R3 경로, …)", 상태가 `RECORDED_FOLLOWUP_S2 — DEF-G15-SLOWDISK S2 유지(실장비 재현 시 S1, 결정 R52)`가 됐다. 나머지 칸은 r4 그대로다.
  - :43 판정 꼬리에 `·R52 76674303`이 붙었다.
- 생성기 재실행 결과 4문서와 proof가 bytes 같다.
- 검토자 판정이며 최종 승인 아님

# G04-F3-HOLD 종결 r5 재확인 R4(pB)

## 0. 입력과 방법

| 항목 | 내용 |
|---|---|
| 알림 | root r199. 판정 R52 `decision-r52.json` `76674303` |
| 대상 r5 | `report.md` `591be196`, `ci-values.json` `1725f018`, `proof-closure.json` `a547f5d1`, `make_closure.py` `628d3f12`(r4와 같음)<br>`candidate/`: 배정표 `796757d6`. 경계 `95bae7e5`·사례 `019e9a15`·검토 `b7c7d524`는 r4와 같음 |
| 이전 | 내 R3 `review-pb-r3/report.md` `d239d832`(PB-CL-05) |

- **r4 재구성:** r5 값에서 두 행과 판정 꼬리를 r4 값으로 되돌렸다. 두 행의 r4 문구는 R3 때 뽑은 r3→r4 비교에 있던 원문이다. 같은 생성기로 `--final --base d11b5ae…`를 돌렸다.
- **결과:** 4문서가 r4 hash(배정표 `e57ace6e` 포함)와 모두 같다. 그러므로 값에서 바뀐 키는 `NEW_ROWS`와 판정 꼬리 둘뿐이다. 그 재구성본과 r5 출력을 줄 단위로 비교했다(scratch, 끝나고 지움).

## 1. 바뀐 곳(r4 → r5, 전수)

| 자리 | r4 | r5 | R52 대조 |
|---|---|---|---|
| 배정표 :54 DEF-G15-R1 책임 칸 | 후속 S3(U2 공개 뒤, 작성 p8·검토 pA) | 후속 S2(DEF-G15-SLOWDISK R1 경로, U2 공개 뒤, 작성 p8·검토 pA) | 맞음 |
| 배정표 :54 상태 | `RECORDED_FOLLOWUP_S3 — 구현 WIP…` | `RECORDED_FOLLOWUP_S2 — DEF-G15-SLOWDISK S2 유지(실장비 재현 시 S1, 결정 R52). 구현 WIP…` | 맞음(SLOWDISK 판정 r1의 "S1 if reproduced on a real device"와도 같음) |
| 배정표 :55 DEF-G15-R3 책임 칸 | 후속 S3(U2 공개 뒤 G04 sealer 계열 첫 단위, 작성 pA) | 후속 S2(DEF-G15-SLOWDISK R3 경로, U2 공개 뒤 G04 sealer 계열 첫 단위, 작성 pA) | 맞음 |
| 배정표 :55 상태 | `RECORDED_FOLLOWUP_S3 — r2 수락…` | `RECORDED_FOLLOWUP_S2 — DEF-G15-SLOWDISK S2 유지(실장비 재현 시 S1, 결정 R52). r2 수락…` | 맞음 |
| 배정표 :43 판정 꼬리 | …`·R51 799b9c22 …` | …`·R52 76674303 DEF-G15-R1·R3 행 등급 S2(DEF-G15-SLOWDISK 경로)` | 맞음. hash 접두는 직접 계산과 같다 |

- 두 행의 범위·근거 칸과 나머지 상태 문구는 r4와 bytes가 같다.
- 칸 수(구분자 7)는 이웃 행과 같다.
- 다른 문서와 다른 행은 바뀌지 않았다.

## 2. 생성기와 검사

| 실행(scratch) | 결과 |
|---|---|
| r5 `--final --base d11b5ae…` | exit 0. edit 36. 4문서와 `proof-closure.json`이 작성자 산출과 **bytes 같음** |

- **proof 검사:**
  - 후속 12/12이고, DEF-G15-R1·R3는 `row RECORDED_FOLLOWUP_S2`로 대조된다.
  - 묵은 구절 11개 0
  - 미정 문구 수는 입력과 같다(2/1/4/1).

## 3. 운영

- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 생성기는 scratch `--out`과 `-B`로만 돌렸다. 종결 폴더에 `__pycache__` 0을 확인했다.
- 작성자 산출은 읽기만 했다.

## 종결 r6 바뀐 줄 재확인 R5(rcy-claude-pb, ACCEPTABLE S3 0) 원문

ACCEPTABLE — G04-F3-HOLD 종결 r6 바뀐 줄 재확인 R5(rcy-claude-pb, root 알림 r201) / OPEN S0 0 · S1 0 · S2 0 · S3 0.
- r5→r6에서 바뀐 곳은 셋이다.
  - (1) 배정표 :57 OBS-G04F3-TEST-COMMENT 상태 칸이 `CLOSED_IN_CLOSURE_COMMIT — …(결정 R53)`이 됐다.
  - (2) :43 판정 꼬리에 `·R53 5ee1aa30`이 붙었다.
  - (3) 판정 밖 맞춤으로, 검토 문서 종결 절 "닫지 않는 것 → 후속"에서 그 항목 한 줄이 빠졌다(12→11).
- (1)·(2)는 판정 R53과 맞다.
- (3)에 찬성한다. 같은 commit이 그 주석을 고치므로, 목록에 남겨 두면 사실과 어긋난다(root 확인 요청 사항).
- 함께 들어갈 시험 주석 변경은 행 설명대로 주석·docstring만 +5/−3이고, docstring을 비운 AST가 기준과 같다.
- 생성기 재실행 결과 4문서와 proof가 bytes 같다.
- 검토자 판정이며 최종 승인 아님

# G04-F3-HOLD 종결 r6 재확인 R5(pB)

## 0. 입력과 방법

| 항목 | 내용 |
|---|---|
| 알림 | root r201. 판정 R53 `decision-r53.json` `5ee1aa30` |
| 대상 r6 | `report.md` `1ea23360`, `ci-values.json` `423b2df0`, `proof-closure.json` `a79da725`, `make_closure.py` `628d3f12`(r4·r5와 같음)<br>`candidate/`: 배정표 `9ae7131f`, 검토 `c7775347`. 경계 `95bae7e5`·사례 `019e9a15`는 r5와 같음 |
| 함께 공개될 시험 주석 단위 | `build/obs-g04f3-test-comment/` 보고 `d0996e34`, 후보 `test_unfinished_recovery.py` `9e7e0495` |

- **r5 재구성:** r6 값에서 다섯 키를 r5 값으로 되돌렸다.
  - OBS 행 상태 칸: r4·r5 원문
  - `FOLLOWUPS`: OBS 항목을 다시 넣음
  - `FOLLOWUP_SOURCES`: OBS 출처를 다시 넣음
  - 판정 꼬리 둘: R53 앞까지
- 같은 생성기로 `--final --base d11b5ae…`를 돌리니 4문서가 r5 hash(배정표 `796757d6`, 검토 `b7c7d524` 포함)와 모두 같다. 그래서 값에서 바뀐 키가 이 다섯뿐임이 확인된다.
- 그 재구성본과 r6 출력을 줄 단위로 비교했다(scratch, 끝나고 지움).

## 1. 바뀐 줄(r5 → r6, 전수)

| 자리 | r5 | r6 | 대조 |
|---|---|---|---|
| 배정표 :57 상태 칸 | `RECORDED_FOLLOWUP_S3 — :451 '…해결되지 않았다'를 종결 뒤 사실에 맞춘다. 지금 고치면 시험 bytes가 바뀌므로 다음 변경 때` | `CLOSED_IN_CLOSURE_COMMIT — :230·:451의 미해결 서술을 결정 R50(CLOSED)·공개 commit d11b5ae에 맞게 고친 시험 주석 변경(OBS-G04F3-TEST-COMMENT 단위, 주석·docstring만, +5/−3줄)이 G04-F3-HOLD 종결 commit과 함께 들어간다(결정 R53). 책임 칸의 '다음에 이 파일을 고치는 단위'가 곧 이 종결 commit이다` | 맞음. 나머지 네 칸은 r5와 같다. 칸 수(구분자 7)는 그대로다 |
| 배정표 :43 판정 꼬리 | …`·R52 76674303 …` | …`·R53 5ee1aa30 시험 주석 행 CLOSED_IN_CLOSURE_COMMIT(종결 commit과 함께 고침)` | 맞음. hash 접두는 직접 계산과 같다 |
| 검토 문서 :165(종결 절 후속 끝) | `- OBS-G04F3-TEST-COMMENT: … 미해결로 적음(S3, 그 파일을 다음에 고치는 단위가 맞춤)` | (줄 삭제) | 판정 밖. 아래 의견 |

**(3)에 대한 의견:** 찬성한다.
- R53은 그 주석이 종결 commit과 함께 고쳐진다고 정했다. 그러므로 "이 종결이 닫지 않는 것 → 후속"에 남기면 공개 문서 안에서 서로 어긋난다.
- 배정표 행은 이력(책임 칸)과 닫힘(상태 칸)을 함께 남긴다. 그래서 추적이 끊기지 않는다.
- 값 `FOLLOWUPS` 11, `FOLLOWUP_SOURCES` 5에서 그 항목만 빠졌다.
- 후속 대조는 11/11이다. 그 행은 이제 `RECORDED_*`가 아니어서 대조 대상이 아니고, 출처도 필요 없다.
- 4문서에 그 주석을 미해결로 적은 다른 곳은 없다(grep: 남은 언급은 :57 행의 범위·책임 칸뿐).

## 2. 함께 들어갈 시험 주석 변경(행 설명 확인)

- **기준:** `c02e75a`(GS-P09b 후보, 종결 commit의 아래). 이 파일의 blob `90840881`은 d11b5ae·`0c79d80`과 같다.
- **diff:** `diff` 결과 **+5/−3**이다.
  - :229~230 주석 2줄 → 3줄: B안 시험 정정이고, G04-F3-HOLD는 U2로 R50 CLOSED, 예산 밖 지연·queue drop은 FIX5 한계
  - :451 docstring 1줄 → 2줄
  - 정정된 수치(+5/−3)와 같다.
- **동작 불변:** 모든 docstring을 비운 AST가 기준과 같다(`ast.dump` 비교). 주석은 AST에 없다. CR은 0이다.
- **문구:** 종결 절의 "닫지 않는 것"(FIX5 저장 계층 한계)과 같은 내용이다.

## 3. 생성기와 검사

| 실행(scratch) | 결과 |
|---|---|
| r6 `--final --base d11b5ae…` | exit 0. edit 36. 4문서와 `proof-closure.json`이 작성자 산출과 **bytes 같음** |

- proof: 후속 11/11(OBS 없음), 묵은 구절 0, 미정 문구 수 입력과 같음(2/1/4/1)

## 4. 운영

- 하위 에이전트 0, Workflow 0, 시험 실행 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 생성기는 scratch `--out`과 `-B`로만 돌렸다. `__pycache__`는 0이다.
- 작성자 산출과 시험 주석 단위 산출은 읽기만 했다.
