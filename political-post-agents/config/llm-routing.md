# Mandate: model routing and cost control

Last reviewed: 2026-12-04. **Re-check both providers' usage policies and prices before every release.**
They change often.

## Why two providers

| Provider | Used for | Why |
|----------|----------|-----|
| **OpenAI** | **Internal work only:** research, fact-checking, analysis, internal memos, talking points delivered by people, grading, compliance, data and admin tasks | Cheapest for the token-heavy steps. OpenAI's policy allows these campaign uses (internal research, memos, talking points, data analysis, compliance) |
| **Anthropic (Claude)** | **Public campaign content:** posts, replies, polls, engagement content, hooks, hashtags, translations of public content, image prompts | OpenAI's usage policy **prohibits** "posts, comments, messaging responses" and other scaled campaign messaging, **even if a human reviews them before they are sent**. Anthropic's policy allows campaigns to draft statements and outreach materials, while prohibiting deception |

Source pages (check before each release):
- OpenAI: help.openai.com, "Political campaigning restrictions", and openai.com/policies/usage-policies
- Anthropic: anthropic.com/aup, and Anthropic's published guide for political campaigns

## Hard rule (enforced in code, not just in prompts)

Every agent has a `content_class`:
- `internal`: may run on OpenAI or Claude
- `public_campaign`: **must run on Claude**. The LLM gateway **refuses** any OpenAI call from a
  `public_campaign` node and logs the attempt as a security event.

Also:
- OpenAI-routed agents may **describe** problems in public content (grading, compliance), but must
  never **write replacement public text**. Fixes go back to a Claude-routed agent.
- No campaign images are generated through OpenAI. See "Images" below.
- A CI test checks every node's `content_class` against this table. A mismatch fails the build.

## Routing table (deployed app)

Model IDs are configuration (`LLM_ROUTES` env or `config/llm-routes.yaml`). Never hard-code them.

| Agent | Class | Provider | Default model tier |
|-------|-------|----------|--------------------|
| input-guard | internal | OpenAI | small (gpt-5.4-nano) |
| geo-resolver | internal | OpenAI | small (gpt-5.4-nano) |
| source-gatekeeper | internal | OpenAI | small (gpt-5.4-nano) |
| topic-scout | internal | OpenAI | mid (gpt-5.4-mini) |
| post-analyst | internal | OpenAI | mid (gpt-5.4-mini); vision for screenshots |
| researcher | internal | OpenAI | mid (gpt-5.4-mini) |
| fact-checker | internal | OpenAI | mid (gpt-5.4-mini); strong (gpt-5.4) for claims about named people |
| political-analyst (Prabodh-da) | internal | OpenAI | strong (gpt-5.4) |
| strategy-tailoring | internal (talking points delivered by people) | OpenAI | strong (gpt-5.4) |
| claim-grader | internal | OpenAI judge + **local NLI model** | mid (gpt-5.4-mini) |
| compliance-reviewer | internal | OpenAI | strong (gpt-5.4) |
| visual-grader | internal | OpenAI vision + local classifiers | mid (gpt-5.4-mini) |
| memory-keeper | internal | OpenAI | small (gpt-5.4-nano) |
| analytics-reporter | internal | OpenAI | small (gpt-5.4-nano) |
| campaign-strategist | **public_campaign** (writes hooks and hashtags) | Claude | mid (claude-haiku-5-5) |
| satirist-writer (Kanta-da) | **public_campaign** | Claude | strong (claude-sonnet-5-5) |
| bengali-translator | **public_campaign** | Claude | strong (claude-sonnet-5-5) |
| hindi-translator | **public_campaign** | Claude | strong (claude-sonnet-5-5) |
| poll-designer | **public_campaign** | Claude | mid (claude-haiku-5-5) |
| audience-engagement | **public_campaign** | Claude | mid (claude-haiku-5-5) |
| creative-artist (prompt writing) | **public_campaign** | Claude | mid (claude-haiku-5-5) |
| infographic-designer | none | No LLM (templates only) | n/a |
| embeddings (source and passage search) | internal | OpenAI embeddings | small embedding model |

**Older OpenAI models:** don't use the GPT-5 / GPT-5 mini / GPT-5 nano / o3 family. Their shutdown
was scheduled for December 2026. Use the current 5.4 tiers or whatever the pricing page lists as
current.

**Prices** (OpenAI standard, per 1M tokens, checked 2026-12-04): gpt-5.4-mini $0.75 input /
$4.50 output; gpt-5.4-nano $0.20 / $1.25. Check Claude prices on Anthropic's pricing page when
setting budgets.

## Images

- **Not through OpenAI** (campaign visual assets fall under its prohibition).
- Default for demos and early pilots: **templates** (infographic-designer) plus pre-made or
  human-drawn illustrations. No generative image provider is needed.
- Before enabling AI-generated campaign images, the build team's compliance-reviewer must confirm a
  provider whose **current** policy allows political campaign imagery, or approve a self-hosted
  open-weight model on rented GPU time. Record the decision in `config/image-model.md`. All the
  creative-artist rules still apply (non-photorealistic, labels, no real faces).

## Cost controls (the client pays for API usage only)

1. **The client owns both API accounts** (OpenAI and Anthropic), with their own billing. They give
   the keys to the FDE, or set them on the server themselves.
2. **Provider limits:**
   - OpenAI: set a **project hard spend limit** (monthly) and spend alerts at 50%, 75% and 90%.
     When the hard limit is reached, requests fail with `project_spend_limit_exceeded`. Mandate
     shows a "monthly budget reached" message instead of failing silently.
   - Anthropic: set a monthly spend limit on the workspace used for Mandate, plus alerts.
3. **Mandate gateway caps** (`config/llm-routes.yaml`):
   - per run: default $0.50 (reply), $1.00 (topic posts), $0.30 (poll); the run stops and asks a
     human if it would go over
   - per day and per month per account, with a dashboard warning at 80%
4. **Spend less:**
   - Research results are cached for 24 hours per topic and shared across modes.
   - Prompt caching: the large fixed prompt parts (CLAUDE.md rules, personas, playbooks) go first
     and stay identical so the providers' cached-input prices apply.
   - Nightly topic discovery uses OpenAI's discounted Batch API.
   - Strong models only where judgement matters (see the table). Everything else uses small tiers.
   - The local NLI model (on the Oracle server) does most claim checks for free. The OpenAI judge
     is called only when needed.
5. **Visibility:** the analytics-reporter shows cost per run, per mode, per agent and per provider,
   so the client sees exactly where the money goes.

## Keys and data
- Keys live only in the server's environment file (or a secrets manager), never in the frontend
  or the repository. Rotate them if anyone leaves the project.
- Send providers only what a step needs. Never send private individuals' personal data.
- Note in the client agreement that the two providers process prompts under their own API terms.

## Claude Code prototype note
When you run these agent files inside **Claude Code**, every agent runs on Claude through Claude
Code. The routing above applies to the **deployed LangGraph app**, where the LLM gateway enforces
it.
