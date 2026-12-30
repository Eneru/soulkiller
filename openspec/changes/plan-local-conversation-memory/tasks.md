## Scope review

- [x] Confirm the automatic passage selection merge (PR #40).
- [x] Propose the statement input, shared attributed recall and deletion contract.
- [ ] Obtain maintainer approval before implementation.

## Implementation after approval

- [ ] Define a bounded local store, stable turn identity and atomic save/delete behavior.
- [ ] Connect statement input, manager inspection/deletion and active-memory recall.
- [ ] Verify same-persona restart and recall, cross-persona isolation, capture exclusions and deletion plus replay using synthetic fixtures.
- [ ] Verify storage and validation failure handling, run devcontainer quality gates and update the CLI guide and changelog.
