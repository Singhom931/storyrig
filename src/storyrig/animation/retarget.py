
from __future__ import annotations


from __future__ import annotations

"""Retarget reusable action performances onto a character's rig vocabulary."""

from typing import Literal

from pydantic import BaseModel, Field

from storyrig.animation.clips import AnimationTrack, MotionKeyframe
from storyrig.animation.performances import ActionPerformance
from storyrig.core.rig import CharacterRig


Facing = Literal["right", "left"]


class RetargetReport(BaseModel):
    """Validated performance copy plus explicit rig compatibility diagnostics."""

    performance: ActionPerformance
    rig_id: str
    facing: Facing
    mapped_channels: list[str] = Field(default_factory=list)
    unmapped_channels: list[str] = Field(default_factory=list)
    mirrored_channels: list[str] = Field(default_factory=list)


def _opposite_side(segment_id: str) -> str:
    if segment_id.endswith("_l"):
        return f"{segment_id[:-2]}_r"
    if segment_id.endswith("_r"):
        return f"{segment_id[:-2]}_l"
    return segment_id


def retarget_performance(
    performance: ActionPerformance,
    rig: CharacterRig,
    *,
    facing: Facing = "right",
    strict: bool = False,
) -> RetargetReport:
    """Create a rig-compatible performance copy without mutating the template.

    Right-facing retargeting preserves channel names and values. Left-facing
    retargeting swaps paired *_l/*_r rig segments and reverses angular values,
    which mirrors the authored pose in the character's local coordinate frame.
    Root translation remains in world coordinates and is never negated.

    Unknown joint channels are reported and retained by default for forward
    compatibility. Strict mode rejects a performance that references any
    segment absent from the target rig.
    """
    segment_ids = {segment.id for segment in rig.segments}
    tracks: list[AnimationTrack] = []
    mapped: list[str] = []
    unmapped: list[str] = []
    mirrored: list[str] = []

    for track in performance.tracks:
        if not track.channel.startswith("joint."):
            tracks.append(track.model_copy(deep=True))
            continue

        source_segment = track.channel.removeprefix("joint.")
        target_segment = (
            _opposite_side(source_segment) if facing == "left" else source_segment
        )
        target_channel = f"joint.{target_segment}"

        if target_segment not in segment_ids:
            unmapped.append(track.channel)
            tracks.append(track.model_copy(deep=True))
            continue

        should_mirror = facing == "left"
        values = [
            MotionKeyframe(
                time_seconds=frame.time_seconds,
                value=-frame.value if should_mirror else frame.value,
            )
            for frame in track.keyframes
        ]
        tracks.append(AnimationTrack(channel=target_channel, keyframes=values))
        mapped.append(f"{track.channel}->{target_channel}")
        if should_mirror:
            mirrored.append(target_channel)

    if strict and unmapped:
        raise ValueError(
            "Performance contains channels unsupported by target rig: "
            + ", ".join(sorted(unmapped))
        )

    payload = performance.model_dump()
    payload["tracks"] = [track.model_dump() for track in tracks]
    return RetargetReport(
        performance=ActionPerformance.model_validate(payload),
        rig_id=rig.id,
        facing=facing,
        mapped_channels=mapped,
        unmapped_channels=unmapped,
        mirrored_channels=mirrored,
    )
