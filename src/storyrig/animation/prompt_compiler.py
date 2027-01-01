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
    actions: list[CharAIActionKeyframe] = Field(min_length=1, max_length=40)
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
    ("sigh", ("sighs", "sigh")),
    ("gasp", ("gasps", "gasp")),
    ("nod", ("nods", "nod")),
    ("smile", ("smiles", "smile", "grins", "grin")),
    ("beckon", ("beckons", "beckon")),
    ("putdown", ("puts down", "put down", "sets down", "set down")),
    ("point", ("points", "point")),
    ("walk", ("walks", "walk", "strolls", "stroll", "approaches", "approach")),
    ("jump", ("jumps", "jump", "leaps", "leap", "hops", "hop")),
    ("wave", ("waves hello", "waves", "wave", "greets", "greet", "says hello")),
    ("clap", ("claps", "clap", "applauds", "applaud")),
    ("bow", ("bows", "bow", "curtsies", "curtsy")),
    ("celebrate", ("celebrates", "celebrate", "cheers", "cheer", "rejoices")),
    ("think", ("thinks", "think", "ponders", "ponder", "considers")),
    ("look", ("looks around", "look around", "searches", "search")),
    ("cry", ("cries", "cry", "weeps", "weep", "sobs", "sob")),
    ("fight", ("fights", "fight", "attacks", "attack")),
    ("block", ("blocks", "block", "deflects", "deflect")),
    ("punch", ("punches", "punch", "strikes", "strike")),
    ("dodge", ("dodges", "dodge", "evades", "evade")),
    ("reach", ("reaches", "reach", "offers a hand", "offer a hand")),
    ("pickup", ("picks up", "pick up", "grabs", "grab", "lifts", "lift")),
    ("push", ("pushes", "push", "shoves", "shove")),
    ("fall", ("falls", "fall", "trips", "trip", "collapses", "collapse")),
    ("stumble", ("stumbles", "stumble", "staggers", "stagger")),
    ("backaway", (
        "backs away", "back away", "walks away", "walk away",
        "runs away", "run away", "retreats", "retreat",
    )),
    ("sneak", ("sneaks", "sneak", "creeps", "creep", "tiptoes", "tiptoe")),
    ("slither", ("slithers", "slither")),
    ("fly", ("flies", "fly", "soars", "soar")),
    ("sit", ("sits down", "sits", "sit down", "sit", "takes a seat")),
    ("lie_down", ("lies down", "lie down", "lays down", "lay down")),
    ("get_up", ("gets up", "get up", "stands up", "stand up", "rises")),
    ("cower", ("cowers", "cower", "hides in fear")),
    ("meditate", ("meditates", "meditate")),
    ("stomp", ("stomps", "stomp")),
    ("shrug", ("shrugs", "shrug")),
    ("handshake", ("shakes hands", "shake hands", "handshakes", "handshake")),
    ("hug", ("hugs", "hug", "embraces", "embrace")),
    ("highfive", ("high-fives", "high five", "highfive")),
    ("salute", ("salutes", "salute")),
    ("tantrum", ("throws a tantrum", "has a tantrum", "tantrum")),
    ("throw", ("throws", "throw", "hurls", "hurl")),
    ("angry", ("angry", "furious", "enraged")),
    ("sad", ("sad", "sorrowful", "heartbroken")),
    ("happy", ("happy", "joyful", "cheerful")),
    ("shocked", ("shocked", "surprised", "astonished")),
    ("scared", ("scared", "afraid", "frightened", "terrified")),
    ("dizzy", ("dizzy", "disoriented")),
    ("tired", ("tired", "exhausted", "sleepy")),
    ("sleep", ("sleeps", "sleep", "rests", "rest")),
)

_HUMAN_ACTIONS = {
    "run": "run()", "walk": "walk()", "jump": "jump()", "wave": "hi()",
    "clap": "clap()", "bow": "bow()", "celebrate": "dance()",
    "think": "think()", "look": "lookaround()", "cry": "cry()",
    "fight": "swing(times=2, hands=1)", "block": "punchblock()", "punch": "swing(times=1, hands=1)",
    "dodge": "stepback(dist=1)", "reach": "offerhand()", "pickup": "pickup()",
    "push": "push()", "fall": "tripfall()", "stumble": "stumble()",
    "backaway": "backaway()", "sit": "sit(on=chair)", "lie_down": "liedown()",
    "get_up": "standup()", "cower": "cower()", "meditate": "meditate()",
    "stomp": "stomp()", "handshake": "handshake()", "hug": "hug()",
    "highfive": "highfive()", "salute": "salute()", "tantrum": "tantrum()",
    "throw": "throw()", "sleep": "liedown()", "shrug": "shrug()",
    "sneak": "sneak()", "sigh": "sigh()", "gasp": "gasp()",
    "nod": "nod()", "smile": "face(mood=happy)", "beckon": "beckon()",
    "putdown": "putdown()", "point": "point()",
}
_PUPPET_ACTIONS = {
    "run": "run()", "walk": "walk()", "jump": "jump()", "wave": "hi()",
    "clap": "clap()", "bow": "bow()", "celebrate": "dance()",
    "look": "look()", "handshake": "handshake()", "hug": "hug()",
    "slither": "slither()", "fly": "fly()",
}
_FACE_MOODS = {
    "angry": "angry",
    "sad": "sad",
    "happy": "happy",
    "scared": "scared",
    "tired": "tired",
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



def _beat_context(
    prompt: str, start: int, end: int, next_start: int | None
) -> str:
    """Keep style cues with their beat rather than leaking from nearby actions."""
    context_end = next_start if next_start is not None else min(len(prompt), end + 32)
    return prompt[start:context_end].casefold()


def _movement_call(
    semantic_action: str, context: str, *, form: Literal["skin", "puppet"]
) -> str:
    """Choose a bounded destination and optional pace from nearby plain language."""
    target_x = (
        480
        if re.search(r"\b(left|west|backward|backwards)\b", context)
        else 800
    )
    if form == "puppet":
        return f"trot(to={target_x})"
    slow = re.search(r"\b(slowly|carefully|cautiously|gently)\b", context)
    fast = re.search(r"\b(quickly|fast|rapidly|swiftly)\b", context)
    if slow:
        speed = 0.7
    elif fast:
        speed = 1.7 if semantic_action == "run" else 1.35
    else:
        speed = None
    if speed is None:
        return f"{semantic_action}(to={target_x})"
    return f"{semantic_action}(to={target_x}, speed={speed:g})"


def compile_prompt_animation(
    prompt: str,
    *,
    form: Literal["skin", "puppet"] = "skin",
    duration_seconds: float = 6.0,
) -> PromptAnimationCompilation:
    """Compile a prompt into a timed, species-safe sequence of CharAI actions.

    The compiler is deterministic and intentionally bounded: it composes
    existing CharAI actions into a custom performance, layers facial expression
    calls with body actions where supported, and rejects motions unavailable to
    the selected rig instead of silently substituting an unrelated idle pose.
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
            "jump, wave, clap, bow, sit, lie down, stumble, fight, or express an emotion."
        )
    if len(beats) > 20:
        raise ValueError("A prompt animation can contain at most 20 distinct action beats.")

    action_map = _HUMAN_ACTIONS if form == "skin" else _PUPPET_ACTIONS
    actions: list[CharAIActionKeyframe] = []
    interpretation: list[str] = []
    unsupported: list[str] = []
    for index, (beat_start, beat_end, semantic_action) in enumerate(beats):
        start = round(index * duration_seconds / max(len(beats), 1), 3)
        next_start = beats[index + 1][0] if index + 1 < len(beats) else None
        context = _beat_context(prompt, beat_start, beat_end, next_start)
        calls: list[str]
        if semantic_action in _FACE_MOODS:
            if form != "skin":
                unsupported.append(semantic_action)
                continue
            calls = [f"face(mood={_FACE_MOODS[semantic_action]})"]
        elif semantic_action == "dizzy":
            if form != "skin":
                unsupported.append(semantic_action)
                continue
            calls = ["wobble()", "face(mood=surprised)"]
        elif semantic_action == "shocked":
            if form != "skin":
                unsupported.append(semantic_action)
                continue
            calls = ["gasp()", "face(mood=surprised)"]
        elif semantic_action == "cower":
            if form != "skin":
                unsupported.append(semantic_action)
                continue
            calls = ["cower()", "face(mood=scared)"]
        elif semantic_action in {"walk", "run", "sneak"}:
            if semantic_action == "sneak" and form == "puppet":
                unsupported.append(semantic_action)
                continue
            calls = [_movement_call(semantic_action, context, form=form)]
        elif semantic_action == "sit":
            calls = ["sit(on=chair)"]
        elif semantic_action == "pickup":
            prop_match = re.search(
                r"\\b(?:pick(?:s)? up|grab(?:s)?|lift(?:s)?)\\s+(?:the|a|an)\\s+[a-z][a-z0-9_-]*",
                context,
            )
            if prop_match is None:
                unsupported.append(semantic_action)
                continue
            calls = ["pickup(prop=StoryProp0)"]
        elif semantic_action == "jump":
            if re.search(r"\b(high|higher|highly)\b", context):
                calls = ["jump(height=1.8)"]
            elif re.search(r"\b(low|lower)\b", context):
                calls = ["jump(height=0.6)"]
            else:
                calls = ["jump()"]
        elif semantic_action == "bow" and re.search(r"\b(deep|deeply)\b", context):
            calls = ["bow(deep=1.6)"]
        elif semantic_action == "wave" and re.search(r"\bboth hands\b", context):
            calls = ["wave(hand=both)"]
        elif semantic_action == "clap":
            count_match = re.search(r"\b(1[0-9]|20|[2-9])\s+times\b", context)
            calls = [f"clap(times={count_match.group(1)})" if count_match else "clap()"]
        elif semantic_action == "celebrate":
            count_match = re.search(
                r"\b(1[0-9]|20|[2-9])\s+times\b", context
            )
            if count_match:
                calls = [f"dance(times={count_match.group(1)})"]
            elif re.search(r"\b(twice|two times)\b", context):
                calls = ["dance(times=2)"]
            else:
                calls = ["dance()"]
        elif semantic_action in {"slither", "fly"} and form != "puppet":
            unsupported.append(semantic_action)
            continue
        elif semantic_action in action_map:
            calls = [action_map[semantic_action]]
        else:
            unsupported.append(semantic_action)
            continue

        for action_call in calls:
            actions.append(
                CharAIActionKeyframe(time_seconds=start, action=action_call)
            )
        interpretation.append(semantic_action.replace("_", " ").title())

    if unsupported:
        names = ", ".join(sorted(set(unsupported)))
        form_name = "animal/creature puppets" if form == "puppet" else "human skins"
        raise ValueError(
            f"The current CharAI {form_name} cannot perform: {names}. "
            "Choose a supported action for this character type."
        )
    if not actions:
        raise ValueError("The prompt did not produce a supported CharAI action sequence.")


    return PromptAnimationCompilation(
        prompt=prompt,
        duration_seconds=duration_seconds,
        form=form,
        actions=actions,
        interpretation=interpretation,
    )
