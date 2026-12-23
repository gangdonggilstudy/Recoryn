"""Assemble r4 LF candidates of the four U2 documents from BASE fb6c500 (main after TEST-G16S-AUDIT-01).

Reads only: BASE blobs (git cat-file), final/ fragments, product review originals,
and r3 fragments under work/fragments/. Writes only under r3-d06/.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent          # r3-d06/work
OUT = HERE.parent                               # r3-d06
REPO = OUT.parents[2]
FINAL = REPO / "build/g04-f3-hold-u2-docs/final"
FRAG = HERE / "fragments"
BASE = "fb6c500b7e314ba69c5c583af98741c73f3930ba"
PREV_BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"  # r3/U2 evidence base
HEADER = "| 배정 | 세션 | 현재 쓰기 | 교육 후 첫 작업 계획 | 상태 |\n| --- | --- | --- | --- | --- |\n"
DOCS = [
    "docs/implementation/g04-management-commit-boundary.md",
    "docs/testing/g04-unfinished-session-cases.md",
    "docs/reviews/g04-f3-hold-review.md",
    "docs/collaboration/assignments.md",
]
REVIEWS = [
    ("R1", "build/g04-f3-hold-u2-product-review/report.md", "4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e"),
    ("R2", "build/g04-f3-hold-u2-product-review/recheck-r2.md", "ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821"),
    ("R3", "build/g04-f3-hold-u2-product-review/recheck-r3.md", "8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a"),
    ("R4", "build/g04-f3-hold-u2-product-review/recheck-r4.md", "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49"),
    ("R5", "build/g04-f3-hold-u2-product-review/recheck-r5.md", "5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a"),
    ("R6", "build/g04-f3-hold-u2-product-review/recheck-r6.md", "381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9"),
    ("R7", "build/g04-f3-hold-u2-product-review/recheck-r7.md", "92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3"),
]
FINAL_PINS = {
    "cases-u2.md": "d5d812e3c10c8370f899afb68ca5fb29bacfdeb28362020441eaf5561c083757",
    "rows.txt": "b82c467ff5a98e3745fa73720a76dc73920a2ff5d6143e72b6fb444986789754",
    "status-updates.json": "10df82b86e3e7e14294052ac9c35731546c5646775ccf9140864986081d17a84",
    "candidate/g04-f3-hold-review.md": "93ec81296c5e8de634cd8e491136ea66e06762bb2a73b55b9a2f50798f087977",
}
PLACEHOLDERS = ["[R16 결과 대기]", "[r8 판정 대기]"]
RETIRED = ["[r7 판정 대기]", "[정확25 QA 결과 대기]"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(path):
    raw = subprocess.check_output(["git", "cat-file", "blob", BASE + ":" + path], cwd=REPO)
    assert b"\r" not in raw and raw.endswith(b"\n")
    return raw


def absent_in_base(path):
    return subprocess.check_output(["git", "ls-tree", "--name-only", BASE, "--", path], cwd=REPO) == b""


def lf(path):
    data = Path(path).read_bytes()
    assert b"\r" not in data and data.endswith(b"\n"), path
    return data


def row(text, key):
    found = [line for line in text.splitlines(keepends=True) if line.startswith("| " + key + " |")]
    assert len(found) == 1, key
    return found[0]


def reject_build_links(raw):
    text = raw.decode("utf-8")
    text = re.sub(r"(?ms)^(```|~~~)[^\n]*\n.*?^\1[^\n]*(?:\n|$)", "", text)
    text = re.sub(r"(`+)(?:(?!\1).)*?\1", "", text, flags=re.S)
    targets = (re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)", text)
               + re.findall(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)", text))
    assert not any("build/" in t.replace("\\", "/") for t in targets), "build link"


def replace_once(text, old, new, label, log):
    assert text.count(old) == 1, (label, text.count(old))
    log.append(dict(label=label, old=old, new=new))
    return text.replace(old, new, 1)


def cases_fragment(log):
    text = lf(FINAL / "cases-u2.md").decode("utf-8")
    text = replace_once(
        text,
        "runtime7+시험8+문서4=정확19파일 후보로, 구현 pA·제품 검토 pB·문서 초안 p9/검토 p8·공개 root다. 최종 작성자 입력은 FIX-R5 `fix-r5/candidate/`15파일과 report `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`다.",
        "공개 범위는 runtime7+시험12+문서4=정확23파일이다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). 구현은 단계①~④·FIX-R1~R13이 pA, FIX-R14·R15가 root(D05 직접 작성), FIX-R16이 pA다. 제품 검토는 pB(r1~r6 D04 당시 Codex 세션, r7·r8 D06 Claude 세션), 문서 초안 p9(final은 같은 pane의 이전 Codex 세션, r3·r4는 D06 새 Claude 세션)/검토 p8, 공개는 root다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 재확인을 받은 마지막 작성자 제출은 FIX-R15 `fix-r15/candidate/`19파일과 report 현재 raw `bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9`(작성 시점 판 `63b7af5f…`는 D08 백업 commit `fa4c3e0`)이다. r7 CHANGES_REQUESTED 뒤 root 결정 R16-RECHECK-R7에 따른 FIX-R16의 최종 결과는 [R16 결과 대기]이고(작성 기준 2026-12-23 01:03 KST 중간 보고는 BLOCKED, 아래 '현재 상태' 문단), 재확인 r8은 [r8 판정 대기]다. FIX-R5 `fix-r5/candidate/`15파일과 report `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`은 아래 이력의 당시 입력이다.",
        "C1 intro scope/roles/current input (r4: r7·R16·re-pin, D3R-03·06)", log)
    text = replace_once(
        text,
        "문서1단계는 p8 `04362291…` ACCEPTABLE OPEN0이지만 이후 제품·계약 delta와 원문 조립은 별도2단계 검토 대상이다.",
        "final 단계의 문서 1단계 p8 `04362291…`(조립 전 후보3·행 조각·메시지)와 2단계 `e6daf44a…`(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)는 ACCEPTABLE OPEN0이었다. 그 뒤의 제품·계약 delta를 반영한 r3은 p8 검토 `b843c012…` CHANGES_REQUESTED였고, 이 판(r4)의 검토는 별도다.",
        "C9 docs review stages as history (D3R-11)", log)
    text = replace_once(
        text,
        "공통 target 재조정은 root/S try-only·R timeout0·공유1초 monotonic 예산·재시도0이며",
        "공통 target 재조정은 root/S try-only·R timeout0·공유1초 monotonic 예산을 쓴다. 재시도는 FIX-R3 당시0이었고, FIX-R12부터 비capture의 실제 root/S try 경합만 1 ms 간격·추가≤1000·원 1초 안에서 재시도한다(아래 FIX-R10~R13 절).",
        "C10 retry-0 as FIX-R3 history (D3R-11)", log)
    text = replace_once(
        text,
        "PER_BLOCK/FULL·원 ACK·F3 동시 관리·단일 단조 등록 deadline·authority receipt는 유지한다.",
        "PER_BLOCK/FULL·원 ACK·F3 동시 관리·단일 단조 등록 deadline·authority receipt는 유지한다. seal FIFO만 root 범위 개정 U2-AM2로 4→5다.",
        "C2 AM2 FIFO", log)
    text = replace_once(
        text,
        "최종 기존 함수12개 적응과 추가 시험3개 때문에 원16에서 **19파일**이 됐다. 공개 API/분모/기대 약화 허가가 아니다.",
        "FIX-R5까지 기존 함수12개 적응과 추가 시험3개 때문에 원16에서 **19파일**이 됐다. 이후 root 범위 개정 U2-AM3(외부 시험3 관측 적응)과 U2-AM4(외부 시험1 UI close ACK 관측 적응)로 **23파일**이 됐다. `test_seal_phases.py`는 적응하지 않고 제품이 정상 append 연결0을 복원했다. 공개 API/분모/기대 약화 허가가 아니다.",
        "C3 AM3/AM4 file count", log)
    text = replace_once(
        text,
        "기준은 D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`다. root 저장 공개 기록의 CI `46933008670 success3`를 읽었으며 문서 작성자의 원격 조회는0이다.",
        "공개 기준은 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`다. D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 위에 TEST-G16S-AUDIT-01 3파일을 공개한 commit이며 U2 23파일과 겹치지 않는다. root 공개 기록의 CI는 D27 `46933008670 success3`와 AUDIT 후보 `51096229121 success3`(같은 SHA)이고 문서 작성자의 원격 조회는0이다. 아래 U2 실행 증거는 `cf1e561` 기준 그대로다.",
        "C11 BASE moved to fb6c500 (r7)", log)
    text = replace_once(text, "책임 root/후속 Codex 배정,", "책임 root/후속 작업자 배정(D06 전 세션 Claude),", "C8 codec follow-up owner per D06", log)
    text = replace_once(text, "### FIX-R5 최종 작성자 실행", "### FIX-R5 당시 작성자 실행", "C4 heading R5 history", log)
    text = replace_once(text, "현재 R5의 LF 회귀2338은 실행하지 않았으며", "R5의 LF 회귀2338은 실행하지 않았으며", "C5 R5 no longer current", log)
    r4row = "| recheck-r4 `e8a49128…` / FIX-R5 | LF/CRLF 신규89 PASS, 원반례2+추가8의 최초실행9 PASS/1 harness INVALID·올바른frame 단독1회PASS. 단일변이4 KILLED | RECHECKED_ACCEPTABLE OPEN0·U2P-R-04 CLOSED. root 후보15 인수. 회귀2338/288·전체QA/CI는 이 재확인에서 미실행 |\n"
    text = replace_once(
        text, r4row,
        r4row
        + "| recheck-r5 `5fbec379…` / FIX-R9-CONT | 독립 손6+원 native-debt2 8 PASS, LF/CRLF 신규89 PASS, 영향13모듈 CRLF 4385 중 4384 PASS/1 FAIL, GS02 한정8 7 PASS/1 FAIL. 변이6 KILLED | 원01~04 CLOSED 유지, 새05 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 이 재확인에서 미실행 |\n"
        + "| recheck-r6 `381ee677…` / FIX-R11 | 독립 손12+원 native-debt2 14 PASS, 원 GS02 3사본 24회 중 23 PASS/1 FAIL, LF/CRLF 신규89 PASS, 영향14모듈 CRLF 3068 PASS. 변이 4 KILLED/1 MASKED | 05 원인 정정 확인, 새06 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 이 재확인에서 미실행 |\n"
        + "| recheck-r7 `92c082d4…` / FIX-R15 | LF/CRLF 신규89 PASS, 원 GS02 3사본 24 PASS, capture probe R15 0/3·R11 library 3/3, race probe 0/2, harness 오류 무효 probe 5건 보존. 변이 4 KILLED/1 SURVIVED(M05) | 06 CLOSED, 새07 S2·PERF-01 S2·08~10 S3 CHANGES_REQUESTED. root R16-RECHECK-R7 수락. 전체·coverage·wheel은 이 재확인에서 미실행 |\n"
        + "| recheck-r8 / FIX-R16 | [r8 판정 대기] | [r8 판정 대기] |\n",
        "C6 recheck r5/r6/r7 rows + r8 placeholder (D3R-04)", log)
    old_tail_start = "마지막 원문 raw SHA256은 `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다."
    i = text.index(old_tail_start)
    old_tail = text[i:]
    assert old_tail.count("\n") == 1 and old_tail.endswith("P1 HOLD다.\n")
    additions = lf(FRAG / "cases-r3-additions.md").decode("utf-8")
    new_tail = ("r4 원문 raw SHA256은 `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`다. "
                "root는 이 판정으로 FIX-R5 후보15를 제품 후보로 인수했고 U2P-R-01~04는 독립 검토 이력상 CLOSED다. "
                "그 뒤 정확19 QA-R1이 실패해 아래 FIX-R6~R16이 이어졌다.\n\n" + additions)
    text = replace_once(text, old_tail, new_tail, "C7 r4 closing paragraph -> R6~R16 additions", log)
    data = text.encode("utf-8")
    assert b"\r" not in data and data.endswith(b"\n")
    return data


def main():
    proof = dict(base=BASE, documents={}, inputs={}, placeholders={})
    for name, digest in FINAL_PINS.items():
        data = (FINAL / name).read_bytes()
        assert sha(data) == digest, name
        proof["inputs"]["build/g04-f3-hold-u2-docs/final/" + name] = digest
    for name in ["boundary-u2.md", "cases-r3-additions.md", "cases-r7-section.md", "review-preface.md", "rows-r4-new.txt", "status-u1u2-r4.txt"]:
        proof["inputs"]["work/fragments/" + name] = sha(lf(FRAG / name))
    candidate = OUT / "candidate"
    candidate.mkdir(exist_ok=True)

    # 1 boundary: new document
    path = DOCS[0]
    assert absent_in_base(path)
    data = lf(FRAG / "boundary-u2.md")
    (candidate / Path(path).name).write_bytes(data)
    proof["documents"][path] = dict(candidate=Path(path).name, bytes=len(data), raw_sha256=sha(data), proof="new document (not in BASE)")

    # 2 cases: BASE + append
    path = DOCS[1]
    base = blob(path)
    log = []
    frag = cases_fragment(log)
    data = base + b"\n" + frag
    (candidate / Path(path).name).write_bytes(data)
    assert data[:len(base)] == base
    proof["documents"][path] = dict(candidate=Path(path).name, bytes=len(data), raw_sha256=sha(data), base_bytes=len(base), base_raw_sha256=sha(base), fragment_sha256=sha(frag), proof="BASE+append only", replacements_on_final_fragment=[dict(label=x["label"]) for x in log])

    # 3 review: new preface + six raw originals
    path = DOCS[2]
    assert absent_in_base(path)
    final_review = (FINAL / "candidate/g04-f3-hold-review.md").read_bytes()
    data = lf(FRAG / "review-preface.md")
    data += ("\n마지막 결속 재확인: `" + REVIEWS[-1][1] + "` / raw SHA256 `" + REVIEWS[-1][2] + "` / 첫 상태 CHANGES_REQUESTED. recheck-r8: [r8 판정 대기].\n\n").encode("utf-8")
    originals = []
    for label, source, digest in REVIEWS:
        raw = (REPO / source).read_bytes()
        assert sha(raw) == digest and b"\r" not in raw, source
        reject_build_links(raw)
        if label in ("R1", "R2", "R3", "R4"):
            header = ("\n\n## Product review " + label + " - verbatim\n\n").encode("ascii")
            assert final_review.count(header + raw) == 1, label  # same bytes as final assembly
        data += ("\n\n## Product review " + label + " - verbatim\n\n").encode("ascii")
        originals.append(dict(label=label, source=source, bytes=len(raw), offset=len(data), raw_sha256=digest))
        data += raw
    for o in originals:
        assert sha(data[o["offset"]:o["offset"] + o["bytes"]]) == o["raw_sha256"]
    (candidate / Path(path).name).write_bytes(data)
    proof["documents"][path] = dict(candidate=Path(path).name, bytes=len(data), raw_sha256=sha(data), proof="new preface+seven raw review originals; R8 pending", originals=originals)

    # 4 assignments: BASE + rows + 3 status cells
    path = DOCS[3]
    base = blob(path).decode("utf-8")
    assert base.count(HEADER) == 1
    final_rows = lf(FINAL / "rows.txt").decode("utf-8").splitlines(keepends=True)
    by_id = {line.split("|")[1].strip(): line for line in final_rows}
    new_rows = lf(FRAG / "rows-r4-new.txt").decode("utf-8").splitlines(keepends=True)
    new_by_id = {line.split("|")[1].strip(): line for line in new_rows}
    assert len(new_by_id) == len(new_rows) == 8
    codec = by_id["TEST-CODEC-ORDER-S3"]
    assert codec.count("후속 Codex 미배정") == 1
    codec_r3 = codec.replace("후속 Codex 미배정", "후속 작업자 미배정(D06 전 세션 Claude)", 1)
    order = (
        [by_id["G09a-D27-CI"], by_id["G09a-D27-QA"], by_id["G09a-D27-DOCS-R1"]]
        + [new_by_id[k] for k in ["D05-D06-U2-ROLE-CHANGE", "G04-F3-HOLD-U2-ROOT-DECISIONS", "G04-F3-HOLD-U2-QA-R1",
                                   "G04-F3-HOLD-U2-IMPLEMENTATION", "G04-F3-HOLD-U2-PRODUCT-REVIEW", "U2P-PERF-01",
                                   "G04-F3-HOLD-U2-PUBLISH", "TEST-G16S-AUDIT-01"]]
        + [codec_r3]
        + [by_id[k] for k in ["G09a-PUBLIC-INSPECTOR-SCOPE", "G09a-PUBLIC-INSPECTOR-U0", "G09a-PUBLIC-INSPECTOR-U0-REVIEW", "UD-INSPECTOR-01"]]
    )
    rows = "".join(order)
    ids = [line.split("|")[1].strip() for line in order]
    assert len(ids) == len(set(ids)) == 16
    assert all(len(line.split("|")) == 7 and line.endswith(" |\n") for line in order)
    assert all("| " + key + " |" not in base for key in ids)
    dropped = sorted(set(by_id) - set(ids))
    replaced_final_rows = sorted(k for k in by_id if k in new_by_id)
    final_updates = json.loads((FINAL / "status-updates.json").read_bytes())
    updates = dict(final_updates)
    updates["G04-F3-HOLD-U1-U2-PROGRESS"] = lf(FRAG / "status-u1u2-r4.txt").decode("utf-8").rstrip("\n")
    assert set(updates) == {"G09a-D27-PUBLISH", "G04-F3-HOLD-U1-U2-PROGRESS", "G04-F3-HOLD"}
    transitions = {}
    result = base
    for key, status in updates.items():
        before = row(base, key)
        cells = before.rstrip("\n").split("|")
        assert len(cells) == 7 and "|" not in status and "\n" not in status
        cells[5] = " " + status + " "
        after = "|".join(cells) + "\n"
        result = result.replace(before, after, 1)
        transitions[key] = dict(before=before, after=after, same_as_final=(status == final_updates[key]))
    result = result.replace(HEADER, HEADER + rows, 1)
    inverse = result.replace(HEADER + rows, HEADER, 1)
    for change in transitions.values():
        inverse = inverse.replace(change["after"], change["before"], 1)
    assert inverse == base
    assert len(result.splitlines()) == len(base.splitlines()) + 16
    assert "OPEN_S2" in row(result, "G04-F3-HOLD")
    data = result.encode("utf-8")
    (candidate / "assignments.md").write_bytes(data)
    proof["documents"][path] = dict(
        candidate="assignments.md", bytes=len(data), raw_sha256=sha(data), proof="BASE+16 rows+3 status cells; inverse restores BASE",
        added_row_ids=ids, rows_kept_from_final=[k for k in ids if k in by_id and k != "TEST-CODEC-ORDER-S3"],
        rows_replaced_from_final=replaced_final_rows, rows_new_in_r3=[k for k in ids if k not in by_id],
        codec_row_edit="후속 Codex 미배정 -> 후속 작업자 미배정(D06 전 세션 Claude)", final_rows_dropped=dropped,
        transitions=transitions, inverse_recovers_BASE=True)

    for p in DOCS:
        name = proof["documents"][p]["candidate"]
        text = (candidate / name).read_text(encoding="utf-8")
        proof["placeholders"][p] = {ph: text.count(ph) for ph in PLACEHOLDERS}
        assert all(old not in text for old in RETIRED), (p, "retired placeholder left")
    proof["exact_unit_documents"] = DOCS
    (OUT / "work" / "docs-proof-r4.json").write_text(json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (OUT / "work" / "cases-replacements-r4.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for p in DOCS:
        d = proof["documents"][p]
        print(p, d["bytes"], d["raw_sha256"], proof["placeholders"][p])


if __name__ == "__main__":
    main()
