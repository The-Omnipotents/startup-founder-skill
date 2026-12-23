---
name: team
description: Show who is on the team and what they are doing, approve or reject hire requests, or let someone go. Use for "show the team", "who is working on what", "approve H1", or "end that contract".
argument-hint: "[approve H1 | reject H1 | end H1]"
---

# The team

Request: $ARGUMENTS

The tool is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/company.py"`, run from the project root.

- **Blank:** run `team` and `status`, and list `.claude/agents/`. Show one short table: each
  role, how many can work at once, contract or permanent, and current task. Put requests
  waiting for approval first. With no project here, list the standard team.
- **approve, reject or end:** the owner typed it, so run
  `team <action> <id> --note "<their words>"`. If you want to end a contract yourself, ask.
- **More people or a new role:** follow `${CLAUDE_PLUGIN_ROOT}/skills/hire/SKILL.md`.

When a specialist with its own file in `.claude/agents/` leaves, move that file to
`company/archive/agents/` so it can be hired again. Leave files in `~/.claude/agents/`
alone unless the owner names them.
