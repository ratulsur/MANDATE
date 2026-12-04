---
description: Research, analyse, plan and draft satirical FB posts and X posts in English, finalise them, then translate them into the account's publish language (Bengali or Hindi) for one disclosed account (drafts only, nothing is posted)
argument-hint: <account-id> "<topic>" [platforms=fb,x] [count=3] [paid=no|yes] [poll-date=YYYY-MM-DD]
---

Run the pipeline for: $ARGUMENTS

Follow `CLAUDE.md` throughout.

1. **Load the account.** Read `accounts/<account-id>.md`. If it is missing, or `authorisation` or
   `disclosure` is incomplete, stop and say what needs filling in.
2. **Set up the folder.** Create `output/<today>/<account-id>/<topic-slug>/`.
2a. **Input guard.** Pass the topic text and any user-supplied material through the `input-guard`
    → `00-input-check.md`. Stop on `QUARANTINE`.
3. **Research.** Use the `researcher` subagent → `01-research.md`.
4. **Fact-check.** Use the `fact-checker` subagent → `02-factcheck.md`. If fewer than 2 claims are
   usable, stop: not enough verified material.
5. **Analysis.** Use the `political-analyst` subagent (Prabodh-da, veteran-politician persona) → `03-analysis.md`.
6. **Campaign plan.** Use the `campaign-strategist` subagent (Neil Patel lens) → `04-campaign-plan.md`.
7. **English drafts.** Use the `satirist-writer` subagent (Kanta-da) → `05-drafts.md`, `count` drafts
   per platform, with hook variants as the plan specifies.
7a. **Finalise the English.** Use the `claim-grader` subagent, pass 1 → `05b-claim-grade.md`
    (atomic claims + NLI on the English master). `REVISE` goes back to the satirist-writer and is
    graded again; `BLOCK` drops the draft. Drafts that PASS are the final English master.
8. **Translate.** Read `publish_language` from the account file and use the matching translator:
   `bengali-translator` (`bn`) → `06-bengali.md`, or `hindi-translator` (`hi`) → `06-hindi.md`.
   Translate only final English drafts, with the publish text, a back-translation and translator
   notes for every draft. If the language has no translator, stop and say so.
8a. **Translation check.** Use the `claim-grader` subagent, pass 2 → `06b-claim-grade.md`.
    `REVISE` goes back to the translator; `BLOCK` drops the draft.
8b. **Visuals (if the human chose image, graphic or cartoon).** Run `/create-visual` for that draft.
9. **Review.** Use the `compliance-reviewer` subagent → `07-review.md`. Send content fixes to the
   satirist-writer (then re-run the translator) and translation-only fixes to the translator,
   for at most 2 loops in total. Drop anything still failing, with its reason.
10. **Review sheet.** Make sure `08-review-sheet.md` holds only PASS drafts: the publish text (Bengali or Hindi),
    with the English meaning beside it, tags removed, the satire label (`#ব্যঙ্গ` or `#व्यंग्य`) present, and the campaign plan's
    hashtags attached to each post.
11. **Audit log.** Append to `audit/log.jsonl`:
    `{"ts": "...", "account": "...", "topic": "...", "folder": "...", "drafts_pass": n,
    "drafts_blocked": n, "sources": [urls], "model": "...", "status": "awaiting_human_review"}`
12. **Report back.** In 5 lines: folder path, number of drafts ready, blocked drafts and why, and
    human actions needed (position confirmations, paid-post steps, visual labels).

Never post, schedule or log in to any social media account.
