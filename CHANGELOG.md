# Changelog

Notable changes are recorded here following
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
No version has been released yet.

## [Unreleased]

### Changed

- Support explicit statements through `/say` inside Inez chat, with immediate
  recall, speaker attribution and replay suppression after removal.

- Resolve simple English and French follow-ups about a move in the current
  Inez chat, with fresh citations and clarification when the topic is unclear.

- Add an offline terminal session for asking Inez several independent
  questions with document citations, attributed recall and abstention.

- Allow Inez to use an explicit local concise-replies setting with inspectable
  provenance, removal and replay suppression.
- Refresh matching Ubuntu curl and SQLite package pins for clean devcontainer builds.

- Attribute recalled statements to their saved speakers in Inez's answer,
  with citations to the original turns and separate excerpts for documents.

- Record the real offline Qwen3-4B memory recall and replay smoke test.

- Record the real Qwen3-4B SSH smoke test, including citation resolution and
  worker cleanup after disconnect.

- Stabilize the publisher's frozen-index race regression when Git rewrites
  index metadata without changing staged content.

- Align SQLite development/runtime pins and refresh the removed CA certificate
  revision to restore fresh devcontainer builds.

- Require public artifacts to use approved project reference profiles or synthetic
  examples, keeping personal configuration shared in chat out of publication.

- Keep README focused on the current usable workflow; historical implementation
  steps remain in OpenSpec.

- Refresh removed Ubuntu CA/Git/xz/zlib-family package pins so clean devcontainer
  builds use currently available matching revisions.

- Refresh hash-pinned pypdf, certifi and filelock after the canonical audit
  identified advisories; rebuild the devcontainer for the corrected versions.

- Require useful documentation for new/changed functions, including private
  helpers and relevant OS concepts, resource ownership and cleanup assumptions.

- Align pinned curl/libcurl development packages with Ubuntu revision .16 to
  restore fresh devcontainer builds after APT dependency drift.
- Name standalone PDF bootstrap fallback exit codes while preserving guard-import
  and early allocation failure handling before parser imports.
- Refactor TXT workers with named string-enum outcomes, explicit bootstrap exit
  constants and cohesive transfer/completion helpers, preserving protocol values
  and supervision behavior. Prefer functions of at most 50 lines with explained
  readability exceptions and behavior-focused tests.
- Standardize new authored English commit messages on Conventional Commits 1.0.0,
  preserving existing signed history and generated merge commits.
- Pair the experimental Python runtime with pinned native VS Code integrations,
  image interpreter/tool paths, Ruff/strict mypy diagnostics, source navigation and
  pytest discovery; require future component additions to evolve the devcontainer.

### Security

- Refresh hash-locked pypdf and filelock wheels and the ESLint dependency
  overrides following the dependency audits.

### Added

- Propose explicit speaker attribution in answers that cite a conversational
  memory.

- Add local Inez statement capture, attributed recall after restart,
  and deletion that survives replay of the original turn.

- Allow local Inez questions to select saved passages automatically when the
  operator omits the evidence expression.

- Add an explicit SSH client for the synthetic Qwen3-4B placement trial with
  local citations, pinned host keys and bounded responses.

- Add a one-shot worker for the pinned offline Qwen3-4B runtime and report
  generation, startup, token counts and cgroup memory peak in its response.

- Add a credential-free dialogue placement simulation with a bounded worker
  process, exact synthetic prompt checks and source citations resolved locally.

- Propose a bounded synthetic comparison of local and remote inference using
  the same pinned 4B model, with separate approval for the live endpoint.

- Add an explicit offline Qwen3-4B candidate profile, verified provisioning and
  a comparison with Qwen3-1.7B on the same structured dialogue cases.

- Add an explicit structured citation mode for the offline Qwen3 experiment and
  report its citation and grounding results against the original response format.

- Add explicit offline Qwen3 generation and verified model provisioning for the
  synthetic sourced-answer experiment. Document the CPU trial and its observed
  quality and resource limits.

- Scripted first sourced-answer demo for the invented Inez profile: scoped saved
  evidence, explicit uncertainty, validated citations and a manual guide.

- Review packet for the first sourced-answer experiment, with local/owned-remote/
  hosted comparison, a concrete proposed local model and bounded evaluation plan.
  No dialogue command or model runtime is delivered by this documentation change.

- Read-only search command for saved synthetic TXT/PDF evidence: case-sensitive
  expressions, bounded exact excerpts/source references, explicit truncation
  and per-document extraction coverage in readable and JSON reports.

- Review packet proposing read-only literal passage search in saved synthetic
  extraction runs; the search command is not implemented by this documentation change.

- Read-only score command for saved extraction: exact reference quote recovery,
  independent location correctness, expected outcome agreement and explicit
  incomplete/unannotated evidence, with readable and JSON output.

- Manually usable offline run/show commands: save example TXT/PDF results as
  work completes, inspect text/pages/errors later, and follow a short walkthrough.

- Strict version-1 fixture result records for explicit confined storage, retaining
  TXT/PDF evidence, supervisor outcomes and unavailable observations.

- Confined create-only run directories and bounded opaque framed records with
  exclusive publication, integrity-checked inspection and preserved interrupted
  scratch state; typed report serialization/runner checkpoints remain pending.
- Ordered in-memory synthetic corpus runs with validated aggregate wall/output
  budgets, exact combined pipe-byte observations, early offline refusal and
  inspectable completed/unfinished records on cancellation or cleanup failure.
  Reuse the existing CI image for bounded offline Python regressions.
- Supervised native PDF byte extraction with immutable page results, strict
  independent version-2 protocol checks, shared deadline/output/cleanup handling
  and fail-closed early memory/offline topology guards. Actual PDF worker tests
  run in an externally network-disabled container; whole-run comparison remains
  pending.
- Version-2 mixed synthetic TXT/PDF manifests with independent physical-page
  facts and parser-free confined PDF snapshots; preserve version-1 TXT rules
  and defer PDF extraction validation to supervised evaluation.

- Add an internal native pypdf page adapter with immutable results, safe failures
  and partial coverage; independently generated bilingual/blank/image/protected
  PDF fixtures; base pypdf 6.20.0 in the hash-locked devcontainer. Corpus selection
  and supervised PDF bytes are now available; complete comparison remains pending.

- Bounded trusted TXT worker supervision with validated limits, verified responses,
  explicit failures and mandatory cancellation/process cleanup; its lifecycle
  is also reused by the separately validated PDF worker.
- Confined Linux synthetic TXT corpus loader: strict bounded manifest validation,
  descriptor-anchored immutable byte snapshots, source/annotation verification and
  independent bilingual fixtures, with exact-byte Git attributes and boundary tests.
- First extraction-evaluation implementation tranche: isolated CPython 3.13.16,
  hash-locked Python quality tools, strict in-memory UTF-8 outcomes and exact
  Unicode evidence slices with independent tests. No PDF comparison or benchmark yet.
- Python line-coverage, Ruff, mypy, Bandit and dependency-advisory gates, shared
  through the container CLI, local hook, editor tasks and existing CI event policy.

- Review-only OpenSpec extraction-evaluation proposal, contract and design for
  synthetic TXT/PDF native parsing, provenance, bounded runs and Python quality
  gates; no harness, dependency installation or experiment results.

- Persona behavior decision packet with a local-manager/account access comparison
  and proposed synthetic acceptance examples.

- Confined GitHub App publication tooling with exact staged trees, verified bot
  commits, ready PRs and credential-free error-path tests with a 70% coverage gate.
- Pinned Gitleaks/Hadolint/ESLint/kcov, measured JavaScript and Bash coverage,
  explicit local secret hooks, container-side
  Hadolint configuration and a bounded unprivileged Actions quality lane.
- GitHub App setup/recovery guidance, Eneru CODEOWNERS and an original App avatar.

- Development quality/DevOps/DevSecOps plan with a 70% coverage minimum,
  applicable security gates and bounded Actions lanes; implementation issue #7.
- Documentation-site candidate and Pages Actions plan; implementation issue #8.

- First-increment decision record with confirmed corpus/language priorities,
  automatic persona memories used immediately and shared within one persona,
  with preserved origin, and local/remote inference comparison framing.

- Feasibility report, synthetic evaluation proposal and decision register for
  Windows-first local ingestion and grounded personas; research issue tracking.
- Research brief and OpenSpec preparation change for local multimodal ingestion
  and evidence-grounded digital personas, with comparisons and maintainer decisions.
- Ubuntu 24.04 devcontainer with a non-root user, Git, Node.js and OpenSpec.
- OpenSpec configuration and a change describing repository initialization.
- Project, contribution, security and validation documentation.
- Agent instructions and Markdown PR, bug and feature templates.
- Roadmap for review, including an OmniRoute evaluation.

### Changed

- Recorded the 8 GiB CPU-only reference and 16 GiB comparison profiles, plus
  one local manager with unauthenticated interlocutor labels for the first increment.

- Recorded explicit uncertainty, sourced contradictions without automatic
  resolution, and inspectable/deletable speaking-style evolution.

- Restricted CI builds/checks to PRs targeting main and valid SemVer version
  tags, with an exact lightweight guard before Docker builds and tests.
- Recorded first-person text dialogue with consultable sources as confirmed;
  detailed citation interaction and other product choices remain open.

- Split GitHub App publication responsibilities and shared test fixtures into
  focused modules, with independent Arrange/Act/Assert scenarios.
- Added explicit App-authenticated replies to maintainer review comments while
  preserving maintainer-owned thread resolution.
- Replaced the App avatar with detailed blonde, freckled manga artwork.
- Preserved captured Git index bytes during post-publication verification,
  including cache-tree metadata.

- Clarified check execution across the devcontainer, local Git hooks, editor and
  CI; planned reproducible benchmarks and bounded load tests.
- Made ready-for-review PRs the default for completed work; reserve drafts for
  unfinished work with a useful portion available for early reading.

- Recorded permitted memory content and retained-history deletion with automatic
  regeneration prevention; marked the initial framing as reviewed.

- Recorded study review separately from unresolved implementation decisions.
- Documented issue/branch/PR linkage, closure keywords and owner-managed branch deletion.

- Replaced the initial README with a getting-started guide and current project status.
- Extended Git exclusions for tools and local secrets.
- Adopted English as the working language for specifications, documentation,
  project instructions and contribution content; translated existing project text.
