---
name: hire
description: Add to the team - more engineers, QA or any other role, a new kind of specialist, or a new skill - on contract or permanently. Use when the owner asks for more agents or a new role, or when the team itself finds it is short of people or knowledge and needs the owner's approval.
argument-hint: "<2 engineers | qa | accessibility | skill: data migration> [contract|permanent]"
---

# Hire

Request: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`. "The tool" is
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/company.py"`. If there is no `company/` folder yet,
run `init` first.

## 1. Who is asking?

**The owner asked for it.** That is the approval. Fill in what they left out: contract
until the end of this cycle, count one. Then:

    team add --role engineer --count 2 --type contract --reason "..." --note "<their words>"

If it will not help, for example because every task waits on the last, say so once first.

**The team needs it.** Look at the evidence, then make the request:

    team propose --role qa --count 1 --type contract --until T9 --reason "..."

Show the owner this, and wait:

> **Hire request H1: one more QA, on contract until T9**
> Why: 18 requirements and one tester.
> Without it: testing happens one part after another.
> Cost: about one more agent's tokens for this stage.
> Recommendation: approve. Reply approve, reject, or change it.

Then `team approve H1 --note "<their words>"` or `team reject H1 --note "..."`. Never
approve your own request, and do not repeat a rejected one without new facts.

Choose **contract** for a rush or a one-time need, and **permanent** when the need will
return in later cycles.

## 2. More of a role you have

Nothing else to do. The new seats count at once. Start the same agent several times, each
with its own name, such as `engineer-2`, and its own task.

## 3. A new kind of specialist

1. **Check the need.** If an existing agent with a better brief would do, say so and stop.
2. **Research the role.** Find the official documentation and the mistakes people make in
   it. Keep what Claude would not already know or would get wrong.
3. **Write** `.claude/agents/<role>.md` in the project. Use `~/.claude/agents/` only if the
   owner wants this specialist in every project.

       ---
       name: <role>
       description: <what it does>. Use when <specific situations>.
       disallowedTools: Agent
       ---

   In under 60 lines give: the job in one sentence, what must exist before it starts and
   who provides it, what to read first, the rules of the field with links and dates, the
   steps, the file it writes, and what it must never do. Tell it to return
   `NEEDS FIRST: <role>` when something is missing. A reviewer also gets `Edit` in
   `disallowedTools`. Copy in the playbook rules it needs.
4. **Try it** on one small real task and correct the file. A new agent may need a new
   session before it can be called by name.

## 4. A new skill

When the team needs to know how to do something, not another pair of hands, write
`.claude/skills/<name>/SKILL.md` in the project (`~/.claude/skills/` for every project). It
has `name` and `description` at the top, the description says when to use it, and the body
gives the steps, the pitfalls and how to check the result. This needs the owner's approval
too, but no seat.

Record every hire or skill in `company/decisions.md`.
