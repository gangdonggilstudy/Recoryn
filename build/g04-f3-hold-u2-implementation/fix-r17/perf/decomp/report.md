# R16 depth-4 trace 비용 분해(FIX-R17 perf 하위 에이전트 A, pA 전사)

**전사 경위.** pA 세션의 하위 에이전트가 2026-12-23에 계측을 마쳤다. 하네스가 하위 에이전트의 .md 작성을 막아, 최종 보고 원문을 pA가 옮겼다. pA는 이 폴더의 `r16.json`·`base.json`과 `cprofile-r16.txt` 존재, 그리고 아래 핵심 수치 몇 개를 직접 대조했다.
- **측정:** 이번 실행값
- **추정:** 측정값으로 계산한 값

## 결론

1. **R16이 BASE보다 느린 주원인은 연결 생성보다 identity check다.**
   - trace당 `_DatabaseIdentity.check`가 458회, 157.5 ms로 trace 시간의 40.8%다(측정).
   - 이 중 `_open` 안의 2회/연결분은 50.6 ms뿐이다.
   - 나머지 106.9 ms는 `loan._check`, `try_borrow`, 쓰기 coordinator(`request`, `try_acquire`)에서 나온다.
2. **R 연결 수명주기(identity 제외)는 trace당 63.4 ms(16.4%)다(측정).** 대부분은 새 연결의 첫 DB 접근이 실리는 `PRAGMA journal_mode`(42.5 ms)다.
3. **연결 재사용 추정.** `_open`의 identity 2회까지 사라지면 trace당 112 ms(29%)가 준다. 그래도 BASE의 약 1.9~2.1배이고, R16은 2.7배다.
4. **재사용 뒤에도 남는 몫.** identity(`_open` 밖) 106.9 ms와 check_path(identity 밖) 59.5 ms를 합해 166.5 ms(43%)다. SQL 문장 자체의 실행은 6.6 ms(1.7%)뿐이다.
5. **coverage branch 아래에서도 구조가 같다.** R16 0.541 s/trace 중 identity가 41.5%(호출당 490 µs), check_path가 17.3%다.

## trace당 wall(측정, 초, 61 trace = depth-4 `indexes[0::40]`, 두 tree 같은 ID, 모두 PASS)

| 실행 | BASE mean / median | R16 mean / median | R16/BASE(합계비, trace별 비 중앙값) |
| --- | --- | --- | --- |
| plain 1회 | 0.128 / 0.118 | 0.349 / 0.298 | 2.72, 2.50 |
| plain 2회 | 0.135 / 0.116 | 0.530 / 0.344 * | 3.92 *, 2.64 |
| full(계측) | 0.132 / 0.117 | 0.386 / 0.310 | 2.93, 2.68 |
| coverage plain | 0.179 / 0.144 | 0.439 / 0.357 | 2.45, 2.35 |
| coverage full | 0.165 / 0.136 | 0.541 / 0.474 | 3.28, 3.08 |

\* 2.99 s짜리 trace 하나가 섞였다(다른 세션 python 16~23개, CPU 약 46%). 이상치로 본다.

## 항목별 횟수와 포함 시간(측정, coverage 없음, full, trace당)

| 항목 | BASE 횟수 | BASE ms | R16 횟수 | R16 ms | R16 호출당 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sqlite3.connect` ro | 1.5 | 0.2 | 71.2 | 8.7 | 122 µs |
| `_DatabaseOwner._open` R | 0 | 0 | 71.2 | 109.2 | 1534 µs |
| `_configure` ro(5문장) | 0 | 0 | 71.2 | 47.2 | 663 µs |
| ↳ `PRAGMA journal_mode`(새 연결 첫 접근) | | | 71.2 | 42.5 | 597 µs |
| `Connection.close` ro | 1.5 | 0.1 | 71.2 | 3.8 | 54 µs |
| `_DatabaseIdentity.check` | 0 | 0 | 458.1 | 157.5 | 344 µs |
| `check_path`(identity 밖, 모든 모듈) | 309.6 | 45.7 | 398.2 | 59.5 | 149 µs |
| `Library._db` 속성(check_path 포함) | 147.0 | 19.9 | 158.6 | 23.0 | 145 µs |
| SQL 문장 전체 | 199.5 | | 578.0 | | |
| trace당 wall | | 132.0 | | 386.3 | |

**identity.check 호출자(R16, trace당 횟수/ms):**

| 호출자 | 횟수 | ms | 비고 |
|---|---:|---:|---|
| `_ConnectionLoan._check` | 162.6 | 54.6 | |
| `_open` | 146.7 | 52.2 | 연결당 2회 |
| `try_borrow` | 96.1 | 32.3 | R 71.2, M 16.8, W 8.1 |
| coordinator `request` | 26.4 | 9.5 | |
| coordinator `try_acquire` | 26.4 | 8.8 | |

**identity 1회 비용 구성(micro, 13 component 경로):** check_path 171 µs(lstat 1회 약 9.6 µs), `resolve(strict=True)` 176 µs, stat 24 µs.

**cProfile(R16 20 trace):** `nt.stat` 1.255 s(132,773회)과 `nt._getfinalpathname` 0.928 s가 profiled 시간의 35%다.

**micro 비교:** fresh ro 연결 1회(connect, 설정, 첫 접근, close)는 569 µs이고, pooled 재검증 2문장과 SELECT는 20.8 µs다.

## 한계

- **환경:** 로컬은 3.13.1, Windows 11, in-process coverage다. CI는 3.11, Server, pytest-cov이고 자식까지 추적한다. 3.11과 3.13은 pathlib 구현이 달라 check_path·resolve의 Python 부하가 다를 수 있다.
- **표본과 노이즈:** 61 trace이고 다른 세션과 기계를 공유했다(±10%).
- **경로 깊이:** identity와 check_path 비용은 경로 component 수에 비례한다. CI의 경로 깊이는 확인하지 않았다.
- **재사용 추정의 가정:** checkpoint의 P-POOL 서술을 가정했다. 실제 구현은 대출마다 `_configure` 전체(5문장)를 다시 한다.

## 산출물

- `tools/decomp.py`(plain/full/cprofile), `tools/summarize.py`
- 계측값
  - coverage 없음: `base.json`, `r16.json`, `base-plain*.json`, `r16-plain*.json`
  - coverage판: `base-cov*.json`, `r16-cov*.json`
- `cprofile-r16.txt`, `overlay-hashes.txt`

**재현:** `python -I -W error::ResourceWarning tools/decomp.py --tree <tree> --work <new dir> --out <json> --label <l> --mode plain|full|cprofile [--stride 40 --offset 0 --limit N --micro 300]`
