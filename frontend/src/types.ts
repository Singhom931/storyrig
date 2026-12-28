/** Stable API shapes used by the TypeScript Studio client. */
export interface SpriteRegion {
  source_width: number;
  source_height: number;
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface SpriteMapping {
  region?: SpriteRegion | null;
  pivot_x?: number;
  pivot_y?: number;
}

export interface SceneTemplateDefinition {
  id: string;
  name: string;
  description: string;
  scene: SceneCompositionDocument;
}

export interface StoredSceneTemplate {
  definition: SceneTemplateDefinition;
  version: number;
  updated_at: string;
}

export interface SceneTemplateLibraryList {
  count: number;
  templates: StoredSceneTemplate[];
}

export interface PropDefinition {
  id: string;
  name: string;
  width: number;
  height: number;
  color: string;
  material: "generic" | "metal" | "wood" | "glass" | "stone" | "cloth";
  asset_id?: string | null;
  sprite?: SpriteMapping | null;
}

export interface StoredProp {
  definition: PropDefinition;
  version: number;
  updated_at: string;
}

export interface PropLibraryList {
  count: number;
  props: StoredProp[];
}

export interface CharacterDefinition {
  id: string;
  name: string;
  [key: string]: unknown;
}

export interface StoredCharacter {
  definition: CharacterDefinition;
  version: number;
  updated_at: string;
}

export interface ImageAssetRecord {
  id: string;
  name: string;
  width: number;
  height: number;
  tags: string[];
  media_type: string;
  license: { license_name: string; attribution?: string };
}

export interface ImageAssetList {
  count: number;
  assets: ImageAssetRecord[];
}

export interface CharacterLibraryList {
  count: number;
  characters: StoredCharacter[];
}

export type ApprovalStatus = "pending_approval" | "approved" | string;

export interface DirectorProject {
  story_id: string;
  brief: Record<string, unknown>;
  draft: DirectorStoryDraft;
  status: ApprovalStatus;
  version: number;
  created_at: string;
  updated_at: string;
  approved_by: string | null;
  approved_at: string | null;
}

export interface ProjectList {
  count: number;
  limit: number;
  offset: number;
  projects: DirectorProject[];
}

/**
 * Scene composition payloads evolve with the renderer. Keep individual scene
 * documents opaque at this boundary; the editor will add narrower scene types
 * as its controls are introduced.
 */
export interface DirectorSceneSummary {
  scene_id: string;
  title: string;
  [key: string]: unknown;
}

export interface DirectorStoryDraft {
  scenes?: DirectorSceneSummary[];
  [key: string]: unknown;
}

export interface SceneCharacterComposition {
  definition: CharacterDefinition;
  position: { x: number; y: number; [key: string]: unknown };
  facing?: "left" | "right";
  mouth_open?: number;
  mouth_round?: number;
  mouth_width?: number;
  z_index: number;
  [key: string]: unknown;
}

export interface CharAISceneCharacterComposition {
  id: string;
  name?: string | null;
  form: "skin" | "puppet";
  base_character?: string | null;
  definition: Record<string, unknown>;
  x: number;
  action?: string | null;
}

export interface SceneCompositionDocument {
  id: string;
  title: string;
  width: number;
  height: number;
  camera_mode?: "auto" | "manual";
  camera_x?: number;
  camera_y?: number;
  camera_zoom?: number;
  characters?: SceneCharacterComposition[];
  charai_characters?: CharAISceneCharacterComposition[];
  environment_layers?: Record<string, unknown>[];
  loose_props?: Record<string, unknown>[];
  [key: string]: unknown;
}

export interface SceneCompositionSnapshot {
  version: number;
  scene_requests: Record<string, SceneCompositionDocument>;
  [key: string]: unknown;
}

export interface SceneCompositionUpdate {
  scene_requests: Record<string, SceneCompositionDocument>;
  expected_version: number;
  updated_by: string;
}

export interface CameraViewport {
  x: number;
  y: number;
  width: number;
  height: number;
  zoom: number;
}

export interface ScenePreviewResult {
  scene_id: string;
  svg: string;
  camera_viewport: CameraViewport;
}

export interface ProjectListOptions {
  limit?: number;
  offset?: number;
  status?: string;
  query?: string;
}

export interface AutoComposeSceneCompositionsRequest {
  expected_version: number;
  updated_by: string;
  overwrite_existing?: boolean;
}

export interface AutoComposeSceneCompositionsResult extends SceneCompositionSnapshot {
  generated_scene_ids: string[];
  preserved_scene_ids: string[];
  complete: boolean;
}
