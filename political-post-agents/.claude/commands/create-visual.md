---
description: Create the visual for an approved draft (image, text-with-graphic or cartoon), from brief to labelled, graded, platform-sized files. Nothing is posted.
argument-hint: <run-folder> draft=<n> format=<image|graphic|cartoon> [platforms=fb,x,ig]
---

Run the visual pipeline for: $ARGUMENTS

1. **Check the brief.** Read the draft's visual brief in `05-drafts.md`. If it has no brief, ask
   the satirist-writer for one. The compliance-reviewer checks the *concept* first (section D of its
   checklist). If the concept fails, stop.
2. **Make the art or chart:**
   - `graphic`: the `infographic-designer` builds the chart from VERIFIED claims (no image model).
   - `image` or `cartoon`: the `creative-artist` generates 2–3 variants (non-photorealistic only).
3. **Grade the art.** The `visual-grader` checks it (art checks). Revise at most twice, otherwise drop
   it with a reason.
4. **Lay out.** The `infographic-designer` lays over the publish text from `06-bengali.md` or `06-hindi.md`
   (by the account's `publish_language`), stamps the AI label (at least 10% of the area) and the
   satire label (`#ব্যঙ্গ` or `#व्यंग्य`) if satirical, and exports the platform sizes.
5. **Grade the layout.** The `visual-grader` checks it (layout checks: OCR, label, charts, metadata).
6. **Add to the review sheet:** the image files, brief, claims, check results, and a second-approver
   flag for any caricature.
7. **Audit log** with the image IDs, model, prompt and seed.
