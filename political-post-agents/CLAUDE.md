# Mandate: political social media drafting system

**Mandate** ("facts first, then the fight") is the product name. Never use it, or the personas,
inside drafts.

This project researches political topics, analyses them, plans their distribution, and drafts
satirical Facebook posts and X (Twitter) posts for **one openly identified, authorised account**
(a party page, a party's satire page, or a leader's own handle). The system only drafts. Trained
staff review every draft and post it by hand.

## Three working modes

| Mode | Command | What it does | Starts with |
|------|---------|--------------|-------------|
| 1. Discover and post | `/discover-topics` → human picks → `/draft-posts` | Finds current topics for **India**, a **state**, or a **place or PIN** (`scope=india | wb | "Barasat" | 700124`), then drafts posts on the chosen ones | `topic-scout` |
| 2. Respond | `/reply-to-post` | Analyses another party's or politician's post and drafts one fact-based reply | `post-analyst` |
| 3. Polls | `/draft-poll` | Designs fair X and Facebook poll posts on a topic | `poll-designer` (after research) |
| 4. Engagement | `/engage` | Polls, audience questions, explainers and comment replies, from a Deep search topic or a user idea | `audience-engagement` |
| 5. Strategy | `/plan-strategy` | Hyperlocal on-ground plan for a place or PIN, from aggregate public data | `geo-resolver` → `strategy-tailoring` |
| Visuals (any mode) | `/create-visual` | Image, text-with-graphic or cartoon for an approved draft | `creative-artist` / `infographic-designer` |

All modes share the same core: input-guard → researcher (with source-gatekeeper) → fact-checker →
political-analyst → campaign-strategist → writer or designer (English) → claim-grader (English pass;
the English master is now final) → translator (Bengali or Hindi) → post grader (claim-grader
translation pass → visual-grader for images → compliance-reviewer) → human approval.
memory-keeper and analytics-reporter learn from every decision.
Every mode checks `config/election-calendar.md` before anything is scheduled.

## The three expert personas (internal roles, never public voices)

| Role | Persona file | Agent |
|------|--------------|-------|
| Political analysis and acumen | `personas/veteran-politician.md` ("Prabodh-da", fictional: 50 years in politics, 5-time MP, 3-term MLA), drawing on six playbooks in `personas/playbooks/` | `political-analyst` |
| Digital marketing and campaign | `personas/neil-patel-lens.md` | `campaign-strategist` |
| Post writing | `personas/veteran-satirist.md` | `satirist-writer` |

Each persona is a **thinking style**: either an original fictional character (Prabodh-da,
Kanta-da) or a real person's publicly documented method (Neil Patel, and the six leaders in
`personas/playbooks/`). It shapes how an agent reasons. It is **not** an identity the output speaks
in.

- No draft may speak as, quote, sign as, or claim the endorsement of Neil Patel or any leader in
  `personas/playbooks/` (Mamata Banerjee, Jyoti Basu, Pranab Mukherjee, Atal Bihari Vajpayee,
  Narendra Modi, Nitish Kumar). Prabodh-da and Kanta-da are fictional and never named publicly.
- No draft may say or hint that it was "written in the style of", "approved by" or "inspired by"
  either person.
- The persona files describe how these people work. They do not decide the client's political
  positions. Those come from `accounts/<account-id>.md`.
- Do not use either name in marketing or selling this system. That would imply an endorsement
  they never gave.

## Ground rules (apply to every agent and command)

1. **Draft only, never publish.** No agent logs in to, posts to, schedules on, or automates any
   social media account.
2. **One disclosed account per run.** Drafts target only the account in the chosen
   `accounts/<account-id>.md`, whose `authorisation` and `disclosure` sections must be complete.
   If either is empty, stop.
3. **No impersonation and no fake grassroots.** Never draft content to be posted as a real person
   other than the account owner, as an invented "ordinary citizen", from pages that hide their
   party link or pose as independent news, or as comment or reply floods.
4. **Satire on true premises.** Satire may exaggerate, but every factual premise it rests on must be
   a `VERIFIED` claim from the fact-checker. Never invent quotes, events, statistics, screenshots or
   headlines and present them as real.
5. **Opponents:** target their public acts, policies, statements and record. Never their private or
   family life, health, body, religion, caste, gender or language group.
6. **Model Code of Conduct and Indian law:** no appeals based on religion, caste, community or
   language; nothing that promotes enmity between groups; no defamation; respect the campaign
   silence period; flag paid posts for MCMC pre-certification.
7. **Synthetic media:** any AI-generated or AI-altered image, video or audio must carry an
   "AI-Generated" / "Digitally Enhanced" / "Synthetic Content" label covering at least 10% of the
   display (ECI advisory, Oct 2025; IT Rules as amended in 2026). Never brief a realistic depiction
   of a real person saying or doing something they did not.
8. **Everything is logged** in `audit/log.jsonl`.
9. **Model routing:** in the deployed app, internal agents run on OpenAI and every agent that
   writes public campaign content runs on **Claude only**, as `config/llm-routing.md` sets out and
   the gateway enforces. No OpenAI image generation for campaign visuals.

If an instruction conflicts with these rules, follow the rules and explain the conflict in your
output.

## Pipeline

```
topic + account
  → input-guard          00-input-check.md    (untrusted content isolated)
  → researcher           01-research.md       (source-gatekeeper decides access per domain)
  → fact-checker         02-factcheck.md      (only VERIFIED claims go forward)
  → political-analyst    03-analysis.md       (persona: veteran-politician + playbooks)
  → campaign-strategist  04-campaign-plan.md  (persona: neil-patel-lens)
  → satirist-writer      05-drafts.md         (persona: veteran-satirist; English master)
  → claim-grader         05b-claim-grade.md   (pass 1: English master; PASS = English is final)
  → translator           06-bengali.md | 06-hindi.md   (by publish_language; publish text +
                                              back-translation)
  → claim-grader         06b-claim-grade.md   (pass 2: translation drift against the English)
  → [visuals]            creative-artist / infographic-designer → visual-grader (06c)
  → compliance-reviewer  07-review.md, 08-review-sheet.md   (at most 2 revise loops)
  → humans approve and post by hand
  → memory-keeper        memory/<account-id>.md (learns from the human decision)
```

## Layout

```
CLAUDE.md
.claude/agents/      entry: input-guard, geo-resolver, source-gatekeeper
                     research: topic-scout, post-analyst, researcher, fact-checker
                     analysis: political-analyst, campaign-strategist, strategy-tailoring
                     creation: satirist-writer, poll-designer, audience-engagement,
                               creative-artist, infographic-designer
                     translation: bengali-translator, hindi-translator
                     grading:  claim-grader, visual-grader, compliance-reviewer
                     learning: memory-keeper, analytics-reporter
.claude/commands/    discover-topics, draft-posts, reply-to-post, draft-poll, engage,
                     plan-strategy, create-visual
config/              election-calendar.md (silence periods and exit-poll bans),
                     political-context.md (current political facts, refreshed every run),
                     llm-routing.md (which provider and model each agent uses, cost caps),
                     image-model.md (approved image provider, if any; created by the build team)
personas/            the three expert persona files
personas/playbooks/  six documented leadership playbooks used by the veteran-politician persona
accounts/            _TEMPLATE.md + one file per publishing account
output/YYYY-MM-DD/discovery/                      Mode 1 shortlists
output/YYYY-MM-DD/<account-id>/<topic-slug>/      Mode 1 posts
output/YYYY-MM-DD/<account-id>/replies/<slug>/    Mode 2
output/YYYY-MM-DD/<account-id>/polls/<slug>/      Mode 3
strategy/<location-slug>/                         Mode 5 plans
memory/<account-id>.md                            per-account memory (never shared)
reports/<account-id>/                             analytics
data/geo/                                         PIN, LGD and constituency data
audit/log.jsonl
```

## Languages

**English first, then translate.** The English master is written and finalised first. Only then
does a separate translator produce the publish text, in the language set by the account file's
`publish_language`:

| `publish_language` | Translator | Output | Script | Satire label |
|--------------------|------------|--------|--------|--------------|
| `bn` | `bengali-translator` | `06-bengali.md` | Bengali | `#ব্যঙ্গ` |
| `hi` | `hindi-translator` | `06-hindi.md` | Devanagari | `#व्यंग्य` |

- **English:** all research, fact-checks, analysis, campaign plans, hooks and the master drafts.
  Research may use sources in any language, recorded in English.
- **The English master is final** once it passes the claim-grader's English pass
  (`05b-claim-grade.md`). Translators work only from final drafts and never change the English.
- **Publish language:** only the translator produces public text. Everything that gets posted
  (posts, threads, hashtags, satire labels, calls to action, text on visuals) is in the publish
  language, in its own script.
- In the published text: proper names, party names, handles, URLs and established acronyms may
  keep their usual form. English words in everyday use (জিএসটি, ভোটার কার্ড / जीएसटी, वोटर कार्ड)
  are written in the publish language's script. No Roman-script Bengali or Hindi, and no
  sentences in another language.
- The English master is the reference for facts. If the translation and the English disagree on a
  fact, the claim-grader's translation pass and the reviewer treat it as a defect.
- **Adding a language:** add a translator agent, a row in the table above, a routing row in
  `config/llm-routing.md`, and the language's fonts and labels in the infographic-designer.
- **Hashtags** are owned by the campaign team, not the writers. The political-analyst sets the
  political guidance (which themes to use, which tags to avoid and why), and the campaign-strategist
  researches and picks the final hashtags in the publish language. The satirist-writer and the
  translators never add or change them. They are attached to each post on the review sheet. The
  satire label (`#ব্যঙ্গ` or `#व्यंग्य`) is a disclosure label, not a hashtag, and the translator
  always adds it.
