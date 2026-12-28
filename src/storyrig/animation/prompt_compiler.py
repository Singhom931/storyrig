from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from storyrig.render.charai_renderer import CharAIActionKeyframe


class PromptAnimationCompilation(BaseModel):
    """A safe, deterministic CharAI action sequence compiled from a natural-language prompt."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    prompt: str = Field(min_length=3, max_length=2000)
    duration_seconds: float = Field(gt=0, le=120)
    form: Literal["skin", "puppet"]
    actions: list[CharAIActionKeyframe] = Field(min_length=1, max_length=20)
    interpretation: list[str] = Field(min_length=1, max_length=20)

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Animation prompt cannot be blank.")
        return value.strip()


# Semantic verbs are deliberately mapped to the installed CharAI action library.
# The compiler never emits user-provided script fragments or executable code.
_ACTIONS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("run", ("runs", "run", "sprints", "sprinting", "rushes")),
    ("walk", ("walks", "walk", "strolls", "stroll", "approaches", "approach")),
    ("jump", ("jumps", "jump", "leaps", "leap", "hops", "hop")),
    ("wave", ("waves", "wave", "waves hello", "greets", "greet", "says hello")),
    ("clap", ("claps", "clap", "applauds", "applaud")),
    ("bow", ("bows", "bow", "curtsies", "curtsy")),
    ("celebrate", ("celebrates", "celebrate", "cheers", "cheer", "rejoices")),
    ("think", ("thinks", "think", "ponders", "ponder", "considers")),
    ("look", ("looks around", "look around", "searches", "search")),
    ("cry", ("cries", "cry", "weeps", "weep", "sobs", "sob")),
    ("fight", ("punches", "punch", "blocks", "block", "fights", "fight")),
    ("reach", ("reaches", "reach", "offers a hand", "offer a hand")),
    ("pickup", ("picks up", "pick up", "grabs", "grab", "lifts", "lift")),
    ("push", ("pushes", "push", "shoves", "shove")),
    ("fall", ("falls", "fall", "trips", "trip", "collapses", "collapse")),
    ("shrug", ("shrugs", "shrug")),
    ("sleep", ("sleeps", "sleep", "lies down", "lie down", "rests", "rest")),
)

_HUMAN_ACTIONS = {
    "run": "run()", "walk": "walk()", "jump": "jump()", "wave": "hi()",
    "clap": "clap()", "bow": "bow()", "celebrate": "dance()",
    "think": "think()", "look": "lookaround()", "cry": "cry()",
    "fight": "punchblock()", "reach": "offerhand()", "pickup": "pickup()",
    "push": "push()", "fall": "tripfall()", "shrug": "shrug()",
    "sleep": "liedown()",
}
_PUPPET_ACTIONS = {
    "run": "run()", "walk": "walk()", "jump": "jump()", "wave": "hi()",
    "clap": "clap()", "bow": "bow()", "celebrate": "dance()",
    "think": "stand()", "look": "stand()", "cry": "stand()",
    "fight": "stand()", "reach": "stand()", "pickup": "stand()",
    "push": "stand()", "fall": "jump()", "shrug": "stand()",
    "sleep": "stand()",
}


def _find_beats(prompt: str) -> list[tuple[int, int, str]]:
    text = prompt.lower()
    found: list[tuple[int, int, str]] = []
    for action, phrases in _ACTIONS:
        for phrase in phrases:
            pattern = re.compile(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])")
            for match in pattern.finditer(text):
                found.append((match.start(), match.end(), action))
    # Prefer the longest phrase at a given location, then preserve prompt order.
    found.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    beats: list[tuple[int, int, str]] = []
    for item in found:
        if beats and item[0] < beats[-1][1]:
            continue
        if not beats or item[2] != beats[-1][2]:
            beats.append(item)
    return beats


def compile_prompt_animation(
    prompt: str,
    *,
    form: Literal["skin", "puppet"] = "skin",
    duration_seconds: float = 6.0,
) -> PromptAnimationCompilation:
    """Compile a prompt into a timed, species-safe sequence of CharAI actions.

    This first compiler is deterministic and intentionally bounded: it composes
    existing CharAI actions into a custom performance. It does not claim to
    synthesize new skeletal poses that are absent from the CharAI engine.
    """
    if not 0 < duration_seconds <= 120:
        raise ValueError("Animation duration must be greater than zero and at most 120 seconds.")
    if not prompt or not prompt.strip():
        raise ValueError("Describe the animation you want to create.")
    if re.search(r"(?:process\.|globalThis|require\s*\(|eval\s*\(|;)", prompt):
        raise ValueError(
            "Describe the movement in plain language; code and script fragments "
            "are not accepted."
        )
    beats = _find_beats(prompt)
    if not beats:
        raise ValueError(
            "I could not identify a supported movement. Try actions such as walk, run, "
            "jump, wave, clap, bow, celebrate, think, look around, or fall."
        )
    if len(beats) > 20:
        raise ValueError("A prompt animation can contain at most 20 distinct action beats.")

    action_map = _HUMAN_ACTIONS if form == "skin" else _PUPPET_ACTIONS
    actions: list[CharAIActionKeyframe] = []
    interpretation: list[str] = []
    for index, (_, _, semantic_action) in enumerate(beats):
        start = round(index * duration_seconds / max(len(beats), 1), 3)
        if semantic_action in {"walk", "run"}:
            target_x = min(7680, max(0, 640 + 160))
            action = (
                f"trot(to={target_x:g})"
                if form == "puppet"
                else f"{semantic_action}(to={target_x:g})"
            )
        else:
            action = action_map[semantic_action]
        if actions and actions[-1].action == action:
            continue
        actions.append(CharAIActionKeyframe(time_seconds=start, action=action))
        interpretation.append(semantic_action.replace("_", " ").title())

    return PromptAnimationCompilation(
        prompt=prompt,
        duration_seconds=duration_seconds,
        form=form,
        actions=actions,
        interpretation=interpretation,
    )
