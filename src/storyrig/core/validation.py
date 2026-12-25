from storyrig.core.catalog import MOTIONS
from storyrig.core.models import ScenePlan


def validate_scene(plan: ScenePlan) -> list[str]:
    errors: list[str] = []
    character_ids = [character.character_id for character in plan.characters]
    if len(character_ids) != len(set(character_ids)):
        errors.append("Character IDs must be unique within a scene.")
    known = set(character_ids)
    for index, action in enumerate(plan.actions):
        if action.actor_id not in known:
            errors.append(f"Action {index}: unknown actor '{action.actor_id}'.")
        if action.motion not in MOTIONS:
            errors.append(f"Action {index}: unknown motion '{action.motion}'.")
    return errors
