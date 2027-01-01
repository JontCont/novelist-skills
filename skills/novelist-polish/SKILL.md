---
name: novelist-polish
description: "Polish the prose of one drafted novel chapter without changing its story. Use only when explicitly invoked as a slash command."
argument-hint: "<novel-project-path> <chapter-number>"
user-invocable: true
disable-model-invocation: true
---

# Polish Chapter

Polish exactly one draft. Never edit `chapters/drafts/`; write the result to
`chapters/polished/<NN>.md` so the user can compare both.
When `.novelist/config.json` contains the `novelist-sdd` `skill_context` v1
marker, this file is the complete stage reminder: do not load another Novelist
Skill or shared reference.

1. Run [prose_lint.py](../../shared/novelist/scripts/prose_lint.py) on the
   draft. Its findings are places to look, not quotas to hit.
2. Read the draft, its task, and its summary. List contradictions in time,
   light, objects, or what a character could see; fix only those the text
   settles, and report the rest.
3. Revise in this order:
   - Cut explanation the scene already shows, and repeated beats.
   - Replace "did not do X" with what the character does instead.
   - Keep one strong simile per scene; prefer a concrete detail.
   - Break `不是…而是…`, stacked one-line paragraphs, and runs of
     sentences opening with the same name.
   - Make each speaker sound distinct, in the locale's everyday usage.
4. Keep plot, facts, names, numbers, clues, viewpoint, tense, ending, and
   **bold** on-screen text. Keep the author's odd or blunt lines; do not
   smooth every sentence to one rhythm. Never pad for length.
5. Run `prose_lint.py <polished> --against <draft>` and fix every `ERROR`.
6. Show the user the contradictions fixed, main cuts, lines worth a second
   look, and open questions. Stop.

Only after explicit acceptance may the polished text replace the draft, through
the usual gate, followed by `/novelist-skills:novelist-review`.
