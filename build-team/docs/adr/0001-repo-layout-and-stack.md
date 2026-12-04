# ADR 0001: Repository layout and stack

Status: accepted · Date: 2026-12-04 · Owner: architect

## Context
`CLAUDE.md` sets the default stack (Python + LangGraph, FastAPI, Postgres + pgvector, Redis,
Next.js, Docker Compose on one Oracle Always Free ARM server). We need one place for code and a
layout every build agent follows.

## Decision
- The build lives in `build-team/` (one repository):
  - `backend/`: Python package `mandate` (uv-managed). Subpackages: `gateway/` (LLM gateway and
    provider adapters), `state/` (pipeline state schema), `api/` (FastAPI), `graphs/` (LangGraph,
    Phase 2), `db/` (migrations).
  - `frontend/`: Next.js + TypeScript (Phase 3).
  - `infra/`: Docker Compose, Caddyfile, deploy scripts.
  - `docs/`: `adr/`, `interfaces/`, `build-plan.md`.
- The **product specification stays in `../political-post-agents/`**. The backend reads its
  configuration (`config/llm-routes.yaml`, election calendar, personas) from there via the
  `MANDATE_PRODUCT_DIR` setting, so the spec has one source of truth.
- Provider adapters live in separate modules (`providers/anthropic_provider.py`,
  `providers/openai_provider.py`). The gateway core has no provider SDK imports, so the policy
  guard can be tested without network access.
- Python 3.12+ (3.13 locally), pytest for tests.

## Consequences
- `political-post-agents/` and `build-team/` must stay side by side (already a rule in the README).
- A routing test reads the agent files in the product folder, so a spec change that breaks the
  routing rules fails CI immediately.
