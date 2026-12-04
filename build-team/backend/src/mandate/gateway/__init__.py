"""LLM gateway: every model call in Mandate goes through here.

The gateway enforces the routing rules in config/llm-routing.md:
- each agent (node) has a content_class and a provider from config/llm-routes.yaml
- public_campaign nodes run on Claude only; any other provider is refused and logged
- per-run, per-day and per-month spend caps
"""
from .errors import (
    CapExceeded,
    GatewayError,
    PolicyViolation,
    ProviderRefusal,
    UnknownNode,
)
from .gateway import LLMGateway, LLMRequest, LLMResult
from .routes import ContentClass, Provider, Route, RoutesConfig, load_routes

__all__ = [
    "CapExceeded",
    "ContentClass",
    "GatewayError",
    "LLMGateway",
    "LLMRequest",
    "LLMResult",
    "PolicyViolation",
    "Provider",
    "ProviderRefusal",
    "Route",
    "RoutesConfig",
    "UnknownNode",
    "load_routes",
]
