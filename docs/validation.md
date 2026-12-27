# Validating the foundation

Run the development commands below inside the devcontainer. Only building and
relaunching the container happens through Docker or the editor on the host.
Record results and limitations in the PR in English.

## Build and tools

Rebuild the image using the [.devcontainer configuration](../.devcontainer/devcontainer.json)
in your editor, or use the host commands in the [README](../README.md).

In the container terminal:

```sh
id
pwd
git --version
ssh -V
node --version
npm --version
openspec --version
rg --version
python --version
python -m pip check
python -c 'import pypdf; assert pypdf.__version__ == "7.2.0"'
test "$(id -u)" -ne 0
test "$PWD" = /workspaces/soulkiller
test ! -S /var/run/docker.sock
```

Expected: a non-root user, the correct workspace, Git 2.43.0, Node.js v24.21.0,
OpenSpec 1.13.2, ripgrep 14.1.0, experimental CPython 3.13.16 and base pypdf 7.2.0. The SSH client package is `1:9.6p1-3ubuntu13.20` and runs only for an explicit placement trial. No LLM credential is required.

## Writes and persistence

Create an ignored local marker without overwriting an existing file:

```sh
test ! -e .soulkiller-local/persistence-check.txt
mkdir -p .soulkiller-local
printf 'soulkiller-persistence-check\n' > .soulkiller-local/persistence-check.txt
```

Recreate the container with the same Soulkiller mount, then verify:

```sh
test "$(cat .soulkiller-local/persistence-check.txt)" = soulkiller-persistence-check
test -w .soulkiller-local/persistence-check.txt
```

After this check, delete only that marker if desired, from inside the container.
Never include the local directory in a commit.

## Specifications and repository

```sh
openspec list
openspec status --change initialize-repo
openspec validate --all --strict --no-interactive
git diff --check
git diff --cached --check
git diff origin/main -- LICENSE
git status --short
git check-ignore .env .env.local .soulkiller-local/persistence-check.txt .devcontainer/tools/node_modules/example
```

The `status --change initialize-repo` command applies to this PR; after archiving,
use the active change's identifier. The LICENSE diff must be empty. Also compare
its checksum with the initialization baseline:

```sh
sha256sum LICENSE
```

Initial checksum: `30cd79522ebd85148c43a931036e514e8b5cf8372776be39fc65a2f6293b051c`.

## Configuration and document review

- Verify that devcontainer.json is valid JSON and matches the Dockerfile:
  user, workspace, build context and startup command.
- Verify that the npm manifest and lockfile pin the same OpenSpec version.
- For each added language, verify the container-side extension versions/settings
  against published manifests and the image tool paths. Follow
  [Python editor setup](python-editor.md) for native diagnostics, source navigation
  and pytest discovery; distinguish backend/CLI checks from manual UI checks.
- Check internal Markdown links and command consistency.
- Verify both issue templates' YAML headers and required fields.
- Check that project text, specifications, templates and configuration guidance
  are in English and state a consistent working-language policy.
- Inspect tracked files: no secrets, unapproved application code/workflows or
  LICENSE changes. Development tooling and its quality workflow are allowed in
  configure-github-app-publication. Git exclusions do not replace this inspection.
- After publication, verify the branches, PR link and ready-for-review status.
  A draft is only appropriate for unfinished work offered for early reading;
  record what remains instead of requesting final approval.

## Tooling and security checks

Inside the rebuilt container, follow [quality commands](quality-checks.md):

```sh
gitleaks version
hadolint --version
eslint --version
npm --prefix tools/github-app test
bash tools/checks/check.sh all
```

The test command enforces at least 70% executable line coverage for the publisher;
its API tests use fakes and generated ephemeral keys. Live App identity/signature
verification is a separate explicit run described in
[publication setup](github-app-publication.md). Never print tokens or PEM contents.
Record the tested architecture and distinguish a local equivalent from an actual
hosted Actions run. Verify container-side editor diagnostics manually; configuring
an extension does not prove that its UI ran.

## PDF worker execution

The [native PDF worker guide](pdf-worker-supervision.md) describes its byte API,
strict page protocol and externally supplied offline boundary. A normal connected
devcontainer checks refusal before parser imports. The same complete Python
suite in the documented fresh `--network none --memory 3g --cpus 2` container
asserts actual PDF extraction and parser failures. Both lanes are required:
connected refusal alone cannot prove extraction success.

The existing image interpreter, Python editor settings and quality entrypoints
cover these source-only additions. Record actual line coverage and both lane
results in the PR; neither proves native Windows performance or manual editor UI.

The [bounded corpus run](bounded-corpus-run.md) uses the same two lanes. Offline
regressions assert actual mixed TXT/PDF extraction and aggregate guards; connected
regressions assert early refusal, including TXT-only runs. The existing eligible
quality job reuses the built image for a bounded offline Python invocation after
its canonical connected gates.

## Confined run-storage checks

The [run-store guide](confined-run-storage.md) covers create-only namespace and
framed byte inspection. Tests exercise exact bounds, source separation, links,
write/publication/sync failures, interruptions and reopened reads in temporary
container folders; they do not inspect local credentials or claim automatic
runner persistence. The existing connected/offline gates, Python runtime and
native editor integration cover these modules. Rebuild the devcontainer for the
curl package-pin repair and verify the matching installed revisions:

```sh
dpkg-query -W curl libcurl4t64
```

Both packages must report `8.5.0-2ubuntu10.16`. Python, pypdf, editor extensions
and workflow configuration remain unchanged.

## Versioned fixture-record checks

The [fixture codec](versioned-fixture-records.md) uses the existing Python gates.
Independent known-wire and forged-input cases complement round trips; exact
encoded limits include the store frame. Real-store/offline worker cases exercise
the bridge without claiming automatic checkpoints. Review documentation for every
new/changed function, including private helpers and OS assumptions.

## Limitations

This procedure does not test an application yet. Editor UI startup and each
hardware architecture must be distinguished from checks performed through the
Docker CLI; do not claim they were tested unless they were actually exercised.

For observable extraction acceptance, follow [Try extraction](try-extraction.md).
The existing offline regression lane also executes the real module CLI.


## Clean-build package alignment

The hosted PR #27 build stopped before checks because the SQLite development
package pinned revision 3.45.1-1ubuntu2.8 while the repository selected runtime
revision 3.45.1-1ubuntu2.9. The matching development/runtime pins now use .9.
A fresh local build also found that the previous CA certificate revision was
removed; both stages now pin 20260816ubuntu0.24.04.2. Other package pins were
checked for availability. A successful cached build does not validate those
repository dependencies: use a complete cache-free build for this repair.

Inside the rebuilt container, verify Python and the matching runtime packages:

~~~sh
python --version
dpkg-query -W ca-certificates libsqlite3-0
bash tools/checks/check.sh all
~~~

Use the [dialogue demo](try-dialogue.md) and existing offline extraction procedure
to verify saved output, readable sources and credential-free regressions. The
native Python editor configuration remains applicable to the new modules.


The publisher's ABA fixture now restores the live index bytes at the swap
boundary. A Git stat-only refresh can rewrite index metadata before the frozen
capture even when tracked content is identical. The test deliberately changes
the index representation first, then checks that only the frozen staged
content is uploaded. Production index-change refusals are unchanged.

## Local dialogue runtime

The Docker build compiles the pinned CPU-only llama.cpp server and runs its
version command. The editor uses the existing Python, Ruff, mypy, pytest and
Hadolint integrations for the adapter and image. There is no project C++
source to configure in the editor. Repository-local hooks and PR CI use the
same Python and image static gates. Tests use synthetic transport responses,
without model assets or inference. The manual [offline dialogue trial](try-dialogue.md)
exercises the real server and weights separately.
