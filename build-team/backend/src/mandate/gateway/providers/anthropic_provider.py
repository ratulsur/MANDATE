"""Anthropic (Claude) adapter. Used for every public_campaign node."""
from __future__ import annotations

import anthropic

from ..errors import ProviderRefusal
from .base import ProviderCall, ProviderResponse

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, client: anthropic.Anthropic | None = None):
        # Zero-arg client reads ANTHROPIC_API_KEY (the client's own key) from the server env.
        self._client = client or anthropic.Anthropic()

    def complete(self, call: ProviderCall) -> ProviderResponse:
        kwargs: dict = {
            "model": call.model,
            "max_tokens": call.max_tokens,
            # The system prompt (CLAUDE.md rules, persona, playbooks) is identical across runs,
            # so mark it for caching. Variable content goes in the user message only.
            "system": [{"type": "text", "text": call.system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": call.prompt}],
        }
        if call.effort:
            kwargs["output_config"] = {"effort": call.effort}

        if call.use_server_fallback:
            # On a policy decline the API re-runs the request on another Claude model.
            response = self._client.beta.messages.create(
                betas=[FALLBACK_BETA], fallbacks="default", **kwargs
            )
        else:
            response = self._client.messages.create(**kwargs)

        if response.stop_reason == "refusal":
            details = getattr(response, "stop_details", None)
            raise ProviderRefusal(
                getattr(details, "category", None), getattr(details, "explanation", None)
            )

        text = "".join(b.text for b in response.content if b.type == "text")
        usage = response.usage
        return ProviderResponse(
            text=text,
            model=response.model,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=getattr(usage, "cache_read_input_tokens", 0) or 0,
            cache_write_tokens=getattr(usage, "cache_creation_input_tokens", 0) or 0,
            request_id=getattr(response, "_request_id", None),
        )
