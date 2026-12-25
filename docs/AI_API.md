# StoryRig AI generation API

StoryRig can expose the configured ChatGPT web session to other local features through a small provider-neutral HTTP contract.

## Configure

Install StoryRig with the optional adapter and run the guided login once:

```powershell
python -m pip install -e ".[chatgpt-web]"
storyrig ai setup
storyrig ai status
storyrig run
```

The setup wizard stores provider preferences in `.storyrig/config.json` and the authenticated session in `.storyrig/chatgpt_auth.json`. Keep both files private; they are local credentials and are excluded from Git.

## Generate text

```powershell
$body = @{
  prompt = "Suggest three distinct visual styles for a cozy fantasy village."
  system_prompt = "You are a concise visual development assistant."
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:4310/api/v1/ai/generate" `
  -ContentType "application/json" `
  -Body $body
```

Response:

```json
{
  "provider": "chatgpt-web",
  "model_preference": "gpt-6",
  "response_format": "text",
  "text": "..."
}
```

## Generate schema-guided JSON

```powershell
$body = @{
  prompt = "Create a short character profile for a village cartographer."
  response_format = "json"
  output_schema = @{
    type = "object"
    properties = @{
      name = @{ type = "string" }
      description = @{ type = "string" }
    }
  }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:4310/api/v1/ai/generate" `
  -ContentType "application/json" `
  -Body $body
```

JSON mode requires an output schema. StoryRig asks ChatGPT for one JSON value, parses it, and returns it as `output`; invalid JSON is rejected. Callers must still validate the returned data against their domain models before using it.

## Request contract

- `prompt`: required, 1–30,000 characters.
- `system_prompt`: optional, at most 4,000 characters.
- `response_format`: `text` (default) or `json`.
- `output_schema`: required only for `json`; normalized to a strict object schema and limited to 32,000 serialized characters.
- Response text is capped at 100,000 characters.
- The endpoint uses the same model and reasoning preferences as `storyrig ai setup`.
- It does not retry requests after ambiguous network failures. Inspect the ChatGPT conversation before manually resubmitting a request whose completion is uncertain.

Endpoint: `POST /api/v1/ai/generate`.

This is an unofficial integration with the consumer ChatGPT web session, not the official OpenAI API. Run StoryRig on localhost and do not expose this endpoint to an untrusted network: the endpoint has no separate per-user authentication layer. Model names and reasoning preferences are requests, not guarantees. Generated content is untrusted input; the API never executes it or treats it as approval.
