## Start from the saved evidence

Keep the existing run identity, profile scoping and citation validator.
Automatic selection fits between saved-run validation and prompt construction.
It returns exact passages with their existing source locations. The answer
backend receives only the bounded selected passages. When nothing qualifies,
reuse the uncertainty path before prompt construction and backend invocation.

## Retrieval rule

Use deterministic term matching with a small bilingual vocabulary for the
synthetic fixture. Normalize case and composed accents, map lamp aliases such
as `éclairage` and `lamp` to `lampe`, and drop common question words.
A candidate excerpt must contain every remaining term. A question with no
remaining terms or no qualifying excerpt produces no evidence.

Match in saved manifest order, then by PDF page and text position. Keep the
existing 80-code-point context on either side of the anchor and preserve
the original text and offsets. Skip anchors already covered by a selected
excerpt on that page. Allow three passages and fail with the existing
truncation diagnostic if a fourth qualifies. This ties evidence selection
to the existing local dialogue budget. The term rule supports the reviewed
paraphrase and can miss other formulations or semantic matches.

## Review with synthetic evidence

Use an independent saved fixture for each case. For the paraphrase, use a test
variant containing a single eligible lamp passage from PDF page 1. Keep the
two original extracted pages for the conflict case. Use the complete saved
evidence for the birth-date question. Confirm the selected exact excerpts
before checking answer text and citations. A deterministic recording backend
can return supported text for the first two cases and assert zero calls for
the third.

Explicit evidence expressions continue down the literal path, including
the existing invocation contract for the placement simulation and SSH trial.
Keep the first verification in the existing devcontainer, without
introducing a new service or requiring model weights for routine tests.
