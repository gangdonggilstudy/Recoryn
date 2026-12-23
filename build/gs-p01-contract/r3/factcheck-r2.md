FACTCHECK_R3B: MISMATCH 4 / NOT_FOUND 0 / OVERSTATED 0 / INCONSISTENT 6 / MATCH 66

# GS-P01 계약 r3 최종본 사실 대조(2차)

## 0. 대상과 방법

- **배정된 대상(R3B 판):** `contract.md` 45950 B `614446f33c84ca563a481b4ffa7afef446c46fd0aa87fd1d3b3204bd23debece`, `cases.md` 19800 B `a5528e8b4772374fd1fdc8cb64ccfc6dfea15cdc79ac8747607faa0a6b5c7daf`, `work/edits-r3.json`의 58개 항목.
- **대조 중 대상이 바뀌었다.** 08:47:04 KST에 작성자가 다시 조립했다. 새 판은 `contract.md` 46549 B `bde099d3fbd2c807e4b1fc635fc62b8a68c5289c9067bf70efb91cc62dc6861b`, `cases.md` 22054 B `672a444d87a02f3fd60fe5d1f6b07e1627222b278568434e622c3cd9b2f54d26`, `edits-r3.json` `de9b8791…`(64개 항목)이다.
  - 기존 58개 항목의 old/new는 바뀌지 않았다. 새 항목은 58~63번 6개다(why `resume-r16 recount A1-A6`).
  - 본 대조는 R3B 판 전체를 대상으로 했다. 새 판은 새 6개 항목만 따로 대조했다(§3). 아래 P1~P7은 새 판에도 그대로 남아 있음을 grep으로 확인했다.
  - 위치는 "R3B 판 행 / 새 판 행"으로 적는다.
- **기준:** 코드 행은 `git show fb6c500:<path>`로 대조했다. privacy.py는 fb6c500과 4d7b297이 바이트 단위로 같다. QTIMER 행(Q)은 `git show 4d7b297`로 대조했다. 정적 읽기, grep, sha256만 썼다. 시험·빌드·네트워크는 실행하지 않았다.
- **집계 단위:** 문제는 위치별 발견 건수다. MATCH 66은 세 묶음의 합이다.
  - 문제 없는 R3B 판 edit 항목 55개(58개 중 26·54·57 제외)
  - 문제 없는 새 판 edit 항목 3개(59·60·62)
  - §4의 정합·판정·시점 점검 8개

## 1. 조립 누락

- **R3B 판:** 58개 new 문장은 모두 최종본에 들어 있다. 누락은 0이다.
  - 52개는 그대로 들어 있다.
  - 6개(1, 2, 13, 16, 38, 40)는 뒤 항목(14·15, 52, 54·56·57, 47, 53·55)이 다시 고친 형태로 들어 있다. 연쇄 적용 결과는 모두 최종본의 부분 문자열이다.
  - 옛 문장(old)이 남은 곳은 0이다.
- **새 판:** 64개도 같은 방식으로 모두 들어 있다. 누락은 0이다.

## 2. 문제 표

| ID | 위치 | 문장 일부 | 판정 | 근거 | 제안 |
| --- | --- | --- | --- | --- | --- |
| P1 | contract §3 선행 상태 :116 / :123(edit 26) | "다음 선행인 GS-P01-OBS1-FIX는 REVIEW_READY(작성자 보고 `48f9a320…`)이고, 비작성자 검토와 HEAVY 실행이 남았다." | INCONSISTENT | 같은 계약 b.0 :182-186(새 판 :189-193)은 비작성자 검토 R1(`8b2d7229…`, CHANGES_REQUESTED)이 이미 끝났고 r2가 r15로 배정됐다고 적는다. 검토 원문 §1(4)를 보면 HEAVY `test_basis_a11y_ui` 1254/1254 PASS가 19:12:09Z~19:13:13Z에 실행됐다. fleet에는 19:17:18Z ASSIGN "OBS1-FIX review R1 CHANGES_REQUESTED S2 2 -> p8 r2"와 23:38:16Z RESUME "p8 OBS1-FIX r2 (S1)" 행이 있다. `build/gs-p01-obs1-fix/r2/`도 진행 중이다(report 없음) | "작성자 r1 REVIEW_READY(`48f9a320…`) 뒤 pA 검토 R1이 CHANGES_REQUESTED(S2 2/S3 3, HEAVY a11y 1254 PASS)였고, r2(배정 r15·재개 r16, 작성 p8)가 진행 중이다." |
| P2 | contract b.0 Q5-P :178 / :185(edit 54) | "OBS1-FIX의 사례 행은 ACTIVE·ENDED(OB-05는 ACTIVE→STOPPING)에서 시작하고" | MISMATCH(경미) | `gs-p01-obs1-fix/case-space.md` 67행의 RM-03은 M=STOPPING에서 시작한다. 36행의 M 축도 ACTIVE/ENDED/STOPPING이다. "PAUSED에서 시작하는 정지 행이 없다"는 맞다. "PAUSED는 16·60·98행에만"도 맞다(grep에서 PAUSED는 이 세 행뿐) | "사례 행의 시작 M은 ACTIVE·ENDED·STOPPING(OB-05 ACTIVE→STOPPING, RM-03 STOPPING)이고, PAUSED에서 시작하는 정지 행은 없다." |
| P3 | contract b.0 "R1의 확인" 셋째·넷째 항목 :185-186 / :192-193(edit 57) | "변이 검출은 결정적 행(OB-05·RM-03·OB-06)이 맡는다." 바로 다음 항목은 "RV1-02(OB-05 비결정, S2)" | INCONSISTENT(경미) | 같은 문단 안에서 OB-05를 "결정적 행"이라 하고, 이어서 "비결정"이라 한다. 검토 원문을 보면 변이 검출 단언은 OB-05 `:322`이다(X4·X5·X7). 비결정 실패는 치유 뒤 닫기 `:326`에서 난다(§1(2), RV1-02). §1(3) M1 행은 "OB-05·RM-03·OB-04가 결정적으로 잡는다"인데, 계약 목록에는 OB-04가 빠졌다(X7은 OB-04 `:305`도 검출) | "변이 검출은 OB-05의 `:322` 단언, RM-03, OB-04, OB-06이 맡는다(OB-05의 비결정은 치유 뒤 닫기 `:326`, RV1-02)." |
| P4 | contract b.0 "R1의 확인" 넷째 항목 :186 / :193(edit 57) | "OBS1-FIX r2(배정 r15, 작성 p8)가 RV1-01(…S2)과 RV1-02(…S2)를 고친다." | MISMATCH(경미, 범위 축소) | r15 원문(`assign-r15-sent.jsonl` p8, 19:17:17Z)은 "검토 원문 §RV1-01~05의 근거와 권고를 따릅니다"다. r16 재개(23:37:34Z)도 "RV1-01~05를 처리합니다(RV1-01…, RV1-02… 우선)"다. RV1-03(예외 종류)과 RV1-05(Q5-P)는 바로 위 "대응이 덮지 않는 부분" 셋 가운데 둘이다. r2 결과에 따라 이 기록과 "그 단위 검토와 root가 정한다"가 바뀔 수 있다 | "RV1-01~05를 처리한다(S2인 RV1-01·02 우선). RV1-03·RV1-05의 처리 결과에 따라 위 '덮지 않는 부분' 가운데 둘이 닫힐 수 있다." |
| P5 | contract §1 GD-19 행 :50 / :50(r2에서 그대로 온 문장) | "귀속은 OBS1-FIX 계약과 root가 정함" | INCONSISTENT(경미, 갱신 누락) | 같은 표 :57 RV-01(R2) "대응 수락", decisions-r2 `RV-01: accept the mapping …`, b.0 대응표와 맞지 않는다 | "귀속은 RV-01(R2) 대응표(b.0). 대응이 덮지 않는 3부분만 미정" |
| P6 | cases §0 :20 / :20(r2에서 그대로 온 문장) | "GS-P01-OBS1-FIX의 회귀 행으로 쓸지는 그 단위 계약과 root가 정한다." | INCONSISTENT(경미, 갱신 누락) | 같은 문서 §2 :48은 "root 판정 R2(RV-01)는 … 대응해 추적하기로 했다"고 적는다. decisions-r2의 RV-01은 Q5/Q6 → OB-01/OB-02/OB-05를 받아들였다 | "R2 판정(RV-01)으로 Q5·Q6은 OB-01/02/05, M1·M2·M9는 X7·X4/X5·X1/X2로 추적한다(contract b.0). R1 예외 종류 축·R1c·Q5-P는 미대응 기록." |
| P7 | cases 단위 b b.3 절 전체(:84-142 / :94-152) | b.3에 이력 영수증 전제·fixture 범위 항목이 없다 | INCONSISTENT(경미, 단위 절 비대칭) | c.3 :173 / :183에는 "이력 영수증 전제(RV-02, contract §2.1)" 항목이 있다. b.3에는 Q4의 6항 참조만 있다. 반면 cases :3은 "각 단위 절은 그 단위의 문서로 옮길 수 있게 나눴다"고 적는다. decisions-r2 RV-02는 "state each b/c module fixture scope"다. 계약 §2.1 2·3·4·6항과 cases §1 요약에는 b 범위가 있으므로 사실 모순은 아니다. 새 판 edit 61의 "옮길 때 함께 옮길 정의" 목록에도 이 항목은 없다 | b.3에 한 항목을 더한다. "이력 영수증 전제(RV-02, contract §2.1): 기본은 행마다 새 창 + 새 Library, D=N T1 주입 28행만 공유 창 + `audit()`, 예외 Q1·Q2·Q3·Q7, 순서 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사를 settle하고 `_history_needs_refresh is False`를 단언." |
| P8 | cases 단위 a "사건열 경계" — / :68(새 판 edit 58) | "길이 3 이하 전부로 하면 1040행이다. 그 경우 단위 a는 980행, 전체는 1169행이 된다" | MISMATCH | 980 = 872 + 90 + 10 + 8이고, 1169 = 980 + 120 + 69다. 즉 980·1169는 **872(길이 정확히 3) 대안**의 값이다. recount.md A6도 "대안을 택하면 a는 980, 전체는 1169"이고, 그 대안은 872다. 1040을 택하면 a는 1148, 전체는 1337이다. 또 1040 = 168 + 872(길이 2·3)이다. 첫 사건 4갈래 × 8 = 32인 길이 1을 넣으면 1072다 | "대안 L=3 전수(길이가 정확히 3)는 872행이고, 이때 단위 a는 980행, 전체는 1169행이다. 길이 2·3을 모두 넣으면 1040행(a 1148, 전체 1337)이다." |
| P9 | cases §0 "대안" — / :21(새 판 edit 61) | "(길이가 정확히 3. 길이 3 이하 전부면 1040행, 이때 단위 a 980, 전체 1169)" | MISMATCH | P8과 같다. "이때"가 1040을 가리키지만, 980·1169는 872 대안의 값이다 | "(길이가 정확히 3. 이때 단위 a 980, 전체 1169. 길이 2·3 전부면 1040행)" |
| P10 | contract §2.1 — / :97 vs :100(새 판 edit 63) | "합계(창 사용 b 112·c 69, 영수증 필요 b 102·c 67)는 구현 선택과 무관하다" vs "b의 예외는 … 최대 12다" | INCONSISTENT | §2.1 표의 열은 "영수증 필요(예외 제외)"이고 102 = 112 − 10이다. 예외가 12가 되면 이 열은 100이 된다. 무관한 것은 창 사용 112·69와 c 67(c 예외는 2로 그대로)뿐이다. recount.md A4의 같은 문장에서 온 것으로 보인다 | "창 사용(b 112·c 69)과 c의 영수증 필요 67은 구현 선택과 무관하다. b의 영수증 필요(예외 제외)는 102이고, Q4·Q4S 실패 행을 이력 손상으로 만들면 100이다." |

## 3. 새 판 추가 항목(58~63) 대조

| 항목 | 결과 |
| --- | --- |
| 58 | P8 말고는 맞다. r1 `cases-draft.md:55` X4 정의, `privacy.py:1026-1039`(`changed` 거짓이면 세대·캐시 불변, `_show_scope`만 부름), G2A 8행과 G2S s303 2행, 160/784(recount :139) 모두 원문과 같다 |
| 59 | MATCH. r1 `research/warning.md:370` MC-3, `research/readmodel.md:327-331` M12~M16과 같다 |
| 60 | MATCH. r2 `response.md` §3 "분모 재계산"은 49행이고, r3 `response.md` §3은 "pA 검토 관찰"(31행)이다 |
| 61 | P9 말고는 맞다. "79항목 모두 일치"는 recount.md 1행 `RECOUNT: MATCH 79 / MISMATCH 0`과 같다. A3 정의 위치(r1 §3.1, §3.6, JSON)는 recount :140-143과 같다 |
| 62 | MATCH. 항목 59의 선택 목록과 같다 |
| 63 | P10 말고는 맞다. c 직접 요구 35~38(EXPORTED 2는 조건부라 −2, LT-03은 +1)과 b 예외 최대 12(Q4 늦은 실패 1 + Q4S B 실패 1)는 산술이 맞다 |

## 4. 정합·판정·시점 점검(MATCH 8)

1. **필수 28·권고 10·대응 3.** 다음 위치가 모두 같다: contract §1 GD-22 행 "(a 6, b 11, c 11)", GD-22a(R2) "c 필수 11", §5 GD-22a "필수 28, 남은 10개 → 38", b.0 :176, cases §2 표, a.3 "필수 6", b.3 "필수 11"·권고 8, c.3 "필수 11"·권고 2. 이름을 세어도 a 6, b 11(MC 2 + M 9), c 11(R05 2 + MO 7 + MG10·MG11)이다. 29 + 2 = 28 + 3 = 31이다.
2. **분모 465(a 276, b 120, c 69).** cases §0 표, 각 단위 표의 합계 행, `work/case-ids-r3.json`이 서로 같다. JSON은 r2 `case-ids-r2.json`과 같은 hash `04c24b88…`이고, ID 465개가 모두 유일하다. report.md :24도 같다. r1 407(238 + 133 + 36)에 +38 −13 +33을 더하면 465다. 계약 §2.1의 b 112는 120 − C16P 8이고, c는 69다.
3. **§2.1 집계 ↔ 조사 §3.3 ↔ ID.**
   - b: 112, 102(조사 101 + Q1S), 직접 요구 16(R8 3 + R10 6 + Q4S 2 + Q8 3 + L12 1 + Q1S 1), 예외 10, 창 없음 8.
   - c: 69, 67, 직접 요구 37(O1-K1 14 + LT-06 1 + G05 12 + S1 10), 예외 2.
   - "조사 원문은 설계 확인" 서술은 rv02 §3.3의 "설계 확인 1(Q1S)"과 같다.
   - D=N 공유 28행은 R2-N 5 + R3 6 + R4 4 + R5 6 + R6-N 4 + R8 3이다(ID로 확인).
   - T·D 6행은 `E{2,3}-ECR-{stt-T, summary-T, summary-D}`이고, R9 8행은 X1·X2·X6·X7 × A·P다.
   - c.3 :173 서술은 §2.1 1·4·5항과 맞다(69행 행마다 새 창, LT-07·08 예외, F3 주입은 예외 아님). b 쪽 비대칭은 P7에 적었다.
4. **GD 상태 ↔ decisions-r2.** GD-23 A, GD-11a (b) + I2 예외, MG10·MG11 필수는 모든 출현 위치에서 "판정"으로 표기돼 있다: §1, §2, a.2, c.2, §5, cases a.3·§2·c.3. "결정 대기" 문구는 0건이다. 남은 GD-08a·09a·10a·15a·24~27과 GD-22a의 10개는 "판정 대기"이거나 "권고"이고, decisions-r2는 이들을 정하지 않았다. MG9를 선택으로 둔 것은 판정과 모순되지 않는다(판정은 MG10·MG11만 언급).
5. **decisions-r2(`cc12dc1f…`) 의미.** 계약 :11 요약(18:50:02Z, GD-23 A, MG10·MG11, RV-01, RV-02, GD-11a)은 원문 `decisions` 5개 키와 같다. RV-01 "GS-P01 26 + MG10 + MG11 = 28 … 3 mapped"와 GD-11a 근거 "main.py:162, :1457"도 같다. RV-02 "every row that lists sessions, manages deletion or transitions jobs"는 §2.1 1항(창을 쓰는 모든 행)에 포함된다. §2.1 1항이 더 넓다.
6. **r2-review-pa(`5e045f20…`) 의미.** 계약 :12의 "ACCEPTABLE, OPEN S3 2: RV-01·RV-02"는 원문 1행과 같다. RV-01 권고(대응표, 29 = 26 + 3)는 b.0과 같고, RV-02 권고(전제 확대, fixture 범위, 손상 행 예외)는 §2.1과 같다. §6의 "1482~1487 +6 표기 없음"은 머리말 대응표가 반영했다.
7. **QTIMER 공개 사실.**
   - `git rev-parse main origin/main`은 둘 다 `4d7b2975…`이고, parent는 `fb6c500b…`다.
   - `git diff --stat`은 4파일이고 trailer는 0이다.
   - fleet 18:55:17Z PUSH 행에는 "4 files; trailers 0; candidate CI 51125763911 success3"가 있다.
   - hunk는 −469,2 +469,3 / −474,0 +476,2 / −1482 +1485,4 / −1487 +1493,2다. 이로써 머리말 대응표 8행(+1·+3·+6·+7 구간)을 모두 확인했다.
   - `cf1e561..fb6c500`의 src 차이는 0이다.
8. **OBS1-FIX 인용 hash와 상태.**
   - `report.md` `48f9a320…`의 1행은 REVIEW_READY다. 1행 끝은 "남은 것은 … HEAV…"인데, 당시 HEAVY가 남아 있었다는 뜻이다.
   - `case-space.md`는 `72ce1eb3…`이고, 검토 원문의 `gs-p01-obs1-cases.md`와 같은 hash다.
   - `review-pa-r1/report.md`는 `8b2d7229…`이고, 판정은 CHANGES_REQUESTED S0 0·S1 0·S2 2·S3 3이다.
   - r15 p8 배정은 GS-P01-OBS1-FIX-R2다. 시점이 어긋나는 서술은 P1과 P4에 적었다.

## 5. MATCH 요약(R3B 판 edit 항목 55개)

- **머리말·입력·기준(17~22, 46)**
  - hash는 모두 원문과 같다. `cc12dc1f…`, `5e045f20…`, `512c4d51…`, `71b7e3ac…`, `da070656…`, `f26a4137…`, `48f9a320…`, `72ce1eb3…`, `34b3802c…`다.
  - 재현 보고의 판정 입력 `0e8b8803…`은 severity-decision.json `input`과 같다.
  - 재현 보고는 03:38:43 KST에 고쳐졌고, 117행이 사본 삭제 문구다. 판정 시각은 18:00:53Z(03:00:53 KST)이므로 "판정 뒤"가 맞다.
  - 배정 r12 p9 GS-P01-CONTRACT-R3를 확인했다.
- **단위 a(0~4, 14~16, 50, 52)**
  - privacy.py는 fb6c500 기준이다. 명령 응답 검사는 `:1546-1550`, 제안 재검사(`_closed`·closing·nonce)는 `:1565-1570`이다.
  - nonce를 대입하는 곳은 `:1175`(`_changed`)와 `:1681`(`_action`) 두 곳뿐이다(grep).
  - `REVOCATION_PERSISTED` announce는 `:1587-1603`이다(if 1587, announce 1589~1603).
  - `:1172-1180`·pop `:1176`·`:1178` invalidate_kind, `:1555`, `:1584`, `:1734`, `:1732`, `:1716`, `:350`, `:893-895`, `:911-914`, `:1026-1039`, `:1041-1050`, `:1076`, `:1510-1512`, `:1514`도 원문과 같다.
  - commit 응답은 `nonce=reply.nonce`(1579)로 제출된다. 그래서 GD-23 A의 부수 결과 서술(T·D 뒤 commit 응답 폐기 → 철회 알림 없음)이 코드와 맞다.
  - G2B 6행은 ID와 같다.
- **단위 b(11~13, 39~41, 51, 53, 55, 56, 57의 첫·둘째·다섯째 항목)**
  - main.py는 fb6c500 기준이다. `:701-705`는 except(ValueError, OSError)와 안내 문구이고, `:731-734`는 선택 소실 분기 emit이다(735는 else). `:756-757`은 None이면 return한다.
  - `:758-763`은 inspection_error 분기다. 이 분기의 details는 `_REFUSALS` 문구라 안전 문구와 다르다. 그래서 "기대가 달라진다"가 맞다.
  - case-space 58~67·96~103·140~147행 인용과 대응표 5행은 원문과 같다.
  - 검토 §1(3) 표, RV1-03(except 목록 3종 SURVIVED), RV1-05(OB-05 P 변형 또는 제외 근거 + GD-22 추적표), §3 관측(후보 `:600`)도 원문과 같다. 후보 `main.py` `a738307c…`의 600행은 `pause_resume` 안의 `self.library.get_session(...)`이다.
  - T1-R9 8행은 ID로 확인했다.
- **단위 c(5~10, 42)**
  - `_alert_text` 대입은 `:162`(None)와 `:1457` 두 곳뿐이다. Q에서는 `:162`·`:1460`이다.
  - `_announce` 조건은 `:1189`(Q:1192)다.
  - `desktop.py:124-126`은 `start()`(109행) 안의 `_health.clear()`(126)다.
  - QTIMER Q:469-471(done 뒤 guard), Q:476-477, Q:481을 확인했다.
  - STARTED×A0/A1 ID가 있다.
- **contract §1·§2·§2.1·§3(23~25, 37, 38, 47, 26의 첫·둘째 항목)**
  - library.py는 fb6c500 기준이다. `:1418` list_sessions에서 `sessions_page`로 이어지고, `:1370` `_require_history`가 있다.
  - `:3398`은 `pending_deletions`, `:3831`은 `_progress_deletion` 안이며 `_deletion_record`보다 앞이다. `:1250`은 `_require_management_or_capture`, `:1455`는 `_admit_session`이다.
  - `:1284-1291` get_session은 `_live`만 부른다. chunks(1694)와 capture_health(1834, for_capture 아님)도 get_session을 거친다. 그래서 "직접 요구하지 않는다"가 맞다.
  - `:384-386`의 fresh 감사(defer_history 아님)를 확인했다. `_health_input`은 HISTORY_UNAVAILABLE이면 StateConflict를 낸다.
  - main.py `:170-172`(history 판정과 coordinator 생성)와 `:422-427`(suspended와 invalidate)을 확인했다.
  - `tests/ui/test_device_policy_ui.py:264-275` `audit()`의 형태가 계약 서술과 같다. 30 s 영수증은 docstring에 있다.
- **contract-tail(27~32, 44, 48, 49)**
  - OBS-8 서술은 정적으로 확인했다. `_session_selected`가 None이면 details와 content 패널을 건드리지 않는다. ai_bridge의 `selected`(fb6c500 `ai_bridge.py:444-456`)는 privacy 패널만 갱신한다.
- **cases-head(33~36, 43, 45):** 수치는 모두 §4의 1·2와 같다.

## 6. 참고(계약 문장 밖이거나 경미해서 세지 않음)

- **r15 pA 배정문과 계약이 다르다(오케스트레이터 참고).** `assign-r15-sent.jsonl`의 pA 배정문(GS-P01a 구현)은 "계약 권고 tests/ui/test_gsp01_consent_status_ui.py", "docs/testing/gs-p01-gui-status-cases.md", "계약 r2의 GS-P01a 분모(L=2, 238행 권고)"라고 적었다. 계약 r2·r3는 `test_gsp01a_consent_status_ui.py`와 `gs-p01a-consent-status-cases.md`를 정했고, a는 276행이다. 238은 r1 값이다. 배정문에는 "또는 계약이 정한 위치"라는 단서가 있다.
- **r3 `report.md`(04:19) §6의 hash가 낡았다.** `contract.md` 행은 44407 B `4b689173…`인데, R3B 판(45950 B)과도 새 판(46549 B)과도 다르다. `cases.md` 행 `a5528e8b…`는 R3B 판과 같고 새 판과 다르다.
- contract c.1 :227 / :234의 "QTIMER 후보에서는 같은 문장이 `Q:481`"은 공개 뒤에도 남은 "후보" 표기다. commit이 같으므로 사실 오류는 아니다.
- b.1과 Q1S의 inspection_error `:758-763`에는 return(`:764`)이 들어 있지 않다. 반면 DIRECTORY_ONLY `:765-770`은 return을 포함한다. 표기 방식만 다르고 의미는 맞다.
- cases c.3 "QTIMER 공개 tree(+3/+7)"는 요약 표기다. 머리말 표에는 +1(471~474)과 +6(1483~1486) 구간도 있다.

## 7. 확인 못 한 범위

- 시험·probe·변이를 실행하지 않았다. 다음 두 가지는 실행으로 확인하지 않았다.
  - Q1S 예시(chunk descriptor 손상)에서 inventory가 inspection_error를 붙이는지. 계약도 "구현 때 확인"으로 둔다.
  - `.tmp-` 손상으로 영수증이 무효화되는 경로. `_live` 1133-1137행만 읽었다.
- decisions-r1·eval.md·r1 조사 3개·r2 조사는 hash만 확인했다. 내용 대조는 r3 edit 문장이 인용한 행에 한정했다.
- `response.md`·`report.md`·`checkpoint.md`·`recount.md`는 계약이 참조하는 위치와 §3에 필요한 행만 읽었다.
- fleet 로그는 끝 15행만 읽었다(규칙대로).
- 새 판(bde099d3 / 672a444d)은 새 6개 항목과 P1~P7의 잔존 여부만 확인했다. 전체를 다시 정독하지 않았다. 08:47:04 뒤에 또 바뀌었다면 이 대조는 그 판에 적용되지 않는다.
