## Review

- [x] Confirm PR #33 merge and use its 4B results to select a comparison control.
- [x] Prepare the scope, data boundary, acceptance criteria and stop conditions.
- [x] Obtain maintainer approval of the implementation scope (PR #34).

## Local worker simulation

- [x] Add the versioned protocol and explicit synthetic-only client and one-shot scripted worker.
- [x] Test the real subprocess, no-call paths, tampered evidence, output limits, timeout and local citation validation.
- [x] Verify the conflict and no-match walkthroughs inside the offline devcontainer.
- [x] Obtain maintainer review of the simulation (PR #35).

## Pinned worker runtime

- [x] Add a one-shot worker with pinned offline inference and a deadline covering input, execution and output.
- [x] Verify request confinement, non-networked inference and child cleanup with credential-free tests.
- [x] Run the real 4B worker for one synthetic case in the offline devcontainer and resolve the citations.
- [x] Obtain maintainer review of the pinned worker (PR #36).

## SSH transport implementation

- [x] Add an authenticated SSH client for the one-shot worker.
- [x] Validate client failures and verify host-key rejection with a throwaway local SSH server.
- [x] Run a real Qwen3-4B request over SSH between two containers on one machine and check the local citations.
- [x] Verify that the worker and its model process exit after a forced SSH disconnect in the same-host test.
- [ ] Verify worker-container cleanup on a forced disconnect in the approved deployment.
- [x] Rebuild the devcontainer, verify its dependency pins and run the canonical and offline checks locally.
- [ ] Verify hosted CI on the SSH client PR.

## Paired performance trial after approval and availability of a second physical machine

- [ ] Review the actual endpoint, access, resource profile, data boundary, retention and zero paid-service budget privately.
- [ ] Run the bounded same-model comparison and report measured results and limitations.
- [ ] Obtain maintainer review before choosing a product inference placement.
