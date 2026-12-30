## Why

In the [real Qwen3-4B memory trial](../plan-local-conversation-memory/design.md#real-local-model-smoke-test),
Inez answered “Corin moved to Lyon” and cited a turn where Corin said that
he moved. The citation preserves the origin, while the answer presents the
event as an established fact. A stronger prompt produced the same wording.

## Scope for review

Make the speaker and the reported nature of a remembered statement visible
in the answer itself. Preserve its resolving citation. When documents and
memories are used together, keep their contributions distinguishable.
This change applies to the local Inez dialogue and its existing verbatim
statement memories. Review the answer format and fallback before implementation.
