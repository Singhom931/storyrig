# Automation API and live job events

StoryRig exposes its director, production workflow, dialogue synthesis, and render operations over the versioned HTTP API. Long-running operations return a job or workflow ID; clients can either poll the corresponding read endpoint or subscribe to its Server-Sent Events (SSE) endpoint.

This is a client-facing HTTP/SSE integration, not an outbound webhook service. StoryRig does not currently POST callbacks to third-party URLs or sign webhook deliveries.

## Reusable character library

Character definitions can be stored independently of a story and retrieved for reuse. The library shares the local SQLite database configured by `STORYRIG_DIRECTOR_DB`.

| Operation | Endpoint |
| --- | --- |
| Search or list saved characters | `GET /api/v1/library/characters?q=mara` |
| Save a new definition | `POST /api/v1/library/characters` |
| Read a definition | `GET /api/v1/library/characters/{character_id}` |
| Update a definition | `PUT /api/v1/library/characters/{character_id}` |
| Delete a definition | `DELETE /api/v1/library/characters/{character_id}` |

Updates and deletes require the current `expected_version`; stale requests return `409 Conflict`. Deletion removes the library entry and does not rewrite existing story documents. Story and Studio selection UI for these saved definitions is still under development.

## Production workflows

Start preparation for an existing pending director project:

```http
POST /api/v1/director/projects/{story_id}/production-workflows
Content-Type: application/json

{
  "generate_missing_backgrounds": false,
  "generate_missing_dialogue": false
}
```

The request returns `202 Accepted` with the workflow snapshot, including its `id`, `status`, `progress`, and `stages`. Preparation stops at `awaiting_approval`; a person must approve the story in Studio before the workflow can submit its final production render.

| Operation | Endpoint |
| --- | --- |
| List recent workflows | `GET /api/v1/director/projects/{story_id}/production-workflows` |
| Read workflow state | `GET /api/v1/director/projects/{story_id}/production-workflows/{workflow_id}` |
| Stream workflow updates | `GET /api/v1/director/projects/{story_id}/production-workflows/{workflow_id}/events` |
| Retry a failed workflow | `POST /api/v1/director/projects/{story_id}/production-workflows/{workflow_id}/retry` |

The workflow event stream accepts `max_seconds` from 1 to 300 (default 300). It emits `workflow` events when the persisted `updated_at` value changes and sends a comment heartbeat while idle. The stream ends at `awaiting_approval`, `completed`, or `failed`. Reopen it after a human approval action if the workflow proceeds to rendering.

## Render jobs

| Operation | Endpoint |
| --- | --- |
| Queue a single-scene ZIP/MP4 | `POST /api/v1/render-jobs` |
| Queue an approved-story production MP4 | `POST /api/v1/render-jobs/production` |
| Read job state and progress | `GET /api/v1/render-jobs/{job_id}` |
| Stream job updates | `GET /api/v1/render-jobs/{job_id}/events` |
| Request cooperative cancellation | `POST /api/v1/render-jobs/{job_id}/cancel` |
| Download a completed artifact | `GET /api/v1/render-jobs/{job_id}/download` |

The render stream emits `render-job` events when the serialized job snapshot changes. It sends the current snapshot immediately on connection and ends when the job reaches `completed`, `failed`, or `cancelled`.

## Dialogue synthesis jobs

| Operation | Endpoint |
| --- | --- |
| Queue a batch synthesis job | `POST /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs` |
| List project synthesis jobs | `GET /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs` |
| Read job progress | `GET /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs/{job_id}` |
| Stream job updates | `GET /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs/{job_id}/events` |
| Request cooperative cancellation | `POST /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs/{job_id}/cancel` |

The dialogue stream emits `dialogue-job` events with the current snapshot and progress. It ends when synthesis reaches `completed`, `failed`, or `cancelled`.

## Subscribe from a browser

Native `EventSource` reconnects after a dropped connection. StoryRig sends the current snapshot again on a new connection, so clients should treat each event as a full state snapshot rather than assuming they received every intermediate update.

```js
const url = `/api/v1/render-jobs/${jobId}/events`;
const events = new EventSource(url);

events.addEventListener("render-job", (event) => {
  const job = JSON.parse(event.data);
  renderProgress(job.progress, job.status);

  if (["completed", "failed", "cancelled"].includes(job.status)) {
    events.close();
    handleTerminalJob(job);
  }
});

events.onerror = () => {
  // EventSource retries automatically unless close() has been called.
  showConnectionState("Reconnecting to StoryRig…");
};
```

Use the matching event name (`workflow`, `render-job`, or `dialogue-job`) for each endpoint. The SSE `id` is an update timestamp; the server does not promise an event-history replay. For durable history, use the corresponding list/read endpoints. Project audit records are available separately from `GET /api/v1/director/projects/{story_id}/events`.

## Integration and safety notes

- Keep the director, dialogue, workflow, and render-job SQLite databases on persistent storage in hosted deployments. Configure their respective `STORYRIG_*_DB` paths.
- Treat progress and stage diagnostics as operational metadata; do not infer that a render is complete until its job/workflow status says so and the artifact download is available.
- Story generation and production preparation do not approve a draft. Approval remains a separate human action.
- The approval API is protected by `STORYRIG_DIRECTOR_APPROVAL_API_KEY` and `X-StoryRig-Approval-Key` for remote/API clients. Do not expose or commit this secret.
- Put the API behind an appropriate trusted network boundary and authentication layer when exposing it beyond a local development machine. The shared approval key is not per-user identity or role-based access control.
- These event streams are server-to-client notifications. Outbound webhooks, callback URL registration, webhook signatures, and delivery retry queues are not implemented.
