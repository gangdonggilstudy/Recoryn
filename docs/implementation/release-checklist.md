# Windows 개발 후보 패키징 체크리스트

상태: **개발 후보 패키징의 현재 기준. 공식 릴리스·G3/G4 승인이 아니다.**

- **기준:** main `42e23f41`. `b14bf09a` 뒤로는 문서 2개와 시험 2개만 바뀌어 패키징 코드·빌드 입력·요구 파일은 같다.
- **패키징 코드:** `packaging/`, `scripts/build_release.py`, `scripts/build_ctranslate2_cpu.py`의 마지막 변경은 L-P08 `72b2212`다.
- **빌드 입력:** 그 뒤 빌드 입력(`src/` 등)은 62파일이 바뀌었다. 그래서 **현재 main으로 만든 frozen 빌드 기록은 없다.** 가장 최근의 정확 tree frozen 후보는 L-P08 `build/l08b-exact-1795358709`(tree `2c7d260b`)다.
- **정본 문서:** 라이선스 결정은 [라이선스 검토](license-review.md)(D1~D10), 단위별 결과는 [라이선스 결과](license-results.md)가 정본이다.
- **이력:** B23·BR42(2026-11-14, `30703fe`)의 기록은 §8에 남긴다. 본문(옛 :6-98)은 그대로이고, 옛 머리(:1-4의 제목, B23 상태 줄 "REVIEW_READY … root 통합 대기", 작성자 문단)는 이 머리로 바뀌었다.

## 1. 배포물 구성(L-P02~L-P08 반영)

| 결정 | 배포물에 하는 것 | 단위·근거 |
| --- | --- | --- |
| D1 | PyAV와 그 FFmpeg를 frozen 배포물에서 뺀다. STT 입력은 Recoryn이 검증된 WAV PCM을 16 kHz float32로 리샘플해 넘긴다. faster-whisper의 `import av`는 runtime hook stub이 받고, 실제로 쓰면 명시 오류를 낸다 | L-P02 `7a31a6e`(`packaging/rthook_no_av.py`, spec `excludes`) |
| D2 | Qt Virtual Keyboard와 Qml/Quick 계열, 미사용 Qt PDF·qpdf 플러그인을 뺀다 | L-P02 |
| D3·D10 | CUDA/cuDNN을 동봉하지 않는다. 사용자가 앱 안에서 동의하면 공식 CTranslate2 4.9.0 wheel과 NVIDIA cuBLAS wheel을 받는다. 둘 다 고정 URL·크기·SHA-256으로 검증하고, catalog의 11파일만 사용자 폴더(`%LOCALAPPDATA%\Recoryn\gpu-runtime`)에 푼다 | L-P07 `a6b7732`(`src/recoryn/models/gpu_runtime.py`) |
| D4 | 금지 목록 한 곳을 spec TOC 필터·재검사, 설치 verify, frozen 결과 검사가 함께 쓴다. 남은 PE는 import closure를 검사한다 | L-P02 |
| D5·D8 | 원문을 bytes 그대로 저장한다(URL·SHA-256 고정). native 대응표를 둔다. Qt 제3자 47행과 CTranslate2 정적 구성요소를 고지한다. corresponding source archive URL·SHA-256을 기록한다. CycloneDX `licenses`와 전면 NOTICE를 만든다 | L-P03 `cde8a70`, L-P05 `15e7090`(`packaging/notices/`) |
| D7 | Qt Multimedia의 미디어 백엔드 플러그인 2개와 FFmpeg DLL 5개를 뺀다. 근거 클립은 Recoryn이 정확한 frame부터 `QAudioSink`로 PCM을 직접 재생한다 | L-P04 `5e10bec`(`src/recoryn/ui/pcm_playback.py`) |
| D9 | CTranslate2는 v4.9.0 소스의 CPU 전용 자체 빌드(`4.9.0+recoryn.cpu1`)다. oneDNN을 정적으로 넣고 MKL·CUDA는 없으며 `vcomp140.dll`을 쓴다. 이 자체 빌드로는 GPU 가속이 안 된다. frozen 앱도 사용자가 앱 안에서 받은 GPU 런타임으로 GPU를 쓴다(D10). Intel CPU에서는 CPU int8 경로가 PyPI판의 MKL에서 oneDNN으로 바뀐다(남은 위험, §6) | L-P06 `83dfb8f`(`scripts/build_ctranslate2_cpu.py`, `packaging/ctranslate2-cpu.json`) |
| — | frozen 앱 안에서 GPU 활성화를 확인하는 진입점(`--release-gpu-smoke`)과, 그 보고를 따로 판정하는 `scripts/gpu_frozen_smoke.py`를 더했다. 진입점의 exit 0만으로는 판정이 아니다. 제품 동작은 바뀌지 않는다 | L-P08 `72b2212`(`packaging/release_smoke.py`, `packaging/recoryn_release.py`, `scripts/gpu_frozen_smoke.py`) |

- **weights:** 모델·VAD weights는 넣지 않는다. 알려진 모델·직렬화 suffix 거부(BR42-01)는 그대로다.
- **설치:** 사용자 범위 CLI(install·rollback·uninstall)이고 관리자 승격을 요청하지 않는다. Start 메뉴·바탕화면 shortcut, registry, 자동 업데이트는 구현하지 않는다(B23과 같음).

## 2. 빌더(`scripts/build_release.py`)

1. **입력 snapshot:** 코드·frozen entry·spec·빌드 스크립트·설정·requirements·LICENSE에 더해 `packaging/notices/**`와 `packaging/ctranslate2-cpu.json`을 복사하고 전후 SHA-256을 확인한다.
2. **환경 검사:** Windows, Python 3.13, 직접 pin 12개(§3)의 버전을 본다. CTranslate2는 버전에 더해 설치판 세 파일(`ctranslate2.dll`, `vcomp140.dll`, `_ext.cp313-win_amd64.pyd`)을 pin의 SHA-256과 대조한다. 다르면 `CTRANSLATE2_NOT_CPU_BUILD`로 거부한다.
3. **PyInstaller 실행:** 자식 프로세스의 PATH를 격리하고 `PIP_NO_INDEX=1`을 준다.
4. **결과 검사:** TOC 재검사(금지 파일), import closure, 번들의 CTranslate2 사본 재대조, native 귀속을 한다. 귀속되지 않은 native가 있으면 `NATIVE_LICENSE_UNMAPPED`로 거부한다.
5. **증거와 smoke 판정:** §4의 증거를 만든다. `--release-smoke`는 status와 관계없이 exit 0이고, 거부는 빌더의 smoke 판정이 한다.

## 3. 빌드 입력 pin(`scripts/build_release.py:240-256`)

| 패키지 | 버전 |
| --- | --- |
| pyinstaller | 6.22.3 |
| PySide6-Essentials / PySide6-Addons | 6.12.0 / 6.12.0 |
| faster-whisper | 1.2.1 |
| ctranslate2 | 4.9.0+recoryn.cpu1(자체 빌드. PyPI판은 거부) |
| onnxruntime | 1.32.0 |
| numpy | 2.3.5 |
| tokenizers | 0.23.3 |
| huggingface-hub | 2.4.0 |
| sherpa-onnx / sherpa-onnx-core | 2.0.1 / 2.0.1 |
| onnx | 1.23.2 |

- **빠진 pin:** PyAV(`av`)는 L-P02에서 빌더 pin에서 빠졌다.
- **개발 설치와의 차이:** 개발·소스 설치의 `local-ai` extra(`pyproject.toml:16-19`)에는 아직 `av==16.1.0`과 PyPI `ctranslate2==4.9.0`이 있다. 이것은 재배포가 아니다. CI의 optional-runtime 작업도 이 extra를 설치하므로, source smoke는 PyPI판 CTranslate2로 돈다.
- **CTranslate2 빌드 스크립트:** Python 3.13.1을 정확히 요구한다(`scripts/build_ctranslate2_cpu.py:43`). 빌드 의존 4개(pybind11, setuptools, wheel, packaging)는 `--require-hashes`로 받는다. 자체 빌드 wheel(`62149b88…`, [라이선스 결과](license-results.md) L-P06)을 빌드 venv에 넣는 절차 문서는 아직 없다.
- **전이 패키지 hash lock(R3):** 개발·CI 설치(`requirements-dev.txt`, `requirements-desktop.txt`)는 Windows x64 CPython 3.11·3.13 wheel의 sha256으로 잠갔고, README의 개발 설치와 CI는 `--require-hashes`로 설치한다. 다만 CI optional-runtime 작업의 extras 설치와 README의 데스크톱 설치(`-e '.[desktop]'`)는 hash 없이 설치한다. 릴리스 빌드 lock(`requirements-release.txt`, CPython 3.13)은 아직 frozen 빌드에 쓰이지 않았다(§6).

## 4. 산출물과 provenance 게이트

| 산출물 | 내용과 한계 |
| --- | --- |
| `inputs/build-inputs.json` | 복사한 입력 전체의 상대 경로·크기·SHA-256 |
| `analysis-toc.json` | GUI·CLI의 실제 PyInstaller 분석 결과. 절대 경로가 있어 내부 증거이고 배포하지 않는다 |
| `release-manifest.json` | 포함 파일 전수의 경로·크기·SHA-256. 변경·추가·누락 검출 기준이며 진위 서명은 아니다 |
| `sbom.cdx.json`, `licenses/`, `NOTICE.txt` | 실제 TOC에 관측된 package를 귀속한다. Qt 제3자 47행과 CTranslate2 정적 구성요소를 넣고, CycloneDX `licenses`를 채운다 |
| `native-origins.json` | 포함 EXE·DLL·PYD의 hash, TOC 출처, `license_status`(DECLARED / REDISTRIBUTABLE_PROPRIETARY / CONDITIONS_UNCONFIRMED / PATENT_REVIEW_REQUIRED / UNMAPPED, `packaging/release_evidence.py:64-70`). `unattributed_native_components`는 `REVIEW_REQUIRED`다 |
| `build-provenance.json` | Python·platform·PyInstaller·hooks 버전, 소스·입력·TOC hash, 아래 게이트 |
| `smoke.stdout.json`, `smoke.stderr.log`, `build.log` | smoke와 빌드 기록 |

| provenance 게이트(`packaging/release_evidence.py:594-619`) | 값 |
| --- | --- |
| `fixed_clean_commit` | `NOT_RUN` |
| `code_signing` | `NOT_RUN` |
| `clean_windows_vm` | `NOT_RUN` |
| `qt_corresponding_source_and_notices` | `TEXTS_INCLUDED_UPSTREAM_SOURCES_RECORDED_HOSTING_DECISION_REQUIRED` |
| `ffmpeg_build_flags_corresponding_source_and_notices` | `NOT_DISTRIBUTED_L01_D1_D7` |
| `transitive_native_license_review` | UNMAPPED가 있으면 `UNMAPPED_NATIVE_FILES`, 그렇지 않고 DECLARED 밖이 있으면 `MAPPED_WITH_OPEN_CONDITIONS`, 모두 DECLARED면 `MAPPED`. 규칙상 L-P06 후보(REDISTRIBUTABLE_PROPRIETARY 14)는 `MAPPED_WITH_OPEN_CONDITIONS`다 |
| `physical_hardware` | `NOT_RUN` |
| `intel_runtime_conditions`, `nvidia_runtime_conditions` | `NOT_DISTRIBUTED_L01_D9` |
| `microsoft_runtime_conditions` | `REVIEW_REQUIRED` |

## 5. 시험·검사와 빌드 명령

lint·format·타입 검사는 CI(`.github/workflows/core.yml`)와 같은 명령이다. pytest는 패키징 시험(`tests/release`)만 돈다. CI는 core 작업에서 전체 suite와 coverage를, optional-runtime 작업에서 계약·release·diarization 셋을 offscreen·HF offline 환경으로 돈다.

```powershell
python -m ruff check src tests scripts packaging
python -m ruff format --check src tests scripts packaging
$env:MYPYPATH = 'src'; python -m mypy src/recoryn scripts packaging
$env:QT_QPA_PLATFORM = 'offscreen'; $env:HF_HUB_OFFLINE = '1'; $env:HF_HUB_DISABLE_TELEMETRY = '1'
$t = Join-Path $env:TEMP ('recoryn-release-' + [guid]::NewGuid().ToString('N'))
python -m pytest tests/release -q -p no:cacheprovider --basetemp $t -W error::ResourceWarning
python packaging/entry_cli.py --release-smoke
```

- `tests/release`에는 L 단위가 더한 `test_smoke.py`(L-P04), `test_ct2_compare.py`(L-P06), `test_gpu_smoke.py`(L-P08)가 있다.

대형 빌드(빌드 venv의 CTranslate2가 pin과 바이트가 같은 CPU 빌드여야 한다):

```powershell
$candidate = Join-Path (Get-Location).Path ('build/release-' + [guid]::NewGuid().ToString('N'))
.venv/Scripts/python.exe scripts/build_release.py --output $candidate --smoke
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-install --destination '<사용자 범위 설치 위치>'
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-rollback --destination '<같은 설치 위치>'
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-uninstall --destination '<같은 설치 위치>'
# GPU 활성화 판정(L-P08): 판정기가 무작위 가중치 소형 모델을 만들고, 번들의 --release-gpu-smoke를
# 돌린 뒤 보고된 사실을 따로 판정한다. 번들 CLI의 exit 0만으로는 판정이 아니다.
python scripts/gpu_frozen_smoke.py --bundle "$candidate/dist/Recoryn" --runtime-root '<사용자가 받은 gpu-runtime>' --output '<새 결과 폴더>'
```

## 6. 남은 게이트

| R | 요구 | 지금 |
| --- | --- | --- |
| R1 | 최종 commit에서 frozen 빌드와 frozen smoke(CI는 source smoke만 한다) | L-P08 정확 tree까지 PASS. **현재 main 기준은 없다** |
| R2 | 파일 변경·서명 뒤 inventory 재생성과 smoke 재실행 | 절차는 그대로 유효하다. 서명이 없어 아직 해당 없음 |
| R3 | 전이 패키지 wheel hash lock | 개발·CI 요구 파일은 hash로 잠갔고 CI가 `--require-hashes`로 설치한다(optional-runtime 작업의 extras 설치는 hash 없음). 릴리스 빌드 lock(`requirements-release.txt`)은 아직 frozen 빌드에 쓰이지 않았다 |
| R4 | 깨끗한 commit에서 빌드 | L 후보는 정확 tree를 추출해 만들었다. 게이트 `fixed_clean_commit`은 `NOT_RUN` 그대로다 |
| R5 | native 직접 귀속 | UNMAPPED 0, CONDITIONS_UNCONFIRMED 0(L-P06 후보). 두 EXE의 attribution `REVIEW_REQUIRED`는 남는다 |
| R6 | 확장자를 바꾸거나 새 형식으로 위장한 weights의 공급망 검토 | 미실행. suffix 거부는 위장 bytes의 부재를 증명하지 않는다 |
| R7 | ONNX Runtime DLL 두 벌(`onnxruntime/capi`, `sherpa_onnx/lib`)의 동시 번들 | 같은 spawn 자식에서 import·버전·capability PASS(dev2 최종과 L 후보). 두 런타임으로 함께 추론하는 것은 NOT_RUN |
| R8 | 통제된 network observer로 native DLL·daemon 무송신 관측 | NOT_RUN. Python socket audit만 했다 |
| R9 | clean Windows VM에서 설치·갱신·rollback·제거 | NOT_RUN. TEMP 경로 설치·제거는 dev2 최종 후보만 했고, L 후보는 `verify`만 했다 |
| R10 | 코드 서명과 지원 Windows 버전(ADR08) | NOT_RUN, 사용자 결정 |
| R11 | license·corresponding source(G4) | Microsoft "licensed Visual Studio users" 조건, Qt·PySide6 source를 직접 호스팅할지, 법률 확인이 남았다 |

- **GPU·장치:** RTX 4070 Laptop에서 무작위 가중치 모델로 활성화와 생성(토큰)이 PASS했다. source 경로는 base급 모델(L-P07), frozen 경로는 판정기가 만든 소형 모델(L-P08)이다. 실제 Whisper 가중치의 GPU 전사, GUI의 동의·설치 조작, 다른 GPU·드라이버는 NOT_RUN이다.
- **CPU int8(L-P06):** Intel CPU에서는 CPU int8 경로가 PyPI판의 MKL에서 자체 빌드의 oneDNN으로 바뀐다. 무작위 가중치 base 모델에서 생성 토큰이 갈렸다. Intel CPU에서의 속도와 실제 Whisper 가중치·실제 음성의 전사 차이는 NOT_RUN이며 남은 위험이다([라이선스 결과](license-results.md) L-P06). AMD CPU에서는 PyPI판도 이미 oneDNN이다.
- **자동 시험 금지:** 실제 캡처, 모델·weights 다운로드, 유료 호출, 실계정 변경은 자동 시험하지 않는다. source smoke를 frozen 통과로 바꾸지 않는다.

## 7. 저장소에 기록된 최근 후보

| 후보 | tree·시험 | 결과 | 근거 |
| --- | --- | --- | --- |
| L-P06 `build/l06-final-1794743251` | tree `dd43aeea`(빌드 입력 149파일이 `e84123ba`와 같음), `e84123ba`에서 7590 PASS·line 93.62%/branch 87.16% | 1103파일·266.9 MB, native 105(DECLARED 91, RP 14, CU 0, UNMAPPED 0), SBOM 94, smoke PASS. `Recoryn.exe` `81c84346…`, `Recoryn-CLI.exe` `1375db5e…`, manifest `55bd4234…`, NOTICE `2762f169…`, SBOM `064e5e66…` | [라이선스 결과](license-results.md) L-P06 |
| L-P08 `build/l08b-exact-1795358709` | tree `2c7d260b` 7788 passed. 3판 tree `043de2aa` 7797 passed | smoke PASS(`PCM_SINK_PLAYED_MUTED_FROM_EXACT_FRAME`), GPU 판정 PASS(`f55fb870…`, 3판 `090a2d47…`) | [라이선스 결과](license-results.md) L-P08 |

- L-P08 후보의 EXE·manifest hash는 저장소 문서에 없다(로컬 후보 폴더에만 있음).

## 8. 이력: B23 제출과 BR42 수정(2026-11-14, `30703fe`)

아래는 B23 제출과 BR42 수정 당시의 기록이다. 버전·hash·수치·"남은 게이트"는 그 시점 값이다. 그 뒤 바뀐 것 가운데 특히 다음이 있다(전부가 아니다).

- AV 16.1.0 baseline: PyAV는 지금 배포물에 없다(§1 D1).
- CTranslate2: 4.9.0(PyPI판)에서 자체 빌드 `4.9.0+recoryn.cpu1`로 바뀌었다(§1 D9, §3).
- Qt·FFmpeg corresponding source: FFmpeg는 배포하지 않아 게이트가 `NOT_DISTRIBUTED_L01_D1_D7`이고, Qt는 원문 포함·upstream source 기록 뒤 호스팅 결정이 남았다(§4 게이트 표).
- 제출 snapshot의 파일 hash: 지금 bytes와 다르다(§8.0).

### 8.0 제출 snapshot hash 대조

| 파일 | 이력 표(=`30703fe` LF) | `42e23f41` LF | 마지막 변경 |
| --- | --- | --- | --- |
| packaging/release_manager.py | `3c6670d2…` | `d99c773ed31a0d16ab57fb7945500762a35a5763c079f4ad16e0b41e903ca52c` | L-P06 `83dfb8f` |
| packaging/release_evidence.py | `681458db…` | `b8be1ff46a39224adc3b5927979ef94ecdddfb6a432cfaec5c547c1897c549eb` | L-P06 `83dfb8f` |
| packaging/release_smoke.py | `df9a0375…` | `9d03100db00bd999583c636c14868d8c78eecf007945f7a62ba7416b76fb18b2` | L-P08 `72b2212` |
| packaging/recoryn.spec | `cd180796…` | `34c30330a3d926eed6ab6741b1122894d16bfc0338cf6ff14865709a1d6e699d` | L-P04 `5e10bec` |
| scripts/build_release.py | `b8b88e67…` | `51a74fe2196da790a58d9873030ea17a2056522292297b332948d85474fe897c` | L-P06 `83dfb8f` |


### 구현 경계

- `scripts/build_release.py`: 기존 경로를 덮어쓰지 않는 Windows 빌더. `build/`·`dist/` 아래 또는 별도 지정 경로에 고유 출력을 생성한다. 코드·frozen entry·spec·빌드 스크립트·설정·requirements·LICENSE를 복사하고 전후 SHA256을 확인한다. 입력 복사 중 수정은 실패하며 살아 있는 workspace를 reset하지 않는다.
- `packaging/entry_gui.py`, `entry_cli.py`: `freeze_support()`가 앱/Qt/CLI import보다 먼저 실행된다. 일반 import는 앱을 시작하지 않는다. GUI/CLI EXE는 동적 Qt를 포함하는 공유 onedir이며 UPX/onefile을 사용하지 않는다.
- 선택 로컬 AI baseline은 Faster-Whisper/AV/CTranslate2/ONNX Runtime/tokenizers다. 모델/VAD weights를 포함하지 않는다. 최초 data filter 뒤 hook이 추가한 weights도 EXE 생성 전에 거부한다. STT는 별도 사용자 설치 모델을 요구하고 제품 어댑터의 `vad_filter=False` 계약을 유지한다.
- `release_manager.py`: 기본 `%LOCALAPPDATA%\Programs\Recoryn`에 소유 marker·파일 잠금·version 디렉터리·원자 current pointer를 사용한다. 갱신은 복사/검증 후 활성화하고 실패하면 이전 pointer를 유지한다. 손상된 현재 앱에서도 검증된 이전 버전으로 rollback할 수 있다. DB downgrade/migration은 수행하지 않는다.
- 제거는 활성화를 해제하고 검증된 소유 파일만 삭제한다. 잠긴 파일은 `pending`으로 보존하고 외부 후보 CLI로 재시도한다. 변조·추가 파일이나 미디어가 섞인 버전은 전체를 보류한다. 재귀 강제 삭제, 다른 프로세스 종료, 기존 키/계정·원본·설정·모델 삭제는 하지 않는다.
- UNC·parent traversal·link/reparse·hardlink·ADS·예약명·중복 경로/JSON key·미지원 schema를 거부한다. 이는 같은 사용자 권한의 공격자가 경로를 동시에 교체하는 상황에 대한 OS sandbox 보장은 아니다.
- 설치는 지정 디렉터리의 CLI 방식이다. 반환 `launch` 경로로 GUI를 실행한다. Start 메뉴·바탕화면 shortcut, registry 등록, 자동 업데이트는 구현하지 않는다. 기본 설치 위치는 미디어의 기본 `%LOCALAPPDATA%\Recoryn`과 분리된다. 명시 destination은 사용자 선택 위치이며 관리자 승격을 요청하지 않는다.

### 빌드 입력과 증거

현재 개발 환경 baseline: Windows Python 3.13.1, PyInstaller 6.22.3, PySide6-Essentials/Addons 6.12.0, Faster-Whisper 1.2.1, AV 16.1.0, CTranslate2 4.9.0, ONNX Runtime 1.32.0, NumPy 2.3.5, tokenizers 0.23.3, huggingface-hub 2.4.0. root 추가 배정으로 **sherpa-onnx/core 2.0.1, ONNX 1.23.2**도 포함한다. 빌더는 Windows/Python3.13과 이 직접 pin을 요구한다. spec은 정확한 pin이 설치된 경우에만 선택 모듈·DLL/data·실제 dist-info metadata를 수집한다. source smoke는 실제 native import와 model_state=not_checked인 capability를 확인했지만 frozen 포함/import는 대형 빌드 후 별도 검증한다. 모든 전이 패키지의 wheel hash lock과 깨끗한 빌드 commit은 root의 후속 게이트다.

| 산출물 | 실제 관측과 한계 |
| --- | --- |
| `inputs/build-inputs.json` | 복사한 전체 입력의 상대 경로·크기·SHA256. 빌드는 이 snapshot에서 실행한다. |
| `analysis-toc.json` | GUI/CLI 실제 PyInstaller pure/binaries/datas 분석 결과. 절대 빌드 경로가 있으므로 내부 빌드 증거이며 배포물에 복사하지 않는다. |
| `release-manifest.json` | 실제 포함 파일 전수의 상대 경로·크기·SHA256. 변경/추가/누락 검출 기준이며 manifest 자체의 진위 서명이 아니다. |
| `sbom.cdx.json`, `licenses/`, `NOTICE.txt` | TOC에 관측된 실제 package input의 배포판 이름·버전·선언 license·source hash·수집 notice를 연결한다. 빌드 환경에 설치됐다는 이유로 모든 package를 runtime SBOM에 넣지 않는다. |
| `native-origins.json` | 실제 포함 EXE/DLL/PYD hash와 binary/data TOC 출처 hash를 연결한다. 직접 귀속 없는 파일은 `REVIEW_REQUIRED`. EXE 내 bootloader·codec/Qt 내부 전이 구성의 완전한 법률 SBOM을 보장하지 않는다. |
| `build-provenance.json` | Python/platform/패키저/hooks 버전, 소스·빌드 입력과 분석 TOC hash, 미실행/검토 대기 게이트. |

공식 자료 대조: [PyInstaller 6.22.3 multiprocessing/freeze_support](https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html#multi-processing), [spec/Analysis·EXE·COLLECT](https://pyinstaller.org/en/stable/spec-files.html), [Qt for Python 제3자 license](https://doc.qt.io/qtforpython-6/licenses.html). 설치된 PyInstaller multiprocessing runtime hook과 AV/ONNX Runtime 수집 hook도 읽었다. Qt/FFmpeg의 해당 바이너리 빌드 옵션·notice·corresponding source·교체 의무, 전이 native license 및 서명 결정은 **REVIEW_REQUIRED/NOT_RUN**이며 자동 수집으로 종결하지 않는다.

### 자체 시험과 root 실행 절차

온보딩 후 재부팅 복구 기준 회귀: B11 jobs/content/runner와 BR24 publication, BR11 native/audio/wasapi 및 초기 release 시험을 합쳐 **352 PASS / 0 FAIL**. 고유 TEMP basetemp, cache provider 비활성, ResourceWarning 오류 처리. 이 수치는 아래 새 packaging 시험과 중복되므로 합산하지 않는다.

패키징 새 자체 시험은 **41 PASS**이며 B11/BR24/BR11과 함께 최신 **371 PASS / 0 FAIL**(6.73초)다. Ruff check/format 및 `MYPYPATH=src`의 packaging/scripts mypy 7파일이 통과했다. 소유 디렉터리 설치·갱신·롤백·잠금·실패·반복 제거, 원본 canary 보존, inventory/hash/TOC/SBOM 귀속, concurrent source edit, spawn 선행 dispatch와 hook weights 거부를 synthetic fixture로 검사했다. 실제 AppData 설치/계정 변경은 하지 않았다.

소스 smoke는 별도 자식에서 실행한다. 실제 가중치 없이 spawn import와 production inference worker의 요청 없는 시작/종료를 확인하고, 0.1초 합성 mic 4410/system 4800 frame을 분리 저장·WAV export한다. 원본 hash 불변, 기본 Gateway의 DNS 전 거부, offscreen UI 종료 ACK를 검사하며 native device/capture/vault 접근 시 실패한다. Python socket audit guard를 사용하며 외부 native DLL/daemon 트래픽 전체를 관측한 무송신 인증은 아니다.

```powershell
$r11Temp = Join-Path $env:TEMP ('recoryn-r11-release-' + [guid]::NewGuid().ToString('N'))
.venv/Scripts/python.exe -m pytest tests/release -q -p no:cacheprovider --basetemp $r11Temp -W error::ResourceWarning
$env:MYPYPATH = (Resolve-Path src).Path
.venv/Scripts/python.exe -m mypy packaging scripts/build_release.py
.venv/Scripts/python.exe -m ruff check packaging scripts/build_release.py tests/release
.venv/Scripts/python.exe -m ruff format --check packaging scripts/build_release.py tests/release
$env:PYTHONPATH = ((Resolve-Path packaging).Path + ';' + (Resolve-Path src).Path)
.venv/Scripts/python.exe -c "import json; from release_smoke import run; print(json.dumps(run(),sort_keys=True))"
```

최종 대형 빌드는 root가 B21/B22 의존성·동적 import·공용 CI/CLI 정책을 통합하고 독립 리뷰어를 배정한 뒤 진행한다. worker가 공용 CI/pyproject/CLI/__main__을 수정하지 않는다. 제안 명령:

```powershell
$candidate = Join-Path (Get-Location).Path ('build/release-' + [guid]::NewGuid().ToString('N'))
.venv/Scripts/python.exe scripts/build_release.py --output $candidate --smoke
# 이후 개발 도구/Python/모델 없는 clean Windows VM에서 동일 artifact로 검사한다.
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-install --destination '<사용자 범위 설치 위치>'
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-rollback --destination '<같은 설치 위치>'
& "$candidate/dist/Recoryn/Recoryn-CLI.exe" --release-uninstall --destination '<같은 설치 위치>'
```

### 남은 게이트

최종 frozen 빌드·frozen smoke·clean VM 설치/제거·서명·license/corresponding source 검토, Windows 장치/장시간/절전, 실제 모델 품질·GPU·외부 서비스는 **NOT_RUN**이다. 실제 캡처·모델/weights 다운로드·유료 호출·실계정 변경을 자동 시험하지 않는다. 소스 smoke를 frozen artifact 통과로 바꾸지 않는다. 최종 artifact와 시험·증거 hash가 같아야 하며 파일 변경/서명 뒤에는 inventory를 재생성하고 smoke를 다시 실행해야 한다.

### 제출 snapshot

2026-11-14 R11 자체 제출. 마지막 test_evidence의 모듈 monkeypatch 타입 경로 정리 후 해당 4시험을 다시 실행해 PASS, runtime/script/test의 mypy **12파일 PASS**, Ruff check/format PASS였다. 동작은 앞선 371건과 같다. code freeze·helper/guard 통합 후 root가 대형 빌드를 수행하며 R13이 패키징을 독립 검토한다. 작성자가 최종 승인하지 않는다.

| 파일 | SHA256 |
| --- | --- |
| packaging/release_manager.py | 2e606b9487c16d8a10ec03aa792ea876024415f425f3298af10c91c0c97a131d |
| packaging/release_evidence.py | fe8a263f412f8070783fc23b19c8521fdc5e740a72282cdaf6e2e3b74283ce98 |
| packaging/release_smoke.py | 68a06e0154f228cdf865dcd7ec99ffb33e561329b5669b4a48f48f5d50ceeba1 |
| packaging/recoryn.spec | 35ff12c1613e8bfcaaaf0194592759cb4336eaa0f784fcc9d00a4c7da0b40458 |
| scripts/build_release.py | 08a1e88ffa3aaa3a0c471e88ed2255a043a5fef20f53f0239b1000d62b07bb27 |

### BR42-01/02 수정 및 선택 화자 런타임 추가

R13 독립 검토가 알려진 다른 모델 포맷 8반례와 UNC metadata 선조회 1반례를 제출했다. R00 배정 후 작성자가 수정했다. 원 발견·실패·최초 digest는 [BR42 리뷰](../reviews/product-release-review.md)에 보존하고 R13 재확인 전 독립 종결하지 않는다.

- BR42-01: `release_manager.WEIGHTS` 하나를 spec 사전 data 필터·Analysis hook 뒤 검사·설치 verify에서 공유한다. `.ort/.ckpt/.tflite/.pkl/.pickle/.joblib/.h5/.hdf5/.pb/.npy/.npz` 등 알려진 모델/직렬화 suffix를 거부하고 `.dll/.exe/.pyd` runtime은 허용한다. 확장자를 바꾸거나 새 형식으로 위장한 임의 bytes의 부재를 증명하지 않으며 실제 inventory 공급망 검토가 필요하다.
- BR42-02: TOC 및 distribution locate 경로는 UNC/device 문자열 검사와 lexical 정규화 → `safe` 검증 뒤에만 `resolve/is_file/stat/open`에 도달한다. distribution RECORD의 로컬 `../Scripts` 표현은 lexical 정규화로 처리하며 network probe를 먼저 하지 않는다. 원 반례에서 probe 0과 로컬 정상 SBOM을 확인했다.
- 원 BR42 반례+초기 release **68 PASS**. 후속 모델/직렬화 suffix 대문자 전수 차단과 native runtime 허용, 선택 package 수집을 보강했다. frozen에 필요한 metadata도 수집하여 capability가 단순 import 성공이나 모델 준비와 혼동되지 않게 한다.
- 선택 source smoke는 onnx1.23.2/sherpa2.0.1을 실제 import하고 core metadata2.0.1 및 capability를 검사한다. inference/weights 요청은 없다. native ORT DLL의 동시 번들 경로·버전 호환성은 실제 frozen smoke와 inventory에서 추가 확인한다.

후속 source smoke와 B22/BR41/BR42/release 결합 회귀·정적 검사 최종 결과는 root에 전달한다. 대형 EXE 빌드·frozen smoke·clean VM은 여전히 NOT_RUN이다. 위 이전 제출 digest는 변경 이력이고 root의 최종 artifact는 새 source digest에서 생성해야 한다.

최종 결합 **182 PASS / 0 FAIL / 0 SKIP / 7.49s**(B22 55, BR41 37, release 63, BR42 27; 중복 없는 이 실행의 구성)와 Ruff check/format·strict mypy 20파일 PASS를 확인했다. 추가 source smoke도 PASS이며 onnx1.23.2/sherpa2.0.1/core metadata2.0.1, cpu capability=True/model_state=not_checked, 합성 mic4410/system4800 frame·WAV 원본 불변·offscreen ACK를 확인했다. source import는 frozen 포함이나 모델 품질 증거가 아니다. R13에게 새 spec/수정 코드의 독립 재확인을 요청했다.

| 최종 제출 파일 | SHA256 |
| --- | --- |
| packaging/release_manager.py | 3c6670d2db494a80f7eacb0fdceba15c56ad355fc24ea0f4e7475cf78e61f6c3 |
| packaging/release_evidence.py | 681458db72811bd4050ca08f155cfc37b78aadfecda20c0b15c27a5dec2238f1 |
| packaging/release_smoke.py | df9a03754d306e33758236d1c055e8ad2239f4af1f803234ad7c9de4967f89e4 |
| packaging/recoryn.spec | cd1807963719bf2e51f4d4d54942f13d87b3dcce187f28fb1dfc5cc9c30a037c |
| scripts/build_release.py | b8b88e67b03cdf6885e0b219ac528f499ab92ba90be8680cc446a926a793812d |

R13의 [수정 후 독립 재확인](../reviews/product-release-review.md)에서 원 BR42 반례를 포함한 **90 PASS**, 2/2 RECHECKED와 위 수정 대상 digest 일치를 확인했다. 이 독립 코드 재확인은 최종 frozen artifact의 검증을 대신하지 않는다.
