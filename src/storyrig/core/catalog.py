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
    "crouch": {"description": "Lower into a compact crouch and hold the pose."},
    "sit": {"description": "Sit down with bent knees and a relaxed upper body."},
    "shrug": {"description": "Raise both shoulders and hands in a questioning shrug."},
    "celebrate": {"description": "Throw both arms up in a joyful celebration."},
    "recoil": {"description": "Flinch backward from a sudden impact or surprise."},
    "reach": {"description": "Extend one arm forward to reach for an object."},
    "sneak": {"description": "Move cautiously with bent knees and guarded arms."},
}


def motion_catalog() -> list[dict[str, str]]:
    return [{"id": key, **value} for key, value in MOTIONS.items()]
