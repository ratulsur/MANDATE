"""Runtime settings, read from the environment."""
from __future__ import annotations

import os
from pathlib import Path

# build-team/backend/src/mandate/settings.py -> F:/MANDATE
_REPO_ROOT = Path(__file__).resolve().parents[4]


def product_dir() -> Path:
    """Folder holding the product spec (political-post-agents)."""
    return Path(os.environ.get("MANDATE_PRODUCT_DIR", _REPO_ROOT / "political-post-agents"))


def routes_file() -> Path:
    return Path(os.environ.get("MANDATE_ROUTES_FILE", product_dir() / "config" / "llm-routes.yaml"))


def agents_dir() -> Path:
    return product_dir() / ".claude" / "agents"
