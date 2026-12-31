from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from storyrig.core.director_orchestrator import DirectorOrchestrator
from storyrig.core.director_planner import ModelBackedDirectorPlanner
from storyrig.core.director_provider import create_director_provider_from_env
from storyrig.core.production_specialists import (
    ProductionDirectorProvider,
    create_core_specialist_registry,
)
from storyrig.core.production_tasks import ProductionTaskGraphStore
from storyrig.core.specialist_dispatcher import (
    ProductionTaskDispatcher,
    SpecialistRegistry,
)


@dataclass(frozen=True, slots=True)
class ProductionRuntime:
    """Fully wired Director, durable task graph, provider and built-in capabilities."""

    director: DirectorOrchestrator
    planner: ModelBackedDirectorPlanner
    task_store: ProductionTaskGraphStore
    specialists: SpecialistRegistry


def create_production_runtime_from_env(
    *, database_path: str | Path | None = None
) -> ProductionRuntime:
    """Construct the prompt-to-production orchestration core from local configuration.

    The same configured model provider powers both high-level task planning and
    story drafting. Specialist execution remains constrained to typed, registered
    handlers and persists task/story/scene state in the configured SQLite database.
    """
    provider = create_director_provider_from_env()
    if provider is None:
        raise RuntimeError(
            "Configure STORYRIG_LLM_MODEL or the local StoryRig Director provider "
            "to enable prompt-to-production."
        )
    configured_database = database_path or os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    story_provider = cast(ProductionDirectorProvider, provider)
    specialists = create_core_specialist_registry(
        story_provider,
        database_path=configured_database,
    )
    contracts = {
        kind: {
            "input": capability.input_model.model_json_schema(),
            "output": capability.output_model.model_json_schema(),
        }
        for kind in specialists.kinds()
        if not kind.startswith("revision.")
        and (capability := specialists.get(kind)) is not None
    }
    planner = ModelBackedDirectorPlanner(
        story_provider,
        specialist_kinds=specialists.kinds(),
        specialist_contracts=contracts,
    )
    task_store = ProductionTaskGraphStore(configured_database)
    dispatcher = ProductionTaskDispatcher(task_store, specialists)
    director = DirectorOrchestrator(
        planner=planner,
        task_store=task_store,
        dispatcher=dispatcher,
    )
    return ProductionRuntime(
        director=director,
        planner=planner,
        task_store=task_store,
        specialists=specialists,
    )
