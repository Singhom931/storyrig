from __future__ import annotations

# isort: skip_file

import re

from storyrig.render.scene_svg import EnvironmentShape


_LANDMARK_RULES = (
    ("market", ("market", "bazaar", "stall", "vendor", "marketplace")),
    ("workshop", ("workshop", "forge", "smithy", "blacksmith", "workbench")),
    ("library", ("library", "archive", "bookshelf", "bookshop", "study hall")),
    ("harbor", ("harbor", "harbour", "dock", "docks", "port", "fishing pier")),
    ("temple", ("temple", "shrine", "sanctuary", "monastery")),
)


def story_landmark_shapes(scene: object) -> list[EnvironmentShape]:
    """Return deterministic, editable set dressing for a clearly named story location.

    Landmarks are deliberately small environmental silhouettes rather than story props:
    they enrich the establishing view without inventing interactable objects or assets.
    """
    text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose", "location_id")
    ).casefold().replace("_", " ").replace("-", " ")
    words = set(re.findall(r"[a-z]+", text))
    landmark = next(
        (name for name, keywords in _LANDMARK_RULES if words.intersection(keywords)),
        None,
    )
    if landmark == "market":
        shapes = []
        for x, color in ((180, "#B85E4B"), (540, "#D5A34E"), (900, "#527C78")):
            shapes.extend([
                EnvironmentShape(kind="line", x=x, y=390, width=145, height=0,
                                 stroke="#76533C", stroke_width=8),
                EnvironmentShape(kind="polygon", points=[
                    {"x": x - 8, "y": 390}, {"x": x + 72, "y": 315},
                    {"x": x + 152, "y": 390}], fill=color),
                EnvironmentShape(kind="rect", x=x + 12, y=395, width=120,
                                 height=85, fill="#B98A65"),
            ])
        return shapes
    if landmark == "workshop":
        return [
            EnvironmentShape(kind="rect", x=160, y=430, width=300, height=24, fill="#76533C"),
            EnvironmentShape(kind="rect", x=185, y=454, width=18, height=135, fill="#65452F"),
            EnvironmentShape(kind="rect", x=420, y=454, width=18, height=135, fill="#65452F"),
            EnvironmentShape(kind="polygon", points=[
                {"x": 760, "y": 450}, {"x": 805, "y": 320},
                {"x": 850, "y": 450}], fill="#59636A"),
            EnvironmentShape(kind="circle", x=805, y=315, radius=22, fill="#D69A4B"),
        ]
    if landmark == "library":
        shapes = []
        for x in (170, 470, 770, 1070):
            shapes.extend([
                EnvironmentShape(kind="rect", x=x, y=220, width=150, height=300,
                                 fill="#76533C"),
                EnvironmentShape(kind="rect", x=x + 12, y=250, width=126,
                                 height=12, fill="#D1B17A"),
                EnvironmentShape(kind="rect", x=x + 12, y=340, width=126,
                                 height=12, fill="#D1B17A"),
                EnvironmentShape(kind="rect", x=x + 12, y=430, width=126,
                                 height=12, fill="#D1B17A"),
            ])
        return shapes
    if landmark == "harbor":
        return [
            EnvironmentShape(kind="polygon", points=[
                {"x": 170, "y": 500}, {"x": 530, "y": 500},
                {"x": 465, "y": 565}, {"x": 250, "y": 565}], fill="#76533C"),
            EnvironmentShape(kind="line", x=350, y=260, width=0, height=240,
                             stroke="#76533C", stroke_width=8),
            EnvironmentShape(kind="polygon", points=[
                {"x": 360, "y": 275}, {"x": 360, "y": 465},
                {"x": 500, "y": 465}], fill="#E8E1CB"),
            EnvironmentShape(kind="rect", x=760, y=455, width=95, height=75, fill="#A9794E"),
            EnvironmentShape(kind="rect", x=865, y=475, width=85, height=55, fill="#8E623F"),
        ]
    if landmark == "temple":
        return [
            EnvironmentShape(kind="polygon", points=[
                {"x": 250, "y": 280}, {"x": 640, "y": 135},
                {"x": 1030, "y": 280}], fill="#A99A7D"),
            *[
                EnvironmentShape(kind="rect", x=x, y=280, width=58, height=300,
                                 fill="#C8B99B", stroke="#81745F", stroke_width=3)
                for x in (320, 470, 620, 770, 920)
            ],
            EnvironmentShape(kind="rect", x=250, y=575, width=780, height=28,
                             fill="#81745F"),
        ]
    return []


def story_foreground_shapes(scene: object) -> list[EnvironmentShape]:
    """Return sparse foreground details that give story environments a near depth plane.

    Keep the center and lower-middle of the frame clear for actors; these shapes
    sit near the side edges and are intended to frame, not obscure, the action.
    """
    from storyrig.core.environment_directives import infer_scene_environment

    biome = infer_scene_environment(scene).biome
    if biome in {"forest", "grassland"}:
        shapes = []
        for x, lean in ((24, 1), (118, -1), (1120, 1), (1245, -1)):
            shapes.extend([
                EnvironmentShape(
                    kind="line", x=x + min(lean * 16, 0), y=547, width=16, height=78,
                    stroke="#34533A", stroke_width=7,
                ),
                EnvironmentShape(
                    kind="line", x=x + min(lean * 8, -lean * 12), y=571,
                    width=20, height=54,
                    stroke="#527C4C", stroke_width=5,
                ),
            ])
        return shapes
    if biome == "desert":
        return [
            EnvironmentShape(
                kind="ellipse", x=72, y=625, radius_x=58, radius_y=15,
                fill="#A9783F",
            ),
            EnvironmentShape(
                kind="ellipse", x=1190, y=628, radius_x=72, radius_y=18,
                fill="#A9783F",
            ),
        ]
    if biome == "coastal":
        return [
            EnvironmentShape(
                kind="line", x=0, y=593, width=190, height=12,
                stroke="#D8F0EE", stroke_width=5,
            ),
            EnvironmentShape(
                kind="line", x=1090, y=603, width=190, height=9,
                stroke="#D8F0EE", stroke_width=5,
            ),
        ]
    if biome == "urban":
        return [
            EnvironmentShape(
                kind="rect", x=0, y=610, width=150, height=10,
                fill="#48535D",
            ),
            EnvironmentShape(
                kind="rect", x=1130, y=610, width=150, height=10,
                fill="#48535D",
            ),
        ]
    return []
