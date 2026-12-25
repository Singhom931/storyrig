from math import pi, sin


def walk_cycle(time_seconds: float, *, cycles_per_second: float = 1.8) -> dict[str, float]:
    phase = time_seconds * cycles_per_second * 2 * pi
    stride = sin(phase)
    return {"left_leg": stride, "right_leg": -stride,
            "left_arm": -stride * 0.65, "right_arm": stride * 0.65,
            "body_bob": abs(sin(phase * 2)) * 0.06}


def jump_arc(progress: float, *, height: float = 1.0) -> float:
    if not 0 <= progress <= 1:
        raise ValueError("progress must be between 0 and 1")
    return 4 * height * progress * (1 - progress)
