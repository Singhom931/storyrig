"""Curated, deterministic action performances built from StoryRig primitives."""

from __future__ import annotations

from storyrig.animation.clips import AnimationTrack, MotionKeyframe
from storyrig.animation.performances import ActionPerformance, PerformancePhase
from storyrig.animation.performances import PerformancePhaseKind as Phase


def _track(channel: str, points: list[tuple[float, float]]) -> AnimationTrack:
    return AnimationTrack(
        channel=channel,
        keyframes=[
            MotionKeyframe(time_seconds=time, value=value)
            for time, value in points
        ],
    )


def _phase(
    phase_id: str, kind: Phase, start: float, end: float, label: str
) -> PerformancePhase:
    return PerformancePhase(
        id=phase_id,
        kind=kind,
        start_seconds=start,
        end_seconds=end,
        label=label,
    )


def _performance(
    performance_id: str,
    name: str,
    duration: float,
    tracks: list[AnimationTrack],
    phases: list[PerformancePhase],
    *,
    loop: bool = False,
    tags: list[str] | None = None,
) -> ActionPerformance:
    return ActionPerformance(
        id=performance_id,
        name=name,
        duration_seconds=duration,
        tracks=tracks,
        phases=phases,
        loop=loop,
        tags=tags or [],
    )


def _build_library() -> dict[str, ActionPerformance]:
    """Build immutable-by-convention templates; callers receive deep copies."""
    return {
        "idle_breathing": _performance(
            "idle_breathing",
            "Relaxed idle breathing",
            2.4,
            [
                _track("root.y", [(0, 0), (0.6, -1.5), (1.2, 0), (1.8, 1.5), (2.4, 0)]),
                _track("joint.upper_arm_l", [(0, 0), (1.2, 1.5), (2.4, 0)]),
                _track("joint.upper_arm_r", [(0, 0), (1.2, -1.5), (2.4, 0)]),
            ],
            [_phase("settle", Phase.HOLD, 0, 2.4, "Breathe gently without shifting the feet")],
            loop=True,
            tags=["idle", "breathing", "loop"],
        ),
        "wave_right": _performance(
            "wave_right",
            "Friendly right-hand wave",
            1.8,
            [
                _track(
                    "joint.upper_arm_r",
                    [(0, 0), (0.25, -22), (0.55, -72), (1.35, -72), (1.8, 0)],
                ),
                _track(
                    "joint.forearm_r",
                    [
                        (0, 0), (0.25, -18), (0.55, -42), (0.8, -25),
                        (1.05, -48), (1.3, -25), (1.55, -40), (1.8, 0),
                    ],
                ),
                _track("joint.hand_r", [(0, 0), (0.55, 10), (1.35, 10), (1.8, 0)]),
            ],
            [
                _phase(
                    "anticipation", Phase.ANTICIPATION, 0, 0.25,
                    "Lift the shoulder before the gesture",
                ),
                _phase(
                    "execution", Phase.EXECUTION, 0.25, 1.35,
                    "Wave with two clear wrist beats",
                ),
                _phase("recovery", Phase.RECOVERY, 1.35, 1.8, "Return the arm to rest"),
            ],
            tags=["greeting", "gesture", "upper-body"],
        ),
        "nod_yes": _performance(
            "nod_yes",
            "Affirmative nod",
            0.9,
            [
                _track("joint.torso", [(0, 0), (0.18, 5), (0.42, -3), (0.65, 2), (0.9, 0)]),
                _track("joint.upper_arm_l", [(0, 0), (0.9, 0)]),
            ],
            [
                _phase(
                    "anticipation", Phase.ANTICIPATION, 0, 0.18,
                    "Prepare a small head and torso dip",
                ),
                _phase(
                    "execution", Phase.EXECUTION, 0.18, 0.65,
                    "Nod once with a soft overshoot",
                ),
                _phase("recovery", Phase.RECOVERY, 0.65, 0.9, "Settle back to neutral"),
            ],
            tags=["reaction", "affirmative", "head"],
        ),
        "shrug_question": _performance(
            "shrug_question",
            "Questioning shrug",
            1.5,
            [
                _track("joint.upper_arm_l", [(0, 0), (0.35, -28), (0.95, -28), (1.5, 0)]),
                _track("joint.upper_arm_r", [(0, 0), (0.35, 28), (0.95, 28), (1.5, 0)]),
                _track("joint.forearm_l", [(0, 0), (0.35, -22), (0.95, -22), (1.5, 0)]),
                _track("joint.forearm_r", [(0, 0), (0.35, 22), (0.95, 22), (1.5, 0)]),
                _track("joint.torso", [(0, 0), (0.35, -3), (0.95, -3), (1.5, 0)]),
            ],
            [
                _phase(
                    "anticipation", Phase.ANTICIPATION, 0, 0.35,
                    "Raise shoulders and open the arms",
                ),
                _phase("hold", Phase.HOLD, 0.35, 0.95, "Hold the questioning pose"),
                _phase("recovery", Phase.RECOVERY, 0.95, 1.5, "Relax the shoulders and arms"),
            ],
            tags=["emotion", "question", "upper-body"],
        ),
        "celebrate": _performance(
            "celebrate",
            "Joyful celebration",
            1.6,
            [
                _track(
                    "joint.upper_arm_l",
                    [(0, 0), (0.25, -75), (0.8, -82), (1.2, -78), (1.6, -5)],
                ),
                _track(
                    "joint.upper_arm_r",
                    [(0, 0), (0.25, 75), (0.8, 82), (1.2, 78), (1.6, 5)],
                ),
                _track("joint.forearm_l", [(0, 0), (0.25, -25), (0.8, -12), (1.6, 0)]),
                _track("joint.forearm_r", [(0, 0), (0.25, 25), (0.8, 12), (1.6, 0)]),
                _track("root.y", [(0, 0), (0.25, -8), (0.55, 0), (0.8, -5), (1.1, 0), (1.6, 0)]),
            ],
            [
                _phase("anticipation", Phase.ANTICIPATION, 0, 0.25, "Gather energy"),
                _phase(
                    "execution", Phase.EXECUTION, 0.25, 1.1,
                    "Throw both arms up with a light bounce",
                ),
                _phase("recovery", Phase.RECOVERY, 1.1, 1.6, "Settle into a relaxed stance"),
            ],
            tags=["emotion", "celebration", "full-body"],
        ),
        "point_right": _performance(
            "point_right",
            "Point to the right",
            1.2,
            [
                _track("joint.upper_arm_r", [(0, 0), (0.3, -48), (0.8, -48), (1.2, 0)]),
                _track("joint.forearm_r", [(0, 0), (0.3, -18), (0.8, -18), (1.2, 0)]),
                _track("joint.hand_r", [(0, 0), (0.3, -8), (0.8, -8), (1.2, 0)]),
                _track("joint.torso", [(0, 0), (0.3, -2), (0.8, -2), (1.2, 0)]),
            ],
            [
                _phase("anticipation", Phase.ANTICIPATION, 0, 0.3, "Turn and prepare the arm"),
                _phase("execution", Phase.EXECUTION, 0.3, 0.8, "Extend the arm toward the subject"),
                _phase("recovery", Phase.RECOVERY, 0.8, 1.2, "Return to neutral"),
            ],
            tags=["direction", "gesture", "upper-body"],
        ),
    }


_LIBRARY = _build_library()


def list_action_performances() -> list[dict[str, object]]:
    """Return compact metadata for the curated built-in performance library."""
    return [
        {
            "id": item.id,
            "name": item.name,
            "duration_seconds": item.duration_seconds,
            "loop": item.loop,
            "tags": list(item.tags),
        }
        for item in _LIBRARY.values()
    ]


def get_action_performance(performance_id: str) -> ActionPerformance:
    """Return an independent validated copy of a built-in performance."""
    try:
        return _LIBRARY[performance_id].model_copy(deep=True)
    except KeyError as exc:
        available = ", ".join(sorted(_LIBRARY))
        raise KeyError(
            f"Unknown action performance '{performance_id}'. Available: {available}"
        ) from exc


