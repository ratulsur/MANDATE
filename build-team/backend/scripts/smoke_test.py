"""Live smoke test of the LLM gateway (step 1.6). Makes one tiny call per configured provider.

Usage: uv run python scripts/smoke_test.py [path/to/.env]
Prints models, token counts and cost. Never prints key values.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from mandate import settings
from mandate.envfile import load_env
from mandate.gateway import LLMGateway, LLMRequest, Provider, load_routes
from mandate.gateway.gateway import InMemoryLedger, ListAudit

env_path = Path(sys.argv[1]) if len(sys.argv) > 1 else settings.product_dir().parent / ".env"
names = load_env(env_path)
print(f"Loaded {len(names)} variables from {env_path}")

providers = {}
if os.environ.get("OPENAI_API_KEY"):
    from mandate.gateway.providers.openai_provider import OpenAIProvider
    providers[Provider.OPENAI] = OpenAIProvider()
if os.environ.get("ANTHROPIC_API_KEY"):
    from mandate.gateway.providers.anthropic_provider import AnthropicProvider
    providers[Provider.ANTHROPIC] = AnthropicProvider()

gw = LLMGateway(load_routes(settings.routes_file()), providers, InMemoryLedger(), ListAudit())

# One internal (OpenAI) node and one public (Claude) node. Neutral prompt, tiny output.
checks = [("input-guard", Provider.OPENAI), ("bengali-translator", Provider.ANTHROPIC)]
failures = 0
for node, provider in checks:
    if provider not in providers:
        print(f"SKIP {node}: no {provider.value} key configured")
        continue
    try:
        r = gw.call(LLMRequest(node=node, run_id="smoke", account_id="smoke", mode="reply",
                               system="You are a connectivity check. Reply with exactly: OK",
                               prompt="Connectivity check.", max_tokens=200))
        print(f"PASS {node}: provider={r.provider} model={r.model} "
              f"in={r.response.input_tokens} out={r.response.output_tokens} "
              f"cost=${r.cost_usd:.6f} reply={r.text.strip()[:40]!r}")
    except Exception as e:  # report and continue with the next provider
        failures += 1
        print(f"FAIL {node}: {type(e).__name__}: {str(e)[:300]}")

sys.exit(1 if failures else 0)
