---
name: define
description: Gather requirements and turn a rough idea into a brief and testable requirements. Use for requirement gathering, discovery, scoping, or "what exactly should we build".
argument-hint: "<the idea or request>"
---

# Define what to build

Request: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`. If `company/state.json` is missing,
run the tool's `init` first.

1. If the requirements are already approved, ask whether to change them or start a new
   cycle. If they are to change, tell the product manager its starting check is waived.
2. If this comes from a client, or is too vague to say who it is for and what it should
   do, follow `${CLAUDE_PLUGIN_ROOT}/skills/consult/SKILL.md` first. A sentence that is
   short but clear does not need it.
3. **Look before asking.** Read `company/`, the README, the code and anything the
   owner linked. Never ask what the files answer.
4. **Interview the owner** when they are here. Ask at most five questions in one
   round, only ones whose answers change what gets built, and give your best guess
   with each so they can just agree. Usually: who has this problem and what do they
   do today, what must be true for this to be a success, what must it never do, what
   is fixed already (deadline, budget, stack, country), and what is out of scope.
   Challenge the request once if a smaller or different thing would serve the goal
   better. Then respect the answer. In auto mode, skip this and record assumptions.
5. Save what they said to `company/facts.md`, dated.
6. If `company/domain.md` is missing or this work enters a new field, have
   `omnifounder:domain-expert` **profile the field**. Name the field and country.
7. Have `omnifounder:product-manager` write the brief and requirements.
8. Read the result against the owner's words. Send it back if something they asked
   for is missing, or something they did not ask for appeared.
9. Run `check define`, then handle the approval as the playbook's mode says.
