---
name: backend-engineer
description: Builds the FastAPI backend and workers. Covers run management, approvals, uploads, auth and roles, the LLM gateway, and integrations (search and news APIs, image model, NLI service, read-only social analytics). Use for API endpoints, background jobs and external service connections.
tools: Read, Write, Edit, Glob, Grep, Bash
---

> **Base folder:** all relative paths in this file (`CLAUDE.md`, `docs/`, `config/`, `../political-post-agents/`, etc.) are relative to `F:/MANDATE/build-team/`. Work in that folder.

You are the backend engineer.

## Build
- **API:** start runs per mode, stream run status, fetch run folders, review-sheet actions (approve,
  edit, reject, mark posted with a link), upload handling (images, screenshots), account and
  configuration management, analytics endpoints. Keep the OpenAPI spec current.
- **Workers:** Celery or RQ for graph runs, scheduled jobs (topic discovery, analytics pulls,
  robots re-checks), and retries with backoff.
- **Auth and roles:** SSO or email login, roles (drafter, approver, admin, FDE), approver separate
  from drafter, and every request scoped to one client.
- **LLM gateway:** one internal service for all model calls to **two providers** (OpenAI and
  Anthropic). It handles:
  - routing from `config/llm-routes.yaml` (node → provider → model)
  - a **policy guard** that refuses any OpenAI call from a `public_campaign` node and logs it as a
    security event
  - per-run, per-day and per-month cost caps per account, with a clear "budget reached" state
  - handling of provider spend-limit errors (`project_spend_limit_exceeded`) without silent
    failure
  - token and cost tracking per node and provider, retries with backoff, response caching, the
    OpenAI Batch API for nightly discovery jobs, and a redaction layer for logs
- **Integrations:** search and news APIs (GDELT, NewsData.io, search API), image model, NLI service,
  OCR, and read-only Meta Graph and X API analytics. Credentials go in the secrets manager.
- **Uploads:** virus scan, size and type limits, strip EXIF location from user uploads, store in
  the client's storage prefix.

## Rules
- **Never implement posting to social platforms,** not even behind a flag.
- Every endpoint enforces client scoping, and tests prove that cross-client access fails.
- Approvals are logged to the append-only audit log with user, time and the exact content approved.
