---
name: build
description: Build the approved plan task by task with tests and evidence. Use to implement the backlog, or one task such as T3.
argument-hint: "[task id, or blank for all]"
---

# Build the plan

Tasks: $ARGUMENTS (blank means all)

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`. Work on a branch if the
project uses git, never directly on the main one.

**Before anything else** run the tool's `before engineer` and act on the answer as the
playbook's "Check before you start" says.

1. `ready` prints `start` for every task that can be built now. Give each to
   `omnifounder:engineer` with its id. Use a project specialist from `.claude/agents/` when the task is in its field.
2. Start all of them together, in one message. Tasks marked `wait` stay put. If `ready`
   suggests a hire and the wait is worth it, make the request and keep building.
3. When they are all back, read each change and run the whole test suite yourself. A
   claim is not evidence. Commit it if the project's rules and the owner allow commits.
4. A blocked task goes to `omnifounder:architect` with the reason, and a note that its
   starting check is waived. If the fix changes the
   plan, the plan needs approval again.
5. Run `ready` again and repeat until nothing is left. Then run `check build`.

A tiny task may be built directly instead of briefed out. It still needs its evidence
and still goes to QA.
