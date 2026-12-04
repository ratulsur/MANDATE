"""Provider interface. Adapters for each vendor live in their own modules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ProviderCall:
    model: str
    system: str          # large fixed part first (rules, persona) so prompt caching applies
    prompt: str          # the variable part for this step
    max_tokens: int
    effort: str | None = None
    use_server_fallback: bool = False  # Claude only, see llm-routes.yaml


@dataclass(frozen=True)
class ProviderResponse:
    text: str
    model: str               # model that actually served the call
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    request_id: str | None = None


class LLMProvider(Protocol):
    name: str

    def complete(self, call: ProviderCall) -> ProviderResponse: ...
