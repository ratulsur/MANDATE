---
description: Mode 3. Design fair X and Facebook poll posts on a topic (English master first, then Bengali or Hindi); nothing is posted
argument-hint: <account-id> "<topic>" [platforms=fb,x] [duration=24h]
---

Run the poll pipeline for: $ARGUMENTS

Follow `CLAUDE.md`. Work in `output/<today>/<account-id>/polls/<topic-slug>/`.

1. **Load the account and `config/election-calendar.md`.** If today falls in an exit-poll ban or
   silence period for the affected area, allow only non-electoral polls on policy, and say so.
2. **Research and fact-check** (`researcher`, `fact-checker`) → `01-research.md`, `02-factcheck.md`.
3. **Analysis** (`political-analyst`, brief mode: which question is fair and useful) → `03-analysis.md`.
4. **Plan** (`campaign-strategist`: platform format, timing, duration, hashtags) → `04-campaign-plan.md`.
5. **Design** (`poll-designer`) → `05-poll.md`.
5a. **Finalise the English** (`claim-grader` pass 1: the question's premise and any context line) →
    `05b-claim-grade.md`. Revise with the poll-designer until it passes.
6. **Translate** (translator (`bengali-translator` or `hindi-translator`, by the account's `publish_language`), poll mode: X options 25 characters or fewer)
   → `06-bengali.md` or `06-hindi.md`.
6a. **Translation check** (`claim-grader` pass 2) → `06b-claim-grade.md`.
7. **Review** (`compliance-reviewer`, including its poll checks) → `07-review.md`, `08-review-sheet.md`.
8. **Audit log** (`"mode": "poll"`).
9. **Report back:** poll ready, platform formats, earliest allowed posting time.
