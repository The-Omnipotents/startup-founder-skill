---
name: validate
description: Check whether an idea is worth building - market, alternatives, demand and unit economics - with sources. Use for idea validation, competitor research, pricing, or "will this make money".
argument-hint: "[the idea, if there is no brief yet]"
---

# Validate it before building it

Input: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md` and `company/brief.md`.

**Before anything else** run the tool's `before researcher` and act on the answer as the
playbook's "Check before you start" says.

1. Have `omnifounder:researcher` write `company/market.md`. If one exists from an earlier
   cycle, have it updated instead of redone. If there are separate questions, such as
   competitors and regulation, start one researcher for each together.
2. On the business track, or when asked about money, have `omnifounder:finance` write
   `company/numbers.json` and `company/finance.md`. It needs the research first.
3. Give the owner one verdict: **build**, **change** (and to what) or **stop**. Lead
   with the evidence that would most likely change their mind, and name the cheapest
   real-world test of the riskiest assumption.

A stop verdict halts the project in both modes until the owner decides. Record the
decision in `company/decisions.md`. If the verdict changes the scope, return to
`/omnifounder:define`.
