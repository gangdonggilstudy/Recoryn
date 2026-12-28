# 설계 v1.0 대비 구현 gap 통합 계획 (G01-C)

2026-11-22, 작성 C00. 기준 commit `3f4ee9f2d56b5a7a97e8dccb49399b5637babd4e`. 이 문서는 G01 분석 결과를 하나로 합쳐 등급을 정하고, 설계와 구현이 어긋난 항목을 결정하고, 후속 push 단위의 순서와 배정을 정한다. **구현 완료나 실장비 검증 완료를 선언하는 문서가 아니다.**

## 입력

| 문서 | 작성 / 검토 | sha256(LF) | 요약 |
| --- | --- | --- | --- |
| [G01-A 녹음·저장 gap](../reviews/g01-gap-recording.md) | w5:p7 Claude | `e7f4655a…bd6f` | 설계 요구 107행: DONE_VERIFIED 61, DONE_UNTESTED 6, PARTIAL 30, MISSING 6, EXTERNAL_GATE 3, DEFERRED 1. 시나리오 22행 별도 |
| [G01-A 교차 검토](../reviews/g01-gap-recording-review.md) | w5:p8 Codex | `cbe2b493…fbac` | DONE_VERIFIED 71행 전수 대조. 이견 5건(S1 1, S2 2, S3 2). 선택 version 반례 2건 실행 재현 |
| [G01-B AI·보안·UI gap](../reviews/g01-gap-ai-security-ui.md) | w5:p8 Codex | `1e3cd7c1…3e0b` | 83행: DONE_VERIFIED 44, PARTIAL 26, MISSING 2, EXTERNAL_GATE 10, DEFERRED 1 |
| [G01-B 교차 검토](../reviews/g01-gap-ai-security-ui-review.md) | w5:p7 Claude | `ff7ebe94…ac26` | 이견 17건(등급 10, 판정·근거 3, 누락 4)과 경계 6건. 결함 존재에는 이견 없음 |

두 작성자는 서로의 보고서를 보지 않고 썼다. 교차 검토는 상대 보고서만 대상으로 했다.

## 등급 결정

교차 검토의 등급 이견은 모두 "결함이 있느냐"가 아니라 "몇 등급이냐"였다. 결함은 모두 코드로 재현된다. 등급은 [품질 체계](../quality-system.md)의 정의로 정한다.

| 대상 | 원 등급 | 결정 | 근거 |
| --- | --- | --- | --- |
| G01B-040 동의 범위 | S0 | **S1, 최우선** | S0는 무동의 전송·비밀 유출·원본 대량 손실이다. 현재 모든 송신은 같은 실행 세대 안의 정확한 provider·endpoint·데이터 종류 grant를 요구하고, TTL·철회도 검사한다. 그 범위 밖으로는 보내지 않으므로 무동의 전송으로 보지 않는다. 다만 UI가 세션 범위·만료·정책 version을 고지하지 않았다는 사실이 사용자가 전체 세션에 동의했다는 증거는 아니다(G01CC-B01). 설계가 요구한 세션·기능 범위와 정책 version이 grant에 없어, 한 번의 동의가 TTL 안의 다른 세션 요청에 재사용된다. 권한 모델의 계약 위반이므로 S1로 두고 가장 먼저 고친다 |
| G01B-024 + G1A-89 선택 version | S1 / S3 | **S1 하나로 통합** | 사용자가 다시 고른 요약을 늦은 작업이 덮어쓰는 것을 공개 API로 두 번 독립 재현했다(G01AR-01, G01BR-19의 P2). 잘못된 게시다. 비교할 설정 키가 DB에 없으므로(G01CR-02) G-P03에서 영속화한다. latest pointer 분리·설정 키 표시·OUTDATED 표시는 S3로 남긴다 |
| G01B-067 + G1A-72 재시작 뒤 삭제 대기 | S1 / S2 | **S1 하나로 통합** | 같은 원인이다. storage에 DELETE_PENDING 목록 API가 없고 UI 목록은 메모리에만 있다. 사용자가 삭제를 요청한 원본이 재시작 뒤 남고 재시도할 길이 없다. G01-A 작성자도 S1로 정정했다(G01BR-18) |
| G1A-11·62·24 미확정 세션 | S1 / S2 / S3 | **한 단위로 묶어 S1** | 비정상 종료로 INTERRUPTED·PAUSED·CREATED가 된 세션을 사용자 경로(CLI·UI)로 확정·재개할 수 없다. 원본은 남지만 내보내기·전사가 막힌다. 교차 검토도 동의했다. G01B-066(복구 결과 표시)의 S1은 이 행으로 일원화하고 표시는 S2로 둔다 |
| G01B-046 비용 상한 | S1 | **S1 유지** | 사용자 cap을 검증된 요청 상한 없이 그대로 예약한다. strict 예산 요구가 실패한다 |
| G01B-012, 021·022, 030, 031, 032, 047, 066, 068, 069 | S1 | **S2로 조정** | G01BR-02~10의 근거를 받아들인다. 원본·게시·전송에 영향이 없는 우회 가능한 품질·표시·정책 문제이거나, 근본 결함이 다른 S1 행에서 다뤄진다 |
| G1A-35 사전 할당 버퍼 | DONE_VERIFIED | **해당 하위 요구만 PARTIAL S2** | 설계는 capture critical path의 사전 할당 버퍼 복사를 요구한다. 현재는 패킷마다 bytes를 새로 만든다. 성능 실패를 관측한 것은 아니다(G01AR-04) |
| G1A-73, G1A-93 일부 | DONE_UNTESTED | **해당 하위 요구 DONE_VERIFIED** | 기존 시험이 직접 확인한다(G01AR-02·03). 재시작 뒤 진입점, 서로 다른 폴더로의 오디오 반복 내보내기는 그대로 남는다 |
| 복원·import의 안전한 재개, 보존 정책 엔진 | 행 없음 | **MISSING S2 행 추가** | 두 보고서가 서로의 범위로 넘겨 양쪽에 판정 행이 없었다(G01AR-05, G01BR-22). 백업 생성은 이미 G1A-69(MISSING S3)이므로 새 행을 만들지 않고 S2로 올려 합친다(G01CR-04). 소유권은 아래 단위에서 정한다 |
| G01BR-11~17 | — | **받아들임(S3)** | 정적 describe는 PARTIAL로, 표시·경로 검증·비밀 읽기 시점 등 누락 행을 추가한다 |

## 설계·구현 불일치 결정

G01-A가 요청한 C00 결정이다. 설계 문서 개정은 아래 GD 단위에서 한다.

| 행 | 현재 구현 | 결정 |
| --- | --- | --- |
| G1A-15 BLOCKED 사유 | 동의·인증·capability·자원·예산 오류가 FAILED로 끝남. 기존 시험이 이 편차를 고정 | **설계를 따른다.** 오류 코드→BLOCKED(reason) 결정표를 구현하고, 편차를 고정한 시험의 기대값을 바꾼다(G-P07) |
| G1A-22 시작 실패 | RECORDING을 먼저 영속하고 장치 시작 실패 시 PAUSED로 둠 | **현재 동작을 설계에 반영한다.** 일부 트랙이 이미 수락됐을 수 있어 원본 보존을 우선한다. 대신 첫 블록이 수락되기 전에는 UI가 REC를 표시하지 않게 한다. 지금 UI는 장치 ready 직후 REC를 표시하므로(G01CR-01) 시험만이 아니라 구현이 필요하다(G-P07에 포함) |
| G1A-26 lease 만료 | 단일 재시작 coordinator 증명 | **현재 동작을 설계에 반영한다**(product-contracts B12와 일치). 다중 프로세스 worker를 도입할 때 다시 본다 |
| G1A-53 전사·요약 저장 위치 | SQLite `content_revisions` | **현재 동작을 설계에 반영한다**(product-contracts B11과 일치). 배치도를 고친다 |
| G1A-17 CANCEL_UNCONFIRMED | BLOCKED(REMOTE_UNKNOWN)+cancel_requested | **의미가 같으므로 현재 표현을 유지**하고 설계에 대응 관계를 적는다 |
| G1A-46 에코 완화 | 없음 | **v1.0 이후(DEFERRED).** 선택 파생 처리이며 v1.0 단계표에 없다 |
| G01B-032 수동 로컬 모델 | 세 파일 해시를 config key로만 사용 | **수동 디렉터리 허용(B13)을 유지한다.** 실행 전 digest를 고정·표시하고 "사용자 지정 모델"로 구분한다. 차단하지 않는다(S2). 다만 자체 해시 표시는 신뢰된 digest·출처·license와 대조하는 로드 검증(validation S04)과 다르다. 수동 모델의 신뢰 책임, 명시 확인, 검증 상태 표시, S04의 적용 또는 예외를 GD-P01과 G-P13에서 정한다(G01CC-B02) |

## 후속 push 단위

각 단위는 [push 단위 규칙](../collaboration/push-units.md)을 따른다. 순서는 경우의 수 문서, 구현, 상대 작업자의 독립 검토, RECHECK, C00 정확한 tree 검증, commit·push다. 작성자와 검토자는 서로 다른 세션이다. 공용 API·schema를 바꾸는 단위는 작성자가 계약안을 먼저 C00에 보고한다.

### 1차(S1)

| push | 대상 | 작성 / 검토 | 예상 파일 | 핵심 수락 기준 |
| --- | --- | --- | --- | --- |
| G-P02 | 동의 범위 F-SEC01 (G01B-040, 069 일부) | w5:p8 Codex / w5:p7 Claude | security/consent.py·gateway, ui/privacy.py, 관련 시험 | grant에 세션(또는 명시적 전체) 범위·기능·정책 version을 넣는다. 범위가 다른 요청은 송신 전에 차단한다. 기존 철회·세대 무효화 회귀를 유지한다. 실행 세대·철회 양순서와 범위 조합의 경우의 수를 둔다 |
| G-P03 | 선택 version CAS F-SUM02 (G01B-024, G1A-89 ABA) | w5:p7 Claude / w5:p8 Codex | content/store.py, app/ai.py, 관련 시험 | 게시 transaction이 전사·요약 선택 version과 설정 키를 기대값과 비교한다. 다르면 후보로 보존한다. G01AR-01의 반례 2행(선택 이동 후 같은 ID로 복귀)이 통과해야 한다 |
| G-P04 | 미확정 세션 확정 GF-01 (G1A-11·62·24), 복구 결과 표시 F-RECUI01 | w5:p7 Claude / w5:p8 Codex | storage/library.py, app/recording.py, app/recovery.py(신규), cli.py, ui/main.py | 상태별 허용·거부 표. 자식 프로세스 kill→recover→finalize→export에서 원본 SHA 불변, 재복구 멱등. 녹음 중인 세션의 복구·확정은 SESSION_LIVE로 거부(계약 단계 반례 G04-CE1). 복구 범위·누락·후보를 읽을 수 있게 표시. **재개는 제외**: 다른 실행·재부팅 뒤 이어 녹음하면 시계 기준이 달라 시각 정렬이 틀어지므로 GF-06과 함께 다룬다(C00 결정) |
| G-P05 | 재시작 뒤 삭제 대기 복원 GF-13 + F-LIFE02 (G01B-067, G1A-72) | w5:p8 Codex / w5:p7 Claude | storage/library.py(`pending_deletions`), ui/main.py | 재시작 뒤 목록과 재시도. 제거 실패 주입 뒤 멱등 완료. tombstone 유지 |
| G-P06 | 비용 상한 F-COST01 (G01B-046) | w5:p8 Codex / w5:p7 Claude | ui/privacy.py, security 비용 ledger, 관련 시험 | 모델·요청별 검증된 상한이 없거나 가격이 미상이면 strict 모드에서 차단한다. 보수적 UNKNOWN 유지를 보존한다 |

G-P04와 G-P05는 둘 다 `storage/library.py`와 `ui/main.py`를 바꾼다. 동시에 진행하지 않고 G-P04 push 뒤 G-P05를 시작한다. 1차 동안 C00은 아래 GD-P01과 시험 보강을 맡는다.

### 2차(S2)

| push | 대상 | 비고 |
| --- | --- | --- |
| G-P07 | BLOCKED 사유 결정표 GF-03 (G1A-15), 시작 실패 REC 표시(G1A-22), 사유별 다음 행동 UI F-UX02 | GF-03 뒤 F-UX02 |
| G-P08 | 트랙 건강·gap 범위 GF-04, 비정상 종료 유실 누계 GF-05 | 같은 schema 협의 |
| G-P09 | schema migration·backup GF-11, 백업 복원·import의 안전한 재개(G01AR-05) | GF-02·GF-06·GF-15의 선행 |
| G-P10 | 4 GiB 초과 내보내기 분할 GF-09 | 대용량 실파일 없이 경계 시험 |
| G-P11 | GPU_ONLY 정책의 요약 적용 F-RES02, 모델별 메모리 예산 F-RES01 | |
| G-P12 | 요약 basis 보존·표시 F-SUM01, 키보드 근거 탐색 F-A11Y01 | |
| G-P13 | 수동 로컬 모델 digest 고정·표시 F-MOD02 | 위 결정 반영 |
| G-P14 | 보존 정책 엔진(G01BR-22), 진단 연결 GF-12·F-OBS | 소유권은 단위 시작 때 확정 |
| G-P15 | 청크 seal의 root mutex 보유 축소(S2, G-P04 검증에서 발견) | 녹음 writer가 `storage/chunks.py`의 seal에서 root mutex를 잡은 채 fsync 3회·scan_prefix·rename·verify_bundle(재해시)을 한다. 부하 시 1초 이상 보유해 큐가 넘치며 블록 거부가 날 수 있다(G-P04 정확한 tree 검증 중 동시 부하에서 관측, 단독 실행은 유실 0). fsync·검증은 mutex 밖, rename과 catalog 기록만 mutex 안으로 옮기는 방향. 삭제·복구·확정 claim과의 불변식을 함께 검증 |
| G-P16 | 장치 실행 정책 저장(G-P11 재대조에서 발견) | 장치 정책(AUTO·CPU_ONLY·GPU_ONLY)이 저장되지 않아 매 실행 CPU_ONLY로 시작한다. G-P11a 뒤 로컬 Ollama 요약은 CPU_ONLY·GPU_ONLY에서 차단되므로 앱을 켤 때마다 기본으로 막힌다. 비밀이 아닌 일반 설정으로 정책을 저장·복원하고, 손상·미래 version은 CPU_ONLY로 fail safe, 정책 변경은 실행 snapshot에만 반영(config_key 불변). G-P11a 뒤 |
| G-P17 | 녹음 append의 fsync 내구성 단위 재검토(G-P15 CI에서 발견, S2) | 녹음 소비자는 블록(10ms)마다 root mutex 안에서 fsync 2회를 한다. CI 러너 디스크에서 1트랙 append 보유 p99 0.79초·최장 1.04초, 6초 동안 46블록 거부(run 45234308753). 느린 HDD·네트워크·백신 검사 볼륨에서 녹음 유실 위험. 대안: fsync를 mutex 밖으로(삭제 의도 뒤 쓰기 0 유지), N블록·시간 묶음 fsync와 전원 장애 손실 창 명시, 파일 저장 완료와 전원 장애 내구성 구분(제품 불변식). 계약에서 측정·선택 |
| 이후 | GF-02 고아 채택, GF-06 clock domain과 미확정 세션 재개(G-P04에서 분리), GF-07 정렬 연결, GF-10 inventory, GF-14 동기화 폴더, 사전 할당 버퍼, UI의 요약 후보 선택(G-P03 검토에서 확인: 지금은 API로만 고를 수 있음), 실제 유료 가격 catalog 항목(G-P06 뒤, 공식 출처 고정. G06R-07: billing profile version·최소 청구량·증분, 텍스트 상한 모델, Gemini 음성 과금 표현을 첫 항목 전 게이트로. G06R-08: 시계 되돌림·재설정 뒤 이전 기준으로 만료된 가격이 다시 유효해지지 않게 하고 재설정 확인 창에 안내), 고아 reader 종료 증명 자동화와 별도 library.sqlite의 DB-only 삭제 기록을 ConsentStore가 직접 보지 못하는 경계(G-P05 계약에서 분리), S3 묶음과 G15c는 [S3 묶음 계획](s3-bundle-plan.md)의 GS-P01~GS-P10으로 나눠 진행(GF-17은 S2, G01BR-11은 S2 기능 단위) | 선행 단위 뒤 |

### C00 단위

| push | 대상 |
| --- | --- |
| GD-P01 | 위 결정을 architecture·product-contracts에 반영(GF-19). G1A-22·26·53·17·46 |
| GT-P01 | `tests/unit/test_diarization.py::test_owned_hung_child_ack_before_return[timeout]`의 시간 제한에서 자식 시작 시간을 분리. L-P08 1판 정확한 tree에서 부하 중 1회 실패했고 단독 재실행 3회는 통과했다 |

## 통합안 확인

두 작성자가 이 통합안을 확인했다. 각자의 교차 검토 문서 끝 'G01-C 통합안 확인' 절에 있다.

- **w5:p7 Claude:** 이견 5건(S2 2, S3 3). G1A-22 REC 표시에 구현이 필요하다는 점, 설정 키가 DB에 없다는 점, 원 등급 표기, 백업 행 중복, 두 번째 독립 재현을 지적했다. 모두 위에 반영했다.
- **w5:p8 Codex:** 이견 2건(S2 2). 동의 범위 등급 근거의 표현, 수동 모델과 S04의 관계를 지적했다. 모두 위에 반영했다.
- 두 확인 모두 S0·S1 이견은 없다.

## 외부 게이트(이 계획으로 닫지 않음)

실장비 캡처 W01~W04, 전원 차단, 실제 모델·weights·음성 품질, 실제 Ollama·제공업체·계정·TLS·vault, 다른 GPU, clean VM, 서명, 법률 확인, VoiceLocal 소스는 EXTERNAL_GATE다. 두 보고서의 EXTERNAL_GATE 13행은 개발 gap과 합산하지 않는다.


## G09a D12: current-F2 wire 타입 기반 증분

기준 공개0c42의 복구 CI 세 작업 성공은 인수했다. 다음 정확10파일 단위는 순수 관리6종 codec과 canonical DTO 기반의 제품 결속이며 현재 작성 중이다. 원 S1 20행을 보존하고 local CAW26/CAN14 대상40을 계획하되 원70의 CAN08/13/14/15·CAM01~06 열 행과 실제 유지보수·권위·legacy/LOP는 남긴다. private 후보269/독립82·legacy296/29는 새 제품 PASS가 아니다. 새 제품 tree의 선택·독립검토·정확 full/coverage7/wheel·공개/원격 결과는 후속 인수하며 이 기록은 G09a 전체 또는 설계 v1 구현/실장비 완료를 뜻하지 않는다. 세부 범위와 경계는 [관리 계약의 D12 절](../testing/g09-migration-backup-cases.md) 및 [작업 배정표](../collaboration/assignments.md)를 따른다.

### D12 통합 준비 상태 갱신(전체 검증 전 스냅샷)

앞선 ‘현재 작성 중’은 최초 D12 초안의 상태다. 이후 후보5파일의 작성·322건/6목표/정적3종과 비작성자의 제품결속322건·독립 손9건·선택감사·타입 단언 민감도 검토를 인수했다. 기존 S1 의미20과 원70의 local대상40/보류10은 유지한다. 정확10 tree의 full core·coverage7·offline wheel·새 SHA 원격 CI는 이 갱신 작성 시점에 아직 실행하지 않았다. 이 문단은 전체 검증 전 준비 스냅샷이며 후속 전체 결론·공개 SHA/원격 run은 실제 Git/CI와 오케스트레이터 검증 기록으로 따로 결속한다. [제품 결속 독립 검토](../reviews/g09a-type-integration-review.md)의 한정 판정을 전체 G09a·실제 권위·Windows 실장비 완료로 확대하지 않는다.

## G09a D13 준비와 앞선 D12 실행 결과

앞선 D12의 검증 전 스냅샷은 그 작성 시점의 사실로 보존한다. 이후 정확 tree `d0b7dc0eb43f1fff91ed156f711213d1d069c3b5`에서 로컬30,467건이 오류/skip/xfail0으로 통과했고, coverage7·offline wheel Python87 raw 및 실제 부모/spawn 출처·독립 공개 증거 감사를 인수했다. 같은 tree를 commit `60f4dc6a1d26c6f074ebbbbe1d83d3cbdb63b6f3`으로 normal push해 실제 원격 일치를 확인했다. 이 문단 준비 시 CI45944181518의 optional-runtime은 성공, core3.11/3.13은 진행 중이었다. 최종 원격 결론은 같은 SHA의 실제 run과 X00 후속 인수 기록으로 별도 확인한다.

다음 D13은 legacy OUTPUT local wire 조합 하나만 추가하는 증분이다. caller의 profile 문자열·physical0/1·ABSENT·정확 jobs.core/1/FP·NULL3/빈 sidecar·hex64 digest 선언을 검사하며 실제 whole-file/DB/등록/복구 권위는 검사하지 않는다. BINDINGS/PLAN/S1 registry30·COMPLETE·공개 타입/서명은 유지한다. 기존322+손27=계획349와 예상 전체30494는 새 실행이 필요하고 formal70/4105/245·보류10은 변하지 않는다. 이 문단은 구현 전 준비 상태이며 새 제품 PASS·선행/신규 CI 성공·전체 G09a/v1/실장비 완료를 뜻하지 않는다. [관리 계약 D13 절](../testing/g09-migration-backup-cases.md)과 [작업 배정표](../collaboration/assignments.md)의 정확 범위·독립 검토·통합 게이트를 따른다.

### D13 통합 준비 상태 갱신(전체 검증 전 스냅샷)

앞선 D13의 ‘구현 전 준비’와 D12 CI 진행 중 문구는 그 문단 작성 시점의 사실이다. 이후 D12 공개60f4의 실제 원격 CI45944181518 세 작업 성공·ref/tree/message/trailer0을 재확인해 선행 게이트를 닫았다. D13 후보4의 작성349건/7.431초·단일목표2·정적3종과 비작성자의 새 제품결속 직접349건·독립 손27건·기존 control2건·실제목표2/control3·17.103초·OPEN0을 인수했다. 원27/기존322·formal70/보류10/4105/245는 보존했다. [제품 결속 독립 검토](../reviews/g09a-legacy-output-integration-review.md)는 local OUTPUT 조합과 실제 pytest/fixture 결속의 한정 판정이다. 이 스냅샷의 최종 정확8 tree·전체수집 예상30494/core/coverage7/offline wheel·공개/새SHA CI는 아직 실행하지 않았다. 후속 결과는 실제 tree/commit/ref/원격 run과 X00 인수 증거로 별도 결속하며 실제 whole-file/LOP/권위·전체 G09a/v1·실장비 완료로 확대하지 않는다.

## G09a private logical profile 후보 단위의 완료 경계

D14의 다음 단위는 공급된 논리 owned-object 집합에서 명명 current30 후보와 fixed expected를 제공하는 private helper다. source/test 작성2 및 root 선택감사 보조1을 정확3으로 묶고, semantic51+감사/property2의 private53과 원관리349의 결속을 검증한다. 관리 fixture/formal70·전체4105/명시245·원 S1/codec/API/DTO 의미는 이 private 선택으로 증가/완화하지 않는다.

완료 인수에는 현재 source hash의 실제53/준비포함60초·기존회귀/정적·single-site 실제목표와 MASKED/INVALID 분리·원349+private53=known402의 실제선정/phase/XML·비작성자 제품 검토·정확범위/tree full/coverage7/wheel 및 선행/새SHA 실제CI가 필요하다. 계약/허용목록·예상수집수·작성자PASS를 최종 통합/실제권위 완료로 바꾸지 않는다. 원 지시/하네스오류와 수정 시도·hash를 보존한다.

source의 새 Spec/helper는 private이며 inspect_schema/SchemaInspection CURRENT/public reader/facade/actual resource·DB권위가 아니다. 실제 engine 투영·schema내부version/DDL·고정FP/registry검증·단일물리 DB 전체사실·EMPTY/readonly/WAL·owner/ACK/입장/금융/삭제/operation 권위와 CPC02/03·CPH-ENGINE-01·기존ISD는 별도다. 격리 후보 작성 병행의 root 운영 지시와 실제 선행CI3 성공 후 공유 통합/푸시 gate를 구분한다. 전체G09a/v1 및 실장비 완료를 이 단위로 선언하지 않는다.

### D14 통합 준비 상태 갱신(전체 검증 전 스냅샷)

앞선 D14의 작성 전·CI 대기 문구는 해당 문단 작성 당시의 사실이다. 이후 선행 공개7cdf의 실제 원격 CI45962375807에서 optional-runtime·core3.11·core3.13 성공과 원격 ref/tree·전체 메시지/trailer0을 확인했다. 작성자 private53/5.403초·정확3 결합402·원S1 r2 21/관리349/관련45·원4개 목표 assertion FAIL을 인수했다. 비작성자의 새 직접53·독립 손12·결합402·독립2개 site 목표3 FAIL/15.508초도 별도 인수했다. CPR-01의 catalog 모순 경로 증거 공백과 초기 후처리 INVALID 이력은 보존했으며, 후속 고정 정상6/fault6의 실제 RuntimeError·raise 도달·I/O0 및 registry 직접 구성 근거를 원 수집 분모와 구분해 검토했다. [private logical 독립 검토](../reviews/g09a-current-profile-logical-review.md)는 공급된 논리 목록의 명명 후보·고정 expected 반환과 결속에 한정한다.

원 관리349/formal70/4105/명시245와 기존 공개 codec/S1·fixture는 보존했다. 신규 private semantic51+감사1+property1=53이므로 세 파일 선택은402이며, catalog fault 보완12는 별도 내부 결함 주입 증거로 제품 수집 증가가 아니다. 최종 정확7 tree·전체 수집 기대30547/core/coverage7/offline wheel·새 공개/새SHA CI3은 이 스냅샷 시점에는 실행하지 않았다. helper5의 새 실제 private origin/smoke3도 후속 전체 gate에서 검증한다. 실제 결과는 동결 tree/commit/ref/원격 run과 X00 인수 증거로 별도 결속한다. raw SQLite/engine 투영·실제 shape/metadata/pointer/단일DB 완전성·CURRENT·reader/owner/ACK/입장·금융/삭제·전체 G09a/v1·실장비 완료로 확대하지 않는다.


## G09a D15: S1 읽기 오류 경계의 한정 증분

앞선 D14 검증 전 스냅샷은 그 시점의 사실로 보존한다. 이후 정확 tree16f4da1f8489c963b027c4bfc21752a834687828에서 로컬30,547건·coverage7·offline wheel Python87·copy/wheel 부모와 실제 spawn 출처/원 smoke3를 인수했다. 같은 tree를 공개 da02c88ca1a6a1aa8e744372fa965c7f4defad60으로 통합했고 CI45981847846의 core3.11/core3.13/optional 세 작업 실제 성공·fresh remote=HEAD=tracking/tree·유일 부모·전체 메시지/trailer0을 재확인했다. 이 완료는 공급된 논리 객체 목록의 private current 후보 선택에 한정한다.

D15는 기존 S1 public 동작을 유지하면서 원 try 몸체를 private 읽기 함수로 분리하는 증분이다. public expected lookup의 catch 밖 위치·닫힌 ValueError·caller connection/transaction·원 cleanup 우선순위·기존 S1/codec/DTO/fixture는 보존한다. 새 classifier/reason/inspect_schema·retry·최초 오류 보존/native cleanup 보장·운영 권위를 추가하지 않는다.

원 planned349/private53=402에 로컬 seam 의미20+literal audit1=21을 별도 유한 allow하여 정확3의 예상 선택은423이다. caller route35와 node21·기존 S1 21의 중복 포함을 구분하고 formal70/4105/명시245·보류10은 변하지 않는다. 수락 조건은 고정 손 정상7read·wire490/오류·context/cleanup/마지막 stamp 도달·원 단언/역 AST·실제 선택/phase/XML·6개 단일 site 및 M04 control 정정의 보존·비작성자 제품 검토다. 작성자 PASS나 준비 도구를 전체 검증 완료로 확대하지 않는다.

최종 정확7 tree의 수집 기대30568/core 단일 실행·coverage7/offline wheel87·copy/wheel 부모/실spawn 함수5와 원 smoke3+seam 정상2·실제 선행/새SHA CI3은 별도로 닫아야 한다. 이 절은 범위와 완료 조건이며 D15 전체 검증·공개·새 CI 성공 선언이 아니다. [D15 한정 계약](../testing/g09-migration-backup-cases.md)과 작업 배정표의 실제 실행/독립 인수 근거를 따른다. readonly/whole-file/실제 shape·metadata·driver mapping·engine/owner/ACK/C1/CR/권위 및 전체 G09a/v1·Windows 실장비는 여전히 후속이다.


### D15 통합 준비 상태 갱신(전체 검증 전 스냅샷)

D15의 앞선 완료 조건은 유지한다. 이후 고정 source50baf4ac/unit eaabc9f8/root property9388dded에서 작성자 신규21/route35·준비포함4.448초, 원402 및 결합423·단일6목표 assertion FAIL·정적3종을 인수했다. 작성자175봉인+final176과 실제 phase/XML 각1·오류/skip/xfail0·source 역 module AST/원 unit prefix를 X00이 직접 대조했다. 준비와 종료감사에서 서로 다른 archive raw/Git-show LF·공유 raw/archive raw 가정 오류2가 있었고 원본/정정 증거를 보존했다. 제품·시험·손 기대 변경이나 해당 오류로 인한 시험 재실행은 없었다.

비작성자 p8의 원21/35·준비포함4.760초와 결합423·5.140초·독립6가족/11관측 및 원 M02/M06 재적용의 실제 목표 assertion FAIL2·MASKED/변이INVALID0·제품OPEN0을 별도 인수했다. 독립 fake의 최초4관측은 marker 문자열2개가 봉인 값과 달랐으며 원 코드/결과를 보존한 뒤 해당4만 정정 재확인했다. 유효11의 계보는 원7+정정4이고 최초 변형4를 exact literal 성공으로 소급하지 않는다. [독립 제품 검토](../reviews/g09a-sqlite-read-error-seam-review.md)는 이 좁은 읽기 경계에 한정한다. X00은 검토봉인75/고정입력197과 정상·두 mutant의 실제 파일 각449/비overlay446 raw를 재해시했다.

원 common 계약과 이 상태 전사, H03 snapshot·공식 review를 정확7에 묶어 검증한다. helper5의 정적 변경 인수는 실행 성공이 아니다. 정확 최종 tree의 수집 기대30568·단일 core/full·coverage7·offline wheel87·copy/wheel 부모와 실제 spawn의 함수5/원 smoke3+seam 정상2·통합/공개/새SHA CI3은 이 스냅샷 시점에 아직 실행하지 않았다. 후속 결론은 실제 tree/commit/ref/run 및 X00의 별도 인수로 결속하며 전체 observer/G09a/v1·권위·Windows 실장비 완료로 확대하지 않는다.


### D16 공급 inventory pure projection(실행 전 범위)

D14 이름 집합 후보와 D15 SQLite 읽기 경계를 보존하고, 공급된 immutable tuple의 구조/raw 참조·좁은 engine descriptor 검증 및 분할을 기존 실제 matcher에 연결한다. 작성 source/unit2와 root property companion1이 제품/시험 후보 범위이며 공용2·H03 snapshot1·비작성자 review1을 포함한 정확7을 예정한다. 공유 Git과 최종 통합은 X00만 수행한다.

별도 독립 손 FIX1 CLOSED2/새OPEN0 및 root 선택·companion 전사 CLOSED6/OPEN0은 정적 인수 사실이다. 새 PRIVATE-INV151+비semantic2=153, 기존423과의 예정 합집합576·예상 full30721은 실제 실행 PASS가 아니다. formal70/4105/명시245·보류10·원fixture/golden은 유지한다. 원 OPEN/기대 오류·준비/감사 실패 및 새 source의 최초 실패를 보존하며 손 관측과 actual API 실행을 혼동하지 않는다.

완료 조건은 exact domain/오류/None/반환5·깊은 불변/분할 계수·실제 matcher1회와 인자·I/O0·원 AST/SQL 보존·유한 선택/phase/XML·실제 source site 단일 변이·비작성자 제품 검토다. 이후 최종 정확 tree에서 전체 단일 실행/coverage7/wheel87·copy/wheel parent/spawn 출처, 전체 메시지/trailer0·범위 commit/push/실remote·새SHA CI3를 별도로 닫는다. 이 스냅샷은 해당 완료를 선언하지 않는다.

실제 collector/단일 DB 완전성·shape/FK/data·readonly/WAL/cut·metadata/journal/pointer·CURRENT/EMPTY·owner/ACK/복구/삭제/금융 권위와 전체 G09a/v1·실장비는 후속이다. [D16 유한 계약](../testing/g09-migration-backup-cases.md)과 배정표의 실제 증거/인수를 따른다.


### D16 R1 실제 실패와 PRODUCT-FIX1(검증 전 계획 갱신)

원source156/unitc780의 정상153/원423/결합576과 별도 비작성자 결합576 PASS는 고정 증거로 보존한다. 독립8 중 P08이 actual Projection/matcher1을 반환해 계약 None/0와 다른 제품FAIL로 인수됐으므로 D16PR-01은 OPEN이다. 최초 결합selector291/call0 INVALID와 실제P08 FAIL, 정상 실행/준비·raw전사/encoding 오류와 peerTEMP root직접읽기 한계를 구분한다. 원8mutation의7목표FAIL/BOOL_AS_INT INV065 MASKED도 그대로 보존한다.

별도 PRODUCT-FIX1은 raw autoindex owner fullmatch에서 대소문자무시를 없애는 한span과 회귀1만 추가한다. 원151/core/153부분집합·formal70/4105/245/보류10·제품source/unit2 범위와 최종정확7은 유지한다. 새 local1로154/원423과합577·full예상30722가 현재계획이다. 원153/576/30721 문서와 실행은 역사적 증거로 남는다. 원/수정 source의 같은회귀 actualFAIL→PASS·새정상/정적·단일site·비작성자 제품 재확인 전에는 성공/OPEN종결로 바꾸지 않는다.

원 공용prefix/문구정정은 보존하고 실제새hash/반례재현·원source보존·정확최종tree의단일full/coverage7/wheel87·부모/spawn출처6와원3+2/새2·메시지/trailer0·범위commit/push·실remote/newCI3를 별도 닫는다. 이 스냅샷은 실행성공이나전체observer/G09a/v1·Windows실장비/운영권위 완료를 선언하지 않는다.


### D16 FIX1 통합 준비 상태(최종 전체 검증 전 스냅샷)

source1bf8/unit a871/property10f에서작성자회귀actualFAIL→PASS·신규154/원423/결합577·정적3종을인수했다. 비작성자의577/독립8PASS와flag역변이1의지정actualP08 assertionFAIL로D16PR-01이FIX1 CLOSED1/잔여0·새OPEN0이됐으며 원R1 OPEN1/FAIL·selector INVALID와모든원증거는보존된다. 작성자새8site의controlPASS→목표FAIL8도원INV065 MASKED와명시INV078재매핑을구분해인수했다. rootpeerTEMP직접읽기한계와wrapper code_file/actualunwrap출처의구분은별도기록한다.

원151/153부분집합에회귀1을추가한154·원423과합577·full예상30722·formal70/4105/245/보류10불변을유지한다. [현재독립제품검토](../reviews/g09a-supplied-inventory-projection-review.md)의3파일은최종제품/시험후보와byte동일하다. QA도구5의정적인수는완료됐지만실행성공이아니다. 도구검토의root키/import가정오류2도제품/full실패로합치지않고보존했다.

공용상태·H03snapshot·공식review를포함한정확7의451파일/비소유444와단일full30722/coverage7/wheel87·부모/spawn함수6/원3+2·새2·전체메시지/trailer0·범위commit/일반push/실remote/newSHA CI3는이스냅샷시점의후속gate다. 최종tree와실행/인수/실ref/run으로결론을결속하며전체observer/G09a/v1·실장비·운영권위완료는아직아니다.


### D17 private main inventory 수집 — 선정 정상 관측, 통합 검토 진행

D16 공급 tuple 검증/투영과 matcher를 보존하고 caller 소유 연결에서 main stamp/schema/table_list/table·index PRAGMA를 읽는 private collector를 추가한다. budget은 exact int1..signed64max 두 필드의 frozen/slots/repr=False 값이며 cursor 전 검증, query별 own cursor finally close, bounded fetchmany/EOF, 누적 row/UTF8 비용, 엄격 description/row/cell 및 raw metadata/bijection/engine/stamp 순서를 검사한다. 실제 D16에 raw facts를 위임하며 기존 결과5/None/오류를 유지한다. 생성된 연결·운영 caller·transaction/handler 설정 변경·snapshot/readonly/ownership/ACK·CURRENT/EMPTY 권위를 제공하지 않는다.

root 승인 private119+감사1=새120, 기존577과 합697이다. formal70/기존 semantic4105/명시 비교245/보류10·fixture/golden은 불변이다. sourceec384a2a/unit8829ee5d와 root companion8beacd0e의 격리 선정 검증에서 작성자120/577/697·각phase/XML1/정적3·실제 parent/spawn/I/O0을 인수했고 신규120 준비포함6.738403초였다. 원 하네스 INVALID3과 정적 준비 오류·원 손 OPEN/정정 이력을 보존한다. 작성자 관측을 비작성자 최종 제품승인이나 전수 검증으로 확대하지 않는다.

독립 실제 제품 검토와 정확 source 단일 변이10의 결과 인수, 공용 상태 및 정확7/452파일·비소유445의 tree 봉인과 full예상30842 단일 실행/coverage7/wheel87·copy/wheel origin8·원 smoke/새2는 아직 후속이다. source/unit/property3+case/gap2+H03 snapshot1+새 공식 review1을 한 원인 단위로 통합한다. 전체 메시지/trailer0·실제 선행CI3·범위 commit/일반 push/실remote/newSHA CI3를 별도로 닫으며 whole observer/G09a/v1·실장비·실제 DB 권위 완료는 아니다.


### D17 최종 통합 후보(정확 tree 전체 검증 전)

sourceec384a2a/unit8829ee5d/root8beacd0e에서 비작성자 독립8/결합697의 각phase/XML1·실제 parent/spawn/pytest source·입력불변/I/O0·정적3종을 인수했고 새 제품 OPEN0/수정요청0이다. 독립 empty의 실제 D16/matcher·결과5/반환 identity, protocol E와 읽기 E→close F의 실제 순서를 확인했다. 작성자10은9목표 assertion FAIL/CM05 MASKED1/INVALID0, 독립 stamp/fetch2는 control PASS→목표 assertion FAIL2/새MASKED·INVALID0이다. CM05의 E/F mutant body 미도달은 보존하며 독립2를 그 소급 종결이나 신규 고유 fault site2로 합산하지 않는다.

공식 비작성자 보고는 원 R1 prefix와 독립2 결과를 함께 보존한다. 원 작성 INVALID3·비작성자 후단 감사 오류2·root raw 메시지/format LF 가정 오류와 실제 제품 관측을 구분했다. 공용 preliminary·QA metadata 정정·source pin 값1 delta와 최종 도구/문서 인수도 각각 구분한다. formal70/legacy semantic4105/명시 비교245/보류10·원 fixture/golden 및 새119+감사1/기존577과합697은 불변이다.

목적이 같은 private 구현/회귀/직접 문서 정확7을 한 단위로 통합하고 범위 밖 dirty 문서는 제외한다. 새 revert가 후퇴 단위이며 DB/사용자 파일 migration은 없다. 후속 caller 의존이 생기면 해당 의존을 확인해 회귀/CI로 검증한다. 이 스냅샷은 최종452/비소유445 tree의 full예상30842 단일 실행/coverage7/wheel87·origin8/새smoke2·범위 commit/일반 HTTPS push·실remote/newSHA CI3 완료 선언이 아니다. 전체 observer/G09a/v1·실장비·실제 DB/readonly/snapshot/운영 admission·owner/ACK/native 한도/내구성은 후속이다.


### D17 전체 검증 전 계측 gate의 추가 이력

위 unit8829의 정상 선정 검증 스냅샷과 원scope40d3는 그대로 보존한다. 전체 검증 준비에서 시험의 None-only trace 단언이 실제 CTracer와 충돌했고, 원 CINV001이 제품 본문 전에 실패한 기록을 남겼다. 부분선정85% floor의 별도 거부·중간 관측 손실/timeout도 원자료로 남겼으며 전체30842/85% 기준은 완화하지 않았다. source와 semantic oracle는 변경하지 않았다.

FIX1 unit38e의120 nocov/697cov·정적3·source10 변이9목표/CM05 MASKED1은 작성 관측이었다. 독립 CINV001의 실제 pytest PASS와 후단 raw38 위치 감사 실패를 구분했다. coverage multiline 정규화3195/3196/3197→3195를 고정해 saved JSON의 canonical36·원3branch·정상 budget return을 재실행 없이 확인했다. 저장되지 않은 budget-valid 계수는 직접 관측으로 바꾸지 않았다.

그러나 최초 독립 CINV116은 원제품 oracle PASS 뒤 callback 복원 단언에서 실제 call FAIL1이었다. 두 helper는 H→K 각1회 후 H236/176회 재호출·return H를 보였다. 원 CAPABILITY/close identity·source11/global G/map0의 성공으로 최신 local 복원 실패를 가리지 않았다. 원26+self와 R1/작성806을 보존하고, initial 등록frame의 최신 continuation을 not-relaying pop 전에 보존하는 단일 시험 계측 FIX2를 별도 배정했다. 다음 최종 상태절의 정확 hash/독립 재확인 전에는 D17TR-01이나 전체 gate가 닫히지 않는다.


### D17 최종 FIX2 선정 경계 종결과 전체검증 후속

sourceec384a2a/root8beacd0e와 손 입력/분모를 보존하고 unitda9d3b71의 initial 등록frame 최신 continuation 보존 한 span을 인수했다. 원38e 역raw/AST·모든 단언/다른 정의가 같고 원scope40d3/helper3e는 실행하지 않았다. 최종hash 작성120nocov/697cov·정적3과 원10 변이9목표/CM05 MASKED1/INVALID0을 확인했다. 같은plugin 작성회귀의 K복원 PASS와 최초 coverage/manual 사전조건 INVALID1은 별도다.

최종hash의 비작성자 기존 CINV001cov/CINV116nocov 각1회는 XML각1/phase각3 PASS·새오류skipxfail/INVALID0이었다. 전자는6.872805초에 실제 CTracer·canonical36/원3branch·budget 정상복귀·global identity/map0을, 후자는1.634567초에 H→K각1/H재호출0/return K/global G와 source11/동일 CAPABILITY·close3264·I/O0을 확인했다. X00은45+self·원e88 rawprefix를 보존한 새공식40de295a·실제JSON/XML을 인수했다. 원 raw38 좌표감사 실패·원38e callback callFAIL/H236·176회·작성오류는 남긴다.

D17TR-01 종결은 이 선정된 실제 CTracer/G·A·B·H→K 경계뿐이며 임의 tracer/모든frame·native driver/파일/WAL/snapshot/owner·ACK/운영입장 권위 승인이 아니다. 원source 검토/독립변이2는 과거조건 증거, 최종unit 독립실행은 기존2뿐이다.119+감사1/기존577/합697·formal70/4105/245/보류10·fixture/golden은 그대로이며 후속 native 후보4는 미실행/별도다.

새 final7-trace-fix2의 정확scope·도구pin/비작성자 상태전사 검토 뒤 실제452/비소유445 tree를 만들고 full예상30842 단일실행·85%/coverage7/wheel87/origin8/smoke를 검증한다. 이 상태snapshot의 전체/게시승인은 아직 후속이며 실제 immutable state/final·commit/tree/message/trailer0·fresh 선행CI3·일반HTTPS push/새동일SHA CI3로 닫는다. 원scope·원자료·무관dirty4/최신H03를 보존하고 전체v1/실장비 완료로 확대하지 않는다.


## G09a D18: 실제 native 메모리 연결의 유한 관측 보강

앞 D17의 검증 전 상태·callback/coverage 실패와 원 CI3.11 실패는 각각 해당 시점의 기록으로 보존한다. 이후 D17 sourceec384a2a/unitda9d3b71의 정확 전체30,842건·coverage7/offline wheel87·copy/wheel 부모/실spawn 출처를 인수했고, CI3.11의 UI 비동기 완료 대기 시험만 별도 두 파일 단위로 보정했다. 공개 `6622c1f7c65f32cbfeff9eccb171d420ac6c8598` / tree06b8218c의 CI46123097168에서 core3.11·core3.13·optional-runtime 실제 성공3과 ref·전체 commit 메시지/trailer0을 확인했다. 이 결과는 전체 설계 v1.0·실장비 완료가 아니다.

다음 D18은 제품/source를 바꾸지 않고 실제 SQLite `:memory:`의 private collector 시험4를 추가하는 한 단위다. 빈 입력은 builtin direct/forwarding을 별도 연결에서 비교하고, row quota·R08 Projection·R08 inner-text quota를 forwarding 각1로 관측한다. semantic4/node4/native5·고정 fixture181424B/a7285387을 채택하며 원697+4의 결합701/전체30846은 실제 수집 전 계획 수다. formal70/legacy4105/명시245·보류10·옛 source/fixture는 불변이다.

직접 builtin의 native fetch/close/C-return identity UNOBSERVED와 read-helper 반환·계약 도출을 forwarding4의 실제 위임/실측과 구분한다. caller factory/TX·연결 생존·hook 동작·raw leaf11 동일성/negative prefix·실제 원 함수/호스트 래퍼·원본 복원·제품 I/O0을 검사한다. quota는 응답 행/UTF8 텍스트 비용이며 SQLite allocator 강제상한·readonly/WAL/안정 snapshot/단일DB 완전성/운영 권위의 증명이 아니다.

원 단독4는 실제 native5/phase12·오류skip0·준비3.847초로 통과했다. 같은 결과를 결합/전체 PASS로 바꾸지 않는다. 이후 root가 property-first의 기존 D16 감사 wrapper와 직접 globals 출처 단언의 정적 충돌 D18INT01을 식별해 원 재현·metadata 최소 수정·같은 wrapper 실제 호출을 유지하는 유한 후속을 배정했다. 실제 후속 결과 인수 전에는 예측 실패/새 성공을 완료 선언하지 않는다.

계획 단위는 시험/fixture/선택 감사3와 직접 case/gap·배정 snapshot·비작성자 신규 시험 검토4의 정확7, BASE453→최종455/비소유448이며 제품 source0이다. [D18 경우의 수·관측 계약](../testing/g09-migration-backup-cases.md)과 [작업 배정표](../collaboration/assignments.md)의 유한 실행/독립 검토를 따른다. 이 스냅샷에서는 새 정확 tree의 결합/독립 반례·민감도/full30846·coverage7/wheel87·새SHA CI3가 미완료이며 실제 state/final·tree/ref/run으로 후속 결론을 닫는다. 전체 observer/G09a/v1·Windows 실장비/실제 DB cut·CURRENT/EMPTY/입장/owner/ACK 권위는 별도다.


### D18 정확7 통합 준비 상태 갱신(최종 전체 검증 전)

앞 절은 단독4 뒤 원 호스트 충돌을 정적으로 식별한 당시 snapshot이다. 이후 원 property-first는 control1 PASS/시험 전제FAIL4·native0으로 실제 재현됐고 원 실패를 보존했다. 출처 판단 한 식만 unwrap해 원 wrapper 실제 호출을 유지한 unit9732ba45/fixturea728/root property6b44를 인수했다. 수정 단독4/hosted5는 각각 PASS·native5, 준비3.955/3.843초이며 원 source/입력/기대/prefix·AST는 그대로다.

동일 정확3의 property-first701은 원697 포함 정확 집합/XML 각1·2103phase·오류skip0으로 통과했다(준비7.795초). 새 native5와 S1 TEMP 파일DB20/읽기20·관리 I/O0을 구분했다. source 단일 span3은 control3PASS→실제 목표 assertion FAIL3/MASKED·INVALID0이다. NM02의 뒤 header LIMIT는 query-prefix 단언으로 검출했고 reason만으로 kill이라 부르거나 첫 실패 뒤 usage/raise 단언을 실행했다고 쓰지 않았다. 도달은 실제 값/예외와 고정 CFG 근거이며 직접 line-hit trace는 아니다.

비작성자의 같은3 hosted5 PASS/12.275초·독립 결과5/identity11·원 wrapped D16 RETURNED3와 leaf1 값동일 복제→identity 목표FAIL/P2 요청2·allocation1→단일 연결 목표FAIL을 별도 인수했다. 독립7/실native7·추가allocation0·원 source/부모spawn·복원/I/O0·정적3이다. source3 site와 독립 adapter2를 같은 고유 product fault5로 합치지 않는다. [공식 독립 검토](../reviews/g09a-native-memory-d18-review.md)는 report90404d82 raw 그대로 채택한 신규 시험 delta 한정 CLOSED/새OPEN0이다. 추정 경로/정적 alias/후처리 key 오류와 원 FAIL은 보존했고 정상 재실행0이다.

공용 preliminary2·UNIT pin1·tree helper의 X00 delta는 p8 비작성자 검토를, QA 원5 적응은 X00 비작성자 검토를 거쳤다. root 저장 XML 도구 점검·인코딩/adapter literal count 오류와 정정은 실제 제품/전체 실행이 아니다. source0·semantic4/node4/native5·원70/4105/245/보류10은 유지한다.

정확7/455파일·비소유448·전체 예상30846은 최종 snapshot으로 결속하되 이 갱신 작성 시 full1회/coverage7/offline wheel87·실제 copy/wheel 부모/spawn origin8·기존 smoke/새SHA CI3·commit/push는 아직 실행하지 않았다. 실제 immutable state/final·정확 tree·Git/CI에 후속 결론을 연결한다. 다음 기능 증분의 정적 준비와 별도 BASE/계약·실행 배정을 구분하며 전체 observer/G09a/v1·실제 DB cut·EMPTY/CURRENT/입장/owner/ACK·Windows 실장비 완료로 확대하지 않는다.


## G09a D19: bounded private profile-shape 사실 수집

D18 뒤 기준은 `643830e5883773e852dd2b9ab1c3e0b11492b154` / tree2de84c9d다. CI46142065244 core3.11·core3.13·optional-runtime 성공3과 BASE 인수는 기존 오케스트레이터 receipt/통지이며 이번 작성자가 원격을 재조회한 결과가 아니다. D18/D17과 아래 초기 실패·미검증 snapshot은 원형 보존한다.

approved scope127c47fe…·scope decision09348338…·FIX2 15e55ae6…·seam8514a583…·hand37a364de…에 따라 caller 제공 연결의 기존 실제 collector/D16/matcher 뒤 고정 component shape를 bounded read로 수집하는 private helper와 facts DTO를 추가한다. public S1 API2는 불변이고 default None의 매 read `_read` lookup·old2 host를 유지한다. 두 budget 선검사·독립 stage usage/shape 누적·read8/edge3/header6·원 E/F 및 기존 오류를 보존하며 FP-only mismatch만 별도 오류다. 전체 observer·CURRENT/EMPTY·owner/ACK/입장·운영 DB의 안정 cut/완전성·실장비를 인증하지 않는다.

기능95/가족15+감사1의 신규96이며 formal G09 분모 증분0이다. 손 inline255238B/54229132…와 독립 golden의 wire/FP를 사용하고 제품 기대값 생성기를 쓰지 않는다. D18 historical/effective whole-call 각5·rebinding6·coordinate5를 분리하여 원 provenance와 현재 source를 함께 결속하며 원 fixture181424B/a728의 전체 raw 역복구를 확인한다. [D19 경우의 수·관측 경계](../testing/g09-migration-backup-cases.md)에 유한 분할과 제외 사유를 둔다.

작성자 resume-r1은 기능95 PASS/감사1 FAIL 뒤 JUnit socket 차단으로 XML38B INVALID였다. resume-r2는 추가 비유일 치환을 실행 전에 보고해 BLOCKED였다. 실제 전사 결과를 대조한 뒤 metadata exact3 assertion 한 문장과 runner의 hook 전 platform.uname 선계산만 최소 수정했고 원 FAIL/INVALID는 보존했다. 수정 resume-r3의 정확3은 신규96/각 phase/완결 XML PASS·오류skipxfail0·준비포함20.799초 및 정적3종이었다. 후처리 집계 TypeError1은 별도 INVALID로 남기고 저장 자료만 재집계했으며 시험 retry0이다.

후속 명시 활성화의 exact4는 source9dc967aa…/unitd57eabf2…/fixture60d821ec…/root property f5f11756…이다. 단회 property-first 결합은 원 XML701과 신규96의 서로소 합집합 **797 PASS**(property3/unit509/API285), 수집 누락·추가·중복0·2391phase·완결 XML/오류skipxfail0·준비포함11.779초였다. 비소유452 raw·실제 부모/child 출처·관리 I/O0을 대조했다. 이 수치는 작성자 실측이며 오케스트레이터의 XML 재계수/증거 수신은 제품 독립 승인과 구분한다.

신규 native2/CREATE24·caller/cleanup과 F fault3건 close_completed=false를 원 기대대로 관측했다. 기존 D18 memory5와 S1 자기 TEMP 연결20/닫힘20을 따로 기록했다. quota는 응답 행/UTF8 text 비용이며 allocator 강제상한·파일DB/WAL/안정 snapshot/운영 권위의 보장이 아니다.

비작성자 pB의 [제품 독립 검토](../reviews/g09a-profile-shape-d19-review.md)는 R1의 실행기 출처 INVALID(S3)를 R2에서 실제 interpreter 직접 실행으로 해소한 뒤 독립 입력7 PASS와 단일 변이 A·B의 목표 assertion FAIL로 ACCEPTABLE·제품 OPEN0이었다. 작성자 변이20은 KILLED20·MASKED/SURVIVED/INVALID0이고 pB의 읽기 감사도 OPEN0이다.

계획은 runtime4와 직접 case/gap2·배정 snapshot1·공식 D19 독립 검토1의 정확8이다. 최종 정확 tree full(T-P01 BASE 기준 계획30943, 실제 수는 수집 대조로 확정)·coverage7·offline wheel87·새 SHA CI3와 범위 commit/push는 이 절 작성 시 후속이다. 기존 작성자96/797 성공을 그 후속 결과나 전체 G09a/v1·Windows 실장비 완료로 전사하지 않는다.

## G09a D20: current 후보의 registry 행·pointer 대조

D20의 기준은 `449006d2eb0456bb815e8908e7510f1317b4a7cc`다. D19는 395dc99로 공개됐고, 그 CI의 CRLF 해시 실패는 4e021d6에서 고쳤다. 배정표 정리는 449006d다. 규범 검사 순서의 마지막 단계를 private helper 하나로 추가한다. 그 단계는 expected registry 행과 observed 전체의 비교이고, 물리 user_version과 maintenance pointer 기술도 함께 한다. 계약과 분모는 [D20 경우의 수 절](../testing/g09-migration-backup-cases.md)에 있다.

공개 단위는 정확 8이다. runtime 4는 `src/recoryn/schema.py`, `tests/unit/test_schema_catalog.py`, native-memory fixture, root companion의 property 선택이다. 문서 4는 이 절, cases D20 절, [D20 독립 검토](../reviews/g09a-registry-d20-review.md), 배정표다.

진행은 Codex 사용을 줄인 형태다. 현재까지 root 범위, 비작성자 범위 검토, pA 구현, pB 제품 검토(변이 8 포함)를 마쳤다. 이후 비작성자 문서 검토, root 정확 tree QA, 공개 순서로 진행한다. 이 절을 쓸 때 정확 tree QA와 공개 CI는 아직 실행하지 않았다. D19의 다단계 손 준비·native baseline·QA 도구 재pin은 반복하지 않았다. 정확 tree QA는 D19 CI 실패의 후속 관측(QA-CRLF-PARITY)에 따라 Windows CI와 같은 CRLF 체크아웃에서 full·coverage·wheel을 돌린다.

이 증분은 public CURRENT나 운영 권위를 만들지 않는다. 다음 G09a 증분의 후보는 legacy·G1U·ABSENT 경로와 public inspector이며 범위는 따로 정한다. 전체 G09a·v1이나 Windows 실장비 완료를 뜻하지 않는다.

## G09a D21: current 후보 경로의 schema 분류

D21의 runtime 기준은 `55d995767c4117af7a47d9602a0877969cafd408`(D20 공개, CI 46279479748 성공3)이고 공개 BASE는 배정표 마무리 commit `2b5d9ba06afebe9230885542f8349489f205e745`(CI 46287632909 성공3)다. D20까지의 private 검사 연결 결과를 cases §8의 분류로 옮기는 private helper 하나를 더한다. CURRENT·INVALID·UNSUPPORTED·INDETERMINATE 네 분류만 다루고, 그 밖의 오류는 같은 객체로 전파한다. 계약과 분모는 [D21 경우의 수 절](../testing/g09-migration-backup-cases.md)에 있다.

공개 단위는 정확 8이다. runtime 4는 `src/recoryn/schema.py`(끝에 추가), `tests/unit/test_schema_catalog.py`, native-memory fixture, root companion의 property 선택이다. 문서 4는 이 절, cases D21 절, [D21 독립 검토](../reviews/g09a-current-inspection-d21-review.md), 배정표다.

진행은 D20과 같은 Codex 최소 형태다. root 범위 r1 → 비작성자 범위 검토 R1(S2 3건) → r2 → 재확인 ACCEPTABLE → root 채택 → pA 구현 → pB 제품 검토(변이 포함)를 마쳤다. 이후 비작성자 문서 검토, root 정확 tree QA(`qa_crlf_tree.py`로 CRLF 복제본에서 정적3·full·coverage 예산·wheel), 공개 순서로 진행한다. 이 절을 쓸 때 정확 tree QA와 공개 CI는 아직 실행하지 않았다.

S1 기술기의 ValueError는 기술할 수 없는 DDL과 shape 단계의 schema_version 변경을 구별하지 못해 이번에 분류하지 않았다. 이 증분은 public CURRENT나 운영 권위를 만들지 않는다. 다음 G09a 증분의 후보는 EMPTY·legacy·G1U·ABSENT 경로와, 연결·read 범위를 소유하는 public inspector다. 전체 G09a·v1이나 Windows 실장비 완료를 뜻하지 않는다.

## G09a D22: 빈 schema 분류와 current 경로 위임

D22의 기준은 `53f40239308b4ecf8693f3a025abe1c8a2889992`(D21 공개, CI 46301335323 성공3)다. D21의 current 후보 분류 앞에 빈 schema 판정을 두는 private 조립 helper 하나를 더한다. `sqlite_schema`가 비어 있으면 user_version과 freelist_count로 EMPTY·INVALID·UNSUPPORTED를 정하고, 비어 있지 않으면 D21에 그대로 위임한다. 계약과 분모는 [D22 경우의 수 절](../testing/g09-migration-backup-cases.md)에 있다.

공개 단위는 정확 8이다. runtime 4는 `src/recoryn/schema.py`(끝에 추가), `tests/unit/test_schema_catalog.py`, native-memory fixture, root companion의 property 선택이다. 문서 4는 이 절, cases D22 절, [D22 독립 검토](../reviews/g09a-empty-inspection-d22-review.md), 배정표(D22 행과 D21 마무리 행)다.

진행은 D21과 같은 Codex 최소 형태다. 지금까지 다음 단계를 마쳤다.

1. root 범위 r1
2. 비작성자 범위 검토 R1(S2 3건)
3. r2와 재확인 ACCEPTABLE
4. root 채택
5. pA 구현
6. pB 제품 검토(변이 포함)

이후 비작성자 문서 검토, root 정확 tree QA(`qa_crlf_tree.py`), 공개 순서로 진행한다. 이 절을 쓸 때 정확 tree QA와 공개 CI는 아직 실행하지 않았다.

EMPTY는 schema 사실이며 새 DB 생성·초기화 허가가 아니다. auto_vacuum=FULL에서 표를 지운 DB는 새 빈 DB와 구별되지 않는다. 이 증분은 public CURRENT나 운영 권위를 만들지 않는다. 다음 G09a 증분의 후보는 KNOWN_LEGACY·G1U·foreign 분류와, 연결·read 범위를 소유하는 public inspector다. 전체 G09a·v1이나 Windows 실장비 완료를 뜻하지 않는다.

## G09a D23: 단독 Jobs legacy 분류

D23의 기준은 `eaacff05ea8cf4965be1a93e423ad28a1ee3250b`(D22 공개, CI 46314262754 성공3)다. D22 None 경로의 첫 KNOWN_LEGACY로, 오늘 `JobStore`가 실제로 만드는 단독 Jobs DB와 그 이전 형태 네 가지(R0K0·R0K1·R1K0·R1K1)를 분류하는 private helper 하나를 더한다. 계약과 분모는 [D23 경우의 수 절](../testing/g09-migration-backup-cases.md)에 있다.

공개 단위는 정확 8이다. runtime 4는 `src/recoryn/schema.py`(끝에 추가와 D22 DTO pointer 타입 한 줄), `tests/unit/test_schema_catalog.py`, native-memory fixture, root companion의 property 선택이다. 문서 4는 이 절, cases D23 절, [D23 독립 검토](../reviews/g09a-legacy-jobs-d23-review.md), 배정표(D23 행과 D22 마무리 행)다.

진행은 D22와 같다. root 범위 r1 → 비작성자 범위 검토 R1(S2 2건) → r2 → 재확인 ACCEPTABLE → root 채택 → pA 구현 → pB 제품 검토(변이 포함)를 마쳤다. 이후 비작성자 문서 검토, root 정확 tree QA(`qa_crlf_tree.py`), 공개 순서로 진행한다. 이 절을 쓸 때 정확 tree QA와 공개 CI는 아직 실행하지 않았다.

KNOWN_LEGACY는 schema 사실이며 migration 허가가 아니다. inventory를 두 번 읽고, 두 결과의 일치는 caller의 안정 view 전제에 기댄다. 다음 후보는 Library·Content·security legacy와 G1U다. G1U는 D16 투영이 그 이름을 모르므로 투영 확장 설계가 먼저 필요하다. 그 뒤가 연결·read 범위를 소유하고 한 번 읽기로 정리하는 public inspector다. 전체 G09a·v1이나 Windows 실장비 완료를 뜻하지 않는다.

## G09a D24: 단독 Library legacy 분류

BASE는 D23 공개 `5ab85343f392d1c09bc388e71109f564fa5c2ac5`다. D23 CI46327376030 성공3은 root의 공개 기록에 있다. D24는 기존 private `_inspect_schema_with_legacy_jobs`와 같은 경로에서 Library 단독 H0G0/H3G0/H3G3을 더한다. 전체 catalog는 기존 Jobs4+Library3의7행이다. Library는 physical1만 legacy,0·2·음수는 INVALID,3 이상은 UNSUPPORTED이며 exact 객체와 고정 FP를 먼저 확인한다. 구체 분모·경계는 [D24 경우의 수 절](../testing/g09-migration-backup-cases.md)에 있다.

범위 r1·r2와 빈 Library 이력 조사는 D04 이전 root 작성이다. pB 범위 R1의 S2 D24R-01은 r2의 H3G0/version0 행과 제품7행 전체 손 literal 대조로 해소됐고 재확인 ACCEPTABLE 뒤 root가 채택했다. 이력 조사는 과거 생성자의 빈 schema 형태 조사이며 독립 oracle·실제 자료 이행·엄격한 child source 검증이 아니다.

runtime4는 schema.py의 세 줄 in-place+7행 append, unit의 기능16/감사1과 재결속, native-memory fixture의 source/prior-fixture 계열 hash4값, property의 선택 함수1+union1이다. 원3줄 역패치와 append 제거로 source BASE LF 전체를 복구하며 D18 좌표를 보존한다. fixture도 직전 D23 전체를 역복구한다. 문서4는 이 절·cases D24·[pB 원문을 담은 제품 검토](../reviews/g09a-legacy-library-d24-review.md)·배정표다.

D04 이후 구현·property는 pA, 제품 검토·정확 tree QA 실행은 pB, 문서·commit 메시지·범위안·조사 초안은 p9, 문서 검토는 p8이 맡는다. root는 배정·판정·통합·기록을 한다. D04 이전 root companion은 미사용이다. pA 작성 후보와의 byte 동일성은 같은 결정적 규칙의 재구성으로 확인했지만 파일 열람 이력을 확인한 것은 아니다.

작성자 첫 URI 실행기 실패16건은 원자료로 보존됐다. 후보·기대·분모를 바꾸지 않고 URI 해석기만 교정한 attempt2에서 신규17·회귀714·정적3을 PASS했다. pB는 LF/CRLF 각각999 PASS와 변이6 KILLED를 제출했고 필수 제품 OPEN0이다. docstring 비권위 문구 복원은 권고다. 제품 검토 PASS를 전체 완료로 올리지 않는다.

이 문서 작성 시점에 p8 문서 검토·D24 정확 tree QA/full·coverage 예산·wheel·실3.11·새 CI는 아직 완료 근거가 없다. root가 정확 tree를 조립하고 pB가 CI와 같은 CRLF 조건에서 QA를 실행한 뒤 root가 공개를 판정한다. D23의 과거 QA/CI 완료는 배정표 마무리 행에 별도 기록한다. D24 private 분류는 migration·초기화·owner/ACK 권위나 전체 G09a/v1·Windows 실장비 완료를 뜻하지 않는다.

다음 후보는 실제 완료 desktop Library 혼합8조합이다. p9 조사 결과를 root가 사실 근거로 인정하고 선택지2를 결정했다. D25 r1은 p8 범위 검토26f62416에서 CHANGES_REQUESTED였고, root가 D25R-01(D24 감사 prefix7 적응)·D25R-02(범위 검토자 p8)와 기능42+감사1 축소안을 채택했다. p9 r2(proposal-r2.md 94a10cf2)는 p8 재확인3c0a0f52에서 RECHECKED(OPEN0)였으며, root가 adopted.json 13bcfc07로 범위를 채택했다(D25_SCOPE_ADOPTED_BY_ROOT_BASE_PENDING). 구현은 미착수다. BASE는 D24 공개 commit·같은 SHA CI3 확인 뒤 확정하고 그때 구현을 배정한다. security/G1U·public inspector·두 번 읽기/readonly·관리 권위/운영 연결은 여전히 별도다.

## G09a D25: 완료 desktop Library 혼합 legacy 분류

BASE는 D24 공개2688a04a442fbcaa872fd3cec24214f93113ef0e다. private `_inspect_schema_with_legacy_jobs`의 catalog에 관측된 Library 시대4×Jobs K0/K1, 총8행만 더해15행으로 확장했다. H0G0/Content S0, H0G0/S1, H3G0/S1, H3G3/S1 각각에 Jobs R1K0/R1K1이며 physical1만 legacy다. exact 객체·고정 FP·그 뒤 user_version 순서, Jobs4의0/1·Library3의1 및 원 오류/None·두 inventory 경계는 보존한다. 새 조립 함수·추가 inventory 읽기·public API0이다.

p9의16 commit 새 생성 파일/최소 합성 이력 조사에서 root가 완료 desktop8조합(C03/C06/C08/C09/C15/C16/C19/C20)을 선택했다. 실제 사용자 DB/업그레이드나 독립 oracle가 아니다. FP·객체·version 기대는 별도 golden 손 literal이며 조사/제품 반환으로 만들지 않았다. R0 혼합·LC prefix·Library+Jobs만·security/U/G1U·부분/비관측 조합은 새 positive가 아니다. KNOWN_LEGACY는 migration·초기화·동의/비용·관리 권위·owner/ACK를 허가하지 않는다.

범위 r1은 p8의 D25R-01(전체7행 감사 충돌)·D25R-02(범위 검토자 p8)를 받았다. root가 두 정정과42+감사1 축소를 채택했고 r2는 p8 재확인 OPEN0 뒤 채택됐다. D24 감사의 비교 한 곳만 제품 prefix7 대 기존 profiles7로 적응하며 D23 43·D24 기능16/선택17 ID는 보존한다. 새 감사는15행 전체를 독립 literal과 대조한다. 생략47행은 기존 LJ/LL 회귀에 결속했다. 새 기능42는 PASS8/VERSION2/SHAPE6/MATCH14/READ3/QUOTA4/BUDGET5(N34/P8)다.

source의 docstring1줄+끝8행은 역패치로 BASE LF/함수 AST/좌표를 복구한다. native fixture의 source binding 및 prior_fixture/prior_source/current_source SHA4값을 재결속해 D24 전체 역복구와 기존 D18~D23 사슬을 유지했다. property는 pA가 선택 함수1+union1을 작성했다. 준비는 현재 생성자·READY·close 뒤 객체를 제거하고 재호출하지 않으며, SHAPE의 지정열/trigger 복원과 누적 quota R673/T95466의 exact·−1을 실제 확인했다.

pA는 신규43·세 모듈1042 및 정적3 PASS, 실패/재실행0을 제출했다. pB는 LF/CRLF 각각1042 PASS·동적 KILLED7+정책 감사 검출1(M06)·OPEN0을 제출했다. M06을 새 physical2의 동적 검출로 세지 않는다. 단독43과 회귀43도 고유 입력으로 중복 합산하지 않는다. [pB 제품 검토 원문](../reviews/g09a-legacy-desktop-d25-review.md)은 별도로 보존한다.

D24 CI46829485506은 core3.11/optional 성공, core3.13의 D24와 무관한 G04 성능1실패였으며 D23/D24 node는 양 Python PASS였다. root의 gate_amendment에 따라 pinned D24 runtime4로 격리 착수했으며 CI3 전체 성공으로 쓰지 않는다. **D25 공개는 G04-F3 수정 단위의 CI 성공 뒤**이고 실제 부모 CI3가 필요하다. 부모 runtime4가 바뀌면 재기준·재검토한다. G04-F3 단위의 진행 상태는 그 단위 기록이 맡는다.

이번 문서1단계는 D24 BASE에 cases/gap append·제품 검토 원문 수록 후보3과 D25 배정표 행 조각만 준비한다. 배정표 후보는 만들지 않으며 G04-F3 수정 단위 공개 commit을 BASE로2단계에서 조립한다. 문서 검토·D25 정확 tree/full·coverage7·wheel·실3.11·새 CI/공개 및 public inspector/readonly-WAL·운영 배선·실사용자 자료/전체 G09a/v1·실장비 완료는 별도다.

## G09a D26: 별도 security-only legacy 분류

D25 공개 `248586f454cf93803d0fc0aa473f4fb15d18b5d7`(tree d141649a…)와 저장 CI46871245747 success3를 BASE로, private legacy catalog에 CONS2 local4·CONS2+V1·CONS2+V1+V2 meta9의3행을 더했다. 이 세 행은 physical0/1이며 기존 Jobs4의0/1·Library 관련11의1은 그대로다. 관측 physical은0,1은 caller 합성이다. 새 조립/inventory 읽기·helper body/docstring·public inspector 추가0, schema 사실 분류 밖의 migration/owner·동의/금융 권위는 부여하지 않는다.

scope r1 d946d198·p8 6eb441ef ACCEPTABLE을 root가 채택했고 BASE/CI를 고정했다. **D26-AM1**은 같은 ID/입력인 D25 LD030(consent-only5객체·physical0)의 과거 None·shape0 기대를 KNOWN_LEGACY/MIGRATION_REQUIRED로 대체한다. D25 원문은 역사로 유지하고 [D26 cases](../testing/g09-migration-backup-cases.md)의 새 절에서 명시 대체했다. ID/분모/입력 교체·skip0이며 손 DTO/FP/19/18/22/1 prefix를 golden/고정 자료에서 독립 도출했다. D25 나머지 기능41행의 ID·입력·단언은 보존하고, D25 감사1은 prefix15 비교 한 곳만 적응했다. D25 선택43과 기존15행 손 기대를 유지한다.

구현은 pA, property도 pA가 작성했다. source3tuple 제거로 BASE 전체 LF·기존 함수 AST/좌표/docstring이 복원된다. unit은 새26(N25/P1)+전체18행 감사1·D25 감사 prefix15 비교1곳·native loader 재결속과 승인된 관측 정정/LD030 기대 적응이다. fixture는 source/prior-source/prior-fixture metadata4경로만 재결속해 D25 전체 역복구·기존 사슬/D18 effective5/좌표/예산을 보존한다. property는 선택 함수1+union1이다.

attempt1의 출처 감사 FAIL26(D26P-01), attempt2 LS021 recorder IndexError1(D26P-02), attempt3 신규27 PASS/회귀 LD030 FAIL1(D26P-03)은 원본으로 남았다. root AM1 뒤 attempt4 신규27·세 모듈1069·정적3 PASS, source/fixture/property 불변·자동 retry0이다. 최종 report6ad38776·seal650ed7ba·plan0e62486a에 연결한다. 이 과거 실패를 최종 PASS로 소급하지 않는다.

pB [제품 검토 원문](../reviews/g09a-legacy-security-d26-review.md) 51bf088c는 LF/CRLF 각1069 PASS·동적 KILLED6·OPEN0이며 root가 인수했다. 제품 변이 INVALID0과 검토 하네스 읽기/준비 오류 이력은 구별한다. 실제 LS020/021 우회 방지·누적 quota57query/R214/T22612와 exact/−1·cleanup을 확인했고 원본/출처 한계를 보존한다. 실제 사용자 DB/업그레이드·witness/비용/동의·owner/ACK·U/C05·local3/meta8·cost-only·Library 동거·readonly-WAL/public inspector는 완료하지 않았다.

작성 시점은 **문서 초안→p8 검토→정확8 tree QA→root 공개 대기**다. 이번 문서에 함께 기록하는 G04-F3 수정 단위 CI46860929680 성공과 D25 push db2edae..248586f/CI46871245747 성공은 저장 공개 기록의 마무리이며 D26 새 CI 성공이 아니다. D26 full/coverage7/wheel/지원 Python·새 원격 CI·운영/실장비 검증은 별도 gate다. G04-F3-HOLD 설계 진행은 배정표의 별도 행이 기록하며 그 제품 결함 S2 OPEN을 이 증분으로 닫지 않는다.

## G09a D27: LC constructor prefix4와 D25 기대의 한정 갱신

D26 공개 `0c3bcafac726eafd9b279060216d275d2bcce44a`/같은 SHA CI46902089791 success3를 BASE로, private legacy 표18행에 C02/C07/C14/C18의 LC4를 더해22행으로 만들었다. Library H0G0/S0, H0G0/S1, H3G0/S1, H3G3/S1의 정확한 Content 공존형이며 physical1만 허용한다. 새 조립 함수/inventory 읽기·helper/body/docstring·기존18행 정책 변경0이다. prefix라는 사실을 손상 수선이나 migration/owner/ACK 권한으로 바꾸지 않는다.

범위 r1 `47d1f4a6…`는 p8 `87b7e903…`의 ACCEPTABLE/OPEN0 뒤 root가 `dd24ac34…`로 기능17+감사1 축소를 채택했다. LC005~007을 생략하고 전체22행 version-tuple 감사·generic helper 불변·LL004/009/010 실제 PASS를 전제로 한다. 신규18=기능 PASS4/VERSION3/SHAPE2/MATCH4/QUOTA4+감사1, N17/P0, formal 증분0이다. B1069+18=1087, 계열130+18=148은 서로 다른 선택 집합이다.

**D27-AM1은 D25 LD017~LD020의 과거 None 기대를 LC KNOWN_LEGACY로 대체했다.** 같은 ID/입력/sequence 잔존과 원 hand/None literal을 보존하고 LC용 손 DTO/phase prefix만 명시 적응했다. 기존 D26-AM1 LD030은 불변이다. 다른122 기능의 유효 의미를 보존했으며 기존 감사4 중 D26 제품표 비교 한 곳만 prefix18로 적응했다. D25 과거 본문은 고치지 않고 새 D27 절에서 기대 대체를 기록한다. 새 PASS4의 sequence 부재와 기존 AM1의 sequence 잔존은 다른 입력이다.

pB 작성자 report `f3c0523b…`는 신규18/세 모듈1087/최종 hash 정적3종 PASS와 원 lint·LC015 준비·최종 정적 AST 감사의 실패/정정3건을 보존했다. fixture는 current/prior source hash와 prior-fixture hash를 포함한 metadata4값만 재결속하고 D26 전체 역복구를 확인했다. p8 [제품 검토](../reviews/g09a-legacy-lcprefix-d27-review.md) `e4598de3…`는 LF/CRLF 각1087 PASS·실목표 KILLED6/OPEN0이며 root가 인수했다. 작성/독립 검토, child pytest/부모 wall, 고유 행/반복 관측을 구분한다.

정확8 tree/full·coverage7·wheel·실3.11·새CI/공개는 문서 작성 시점에 별도 gate다. public `inspect_schema(path)` 설계/격리 입증→G1U 투영 확장이라는 후속 순서는 root의 `build/v1-next-survey/root-decision.json`에서 채택됐지만 미완료이며 같은 schema.py 제품 작성은 직렬화한다. G1U·다른 명명 legacy·readonly-WAL/public inspector·운영 연결/권위·실사용자 자료/전체 G09a/v1·실장비 완료를 이 증분으로 선언하지 않는다.

## G09a D28: 유형 지정 G1U S family4와 후속 순서 대체

main `4d7b29756915d7a9b3be243be53d34a90f6e2546`(tree `8fe22de2…`)를 BASE로 삼는다. D28이 고치는 기존 6파일과 golden은 fb6c500과 4d7b297에서 같은 blob이다. private legacy 표 22행에 유형 지정 `security_grants`를 쓰는 standalone G1U family 4개를 더해 26행으로 만든다. 첫째는 30703fe·9d46b4a 생성자가 실제로 만든 C04(`security_execution`·`security_sessions`·`security_local_endpoints`+`security_grants`)이고, 나머지는 그 CONS2·CONS2+V1·CONS2+V1+V2 결합이다. 모두 physical 0/1을 허용한다. 관측된 physical은 0뿐이고 1은 caller 합성이다. CONS2 결합 3형은 규범 명명과 코드 추론에 근거하며 관측은 0이다. 무타입 G1U, L 계열 16 family, C05는 None이다. KNOWN_LEGACY는 schema 사실일 뿐이며 이행, owner/ACK, 동의·금융·삭제 권위, old grant 승계를 주지 않는다.

**G1U-ORDER-01이 D27 절 마지막 문단의 후속 순서를 대체했다.** D27 절은 "public `inspect_schema(path)` 설계/격리 입증→G1U 투영 확장이라는 후속 순서"를 root의 V1-NEXT-SURVEY 결정으로 적었다. root는 `build/g09a-g1u-order-decision.json`(G1U-ORDER-01, 2026-12-22T15:30:09Z)에서 판정을 바꿨다. G1U 투영 확장은 보류 중인 public inspector(P1)보다 먼저 진행할 수 있다. D16 private inventory 투영이라 public inspector 동작에 의존하지 않기 때문이다. 다만 둘 다 `src/recoryn/schema.py`를 바꾸므로 직렬로 진행하고, P1은 D28 뒤 재기준한다. D27 절 원문은 당시 결정 이력으로 보존하고 고치지 않는다. D28 공개가 U2를 기다리는 부분은 배정표 행뿐이며 code 파일은 U2와 겹치지 않는다. 배정표의 D28 행과 V1-NEXT-SURVEY 행의 같은 순서 문구는 U2 공개 뒤 별도 문서 commit에서 다룬다.

root는 범위 r1을 G09a-D28-DECISIONS-R1(2026-12-22T17:54:09Z)로 판정해 Q1~Q6를 채택했다. 범위 r2 `e08938ee…`의 본문은 비작성자 재검토 `ece1b817…`에서 모두 CLOSED였다. 범위 r3 `cf3acdb6…`는 규범 개정을 단독 파일로 분리했다. 비작성자 재확인 `4a31536c…`가 SEAL_READY로 판정한 뒤, root가 G09a-D28-AM0-SEAL(`dc052c30…`)로 그 파일(7904B, `57151167…`)을 봉인했다. [g09 cases](../testing/g09-migration-backup-cases.md) D28 절의 첫 하위 절 D28-AM0이 그 bytes를 그대로 담는다. 붙인 위치는 기계로 확인했다. LF blob 안에 1회, 앞은 빈 줄, 뒤는 다음 `###`이다. 새 component는 둘이다. `security.grants_legacy` v1의 유형 지정 FP 변형(690B `33ae4fbb…`)과 `security.consent.legacy` v1(1047B `3510b4e7…`)이며 둘 다 catalog·current·target·공개 S1 component가 아니다. S1 등록 식별자는 `security_grants` 하나만 늘어난다.

신규 25는 기능 PASS8/VERSION2/SHAPE3/MATCH7/QUOTA4에 감사1을 더한 수이고 formal 증분은 0이다. B는 1087+25=1112다. 모두 설계 수다. 새 기능 가운데 두 행은 목적이 따로 있다. GU013은 혼합 profile에서 legacy FP 비교를 건너뛰는 변이를 잡는다. GU020은 유효 current `F2_S_CONS`+`security_grants`가 CURRENT로 잘못 분류되지 않는지 본다. GU001/GU015는 30703fe consent/ledger 생성자 SQL을 commit·blob 출처와 함께 동결 literal로 재생한다. **D28-AM1은 D26 LS016(u-only, physical 0)의 과거 None 기대를 `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY로 대체한다.** 손 prefix는 16/15/0/0에서 16/15/21/1이 된다. **D28-AM2는 D27 감사의 제품표 전체 22행 비교 한 곳만 `[:22]`로 적응한다.** 두 적응은 범위 r3 §7이 정의했고 별도 채택 hash는 없다. LS017(u-cost1, physical 0)은 CONS2 없는 G1U+cost가 미지원이므로 None을 유지한다.

Q5에 따라 legacy helper body 변경이 허용됐다. 바뀌는 곳은 legacy 루프의 component 조회와 legacy shape 생성이다. 대신 D18 좌표 범위 앞에서는 S1 등록 식별자 식에 줄 수를 지키는 토큰 1개만 넣는다. `known`과 투영 문법은 그대로이고, version 판정 블록은 byte 단위로 같다. 구현 작성자는 root 배정 r8에 따라 pB다. 비작성자 제품 검토와 단일 span 변이 10개는 root 배정 r17에 따라 p9가 했다. 범위 r3 §12의 역할 문구는 r8로 대체됐다.

작성자 게이트(비작성자 검토 전)는 최종 후보 r5(r4에 감사 결속 단언 2개를 더함)를 BASE 4d7b297 사본에서 실행한 결과다. 새 25·영향 55·정적 3종은 r5에서, 감사 4계열 199·세 모듈 수집·자기 변이 5는 r4에서 실행했다.
- 새 25: LF 25/25, CRLF 25/25
- 영향 55: LF 55/55
- 감사 4계열 전체 199: LF 199/199
- 정적 3종 PASS: ruff check, format 239 files, mypy 100 files
- 세 모듈 수집(실행 0): 1112 node, 신규 25 포함
- native 좌표: 3390행 이전 차이는 90행 토큰 1개뿐이다. 좌표 코드가 같고 fixture leaf 4개만 바뀌었으며 version 블록 내용도 같다.
- 자기 변이 5개(M1·M2·M7·M9·M10): 모두 단언 실패로 KILLED다.

r1 lint 실패, r2의 공개 S1 단언 누락, 영향 r1 감사 선택 오류는 원본으로 보존했다. r3는 fb6c500에서 같은 게이트를 통과했고, r4는 읽기 순서 감사 단언과 BASE 재결속만 더했다. 이 결과를 PASS로 소급하지 않는다.

비작성자 제품 검토 R1(p9)은 CHANGES_REQUESTED S3 4였다. 제품 코드와 oracle은 수용됐고, 변이 10개 중 8개가 KILLED, 2개는 동치였다. S3 4건은 r5에서 고쳤다. r4 후보의 세 모듈 B 1112는 root가 LF·CRLF 각 1112 PASS로 실행했다. 다음은 문서 작성 시점에 아직 별도 gate다. r5 재확인, r5의 세 모듈 B 1112 LF/CRLF와 정확7 tree QA(root HEAVY), full·coverage7·wheel·실3.11·새CI·공개다. C05 지원은 별도 규범 결정 대상이며 D28 뒤에도 None이다. 보류된 P1의 G1U UNSUPPORTED 문구는 D28 뒤 재기준한다. 유형 지정 `security_grants`+CONS2 local3 None을 고정하는 행은 없다. 무타입 G1U, L 계열 G1U, cost-only, Library/security 동거, readonly-WAL/public inspector, 운영 연결/권위, 실사용자 업그레이드/자료, 전체 G09a/v1, 실장비 완료는 이 증분으로 선언하지 않는다.

## G09a G1U-CLS: 무타입 G1U와 L/LC/LJC + G1U 분류

main `f73b4a8a`(a-2a 포함)를 BASE로 삼는다. a-3 설계 r6 §8의 M-A2(판정 r6 "제안대로")와 G1U-ORDER-01을 따른다. golden `legacy_variants.G1U`의 무타입 G1U를 받고, L/LC/LJC + G1U 동거 파일을 library 쪽 명명형과 standalone G1U profile의 합성으로 분류한다. 새 profile은 124개(S 무타입 4, 합성 120)이고 기존 26행 표는 그대로다. LJ 계열은 library 쪽 명명형이 없어 분류 profile 0이다. 정책 5 family(`G1U_ONLY` → None, L 계열 `*_G1U_ONLY` → `F2_L*`)는 [g09 cases](../testing/g09-migration-backup-cases.md) G1U-CLS 절의 AM-G1U가 대체한다. KNOWN_LEGACY는 schema 사실일 뿐이며 이행, owner/ACK, 동의·금융·삭제 권위, old grant 승계를 주지 않는다.

설계 r2와 구현 봉인(`build/g09a-g1u-cls/impl/seal.md`)이 코드 전에 고정됐다. 신규 168 node는 기능 167과 감사 1이고, formal 증분은 0이다. 기존 node는 GU014·GU017과 a-1 formal 01~04의 기대만 명시 대체하며 node 수는 늘지 않는다. D18 fixture는 재결속 기록 하나(네 값)만 바뀌고 좌표는 그대로다. 모두 설계 수이며, 세 모듈 B·변이·정확 tree QA는 HEAVY 슬롯 차례다.

순서는 G1U-CLS 공개가 a-3 코드보다 먼저다. a-3p는 그 위에서 rebase하고, a-3 HELD_G1U 88행은 a-3 추록에서 G1U 합성 fixture로 되살린다. 보류 중인 public inspector(P1)는 그 뒤에 재기준한다.
