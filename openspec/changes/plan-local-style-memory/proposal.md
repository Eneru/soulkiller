## Why

Inez can recall and attribute what an interlocutor said. The
[behavior framing](../../../docs/research/soulkiller-behavior-framing.md)
also calls for explicit, inspectable and deletable speaking-style changes.
Start with one change that the maintainer can try across CLI invocations.

## What changes

- Propose a local operation to record an explicit request for concise replies,
  with the interlocutor label and a stable turn ID.
- Apply the preference on the next eligible answer. Show where the preference
  came from and let the local operator remove it.
- Preserve the original request for inspection. Replaying a removed request
  with the same turn ID leaves it inactive.

## Scope for review

Use one style setting with an on/off state for the synthetic Inez demo.
Review the explicit request, attribution, and removal behavior before
implementation. Free-form style instructions, implicit preference inference,
multiple styles and their composition, and remote inference are deferred.
