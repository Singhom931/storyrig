from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class OpenAICompatibleImageProvider:
    """Bounded adapter for the OpenAI Images API and compatible image endpoints."""

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        api_key: str,
        timeout_seconds: int = 180,
        max_response_bytes: int = 30 * 1024 * 1024,
    ) -> None:
        parsed = urlparse(base_url)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Image provider base_url must be an HTTP(S) URL without credentials.")
        if not model.strip() or not api_key.strip():
            raise ValueError("Image provider model and API key must not be empty.")
        if timeout_seconds < 1 or max_response_bytes < 1:
            raise ValueError("Image provider limits must be positive.")
        self.endpoint = base_url.rstrip("/") + "/images/generations"
        self.model = model.strip()
        self.api_key = api_key.strip()
        self.timeout_seconds = timeout_seconds
        self.max_response_bytes = max_response_bytes

    def generate(self, prompt: str) -> bytes:
        """Generate one PNG image; fail closed if the provider returns a URL or bad data."""
        payload = {"model": self.model, "prompt": prompt, "n": 1, "size": "1024x1024"}
        request = Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                raw = response.read(self.max_response_bytes + 1)
        except HTTPError as exc:
            raise RuntimeError(f"Image provider returned HTTP {exc.code}.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise RuntimeError(
                "Image provider request failed or completion was not confirmed."
            ) from exc
        if len(raw) > self.max_response_bytes:
            raise RuntimeError("Image provider response exceeded the configured size limit.")
        try:
            envelope = json.loads(raw)
            encoded = envelope["data"][0]["b64_json"]
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Image provider returned no base64 image payload.") from exc
        if not isinstance(encoded, str) or not encoded:
            raise RuntimeError("Image provider returned an empty image payload.")
        import base64
        import binascii

        try:
            image_bytes = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise RuntimeError("Image provider returned invalid base64 image data.") from exc
        if not image_bytes or len(image_bytes) > 20 * 1024 * 1024:
            raise RuntimeError("Generated image must be between 1 byte and 20 MiB.")
        return image_bytes


def create_image_provider_from_env() -> OpenAICompatibleImageProvider:
    """Build the opt-in image provider. API keys are read only from environment variables."""
    api_key = os.environ.get("STORYRIG_IMAGE_API_KEY", "")
    if not api_key.strip():
        raise RuntimeError(
            "Image generation is not configured. Set STORYRIG_IMAGE_API_KEY and "
            "STORYRIG_IMAGE_MODEL."
        )
    model = os.environ.get("STORYRIG_IMAGE_MODEL", "").strip()
    if not model:
        raise RuntimeError("Set STORYRIG_IMAGE_MODEL to an image model supported by your provider.")
    try:
        timeout_seconds = int(os.environ.get("STORYRIG_IMAGE_TIMEOUT_SECONDS", "180"))
    except ValueError as exc:
        raise RuntimeError("STORYRIG_IMAGE_TIMEOUT_SECONDS must be an integer.") from exc
    return OpenAICompatibleImageProvider(
        base_url=os.environ.get("STORYRIG_IMAGE_BASE_URL", "https://api.openai.com/v1"),
        model=model,
        api_key=api_key,
        timeout_seconds=timeout_seconds,
    )
