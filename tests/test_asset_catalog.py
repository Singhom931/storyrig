from __future__ import annotations

from storyrig.core.asset_catalog import AssetCatalog, AssetSourcingPolicies
from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset
from PIL import Image
from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.models import CharacterDefinition
from storyrig.core.prop_library import PropLibraryStore
from storyrig.core.props import PropDefinition
from storyrig.core.scene_library import SceneTemplateDefinition, SceneTemplateLibraryStore
from storyrig.render.scene_svg import ScenePreviewRequest


def test_catalog_indexes_existing_versioned_libraries_without_copying_payloads(tmp_path):
    database = tmp_path / "director.sqlite3"
    characters = CharacterLibraryStore(database)
    props = PropLibraryStore(database)
    scenes = SceneTemplateLibraryStore(database)

    characters.save(CharacterDefinition(id="hero", name="Hero", hair_style="curly"))
    props.save(PropDefinition(id="sword", name="Sword", material="metal"))
    scenes.save(SceneTemplateDefinition(
        id="castle", name="Castle", description="A moonlit castle courtyard",
        scene=ScenePreviewRequest(id="castle", title="Castle", width=1280, height=720),
    ))

    catalog = AssetCatalog(
        character_store=characters,
        prop_store=props,
        scene_store=scenes,
        image_root=str(tmp_path / "assets"),
    )

    entries = catalog.list()
    assert {entry.asset_id for entry in entries} == {
        "character:hero", "prop:sword", "scene:castle"
    }
    assert catalog.get("character:hero").payload_ref == "character:hero"
    assert catalog.get("prop:sword").version == 1
    assert catalog.get("scene:castle").description == "A moonlit castle courtyard"
    assert catalog.get("hero") is None


def test_catalog_search_and_kind_filters_are_deterministic(tmp_path):
    database = tmp_path / "director.sqlite3"
    characters = CharacterLibraryStore(database)
    props = PropLibraryStore(database)
    scenes = SceneTemplateLibraryStore(database)
    characters.save(CharacterDefinition(id="hero", name="Hero", hair_style="curly"))
    props.save(PropDefinition(id="sword", name="Iron Sword", material="metal"))

    catalog = AssetCatalog(
        character_store=characters,
        prop_store=props,
        scene_store=scenes,
        image_root=str(tmp_path / "assets"),
    )
    assert [entry.asset_id for entry in catalog.list(query="iron")] == ["prop:sword"]
    assert [entry.asset_id for entry in catalog.list(kinds={"character"})] == [
        "character:hero"
    ]
    assert catalog.list(tags={"metal"})[0].asset_id == "prop:sword"


def test_asset_sourcing_policies_are_independent_and_default_to_mixed():
    policies = AssetSourcingPolicies(
        scenes="saved_only",
        characters="mixed",
        props="generate_new",
        objects="saved_only",
    )
    assert policies.scenes == "saved_only"
    assert policies.characters == "mixed"
    assert policies.props == "generate_new"
    assert policies.objects == "saved_only"
    assert AssetSourcingPolicies().model_dump() == {
        "scenes": "mixed",
        "characters": "mixed",
        "props": "mixed",
        "objects": "mixed",
    }



def test_catalog_exposes_image_provenance_license_and_integrity_metadata(tmp_path):
    source = tmp_path / "forest.png"
    Image.new("RGB", (320, 160), "green").save(source)
    image_root = tmp_path / "images"
    record = import_image_asset(
        source,
        image_root,
        asset_id="forest",
        name="Forest Background",
        tags=["environment", "forest"],
        provenance=AssetProvenance(
            source_kind="user_upload",
            creator="test artist",
            source_reference="upload-42",
        ),
        license=AssetLicense(
            license_name="CC-BY-4.0",
            attribution="Test artist",
            source_url="https://example.test/forest",
        ),
    )
    database = tmp_path / "director.sqlite3"
    catalog = AssetCatalog(
        character_store=CharacterLibraryStore(database),
        prop_store=PropLibraryStore(database),
        scene_store=SceneTemplateLibraryStore(database),
        image_root=str(image_root),
    )

    entry = catalog.get("image:forest")

    assert entry is not None
    assert entry.provenance == record.provenance.model_dump(mode="json")
    assert entry.license == record.license.model_dump(mode="json")
    assert entry.sha256 == record.sha256
    assert entry.media_type == "image/png"
    assert (entry.width, entry.height, entry.size_bytes) == (
        320, 160, record.size_bytes
    )
