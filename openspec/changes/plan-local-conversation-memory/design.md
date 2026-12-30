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

Persist distinct transcript turns and active memory entries. Bind both to
their persona and bind the memory to the stable source turn identifier.
Select conversational evidence only from active entries of the current
persona. Preserve the speaker label and the original statement when resolving
a conversational reference. Keep conversational references distinguishable
from document excerpts. Use the existing source-backed dialogue path for
ordinary document questions.

Delete the active memory and any derived retrieval entries together. Keep a
local suppression record for the exact persona and source turn. A retry or
replay of that turn cannot recreate its memory. A new statement is a new
turn. Broader duplicate detection, retention and deletion across backups
need their own contract. Keep storage technology open until implementation.

Verify the journey using synthetic turns, a fresh process for restart and a
recording local answer backend. Use independent workspaces in tests. Treat
storage and validation errors as failures rather than reporting a successful
save or deletion.
