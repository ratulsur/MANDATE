"""The LLM gateway: policy guard, spend caps and audit events around every model call."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Protocol

from .errors import CapExceeded, PolicyViolation, UnknownNode
from .providers.base import LLMProvider, ProviderCall, ProviderResponse
from .routes import ContentClass, Provider, RoutesConfig

log = logging.getLogger("mandate.gateway")


@dataclass(frozen=True)
class LLMRequest:
    node: str            # agent name, e.g. "satirist-writer"
    run_id: str
    account_id: str
    mode: str            # reply | posts | poll | engagement | strategy | visual
    system: str
    prompt: str
    max_tokens: int = 16000
    effort: str | None = None


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    provider: str
    cost_usd: float
    response: ProviderResponse


class SpendLedger(Protocol):
    """Where spend is recorded. In-memory for tests; Postgres from step 1.9."""

    def run_spend(self, run_id: str) -> float: ...
    def account_spend(self, account_id: str, period: str) -> float: ...  # period: "day" | "month"
    def record(self, run_id: str, account_id: str, cost_usd: float) -> None: ...


class AuditSink(Protocol):
    def event(self, kind: str, **data) -> None: ...


@dataclass
class InMemoryLedger:
    runs: dict[str, float] = field(default_factory=dict)
    accounts: dict[str, float] = field(default_factory=dict)

    def run_spend(self, run_id: str) -> float:
        return self.runs.get(run_id, 0.0)

    def account_spend(self, account_id: str, period: str) -> float:
        return self.accounts.get(account_id, 0.0)  # single bucket is enough for tests

    def record(self, run_id: str, account_id: str, cost_usd: float) -> None:
        self.runs[run_id] = self.run_spend(run_id) + cost_usd
        self.accounts[account_id] = self.accounts.get(account_id, 0.0) + cost_usd


@dataclass
class ListAudit:
    events: list[dict] = field(default_factory=list)

    def event(self, kind: str, **data) -> None:
        self.events.append({"kind": kind, "ts": datetime.now(timezone.utc).isoformat(), **data})


class LLMGateway:
    def __init__(
        self,
        routes: RoutesConfig,
        providers: dict[Provider, LLMProvider],
        ledger: SpendLedger,
        audit: AuditSink,
        on_warning: Callable[[str], None] | None = None,
    ):
        self.routes = routes
        self.providers = providers
        self.ledger = ledger
        self.audit = audit
        self.on_warning = on_warning or log.warning

    # ---- policy -------------------------------------------------------------------------
    def _resolve(self, req: LLMRequest):
        route = self.routes.route(req.node)
        if route is None:
            raise UnknownNode(f"no route for node '{req.node}'")
        if route.provider is Provider.NONE:
            raise PolicyViolation(f"node '{req.node}' is not allowed to call an LLM")
        # Defence in depth: the routes file is validated at load, but re-check at call time.
        if route.content_class is ContentClass.PUBLIC_CAMPAIGN and route.provider is not Provider.ANTHROPIC:
            self.audit.event("security.policy_violation", node=req.node, run_id=req.run_id,
                             provider=route.provider.value, reason="public_campaign on non-Claude provider")
            raise PolicyViolation(f"public_campaign node '{req.node}' must run on Claude")
        provider = self.providers.get(route.provider)
        if provider is None:
            raise PolicyViolation(f"provider '{route.provider.value}' is not configured")
        if provider.name != route.provider.value:
            self.audit.event("security.policy_violation", node=req.node, run_id=req.run_id,
                             provider=provider.name, reason="provider adapter does not match route")
            raise PolicyViolation(f"adapter '{provider.name}' registered for '{route.provider.value}'")
        return route, provider

    # ---- caps ---------------------------------------------------------------------------
    def _estimate(self, model: str, input_tokens: int, output_tokens: int) -> float:
        p = self.routes.price(model)
        return (input_tokens * p.input + output_tokens * p.output) / 1_000_000

    def _check_caps(self, req: LLMRequest, worst_case: float) -> None:
        caps = self.routes.caps
        checks = [
            ("run", caps.per_run.get(req.mode), self.ledger.run_spend(req.run_id)),
            ("account_day", caps.per_account_day, self.ledger.account_spend(req.account_id, "day")),
            ("account_month", caps.per_account_month, self.ledger.account_spend(req.account_id, "month")),
        ]
        for scope, limit, spent in checks:
            if limit is None:
                raise CapExceeded(f"{scope} (no cap configured for mode '{req.mode}')", 0.0, worst_case)
            projected = spent + worst_case
            if projected > limit:
                self.audit.event("cost.cap_blocked", node=req.node, run_id=req.run_id, scope=scope,
                                 limit=limit, projected=round(projected, 6))
                raise CapExceeded(scope, limit, projected)
            if projected > limit * caps.warn_at_fraction:
                self.on_warning(f"{scope} spend at {projected / limit:.0%} of ${limit:.2f} cap")

    # ---- call ---------------------------------------------------------------------------
    def call(self, req: LLMRequest) -> LLMResult:
        route, provider = self._resolve(req)
        # Rough input size (chars/3 is generous for Bengali/Devanagari) + the full output budget.
        approx_in = (len(req.system) + len(req.prompt)) // 3 + 1
        self._check_caps(req, self._estimate(route.model, approx_in, req.max_tokens))

        response = provider.complete(ProviderCall(
            model=route.model,
            system=req.system,
            prompt=req.prompt,
            max_tokens=req.max_tokens,
            effort=req.effort,
            use_server_fallback=route.model in self.routes.claude_server_fallbacks,
        ))
        # A Claude fallback may be served by another Claude model; it must still be Claude.
        if route.content_class is ContentClass.PUBLIC_CAMPAIGN and not response.model.startswith("claude-"):
            self.audit.event("security.policy_violation", node=req.node, run_id=req.run_id,
                             served_by=response.model, reason="public content served by non-Claude model")
            raise PolicyViolation(f"public content for '{req.node}' was served by '{response.model}'")

        cost = self._estimate(response.model, response.input_tokens, response.output_tokens)
        self.ledger.record(req.run_id, req.account_id, cost)
        self.audit.event("llm.call", node=req.node, run_id=req.run_id, account_id=req.account_id,
                         provider=provider.name, model=response.model, cost_usd=round(cost, 6),
                         input_tokens=response.input_tokens, output_tokens=response.output_tokens,
                         cache_read_tokens=response.cache_read_tokens, request_id=response.request_id)
        return LLMResult(text=response.text, model=response.model, provider=provider.name,
                         cost_usd=cost, response=response)
