---
description: Mode 1. Find and rank current political topics for India or West Bengal (no drafting)
argument-hint: <account-id> scope=<india|state-code|"place or PIN"> [window=72h] [count=12]
---

Run topic discovery for: $ARGUMENTS

1. Load `accounts/<account-id>.md` (authorisation and disclosure must be complete) and
   `config/election-calendar.md`.
1a. If the scope is a place or PIN, use the `geo-resolver` subagent → `00-location.md` (location
    card, search variants, widening ladder). If it is ambiguous, stop and ask.
1b. The `source-gatekeeper` provides access modes for every source the scout will use.
2. Use the `topic-scout` subagent → `output/<today>/discovery/<scope>-topics.md`.
3. Report: the top 5 topics by priority, each with a one-line reason and suggested next step (posts, poll
   or both), plus any flags (sub judice, unverified, silence period).
4. Stop and wait. A human chooses the topics, then runs `/draft-posts` or `/draft-poll` for each.
