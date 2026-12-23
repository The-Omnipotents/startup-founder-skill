---
name: verify
description: Test finished work independently against its requirements and fix what fails. Use before a release, or when asked whether something really works.
argument-hint: "[what to focus on]"
---

# Verify the work

Focus: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`.

**Before anything else** run the tool's `before qa` and act on the answer as the
playbook's "Check before you start" says.

1. Start `omnifounder:qa` fresh. Tell it how to run the product and where the
   requirements are. Do not tell it what you expect to pass.
   If the owner chose to retest old work or test an unfinished build, tell it that its
   starting check is waived, and why.
   With more than one tester, split the requirements between them, have each write its own
   file in `company/qa/`, and join them with `merge-qa`. Split only if they can test
   without disturbing each other, for example with separate databases and ports.
2. If stakes are high, have `omnifounder:domain-expert` **review finished work** at
   the same time.
3. Give blockers and failed requirements to `omnifounder:engineer`, one root cause at a
   time, each with a test that would have caught it. List minor findings for the owner
   and fix those only if they are cheap, telling the engineer its starting check is waived.
4. After any fix, verify again. The tool rejects a verdict on work that has since
   changed. Stop after three rounds and report.
5. Run `check verify`.

Testing existing work with no `company/` folder: agree with the owner what it should do,
tell QA that the check is waived and what to test against, and report in your reply
instead of a file.
