---
name: novelist-audit
description: "Audit a whole novel for contradictions and record verified facts. Use only when explicitly invoked as a slash command."
argument-hint: "<novel-project-path> [first-chapter last-chapter]"
user-invocable: true
disable-model-invocation: true
---

# Audit Novel

Find contradictions across chapters. Never edit prose or canon here.
When `.novelist/config.json` contains the `novelist-sdd` `skill_context` v1
marker, this file is the complete stage reminder: do not load another Novelist
Skill or shared reference.

1. Read canon first; approved canon decides which side is right. Then read
   every chapter in order, at most five at a time. Never audit from memory,
   summaries, or search hits alone; report which chapters were fully read.
2. After each batch, update `canon/facts.json`: names, ages, kinship, dates,
   injuries, objects and their origin, places, who knows what, promises. Each
   fact needs an `id`, `subject`, `value`, and `evidence` with the chapter and
   an exact `quote` copied from the text.
3. Run [facts.py](../../shared/novelist/scripts/facts.py) on the project. It
   rejects any quote that is not in the cited chapter; fix or drop it.
4. For each conflict, show both quotes side by side and classify it: clear
   mistake, possible intent (lie, dream, altered memory), or unresolved setup.
   Do not call something a mistake before checking whether the story explains it.
5. After the user decides, add the rejected wording to that fact's `wrong`
   list and deliberate exceptions to `allow_chapters`. Run `facts.py` again;
   its errors are the repair list.
6. Ask for a second reader, ideally a different AI that did not write the
   book, to recheck the list against the quotes.
7. Stop. Repairs go through `/novelist-skills:novelist-write`.
