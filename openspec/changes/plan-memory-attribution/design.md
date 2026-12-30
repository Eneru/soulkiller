## Proposed answer boundary

Keep retrieval, storage and citation resolution in their existing roles.
Apply the guarantee at the application answer boundary. Use the validated
local conversation reference to supply the speaker and exact statement.
For a memory-only answer, the application can render an attributed quote
directly, such as:

> Corin said: “I moved to Lyon.” [S1]

Treat the stored speaker label and statement as display data and escape
them with the existing display rules. Keep the citation next to the
attributed statement. Test JSON answer text and terminal presentation.
Choose French or English framing from the existing answer language setting.

For mixed evidence, present attributed conversation text separately from
document evidence. Generated prose may appear only where it can be kept
separate from memory claims. A safe fallback displays the validated
attributed quotes and document excerpts, with their respective citations.
Preserve existing uncertainty and conflict handling. A malformed completion
or citation still follows the current validation rules.

Verify with a recording backend that deliberately returns bare factual prose,
then rerun the Corin case using the pinned offline 4B model. A passing example
covers the observed failure mode and leaves broader factual inference quality
to separate evaluation.

## Verification

A network-disabled devcontainer ran the pinned Qwen3-4B model against the
synthetic Inez corpus and Corin's saved turn `demo-move-001`. Mara asked
“Where did Corin move?” with automatic evidence selection. The JSON answer
had status `answer`, backend `local_qwen3_4b_trial` and visible text
`Corin said: “I moved to Lyon.” [S1]`. The only citation resolved to the
saved conversation turn, with the original speaker and statement.

A deterministic CLI test combines the blue-lamp PDF excerpt with Corin's
statement that the blue lamp is fictional. The terminal response cites both
sources separately, attributes Corin's statement in French and leaves the
disagreement open even when the backend's prose sides with the PDF. This
tests presentation given a conflict response. The live model run covers
memory-only attribution.
