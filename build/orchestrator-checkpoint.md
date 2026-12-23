# Recoryn 오케스트레이터 체크포인트 (rcy-claude04, w5:pC)

- 갱신: 2026-12-23T10:13Z (사용량 경고 89%, D08 백업 r6 직전)
- 기계 기록: `build/orchestrator-current.json`, 사건 기록: `build/orchestrator-watchdog/fleet-events.log`

## 1. HEAD와 원격

| 항목 | SHA |
|---|---|
| main = origin/main = 로컬 HEAD | `8a11ecf1c45e804c5082c29add30bee4d969d938` (G-P12c·GS-P03b·G11b 공개 2026-12-23 09:0xZ) |
| 공개 대기 사슬 1 G-P13b-d r2 | `7da7e675067eb9321e8421f6489cc4cbf6cb6c04` task/g-p13b-d-publish-r2 (docs: p8 R1 + pB r2 ACCEPTABLE) |
| 2 G-P13b-c-i r2 | `1ee58faf541ab331a0ef4a3f6c2ed61030bce92f` task/g-p13b-ci-publish-r2 (docs ACCEPTABLE) |
| 3 G-P13b-c-e | `49f257c5aa318aba55dbe730f485ea91b43b18b6` task/g-p13b-ce-publish (p9 docs: 지적 0) |
| 4 G-P13b-c-f r2 | `53502836d6568dc93552d33f0b4a865b1aefc8f4` task/g-p13b-cf-publish-r2 (p9 S3 2 수정본, p8 재확인 대기) |
| 5 G-P13b-a r2 | `22b0eb5dc8ce7652363942ab31d68ad1bcd8deef` task/g-p13b-a-publish-r2 (p8 공개 문서 검토 대기) |
| 6 CI-TIMING-01 (사슬 맨 위) | `a4fa4ef4150b9042d66c58b09c1ee43e55ffd064` task/ci-timing-01-publish (pB 공개 문서 검토 대기) |
| U2 gate R20 / R21 / R22 | `101b1eac…` success3 / `18f9ca02…` 3.11 FAIL(하네스) / `91355005…` 3.13 FAIL(S1 U2P-R-23) |
| G-P13b-a gate | `167ceb57…` success3 |
| backup/orchestration-records | r6 push 후 갱신(이 파일 포함) |

## 2. 공개 규칙(재개 때 그대로)

- 사슬 1~5의 개별 CI는 `test_seal_mutex` 지연 흔들림(5회)에 걸렸다. 사슬 맨 위 `a4fa4ef`(CI-TIMING-01 포함)의 CI 3 job 성공 + 남은 공개 문서 검토(c-f r2, a r2: p8 / CI-TIMING-01: pB) ACCEPTABLE이면 main을 `a4fa4ef`로 한 번에 ff push한다.
- push 전: 범위 commit 전체 메시지·trailer 0(`git interpret-trailers --parse` 빈 출력), 비밀 검사(d08 도구, 부모 blob에 있던 같은 bytes는 기록만), ls-remote 확인, `git update-ref refs/remotes/origin/main <new> <old>`, `git merge --ff-only -q <new>`.
- 보류 파일 4개(docs/reviews/g09a-readiness-*.md, docs/testing/g10-export-split-cases.md, docs/testing/g14-retention-diagnostics-cases.md)는 건드리지 않는다.

## 3. 진행 단위와 담당

| 단위 | 담당 | 상태 | 다음 |
|---|---|---|---|
| G04-F3-HOLD-U2 | pA(작성) | HOLD: S1 U2P-R-23(COMMIT 뒤 등록 기한 만료 오분류 → 녹음 정지). decision-r23·r24 승인, fix-r23 구현 중 | lock-order-audit.md → 구현 → 작성자 게이트 → HEAVY(변이·모듈 A~E) → root exact-tree gate → pB 재확인 → p9 문서 r6 → 공개 |
| GS-P03a | pB(작성) | HEAVY 변이 27개 승인·실행 중 | REVIEW_READY → 보안 관점 비작성자 검토(root 지정) |
| G-P16b-1 | pA(작성) | REVIEW_READY(130행, 변이 33/33) | p9 비작성자 검토 R1 진행 중 |
| GS-P01c | p8(작성) | pA 검토 R1 GSC-R1-01~06 반영 r2 | p8가 공개 문서 검토 2건 뒤 진행 |
| CI-TIMING-02 | p8 | 후속 기록(held details, HB4/IDX-UI 판정, 낡은 주석) | CI-TIMING-01 공개 뒤 |
| G-P13b-b | p9 | 미착수. GPA-RC-01 행 + unit 주석 갱신을 첫 행으로 | G-P13b-a 공개 뒤 |
| GS-P03c | 미정(p9 권장) | GS-P03b 공개됨 → 착수 가능 | 작업자 여유 시 |
| U2 문서 r6 | p9 | r5 DRAFT_READY, 검토 보류 | fix-r23 뒤 |
| DEF 기록 | root | DEF-G15-SLOWDISK(S2, G-P17), DEF-U2-PRECOMMIT-BUDGET(S2 후보), DEF-G16-GUIDE, DEF-G13B-LIVESEL, DEF-P03-1, DEF-GS01-15a·R9S, G17-C-STAGE14 | 판정 묶음 |

## 4. HEAVY 큐(L34: 프로젝트당 1개)

1. pB GS-P03a 변이(승인 10:38 KST 무렵, 약 6분)
2. pA U2 fix-r23 변이 + 모듈 A~E(요청 오면 승인)

## 5. 재개 순서(한도 화면 뒤)

1. `herdr agent list`로 네 작업자 상태 확인(한도 화면 세션은 건드리지 않는다).
2. `build/q-ci-read.py a4fa4ef4150b9042d66c58b09c1ee43e55ffd064 --jobs`로 사슬 맨 위 CI 확인. 성공3 + 공개 문서 검토 3건(p8 c-f r2·a r2, pB CI-TIMING-01) ACCEPTABLE이면 §2 절차로 main 공개.
3. 산출물 확인: `build/g-p13b-a/publish/docs-review-p8-r1.md`, `build/ci-timing-01/publish/docs-review-pb-r1.md`, `build/gs-p03a/report.md`, `build/g-p16b-1/review-p9-r1/report.md`, `build/g04-f3-hold-u2-implementation/fix-r23/`(lock-order-audit.md, report.md).
4. 끝난 일마다 판정 파일 → 기록 → 다음 배정(§3 다음 칸). 지시는 `build/d06-onboarding/assign-rNN-*.jsonl`에 남기고 중복 전송하지 않는다(마지막 r76).
5. 단위마다 D08 백업(`build/d08-backup/prepare_rN.py` → d08 도구 `--push`).
