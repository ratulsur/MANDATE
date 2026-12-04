---
description: Mode 2. Analyse another party's or politician's post and draft one fact-based reply (English master first, then Bengali or Hindi); nothing is posted
argument-hint: <account-id> <post URL | "pasted text" | screenshot path> platform=<fb|x> author="<name/handle>" [tone=factual|satire|both]
---

Run the reply pipeline for: $ARGUMENTS

Follow `CLAUDE.md` throughout. Work in `output/<today>/<account-id>/replies/<slug>/`.

1. **Load the account and election calendar.** Stop if authorisation or disclosure is incomplete.
1a. **Input guard.** Pass the pasted text, URL or screenshot through the `input-guard`
    → `00-input-check.md`. Stop on `QUARANTINE`. The post-analyst reads only the isolated block.
2. **Analyse the post.** Use the `post-analyst` subagent → `00-source-post.md`, `01-post-analysis.md`.
   - If the post is `UNCONFIRMED`, the author is out of scope, or the recommendation is **Ignore**:
     stop and report why.
3. **Research.** Use the `researcher` subagent, limited to the counter-evidence questions →
   `01b-research.md`.
4. **Fact-check.** Use the `fact-checker` subagent in **opponent-claim mode** (the post's P-claims) plus
   normal mode (our counter-facts) → `02-factcheck.md`.
   - If every P-claim checks out as TRUE: stop. Recommend a standalone post or no response instead
     of a rebuttal.
5. **Counter-frame.** Use the `political-analyst` subagent in brief mode (counter-frame, concessions,
   angles to avoid) → `03-analysis.md`.
6. **Format and timing.** Use the `campaign-strategist` subagent in brief mode (reply vs quote post,
   timing, hashtags; replies usually need 0–1 hashtags) → `04-campaign-plan.md`.
7. **Write.** Use the `satirist-writer` subagent in **reply mode** → `05-drafts.md`, in the requested
   tone(s).
7a. **Finalise the English.** Use the `claim-grader` subagent, pass 1 → `05b-claim-grade.md`.
    Revise with the satirist-writer until it passes.
8. **Translate.** Use the translator (`bengali-translator` or `hindi-translator`, by the account's `publish_language`)
   → `06-bengali.md` or `06-hindi.md`.
8a. **Translation check.** Use the `claim-grader` subagent, pass 2 → `06b-claim-grade.md`.
9. **Review.** Use the `compliance-reviewer` subagent, including its reply checks → `07-review.md`,
   `08-review-sheet.md`, with at most 2 revise loops.
10. **Audit log** (`"mode": "reply"`, include the source post URL and authenticity status).
11. **Report back:** reply readiness, the recommended format, and the time window.

One reply per post, from the one disclosed account. Never draft supporter replies or reply chains.
