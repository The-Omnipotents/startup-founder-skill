---
name: status
description: Show where an omnifounder project stands and what is needed next. Use when asked for project status, progress, what is blocked, or what to do next.
---

# Where it stands

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/company.py" status` from the project root.
If there is no project here, say so and mention `/omnifounder:run`.

Reply in under 120 words: the stage, what is finished, what is stuck and why, what the
owner needs to decide, and the next command. Read a file in `company/` only if you
need it to explain a blocker. Change nothing.
