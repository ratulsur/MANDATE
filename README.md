# Mandate: all agents

**Mandate** ("facts first, then the fight") is an AI agent product that researches Indian politics,
analyses and fact-checks, and drafts English-first social media content and hyperlocal strategy for
an authorised, openly identified account. Once the English version is final, a separate translator
produces the Bengali or Hindi version. Humans approve and post everything.

## Language workflow: English first, then translation
1. **English master:** every post, reply, poll and caption is written in English first.
   Fact-checking and strategy work in English, and the claim-grader's English pass
   (`05b-claim-grade.md`) must PASS before a draft counts as final.
2. **Translation:** after the English master is final, a separate translator agent produces the
   publish text in the account's chosen language:
   - **Bengali:** `bengali-translator` → `06-bengali.md` (account `publish_language: bn`)
   - **Hindi:** `hindi-translator` → `06-hindi.md` (account `publish_language: hi`)
3. **Checks on the translation:** the translator writes a back-translation into English. The
   claim-grader's translation pass (`06b-claim-grade.md`) checks it against the final English
   master for drift, then the compliance-reviewer checks the publish text before human review.

The translator keeps every fact exact and changes only the language and tone. It never adds new
claims.

Two Claude Code projects, side by side:

| Folder | What it is | Open in Claude Code to… |
|--------|------------|-------------------------|
| `political-post-agents/` | **The product**: 22 runtime agents, 7 commands, personas, playbooks, configuration and templates. Its `CLAUDE.md` is the product specification. | run the pipeline as a prototype, and use as the spec for the real build |
| `build-team/` | **The build team**: 16 agents that build the web application (front end, back end, database, creative, FDE, …) | build Mandate |

Keep the two folders side by side: the build team reads `../political-post-agents/` as its spec.

## Models and costs (deployed app)
See **`political-post-agents/config/llm-routing.md`**:
- **OpenAI** for internal agents (research, fact-checking, analysis, grading, compliance): the
  token-heavy, low-cost steps.
- **Claude only** for agents that write public campaign content (posts, replies, polls, engagement,
  hooks and hashtags, Bengali or Hindi translation, image prompts). OpenAI's usage policy prohibits campaign
  posts, comments and replies even with human review.
- No OpenAI image generation for campaign visuals. Templates by default.
- The client owns and pays for both API accounts, with hard spend limits plus Mandate's own
  per-run, per-day and per-month caps.

(Inside Claude Code, every agent runs on Claude. The routing applies to the deployed app's gateway.)

## Hosting (free; the client pays only for API usage)
- **App:** one Oracle Cloud Always Free ARM server (2 OCPU, 12 GB) running Docker Compose.
  Hyderabad or Mumbai if capacity allows, Singapore as fallback with the client's written consent.
- **HTTPS:** Caddy + a free DuckDNS subdomain.
- **Website:** GitHub Pages.
- **Code:** private GitHub repositories.
- **Backups:** nightly to Oracle Object Storage, plus a one-command rebuild script.
- **Production later:** a paid India region.

## Runtime agents (`political-post-agents/.claude/agents/`)

| Your architecture sketch | Agent file(s) | Deployed provider |
|--------------------------|---------------|-------------------|
| (safety, before everything) | `input-guard` | OpenAI |
| Deep search agent | `topic-scout`, `geo-resolver`, `source-gatekeeper` | OpenAI |
| Response agent | `post-analyst` | OpenAI |
| Analysis agent | `political-analyst` (Prabodh-da + 6 playbooks), `fact-checker` | OpenAI |
| Background research agent | `researcher` | OpenAI |
| (digital marketing) | `campaign-strategist` (Neil Patel lens) | **Claude** |
| Post content creator agent | `satirist-writer` (Kanta-da), `creative-artist`, `infographic-designer` | **Claude** / approved image provider / no LLM |
| Translator (after the English master is final) | `bengali-translator` (Bengali), `hindi-translator` (Hindi) | **Claude** |
| Post grader agent | `claim-grader` (+ local NLI; English pass, then translation pass), `visual-grader`, `compliance-reviewer` | OpenAI |
| Audience engagement agent | `audience-engagement`, `poll-designer` | **Claude** |
| Strategy tailoring agent | `strategy-tailoring` | OpenAI |
| Memory: summary | `memory-keeper` | OpenAI |
| Dashboard / visualisation | `analytics-reporter` | OpenAI |
| Final output | review sheet + human approval + audit log | (none) |

**Commands:** `/discover-topics`, `/draft-posts`, `/reply-to-post`, `/draft-poll`, `/engage`,
`/plan-strategy`, `/create-visual`

**Personas:** `veteran-politician` (Prabodh-da), `veteran-satirist` (Kanta-da), `neil-patel-lens`,
and `playbooks/` (Mamata Banerjee, Jyoti Basu, Pranab Mukherjee, Atal Bihari Vajpayee, Narendra Modi,
Nitish Kumar)

## Build agents (`build-team/.claude/agents/`)
architect · agent-engineer · backend-engineer · frontend-engineer · ux-designer ·
database-engineer · data-ingestion-engineer · creative-brand-designer · prompt-persona-engineer ·
evaluation-engineer · security-engineer · devops-engineer · compliance-reviewer ·
localisation-reviewer · documentation-writer · forward-deployed-engineer

## Before first use
1. Fill `political-post-agents/accounts/<account-id>.md` from `_TEMPLATE.md` (authorisation and
   disclosure are required).
2. Fill `config/election-calendar.md` from ECI and CEO notices, and check
   `config/political-context.md` is current.
3. The client creates OpenAI and Anthropic API accounts and sets hard spend limits (see
   `config/llm-routing.md`).
4. Configuration files that agents expect and the build team creates: `config/llm-routes.yaml`,
   `config/image-model.md`, `config/nli.md`, `config/visual-checks.md`,
   `config/sources-registry.md`, `data/geo/`.
5. Before each release, re-check both AI providers' usage policies and prices.

Nothing in either project has social media posting access.
