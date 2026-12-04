# ADR 0002: English first, then one translator per publish language

Status: accepted · Date: 2026-12-04 · Owner: architect

## Context
The product spec changed from "Bengali-first" to **English first**: every draft is written and
finalised in English, then a separate translator produces the publish text in Bengali or Hindi.

## Decision
- Every draft carries an **English master** and a `final` flag. The flag is set only by the
  claim-grader's **pass 1** (English master against the evidence, `05b-claim-grade.md`).
- The graph reaches a translator node **only** for final drafts. It picks the translator from the
  account's `publish_language`: `bn` → `bengali-translator`, `hi` → `hindi-translator`. An unknown
  language stops the run with a clear error. It never falls back to another language.
- Translations are stored **per language code** (`bn`, `hi`, …), so adding a language needs no
  schema change.
- The claim-grader's **pass 2** checks the translation against the final English master
  (`06b-claim-grade.md`). Translation-only problems go back to the translator; content problems go
  back to the writer, and both passes run again.
- Both translators are `public_campaign` and run on Claude only.

## Consequences
- The state schema, database and review queue all model "English master + translations by
  language" instead of fixed English/Bengali columns.
- Adding a language means: a translator agent file, a route in `config/llm-routes.yaml`, fonts and
  labels in the creative templates, and an eval set. No graph or schema change.
