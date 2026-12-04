# Mandate build plan (small steps)

Follows the build order in `../CLAUDE.md` and the diagrams in `../../architecture.md`.
Each step is small enough to finish, test and review on its own. Status: `[x]` done, `[ ]` to do.

## Phase 1: Foundation (architect, database, backend, devops)

| # | Step | Owner | Done when | Status |
|---|------|-------|-----------|--------|
| 1.1 | Write this plan; bring `CLAUDE.md` in line with English-first + Hindi | architect | plan committed to docs | [x] |
| 1.2 | ADR 0001 repo layout and stack; ADR 0002 English-first translation | architect | ADRs in `docs/adr/` | [x] |
| 1.3 | `config/llm-routes.yaml` (routes, prices, caps) in the product folder | architect | file matches `llm-routing.md` | [x] |
| 1.4 | Python backend skeleton (`backend/`, uv, pytest) | backend | `uv run pytest` runs | [x] |
| 1.5 | LLM gateway: route lookup, policy guard (Claude only for public content), cost caps, security events | backend | unit tests pass with fake providers | [x] |
| 1.6 | Provider adapters: Anthropic (prompt caching, refusal fallback) and OpenAI, in separate modules | backend | adapters import; tested with fakes. Live smoke test (`backend/scripts/smoke_test.py`): **OpenAI passed** 2026-12-04; **Claude still to do** (no `ANTHROPIC_API_KEY` in `.env` yet) | [~] |
| 1.7 | CI routing guard: every agent file's `content_class` matches the routes file | backend | test fails on any mismatch | [x] |
| 1.8 | Pipeline state schema (Pydantic): run, drafts, English-final flag, translations by language, grades | architect + agent | schema + tests | [ ] |
| 1.9 | Postgres schema v1: tenants, accounts, runs, drafts, translations, grades, append-only audit log, row-level security | database | migration applies in Docker; RLS test | [ ] |
| 1.10 | FastAPI app: health, auth stub, create/read run | backend | API tests pass | [ ] |
| 1.11 | Docker Compose (ARM-ready): Postgres+pgvector, Redis, API, Caddy; `.env.example` | devops | `docker compose up` healthy | [ ] |
| 1.12 | GitHub Actions CI: lint, tests, routing guard | devops | workflow file + green local run | [ ] |

## Phase 2: Response tab end-to-end (agent, prompt, evaluation)
2.1 LangGraph core graph skeleton with English-first gates and human `interrupt()` ·
2.2 input-guard node · 2.3 post-analyst node · 2.4 researcher + source-gatekeeper ·
2.5 fact-checker · 2.6 analyst + strategist (brief mode) · 2.7 satirist (reply mode) ·
2.8 claim-grader pass 1 with local NLI · 2.9 translator routing (bn/hi) ·
2.10 claim-grader pass 2 · 2.11 compliance-reviewer · 2.12 review sheet + audit ·
2.13 eval set for replies (faithfulness, translation, red team)

## Phase 3: Frontend and review queue
3.1 UX flows and wireframes · 3.2 Next.js shell + auth · 3.3 Response tab ·
3.4 review queue (publish text beside English master) · 3.5 Bengali + Devanagari rendering tests

## Phase 4: Creative pipeline
4.1 templates and label designs · 4.2 infographic-designer renderer · 4.3 visual-grader OCR checks ·
4.4 image provider decision (`config/image-model.md`)

## Phase 5: Deep search with geo data
5.1 source registry + robots checks · 5.2 news/RSS ingestion · 5.3 geo datasets · 5.4 topic-scout

## Phase 6: Engagement, strategy, analytics, first pilot client

Security-engineer and compliance-reviewer review the end of every phase. The localisation-reviewer
reviews every user-facing Bengali and Hindi string.
