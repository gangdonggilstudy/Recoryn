"""GS-P03 contract r3: apply the r2 root review (S2-1..6, S3-1..10) and decisions-r2 to a copy of r2.

Every edit replaces text that occurs exactly once. Run once on r3/contract.md copied from r2.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

R3 = Path(__file__).resolve().parent.parent
DOC = R3 / "contract.md"
R2_SHA = "cfac5ef90c569ae6d99263e56dde6bcdcfcdf0ce752fe2a7346e3702e982bcec"

EDITS: list[tuple[str, str]] = [
    # --- header ---------------------------------------------------------------------------
    ("# GS-P03 안전한 전사 export와 CLI 출력 회귀 — 계약 r2\n\n상태: **계약 초안 r2(DRAFT)**.",
     "# GS-P03 안전한 전사 export와 CLI 출력 회귀 — 계약 r3\n\n상태: **계약 초안 r3(DRAFT)**."),
    ("  - r2: rcy-claude-p9(w5:p9, root 배정 r29)\n  - 둘 다 자기 결과를",
     "  - r2: rcy-claude-p9(w5:p9, root 배정 r29)\n"
     "  - r3: rcy-claude-p9(w5:p9, root 대기 입력 \"G11b 다음\")\n  - 모두 자기 결과를"),
    ("  - root 독립 평가 `../root-eval/eval.md`(`89439833…`, AGREE 11 / DISAGREE 1 / factual 6, CONDITIONAL)\n",
     "  - root 독립 평가 `../root-eval/eval.md`(`89439833…`, AGREE 11 / DISAGREE 1 / factual 6, CONDITIONAL)\n"
     "  - r2 `../r2/contract.md`(`cfac5ef9…`), root 비작성자 검토 `../r2-review-root/report.md`(`9ae9c543…`, S2 6 / S3 10)\n"
     "  - root 판정 `../decisions-r2.json`(GS-P03-DECISIONS-R2)\n"),
    ("- **r1 대비 바뀐 점과 그 근거:** [response.md](response.md)에 항목별로 있다.\n",
     "- **r2 대비 바뀐 점과 그 근거:** [response.md](response.md)에 항목별로 있다. r1 대비는 `../r2/response.md`다.\n"),
    ("**기준.** 행 번호는 main `ddbb909` 기준이다(r2 작성 때 HEAD와 같고, r1 이후 src·tests 변경은 0이다).",
     "**기준.** 행 번호는 main `ddbb909` 기준이다(r3 작성 때 HEAD와 같고, r1 이후 src·tests 변경은 0이다)."),
    ("| **GS-P03b** | 시험 보강(시험만) | CLI 기본 root, CLI 잡히는 예외의 출력, 오디오 반복 export | G-P10 착수 전 |\n"
     "| **GS-P03c** | 기능·오류 수정 | `cli.main` 최상위 catch-all과 집합 밖 예외 행 | G-P09b 착수 전에 공개하거나 G-P09b에 병합(root 결정) |\n",
     "| **GS-P03b** | 시험 보강(시험만) | CLI 기본 root, CLI 잡히는 예외의 출력, 오디오 반복 export | **G-P09b 착수 전**(그래서 G-P10 전도 만족) |\n"
     "| **GS-P03c** | 기능·오류 수정 | `cli.main` 최상위 catch-all과 집합 밖 예외 행 | **b 다음.** G-P09b 착수 전에 공개하거나 G-P09b에 병합(root 결정) |\n"
     "\n순서(root 판정 decisions-r2): **b → c**. b는 G-P09b 전, a는 G-P12c 공개 뒤·GS-P09 전이다.\n"),
    # --- S3-1 -------------------------------------------------------------------------------
    ("| 기본 root 분기, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체(일반 오류·삭제·확정/복구 분기) | b, c |",
     "| 기본 root 분기, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체(일반 오류·삭제·확정/복구 분기). "
     "같은 행의 \"독립 golden bytes\"는 P08 배분(`s3-bundle-plan.md:65`)이라 이 계약 범위 밖이다 | b, c |"),
    # --- S2-1: deletion signals in the GUI path ------------------------------------------------
    ("- **삭제 권위.**\n"
     "  - 본문은 `store.transcript` → `_load` → `_live`(`store.py:364-382`)로 읽는다.\n"
     "  - 읽는 시점의 삭제(`deleted_sessions`, `CONTENT_SESSION_DELETED`)는 거부한다. 읽은 뒤 쓰기 전에 생긴 의도는 막지 않는다.\n",
     "- **삭제 권위(정정, r2 검토 S2-1).**\n"
     "  - 본문은 `store.transcript` → `_load` → `ContentStore._live`(`store.py:364-382`)로 읽는다.\n"
     "  - GUI 경로의 store 연결 `self._db`는 Library와 같은 `db_path`다(`store.py:286-288`). 그래서 `_live`는 먼저 `self.library.get_session`을 부른다(`:370-371`).\n"
     "  - `Library._live`(`library.py:1124-1139`)가 내는 신호는 두 가지다.\n"
     "    - `deleted_sessions` 행이나 journal 의도가 있으면 `_writer_intent`가 True가 되어(`:1027-1041`) `StateConflict(\"Session has a deletion intent\")`를 낸다.\n"
     "    - 이력을 검증할 수 없으면 `ValidationError(\"DELETION_HISTORY_UNAVAILABLE\")`를 낸다(`:1135-1137`).\n"
     "  - 그래서 GUI export에서 `StateConflict(\"CONTENT_SESSION_DELETED\")`(`store.py:375`)는 사실상 도달하지 않는다. 세션이나 revision이 없으면 `KeyError`다(`:450`).\n"
     "  - 같은 두 예외를 G-P12c 범위 초안도 명시한다(`build/g-p12c/scope-draft.md:15`). G-P12c 후보는 `content.py` 모듈 상수 `_DELETED_CODES = {\"Session has a deletion intent\", \"CONTENT_SESSION_DELETED\"}`로 정확히 일치하는 args만 분류한다(`build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`). root G-P12c 판정은 \"KeyError 문구를 삭제 문구와 분리(거짓 삭제 안내 금지)\"다.\n"
     "  - 읽은 뒤 쓰기 전에 생긴 의도는 지금 막지 않는다.\n"),
    # --- S3-2 -------------------------------------------------------------------------------
    ("`--version` 호출(`tests/e2e/test_cli.py:25`)을 빼면 모든 CLI 시험이 `--root`를 명시한다.",
     "`--version`(`tests/e2e/test_cli.py:25`)과 `--help`(`tests/integration/test_network_boundary.py:49`) 호출을 빼면 모든 CLI 시험이 `--root`를 명시한다."),
    # --- decisions-r2 ------------------------------------------------------------------------
    ("### 3.2 r2에서 새로 요청하는 결정(권고안으로 계약을 썼다)\n",
     "### 3.2 r2에서 요청한 결정(root 판정 decisions-r2: 모두 A)\n\n"
     "판정은 GD-P03-10a A, GD-P03-10b A, GD-P03-13 A(`transcript-<session12>-<revision8>.<ext>`)다. "
     "R-08(a 행 수)은 수용됐다. DEF-P03-1은 보류(나중 배정)다. 아래 표는 결정 근거 기록이다.\n"),
    ("| GD-P03-13 | 고유 기본 이름 형식(GD-P03-01 A 조건) | **A** `transcript-<session_id 앞 12자>-<revision_id 앞 8자>.srt` /",
     "| GD-P03-13 | 고유 기본 이름 형식(GD-P03-01 A 조건) | **A** `transcript-<session_id 앞 12자>-<revision_id 앞 8자>.<ext>`(ext는 처음 선택된 필터 SRT의 `srt`) /"),
    ("| C-A3 | **고유 기본 이름**(GD-P03-13 A) | dialog 기본 이름 = `transcript-<session 12>-<revision 8>.srt` |",
     "| C-A3 | **고유 기본 이름**(GD-P03-13 A) | dialog 기본 이름 = `transcript-<session 12>-<revision 8>.<ext>`. 처음 선택된 필터가 SRT이므로 기본값은 `.srt`다 |"),
    # --- a: order and files --------------------------------------------------------------------
    ("- **선행.** G-P12c 공개 뒤에 한다(같은 `content.py`). GS-P09보다 먼저 공개하기를 권한다(§7).",
     "- **선행.** G-P12c 공개 뒤, GS-P09 전이다(root 판정 decisions-r2 order, 같은 `content.py`)."),
    # --- S3-3 / S3-10 / S2-1: C-A4, C-A7, C-A8 ----------------------------------------------------
    ("| C-A4 | **게시.** 순서는 다음과 같다. 같은 디렉터리에 고유 임시 이름을 O_EXCL로 만든다 → 전체 bytes를 쓴다(짧은 쓰기는 다시 쓰고, 0바이트 진행이면 실패) → flush·fsync → C-A7 재확인 → **대상이 있으면 실패하는** `os.rename` |",
     "| C-A4 | **worker 순서와 게시**(I5, r2 검토 S3-3·S3-10). worker 순서를 고정한다: ① C-A1 판정 → ② win32 guard(아니면 임시 생성 전에 `EXPORT_FAILED`) → ③ store 읽기(`export_transcript`) → ④ 같은 디렉터리 고유 임시 이름을 `_safe.open_file(path, \"xb\")`로 연다(O_EXCL, 열기 전후 `check_path`, identity, `_safe.py:155-170`) → ⑤ `_safe.write_all`(0바이트 진행 → OSError, `:178-184`) → ⑥ `_safe.sync`(`:187-189`) → ⑦ C-A7 재확인(store 재읽기 + 대상·임시의 `check_path` + 라이브러리 포함 검사, `atomic_json` 선례 `:205-206`) → ⑧ **대상이 있으면 실패하는** `os.rename`. 새 쓰기 primitive를 만들지 않는다 |"),
    ("지우지 못하면 남은 임시 이름을 결과에 기록한다. 다른 파일은 건드리지 않는다. win32가 아니면 게시하지 않고 `EXPORT_FAILED`다 |",
     "지우지 못하면 남은 임시 이름을 결과에 기록한다. 다른 파일은 건드리지 않는다. win32가 아니면 임시 생성 전에 `EXPORT_FAILED`다(임시 0, rename 0). TR-04의 \"임시 생성 0\"은 ③이 ④보다 앞서기 때문이다 |"),
    ("| C-A7 | **게시 직전 삭제 권위**(GD-P03-07 A). rename 직전에 store의 같은 삭제 판정(`_live` 계약, 공개 API로 호출)을 다시 확인한다. 의도가 있으면 게시하지 않고 임시 파일을 지운다 | 최종 이름 0, 표시는 삭제 중 문구다.",
     "| C-A7 | **게시 직전 삭제 권위**(GD-P03-07 A, S2-1). rename 직전에 **`self.store.transcript(revision_id)`를 다시 부른다**(공개 API, `_load` → `_live` → `library.get_session`, 읽기와 같은 권위). 예외가 나면 §4.3 분류 규칙으로 code를 정하고, 게시하지 않고 임시 파일을 지운다 | 최종 이름 0, 표시는 분류된 code의 문구다(삭제 의도면 삭제 중 문구)."),
    ("| C-A8 | **실패 표시**(GD-P03-08 A). worker가 모든 실패를 잡아 **전용 결과 형**으로 돌려준다(`NormalizedFailure`·`AIStatus`가 아니어야 함). 패널은 닫힌 code를 손 문구로 content `status`에 쓴다 |",
     "| C-A8 | **결과 표시**(GD-P03-08 A, S3-9). worker가 모든 실패를 잡아 **전용 결과 형**으로 돌려준다(`NormalizedFailure`·`AIStatus`가 아니어야 함). 실제 `DesktopAI.operation`의 실패 경로(`ai_bridge.py:426-432`, 항상 `job_status`에 \"AI 작업 중단\")를 타지 않는다. 패널은 닫힌 code를 손 문구로 content `status`에 쓴다. 완료·실패 문구는 패널이 클릭 때의 `session_id`·`view_generation`에 그대로 있을 때만 쓴다(기존 guard `content.py:606-607`과 같음). 세션이 바뀌었으면 문구를 쓰지 않는다(파일 결과는 그대로) |"),
    # --- S3-4: device names ---------------------------------------------------------------------
    ("5. 장치 이름(`CON`·`PRN`·`AUX`·`NUL`·`COM1`~`COM9`·`LPT1`~`LPT9`, 확장자 무관), 끝 점·끝 공백 → `EXPORT_TARGET_UNSAFE`\n",
     "5. 장치 이름(확장자 무관, 대소문자 무시), 끝 점·끝 공백 → `EXPORT_TARGET_UNSAFE`. 집합은 하나로 정한다(I5, S3-4): `_safe.identifier`의 집합(`_safe.py:27-35`: `CON`·`PRN`·`AUX`·`NUL`·`COM0`~`COM9`·`LPT0`~`LPT9`)에 Windows 예약 이름 `CONIN$`·`CONOUT$`와 위첨자 숫자 `COM¹`~`COM³`·`LPT¹`~`LPT³`를 더한 상위 집합이다. `export_target` 안에 이 상수 하나를 두고, 출처 두 곳을 주석으로 적는다\n"),
    ("**C-A4에서 게시 뒤 identity 확인을 뺀 이유**(eval GD-P03-03 조건 ②).\n",
     "**판정 순서 1과 2의 겹침(S2-2).** 순서 1의 `\\\\`·`//` 접두 검사와 \"드라이브 문자 아님\" 검사는 UNC 계열(TP-02~05)을 같은 code로, I/O 없이 함께 거부한다(선례 `local_path`도 두 검사를 겹쳐 둔다, `_artifact_io.py:216-220`). 그래서 접두 검사 하나만 지우는 변이는 등가다. 경우의 수는 \"순서 1 전체 제거\"를 필수 변이로 두고, TP-02~05에서 드라이브 종류 probe 호출 0을 I7 spy로 단언한다.\n\n"
     "**잔여 위험(S3-3).** `check_path`는 협력 프로세스 경계다. 같은 사용자 권한으로 디렉터리를 바꿔치기하는 경쟁은 막지 않는다(`_safe.py:117-118`). 보안 검토 대상으로 적는다.\n\n"
     "**C-A4에서 게시 뒤 identity 확인을 뺀 이유**(eval GD-P03-03 조건 ②).\n"),
    # --- S2-1: classification in 4.3 -----------------------------------------------------------
    ("| `EXPORT_SESSION_DELETED` | store 권위(읽기 시점 또는 게시 직전)가 삭제를 봄 | 삭제 중 세션이라 내보내지 않았다는 안내(G-P12c 문구 체계) |\n"
     "| `EXPORT_FAILED` | 그 밖의 모든 실패(store 무결성, 임시·쓰기·fsync·rename 기타, win32 아님) |",
     "| `EXPORT_SESSION_DELETED` | store 권위(읽기 시점 또는 게시 직전)가 삭제 의도를 봄(분류 규칙 1) | 삭제 중 세션이라 내보내지 않았다는 안내(G-P12c 문구 체계) |\n"
     "| `EXPORT_HISTORY_UNAVAILABLE` | 삭제 이력을 검증할 수 없음(분류 규칙 2) | G-P12c의 삭제 이력 확인 불가 문구와 같은 문구 |\n"
     "| `EXPORT_FAILED` | 그 밖의 모든 실패(`KeyError`, store 무결성, 임시·쓰기·fsync·rename 기타, win32 아님) |"),
    ("| busy | `operation()`이 False | 다른 AI 작업이 끝난 뒤 다시 내보내라는 안내 |\n",
     "| busy | `operation()`이 False | 다른 AI 작업이 끝난 뒤 다시 내보내라는 안내 |\n\n"
     "**store 예외의 분류 규칙(S2-1).** 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다.\n"
     "- GS-P03a는 G-P12c 공개 뒤에 같은 `content.py`에서 G-P12c의 분류(`_DELETED_CODES`)를 재사용한다. G-P12c가 그 상수를 공개하지 않으면 아래 정확 일치를 이 단위가 둔다(선례 `app/desktop.py:366-367`).\n"
     "1. `StateConflict`이고 `args`가 `(\"Session has a deletion intent\",)` 또는 `(\"CONTENT_SESSION_DELETED\",)` → `EXPORT_SESSION_DELETED`\n"
     "2. `ValidationError` 또는 `StateConflict`이고 `args == (\"DELETION_HISTORY_UNAVAILABLE\",)` → `EXPORT_HISTORY_UNAVAILABLE`\n"
     "3. `KeyError`(세션·revision 없음) → `EXPORT_FAILED`. 삭제 문구를 쓰지 않는다(거짓 삭제 안내 금지)\n"
     "4. 그 밖 → `EXPORT_FAILED`\n"),
    # --- S2-5: b before G-P09b ---------------------------------------------------------------
    ("- **선행.** G-P10 착수 전에 공개한다(next-wave-survey §3-8). 다른 단위와 쓰기 겹침은 0이다.\n",
     "- **선행.** **G-P09b 착수 전에 공개한다**(root 판정 decisions-r2 S2-5).\n"
     "  - G-P09b는 `cli.py`·`ui/main.py`를 쓰고(`g09-migration-backup-cases.md:388`), `cli._export`를 reader 수명에 연결한다(`:356`).\n"
     "  - G-P09b 뒤에 공개하면 CE-EXPORT seam(`cli.py:216`), RE-01·03~06, RE-02(`main.py:985-1001`)가 HEAD 기준과 어긋날 수 있다. G-P09b의 15파일 집합으로는 b 시험을 적응할 수 없다.\n"
     "  - G-P10은 G-P09 push 뒤에 시작하므로(`assignments.md:526`) G-P10 전 조건도 따라 만족한다.\n"
     "  - 다른 단위와 쓰기 겹침은 0이다.\n"),
    # --- S2-4: export.json excluded from the hash map --------------------------------------------
    ("| 두 결과의 (상대 경로 → bytes sha256) 사상이 같다. `export.json`은 parse 뒤 같다. 원본 미디어",
     "| 두 결과의 (상대 경로 → bytes sha256) 사상이 **`export.json`을 뺀 모든 파일에서** 같다(S2-4). `export.json`은 parse 뒤 비교하고, G-P10이 자기 계약에 목록화할 비결정 키를 뺀다(HEAD에서는 뺄 키 0이라 parse 결과 전체가 같다). 원본 미디어"),
    # --- c: after b, deletion rows ------------------------------------------------------------------
    ("- **선행.** `cli.py` 사슬(G-P09b → G-P10 → G-P14b) 안의 자리는 root가 정한다. G-P09b 착수 전에 공개하거나 G-P09b에 병합한다.\n"
     "  - 단위 b와는 쓰기 겹침이 0이다. b 다음에 공개하면 b의 CE 41행이 c의 회귀가 된다.\n",
     "- **선행.** **b 다음**이다(S3-10, root 판정 order b → c). c의 회귀 근거인 b의 CE 41행은 b가 main에 있어야 성립한다. `cli.py` 사슬(G-P09b → G-P10 → G-P14b) 안의 자리는 root가 정한다. G-P09b 착수 전에 공개하거나 G-P09b에 병합한다(병합하면 G-P09b의 승인된 15파일 집합을 개정해야 한다).\n"
     "  - 단위 b와는 쓰기 겹침이 0이다.\n"),
    ("| C-C2 | `code` 키 규칙(GD-P03-10a A) | `code`를 갖는 명령은 기존 닫힌 함수로 계산한다. 집합 밖 예외는 `STORAGE_ERROR`다. 그 밖의 명령은 `code` 키가 없다. 새 code 값은 0이다 |",
     "| C-C2 | `code` 키 규칙(GD-P03-10a A) | `code`를 갖는 명령은 기존 닫힌 함수로 계산한다. 삭제 계열 2종(`list --delete-pending`, `delete --retry-only`)은 `_deletion_error_code`, finalize·recover·`list --unfinished`는 `_error_code`다. 집합 밖 예외는 두 함수 모두 `STORAGE_ERROR`다. 그 밖의 명령은 `code` 키가 없다. 새 code 값은 0이다. 세 payload 분기 모두 행이 있다(삭제 계열 2행 포함, S2-6) |"),
    # --- section 7 ---------------------------------------------------------------------------------
    ("RE-04·05의 `error == \"ValueError\"`(G-P10이 `_output_directory`를 옮기며 예외 형을 바꾸면 이름이 바뀐다). ② `export_target`의 파일 판정 재사용 여부는 G-P10이 정한다. 이 단위는 `_output_directory`를 바꾸지 않는다(OBS-P03-2) |",
     "RE-04·05의 `error == \"ValueError\"`와 RE-06의 `error == \"FileExistsError\"`(G-P10이 `_output_directory`를 옮기며 예외 형을 바꾸면 이름이 바뀐다), GS-P03c의 seam(b.1과 같은 주입 지점). RE 사상은 `export.json`을 빼고, `export.json`은 G-P10이 목록화한 비결정 키를 뺀 parse 비교다. ② G-P10의 11파일은 C00이 승인한 집합이다(`assignments.md:526` \"11파일\"). 그래서 \"G-P10이 GS-P03b 시험 적응을 자기 파일 집합에 넣는다\"는 G-P10 계약 개정이 필요하다(S3-7). ③ `export_target`의 파일 판정 재사용 여부는 G-P10이 정한다. 이 단위는 `_output_directory`를 바꾸지 않는다(OBS-P03-2) |"),
    ("진단 export의 완료 파일 이름·오류 이름은 G-P14b가 정한다. 이 단위의 `EXPORT_*` code와 섞지 않는다 |",
     "진단 export의 완료 파일 이름·오류 이름은 G-P14b가 정한다. 이 단위의 `EXPORT_*` code와 섞지 않는다. **순서(S3-8):** `export_target`은 GS-P03a 공개 뒤에만 존재하고, G-P14b는 G-P10 뒤다(`assignments.md:536`). GS-P03a가 먼저 공개되면 import 재사용이고, 아니면 primitive 소유를 다시 정한다 |"),
    ("| **G-P09a/G-P09b** | GS-P03c hunk는 G-P09b 착수 전 공개 또는 G-P09b 병합이다(root 결정). GD-P03-12 gate는 G-P09a 공개 뒤 구현 계약에서 고정한다 |",
     "| **G-P09a/G-P09b** | GS-P03c hunk는 G-P09b 착수 전 공개 또는 G-P09b 병합이다(root 결정). GD-P03-12 gate는 G-P09a 공개 뒤 구현 계약에서 고정한다 |\n"
     "| **G-P09b**(`cli.py`·`ui/main.py`, `g09:388`) | **GS-P03b는 G-P09b 착수 전에 공개한다**(S2-5). G-P09b가 `cli._export`를 reader 수명에 연결하면(`g09:356`) GS-P03b의 CE-EXPORT seam·RE 행·RE-02(`export_selected`)가 G-P09b의 회귀가 된다. G-P09b는 그 행들을 깨지 않거나, 깬다면 자기 계약에 적응을 넣는다 |"),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest() == R2_SHA, "run once, on the r2 copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:90], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
