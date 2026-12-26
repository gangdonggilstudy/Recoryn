"""GF-14: fixed guidance for a refused library root (no paths, no Qt; CLI and GUI share it)."""

from __future__ import annotations

STORAGE_ROOT_TEXT: dict[str, str] = {
    "STORAGE_ROOT_SYNC_FOLDER": (
        "이 라이브러리 위치는 동기화 폴더(OneDrive·Dropbox 등) 안이라 열지 않았습니다. "
        "이미 있는 녹음 파일은 그대로입니다. 옮기려면 먼저 동기화 앱에서 이 폴더의 파일이 모두 "
        "이 PC에 내려받아져 있는지(온라인 전용 파일이 없는지) 확인하고, Recoryn을 닫은 뒤 "
        "동기화되지 않는 로컬 폴더로 옮기세요. 지금은 앱 안에서 위치를 바꿀 수 없습니다. "
        "다른 위치로 열려면 명령줄에서 recoryn --root <폴더> gui 명령을 쓰세요. "
        "이 폴더를 동기화하지 않는데(로그아웃·연결 해제 뒤 남은 설정) 이 안내가 나오면, "
        "같은 명령으로 다른 위치를 쓰세요."
    ),
    "STORAGE_ROOT_NETWORK": (
        "네트워크 위치에는 녹음 라이브러리를 둘 수 없습니다. 이 PC의 로컬 디스크 폴더를 "
        "명령줄 recoryn --root <폴더> gui 명령으로 지정하세요."
    ),
    "STORAGE_ROOT_DRIVE_UNAVAILABLE": (
        "라이브러리 위치의 드라이브를 찾을 수 없습니다(없는 드라이브 문자이거나 빠진 저장 장치일 "
        "수 있습니다). 드라이브를 다시 연결하거나, 명령줄 recoryn --root <폴더> gui 명령으로 "
        "다른 위치를 지정하세요."
    ),
    "STORAGE_ROOT_LINK": (
        "링크나 특수 폴더 아래에는 녹음 라이브러리를 둘 수 없습니다. 일반 로컬 폴더를 "
        "명령줄 recoryn --root <폴더> gui 명령으로 지정하세요."
    ),
}


def storage_root_text(reason: str) -> str:
    """The fixed text of a closed reason (KeyError for an unknown one: never a free string)."""
    return STORAGE_ROOT_TEXT[reason]
