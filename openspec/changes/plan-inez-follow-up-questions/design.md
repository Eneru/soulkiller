## Context and grounding

Keep at most one bounded anchor in memory for the active terminal session.
Set it after a supported answer to a standalone question. A resolved
follow-up may continue using that anchor. A standalone question starts a
new topic. Clear the anchor on a failed, uncertain or conflicting turn.
Closing the session discards the anchor.

For the first tranche, recognize a small set of referring question patterns
in English and French. Resolve only when the earlier question provides one
clear topic for the new request. For example, “Where did Corin move?” followed
by “And which city was that?” can become “Which city did Corin move to?”
A standalone question goes through normal retrieval. If a referring question
has no clear topic, ask for clarification without starting the model.

Use the earlier question and its supported topic to resolve references.
Prior generated wording and citation IDs supply no facts to the new answer.
Retrieve documents and active memories again, assign fresh citation IDs and
use the existing answer and attribution rules. If the underlying support is
unavailable, abstain.

## Manual acceptance

In one offline Qwen3-4B chat as Mara, ask “Where did Corin move?” after
saving Corin's synthetic statement. Then ask “And which city was that?”
Both answers should attribute the move to Corin and cite the saved turn.
Ask for Inez's date of birth and expect abstention. Restart chat and ask
“And which city was that?” first; expect a clarification and no model call.

Automated tests also cover an ambiguous reference, a French equivalent and
removal of the underlying memory between turns.

## Implemented scope and walkthrough result

The first resolver handles English and French city references after a supported
single-subject moving question. The referring turn reuses that question's
intent for fresh retrieval and generation. It keeps no generated answer text,
source excerpts or citation IDs in the session state.

With the pinned Qwen3-4B model in a network-disabled devcontainer, the initial
question and the follow-up both returned `Corin said: “I moved to Lyon.” [S1]`.
Both citations resolved to `demo-move-001`. The birth-date question abstained.
A new chat receiving only the follow-up asked “Whose move are you asking
about?” and reported `Backend: not_called`. The first process logged two
generations and the restarted process logged none.
