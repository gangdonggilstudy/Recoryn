"""FIX-R17 (pA): write mutants/r12-mutants.json from the current candidate sources.

usage: python -I make_r12_mutants.py
Every span must occur exactly once in its candidate file (asserted). Overwrites the spec.
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r17")
TARGET = "src/recoryn/storage/_library_db.py"
NL = "\n"

M = [
    ("MP1", "body 예외 반환도 retain 시도",
     "            if not errors and primary is None and self.reusable:" + NL,
     "            if not errors and self.reusable:" + NL, ["RP-B01"]),
    ("MP2", "재사용 때 _configure 생략",
     "            self._configure(connection, readonly=True)" + NL + "            legacy = self._slots[\"L\"]",
     "            legacy = self._slots[\"L\"]", ["RP-C01", "RP-D01"]),
    ("MP3", "대출 진입 identity 확인 생략",
     "        self.outside()" + NL + "        self.identity.check()" + NL
     + "        if lane not in (\"L\", \"M\", \"W\", \"R\"):" + NL,
     "        self.outside()" + NL + "        if lane not in (\"L\", \"M\", \"W\", \"R\"):" + NL,
     ["RP-D02", "RP-A01"]),
    ("MP4", "재사용 때 trace 재적용 생략",
     "            connection.set_trace_callback(self.trace_callback)" + NL + "            return connection" + NL
     + "        except BaseException as primary:" + NL + "            try:" + NL
     + "                connection.close()" + NL + "            except BaseException as secondary:" + NL
     + "                self.failed_readers.append(connection)",
     "            return connection" + NL + "        except BaseException as primary:" + NL + "            try:" + NL
     + "                connection.close()" + NL + "            except BaseException as secondary:" + NL
     + "                self.failed_readers.append(connection)",
     ["RP-C03"]),
    ("MP5", "close가 idle 연결을 닫지 않음",
     "            for connection in idle:" + NL + "                try:" + NL + "                    connection.close()" + NL,
     "            for connection in ():" + NL + "                try:" + NL + "                    connection.close()" + NL,
     ["RP-E01"]),
    ("MP6", "CLOSING 중 반환도 retain",
     "            if self.state != \"OPEN\" or len(self._idle_readers) >= self._READ_POOL_LIMIT:" + NL,
     "            if len(self._idle_readers) >= self._READ_POOL_LIMIT:" + NL, ["RP-B04"]),
    ("MP7", "idle 상한 없음",
     "            if self.state != \"OPEN\" or len(self._idle_readers) >= self._READ_POOL_LIMIT:" + NL,
     "            if self.state != \"OPEN\":" + NL, ["RP-A03"]),
    ("MP8", "retain의 트랜잭션 확인 생략(동치 예상: release가 먼저 rollback·오류 처리)",
     "        if connection.in_transaction:" + NL + "            return False" + NL
     + "        connection.set_authorizer(None)" + NL,
     "        connection.set_authorizer(None)" + NL, ["(동치)"]),
    ("MP9", "재사용 때 row_factory 재적용 생략",
     "            connection.row_factory = legacy.row_factory if legacy is not None else None" + NL,
     "", ["RP-C02"]),
    ("MP10", "재사용 준비 실패 때 닫지 않음",
     "        except BaseException as primary:" + NL + "            try:" + NL + "                connection.close()" + NL
     + "            except BaseException as secondary:" + NL + "                self.failed_readers.append(connection)" + NL
     + "                self.cleanup_errors.append(secondary)" + NL + "                _notes(primary, [secondary])" + NL
     + "            raise" + NL + NL + "    def _retain_reader",
     "        except BaseException as primary:" + NL + "            raise" + NL + NL + "    def _retain_reader",
     ["RP-D01", "RP-E03"]),
    ("MP11", "반환 때 authorizer 해제 생략",
     "        connection.set_authorizer(None)" + NL + "        connection.set_trace_callback(None)" + NL,
     "        connection.set_trace_callback(None)" + NL, ["RP-C04"]),
    ("MP12", "pool 미사용(상한 0)",
     "    _READ_POOL_LIMIT = 2" + NL, "    _READ_POOL_LIMIT = 0" + NL, ["RP-A01", "RP-N01"]),
    ("MP13", "try_borrow가 모든 새 loan에 덮음 표식을 세움(첫 사용 확인 생략)",
     "            self._local.current = loan" + NL + "            return loan" + NL,
     "            self._local.current = loan" + NL + "            loan.acquired_checked = True" + NL
     + "            return loan" + NL,
     ["RP-G02", "RP-G03"]),
    ("MP15", "identity check에서 check_path 생략",
     "        check_path(self.path)" + NL + "        stat = self.path.stat()" + NL,
     "        stat = self.path.stat()" + NL, ["RP-H01"]),
    ("MP16", "R 읽기 view가 덮음 표식을 세우지 않음(P-ACQ 제거, 성능 성질)",
     "                loan.acquired_checked = True" + NL
     + "                return self.materialize(loan._check(), sql, parameters)" + NL,
     "                return self.materialize(loan._check(), sql, parameters)" + NL, ["RP-G01", "RP-G02"]),
    ("MX14", "loan 묶음 view의 첫 문장도 덮음 표식 사용(SR17-05)",
     "                self.loan._note(sql)" + NL
     + "                return self.materialize(self.loan._check(), sql, parameters)" + NL,
     "                self.loan._note(sql)" + NL + "                self.loan.acquired_checked = True" + NL
     + "                return self.materialize(self.loan._check(), sql, parameters)" + NL,
     ["RP-G03"]),
    ("MS1", "reusable 표식과 무관하게 retain(SR17-02..04)",
     "            if not errors and primary is None and self.reusable:" + NL,
     "            if not errors and primary is None:" + NL, ["RP-B05", "RP-B06", "RP-C01", "RP-C05"]),
    ("MS2", "_raw()가 raw 노출을 표시하지 않음(SR17-02/03)",
     "        self.reusable = False" + NL + "        return self._check()" + NL,
     "        return self._check()" + NL, ["RP-B05", "RP-B06"]),
    ("MS3", "순수 읽기 아닌 문장도 표시하지 않음(SR17-04)",
     "        if not _plain_read(sql):" + NL + "            self.reusable = False" + NL,
     "        if not _plain_read(sql):" + NL + "            pass" + NL, ["RP-C01", "RP-C05"]),
    ("MS4", "close가 idle을 RW slot 뒤에 닫음(SR17-01)",
     "            for connection in idle:" + NL + "                try:" + NL + "                    connection.close()" + NL
     + "                except BaseException as error:" + NL + "                    errors.append(error)" + NL
     + "                    unclosed.append(connection)" + NL
     + "            for slot in self._slots.values():" + NL + "                with slot.mutex:" + NL
     + "                    if slot.connection is not None:" + NL + "                        try:" + NL
     + "                            slot.connection.close()" + NL + "                            slot.connection = None" + NL
     + "                            slot.native_debt = False" + NL
     + "                        except BaseException as error:" + NL + "                            errors.append(error)" + NL,
     "            for slot in self._slots.values():" + NL + "                with slot.mutex:" + NL
     + "                    if slot.connection is not None:" + NL + "                        try:" + NL
     + "                            slot.connection.close()" + NL + "                            slot.connection = None" + NL
     + "                            slot.native_debt = False" + NL
     + "                        except BaseException as error:" + NL + "                            errors.append(error)" + NL
     + "            for connection in idle:" + NL + "                try:" + NL + "                    connection.close()" + NL
     + "                except BaseException as error:" + NL + "                    errors.append(error)" + NL
     + "                    unclosed.append(connection)" + NL,
     ["RP-E04"]),
    ("MS5a", "ContentStore 읽기가 _raw() 대신 _check()(노출 미표시)",
     "                self._sql_local.connection = loan._raw()" + NL,
     "                self._sql_local.connection = loan._check()" + NL,
     ["RP-B06"], "src/recoryn/content/store.py"),
    ("MS5b", "JobStore 읽기가 _raw() 대신 _check()(노출 미표시)",
     "                self._sql_local.connection = loan._raw()" + NL,
     "                self._sql_local.connection = loan._check()" + NL,
     ["RP-B06"], "src/recoryn/jobs/__init__.py"),
]


def main() -> None:
    texts: dict[str, str] = {}
    out = []
    for entry in M:
        mid, desc, old, new, rows = entry[:5]
        target = entry[5] if len(entry) > 5 else TARGET
        if target not in texts:
            texts[target] = (STAGE / "candidate" / target).read_bytes().decode("utf8")
        assert texts[target].count(old) == 1, (mid, target, texts[target].count(old))
        out.append({"id": mid, "file": target, "desc": desc, "old": old, "new": new, "expect": rows})
    path = STAGE / "mutants" / "r12-mutants.json"
    path.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + NL).encode("utf8"))
    print(len(out), hashlib.sha256(path.read_bytes()).hexdigest()[:16],
          {t: hashlib.sha256(x.encode("utf8")).hexdigest()[:16] for t, x in texts.items()})


if __name__ == "__main__":
    main()
