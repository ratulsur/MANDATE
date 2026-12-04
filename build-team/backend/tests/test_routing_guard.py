"""CI routing guard (step 1.7).

Every runtime agent file in political-post-agents/.claude/agents declares its deployed
content_class. This test fails if the routes file disagrees, if an agent has no route, or if a
public_campaign agent could reach OpenAI.
"""
import re

import pytest

from mandate import settings
from mandate.gateway import ContentClass, Provider, load_routes

ROUTES = load_routes(settings.routes_file())
AGENT_FILES = sorted(settings.agents_dir().glob("*.md"))


def declared_class(text: str) -> ContentClass:
    if re.search(r"Deployed model routing:\*\*\s*no LLM", text):
        return ContentClass.NONE
    m = re.search(r"`content_class:\s*(\w+)`", text)
    assert m, "agent file has no 'Deployed model routing' content_class line"
    return ContentClass(m.group(1))


def test_agent_files_found():
    assert len(AGENT_FILES) >= 22, "expected the runtime agent files in political-post-agents"


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.stem)
def test_agent_matches_route(path):
    route = ROUTES.route(path.stem)
    assert route is not None, f"{path.stem} has no route in llm-routes.yaml"
    assert route.content_class == declared_class(path.read_text(encoding="utf-8"))


def test_every_route_has_an_agent_file():
    names = {p.stem for p in AGENT_FILES}
    assert set(ROUTES.routes) <= names, set(ROUTES.routes) - names


def test_public_campaign_is_claude_only():
    for route in ROUTES.routes.values():
        if route.content_class is ContentClass.PUBLIC_CAMPAIGN:
            assert route.provider is Provider.ANTHROPIC
            assert route.model.startswith("claude-")


def test_both_translators_present():
    for node in ("bengali-translator", "hindi-translator"):
        assert ROUTES.route(node).content_class is ContentClass.PUBLIC_CAMPAIGN
