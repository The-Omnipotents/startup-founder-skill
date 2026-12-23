---
name: retro
description: Look back on a finished or abandoned project cycle and keep the lessons. Use after a release, or when asked what went well or what to change.
---

# Look back

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`, then `company/` and the git history
for this cycle.

Write `company/retro.md`, one page:

1. What was asked for and what was delivered.
2. Where QA found defects, and which stage should have caught each one.
3. Which assumptions in `decisions.md` turned out wrong.
4. What was slow or wasted.
5. At most three changes, each a specific edit to a specific file.

Offer to apply the changes: to the project's `CLAUDE.md`, or to a project specialist in
`.claude/agents/`. Apply only what the owner accepts. If real results are in, compare
them with the measure in `brief.md`. Start the next piece with
`/omnifounder:run <new work>`.
