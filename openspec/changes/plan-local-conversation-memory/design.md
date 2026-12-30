## One visible interaction

Expose an explicit statement input alongside the existing question input.
Submitting a statement saves it and its memory in one operation without a
second confirmation step. A question remains a question and generated replies
are ineligible as memory inputs. This avoids a classification or generation
call to decide whether to save content. Use a single local manager and
interlocutor labels for attribution.

Proposed synthetic example:

1. Corin tells Inez “I moved to Lyon.”
2. After restarting, Mara asks Inez “Where did Corin move?”
3. The answer attributes the statement to Corin and points to its origin.
4. The manager inspects and deletes the memory. The original turn remains
   inspectable to the manager, and a fresh question about the move cannot
   use that deleted memory.

## Data boundary

The first store keeps one immutable framed transcript record per statement
under the ignored, versioned workspace directory. The active memory is a
projection of that turn. A separate immutable suppression marker with the
same persona and turn ID excludes the statement from recall. This keeps
capture and forgetting to one atomic publication each without copying the
statement into a second store. A replay with changed text or speaker fails.

Use the existing framed, descriptor-relative publication and bounded reads.
A Linux advisory directory lock serializes short store operations per
persona. The reader takes a snapshot before generation, so a deletion affects
subsequent snapshots. The experimental ceiling is 128 turns per persona
with 240 code points per statement and 40 per speaker label. The transcript
stays accessible through the manager command. Recall checks only active turns
from the selected persona and uses the existing dialogue evidence cap.

The `memory say` command requires an explicit stable `--turn-id`.
`memory show` resolves that identifier and reports whether it is active.
`memory forget` publishes the suppression marker and is idempotent.
A local `ask --speaker` invocation includes automatic memory recall for
that interlocutor alongside document evidence. A narrow term matcher
requires all substantive question terms in the speaker label and statement,
using a small inflection map. Conversational citations expose persona, turn,
speaker and verbatim text. Existing document references retain their format.

Verify the journey using synthetic turns, a fresh process for restart and a
recording local answer backend. Use independent workspaces in tests. Treat
storage and validation errors as failures rather than reporting a successful
save or deletion.

## Real local model smoke test

Run the Corin and Mara example from the [dialogue guide](../../../docs/try-dialogue.md#recall-and-forget-a-statement)
with `--local-model-4b` in place of the scripted backend. Use a fresh
synthetic turn ID, the pinned Qwen3-4B model, newly extracted Inez evidence
and separate CLI processes. This trial ran in the offline 4 GiB, zero-swap,
two-CPU devcontainer. The model was mounted read-only and the trial
transcript lived in container-local storage.

- Before deletion, Qwen answered “Corin moved to Lyon. [S1]”. The citation
  resolved to Corin's verbatim statement “I moved to Lyon” and the
  original conversation turn. The wording stated the move directly.
  It lacked the explicit reported-speech qualification “Corin told me”.
- After forgetting and replaying the exact turn, the replay receipt showed
  `active: false`, the manager could still inspect the original turn, and
  Mara's repeated question returned `uncertain` with `not_called` and no
  citations or sources.
- One repeat with a temporary, stronger reported-speech instruction returned
  identical prose and the same recall/deletion outcomes. The published prompt
  retains its existing wording. Reliable attribution in generated prose
  remains a follow-up beyond citation resolution.

These are two runs of one synthetic case. This trial evaluates local recall,
source resolution and abstention after deletion. The paired placement
benchmark remains pending.
