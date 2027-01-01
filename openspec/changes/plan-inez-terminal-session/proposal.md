## Why

The Inez walkthrough currently starts a new command for every question.
Offer one terminal session for trying sourced answers, attributed recall and
abstention in sequence, with the run, speaker and language selected once.

## Scope for review

Add an interactive local Qwen3-4B session for the existing synthetic Inez
corpus. Reuse automatic passage selection, active persona memory, the concise
setting and the current citation display. Review the manual journey before
implementation. Follow-up questions that depend on the wording of prior turns,
transcript storage, memory editing within the session and model process reuse
are separate changes.
