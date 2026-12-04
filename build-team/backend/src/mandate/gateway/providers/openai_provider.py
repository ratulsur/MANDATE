"""OpenAI adapter. Internal nodes only; the gateway never sends public_campaign work here."""
from __future__ import annotations

import openai

from .base import ProviderCall, ProviderResponse


class OpenAIProvider:
    name = "openai"

    def __init__(self, client: openai.OpenAI | None = None):
        # Reads OPENAI_API_KEY (the client's own key, with a hard project spend limit).
        self._client = client or openai.OpenAI()

    def complete(self, call: ProviderCall) -> ProviderResponse:
        kwargs: dict = {
            "model": call.model,
            "instructions": call.system,
            "input": call.prompt,
            "max_output_tokens": call.max_tokens,
        }
        if call.effort:
            kwargs["reasoning"] = {"effort": call.effort}
        response = self._client.responses.create(**kwargs)
        usage = response.usage
        cached = getattr(getattr(usage, "input_tokens_details", None), "cached_tokens", 0) or 0
        return ProviderResponse(
            text=response.output_text,
            model=response.model,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=cached,
            request_id=getattr(response, "_request_id", None),
        )
