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
export interface SceneCompositionSnapshot {
  version: number;
  scene_requests: Record<string, unknown>;
  [key: string]: unknown;
}

export interface SceneCompositionUpdate {
  scene_requests: Record<string, unknown>;
  expected_version: number;
  updated_by: string;
}

export interface ProjectListOptions {
  limit?: number;
  offset?: number;
  status?: string;
  query?: string;
}
