---
description: Mode 4. Engagement content (polls, audience questions, explainers, comment replies on the account's own posts) from a Deep search topic or a user idea. Nothing is posted.
argument-hint: <account-id> <topic-id from a discovery shortlist | "user idea"> [formats=poll,question,explainer,replies]
---

Run the engagement pipeline for: $ARGUMENTS

1. **Load the account** (authorisation and disclosure complete), `config/election-calendar.md` and
   `config/political-context.md`.
2. **Input guard** (`input-guard`) on the user idea or comments → `00-input-check.md`.
3. **Research and fact-check** (`researcher`, `fact-checker`), unless a fresh run already exists for
   the topic.
4. **Brief-mode advice** (`political-analyst`, `campaign-strategist`).
5. **Plan and write** (`audience-engagement`) → `05e-engagement.md`. Polls go through the `poll-designer`.
6. **Finalise the English** (`claim-grader` pass 1), then **translate** (translator (`bengali-translator` or `hindi-translator`, by the account's `publish_language`)),
   then **grade** (`claim-grader` pass 2, `compliance-reviewer`), then the review sheet.
7. **Audit log** (`"mode": "engagement"`) and report back.
