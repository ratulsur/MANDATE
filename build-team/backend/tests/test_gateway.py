import pytest

from mandate import settings
from mandate.gateway import (
    CapExceeded,
    LLMGateway,
    LLMRequest,
    PolicyViolation,
    Provider,
    UnknownNode,
    load_routes,
)
from mandate.gateway.gateway import InMemoryLedger, ListAudit
from mandate.gateway.providers.base import ProviderCall, ProviderResponse
from mandate.gateway.routes import RoutesConfig


class FakeProvider:
    def __init__(self, name: str, served_by: str | None = None):
        self.name = name
        self.served_by = served_by
        self.calls: list[ProviderCall] = []

    def complete(self, call: ProviderCall) -> ProviderResponse:
        self.calls.append(call)
        return ProviderResponse(text="ok", model=self.served_by or call.model,
                                input_tokens=1000, output_tokens=500)


def make(routes=None, **kw):
    routes = routes or load_routes(settings.routes_file())
    providers = kw.pop("providers", None) or {
        Provider.OPENAI: FakeProvider("openai"),
        Provider.ANTHROPIC: FakeProvider("anthropic"),
    }
    ledger, audit = InMemoryLedger(), ListAudit()
    return LLMGateway(routes, providers, ledger, audit, on_warning=lambda m: None), providers, ledger, audit


def req(node, **kw):
    base = dict(node=node, run_id="r1", account_id="acc1", mode="posts", system="rules", prompt="hi",
                max_tokens=2000)
    return LLMRequest(**{**base, **kw})


def test_public_node_goes_to_claude():
    gw, providers, _, audit = make()
    result = gw.call(req("hindi-translator"))
    assert result.provider == "anthropic"
    assert result.model == "claude-sonnet-5-5"
    assert providers[Provider.ANTHROPIC].calls[0].use_server_fallback is True
    assert providers[Provider.OPENAI].calls == []
    assert audit.events[-1]["kind"] == "llm.call"


def test_internal_node_goes_to_openai():
    gw, providers, _, _ = make()
    assert gw.call(req("claim-grader")).provider == "openai"
    assert providers[Provider.ANTHROPIC].calls == []


def test_haiku_route_has_no_server_fallback():
    gw, providers, _, _ = make()
    gw.call(req("poll-designer", mode="poll"))
    assert providers[Provider.ANTHROPIC].calls[0].use_server_fallback is False


def test_unknown_node_refused():
    gw, *_ = make()
    with pytest.raises(UnknownNode):
        gw.call(req("made-up-agent"))


def test_no_llm_node_refused():
    gw, *_ = make()
    with pytest.raises(PolicyViolation):
        gw.call(req("infographic-designer"))


def test_routes_file_cannot_send_public_content_to_openai():
    raw = load_routes(settings.routes_file()).model_dump()
    raw["routes"]["satirist-writer"]["provider"] = "openai"
    raw["routes"]["satirist-writer"]["tier"] = "openai_strong"
    with pytest.raises(ValueError, match="Claude only"):
        RoutesConfig.model_validate(raw)


def test_wrong_adapter_registered_is_a_security_event():
    openai_fake = FakeProvider("openai")
    gw, _, _, audit = make(providers={Provider.OPENAI: openai_fake, Provider.ANTHROPIC: openai_fake})
    with pytest.raises(PolicyViolation):
        gw.call(req("satirist-writer"))
    assert audit.events[-1]["kind"] == "security.policy_violation"
    assert openai_fake.calls == []


def test_public_content_served_by_non_claude_model_is_rejected():
    providers = {Provider.OPENAI: FakeProvider("openai"),
                 Provider.ANTHROPIC: FakeProvider("anthropic", served_by="gpt-5.4")}
    gw, _, ledger, audit = make(providers=providers)
    with pytest.raises(PolicyViolation):
        gw.call(req("bengali-translator"))
    assert audit.events[-1]["kind"] == "security.policy_violation"


def test_run_cap_blocks_call():
    gw, providers, ledger, audit = make()
    ledger.record("r1", "acc1", 0.295)  # poll cap is 0.30; worst case Haiku call adds ~$0.008
    with pytest.raises(CapExceeded) as e:
        gw.call(req("poll-designer", mode="poll", max_tokens=16000))
    assert e.value.scope == "run"
    assert providers[Provider.ANTHROPIC].calls == []
    assert audit.events[-1]["kind"] == "cost.cap_blocked"


def test_unknown_mode_has_no_cap_and_is_refused():
    gw, *_ = make()
    with pytest.raises(CapExceeded):
        gw.call(req("researcher", mode="mystery"))


def test_spend_is_recorded():
    gw, _, ledger, _ = make()
    result = gw.call(req("satirist-writer"))
    # 1000 in * $2/M + 500 out * $10/M = $0.007
    assert result.cost_usd == pytest.approx(0.007)
    assert ledger.run_spend("r1") == pytest.approx(0.007)


def test_dated_snapshot_uses_base_model_price():
    routes = load_routes(settings.routes_file())
    p = routes.price("gpt-5.4-nano-2026-03-17")  # as reported live by OpenAI
    assert (p.input, p.output) == (0.20, 1.25)
    # a snapshot of the unpriced gpt-5.4 must not borrow nano's price
    assert routes.price("gpt-5.4-2026-03-17").input == 2.00


def test_unpriced_model_is_budgeted_at_highest_price():
    routes = load_routes(settings.routes_file())
    assert routes.prices["gpt-5.4"] is None
    p = routes.price("gpt-5.4")
    assert (p.input, p.output) == (2.00, 10.00)
