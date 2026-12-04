"""Load and validate config/llm-routes.yaml."""
from __future__ import annotations

from enum import Enum
from pathlib import Path

import yaml
from pydantic import BaseModel, model_validator


class ContentClass(str, Enum):
    INTERNAL = "internal"
    PUBLIC_CAMPAIGN = "public_campaign"
    NONE = "none"


class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    NONE = "none"


class Price(BaseModel):
    input: float   # USD per 1M input tokens
    output: float  # USD per 1M output tokens


class Route(BaseModel):
    node: str
    content_class: ContentClass
    provider: Provider
    tier: str | None = None
    model: str | None = None  # resolved from tier

    @model_validator(mode="after")
    def _check_policy(self) -> "Route":
        if self.content_class is ContentClass.PUBLIC_CAMPAIGN and self.provider is not Provider.ANTHROPIC:
            raise ValueError(f"{self.node}: public_campaign must use provider 'anthropic' (Claude only)")
        if (self.content_class is ContentClass.NONE) != (self.provider is Provider.NONE):
            raise ValueError(f"{self.node}: content_class 'none' and provider 'none' go together")
        if self.provider is not Provider.NONE and not self.tier:
            raise ValueError(f"{self.node}: an LLM route needs a tier")
        return self


class Caps(BaseModel):
    per_run: dict[str, float]
    per_account_day: float
    per_account_month: float
    warn_at_fraction: float = 0.8


class RoutesConfig(BaseModel):
    version: int
    models: dict[str, str]
    prices: dict[str, Price | None]
    claude_server_fallbacks: list[str] = []
    routes: dict[str, Route]
    caps: Caps

    @model_validator(mode="after")
    def _resolve_models(self) -> "RoutesConfig":
        for name, route in self.routes.items():
            if route.tier is None:
                continue
            if route.tier not in self.models:
                raise ValueError(f"{name}: unknown tier '{route.tier}'")
            route.model = self.models[route.tier]
            if route.provider is Provider.ANTHROPIC and not route.model.startswith("claude-"):
                raise ValueError(f"{name}: anthropic route resolved to non-Claude model '{route.model}'")
            if route.provider is Provider.OPENAI and route.model.startswith("claude-"):
                raise ValueError(f"{name}: openai route resolved to a Claude model '{route.model}'")
        return self

    def route(self, node: str) -> Route | None:
        return self.routes.get(node)

    def price(self, model: str) -> Price:
        """Price for a model; unknown prices fall back to the highest known (never under-budget)."""
        known = [p for p in self.prices.values() if p is not None]
        if model in self.prices:
            p = self.prices[model]
        else:
            # Providers may report a dated snapshot (e.g. "gpt-5.4-nano-2026-03-17"): match the
            # longest configured base name, so "gpt-5.4-nano-..." never matches plain "gpt-5.4".
            bases = sorted((k for k in self.prices if model.startswith(k + "-")), key=len, reverse=True)
            p = self.prices[bases[0]] if bases else None
        if p is not None:
            return p
        return Price(input=max(k.input for k in known), output=max(k.output for k in known))


def load_routes(path: str | Path) -> RoutesConfig:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    raw["routes"] = {name: {"node": name, **spec} for name, spec in raw["routes"].items()}
    return RoutesConfig.model_validate(raw)
