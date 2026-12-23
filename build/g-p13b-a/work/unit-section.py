

# --- G-P13b-a: idle sealed copies and the recording volume (contract G-P13b r2 unit a) -------
# Rows G13B-A-01..19 (A-20/21 drive the tick in tests/ui/test_manual_model_ui.py). The
# expected boundaries are hand arithmetic: reserve = max(1 GiB, 10 % of the volume) and an
# idle copy is released below reserve - 256 MiB (case document section G-P13b-a).

GIB, MIB = 1024**3, 1024**2
SMALL, LARGE = 4 * GIB, 100 * GIB  # by hand: reserve 1 GiB (the floor) and 10 GiB (10 %)
SMALL_KEEP, SMALL_LOW = 805306368, 805306367  # 1 GiB - 256 MiB, and one byte below
LARGE_KEEP, LARGE_LOW = 10468982784, 10468982783  # 10 GiB - 256 MiB, and one byte below


class HookGuard(Guard):
    """A real guard whose first release runs the owner's hook while it is still held."""

    def __init__(self, inner: Guard, owner: Space) -> None:
        super().__init__(inner.release)
        self.owner = owner

    def release(self) -> None:
        hook, self.owner.before_release = self.owner.before_release, None
        if hook is not None:
            hook()
        super().release()


class Space(ArtifactIo):
    """Path-selective free space, listing faults, copy counting and one-shot hooks."""

    def __init__(self, total: int = SMALL, low: int = SMALL_LOW) -> None:
        self.total, self.low, self.high = total, low, 1024 * GIB
        self.low_at: set[Path] = set()
        self.everywhere = False
        self.fail_usage: set[Path] = set()
        self.fail_listdir: set[Path] = set()
        self.queried: list[Path] = []
        self.copies = 0
        self.on_usage: Any = None
        self.on_remove: Any = None
        self.before_release: Any = None

    def disk_usage(self, path: Path) -> Any:
        self.queried.append(Path(path))
        hook, self.on_usage = self.on_usage, None
        if hook is not None:
            hook()
        if Path(path) in self.fail_usage:
            raise OSError("synthetic: free space unknown")
        free = self.low if self.everywhere or Path(path) in self.low_at else self.high
        return SimpleNamespace(total=self.total, used=max(0, self.total - free), free=free)

    def listdir(self, path: Path) -> list[str]:
        if Path(path) in self.fail_listdir:
            raise OSError("synthetic: listing failed")
        return super().listdir(path)

    def open_new(self, path: Path) -> Any:
        self.copies += 1
        return super().open_new(path)

    def remove(self, path: Path) -> None:
        super().remove(path)
        hook, self.on_remove = self.on_remove, None
        if hook is not None:
            hook()

    def guard(self, path: Path, *, directory: bool) -> Any:
        return HookGuard(super().guard(path, directory=directory), self)


def bounded(action: Any) -> list[Any]:
    """``action`` on another thread, waited for at most 5 s: a lock held over a hook makes
    the row fail instead of hanging. Returns [result] or [exception]."""
    box: list[Any] = []

    def run() -> None:
        try:
            box.append(action())
        except Exception as error:  # the row inspects it
            box.append(error)

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(5)
    assert not worker.is_alive(), "the acquisition in the hook is blocked"
    return box


def owned(bundle: Any) -> dict[str, str]:
    return {p.name: sha(p.read_bytes()) for p in sorted(bundle.directory.iterdir())}


def users(evidence: Any) -> int:
    return _artifact_io._BUNDLES[evidence.record_id].users  # the lifetime rule itself


def idle_whisper(base: Path, name: str, io: ArtifactIo | None = None) -> tuple[Any, Any]:
    folder = write(base / name, FILES)
    evidence = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    bundle = acquire(evidence, parent=base, io=io)
    assert release(bundle) and bundle.sealed  # idle: no Job holds it
    return evidence, bundle


def closed(bundle: Any) -> bool:
    return bundle.state == "CLOSED" and not bundle.directory.exists()


@x("G13B-A-01")
def test_g13b_a_copy_in_use_survives_another_confirmation_of_its_folder(
    case_id: str, tmp_path: Path
) -> None:
    """MY8 branch A: replaced, but in use, so kept until its Job ends."""
    folder = write(tmp_path / "model", FILES)
    old = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    held = acquire(old, parent=tmp_path)
    before = owned(held)
    newer = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    replacement = acquire(newer, parent=tmp_path)
    assert replacement is not held and held.sealed and owned(held) == before
    assert release(held)
    release(acquire(newer, parent=tmp_path))  # the next acquisition retires the idle copy
    assert closed(held)
    release(replacement)
    assert release_idle() == 0


@x("G13B-A-02")
def test_g13b_a_copy_in_use_survives_a_new_run_generation(case_id: str, tmp_path: Path) -> None:
    """MY8 branch B: invalid, but in use; the trigger is another root (only that branch)."""
    registry = art.ConfirmationRegistry()
    old = confirm(registry, whisper_snapshot(write(tmp_path / "model", FILES)))
    held = acquire(old, parent=tmp_path)
    registry.new_generation()
    assert not old.valid()
    other = confirm(registry, whisper_snapshot(write(tmp_path / "other", FILES)))
    release(acquire(other, parent=tmp_path))
    assert held.sealed
    assert release(held)
    assert release_idle() == 0


@x("G13B-A-03")
def test_g13b_an_idle_copy_of_an_invalid_confirmation_is_closed(
    case_id: str, tmp_path: Path
) -> None:
    """MY1: invalid and idle; the trigger is another root, so `replaced` stays False."""
    registry = art.ConfirmationRegistry()
    old = confirm(registry, whisper_snapshot(write(tmp_path / "model", FILES)))
    held = acquire(old, parent=tmp_path)
    assert release(held)
    registry.new_generation()
    other = confirm(registry, whisper_snapshot(write(tmp_path / "other", FILES)))
    release(acquire(other, parent=tmp_path))
    assert closed(held) and cleanup_pending() == 0
    assert release_idle() == 0


@x("G13B-A-04")
def test_g13b_an_idle_copy_survives_a_confirmation_of_another_root(
    case_id: str, tmp_path: Path
) -> None:
    """Control: another place is not a replacement."""
    _, held = idle_whisper(tmp_path, "model")
    other = confirm(art.ConfirmationRegistry(), whisper_snapshot(write(tmp_path / "other", FILES)))
    release(acquire(other, parent=tmp_path))
    assert held.sealed
    assert release_idle() == 0


@x("G13B-A-05")
def test_g13b_an_idle_copy_with_a_foreign_name_is_retired_and_copied_anew(
    case_id: str, tmp_path: Path
) -> None:
    """G13R1-02 (a): the Job continues with a new copy; the foreign file is never deleted."""
    evidence, held = idle_whisper(tmp_path, "model")
    stray = held.directory / "stray.tmp"
    stray.write_bytes(b"not ours")
    space = Space()
    again = acquire(evidence, parent=tmp_path, io=space)
    try:
        assert again is not held and again.sealed and space.copies == 3
        _, handles, _ = whisper_files(again.description())
        for stream in handles:
            stream.close()
        assert held.state == "CLEANUP_PENDING" and stray.read_bytes() == b"not ours"
        assert sorted(p.name for p in held.directory.iterdir()) == ["stray.tmp"]
    finally:
        stray.unlink(missing_ok=True)
        release(again)
    assert release_idle() == 0


@x("G13B-A-06")
def test_g13b_an_idle_copy_with_its_own_names_is_reused(case_id: str, tmp_path: Path) -> None:
    """Control: an unchanged listing reuses the same sealed copy, no new copy."""
    evidence, held = idle_whisper(tmp_path, "model")
    space = Space()
    again = acquire(evidence, parent=tmp_path, io=space)
    assert again is held and space.copies == 0
    release(again)
    assert release_idle() == 0


@x("G13B-A-07")
def test_g13b_a_copy_in_use_with_a_foreign_name_refuses_the_next_job(
    case_id: str, tmp_path: Path
) -> None:
    """Decision (a): no copy while in use; retired on the next acquisition after release."""
    folder = write(tmp_path / "model", FILES)
    evidence = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    holder = acquire(evidence, parent=tmp_path)
    stray = holder.directory / "stray.tmp"
    stray.write_bytes(b"not ours")
    space = Space()
    again = None
    try:
        with pytest.raises(ProviderError) as raised:
            acquire(evidence, parent=tmp_path, io=space)
        assert raised.value.code == "MODEL_CHECKSUM_MISMATCH"
        assert getattr(raised.value, "detail", None) == "BUNDLE_CHANGED"
        assert space.copies == 0 and holder.sealed and users(evidence) == 1
        assert release(holder)
        again = acquire(evidence, parent=tmp_path, io=space)
        assert again is not holder and again.sealed and space.copies == 3
        assert holder.state == "CLEANUP_PENDING" and stray.read_bytes() == b"not ours"
    finally:
        stray.unlink(missing_ok=True)
        if again is not None:
            release(again)
    assert release_idle() == 0


@x("G13B-A-08")
def test_g13b_an_idle_diarization_copy_with_a_foreign_name_is_copied_anew(
    case_id: str, tmp_path: Path
) -> None:
    """Role: the diarization reuse path checks its listing the same way."""
    config = manifest(tmp_path / "diarization")
    files, _ = verified_bundle(config)
    evidence = confirm(art.ConfirmationRegistry(), diarization_of(config))
    held = acquire(evidence, data=files, parent=tmp_path)
    assert release(held)
    stray = held.directory / "stray.tmp"
    stray.write_bytes(b"not ours")
    space = Space()
    again = acquire(evidence, data=files, parent=tmp_path, io=space)
    try:
        assert again is not held and again.sealed and space.copies == 5  # 3 files + 2 licenses
        assert set(diarization_files(again.description())) == {
            "embedding.onnx",
            "manifest.json",
            "segmentation.onnx",
        }
        assert held.state == "CLEANUP_PENDING" and stray.read_bytes() == b"not ours"
    finally:
        stray.unlink(missing_ok=True)
        release(again)
    assert release_idle() == 0


@x("G13B-A-09")
def test_g13b_an_unreadable_listing_retires_the_idle_copy(case_id: str, tmp_path: Path) -> None:
    """`listdir` OSError counts as a changed listing."""
    evidence, held = idle_whisper(tmp_path, "model")
    space = Space()
    space.fail_listdir = {held.directory}
    again = acquire(evidence, parent=tmp_path, io=space)
    assert again is not held and again.sealed and space.copies == 3 and closed(held)
    release(again)
    assert release_idle() == 0


def release_on(tmp_path: Path, total: int, free: int) -> tuple[Any, Space]:
    space = Space(total, free)
    _, bundle = idle_whisper(tmp_path, "model", space)
    space.low_at = {bundle.directory}
    space.queried.clear()
    release_low_space()
    assert space.queried == [bundle.directory]  # D2: the copy's own folder is asked
    return bundle, space


@x("G13B-A-10")
def test_g13b_a_small_volume_at_the_margin_keeps_the_copy(case_id: str, tmp_path: Path) -> None:
    bundle, _ = release_on(tmp_path, SMALL, SMALL_KEEP)
    assert bundle.sealed
    assert release_idle() == 0


@x("G13B-A-11")
def test_g13b_a_small_volume_below_the_margin_releases_the_copy(
    case_id: str, tmp_path: Path
) -> None:
    bundle, _ = release_on(tmp_path, SMALL, SMALL_LOW)
    assert closed(bundle)
    assert release_idle() == 0


@x("G13B-A-12")
def test_g13b_a_large_volume_at_the_margin_keeps_the_copy(case_id: str, tmp_path: Path) -> None:
    bundle, _ = release_on(tmp_path, LARGE, LARGE_KEEP)
    assert bundle.sealed
    assert release_idle() == 0


@x("G13B-A-13")
def test_g13b_a_large_volume_below_the_margin_releases_the_copy(
    case_id: str, tmp_path: Path
) -> None:
    bundle, _ = release_on(tmp_path, LARGE, LARGE_LOW)
    assert closed(bundle)
    assert release_idle() == 0


@x("G13B-A-14")
def test_g13b_a_copy_in_use_is_kept_with_no_space_and_released_after(
    case_id: str, tmp_path: Path
) -> None:
    space = Space(SMALL, 0)
    folder = write(tmp_path / "model", FILES)
    evidence = confirm(art.ConfirmationRegistry(), whisper_snapshot(folder))
    holder = acquire(evidence, parent=tmp_path, io=space)
    space.low_at = {holder.directory}
    space.queried.clear()
    release_low_space()
    assert holder.sealed and users(evidence) == 1 and space.queried == []  # not even asked
    assert release(holder)
    release_low_space()
    assert closed(holder) and space.queried == [holder.directory]
    assert release_idle() == 0


@x("G13B-A-15")
def test_g13b_an_unknown_free_space_releases_the_idle_copy(case_id: str, tmp_path: Path) -> None:
    space = Space()
    _, bundle = idle_whisper(tmp_path, "model", space)
    space.fail_usage = {bundle.directory}
    release_low_space()  # no exception (it runs on the UI tick)
    assert closed(bundle)
    assert release_idle() == 0


@x("G13B-A-16")
def test_g13b_every_low_copy_of_a_volume_goes_in_one_pass(case_id: str, tmp_path: Path) -> None:
    """Decision (b): all queries first; the first close raising free space keeps nothing."""
    space = Space()
    _, first = idle_whisper(tmp_path, "model", space)
    config = manifest(tmp_path / "diarization")
    files, _ = verified_bundle(config)
    evidence = confirm(art.ConfirmationRegistry(), diarization_of(config))
    second = acquire(evidence, data=files, parent=tmp_path, io=space)
    assert release(second)
    space.low_at = {first.directory, second.directory}
    space.queried.clear()
    space.on_remove = space.low_at.clear  # the volume looks fine after the first deletion
    release_low_space()
    assert closed(first) and closed(second)
    assert sorted(space.queried) == sorted([first.directory, second.directory])
    assert release_idle() == 0


@x("G13B-A-17")
def test_g13b_a_job_taking_the_copy_during_the_query_keeps_it(
    case_id: str, tmp_path: Path
) -> None:
    """R1-02: the query is unlocked and the take-off re-checks users and identity."""
    space = Space()
    evidence, bundle = idle_whisper(tmp_path, "model", space)
    space.low_at = {bundle.directory}
    got: list[Any] = []
    space.on_usage = lambda: got.extend(bounded(lambda: acquire(evidence, parent=tmp_path)))
    release_low_space()  # armed after the preparing acquisition (O-5)
    assert got and got[0] is bundle and users(evidence) == 1 and bundle.sealed
    assert release(got[0])
    release_low_space()
    assert closed(bundle)
    assert release_idle() == 0


@x("G13B-A-18")
def test_g13b_a_job_arriving_after_the_take_off_never_gets_the_closing_copy(
    case_id: str, tmp_path: Path
) -> None:
    """R1-02 reverse order: the hook runs inside the first guard release, still held."""
    space = Space()
    evidence, bundle = idle_whisper(tmp_path, "model", space)
    space.everywhere = True
    got: list[Any] = []
    space.before_release = lambda: got.extend(
        bounded(lambda: acquire(evidence, parent=tmp_path, io=space))
    )
    release_low_space()
    assert got and isinstance(got[0], ProviderError) and got[0] is not bundle
    assert got[0].code == "RESOURCE_EXHAUSTED"
    assert getattr(got[0], "detail", None) == "DISK_RESERVE"
    assert closed(bundle)
    assert release_idle() == 0


@x("G13B-A-19")
def test_g13b_a_released_copy_is_not_copied_again_on_the_same_volume(
    case_id: str, tmp_path: Path
) -> None:
    """C-a7: after the release the copy reserve still refuses; no release/copy loop."""
    space = Space()
    evidence, bundle = idle_whisper(tmp_path, "model", space)
    space.low_at = {bundle.directory}
    release_low_space()
    assert closed(bundle)
    space.copies, space.everywhere = 0, True
    with pytest.raises(ProviderError) as raised:
        acquire(evidence, parent=tmp_path, io=space)
    assert raised.value.code == "RESOURCE_EXHAUSTED"
    assert getattr(raised.value, "detail", None) == "DISK_RESERVE" and space.copies == 0
    assert release_idle() == 0
