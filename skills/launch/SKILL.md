---
name: launch
description: Prepare and deliver verified work - release notes, deployment and rollback steps, docs and launch messages - and stop for the owner's approval. Use to ship, release, hand over or launch.
argument-hint: "[where it is going]"
---

# Launch it

Destination: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`.

**Before anything else** run the tool's `before launch-lead` and act on the answer as the
playbook's "Check before you start" says.

1. Have `omnifounder:launch-lead` write `company/release.md` and update the docs.
2. If that changed files outside `company/`, the verdict is out of date. Have
   `omnifounder:qa` confirm the change and refresh it.
3. Run `check release`.
4. Show the owner: what ships, what was and was not checked, how to undo it, and the
   exact step you want approved. **Stop and wait, in every mode.** The tool refuses an
   auto approval here.
5. After they say yes, record it, then do only the steps they approved. Confirm that
   each worked before the next. If one fails, follow the undo steps and report.
