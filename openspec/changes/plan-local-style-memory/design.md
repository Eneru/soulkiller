## Proposed walk-through

1. Ask Inez a supported document-only question and save the baseline reply.
2. As Mara, submit the explicit request “Please keep your replies concise.”
   using a dedicated local style operation and a fresh turn ID. For this
   tranche the operation selects the predefined `concise` setting and
   records the original request. A speaker label provides attribution.
3. In a separate process, inspect the setting, speaker label, turn ID and
   original wording. Ask the same question using the local model. The
   preference is shared by Inez's interlocutors.
4. Remove the setting, inspect its inactive origin and ask again. Re-submit
   the same request with the same turn ID and verify it stays inactive.

## Answer boundary

Supply one fixed phrasing instruction for eligible local generated answers.
The recorded request is provenance data and is never interpolated into the
instructions. Existing citation validation, abstention and attributed quote
rendering take precedence over brevity. Style has no effect on evidence
selection or on stored facts. With style inactive, the existing dialogue
request is used. Remote and scripted backends are outside this first trial.

The preference is automatically active when the dedicated operation records
it. This is an explicit capture path for a synthetic trial. General
conversation detection and automatic saving of free-form requests remain
future work. Keep one active setting. If a distinct turn requests the same
setting while it is active, report the existing setting without replacing
its origin. A new explicit turn after removal may activate it again.

## Verification

Record the instruction sent to an injected backend after activation and after
removal, and verify that the original request is never executable prompt
content. Check that the same removed turn remains inactive after replay and
that existing citation and abstention paths still work. Provide a short
manual run with the pinned local model and report its observed wording.
Model phrasing may vary, so the automated assertion targets the applied
instruction and the preserved answer contract.

## Local model walkthrough result

In a network-disabled devcontainer, Qwen3-4B answered “What do you collect?”
as `I collect paper stars. [S1]` before activation, with Mara's setting
active, and after removal and exact replay. The citation resolved to the
same document excerpt in all three runs. Inspection showed Mara's request
and the replay receipt stayed inactive. The baseline wording was already
concise, so this run demonstrates the lifecycle and preserved citation, with
no observed reduction in reply length. The automated test verifies the exact
instruction is added and removed across independent CLI invocations.
