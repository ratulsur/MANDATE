---
description: Mode 5. Hyperlocal on-ground strategy for a place or PIN, from aggregate public data only (Prabodh-da's booth-first view). Internal plan, not public content.
argument-hint: <account-id> "<place, block, ward or PIN>" [horizon=4w]
---

Run the strategy pipeline for: $ARGUMENTS

1. **Load the account,** `config/political-context.md` and `config/election-calendar.md`.
2. **Resolve the place** (`geo-resolver`) → `00-location.md`. Stop if it is ambiguous.
3. **Discover local topics** (`topic-scout`, scope = the location card, widening as needed).
4. **Research and fact-check** the top 5 local issues (`researcher`, `fact-checker`), using aggregate
   public data only.
5. **Plan** (`strategy-tailoring`) → `strategy/<location-slug>/<date>-plan.md`.
6. **Finalise the English talking points** (`claim-grader` pass 1), then **translate** them
   (translator (`bengali-translator` or `hindi-translator`, by the account's `publish_language`)) and review them (`claim-grader` pass 2,
   `compliance-reviewer`).
7. **Human approval** before field teams receive anything. Log to the audit log.

Never use electoral rolls, personal data, or religion or caste breakdowns for targeting.
