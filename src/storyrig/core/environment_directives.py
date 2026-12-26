from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Biome = Literal["forest", "desert", "coastal", "urban", "cavern", "snow", "grassland", "generic"]
TimeOfDay = Literal["dawn", "day", "dusk", "night"]
Weather = Literal["clear", "cloudy", "rain", "storm", "fog", "snow"]
Lighting = Literal["soft", "bright", "warm", "cool", "dramatic"]


class SceneEnvironmentDirective(BaseModel):
    """Validated, renderer-safe visual direction inferred from a scene's story text."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    biome: Biome = "generic"
    time_of_day: TimeOfDay = "day"
    weather: Weather = "clear"
    lighting: Lighting = "bright"
    visual_tags: list[str] = Field(default_factory=list, max_length=12)


_RULES: dict[str, tuple[tuple[str, ...], ...]] = {
    "biome": (
        ("forest", "woods", "woodland", "jungle", "grove", "trees"),
        ("desert", "dune", "dunes", "sand", "oasis"),
        ("coast", "coastal", "beach", "ocean", "sea", "shore", "island"),
        ("city", "urban", "street", "town", "village", "market"),
        ("cave", "cavern", "underground", "crypt", "dungeon"),
        ("snow", "snowy", "arctic", "glacier", "tundra", "ice"),
        ("meadow", "grassland", "prairie", "field", "plains"),
    ),
    "time_of_day": (
        ("dawn", "sunrise", "morning", "daybreak"),
        ("day", "daytime", "noon", "midday", "afternoon"),
        ("dusk", "sunset", "evening", "twilight"),
        ("night", "midnight", "moonlight", "moonlit", "stars", "starlight"),
    ),
    "weather": (
        ("clear", "sunny", "sunshine"),
        ("cloud", "cloudy", "overcast"),
        ("rain", "rainy", "drizzle", "shower"),
        ("storm", "stormy", "thunder", "lightning"),
        ("fog", "foggy", "mist", "misty"),
        ("snow", "snowfall", "blizzard", "snowstorm"),
    ),
}


def _words(scene: object) -> set[str]:
    text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose", "location_id")
    ).casefold().replace("_", " ").replace("-", " ")
    return set(re.findall(r"[a-z]+", text))


def _match(words: set[str], groups: tuple[tuple[str, ...], ...], default: str) -> str:
    for group in groups:
        if words.intersection(group):
            return group[0]
    return default


def infer_scene_environment(scene: object) -> SceneEnvironmentDirective:
    """Infer bounded visual direction; unknown or ambiguous text gets safe defaults."""
    words = _words(scene)
    biome = _match(words, _RULES["biome"], "generic")
    time_of_day = _match(words, _RULES["time_of_day"], "day")
    weather = _match(words, _RULES["weather"], "clear")

    if weather == "storm":
        lighting = "dramatic"
    elif time_of_day == "night" or biome == "cavern":
        lighting = "cool"
    elif time_of_day in {"dawn", "dusk"}:
        lighting = "warm"
    elif weather in {"fog", "cloudy"}:
        lighting = "soft"
    else:
        lighting = "bright"

    tags = [biome, time_of_day, weather, lighting]
    return SceneEnvironmentDirective(
        biome=biome,
        time_of_day=time_of_day,
        weather=weather,
        lighting=lighting,
        visual_tags=list(dict.fromkeys(tags)),
    )
