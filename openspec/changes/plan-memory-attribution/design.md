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
