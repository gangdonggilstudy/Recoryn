"""r7 instruction: TEST-G16S-AUDIT-01 published as main fb6c500; move U2 BASE to fb6c500; add AUDIT row."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
F = HERE / "fragments"
PUB = "main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3)"
edits = {
    F / "boundary-u2.md": [
        ("이 문서는 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 U2의 관리 commit 경계를 설명한다.",
         "이 문서는 main `fb6c500b7e314ba69c5c583af98741c73f3930ba` 위 U2의 관리 commit 경계를 설명한다. 이 BASE는 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위에 의존 단위 TEST-G16S-AUDIT-01 3파일을 공개한 commit이며 U2 23파일과 겹치지 않는다. 아래의 U2 실행 증거(QA tree, 전체 실행 등)는 `cf1e561` 기준 그대로다.", "R7-BASE"),
        ("의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 공개 단위이며 main 공개 대기다.",
         "의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 " + PUB + ".", "R7-AUDIT"),
        ("공개 후보 `fb6c500`(parent `cf1e561`, 3파일)은 문서 검토 p8 R2 ACCEPTABLE을 받았고 task 브랜치에 있으며, main 공개 대기다.",
         "첫 공개 후보 `0174143`에 대한 문서 검토 p8 R1(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2가 ACCEPTABLE로 판정했고, 그 commit이 " + PUB + ".", "R7-AUDIT·F4"),
    ],
    F / "cases-r3-additions.md": [
        ("그 후보는 task 브랜치에 있으며 main 공개 대기다.",
         "그 commit이 " + PUB + ".", "R7-AUDIT"),
    ],
    F / "review-preface.md": [
        ("이 단위는 D27 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위 runtime7·시험12·문서4=23파일이다.",
         "이 단위는 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`(D27 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위에 TEST-G16S-AUDIT-01 3파일을 공개한 commit, U2 파일과 겹침0) 위 runtime7·시험12·문서4=23파일이다. U2 실행 증거는 `cf1e561` 기준 그대로다.", "R7-BASE"),
        ("task 브랜치에 있으며 main 공개 대기다.",
         "그 commit이 " + PUB + ".", "R7-AUDIT"),
    ],
    F / "rows-r4-new.txt": [
        ("| BASEcf1e561·D27 CI46933008670 success3·의존 TEST-G16S-AUDIT-01(시험1+사례 문서1+검토 문서1, 별도 단위) |",
         "| BASE fb6c500(TEST-G16S-AUDIT-01 공개, CI51096229121 success3, U2 파일 겹침0)·D27 cf1e561 CI46933008670 success3·U2 실행 증거는 cf1e561 기준 |", "R7-BASE"),
        ("의존 단위는 검토 pA R2 ACCEPTABLE·공개 후보 fb6c500(task/test-g16s-audit-01-publish-r2, 문서 검토 p8 R2 ACCEPTABLE)·main 공개 대기이며 선공개 가능(fix-r15/report.md).",
         "의존 단위는 main fb6c500으로 먼저 공개됨(TEST-G16S-AUDIT-01 행).", "R7-AUDIT"),
    ],
    HERE / "make_r4.py": [
        ('"""Assemble r4 LF candidates of the four U2 documents from BASE cf1e561.',
         '"""Assemble r4 LF candidates of the four U2 documents from BASE fb6c500 (main after TEST-G16S-AUDIT-01).', "R7-BASE"),
        ('BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"',
         'BASE = "fb6c500b7e314ba69c5c583af98741c73f3930ba"\nPREV_BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"  # r3/U2 evidence base', "R7-BASE"),
        ("의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 공개 단위이며 main 공개 대기다.",
         "의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 " + PUB.replace('"', '\\"') + ".", "R7-AUDIT"),
        ('    text = replace_once(text, "책임 root/후속 Codex 배정,",',
         '    text = replace_once(\n'
         '        text,\n'
         '        "기준은 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`다. root 저장 공개 기록의 CI `46933008670 success3`를 읽었으며 문서 작성자의 원격 조회는0이다.",\n'
         '        "공개 기준은 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`다. D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위에 TEST-G16S-AUDIT-01 3파일을 공개한 commit이며 U2 23파일과 겹치지 않는다. root 공개 기록의 CI는 D27 `46933008670 success3`와 AUDIT 후보 `51096229121 success3`(같은 SHA)이고 문서 작성자의 원격 조회는0이다. 아래 U2 실행 증거는 `cf1e561` 기준 그대로다.",\n'
         '        "C11 BASE moved to fb6c500 (r7)", log)\n'
         '    text = replace_once(text, "책임 root/후속 Codex 배정,",', "R7-BASE C11"),
        ('    assert len(new_by_id) == len(new_rows) == 7', '    assert len(new_by_id) == len(new_rows) == 8', "R7-AUDIT row"),
        ('                                   "G04-F3-HOLD-U2-PUBLISH"]]',
         '                                   "G04-F3-HOLD-U2-PUBLISH", "TEST-G16S-AUDIT-01"]]', "R7-AUDIT row"),
        ('    assert len(ids) == len(set(ids)) == 15', '    assert len(ids) == len(set(ids)) == 16', "R7-AUDIT row"),
        ('    assert len(result.splitlines()) == len(base.splitlines()) + 15', '    assert len(result.splitlines()) == len(base.splitlines()) + 16', "R7-AUDIT row"),
        ('proof="BASE+15 rows+3 status cells; inverse restores BASE"', 'proof="BASE+16 rows+3 status cells; inverse restores BASE"', "R7-AUDIT row"),
    ],
}
AUDIT_ROW = ("| TEST-G16S-AUDIT-01 | rcy-claude04 작성(D05) / pA 비작성자 검토 / p8 공개 문서 검토 / root 공개 | `build/test-g16s-audit-01/`·`docs/reviews/test-g16s-audit-01-review.md` | "
             "report 현재 24039009·정확1 QA tree2239303c·commit fb6c500 | "
             "PUSHED_CI_SUCCESS — push cf1e561..fb6c500, 정확3파일(tests/ui/test_device_policy_ui.py·docs/testing/g16-device-policy-cases.md·docs/reviews/test-g16s-audit-01-review.md), 같은 SHA 후보 CI51096229121 success3. "
             "G16-S fixture가 창 타이머를 멈춰 감사 영수증(30초)이 만료되던 BASE 잠복 결함을 S 행마다 창 감사 구동·READY 단언으로 고침, 입력·ID·분모·oracle·제품 불변. "
             "검토 pA R1 f681a052 CHANGES_REQUESTED S3 3(AUD-R1-01 fail 제외·02 조건·1회 수치·03 8 s 표기) → R2 959f2a67 ACCEPTABLE, 공개 문서 p8 R1 bb91a074(0174143 대상) S3 2 → R2 3ab5a31a ACCEPTABLE(fb6c500). "
             "root 공개 기록(fleet 2026-12-22T17:38:59Z) 전사·로컬 origin/main=fb6c500 확인·새 원격 조회0. 정확1 QA 31239 passed는 cf1e561 기준 |\n")
log = []
for path, pairs in edits.items():
    t = path.read_text(encoding="utf-8")
    for old, new, why in pairs:
        assert t.count(old) == 1, (path.name, why, t.count(old), old[:70])
        t = t.replace(old, new, 1)
        log.append(dict(file=path.name, why=why, old=old, new=new))
    path.write_bytes(t.encode("utf-8"))
rows = F / "rows-r4-new.txt"
t = rows.read_text(encoding="utf-8")
assert "| TEST-G16S-AUDIT-01 |" not in t and t.endswith("\n")
rows.write_bytes((t + AUDIT_ROW).encode("utf-8"))
log.append(dict(file="rows-r4-new.txt", why="R7-AUDIT row", old="", new=AUDIT_ROW))
(HERE / "r7-audit-base-edits.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print("applied", len(log))
