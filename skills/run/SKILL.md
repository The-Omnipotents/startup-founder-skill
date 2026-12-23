---
name: run
description: Take a project from request to release with the omnifounder team - requirements, research, plan, build, independent testing and launch. Use when the user wants something delivered end to end, says "run this like a startup" or "own this project", or wants to resume one.
argument-hint: "<what you want> [--auto] [--track small|product|business]"
---

# Run a project end to end

Request: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md` first. "The tool" below is
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/company.py"`, run from the project root.

You are the coordinator. Specialists are agents named `omnifounder:<role>`, plus any the
project has in `.claude/agents/`. If you cannot start agents here, do each role
yourself in turn from its file in `${CLAUDE_PLUGIN_ROOT}/agents/`, and tell the owner
that testing was not independent.

## 1. Start or resume

Run `status`.

- **No project here:** choose the smallest track that fits. Use auto mode only if the
  owner asked for it or said to work alone. Run `init`, and tell the owner the track
  and mode in one line.
- **A project in progress:** continue from the stage it reports. If the request is a
  different piece of work, ask whether to finish or abandon the open one.
- **The last cycle is released:** run `cycle --name "<new work>"`. Knowledge carries
  over and the old cycle is archived.

One folder is one project. Work on another project happens in its own folder.

## 2. Go through the stages

Run `before <role>` as you start each specialist, and start those that do not depend on
each other together. The playbook covers both.

If the request comes from a client or is too vague to plan, start with
`skills/consult/SKILL.md`. It has no gate of its own, but the owner picks the direction.

Follow the matching file for each, in order. Skip none that `status` lists as
unfinished.

| Stage | Procedure | Gate |
| --- | --- | --- |
| define | `skills/define/SKILL.md` | approval |
| validate | `skills/validate/SKILL.md` | the small track skips it |
| plan | `skills/plan/SKILL.md` | approval |
| build | `skills/build/SKILL.md` | |
| verify | `skills/verify/SKILL.md` | |
| release | `skills/launch/SKILL.md` | the owner's approval, always |

Paths are under `${CLAUDE_PLUGIN_ROOT}`. After each stage run `check <stage>`. Move on
only when it prints READY.

## 3. At each gate

**Guided:** show the owner half a page: what was decided, what it costs, what could
go wrong, your recommendation, and any open question. Link the files. Then stop and
wait. Record their words with `approve <stage> --by owner --note "<their words>"`.

**Auto:** reread the stage's files as a skeptic, fix what you find, record each
assumption in `decisions.md`, then `approve <stage> --by auto --note "<why it is
good enough>"`. Do not stop for questions with a sensible default. Do stop for
anything on the playbook's owner-only list, a missing credential, or research that
says stop.

## 4. Limits

- After three failed attempts at one problem, stop and report what was tried.
- If a requirement changes, go back to define. The tool voids the old approval.
- If the team is too small or lacks a skill, ask for a hire as the playbook says.
- Say so if the work has grown past its track. Do not quietly expand it.

## 5. Finish

Report the outcome, what was verified and how, what was not, and the owner's next
step. Offer `/omnifounder:retro`.
