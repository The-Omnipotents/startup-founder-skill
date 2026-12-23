---
name: plan
description: Turn approved requirements into a design, architecture and task backlog. Use for technical planning, breaking work into tasks, or choosing an approach before building.
argument-hint: "[anything the plan must respect]"
---

# Plan the work

Extra constraints: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`.

**Before anything else** run the tool's `before architect` and act on the answer as the
playbook's "Check before you start" says.

1. If a person will touch the result, have `omnifounder:designer` write
   `company/design.md`.
2. Have `omnifounder:architect` write the architecture, plan and backlog.
3. Read the plan once from each seat, yourself. Owner: is this the smallest thing
   that solves the problem? Engineer: what fails first, and what happens then? User:
   what do I see when it goes wrong? With high stakes, also: which domain rule has no
   task? Send real problems back once.
4. Check whether the work needs a skill nobody on the team has. If so, follow
   `${CLAUDE_PLUGIN_ROOT}/skills/hire/SKILL.md`. Show the owner the request with the plan,
   so they decide both at once.
5. Run `check plan`, then handle the approval. When you show the owner the plan, lead
   with the big choices and what cannot be undone, not the task list.
