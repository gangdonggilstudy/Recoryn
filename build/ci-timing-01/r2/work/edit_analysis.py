"""CI-TIMING-01 r2: r1 analysis.md (2e838ff7) -> r2/analysis.md (CIT01R-01/03/05 wording)."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/ci-timing-01")
text = (ROOT / "analysis.md").read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("2e838ff757322549")
E = [
    ("# CI-TIMING-01 분석과 경우의 수(코드보다 먼저)\n",
     "# CI-TIMING-01 분석과 경우의 수(코드보다 먼저, r2 정정판)\n\n"
     "- **r2 정정(decisions-r2, 비작성자 검토 R1 `review-root-r1/report.md` `f9b14097…`):**\n"
     "  - 7a849e2를 더했다.\n"
     "  - 원인을 단정하던 문구를 \"가장 유력, 성분 미측정\"으로 고쳤다.\n"
     "  - 소비자 fsync가 root 밖이라는 사실(G-P17a 이후)을 반영했다.\n"
     "  - 제품 위험 귀속과 R3 한계·제품 감사를 적었다.\n"
     "  - r1 판(`../analysis.md` `2e838ff7…`)은 그대로 둔다.\n"),
    ("- **기준:** main `e76cf56`. 시험·seal 경로는 2b8275a 이후 바뀌지 않았고, 실패한 두 commit도 이 경로를 바꾸지 않았다.\n",
     "- **기준:** r1은 main `e76cf56`, r2는 main `8e4e533`이다. 시험·seal 경로는 2b8275a 이후 바뀌지 않았다. 실패한 세 commit도 이 경로를 바꾸지 않았다.\n"),
    ("| G-P12c 후보 `dbff6b4`, core 3.13(`build/g-p12c/publish/ci/core313-dbff6b4.log:815`) | `G15-LAT-seal1-append0ms` | `sealer_root_max_s` **0.5177** ≥ 0.5 | writer 최장 0.0885, p99 0.0037. 거부 105. sealer 보유가 여러 번 0.065·0.089·0.147·0.211·0.518초 |\n",
     "| G-P12c 후보 `dbff6b4`, core 3.13(`build/g-p12c/publish/ci/core313-dbff6b4.log:815`) | `G15-LAT-seal1-append0ms` | `sealer_root_max_s` **0.5177** ≥ 0.5 | writer 최장 0.0885, p99 0.0037. 거부 105. sealer 보유가 여러 번 0.065·0.089·0.147·0.211·0.518초 |\n"
     "| GS-P03b 후보 `7a849e2`, core 3.13(`build/gs-p03b/publish/ci/core313-7a849e2.log:816`) | `G15-LAT-seal0-append5ms` | `sealer_root_max_s` **0.8243** ≥ 0.5 | writer 최장 0.0531, p99 0.0062. 거부 164(1트랙) |\n"),
    ("- writer는 블록마다 mutex 안에서 fsync 2회를 하는데도 p99가 3~4ms다. 따라서 CI 디스크가 항상 느린 것은 아니고, sealer 쪽에 가끔 아주 긴 일이 있다.\n",
     "- **r2 정정:** writer(소비자)의 블록당 fsync 2회는 G-P17a 이후 root **밖**이다(`chunks.py` `_append`: `sync(self._pcm)`, `sync(self._journal)`가 root 구간 사이에 있다). r1의 \"mutex 안에서 fsync\"라는 전제는 틀렸다. writer의 root 보유(p99 3~6ms)에는 fsync가 들어 있지 않다.\n"),
    ("| N1 | **SQLite commit의 fsync와 WAL checkpoint** | `synchronous=FULL` WAL commit은 WAL을 fsync한다. WAL이 커지면 commit이 checkpoint(DB 쓰기와 fsync)를 한다. 둘 다 root 안이다 |",
     "| N1 | **SQLite commit의 fsync와 WAL checkpoint(가장 유력, 성분 미측정)** | `synchronous=FULL` WAL commit은 WAL을 fsync한다. WAL이 커지면 commit이 checkpoint(DB 쓰기와 fsync)를 한다. 둘 다 root 안이다 |"),
    ("- d2c4f07의 3.6초 동안 소비자는 mutex를 기다렸다. 거부 378블록은 2트랙 공유 큐(약 1.28초)를 넘은 양과 맞는다((3.6−1.28)×200 ≈ 464, 관측 378). 즉 **긴 보유는 실제로 녹음 손실(QUEUE_DROP)을 만들었다.** 측정만의 문제가 아니라 느린 디스크에서의 제품 위험이기도 하다(§7).\n"
     "- 어느 요소가 3.6초를 만들었는지는 CI 측정이 없어 확정하지 못한다. N1이 가장 유력하다(D24 선례, 보유가 seal마다 반복되는 모양). **수정안은 다음 CI 실패가 원인을 스스로 보이도록 보유를 성분별로 기록한다.**\n",
     "- **거부(QUEUE_DROP)의 귀속(r2 정정):** 캡처 큐는 256블록이다. 1트랙이면 2.56초, 2트랙이면 1.28초 분량이다.\n"
     "  - dbff6b4(0.52초, 거부 105)와 7a849e2(0.82초, 거부 164)는 1트랙이고, 단일 sealer 보유가 큐 길이보다 짧다. 그래서 그 거부는 **소비자의 블록당 fsync 처리량**(root 밖)에서 왔을 가능성이 크다.\n"
     "  - d2c4f07(2트랙, 3.61초, 거부 378)은 두 설명과 모두 맞는다. 소비자 처리량일 수도 있고, 긴 sealer 보유 동안 소비자의 root acquire가 막힌 것일 수도 있다.\n"
     "  - 어느 쪽인지 확정하려고 r2 meter는 writer의 root acquire 대기를 기록한다(`writer_root_wait_max_s`·`p99`).\n"
     "- 어느 요소가 0.52·0.82·3.61초를 만들었는지는 CI 성분 측정이 없어 확정하지 못한다. N1이 가장 유력하다(D24 선례, 보유가 seal마다 반복되는 모양). **수정안은 다음 CI 실패가 원인을 스스로 보이도록 보유를 성분별로 기록한다.**\n"),
    ("## 7. 제품 위험(시험 정정으로 닫지 않음)\n",
     "## 6.5 r2 보강(decisions-r2)\n\n"
     "- **보유별 CPU < 0.5초 보조 판정(CIT01R-05):** SQLite 호출 안에서 도는 Python(UDF·callback·adapter·Python row_factory·지연 parameter iterator)은 S에 들어가 귀속에서 빠진다. 검토 변이 R3이 이 경로로 살아남았다.\n"
     "  - 제품 감사(검토 §2, 8e4e533): 이런 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`이고, authorizer는 다른 연결(JobStore)에만 있다.\n"
     "  - 보조 판정으로 sealer 보유마다 CPU(`thread_time`)가 0.5초보다 작아야 한다. 그러면 R3 같은 CPU 일은 잡힌다. 다만 SQLite 호출 안의 **sleep·대기**는 여전히 빠진다. 이것은 남는 한계다.\n"
     "- **배선 대조(CIT01R-04 (a)):** 같은 wrapper가 sealer의 lock 밖 sync·verify를 seal 수 이상 본다. 구조 판정 0이 \"wrapper가 안 걸려서 0\"이 아님을 보인다.\n"
     "- **release를 finally로(CIT01R-04 (c)):** 기록 중 예외가 나도 root가 풀린다.\n"
     "- **SQLite null(CIT01R-02):** SQLiteCallMeter가 없는 시험(HB4·IDX-UI)의 long hold에서는 SQLite 열이 null이다.\n"
     "- **writer acquire 대기(CIT01R-03):** 측정값으로만 기록한다.\n"
     "- HB4·IDX-UI의 벽시계 sealer 판정은 그대로 둔다(D-2).\n\n"
     "## 7. 제품 위험(시험 정정으로 닫지 않음)\n"),
    ("- 느린 디스크에서 sealer는 root를 쥔 채 SQLite commit(fsync·checkpoint)을 한다. 그동안 소비자 append가 막혀 QUEUE_DROP이 생긴다(d2c4f07: 378블록, 약 1.9초 분량).\n"
     "- 이것은 소비자 append fsync(C00 결정 4, G-P17 소관)와 같은 계열이다. 관리 경로의 S2 G04-F3-HOLD(D24, `build/g04-f3-hold-design`)와 같은 원인(root 안 commit)이기도 하다.\n"
     "- **이 수정은 그 위험을 해결하지 않는다.** 소유 단위(G-P17 또는 G04-F3-HOLD 설계)와 기한은 root가 정한다.\n",
     "- **DEF-G15-SLOWDISK(root 기록, S2):** 느린 디스크에서 QUEUE_DROP이 생긴다.\n"
     "  - 기전은 소비자의 블록당 fsync 처리량(root 밖, G-P17)과, 가능하면 sealer의 root 안 commit(G04-F3-HOLD 계열)이다.\n"
     "  - 손실은 고지된다(녹음 중 경고, health의 QUEUE_DROP gap, 상태 표시).\n"
     "  - 소유는 G-P17이 1순위다. sealer의 lock 안 commit 경계는 G04-F3-HOLD 계열과 함께 본다. 실장비에서 재현되면 S1로 올린다(decisions-r2 D-3).\n"
     "- **이 시험 정정은 그 위험을 해결하지 않는다.**\n"),
]
for old, new in E:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
out = ROOT / "r2/analysis.md"
out.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
