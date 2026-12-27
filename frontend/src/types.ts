/** Stable API shapes used by the TypeScript Studio client. */
export type ApprovalStatus = "pending_approval" | "approved" | string;

export interface DirectorProject {
  story_id: string;
  brief: Record<string, unknown>;
  draft: Record<string, unknown>;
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
export interface SceneCompositionDocument {
  id: string;
  title: string;
  width: number;
  height: number;
  camera_mode?: "auto" | "manual";
  camera_x?: number;
  camera_y?: number;
  camera_zoom?: number;
  characters?: Record<string, unknown>[];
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

export interface ScenePreviewResult {
  scene_id: string;
  svg: string;
  camera_viewport: Record<string, unknown>;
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
