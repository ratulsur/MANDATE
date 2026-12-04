"""Minimal .env loader (KEY=value or KEY = value, optional quotes). Never logs values."""
from __future__ import annotations

import os
from pathlib import Path


def load_env(path: str | Path, override: bool = False) -> list[str]:
    """Load variables into os.environ. Returns the names loaded (not the values)."""
    loaded: list[str] = []
    p = Path(path)
    if not p.exists():
        return loaded
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and (override or key not in os.environ):
            os.environ[key] = value
            loaded.append(key)
    return loaded
