MOTIONS: dict[str, dict[str, str]] = {
    "idle": {"description": "Stand in place with subtle breathing."},
    "walk": {"description": "Walk horizontally with a looping leg cycle."},
    "run": {"description": "Run horizontally with a faster leg cycle."},
    "jump": {"description": "Rise and fall in a controlled jump arc."},
    "wave": {"description": "Raise one arm and wave."},
    "point": {"description": "Extend one arm toward a target."},
    "punch": {"description": "A short forward punch."},
    "kick": {"description": "A forward kick with balance recovery."},
    "talk": {"description": "Subtle head and hand movement while speaking."},
    "fall": {"description": "Lose balance and fall to the ground."},
}


def motion_catalog() -> list[dict[str, str]]:
    return [{"id": key, **value} for key, value in MOTIONS.items()]
