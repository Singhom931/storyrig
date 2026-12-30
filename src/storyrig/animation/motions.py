from __future__ import annotations

from math import pi, sin

from storyrig.animation.clips import (
    AnimationTrack,
    MotionClip,
    MotionKeyframe,
)

# Curves are expressed as offsets from the default rig pose. Times are normalized
# to [0, 1], so a story action can choose its own duration without changing shape.
_MOTION_CURVES: dict[str, dict[str, tuple[tuple[float, float], ...]]] = {
    "idle": {
        "root.y": ((0, 0), (0.5, -1.5), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.5, 1), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.5, -1), (1, 0)),
    },
    "walk": {
        "joint.thigh_l": ((0, 0), (0.25, 28), (0.5, 0), (0.75, -28), (1, 0)),
        "joint.thigh_r": ((0, 0), (0.25, -28), (0.5, 0), (0.75, 28), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.25, -18), (0.5, 0), (0.75, 18), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, 18), (0.5, 0), (0.75, -18), (1, 0)),
        "root.y": ((0, 0), (0.25, -3), (0.5, 0), (0.75, -3), (1, 0)),
    },
    "run": {
        "joint.thigh_l": ((0, 0), (0.25, 48), (0.5, 0), (0.75, -48), (1, 0)),
        "joint.thigh_r": ((0, 0), (0.25, -48), (0.5, 0), (0.75, 48), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.25, -32), (0.5, 0), (0.75, 32), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, 32), (0.5, 0), (0.75, -32), (1, 0)),
        "root.y": ((0, 0), (0.25, -6), (0.5, 0), (0.75, -6), (1, 0)),
    },
    "jump": {
        "root.y": ((0, 0), (0.35, -42), (0.65, -42), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.35, -65), (0.65, -65), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.35, 65), (0.65, 65), (1, 0)),
        "joint.thigh_l": ((0, 0), (0.35, -25), (0.65, -25), (1, 0)),
        "joint.thigh_r": ((0, 0), (0.35, 25), (0.65, 25), (1, 0)),
    },
    "wave": {
        "joint.upper_arm_r": ((0, 0), (0.2, -75), (0.8, -75), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.25, 35), (0.5, -35), (0.75, 35), (1, 0)),
    },
    "point": {
        "joint.upper_arm_r": ((0, 0), (0.25, -55), (0.8, -55), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.25, -20), (0.8, -20), (1, 0)),
    },
    "punch": {
        "joint.upper_arm_r": ((0, 0), (0.3, -85), (0.55, -85), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.3, 15), (0.55, 15), (1, 0)),
        "root.x": ((0, 0), (0.3, 8), (0.55, 8), (1, 0)),
    },
    "kick": {
        "joint.thigh_r": ((0, 0), (0.35, -75), (0.6, -75), (1, 0)),
        "joint.shin_r": ((0, 0), (0.35, 45), (0.6, 45), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.35, 25), (0.6, 25), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.35, -25), (0.6, -25), (1, 0)),
    },
    "talk": {
        "joint.upper_arm_l": ((0, 0), (0.4, -12), (0.7, 5), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.3, 10), (0.65, -8), (1, 0)),
        "joint.torso": ((0, 0), (0.35, 4), (0.7, -4), (1, 0)),
    },
    "fall": {
        "joint.torso": ((0, 0), (0.7, 65), (1, 90)),
        "joint.upper_arm_l": ((0, 0), (0.7, -35), (1, -50)),
        "joint.upper_arm_r": ((0, 0), (0.7, 35), (1, 50)),
        "root.y": ((0, 0), (0.7, 18), (1, 30)),
    },
    "crouch": {
        "root.y": ((0, 0), (0.45, 12), (1, 12)),
        "joint.torso": ((0, 0), (0.45, -8), (1, -8)),
        "joint.thigh_l": ((0, 0), (0.45, -48), (1, -48)),
        "joint.thigh_r": ((0, 0), (0.45, 48), (1, 48)),
        "joint.shin_l": ((0, 0), (0.45, 58), (1, 58)),
        "joint.shin_r": ((0, 0), (0.45, -58), (1, -58)),
    },
    "sit": {
        "root.y": ((0, 0), (0.55, 8), (1, 8)),
        "joint.torso": ((0, 0), (0.55, -5), (1, -5)),
        "joint.thigh_l": ((0, 0), (0.55, -82), (1, -82)),
        "joint.thigh_r": ((0, 0), (0.55, 82), (1, 82)),
        "joint.shin_l": ((0, 0), (0.55, 82), (1, 82)),
        "joint.shin_r": ((0, 0), (0.55, -82), (1, -82)),
        "joint.upper_arm_l": ((0, 0), (0.55, 8), (1, 8)),
        "joint.upper_arm_r": ((0, 0), (0.55, -8), (1, -8)),
    },
    "shrug": {
        "joint.upper_arm_l": ((0, 0), (0.25, 42), (0.75, 42), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, -42), (0.75, -42), (1, 0)),
        "joint.forearm_l": ((0, 0), (0.3, -30), (0.75, -30), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.3, 30), (0.75, 30), (1, 0)),
        "joint.torso": ((0, 0), (0.35, -3), (0.75, -3), (1, 0)),
    },
    "celebrate": {
        "joint.upper_arm_l": ((0, 0), (0.25, 78), (0.8, 78), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, -78), (0.8, -78), (1, 0)),
        "joint.forearm_l": ((0, 0), (0.3, -22), (0.8, -22), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.3, 22), (0.8, 22), (1, 0)),
        "root.y": ((0, 0), (0.25, -10), (0.5, -18), (0.75, -10), (1, 0)),
        "joint.torso": ((0, 0), (0.25, -5), (0.75, 5), (1, 0)),
    },
    "recoil": {
        "root.x": ((0, 0), (0.2, -14), (0.5, -9), (1, 0)),
        "root.y": ((0, 0), (0.2, -7), (0.5, 0), (1, 0)),
        "joint.torso": ((0, 0), (0.2, 18), (0.5, 8), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.2, 38), (0.5, 18), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.2, -38), (0.5, -18), (1, 0)),
    },
    "reach": {
        "joint.upper_arm_r": ((0, 0), (0.3, -62), (0.8, -62), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.3, -12), (0.8, -12), (1, 0)),
        "joint.torso": ((0, 0), (0.3, -4), (0.8, -4), (1, 0)),
    },
    "kneel": {
        "root.y": ((0, 0), (0.45, 10), (1, 10)),
        "joint.torso": ((0, 0), (0.45, -8), (1, -8)),
        "joint.thigh_l": ((0, 0), (0.45, -78), (1, -78)),
        "joint.thigh_r": ((0, 0), (0.45, 78), (1, 78)),
        "joint.shin_l": ((0, 0), (0.45, 92), (1, 92)),
        "joint.shin_r": ((0, 0), (0.45, -92), (1, -92)),
    },
    "clap": {
        "joint.upper_arm_l": ((0, 0), (0.25, -28), (0.5, -18), (0.75, -28), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, 28), (0.5, 18), (0.75, 28), (1, 0)),
        "joint.forearm_l": ((0, 0), (0.25, -82), (0.5, -68), (0.75, -82), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.25, 82), (0.5, 68), (0.75, 82), (1, 0)),
    },
    "hands_up": {
        "joint.upper_arm_l": ((0, 0), (0.3, 82), (0.8, 82), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.3, -82), (0.8, -82), (1, 0)),
        "joint.forearm_l": ((0, 0), (0.35, -18), (0.8, -18), (1, 0)),
        "joint.forearm_r": ((0, 0), (0.35, 18), (0.8, 18), (1, 0)),
        "root.y": ((0, 0), (0.3, -4), (0.8, -4), (1, 0)),
    },
    "bow": {
        "joint.torso": ((0, 0), (0.35, 28), (0.7, 28), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.35, 12), (0.7, 12), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.35, -12), (0.7, -12), (1, 0)),
    },
    "nod": {
        "joint.torso": ((0, 0), (0.25, -8), (0.5, 4), (0.75, -4), (1, 0)),
    },
    "look_around": {
        "joint.torso": ((0, 0), (0.25, -14), (0.5, 14), (0.75, -7), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.25, 6), (0.5, -6), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, -6), (0.5, 6), (1, 0)),
    },
    "sneak": {
        "joint.thigh_l": ((0, 0), (0.25, -18), (0.5, 0), (0.75, -18), (1, 0)),
        "joint.thigh_r": ((0, 0), (0.25, 18), (0.5, 0), (0.75, 18), (1, 0)),
        "joint.shin_l": ((0, 0), (0.25, 18), (0.5, 0), (0.75, 18), (1, 0)),
        "joint.shin_r": ((0, 0), (0.25, -18), (0.5, 0), (0.75, -18), (1, 0)),
        "joint.upper_arm_l": ((0, 0), (0.25, -22), (0.5, -12), (0.75, -22), (1, 0)),
        "joint.upper_arm_r": ((0, 0), (0.25, 22), (0.5, 12), (0.75, 22), (1, 0)),
        "root.y": ((0, 0), (0.25, 3), (0.5, 0), (0.75, 3), (1, 0)),
    },
}


def build_motion_clip(
    motion: str, *, duration_seconds: float = 1.0
) -> MotionClip:
    """Build a deterministic, rig-channel motion clip from a catalog motion name.

    Curves are normalized and scaled to the requested duration. Walk and run
    loop; all other actions settle at their final keyframe.
    """
    requested_motion = motion
    aliases = {
        "greet": "wave", "happy": "celebrate", "sad": "kneel",
        "angry": "recoil", "shocked": "recoil", "dizzy": "look_around",
        "lie_down": "fall", "get_up": "kneel", "backaway": "sneak",
        "cower": "crouch", "cry": "kneel", "gasp": "recoil",
        "stumble": "fall", "tripfall": "fall", "combat_block": "hands_up",
        "combat_hit": "recoil", "combat_push": "reach", "combat_shove": "reach",
        "combat_throw": "reach", "combat_dodge": "sneak", "stunt_jump": "jump",
        "tantrum": "celebrate", "dance": "celebrate", "meditate": "kneel",
        "funny": "celebrate",
    }
    motion = aliases.get(motion, motion)
    if motion not in _MOTION_CURVES:
        raise ValueError(f"Unknown motion '{motion}'")
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")

    tracks = [
        AnimationTrack(
            channel=channel,
            keyframes=[
                MotionKeyframe(
                    time_seconds=round(progress * duration_seconds, 6),
                    value=value,
                )
                for progress, value in curve
            ],
        )
        for channel, curve in _MOTION_CURVES[motion].items()
    ]
    return MotionClip(
        id=f"{requested_motion}_motion",
        duration_seconds=duration_seconds,
        tracks=tracks,
        loop=requested_motion in {"walk", "run", "idle", "sneak"},
    )


def walk_cycle(time_seconds: float, *, cycles_per_second: float = 1.8) -> dict[str, float]:
    phase = time_seconds * cycles_per_second * 2 * pi
    stride = sin(phase)
    return {
        "left_leg": stride,
        "right_leg": -stride,
        "left_arm": -stride * 0.65,
        "right_arm": stride * 0.65,
        "body_bob": abs(sin(phase * 2)) * 0.06,
    }


def jump_arc(progress: float, *, height: float = 1.0) -> float:
    if not 0 <= progress <= 1:
        raise ValueError("progress must be between 0 and 1")
    return 4 * height * progress * (1 - progress)
