"""Pure, safe presentation of capture facts and AI admission failures."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from recoryn.jobs import JobRecord
from recoryn.jobs.failures import BLOCK_REASONS, CODE_GROUPS, NormalizedFailure

# UI-STATUS-WORDING (docs/testing/ui-status-wording-cases.md §1.3): say only what is
# assured and give one action; a failure text keeps its code at the end.
ACK_PENDING_STATUS = "종료 확인 대기 · 다시 시도해 확인 필요"
_FAILURE_TEXTS = {
    "WRITER_ACK_PENDING": (
        "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)"
    ),
    "CAPTURE_ACK_PENDING": (
        "장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_ACK_PENDING)"
    ),
}
RETRY_CODES = frozenset(_FAILURE_TEXTS)
# UI-STALE-WARNING (docs/testing/ui-stale-warning-cases.md §2.4): the two start failures keep
# their own texts; they stay outside RETRY_CODES, which is built from _FAILURE_TEXTS above.
_START_FAILURE_TEXTS = {
    "CAPTURE_START_FAILED_MEDIA_PRESERVED": (
        "녹음을 시작하지 못했습니다 · 그 전 원본은 보존됐으니 다시 시도하세요. "
        "(CAPTURE_START_FAILED_MEDIA_PRESERVED)"
    ),
    "CAPTURE_START_FAILED_ACK_PENDING": (
        "녹음을 시작하지 못했고 장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. "
        "(CAPTURE_START_FAILED_ACK_PENDING)"
    ),
}
PAUSE_RESOLVED = "앞의 일시정지는 다시 시도해 완료됐습니다."
STOP_RESOLVED = "앞의 정지는 다시 시도해 종료 확인을 마쳤습니다."
PAUSE_STOP_RESOLVED = "앞의 종료 확인은 정지로 마쳤습니다."
CLOSE_RESOLVED = "작업 확인이 끝났습니다 · 이제 닫을 수 있습니다."
# UI-STALE-WARNING W8 (§2.3): a later success settles a start failure; each text says only
# what that success assures, in the past tense.
START_RETRY_RESOLVED = (
    "앞의 녹음 시작 실패는 다시 시작해 해결됐습니다 · 그 전 원본은 보존돼 있습니다."
)
START_RETRY_ACK_RESOLVED = "앞의 녹음 시작 실패는 다시 시작해 해결됐고 장치 종료 확인도 끝났습니다."
START_FAILURE_STOP_RESOLVED = "앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다."
START_FAILURE_PAUSE_RESOLVED = "앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다."


def failure_text(code: str) -> str:
    """An operation failure (GS-P01c C-O1, C-O4b): a retry code says what is pending."""
    text = _FAILURE_TEXTS.get(code)
    if text is None:
        text = _START_FAILURE_TEXTS.get(code)
    return (
        text if text is not None else f"작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."
    )


@dataclass(frozen=True, slots=True)
class CaptureProgress:
    session_id: str | None = None
    run_generation: int = 0
    epochs: tuple[tuple[str, str], ...] = ()
    control_mode: str = "IDLE"
    all_sources_ready: bool = False
    current_accepted_frames: int = 0
    accepting: bool = False
    storage_failed: bool = False
    generation_match: bool = True
    failure: bool = False
    ack_pending: bool = False
    manifest_sync_pending: bool = False


def capture_status(facts: CaptureProgress) -> str:
    if facts.storage_failed:
        return "저장 오류 · 확정된 원본 보존 · 종료 확인 필요"
    if facts.ack_pending:
        return ACK_PENDING_STATUS
    if facts.failure:
        return "장치 오류 · 일부 원본 보존 · 상태 확인 필요"
    if facts.control_mode == "START_FAILED":
        return "시작 실패 · 기존 원본 보존 · 시작 조건을 확인하세요"
    if facts.control_mode == "PAUSED":
        return "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"
    if facts.control_mode == "STOPPING":
        return "정지 중 · 종료 확인 대기"
    if facts.control_mode in {"IDLE", "ENDED"}:
        if facts.control_mode == "ENDED" and facts.manifest_sync_pending:
            return "■ 원본 확정 · manifest 동기화 대기 · AI 처리는 별도"
        return "■ 원본 저장 완료 · AI 처리는 별도" if facts.control_mode == "ENDED" else "녹음 대기"
    valid_frames = type(facts.current_accepted_frames) is int and facts.current_accepted_frames > 0
    if (
        facts.generation_match
        and facts.control_mode == "ACTIVE"
        and facts.all_sources_ready
        and facts.accepting
        and valid_frames
    ):
        return "● REC · 녹음 중 · 로컬 저장"
    if valid_frames and facts.generation_match and not facts.all_sources_ready:
        return "시작 중 · 일부 오디오 수락 · 장치 준비 확인 중"
    return "시작 중 · 첫 오디오 블록 대기"


def track_health_lines(snapshot: dict[str, Any]) -> list[str]:
    """Observation only: accepted counters are never described as sealed media."""
    labels = {"OK": "정상", "DEGRADED": "주의", "UNAVAILABLE": "사용 불가", "STOPPED": "입력 중지"}
    lines = []
    if snapshot.get("memory_observation"):
        checkpoint = snapshot.get("persisted_checkpoint")
        lines.append(
            "메모리 관측 누계 · 마지막 영속 checkpoint: "
            + (str(checkpoint["checkpoint_seq"]) if checkpoint else "미상/미기록")
        )
        if checkpoint:
            lines.append(f"마지막 영속 앱 큐 유실 누계: {checkpoint['tracks']}")
    if snapshot.get("health_status") == "DEFERRED":
        lines.append("건강 판정 보류 · 마지막 영속 prefix 이후 미상 · 녹음 저장과 별개")
    for track, value in snapshot.get("track_health", snapshot.get("tracks", {})).items():
        count = value.get("dropped_frames")
        known = (
            str(count)
            if type(count) is int and count >= 0 and value.get("legacy_prefix_known") is not False
            else "미상"
        )
        lines.append(
            f"{track}: {labels.get(value.get('state'), '건강 미상')} · 확인된 앱 큐 유실 {known} frame · 수락 {value.get('accepted_frames', 0)} frame(저장 확정과 별개)"
        )
        device = value.get("device_lost_frames")
        if value.get("media_loss_unknown"):
            lines.append(f"{track}: 장치 유실 미상 · 확인된 하한과 구별합니다")
        elif type(device) is int and device >= 0:
            lines.append(f"{track}: 확인된 장치 유실 {device} frame · 앱 큐 유실과 별도")
        if "known_loss_frames" in value:
            union = value["known_loss_frames"]
            lines.append(
                f"{track}: 같은 좌표의 확인된 유실 union {union} frame"
                if union is not None
                else f"{track}: 전체 유실 미상 · 확인 하한 {value['known_lower_bound']} frame"
            )
        if value.get("reason") == "DEVICE_LOST":
            lines.append(
                f"{track}: 장치 유실 범위 미상 · 장치 확인 후 전체 일시정지/재개가 필요합니다"
            )
        elif value.get("media_loss_unknown"):
            lines.append(
                f"{track}: 장치 유실 또는 미관측 범위 미상 · 전체 유실 0으로 확정하지 않습니다"
            )
        if value.get("detail_complete") is False or value.get("count_complete") is False:
            lines.append(
                f"{track}: 상세 또는 마지막 영속 prefix 이후 미상 · 0으로 확정하지 않습니다"
            )
    if snapshot.get("has_unknown"):
        lines.append("장치 유실/UNKNOWN_TAIL 미상 구간 있음 · 앱 큐 유실과 합산하지 않습니다")
    if snapshot.get("detail_complete") is False:
        lines.append("상세 일부 미조회 · 전체 이력은 건강 상세에서 확인하세요")
    lines.extend(storage_backlog_lines(snapshot))
    lines.extend(writer_load_lines(snapshot))
    return lines


def storage_backlog_lines(snapshot: dict[str, Any]) -> list[str]:
    """DEF-G15-R3 H2: fixed literals with integers only (no track, device, path or id).

    A null level (unknown, or the storage already failed) writes no notice.
    """
    backlog = snapshot.get("storage_backlog")
    if not isinstance(backlog, dict):
        return []
    lines = []
    level, seconds = backlog.get("level"), backlog.get("waiting_audio_s")
    if level == 1:
        rounded = int(round(seconds)) if isinstance(seconds, int | float) else 0
        lines.append(
            f"저장 지연 · 봉인 대기 오디오 약 {rounded}초 · 계속되면 오디오가 유실될 수 있습니다"
        )
    elif level == 2:
        lines.append("저장 지연 · 오디오 큐 대기 중 · 곧 오디오가 유실될 수 있습니다")
    left = backlog.get("stop_retry_left_s")
    if type(left) is int:
        waiting = int(backlog.get("seal_waiting") or 0) + int(backlog.get("seal_in_flight") or 0)
        lines.append(f"정지 중 · 봉인 대기 {waiting}개 · 최대 {left}초 남음")
    return lines


def writer_load_lines(snapshot: dict[str, Any]) -> list[str]:
    """DEF-WRITER-THROUGHPUT N1: one fixed literal at level 1 (no track, device, path or id).

    A null level (unknown, or the storage already failed) writes no notice.
    """
    load = snapshot.get("writer_load")
    if isinstance(load, dict) and load.get("level") == 1:
        return ["저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다"]
    return []


@dataclass(frozen=True, slots=True)
class AIStatus:
    text: str
    reason: str | None = None
    action_id: str | None = None
    can_continue: bool = False


EXECUTION_POLICY_ACTION = "execution_policy"
# Device-policy refusals resolved in the execution policy control (G11 decision 6).
POLICY_ACTION_CODES = frozenset({"RESOURCE_POLICY_UNVERIFIED", "RESOURCE_GPU_UNSUPPORTED"})

_ACTIONS = {
    "CONSENT": ("동의/전송 정책 확인", "consent"),
    "AUTH": ("제공업체 키 설정 확인", "auth"),
    "CAPABILITY": ("모델·기능·언어·컨텍스트/사용 조건 확인", "model"),
    "RESOURCE": ("메모리·GPU·로컬 모델·종료 확인", "resource"),
    "BUDGET": ("예산·가격·시각·원장·미정산 확인", "budget"),
    "ABANDONED": ("이전 실행 종료·권한 재확인", "resource"),
}


def _action(reason: str, code: str) -> tuple[str, str] | None:
    if code == "TRANSCRIPTION_REQUIRES_FINALIZED_AUDIO":
        return "원본 확정 필요; 녹음 중이면 정지 후 세션 확정 화면을 확인하세요", "finalize"
    if code == "SUMMARY_REQUIRES_COMPLETE_TRANSCRIPT":
        return "완전한 전사 필요; 전사 화면에서 범위·완료 상태를 확인하세요", "transcription"
    if code in POLICY_ACTION_CODES:
        # G11 decision 6 / G11R-04: a device-policy refusal points at the execution
        # policy control (the same place the bridge sends it), never at model settings.
        return (
            "AI 실행 정책을 직접 확인하세요; 현재 정책에서는 시작하지 않으며 자동으로 바꾸지 않음",
            EXECUTION_POLICY_ACTION,
        )
    if reason == "RESOURCE" and code == "RESOURCE_GPU_UNAVAILABLE":
        return (
            "GPU 실행 조건을 확인하거나 장치 실행 정책을 직접 선택하세요",
            EXECUTION_POLICY_ACTION,
        )
    if reason == "BUDGET":
        if code in {
            "COST_PRICE_UNKNOWN",
            "COST_PRICE_EXPIRED",
            "COST_BOUND_UNVERIFIED",
            "COST_QUOTE_MISMATCH",
            "COST_QUOTE_EXPIRED",
        }:
            return "검증된 가격·요청 상한 근거 필요; cap 증액만으로 해결되지 않음", "price"
        if code == "COST_CLOCK_INVALID":
            return "시계 기준·비용 이력 확인; 기준 재설정은 별도 명시 확인 필요", "clock"
        if code in {
            "LEDGER_ROLLBACK_DETECTED",
            "COST_LEGACY_UNSCOPED",
            "COST_UNRESOLVED_EXPOSURE",
            "COST_CURRENCY_MISMATCH",
            "COST_PERIOD_CHANGED",
            "BUDGET_SCOPE_MISMATCH",
            "SETTLEMENT_CONFLICT",
            "RESERVATION_MAY_BE_SENT",
        }:
            return "원장·미정산·통화·기간 확인; 비용 이력을 자동 해제하지 않음", "cost_history"
    return _ACTIONS.get(reason)


def ai_status(
    job: JobRecord | None = None,
    *,
    preparation: NormalizedFailure | None = None,
    reader_active: bool | None = None,
    resource_acknowledged: bool = False,
) -> AIStatus:
    if preparation is not None:
        if preparation.outcome_known is not True or preparation.code == "REMOTE_OUTCOME_UNKNOWN":
            return AIStatus(
                "실행 준비 결과 미확인 · 자동 재전송/계속 없음 · 기존 원본·결과 보존",
                reason="REMOTE_UNKNOWN",
            )
        if preparation.code == "DELETION_HISTORY_UNAVAILABLE":
            return AIStatus(
                "실행 준비 차단·작업 미접수 · 삭제 이력 확인 불가 · 새 전송 없음; "
                "삭제 이력을 확인한 뒤 다시 요청하세요",
                action_id="deletion_history",
            )
        reason = CODE_GROUPS.get(preparation.code)
        action = _action(reason or "", preparation.code)
        return AIStatus(
            "실행 준비 차단·작업 미접수 · "
            + preparation.code
            + (" · " + action[0] if action else " · 입력·설정 확인"),
            reason if reason in BLOCK_REASONS else None,
            action[1] if action else None,
        )
    if job is None:
        return AIStatus("AI 대기 · 녹음 조작과 독립적으로 실행합니다.")
    code = job.error_code or ""
    if code not in CODE_GROUPS:
        code = "TASK_FAILED" if code else ""
    prefix = f"AI: {job.state.value}" + (f" · {code}" if code else "")
    if job.blocked_reason == "REMOTE_UNKNOWN":
        return AIStatus(
            prefix
            + " · 결과·비용 미확인, 자동 재전송 없음"
            + (" · 취소 요청됨" if job.cancel_requested else ""),
            "REMOTE_UNKNOWN",
        )
    action = _action(job.blocked_reason or "", code) if job.state.value == "BLOCKED" else None
    if action:
        can_continue = (
            not job.cancel_requested
            and job.attempt_count < 3
            and (
                code not in {"INFERENCE_ACK_PENDING", "DIARIZATION_ACK_PENDING"}
                or resource_acknowledged is True
            )
            and (
                reader_active is False
                or (reader_active is None and job.attempt_count == 0 and job.attempt_id is None)
            )
        )
        refusal = (
            " · 취소 요청됨"
            if job.cancel_requested
            else " · 시도 한도 소진; 명시 새 작업 필요"
            if job.attempt_count >= 3
            else " · 종료 ACK 확인 전 계속 불가"
            if not can_continue
            else ""
        )
        return AIStatus(
            prefix + " · " + action[0] + refusal, job.blocked_reason, action[1], can_continue
        )
    return AIStatus(prefix + " · 기존 원본·결과 보존")


def admission_status(code: str, *, failed: bool = False) -> AIStatus:
    """Admission observation is separate from a durable BLOCKED/error catalog."""
    if code == "DELETION_HISTORY_UNAVAILABLE":
        return AIStatus(
            "삭제 이력 확인 불가 · 새 전송 없음; "
            + (
                "현재 작업 종료 · 이력 확인 후 명시 새 작업으로 다시 요청하세요"
                if failed
                else "작업 입장 보류 · 이력 확인 후 같은 요청을 명시 접수하세요"
            ),
            action_id="deletion_history",
        )
    return AIStatus("작업 입장 상태를 확인하세요 · 기존 원본·결과 보존")
