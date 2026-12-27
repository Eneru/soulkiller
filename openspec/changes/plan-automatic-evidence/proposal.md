## Why

The current Inez dialogue requires a question and a separate literal evidence
expression. Make the question sufficient to look up relevant passages in a
saved synthetic run. Keep source excerpts and references inspectable so the
user can distinguish supported answers, conflicts and missing evidence.

## Scope for review

Add automatic passage selection to the local experimental `ask` journey when
`--evidence-query` is omitted. Keep the existing explicit backend choice and
manual evidence expression. The first implementation is limited to the
invented Inez profile and its saved TXT/PDF evidence, in French and English.

Review the three acceptance examples and the local evidence boundary before
selecting a retrieval method. The literal `search` command and existing
SSH/placement trial retain their explicit inputs. The proposal covers evidence
selection for one question and leaves persistent memory and the paired
placement performance trial to their respective changes.

[Existing dialogue contract](../plan-first-grounded-dialogue/proposal.md)
