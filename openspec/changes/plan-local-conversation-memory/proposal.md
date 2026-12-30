## Why

The local Inez dialogue can now answer from saved TXT and PDF passages using
the question alone. The next slice gives the persona a visible memory of what
someone explicitly tells it, with a way for the local manager to inspect and
forget that memory.

## Scope for review

Use the invented Inez persona and synthetic interlocutor labels. An utterance
submitted as a statement is saved automatically and becomes available to the
next question. The local manager can inspect its conversational origin and
delete it. A later question can use an active statement from another
interlocutor of the same persona while preserving who said it.

Review the statement-versus-question interaction and the exact-origin
suppression rule before implementation. This slice uses verbatim statements.
Faithful summarization, speaking-style changes, edits, backup policy and
storage technology remain follow-up decisions. It uses local dialogue and
synthetic data, independently of the deferred inference-placement benchmark.

[Confirmed persona and memory decisions](../../../docs/research/soulkiller-decisions.md)
