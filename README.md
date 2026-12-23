# Omnifounder

A small startup team for Claude Code. It takes a project from a rough request to
requirements, a plan, working software, independent testing and a release. Use it as a
co-founder beside you, or let it work alone and come back to you for the release.

It installs once and works in every project. Nothing in it is tied to one product.

## Install

From GitHub, inside Claude Code:

    /plugin marketplace add The-Omnipotents/startup-founder-skill
    /plugin install omnifounder@the-omnipotents

Or from the zip. Use one way, not both:

    mkdir -p ~/.claude/skills
    unzip omnifounder.zip -d ~/.claude/skills

Start a new Claude Code session and type `/omnifounder:`. You need Python 3.8 or newer.
To update, delete `~/.claude/skills/omnifounder` and unzip the new version.

## Use it

    /omnifounder:cofounder should we build the mobile app or the website first?
    /omnifounder:run add email reminders to the booking page
    /omnifounder:run add email reminders to the booking page --auto

**Beside you (guided, the default):** it stops for your approval of the requirements,
the plan and the release.

**On its own (`--auto`):** it approves requirements and plan itself, writes down what it
assumed, and stops at the release. To hand over a whole session:

    claude --agent omnifounder:cofounder --permission-mode auto

Hiring, releases, spending, messages to other people, deleting data and changing production
always wait for you.

## Commands

| Command | What it does |
| --- | --- |
| `/omnifounder:cofounder` | Think through direction and decisions in any project |
| `/omnifounder:run` | Everything below, in order. Also resumes a project |
| `/omnifounder:consult` | Turn a vague client request into a direction, a cost range and a name |
| `/omnifounder:define` | Requirement gathering |
| `/omnifounder:validate` | Market, demand and money |
| `/omnifounder:plan` | Design, architecture and task backlog |
| `/omnifounder:build` | Build task by task, with tests |
| `/omnifounder:verify` | Independent testing, then fixes |
| `/omnifounder:launch` | Release notes, steps, undo plan, docs |
| `/omnifounder:status` | Where things stand and what is needed |
| `/omnifounder:retro` | Keep the lessons from a cycle |
| `/omnifounder:team` | See the team, approve or reject hires, end a contract |
| `/omnifounder:hire` | Add engineers, QA, any role, a new specialist or a skill |

You can start anywhere. Each command first checks what it depends on:

- `build` with no approved requirements starts with the requirements.
- `verify` with nothing new to test says so, and asks if you want the old work tested.
- An agent that needs another one says who and why, and the coordinator arranges it.

You can tell it to go ahead anyway. It then records what was skipped.

## The team

`cofounder`, `consultant`, `product-manager`, `researcher`, `finance`, `designer`, `architect`,
`engineer`, `qa`, `domain-expert`, `launch-lead`. Call one directly by asking, for
example, "have omnifounder:qa check this".

## When the client only has a rough idea

    /omnifounder:consult sketch.jpg

The consultant reads the material, separates what it shows from what is a guess, and asks
you the hard questions. What you cannot answer becomes a list you can send to the client.
Then you get two or three directions, each with a range for cost and time, checked by
finance, and a name if there is none. Give it your day rate to get a price. Without one,
the estimate stays in days. It is a range for a decision, not a quote.

## Growing the team

    /omnifounder:hire 2 engineers
    /omnifounder:hire accessibility specialist, permanent
    /omnifounder:hire skill: writing help articles
    /omnifounder:team
    /omnifounder:team approve H1

Work that does not depend on other work runs at the same time. Two engineers can build at
once from the start, on tasks that share no files. When more could, or a skill is missing,
the team sends you a hire request with the reason, the cost and whether it should be
contract or permanent. Nobody joins until you approve, even with `--auto`. A contract ends
with its task or at the end of the cycle.

## Different kinds of project

- **Any field.** The domain expert profiles the field first and turns its rules into
  requirements. Where mistakes are costly, as in health or payments, it also has to pass
  the finished work before release. Its pass is not legal clearance.
- **Any size.** A small feature skips the market and money stages.
- **Existing code.** It reads and follows the project's own conventions.
- **One after another.** Each new piece of work archives the last and keeps what was
  learned. Each project has its own `company/` folder.

## How the gates work

`scripts/company.py` works out from the files whether a stage is finished: every
requirement is testable, has a task, and has passed a test. If requirements or plan
change after approval, the approval is void. If the code changes after testing, the
verdict is void. The gates catch mistakes. They are not a security boundary, because
approvals sit in a file the agents can write to.

Many agents use more tokens than one. For a small fix, plain Claude Code is quicker.

## Test it

    python3 -m unittest discover -s tests

## Credit

Written from scratch, with ideas from three MIT-licensed projects:
[founder-skill](https://github.com/Jakeschincariol/founder-skill) (roles sharing one
folder, verdicts computed from numbers),
[claude-skills-founder](https://github.com/emotixco/claude-skills-founder) (sources for
claims, nothing invented, pass marks set in advance) and
[gstack](https://github.com/garrytan/gstack) (one approval step, independent review,
cutting process that does not earn its cost).
