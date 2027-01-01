## Why

Inez can answer follow-up questions inside `chat`, but an interlocutor must
leave that flow to submit a statement through `memory say`. Give the speaker
an explicit way to tell Inez something without ending the conversation.

## Scope for review

Add one terminal chat command to submit a verbatim statement as the current
speaker. The existing local memory store, attribution, inspection and replay
suppression apply. Questions and generated replies keep their existing behavior.
Automatic classification of ordinary chat, summaries and in-session management
of memories remain separate changes.
