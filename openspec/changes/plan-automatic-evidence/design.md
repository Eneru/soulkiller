## Start from the saved evidence

Keep the existing run identity, profile scoping and citation validator.
Automatic selection fits between saved-run validation and prompt construction.
It returns exact passages with their existing source locations. The answer
backend receives only the bounded selected passages. When nothing qualifies,
reuse the uncertainty path before prompt construction and backend invocation.

Use the current per-request passage and excerpt limits. The conflict fixture
must retain both eligible descriptions within that bound. Define a repeatable
relevance rule and stable tie-breaking when choosing the initial method. Keep
the relevance check local and executable without generation or credentials.
This review sets observable behavior. The implementation choice and its
thresholds will be recorded with the first code change.

## Review with synthetic evidence

Use an independent saved fixture for each case. For the paraphrase, use a test
variant containing a single eligible lamp passage from PDF page 1. Keep the
two original extracted pages for the conflict case. Use the complete saved
evidence for the birth-date question. Confirm the selected exact excerpts
before checking answer text and citations. A deterministic recording backend
can return supported text for the first two cases and assert zero calls for
the third.

Explicit evidence expressions continue down the literal path, including
the existing invocation contract for the structured and SSH trial modes.
Keep the first verification in the existing devcontainer, without
introducing a new service or requiring model weights for routine tests.
