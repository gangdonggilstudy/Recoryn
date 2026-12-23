# 체크포인트: GS-P03-CONTRACT-DRAFT(rcy-claude-pb, w5:pB, root 배정 r20)

## 배정

- 안전한 전사 export와 CLI 출력 회귀(S3 묶음) 계약 초안. 작성자는 pB다.
- 근거: `docs/implementation/s3-bundle-plan.md` GF-18 행(22)·G01BR-15 행(27)·§4 P03 행(60)·§5 ui/content.py 행(79)·§6-4(88), `build/d06-onboarding/next-wave-survey.md` §3-8(202~214).
- 결정할 것: 기존 파일 기본 거부 대 명시 원자 교체. G-P10 완료 marker·분할 정책과 G-P09 backup 경로 정책을 대조해 exporter 이중화를 피한다.
- 선행: ui/content.py는 G-P12c(p8 진단 중)와 직렬이고, cli.py는 G-P10 계약 11파일과 겹친다.
- 산출: `build/gs-p03-contract/`(contract-draft.md, cases-draft.md, report.md 첫 줄 DRAFT_READY). 코드 변경은 0이다.
- 미추적 `docs/testing/g10-export-split-cases.md`는 읽기만 한다.

## 진행

- [x] main ddbb909 확인, 계획·조사 문서 해당 행 읽기
- [x] 하위 에이전트 2개 시작(RAM 9.6 GB, 커밋 4.9 GB): 코드 사실 → `research/code-facts.md`, 정책 → `research/policy-facts.md`
- [ ] 조사 결과 직접 확인
- [ ] contract-draft.md(GD-P03-NN 결정 항목 포함)
- [ ] cases-draft.md(입력 분할·분모·유일 ID·독립 oracle·변이·시간 예산)
- [ ] report.md(첫 줄 DRAFT_READY)

## 끼어든 배정(r21, S1 우선): GS-P01-OBS1-FIX-PUBLISH-DOCS-R1

- 완료했다. `build/gs-p01-obs1-fix/publish/docs-review-pb-r1.md`, CHANGES_REQUESTED S3 2(PBD-01 재현 범위 서술, PBD-02 알려진 잔여 지속 서술).
- GS-P03 하위 조사 2개는 그동안 백그라운드에서 계속 돌았다. 결과를 확인한 뒤 초안을 이어서 쓴다.

## 마감(DRAFT_READY)

- 정책 조사 결과를 원문으로 확인했다(G-P10 11파일·marker·덮어쓰기 금지, G-P09 backup 경로, cli.py를 쓰는 사슬 G-P09b·G-P10·G-P14b, G-P12c export 범위 밖).
- contract-draft.md `caa480f9ae7a3572045cc4e622ce58bddf6fbb8a9f38f4ee246b46fd502f9281`, cases-draft.md `6655b17ce6115d5e42c72859020b6fdcd8d4841c9ffb7c9cf857cde1aa5e394c`(a 44 / b 53 / 합 97, 산술 재확인), report.md `4a77698de3d75553d14797137c624f0d35a24beedbdc52c023d3b2c4c395bb1f`(첫 줄 DRAFT_READY).
- 다음: root 판정(GD-P03-01·11 착수 조건)과 비작성자 검토를 기다린다. FIX-R17이 REVIEW_READY가 되면 recheck-r9가 우선이다.
