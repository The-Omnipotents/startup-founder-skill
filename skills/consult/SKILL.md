---
name: consult
description: Work out what a client really needs from a vague request, sketch, photo or single sentence - grill for answers, compare directions, estimate cost and time, and name the project. Use when a client has only a rough idea, or for "what would this cost", "which direction should we take" or "what should we call it".
argument-hint: "<what the client said, or the path to what they sent>"
---

# Consult

From the client: $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/shared/playbook.md`. If `company/state.json` is missing, run
the tool's `init`, using a working name.

For a single question, such as a name or a rough cost, do only that part.

1. **Collect.** Copy what the client sent into `company/client/`, and put their exact
   words in `company/client/said.md`, dated. If the folder has files that look like client
   material, use them. With nothing at all, ask for it.
2. **Read it.** Have `omnifounder:consultant` **read the material**. If the field is
   new, have `omnifounder:domain-expert` **profile the field** at the same time.
3. **Grill.** Put the questions to the owner, a few at a time, the most decisive first.
   - A vague answer gets a follow-up: "for example?", "how often?", "who exactly?", "what
     happens today?". Do not accept "everything" or "like that other app". Ask which part.
   - Point out answers that contradict each other or the material.
   - The owner may not know. Mark it as one for the client and move on.
   - Stop when more answers would no longer change the direction.
   Save the answers to `company/facts.md`, noting whether the client or the owner said it.
4. **For the client.** Leave the open questions in `company/client-questions.md`, worded
   so the owner can send them as they are. Never contact the client yourself. If one could
   change the direction, say so and stop here until it is answered. In auto mode, carry on
   with your best guess marked as an assumption.
5. **Recommend.** Have the consultant **recommend a direction**. It needs the owner's day
   rate for a price. If they have none, the estimate stays in days.
6. **Second opinions, together.** Have `omnifounder:finance` check the estimate: what is
   missing, what is too low, what it costs to run at real use. As the co-founder, ask
   yourself whether this is the right problem and whether to take it on at all. If you
   disagree with the consultant, show the owner both views.
7. **Name it,** if it has no name. Get the consultant's five, drop any that would be hard
   to say, search for or grow with, and recommend one. The owner picks. Use a working name
   until then.
8. **Show the owner one page:** what the client needs, the direction you recommend, cost
   and time as a range, the name, what is still unknown, and what to send the client.

Record what the owner chooses in `company/decisions.md`. Then continue with
`/omnifounder:define`, which starts from the chosen direction.
