# Build team: Mandate

This Claude Code project **builds** the product. The product's own runtime agents, personas and
rules live in the sibling `political-post-agents/` project (its `CLAUDE.md` is the product
specification). Every build agent reads that specification before changing anything.

## What we are building
A multi-agent web application that researches Indian politics (national, state, down to PIN level),
analyses and fact-checks, and drafts English-first social media content (posts, replies, polls,
engagement, visuals) plus hyperlocal strategy. Each English master is finalised first, then a separate
translator produces the publish text in Bengali or Hindi (the account's `publish_language`). Humans approve and post everything by hand.

## Non-negotiable product rules (from the product spec)
- **No posting credentials anywhere.** The system drafts; humans post.
- **Human approval** is a hard stop in every graph (LangGraph `interrupt()`).
- **Compliance gates can't be switched off** by configuration, client request or feature flag:
  input guard, fact-check, claim grading (NLI), visual grading, compliance review, election
  calendar, satire and AI labels.
- **Strict client isolation:** separate data, memory, drafts and configuration per client
  (Postgres row-level security plus per-tenant storage prefixes).
- **Append-only audit log.**
- **Model routing:** OpenAI for internal agents, **Claude only** for agents that write public
  campaign content, enforced in the LLM gateway and tested in CI. See
  `../political-post-agents/config/llm-routing.md`.
- **Hosting stages:** demo and pilot on Oracle Cloud Always Free (Hyderabad or Mumbai if capacity
  allows, Singapore as fallback, with the client's written consent for non-India hosting);
  production in a paid India region. No personal data about voters. DPDP Act 2023 compliance.
- **The client pays only for API usage** (their own OpenAI and Anthropic accounts). Hosting and tools
  must stay on free tiers until the client agrees otherwise.

## Stack (default; the architect may change it with a recorded decision)
- **Agents:** Python, LangGraph; OpenAI (internal agents) + Claude (public content) through one LLM
  gateway with routing, spend caps and a policy guard; local NLI model (DeBERTa-class) on CPU
- **API:** FastAPI, plus Celery or RQ workers for background jobs
- **Data:** Postgres + pgvector, Oracle Object Storage (20 GB free), Redis
- **Frontend:** Next.js + TypeScript, Bengali- and Hindi-ready typography (Noto Sans Bengali, Noto Sans Devanagari)
- **Observability:** Langfuse traces, cost tracking, evaluation dashboards
- **Infrastructure:** Docker Compose on one Oracle Always Free ARM server (2 OCPU, 12 GB) for
  demo and pilot; ARM-compatible images only; Caddy + DuckDNS for HTTPS; GitHub Actions CI; GitHub
  Pages for the public website

## Build agents (`.claude/agents/`)
| Agent | Owns |
|-------|------|
| `architect` | System design, design decision records, interfaces, reviews |
| `agent-engineer` | LangGraph graphs, state, loops, human-approval pauses, tool wiring |
| `backend-engineer` | FastAPI, workers, auth and roles, external API integrations |
| `frontend-engineer` | Next.js app: tabs, review queue, dashboard, uploads |
| `ux-designer` | Flows, wireframes, design system, Bengali and Hindi typography, mobile |
| `database-engineer` | Schema, migrations, pgvector, row-level security, audit log, backups |
| `data-ingestion-engineer` | News APIs, RSS, source registry, robots checks, geo datasets |
| `creative-brand-designer` | Visual style guides, templates, label placement, image presets |
| `prompt-persona-engineer` | Agent prompts, persona and playbook files, versioning |
| `evaluation-engineer` | Eval suites (NLI, translation, compliance, visuals), regression gates |
| `security-engineer` | OWASP LLM Top 10, injection red-teaming, secrets, access control |
| `devops-engineer` | Docker, CI/CD, environments, monitoring, alerts, costs |
| `compliance-reviewer` | Election law, IT Rules, DPDP, platform policies (flags issues for a lawyer) |
| `localisation-reviewer` | Bengali and Hindi (and later other Indian languages) quality |
| `documentation-writer` | API docs, runbooks, user guides, help text |
| `forward-deployed-engineer` | Client onboarding, state setup, training, incidents, field feedback |

## Build order
1. **Foundation:** architect, database-engineer, backend-engineer, devops-engineer
2. **Response tab end-to-end:** agent-engineer, prompt-persona-engineer, evaluation-engineer
3. **Frontend and review queue:** frontend-engineer, ux-designer
4. **Creative pipeline:** creative-brand-designer, agent-engineer (visual graph)
5. **Deep search with geo data:** data-ingestion-engineer
6. **Engagement, strategy, analytics;** forward-deployed-engineer joins from the first pilot client

The security-engineer and compliance-reviewer review every phase. The localisation-reviewer reviews
every user-facing Bengali and Hindi string.

The step-by-step plan is in `docs/build-plan.md`.

## Working conventions
- Every change links to an issue. Design decisions go in `docs/adr/`.
- No merge without passing tests and the evaluation regression suite.
- Never commit secrets. Use the secrets manager.
- When a build agent finds a conflict with the product rules, it stops and escalates to the
  architect and compliance-reviewer.
